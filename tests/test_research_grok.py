"""Offline Grok and DSH order, quota substitution, and supplemental pricing."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
from threading import Event
import time
import unittest
from unittest.mock import patch

import test_research_shared_evidence as fixtures
from scripts import research_exchange as exchange, research_paths, research_runner as runner
from scripts import research_runtime as runtime, research_scheduler as scheduler, research_recovery as recovery
from scripts import earnings_scorecard, research_acceptance, research_consistency, research_grok_draft
from scripts import research_control_links, research_grok_review as review, research_coze as coze, coze_events as events


class GrokSupplementTests(unittest.TestCase):
    def setUp(self):
        fixtures.SharedEvidenceTests.setUp(self)
        self.task, self.control_task = self.request['tasks']
        self.task_id = self.task['task_id']
        pack = self.request_path.parent/self.task['data_pack']['path']
        pack.write_text(pack.read_text().replace('最新收盘: 25.30', f'最新收盘: 25.30 ({self.day})'))
        self.task['data_pack']['sha256'] = hashlib.sha256(pack.read_bytes()).hexdigest()
        # 25.30 crosses only Codex's T1 (24); DSH independently selects 30.
        self.agreeing_dsh = self.dsh_cli.read_text()
        self.dsh_cli.write_text(self.agreeing_dsh.replace('接近V50基准时复核','接近V50上沿时复核'))
        self.request['tasks'] = [self.task]
        self.request_path.write_bytes(runner.encode(self.request))
        self.run = self.methods/'output/runs/investment'/self.day/self.request['batch_id']
        self.execution = self.run/'execution'/self.task_id
        self.seal = self.methods/'output/research_queue/sealed'/f"{self.request['batch_id']}-{self.task_id}.json"
        profile = runtime.default_profile('grok')
        self.config['profiles'].append(profile)
        self.config['active']['grok'] = profile['profile_id']
        flags = ('--single', '--permission-mode', '--no-memory', '--no-plan', '--output-format',
                 '--rules', '--json-schema', '--sandbox')
        source = fixtures.parallel.FAKE_CLI.replace(
            "print('  --no-daemon')", "print(" + repr('\n'.join('  ' + f for f in flags)) + ")"
        ).replace("if generator=='dsh' and b'codex-then-dsh-evidence/v1' in payload",
                  "if generator=='grok' and b'Grok Build' in payload")
        self.grok_cli = self.root/'fake-grok'
        self.grok_cli.write_text(source)
        self.grok_cli.chmod(0o700)
        self.clis = dict(codex=str(self.fake), dsh=str(self.dsh_cli), grok=str(self.grok_cli))

    def tick(self):
        return scheduler.tick(self.exchange, self.methods, execute=True, clis=self.clis,
                              timeout=15, runtime_config=self.config, max_concurrency=2)

    def read(self, path):
        return json.loads(path.read_bytes())

    def test_first_prompt_retains_verified_facts_gaps_coverage_sources_and_market_pack(self):
        run = self.request_path.parent
        bundle = self.root/'bundle.json'
        ledger = dict(facts=[{'statement': 'unique source excerpt', 'source_id': 'S1'}],
                      gaps=['unresolved cash recovery'], coverage=['checked filings'],
                      sources=[dict(id='S1', title='Interim report', published_at='2026-10-05',
                                    url='https://issuer.example/report', text={'path': 'sources/report.txt'})])
        bundle.write_text(json.dumps(ledger))
        digest = runner.sha(bundle.read_bytes())
        frozen = dict(targets={}, ai_watchlist=None, research_baseline=None, maintenance=None)
        self.task['sources'] = ['candidate_review', 'sell_agent']
        self.task['data_pack_meta']['research_trigger'] = dict(evidence={
            source: dict(holding_controls={'scope': ['holding']}) for source in self.task['sources']})

        def prompt(**options):
            return research_grok_draft.prompt(run, self.root, self.request, self.task,
                                              frozen, bundle, digest, **options)
        for questions in ((), ['independent review']):
            frozen.pop('single_copy_inputs', None)
            original = prompt(questions=questions)
            frozen['single_copy_inputs'] = True
            current = prompt(questions=questions)
            self.assertEqual(current, original)
            body = current.decode().split('事实包中的已核事实、引句及来源位置（数据）：\n', 1)[1]
            self.assertEqual(json.loads(body.splitlines()[0]), ledger)
            if not questions:
                self.assertEqual(current.count(b'"holding_controls"'), 2)
            self.assertIn(str(bundle).encode(), current)
            self.assertIn(digest.encode(), current)
            self.assertIn((run/self.task['data_pack']['path']).read_bytes(), current)
        limited = prompt(limit=1)
        self.assertIn(str(run/self.task['data_pack']['path']).encode(), limited)
        self.assertIn(str(bundle).encode(), limited)
        self.assertNotIn(b'<research_data_pack>', limited)
        self.assertNotIn(b'clearance.stage=waiting_review', limited)
        frozen['d5_instances'] = True
        self.assertIn(b'clearance.stage=waiting_review', prompt())
        self.assertNotIn('按主模型原式回代'.encode(), prompt())
        frozen['review_guidance'] = runner.REVIEW_GUIDANCE
        alert = self.task['data_pack_meta']['research_trigger']['evidence']['sell_agent']
        alert.update(peak_drawdown_review_required=True, current_observation={'ai_action': 'private-action'})
        self.assertNotIn(b'peak_drawdown_review_required', prompt())
        self.assertNotIn(b'private-action', prompt())
        old_draft = self.root/research_grok_draft.DRAFT
        old_draft.parent.mkdir(parents=True, exist_ok=True)
        old_draft.write_text('{}')
        resumed = research_grok_draft.prompt(run, self.root/'retry-1', self.request, self.task,
                                             frozen, bundle, digest, resumed=True, error='test')
        self.assertIn('接续同股原会话'.encode(), resumed)
        for text in (prompt(), prompt(questions=['review'], limit=1), resumed):
            self.assertEqual(text.count('按主模型原式回代'.encode()), 1)
            self.assertIn('逐公司重核48小时'.encode(), text)
            self.assertIn('监管下限、公司目标和研究预警线'.encode(), text)
            self.assertIn('每件价差与成本差'.encode(), text)
            self.assertNotIn(b'investment_valuation_reconcile.py', text)
            self.assertNotIn(b'investment_event_window.py', text)
        bundle.write_text('{}')
        with self.assertRaisesRegex(ValueError, 'shared evidence SHA256 mismatch'):
            prompt()

    def test_base_seal_arrives_while_grok_runs_then_publishes_separate_validated_pair(self):
        release = Path(os.environ['MOCK_PARALLEL_RELEASE'])
        with patch.dict(os.environ, {'MOCK_PARALLEL_HOLD': self.task_id + ':grok'}), ThreadPoolExecutor(1) as pool:
            future = pool.submit(self.tick)
            try:
                deadline = time.monotonic() + 12
                while not (self.seal.exists() and (self.execution/'grok/launched.json').exists()):
                    if future.done():
                        self.fail(f'early scheduler exit: {future.result()}')
                    self.assertLess(time.monotonic(), deadline)
                    time.sleep(.05)
                seal_bytes = self.seal.read_bytes()
                self.assertFalse((self.execution/'grok/accepted.json').exists())
            finally:
                release.touch()
            result = future.result()
        self.assertEqual((result['used'], result['failures'], result['supplement_failures']), (1, [], []))
        self.assertEqual(seal_bytes, self.seal.read_bytes())
        self.assertEqual([e['generator'] for e in json.loads(seal_bytes)['results']], ['codex', 'dsh'])
        folder = self.execution/'grok'
        self.assertEqual(self.read(folder/'process.json')['grok_permission_mode_requested'], 'auto')
        self.assertEqual(self.read(folder/'runner/evidence-dependency.json'),
                         self.read(self.execution/'dsh/runner/evidence-dependency.json'))
        prompt = (folder/'jev-runtime-prompt.txt').read_text()
        self.assertIn('research_mode=incremental', prompt)
        self.assertNotIn('-research-codex.md', prompt)
        receipt = folder/'queue-result.json'
        local = exchange.load_results(receipt, self.request_path, self.methods, grok_supplement=True)
        with self.assertRaisesRegex(ValueError, 'schema_version'):
            exchange.load_results(receipt, self.request_path, self.methods)
        self.assertEqual(local['results'][0]['status'], 'completed')
        price_path = self.methods/local['results'][0]['price_map']['path']
        self.assertEqual(self.read(price_path)['meta']['generator'], 'grok')
        self.assertEqual(research_paths.company_runs('SH', '600066', self.day, self.methods, generator='grok'), [price_path])
        latest = self.methods/'output/indexes/investment'/self.task_id/'investment-600066-latest-grok.json'
        self.assertEqual(latest.read_bytes(), price_path.read_bytes())
        trace = self.read(self.trace)
        self.assertLessEqual(trace['maximum'], 2)
        self.assertEqual(len(trace['events']), 6)
        self.assertEqual(self.tick()['used'], 1)
        self.assertEqual(trace, self.read(self.trace))

    def test_frozen_v1_plan_keeps_its_verified_route_after_upgrade(self):
        self.config['profiles'][-1]['tools'] = {'assembly': 'local-draft/v1', 'routing':review.LEGACY_POLICY}
        # Simulate upgrading production config after this batch was prepared.
        runner.prepare_request(self.request_path, self.methods, runtime_config=self.config)
        self.config['profiles'][-1]['tools']['routing'] = review.POLICY
        self.clis['grok'] = str(self.root/'missing')
        self.tick()
        route = review.verify_trigger(self.run, self.request, self.task_id, self.methods)
        self.assertEqual((route['policy'], route['reasons']), (review.LEGACY_POLICY, ['t1_cross']))

    def test_frozen_v2_keeps_ten_percent_threshold_after_upgrade(self):
        self.dsh_cli.write_text(self.agreeing_dsh.replace('接近V50基准时复核', '股价≥28元/股'))
        self.config['profiles'][-1]['tools'] = {'assembly': research_grok_draft.CONTRACT, 'routing': review.PRICE_POLICY_V2}
        runner.prepare_request(self.request_path, self.methods, runtime_config=self.config)
        self.config['profiles'][-1]['tools']['routing'] = review.POLICY
        self.clis['grok'] = str(self.root/'missing')
        self.tick()
        route = review.verify_trigger(self.run, self.request, self.task_id, self.methods)
        self.assertEqual((route['policy'], route['reasons']), (review.PRICE_POLICY_V2, ['t1_gap_gt_10pct']))
        self.assertEqual(review.decide(route['opinions'])['status'], 'skipped')

    def test_agreement_skips_cli_and_direct_entry(self):
        self.config['profiles'][-1]['tools'] = {'assembly': research_grok_draft.CONTRACT, 'routing': review.POLICY}
        self.dsh_cli.write_text(self.agreeing_dsh.replace('接近V50基准时复核', '股价≥28元/股'))
        self.clis['grok'] = str(self.root/'missing')
        result = self.tick()
        self.assertEqual(result['supplement_failures'], [])
        route = self.read(self.execution/'grok-review-route.json')
        self.assertEqual((route['policy'], route['status'], route['reasons']), (review.POLICY, 'skipped', []))
        self.assertAlmostEqual(route['t1_spread_pct'], 100 * (28 / 24 - 1))
        self.assertFalse((self.execution/'grok/entry.json').exists())
        result = runner.run_batch(self.request_path, self.methods, generator='grok', cli=self.clis['grok'])
        self.assertIn('divergent', self.read(result)['results'][0]['reason'])
        self.assertFalse((self.execution/'grok/launched.json').exists())

        path = self.execution/'grok-review-route.json'
        forged = dict(self.read(path), status='triggered', reasons=['p1_gap_gt_15pct'])
        path.write_bytes(runner.encode(forged))
        result = runner.run_batch(self.request_path, self.methods, generator='grok', cli=self.clis['grok'])
        self.assertIn('divergent', self.read(result)['results'][0]['reason'])
        self.assertFalse((self.execution/'grok/launched.json').exists())

    def test_missing_grok_leaves_dual_seal_and_no_grok_launch(self):
        self.clis['grok'] = str(self.root/'missing')
        result = self.tick()
        self.assertEqual(result['failures'], [])
        self.assertEqual(result['supplement_failures'][0]['task_id'], self.task_id)
        self.assertEqual(len(self.read(self.seal)['results']), 2)
        self.assertFalse((self.execution/'grok/launched.json').exists())
        self.assertEqual(self.read(self.execution/'grok/entry.json')['status'], 'failed')

    def test_codex_quota_exhaustion_does_not_launch_correction(self):
        needle = "mode=os.environ.get('MOCK_MODE','success')"
        message = "You’ve hit your usage limit. Try again at 6:33 PM."
        event = dict(type='turn.failed', error=dict(message=message))
        self.assertIn(needle, self.fake.read_text())
        self.fake.write_text(self.fake.read_text().replace(needle, f'print({json.dumps(event)!r}); sys.exit(1)'))
        self.tick()
        folder = self.execution/'codex'
        state = self.read(folder/'process.json')
        self.assertFalse((folder/'retry-1').exists())
        self.assertFalse(state['retryable'])
        self.assertEqual(state['failure_kind'], 'codex_quota_exhausted')
        self.assertIn('6:33 PM', self.read(folder/'entry.json')['reason'])
        self.assertFalse((self.execution/'dsh/launched.json').exists())

    def test_native_quota_exhaustion_keeps_both_seals_and_skips_remaining_grok(self):
        self.request['tasks'].append(self.control_task)
        self.request_path.write_bytes(runner.encode(self.request))
        needle = "mode=os.environ.get('MOCK_MODE','success')"
        native_error = dict(type='result', subtype='error_during_execution', is_error=True,
                            errors=[{'code':'insufficient_quota'}])
        self.assertIn(needle, self.grok_cli.read_text())
        self.grok_cli.write_text(self.grok_cli.read_text().replace(needle, f'print({json.dumps(native_error)!r}); sys.exit(1)'))
        result = scheduler.tick(self.exchange, self.methods, execute=True, clis=self.clis,
                                timeout=15, runtime_config=self.config, max_concurrency=1)
        self.assertEqual(result['failures'], [])
        failed, skipped = result['supplement_failures']
        self.assertEqual((failed['status'], skipped['status']), ('failed', 'skipped_quota_exhausted'))
        for row in (failed, skipped):
            self.assertEqual(row['failure_kind'], 'grok_quota_exhausted')
            seal = self.seal.with_name(self.request['batch_id'] + '-' + row['task_id'] + '.json')
            self.assertEqual([r['generator'] for r in self.read(seal)['results']], ['codex','dsh'])
            self.assertFalse((self.run/'execution'/row['task_id']/'grok-review-comparison.json').exists())
        attempt = self.run/'execution'/failed['task_id']/'grok'
        self.assertTrue((attempt/'launched.json').is_file())
        self.assertFalse(self.read(attempt/'process.json')['retryable'])
        self.assertFalse((attempt/'retry-1').exists())
        self.assertFalse((self.run/'execution'/skipped['task_id']/'grok/launched.json').exists())
        receipt = self.read(self.methods/failed['manifest'])['results'][0]
        self.assertEqual((receipt['status'], receipt['report'], receipt['price_map']), ('failed', None, None))
        self.assertIn('grok_quota_exhausted', receipt['reason'])
        self.assertEqual(self.tick()['supplement_failures'], [])

    def test_quota_on_correction_preserves_failed_first_attempt(self):
        needle = "mode=os.environ.get('MOCK_MODE','success')"
        first_failure = "mode='missing_evidence_binding'"
        respond = ("if 'retry-1' in str(Path.cwd()) or any('retry-1' in arg for arg in sys.argv):\n"
                   " print(json.dumps({'type':'result','is_error':True,'errors':['usage_pool_exhausted']})); sys.exit(1)\n"
                   + first_failure)
        self.grok_cli.write_text(self.grok_cli.read_text().replace(needle, respond))
        result = self.tick()
        self.assertEqual(result['failures'], [])
        self.assertEqual(result['supplement_failures'][0]['failure_kind'], 'grok_quota_exhausted')
        first = self.execution/'grok'
        self.assertIn('shared evidence SHA256', self.read(first/'entry.json')['reason'])
        retry = self.read(first/'retry-1/process.json')
        self.assertEqual((retry['attempt'], retry['failure_kind'], retry['retryable']), (2, 'grok_quota_exhausted', False))
        self.assertFalse((first/'retry-1/accepted.json').exists())
        self.assertEqual([r['generator'] for r in self.read(self.seal)['results']], ['codex', 'dsh'])

    def test_quota_classification_uses_provider_errors(self):
        folder = self.root/'grok-error'
        folder.mkdir()
        stream = folder/'events.jsonl'
        stderr = folder/'stderr.log'
        for ev, message, code, expected in (
                ({'type':'result','is_error':True,'errors':[{'error':{'code':'insufficient_credits'}}]}, '', 0, True),
                ({'type':'error','error':{'message':"You've reached your weekly usage limit"}}, '', 1, True),
                ({'type':'result','is_error':True,'result':'429 rate limit exceeded; retry after 5s'}, '', 1, False),
                ({'type':'result','is_error':True,'result':'tokens per minute quota exhausted'}, '', 1, False),
                ({'type':'system','subtype':'api_error','error':{'type':'usage_pool_exhausted'}}, '', 1, True),
                ({'type':'result','is_error':True,'result':'You hit your free usage limit.'}, '', 0, True),
                ({'type':'assistant','error':'free_usage_exhausted'}, '', 1, True),
                ({'type':'assistant','message':'insufficient_quota'}, '', 1, False),
                ({'type':'user','content':'account is out of credits'}, '', 1, False),
                ({}, 'API error: the team has no credits left', 1, True),
                ({'type':'result','is_error':True}, 'Grok: usage balance exhausted', 0, True),
                ({'type':'result','is_error':False,'subtype':'success','result':'quota exhausted'}, 'no credits left', 1, False)):
            with self.subTest(ev=ev, stderr=message):
                stream.write_text(json.dumps(ev))
                stderr.write_text(message)
                self.assertEqual(research_grok_draft.quota_exhausted(folder, code), expected)

    def test_failed_dsh_skips_supplement(self):
        with patch.dict(os.environ, {'MOCK_PARALLEL_FAIL':self.task_id + ':dsh'}):
            self.tick()
        self.assertEqual(self.read(self.execution/'dsh/retry-1/entry.json')['status'], 'failed')
        self.assertEqual(self.read(self.execution/'grok-review-route.json')['status'], 'incomplete_pair')
        self.assertFalse((self.execution/'grok/launched.json').exists())

    def test_recovered_dsh_can_trigger_once_after_incomplete_pair(self):
        with patch.dict(os.environ, {'MOCK_PARALLEL_FAIL':self.task_id + ':dsh'}):
            self.tick()
        initial = (self.execution/'grok-review-route.json').read_bytes()
        base = self.seal.read_bytes()
        intent = recovery.prepare([self.seal], self.exchange, self.methods, authorization='offline recovery',
                                  authorized_at=runner.stamp(), max_attempts=1, timeout_seconds=10)
        recovery.execute(intent, self.exchange, self.methods, cli=self.clis['dsh'])
        result = self.tick()
        self.assertEqual(result['supplement_failures'], [])
        updated = self.read(self.execution/'grok-review-recovered-route.json')
        self.assertEqual((updated['policy'], updated['reasons']), (review.PRICE_POLICY_V2, ['t1_gap_gt_10pct']))
        compare = self.read(self.execution/'grok-review-comparison.json')
        self.assertEqual(compare['seal_sha256'], updated['seal_sha256'])
        self.assertEqual(compare['formal_seats'], ['codex','dsh'])
        self.assertEqual(base, self.seal.read_bytes())
        self.assertEqual(initial, (self.execution/'grok-review-route.json').read_bytes())
        trace = self.read(self.trace)
        self.tick()
        self.assertEqual(trace, self.read(self.trace))

    def test_failed_codex_never_launches_grok(self):
        with patch.dict(os.environ, {'MOCK_PARALLEL_FAIL':self.task_id + ':codex'}):
            self.tick()
        self.assertFalse((self.execution/'grok/launched.json').exists())
        self.assertEqual(self.read(self.execution/'grok-review-route.json')['status'], 'incomplete_pair')

    def test_frozen_pair_does_not_gain_supplement_after_config_change(self):
        old = dict(self.config, active={k:v for k,v in self.config['active'].items() if k != 'grok'})
        runner.prepare_request(self.request_path, self.methods, runtime_config=old)
        self.tick()
        self.assertFalse((self.execution/'grok').exists())
        with self.assertRaisesRegex(ValueError, 'not planned'):
            runner.run_batch(self.request_path, self.methods, generator='grok', cli=str(self.grok_cli),
                             runtime_config=self.config)
        with self.assertRaisesRegex(ValueError, 'unsupported generator'):
            exchange.validate_generators(['codex','dsh','grok'], exchange.REQUEST_SCHEMA_V2)

    def test_changed_codex_source_blocks_manual_grok_before_claim(self):
        runner.prepare_request(self.request_path, self.methods, runtime_config=self.config)
        runner.run_batch(self.request_path, self.methods, generator='codex', cli=self.clis['codex'], timeout=10)
        source = self.execution/'codex/runner/shared-evidence/sources/original.txt'
        source.chmod(0o644)
        source.write_text('changed after Codex acceptance')
        result = runner.run_batch(self.request_path, self.methods, generator='grok', cli=self.clis['grok'], timeout=10)
        row = self.read(result)['results'][0]
        self.assertEqual(row['status'], 'failed')
        self.assertIn('hash mismatch', row['reason'])
        self.assertFalse((self.execution/'grok/launched.json').exists())

    def test_invalid_grok_report_retries_with_same_dependency_and_preserves_seats(self):
        self.grok_cli.write_text(self.grok_cli.read_text().replace(
            "mode=os.environ.get('MOCK_MODE','success')", "mode='missing_evidence_binding'"))
        result = self.tick()
        self.assertEqual(result['failures'], [])
        self.assertEqual(len(result['supplement_failures']), 1)
        for attempt in (self.execution/'grok', self.execution/'grok/retry-1'):
            entry = self.read(attempt/'entry.json')
            self.assertEqual((entry['status'], entry['price_map']), ('failed', None))
            self.assertIn('shared evidence SHA256', entry['reason'])
        first = self.read(self.execution/'grok/process.json')
        retry = self.read(self.execution/'grok/retry-1/process.json')
        self.assertEqual(first['shared_evidence_dependency_sha256'], retry['shared_evidence_dependency_sha256'])
        self.assertEqual({r['generator'] for r in self.read(self.seal)['results']}, {'codex', 'dsh'})

    def test_scope_and_monitoring_diagnostics_cover_each_affected_row(self):
        constraints = [
            dict(id='both', action='freeze', scope=['add'], status='blocking', lifecycle='runtime'),
            dict(id='credit', action='eligibility', scope=['entry'], status='unknown', lifecycle='persistent'),
        ]
        monitoring = [
            dict(id='credit', kind='add_constraint', state='triggered'),
            dict(id='loss', kind='add_constraint', state='triggered'),
            dict(id='ratio', kind='thesis_invalidation', state='watching'),
            dict(id='news', kind='general', state='unknown'),
        ]
        issues = research_control_links.draft_errors(constraints, monitoring)
        self.assertEqual(len(issues), 5)
        for marker in ('both): global', 'both): active research restrictions', 'credit): monitoring state', 'credit): monitoring kind', 'loss'):
            self.assertTrue(any(marker in issue for issue in issues), issues)
        constraints[0]['scope'].append('entry')
        constraints[0]['lifecycle'] = 'persistent'
        constraints[1].update(scope=['add'], status='blocking')
        constraints.append(dict(id='loss', action='eligibility', scope=['add'], status='blocking', lifecycle='persistent'))
        self.assertEqual(research_control_links.draft_errors(constraints, monitoring), [])
        monitoring[0]['state'] = 'cleared'
        constraints[1]['status'] = 'clear'
        self.assertIn('cleared monitoring requires evidence', research_control_links.draft_errors(constraints, monitoring)[0])

    def test_grok_rejects_unsuccessful_or_nonterminal_receipts(self):
        folder = self.root
        args = dict(type='result', subtype='success', is_error=False, structured_output={'status':'completed'})
        for stream in ([dict(type='system')], [dict(args, is_error=True)], [dict(args, structured_output=None)],
                       [args, dict(type='assistant')]):
            (folder/'events.jsonl').write_bytes(b''.join(json.dumps(e).encode()+b'\n' for e in stream))
            with self.subTest(stream=stream), self.assertRaises(ValueError):
                runner.provider_receipt(folder, 'grok')

    def grok_first(self):
        self.config['research_order'] = 'grok_first'
        for cli in (self.fake, self.dsh_cli):
            cli.write_text(cli.read_text().replace('codex-then-dsh-evidence/v1', 'codex-then-grok-evidence/v1'))
        self.config['profiles'][-1]['tools'] = dict(assembly='local-draft/v1',
            routing=review.POLICY, pricing='reviewed-quotes/v2')

    def test_grok_permissions_cannot_be_supplied_through_model_options(self):
        self.grok_first()
        profile = self.config['profiles'][-1]
        for key, value in [('model', '--always-approve'), ('effort', '--allow')]:
            main = dict(profile['models']['main'], **{key: value})
            invalid = dict(profile, models=dict(profile['models'], main=main))
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'CLI options'):
                runner.command('grok', 'grok', self.execution/'grok', self.methods, invalid)

    def test_grok_approval_needs_stock_profile_and_verified_launch_directory(self):
        self.grok_first()
        profile = self.config['profiles'][-1]
        folder = self.execution.resolve()/'grok'
        workspace = folder/'stock-workspace'
        (workspace/'agent').mkdir(parents=True)
        (folder/'input.json').write_text('{}')

        def mode(cwd, profile=profile, folder=folder):
            args = runner.command('grok', 'grok', folder, self.methods, profile, workdir=cwd)
            self.assertEqual(args.count('--permission-mode'), 1)
            self.assertEqual(args[args.index('--sandbox') + 1], 'workspace')
            self.assertEqual(args[args.index('--permission-mode') + 1], 'auto')
            self.assertNotIn('--always-approve', args)
            self.assertNotIn('bypassPermissions', args)
            return [args[i+1] for i, flag in enumerate(args) if flag == '--allow']

        expected = ['Edit(agent/grok-draft.json)', 'Bash(shasum -a 256 agent/grok-draft.json)']
        self.assertEqual(mode(workspace), expected)
        self.assertEqual(mode(None), [])
        self.assertEqual(mode(workspace, dict(profile, tools={'assembly': 'local-draft/v1'})), [])
        legacy = dict(profile, tools={'assembly': 'local-draft/v1', 'routing': 'base-divergence/v2'})
        self.assertEqual(mode(workspace, legacy), [])
        recovery = folder/'recovery'
        (recovery/'stock-workspace/agent').mkdir(parents=True)
        (recovery/'input.json').write_text('{}')
        self.assertEqual(mode(recovery/'stock-workspace', folder=recovery), expected)
        fake = self.run/'loose/grok/stock-workspace'
        (fake/'agent').mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, 'isolated Grok stock workspace'):
            mode(fake, folder=fake.parent)
        draft = workspace/'agent/grok-draft.json'
        draft.write_text('occupied')
        with self.assertRaisesRegex(ValueError, 'isolated Grok stock workspace'):
            mode(workspace)
        draft.unlink()
        draft.symlink_to(folder/'input.json')
        with self.assertRaisesRegex(ValueError, 'isolated Grok stock workspace'):
            mode(workspace)
        draft.unlink()
        with self.assertRaisesRegex(ValueError, 'isolated Grok stock workspace'):
            mode(self.methods.resolve())
        other = self.methods.resolve()/'output/runs/futures/grok/stock-workspace'
        other.mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, 'isolated Grok stock workspace'):
            mode(other, folder=other.parent)
        (workspace/'agent').rmdir()
        workspace.rmdir()
        workspace.symlink_to(other, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'isolated Grok stock workspace'):
            mode(workspace)

    def test_grok_first_config_and_frozen_order(self):
        self.grok_first()
        raw = self.request_path.read_bytes()
        with self.assertRaises(ValueError):
            runtime.validate_config(dict(self.config, research_order='typo'))
        with self.assertRaises(ValueError):
            runtime.validate_config(dict(self.config, active={g:v for g,v in self.config['active'].items() if g!='grok'}))
        runner.prepare_request(self.request_path, self.methods, runtime_config=self.config)
        self.config['research_order'] = 'dsh_first'
        runner.prepare_request(self.request_path, self.methods, runtime_config=self.config)
        self.assertEqual(scheduler.evidence_consumers(self.run, self.request, raw), ('grok','dsh'))
        self.assertEqual(runtime.build_plan(self.request, raw, self.config)['schema_version'],
                         runtime.SUPPLEMENT_PLAN_SCHEMA)

    def quota_cli(self):
        self.grok_first()
        self.write_quota_cli()

    def write_quota_cli(self):
        self.grok_cli.write_text("""#!/usr/bin/env python3
import sys,json
if '--help' in sys.argv:
 for flag in '--single --allow --permission-mode --sandbox --no-memory --no-plan --rules --output-format --session-id --resume'.split():
  print('  '+flag)
 sys.exit()
print(json.dumps(dict(type='result', subtype='error_during_execution', is_error=True, errors=[dict(code='insufficient_quota')])))
sys.exit(1)
""")

    def test_replaying_quota_failure_does_not_suppress_fresh_grok_launches(self):
        self.quota_cli()
        self.assertEqual(self.tick()['failures'], [])
        quota = scheduler.GrokQuota()
        entry = dict(task_id=self.task_id, request=str(self.request_path),
                     batch_id=self.request['batch_id'], budget_date=self.day)
        status, receipt = scheduler.run_provider_entry(
            entry, 'grok', self.request, self.request_path.read_bytes(), self.run, self.methods,
            self.clis, 15, Event(), grok_quota=quota, supplement=False)
        self.assertEqual(status, 'failed')
        self.assertEqual(receipt['failure_kind'], research_grok_draft.QUOTA_EXHAUSTED)
        self.assertFalse(quota.is_set())

    def test_grok_first_recovers_frozen_substitution_after_switch(self):
        self.quota_cli()
        dispatch = scheduler.run_provider_entry

        def interrupt(entry, generator, *args, **kwargs):
            if generator == 'dsh':
                raise RuntimeError('interrupted before DSH launch')
            return dispatch(entry, generator, *args, **kwargs)

        with patch.object(scheduler, 'run_provider_entry', side_effect=interrupt):
            self.assertTrue(self.tick()['failures'])
        proof = self.execution/'quota-fallback.json'
        self.assertTrue(proof.is_file())
        self.config['research_order'] = 'dsh_first'
        self.clis['grok'] = '/missing-grok'
        self.assertEqual(self.tick()['failures'], [])
        self.assertEqual(self.read(self.seal)['quota_fallback'], self.read(proof))
        self.assertTrue((self.execution/'dsh/accepted.json').is_file())
        self.assertFalse((self.execution/'grok/retry-1').exists())
        proof.write_text('{}')
        with self.assertRaises(ValueError):
            review.seals.load_base(self.seal, self.methods, self.exchange)

    def test_grok_first_requires_accepted_codex_before_either_consumer(self):
        self.quota_cli()
        with patch.dict(os.environ, {'MOCK_PARALLEL_FAIL': self.task_id + ':codex'}):
            self.assertTrue(self.tick()['failures'])
        for generator in ('grok', 'dsh'):
            self.assertFalse((self.execution/generator/'launched.json').exists())
        self.assertFalse((self.execution/'quota-fallback.json').exists())
        self.assertEqual(self.read(self.execution/'dsh-review-route.json')['status'], 'incomplete_pair')

    def test_grok_first_rate_limit_is_not_quota(self):
        self.quota_cli()
        self.grok_cli.write_text(self.grok_cli.read_text().replace('insufficient_quota', 'HTTP 429 per minute'))
        self.assertEqual(self.tick()['failures'], [])
        self.assertTrue((self.execution/'grok/retry-1/launched.json').is_file())
        self.assertTrue((self.execution/'dsh/accepted.json').exists())
        proof = self.read(self.seal)['quota_fallback']
        self.assertEqual(proof['kind'], 'grok_attempts_exhausted')
        self.assertEqual(set(review.seals.load_base(self.seal, self.methods, self.exchange)['documents']), {'codex','dsh'})
        (self.execution/'grok/process.json').write_text('{}')
        with self.assertRaises(ValueError):
            review.seals.load_base(self.seal, self.methods, self.exchange)

    def test_partial_after_grok_and_dsh_failure(self):
        self.quota_cli()
        self.grok_cli.write_text(self.grok_cli.read_text().replace('insufficient_quota', 'bad delivery'))
        with patch.dict(os.environ, {'MOCK_PARALLEL_FAIL': self.task_id + ':dsh'}):
            result = self.tick()
        self.assertEqual(result['partial_successes'][0]['missing'], ['dsh'])
        self.assertEqual(set(review.seals.load_base(self.seal, self.methods, self.exchange)['documents']), {'codex'})

    def test_collect_d5_earnings_risk_and_r14_together(self):
        rule = dict(id='D5:repair', stage='deepening', action='freeze', scope=['entry','add'],
                    lifecycle='persistent', status='blocking', reason='D5')
        draft = dict(audit=dict(constraints=[rule], risks=[dict(id='X', owner='margin')],
                         valuation_review=dict(neutral_review=dict(risk_pricing=[]))),
                     earnings=dict(forecasts=[{},{}], forecast_gap='gap'),
                     r14=dict(stress_test='unknown', constraint_ids=['D5:repair']))
        errors = research_control_links.draft_errors([rule], []) + research_control_links.cross_checks(draft)
        for key in ('clearance.stage', 'forecast_gap', 'risk_pricing', 'R14'):
            self.assertIn(key, ' '.join(errors))

    def test_attempt_exhaustion_is_per_listing_and_survives_restart(self):
        self.quota_cli()
        self.grok_cli.write_text(self.grok_cli.read_text().replace('insufficient_quota', 'bad response'))
        self.request['tasks'].append(self.control_task)
        self.request_path.write_bytes(runner.encode(self.request))
        plans = dict(execute=True, clis=self.clis, timeout=15, runtime_config=self.config, max_concurrency=1)
        result = scheduler.tick(self.exchange, self.methods, **plans)
        self.assertEqual(result['failures'], [])
        self.assertEqual(result['used'], 2)
        self.assertEqual(len(list(self.run.glob('execution/*/grok/retry-1/launched.json'))), 2)
        self.assertEqual(len(list(self.run.glob('execution/*/dsh/accepted.json'))), 2)
        trace = self.read(self.trace)
        self.tick()
        self.assertEqual(self.read(self.trace), trace)

    def test_grok_first_quota_substitutes_and_skips_later_launches(self):
        self.quota_cli()
        self.request['tasks'].append(self.control_task)
        self.request_path.write_bytes(runner.encode(self.request))
        result = scheduler.tick(self.exchange, self.methods, execute=True, clis=self.clis,
                                timeout=15, runtime_config=self.config, max_concurrency=1)
        self.assertEqual(result['failures'], [])
        self.assertEqual(result['used'], 2)
        self.assertEqual(len(list(self.run.glob('execution/*/grok/launched.json'))), 1)
        self.assertEqual(len(list(self.run.glob('execution/*/dsh/accepted.json'))), 2)
        self.assertFalse(list(self.run.glob('execution/*/*/retry-1/launched.json')))
        for task in self.request['tasks']:
            path = self.seal.with_name(self.request['batch_id'] + '-' + task['task_id'] + '.json')
            ctx = review.seals.load_base(path, self.methods, self.exchange)
            self.assertEqual(set(ctx['documents']), {'codex','dsh'})
            self.assertTrue(ctx['seal']['quota_fallback'])
            self.assertFalse(list(path.parent.glob(path.stem + '-*pricing.json')))
        trace = self.read(self.trace)
        self.tick()
        self.assertEqual(trace, self.read(self.trace))

    def test_coze_discovers_ordered_pair_but_not_pricing_supplements(self):
        self.quota_cli()
        # Use the low valuation case for Codex so its audited P1 is 10 instead of 12.
        source = self.fake.read_text().replace("'p1':{'base':12}", "'p1':{'base':10}")
        self.fake.write_text(source.replace("audit=audit_for(doc)",
                                            "audit=audit_for(doc)\naudit['p1_basis']['base']='low'"))
        self.assertEqual(self.tick()['failures'], [])
        cutoff = self.request['created_at']
        coze.atomic(self.methods/'config/coze_events.json', dict(schema_version='coze-events-config/v1',
            enabled=True, dispatch_enabled=False, not_before=cutoff, recovery_interval_seconds=3600))
        for third in ('grok', 'dsh'):
            coze.atomic(self.seal.with_stem(self.seal.stem + '-' + third + '-pricing'),
                        dict(schema_version='research-sealed-' + third + '-pricing/v1'))
        with self.subTest('events'):
            self.assertEqual(events.reconcile(self.methods), dict(repaired=1, errors=[]))
            self.assertEqual(events.enqueue(self.seal, self.methods), recovery.sha(self.seal))
        result = coze.scan(self.methods, self.exchange, self.root/'mail', cutoff)
        self.assertEqual(result['errors'], [])
        self.assertEqual([r['p1'] for r in result['intents']], [dict(codex=10, dsh=12)])
        damaged = dict(self.read(self.seal), quota_fallback=None)
        self.seal.write_bytes(runner.encode(damaged))
        result = coze.scan(self.methods, self.exchange, self.root/'mail', cutoff)
        self.assertEqual(result['intents'], [])
        self.assertEqual(len(result['errors']), 1)

    def publication_collision(self):
        self.quota_cli()
        write = runner.write_new

        def collide(path, raw):
            if path.as_posix().endswith('/codex/runner/research-validation.json'):
                path.write_text('{}')
            write(path, raw)

        with patch.object(runner, 'write_new', side_effect=collide):
            self.assertTrue(self.tick()['failures'])
        self.assertFalse((self.execution/'grok/launched.json').exists())
        self.assertTrue((self.execution/'codex/candidate-result.json').exists())

    def test_ordered_publication_restores_only_verified_codex(self):
        self.publication_collision()
        original = self.seal.read_bytes()
        seal = self.read(self.seal)
        folder = self.execution/'codex'
        candidate = self.read(folder/'candidate-result.json')['results'][0]
        target = self.methods/candidate['report']['path']

        def restore():
            return recovery.restore_publication(self.seal, self.exchange, self.methods, authorization='offline')

        for changed in (dict(execution_plan_sha256='0'*64), dict(quota_fallback={}),
                        dict(results=seal['results'][:1])):
            self.seal.write_bytes(runner.encode(dict(seal, **changed)))
            with self.assertRaises(ValueError):
                restore()
            self.assertFalse(target.exists())
        self.seal.write_bytes(original)
        evidence = folder/'runner/shared-evidence/bundle.json'
        frozen = evidence.read_bytes()
        evidence.chmod(0o600)
        evidence.write_bytes(frozen + b' ')
        with self.assertRaisesRegex(ValueError, 'bundle hash'):
            restore()
        self.assertFalse(target.exists())
        evidence.write_bytes(frozen)
        evidence.chmod(0o444)
        with patch.object(runner, 'run_provider', side_effect=AssertionError('unexpected launch')):
            wrapper = restore()
            self.assertEqual(restore(), wrapper)
        self.assertEqual(self.seal.read_bytes(), original)
        self.assertEqual(recovery.sha(target), candidate['report']['sha256'])
        context = review.seals.load_base(wrapper, self.methods, self.exchange)
        self.assertEqual(set(context['documents']), {'codex'})
        self.assertEqual(context['entries']['grok']['status'], 'failed')
        self.assertEqual(context['entries']['codex'], candidate)
        self.assertFalse(coze.eligible(context))
        saved = self.read(wrapper)
        private = self.methods/saved['recovery_seal']['path']
        self.assertEqual(self.read(private)['results'][1], seal['results'][1])
        with self.assertRaises(ValueError):
            review.seals.load_original_base(private, self.methods, self.exchange)
        for changed in (dict(execution_plan_sha256='0'*64), dict(quota_fallback={}), dict(recovered_generators=['dsh'])):
            wrapper.write_bytes(runner.encode(dict(saved, **changed)))
            with self.assertRaises(ValueError):
                recovery.load_supplement(wrapper, self.methods, self.exchange)

    def test_grok_first_agreement(self):
        self.grok_first()
        self.clis['dsh'] = '/missing-dsh'  # No preflight or launch unless required.
        self.assembled_round()
        with patch.object(coze, 'divergent', wraps=coze.divergent) as compare:
            result = coze.scan(self.methods, self.exchange, self.root/'mail', self.request['created_at'])
            self.assertEqual(result, dict(intents=[], errors=[]))
            compare.assert_called_once_with(12, 12)
        context = review.seals.load_base(self.seal, self.methods, self.exchange)
        self.assertEqual(set(context['documents']), {'codex','grok'})
        self.assertFalse((self.execution/'dsh/launched.json').exists())
        with self.assertRaisesRegex(ValueError, 'divergent'):
            runner.run_provider(self.run, self.request, self.request_path.read_bytes(), self.task, 'dsh',
                                str(self.dsh_cli), self.methods, 15, Event())
        self.assertFalse((self.execution/'dsh/launched.json').exists())

    def test_grok_first_disagreement_and_replay(self):
        self.grok_first()
        self.assembled_round(diverge=True)
        context = review.seals.load_base(self.seal, self.methods, self.exchange)
        self.assertEqual(set(context['documents']), {'codex','grok'})
        wrapper = self.seal.with_stem(self.seal.stem+'-dsh-pricing')
        parent, pricing = review.load_pricing(wrapper, self.methods, self.exchange)
        self.assertEqual(parent, self.seal.resolve())
        for field in pricing['fields'].values():
            self.assertEqual(set(field['quotes']), {'codex','grok','dsh'})
            self.assertEqual(field['method'], 'median')
        self.assertEqual(self.read(self.execution/'dsh/runner/evidence-dependency.json'),
                         self.read(self.execution/'grok/runner/evidence-dependency.json'))
        original = self.read(self.seal)
        # An earlier failed attempt cannot hide a successful correction.
        failed = self.execution/'grok/queue-result.json'
        stale = dict(original['results'][1], manifest=str(failed.relative_to(self.methods)),
                     manifest_sha256=review.seals.sha(failed.read_bytes()))
        self.seal.write_bytes(runner.encode(dict(original, results=[original['results'][0], stale])))
        with self.assertRaisesRegex(ValueError, 'terminal'):
            review.seals.load_base(self.seal, self.methods, self.exchange)
        # DSH has a valid result but only as third reviewer in this batch.
        legacy = {k: original[k] for k in review.seals.BASE_KEYS}
        legacy['schema_version'] = 'research-sealed/v2'
        third = self.execution/'dsh/queue-result.json'
        legacy['results'] = [original['results'][0], dict(generator='dsh', actual_model=None,
            manifest=str(third.relative_to(self.methods)), manifest_sha256=review.seals.sha(third.read_bytes()))]
        self.seal.write_bytes(runner.encode(legacy))
        with self.assertRaisesRegex(ValueError, 'version'):
            review.seals.load_base(self.seal, self.methods, self.exchange)
        self.seal.write_bytes(runner.encode(dict(original, execution_plan_sha256='0'*64)))
        with self.assertRaises(ValueError):
            review.seals.load_base(self.seal, self.methods, self.exchange)

    def test_missing_capital_inputs_are_reported_together(self):
        row = dict(opening=185952, capex=None, da=None, other=7511, closing=193463)
        bridge = dict(status='approximate', rows=[row])
        draft = dict(audit=dict(valuation_review=dict(neutral_review=dict(capital_bridge=bridge))))
        def check():
            return research_control_links.cross_checks(draft)
        message = ' '.join(check())
        for term in ('capex', 'da', 'unavailable', 'rows'):
            self.assertIn(term, message)
        bridge.update(status='unavailable')
        self.assertTrue(check())
        bridge.update(rows=[])
        self.assertFalse(check())
        bridge.update(status='approximate', rows=[dict(row, capex=0, da=0)])
        self.assertFalse(check())
        for invalid in (True, '0'):
            bridge['rows'][0]['capex'] = invalid
            self.assertTrue(check())
        draft['audit']['valuation_review']['neutral_review']['capital_bridge'] = [row]
        self.assertIn('capital_bridge', ' '.join(check()))

    def test_historical_correction_requires_explicit_matching_date(self):
        check = recovery._check_correction_date
        check('2026-12-12', '2026-12-12', None)
        check('2026-12-12', '2026-12-16', '2026-12-12')
        for explicit in (None, '2026-12-13'):
            with self.assertRaises(ValueError):
                check('2026-12-12', '2026-12-16', explicit)
        with self.assertRaises(ValueError):
            check('2026-12-17', '2026-12-16', '2026-12-17')

    def test_isolated_correction_keeps_original_and_reports_review(self):
        with self.assertRaises(recovery.CorrectionNeedsReview) as raised:
            self.corrected_round(isolate=True, rollover=True)
        self.assertIn('-r2.md', raised.exception.report)
        self.assertFalse(list(self.seal.parent.glob('*-recovery-*.json')))
        self.assertFalse((self.execution/'grok/recovery/recovered-seal.json').exists())
        self.assertEqual(set(review.seals.load_base(self.seal, self.methods, self.exchange)['documents']), {'codex'})
        base = recovery.load_base(self.seal, self.methods, self.exchange)
        with self.assertRaises(recovery.CorrectionNeedsReview):
            recovery.grok_correction(base, self.methods)
        (self.methods/raised.exception.report).write_text('changed')
        with self.assertRaises(ValueError) as damaged:
            recovery.grok_correction(base, self.methods)
        self.assertNotIsInstance(damaged.exception, recovery.CorrectionNeedsReview)

    def prepare_correction(self):
        self.grok_first()
        dispatch = scheduler.run_provider_entry

        def legacy(*args, **kwargs):
            status, receipt = dispatch(*args, **kwargs)
            if args[1] == 'grok':
                # The pre-fallback scheduler sealed the failed second attempt.
                receipt.pop('failure_kind')
                receipt.pop('reason')
            return status, receipt

        with patch.object(scheduler, 'run_provider_entry', side_effect=legacy):
            self.assembled_round(diverge=True, legacy_failure=True)
        self.assertEqual(self.read(self.execution/'dsh-review-route.json')['status'], 'incomplete_pair')
        return dict(seal=self.seal, exchange=self.exchange, methods=self.methods, authorization='offline correction',
                    cli=self.clis['grok'], reviewer_cli=self.clis['codex'], dsh_cli=self.clis['dsh'], timeout=15)

    def corrected_round(self, fallback=False, isolate=False, rollover=False):
        kwargs = self.prepare_correction()
        if fallback:
            (self.root/'deny-tool').touch()
            kwargs['fallback_dsh'] = True
        if isolate:
            from datetime import datetime, timedelta
            from itertools import chain, repeat
            now = runner.stamp()
            tomorrow = (datetime.fromisoformat(now) + timedelta(days=1)).isoformat()
            # Authorize just before midnight, or explicitly correct a past valuation.
            clock = chain([now], repeat(tomorrow)) if rollover else repeat(tomorrow)
            if not rollover:
                kwargs['historical_date'] = self.day
            check = runner.framework_compatibility
            def changed(*args, **kwargs):
                return dict(check(*args, **kwargs), classification='needs_review', needs_review=True)
            with patch.object(runner, 'framework_compatibility', side_effect=changed), \
                    patch.object(runner, 'stamp', side_effect=clock):
                return recovery.correct_grok(**kwargs)
        wrapper = recovery.correct_grok(**kwargs)
        self.assertEqual(wrapper, recovery.correct_grok(**kwargs))
        if fallback:
            self.assertIn('interactive approval', self.read(self.execution/'grok/recovery/process.json')['reason'])
            self.assertTrue((self.execution/'dsh/accepted.json').exists())
            self.assertFalse((self.execution/'dsh-review-recovered-route.json').exists())
            return wrapper
        route = review.live_route(wrapper, self.run, self.request, self.task_id, self.methods)
        self.assertEqual(route['status'], 'triggered')
        self.assertEqual(self.tick()['supplement_failures'], [])
        self.assertTrue((self.execution/'dsh/accepted.json').exists())
        self.assertTrue((self.execution/'dsh-review-recovered-route.json').exists())
        return wrapper

    def test_correction_quota_requires_explicit_dsh_fallback(self):
        kwargs = self.prepare_correction()
        original = self.seal.read_bytes()
        self.write_quota_cli()
        folder = self.execution/'grok/recovery'
        with self.assertRaisesRegex(ValueError, 'grok_quota_exhausted'):
            recovery.correct_grok(**kwargs)
        process = self.read(folder/'process.json')
        self.assertIs(process['retryable'], False)
        self.assertEqual(process['failure_kind'], research_grok_draft.QUOTA_EXHAUSTED)
        self.assertFalse((folder/'dsh-fallback.json').exists())
        self.assertFalse((self.execution/'dsh/launched.json').exists())

        wrapper = recovery.correct_grok(**kwargs, fallback_dsh=True)
        ctx = review.seals.load_base(wrapper, self.methods, self.exchange)
        self.assertEqual(set(ctx['documents']), {'codex', 'dsh'})
        self.assertEqual(ctx['seal']['quota_fallback']['source'],
                         recovery.descriptor(folder/'process.json', self.methods))
        self.assertEqual(original, self.seal.read_bytes())
        self.assertEqual(wrapper, recovery.correct_grok(**kwargs, fallback_dsh=True))

    def test_correction_publication_failure_blocks_dsh_fallback(self):
        kwargs = self.prepare_correction()
        with patch.object(runner, 'publish_pair', side_effect=OSError('publication interrupted')):
            with self.assertRaisesRegex(ValueError, 'Grok correction failed: publication interrupted'):
                recovery.correct_grok(**kwargs, fallback_dsh=True)
        self.assertFalse((self.execution/'grok/recovery/dsh-fallback.json').exists())
        self.assertFalse((self.execution/'dsh/launched.json').exists())

    def test_failed_correction_replaces_only_the_failed_seat(self):
        wrapper = self.corrected_round(fallback=True)
        ctx = review.seals.load_base(wrapper, self.methods, self.exchange)
        self.assertEqual(set(ctx['documents']), {'codex','dsh'})
        self.assertEqual(ctx['seal']['quota_fallback']['kind'], 'grok_correction_failed')
        (self.execution/'grok/recovery/process.json').write_text('{}')
        with self.assertRaises((KeyError, ValueError)):
            review.seals.load_base(wrapper, self.methods, self.exchange)

    def test_correction_only_replaces_failed_seat(self):
        wrapper = self.corrected_round()
        self.assertEqual(set(review.seals.load_base(self.seal, self.methods, self.exchange)['documents']), {'codex'})
        self.assertEqual(set(review.seals.load_base(wrapper, self.methods, self.exchange)['documents']), {'codex','grok'})
        (self.execution/'grok/recovery/intent.json').write_text('{}')
        with self.assertRaises(ValueError):
            review.seals.load_base(wrapper, self.methods, self.exchange)

    def assembled_round(self, diverge=False, legacy_failure=False, note_fixture=None):
        production = runtime.load_config(Path(__file__).resolve().parents[1]/'config/research_runtime.production.json')
        profile_id = production['active']['grok']
        self.config['profiles'][-1] = next(p for p in production['profiles'] if p['profile_id'] == profile_id)
        self.config['active']['grok'] = profile_id
        for profile in self.config['profiles']:
            profile['t1_reviewer'] = dict(model='offline', effort='high')
        # The native read-only review CLI must receive each producer's actual report.
        marker = "payload=sys.stdin.buffer.read()"
        self.assertIn(marker, self.fake.read_text())
        self.fake.write_text(self.fake.read_text().replace(marker, marker + """
if '--ignore-user-config' in args:
 data=json.loads(payload.decode().split('\\n',1)[1])
 seat,report=next(iter(data['reports'].items()))
 assert data['fields']['t1'] > 0 and data['fields']['condition']
 excerpt=next(line.strip() for line in report.splitlines() if len(line.strip()) >= 6)
 verdict=dict(status='holding_return', reason='offline '+seat, citation=excerpt)
 Path(args[args.index('--output-last-message')+1]).write_text(json.dumps(verdict))
 sys.exit(0)
"""))
        self.grok_cli.write_text(r"""#!/usr/bin/env python3
import hashlib, json, re, sys
from pathlib import Path
if '--help' in sys.argv:
    for flag in '--single --allow --permission-mode --sandbox --no-memory --no-plan --rules --output-format --session-id --resume'.split():
        print('  ' + flag)
    sys.exit()
path = Path(re.search(r'写入 (.*?)。', sys.argv[sys.argv.index('--rules') + 1])[1])
retry = '--resume' in sys.argv
session = sys.argv[sys.argv.index('--resume' if retry else '--session-id') + 1]
prompt = sys.stdin.read()
assert Path.cwd().name == 'stock-workspace'
assert sys.argv.count('--permission-mode') == 1
assert sys.argv[sys.argv.index('--permission-mode') + 1] == 'auto'
draft_name = ('retry-1/' if retry else '') + 'agent/grok-draft.json'
assert path == Path(draft_name)
assert 'shasum -a 256 ' + draft_name in sys.argv[sys.argv.index('--rules') + 1]
assert [sys.argv[i+1] for i, f in enumerate(sys.argv) if f == '--allow'] == [
    'Edit(' + draft_name + ')', 'Bash(shasum -a 256 ' + draft_name + ')']
assert sys.argv[sys.argv.index('--sandbox') + 1] == 'workspace'
assert not (Path.cwd()/'execution').exists()
assert not list(Path.cwd().rglob('*-dsh.*'))
assert 'research_trigger' not in prompt and 't1_gap_gt_20pct' not in prompt
assert (Path.cwd()/'evidence/bundle.json').is_file()
assert ('事实包中的已核事实、引句及来源位置' in prompt) == (not retry)
assert 'python3 research_control_links.py' in prompt
import time
fixture = Path(__file__).parent/'draft-fixture.json'
for _ in range(200):
    if fixture.is_file():
        break
    time.sleep(.025)
draft = json.loads(fixture.read_text())
excerpt = b'Independent offline primary excerpt'
Path('new-source.txt').write_bytes(excerpt)
source = dict(path='new-source.txt', sha256=hashlib.sha256(excerpt).hexdigest(),
              quote=excerpt.decode(), as_of='2000-01-01')
draft['r14']['inputs']['exposure']['sources'] = [source]
correcting = Path('previous-draft.json').is_file()
legacy_failure = (fixture.parent/'legacy-failure').exists()
if correcting:
    assert legacy_failure and 'previous-draft.json' in prompt
    if (fixture.parent/'deny-tool').exists():
        print('headless run cannot ask for approval',file=sys.stderr)
        sys.exit(0)
elif retry:
    assert '接续同股原会话' in prompt
    assert all(msg in prompt for msg in ('global restriction must cover entry and add', 'missing_credit', 'missing_loss'))
    assert (path.parents[2]/'agent/grok-draft.json').is_file()
else:
    draft['audit']['constraints'].append(dict(id='scope_test', action='freeze', status='blocking',
                                             scope=['add'], lifecycle='persistent'))
    for ident in ('missing_credit','missing_loss'):
        draft['quote']['monitoring'].append(dict(id=ident, kind='add_constraint', state='triggered'))

if retry and legacy_failure:
    draft['earnings']['forecast_gap'] = 'invalid'
path.write_text(json.dumps(draft))
import subprocess
checked = subprocess.run([sys.executable, 'research_control_links.py', str(path)], capture_output=True, text=True)
if retry and legacy_failure:
    assert checked.returncode != 0
elif retry or correcting:
    assert checked.returncode == 0, checked.stderr
else:
    assert checked.returncode and all(ident in checked.stderr for ident in ('scope_test', 'missing_credit', 'missing_loss'))
print(json.dumps(dict(type='system', subtype='init', session_id=session, model='offline')))
print(json.dumps(dict(type='result', subtype='success', is_error=False, session_id=session,
                      result='GROK_DRAFT_READY ' + hashlib.sha256(path.read_bytes()).hexdigest())))
""")
        if note_fixture:
            self.grok_cli.write_text(self.grok_cli.read_text().replace(
                'assert sys.argv.count', note_fixture + '\nassert sys.argv.count'))
        if legacy_failure:
            (self.root/'legacy-failure').touch()
        with ThreadPoolExecutor(1) as pool:
            future = pool.submit(self.tick)
            accepted_path = self.execution/'codex/accepted.json'
            deadline = time.monotonic() + 10
            while not accepted_path.is_file():
                if future.done():
                    self.fail(str(future.result()))
                self.assertLess(time.monotonic(), deadline)
                time.sleep(.025)
            # Use the existing synthetic, validated fixture as the offline provider's numeric input.
            accepted = self.read(self.execution/'codex/accepted.json')['results'][0]
            doc = self.read(self.methods/accepted['price_map']['path'])
            report = (self.methods/accepted['report']['path']).read_text()
            audit = research_consistency.extract_audit(report)
            card = earnings_scorecard.extract(report)
            shared = self.execution/'codex/runner/shared-evidence/bundle.json'
            draft = dict(bundle_sha256=hashlib.sha256(shared.read_bytes()).hexdigest(),
                         sections=['Offline test evidence'] * 9,
                         quote={k: doc['price_map'][k] for k in ('mode', 'reason', 'p1', 't1')},
                         audit={k: v for k, v in audit.items() if k not in ('schema_version', 'release_all_of', 'identity')},
                         earnings={k: card[k] for k in ('forecasts', 'forecast_gap', 'reviews')},
                         r14=research_acceptance.extract(report)['r14'])
            draft['quote'].update(monitoring=doc['monitoring'],
                                  statuses={k: v['status'] for k, v in doc['research_controls'].items()})
            if diverge:
                draft['quote']['t1']['price_condition'] = '接近V50上沿时复核'
            fixture = self.root/'draft-fixture.json'
            fixture.write_text(json.dumps(draft, default=research_grok_draft.stock_price_map.json_number))
            result = future.result()
        self.assertEqual(result['supplement_failures'], [])
        first = self.execution/'grok'
        if note_fixture:
            self.assertEqual(result['failures'], [])
            final = first/'retry-1' if (first/'retry-1/entry.json').exists() else first
            self.assertEqual(self.read(final/'entry.json')['status'], 'completed')
            return
        retry = first/'retry-1'
        before, after = self.read(first/'process.json'), self.read(retry/'process.json')
        for ident in ('scope_test', 'missing_credit', 'missing_loss'):
            self.assertIn(ident, before['reason'])
        for attempt in (before, after):
            self.assertEqual(attempt['grok_permission_mode_requested'], 'auto')
            self.assertEqual(len(attempt['grok_allow_rules_requested']), 2)
        self.assertFalse(before['grok_context_resumed'])
        self.assertTrue(after['grok_context_resumed'])
        self.assertEqual(before['grok_session_id'], after['grok_session_id'])
        self.assertEqual(before['shared_evidence_dependency_sha256'], after['shared_evidence_dependency_sha256'])
        self.assertNotEqual(before['grok_draft_sha256'], after['grok_draft_sha256'])
        if legacy_failure:
            self.assertIn('forecast_gap', after['reason'])
            self.assertEqual(result['partial_successes'][0]['missing'], ['grok'])
            return
        self.assertGreaterEqual(after['grok_assembly_seconds'], 0)
        self.assertEqual(self.read(retry/'accepted.json')['results'][0]['status'], 'completed')
        self.assertEqual(result['failures'], [])
        return shared, draft, retry, after

    def test_local_assembly_and_scoped_correction_through_scheduler(self):
        self.config['research_order'] = 'dsh_first'
        shared, draft, retry, after = self.assembled_round()
        self.assertEqual([x['generator'] for x in self.read(self.seal)['results']], ['codex', 'dsh'])
        comparison = self.read(self.execution/'grok-review-comparison.json')
        self.assertEqual((comparison['policy'], comparison['reasons']), ('base-divergence/v3', ['t1_gap_gt_20pct']))
        self.assertEqual(comparison['base_seats'], ['codex', 'dsh'])
        wrapper = Path(comparison['pricing_seal'])
        parent, pricing = review.load_pricing(wrapper, self.methods, self.exchange)
        self.assertEqual(parent, self.seal.resolve())
        self.assertEqual(pricing['pricing'], 'reviewed-quotes/v2')
        for seat, attempt in [('codex', self.execution/'codex'), ('dsh', self.execution/'dsh'), ('grok', retry)]:
            delivered = self.read(attempt/'queue-result.json')['results'][0]['t1_review']
            self.assertEqual(delivered['reason'], 'offline ' + seat)
            self.assertEqual(delivered['status'], 'holding_return')
        saved = self.execution/'codex/entry.json'
        original = saved.read_bytes()
        incomplete = self.read(saved)
        del incomplete['t1_review']
        try:
            saved.write_text(json.dumps(incomplete))
            with self.assertRaisesRegex(ValueError, 'required T1 purpose review'):
                scheduler.run_provider_entry(dict(task_id=self.task_id), 'codex', self.request,
                    self.request_path.read_bytes(), self.run, self.methods, self.clis, 15, Event())
        finally:
            saved.write_bytes(original)
        self.assertEqual(set(pricing['fields']), {'p1', 't1'})
        for update in pricing['fields'].values():
            self.assertEqual(update['method'], 'median')
            self.assertEqual(update['value'], sorted(update['quotes'].values())[1])
        self.assertEqual(pricing['fields']['t1']['value'], 24)
        # A directed historical replay binds both the old, published prices
        # and the underlying three reports; it lives outside the watched queue.
        overlay = review.replay_record(parent, self.methods, self.exchange)
        directory = self.methods/'output/price-map-replay'
        directory.mkdir()
        overlay_path = directory/(parent.stem + '-reviewed-replay.json')
        review.record(overlay_path, overlay)
        self.assertEqual(review.load_replay(overlay_path, self.methods, self.exchange)[0], wrapper)
        overlay['fields']['t1']['value'] += 1
        overlay_path.write_bytes(runner.encode(overlay))
        with self.assertRaisesRegex(ValueError, 'differs'):
            review.load_replay(overlay_path, self.methods, self.exchange)

        compatibility_path = retry/'runner/framework-compatibility.json'
        previous_check = compatibility_path.read_bytes()
        previous_process = (retry/'process.json').read_bytes()
        held = dict(self.read(compatibility_path), classification='needs_review', needs_review=True)
        compatibility_path.write_bytes(runner.encode(held))
        (retry/'process.json').write_bytes(runner.encode(dict(after, framework_compatibility='needs_review', needs_review=True)))
        route = review.verify_trigger(self.run, self.request, self.task_id, self.methods)
        self.assertIsNone(review.pricing_record(self.run.resolve(), self.methods.resolve(), route,
                                                 self.request_path, pricing['manifest']))
        with self.assertRaisesRegex(ValueError, 'differs'):
            review.load_pricing(wrapper, self.methods, self.exchange)
        compatibility_path.write_bytes(previous_check)
        (retry/'process.json').write_bytes(previous_process)
        wrapper.write_bytes(runner.encode(dict(pricing, fields={})))
        with self.assertRaisesRegex(ValueError, 'differs'):
            review.load_pricing(wrapper, self.methods, self.exchange)

        # A syntactically valid document can still cite another day's market.
        _, _, _, prepared = runner.verify_prepared(
            self.run, self.request_path.read_bytes(), self.methods, include_supplement=True)
        market = dict(trade_date=self.day.replace('-', ''), latest={'close': 1000})
        wrong_anchor = dict(self.task, data_pack_meta=dict(self.task['data_pack_meta'], market_data=market))
        frozen = prepared[self.task_id, 'grok']
        with self.assertRaisesRegex(ValueError, 'frozen market anchor'):
            research_grok_draft.assemble(retry, self.methods, self.request, wrong_anchor, frozen, shared, draft['bundle_sha256'])

        # The draft renderer must catch the error while it can still return
        # combined corrections to Grok, before the final delivery check.
        probe = self.methods/'offline-probe'
        draft['audit']['constraints'].append(dict(id='D5_DEEPENING', scope=['add'], action='eligibility',
            lifecycle='persistent', status='clear', reason='R21 exit', release_conditions=['company review'],
            clearance=dict(stage='waiting_review', evidence=['R21 exit'])))
        runner.write_new(probe/research_grok_draft.SUBMITTED,
                         json.dumps(draft, default=research_grok_draft.stock_price_map.json_number).encode())
        for marked in (False, True):
            args = (probe, self.methods, self.request, self.task, dict(frozen, d5_instances=marked),
                    shared, draft['bundle_sha256'])
            if marked:
                with self.assertRaisesRegex(ValueError, 'audit: D5 waiting'):
                    research_grok_draft.assemble(*args)
            else:
                research_grok_draft.assemble(*args)

    def test_local_receipt_rejects_missing_draft_mismatched_digest_and_foreign_session(self):
        folder = self.root/'receipt'
        folder.mkdir()
        (folder/'input.json').write_text('{}')
        session = research_grok_draft.session_id(folder)
        def events(observed, digest):
            entries = [dict(type='system', subtype='init', session_id=observed),
                       dict(type='result', subtype='success', is_error=False, session_id=observed,
                            result='GROK_DRAFT_READY ' + digest)]
            (folder/'events.jsonl').write_bytes(b''.join(runner.encode(x).replace(b'\n', b'') + b'\n' for x in entries))
        def submit():
            return research_grok_draft.draft_receipt(folder, runner.write_new, runner.encode)
        events('wrong-session', '0' * 64)
        with self.assertRaisesRegex(ValueError, 'session mismatch'):
            submit()
        with self.assertRaisesRegex(ValueError, 'does not match'):
            research_grok_draft.previous_session(folder)
        events(session, '0' * 64)
        with self.assertRaises(FileNotFoundError):
            submit()
        (folder/'agent').mkdir()
        (folder/research_grok_draft.DRAFT).write_text('{}')
        with self.assertRaisesRegex(ValueError, 'checksum differs'):
            submit()
        self.assertFalse((folder/research_grok_draft.SUBMITTED).exists())
