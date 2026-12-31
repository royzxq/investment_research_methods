import copy
import importlib.util
import json
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest
from unittest.mock import patch
from scripts import stock_framework_bundle as bundle, research_runner as runner
try:
    import test_research_runner as fixtures
except ImportError:
    from tests import test_research_runner as fixtures

ROOT = Path(__file__).resolve().parents[1]
AI_PRIORITY = ROOT.parent/'ai_investment/src/decision/reeval_targets.py'


class FrameworkBundleTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.ResearchRunnerTests('test_whitespace_pack_refused')
        self.fixture.setUp(); self.addCleanup(self.fixture.doCleanups)
        self.root = self.fixture.methods

    def enable_bundle(self):
        for name in bundle.BUNDLE:
            shutil.copyfile(ROOT/'framework'/name, self.root/'framework'/name)

    def prepare(self):
        return runner.prepare_request(self.fixture.request_path, self.root)

    def test_new_snapshot_binds_all_dependencies_and_exact_prompt(self):
        self.enable_bundle(); run = self.prepare()
        hashes, snapshot = runner.snapshot_hashes(run)
        self.assertEqual(set(hashes), set(bundle.BUNDLE))
        self.assertEqual(snapshot['schema_version'], 'stock-framework-snapshot/v4')
        self.assertEqual(runner.delivery_contract(snapshot), runner.NEW_CONTRACT)
        prompt = (run/'execution/SH-600066/codex/prompt.txt').read_text()
        self.assertIn('dividend_report_template.md', prompt)
        self.assertIn('路由变化逐条审议旧控制', prompt)
        self.assertIn('two-price-controls/v10', prompt)
        self.assertIn('JSON仍v4/audit-v7', prompt)
        self.assertNotIn('stock-research-audit/v6', prompt)
        self.assertIn('全部八份冻结哈希', prompt)
        self.assertIn('全部八份框架SHA256', prompt)
        self.assertIn('按主策略读取共享规则、对应正文和适用模板', prompt)
        self.assertNotIn('只使用该目录的 investment_framework_compact.md', prompt)
        self.assertNotIn('两份框架SHA256', prompt)
        self.assertIn('--d5-instances', prompt)
        self.assertIn('少数核心管线的成败会明显改变公司整体估值时', prompt)
        self.assertIn('仅普通策略命中冻结框架的 AI 业务调用条件时', prompt)
        self.assertEqual(snapshot['review_guidance'], 'stock-review-guidance/v2')
        self.assertIn('按主模型原式回代', prompt)
        self.assertIn('逐公司重核48小时', prompt)
        self.assertIn('缺证只列集团情景', prompt)
        self.assertIn('监管下限、公司目标和研究预警线', prompt)
        self.assertIn('每件价差与成本差', prompt)
        runner.verify_prepared(run, (run/'request.json').read_bytes(), self.root)

    def test_review_guidance_is_bound_by_the_existing_prompt_hash(self):
        self.enable_bundle()
        run = self.prepare()
        path = run/'framework-snapshot/manifest.json'
        original = json.loads(path.read_bytes())
        path.chmod(0o644)
        for value in (None, 'stock-review-guidance/v3', False):
            path.write_bytes(runner.encode(dict(original, review_guidance=value)))
            with self.assertRaisesRegex(ValueError, 'unsupported stock review guidance'):
                runner.snapshot_hashes(run)
        path.write_bytes(runner.encode(dict(original, review_guidance='stock-review-guidance/v1')))
        with self.assertRaisesRegex(ValueError, 'prepared prompt mismatch'):
            runner.verify_prepared(run, self.fixture.request_path.read_bytes(), self.root)
        del original['review_guidance']
        path.write_bytes(runner.encode(original))
        with self.assertRaisesRegex(ValueError, 'prepared prompt mismatch'):
            runner.verify_prepared(run, self.fixture.request_path.read_bytes(), self.root)

    def prepare_with_old_guidance(self, version=None):
        self.enable_bundle()
        original = runner.write_framework_snapshot

        def prior_snapshot(run, *args, **kwargs):
            doc = original(run, *args, **kwargs)
            doc.pop('review_guidance')
            if version:
                doc['review_guidance'] = version
            path = run/'framework-snapshot/manifest.json'
            path.chmod(0o644)
            path.write_bytes(runner.encode(doc))
            return doc

        with patch.object(runner, 'write_framework_snapshot', side_effect=prior_snapshot):
            return self.prepare()

    def test_current_methods_before_review_guidance_resume_unchanged(self):
        run = self.prepare_with_old_guidance()
        request, _, packs, inputs = runner.verify_prepared(run, self.fixture.request_path.read_bytes(), self.root)
        task = request['tasks'][0]
        frozen = inputs[task['task_id'], 'codex']
        self.assertIsNone(frozen['review_guidance'])
        self.assertNotIn('定稿复核'.encode(), frozen['prompt'])
        retry = runner.make_prompt(request, task, 'codex', packs[task['task_id']], self.root,
                                   frozen['frameworks'], frozen['targets'], attempt=2, d5_instances=True,
                                   review_guidance=frozen['review_guidance'], single_copy_inputs=True)
        self.assertNotIn('定稿复核'.encode(), retry)
        self.assertEqual(run, self.prepare())

    def route(self, strategy='dividend'):
        return dict(schema_version='stock-research-route/v1', rule='dividend-spread/v1',
            code='600066.SH', valuation_date='2026-10-06', status='classified', strategy=strategy,
            threshold_pp=2, comparison='>', max_age_days=7, spread_pp=3 if strategy=='dividend' else 2,
            trailing_yield=dict(value=5 if strategy=='dividend' else 4, unit='percent', currency='CNY',
                as_of='2026-10-06', basis='gross_ttm', source='https://tushare.pro'),
            government_10y=dict(value=2, unit='percent', currency='CNY', as_of='2026-10-06',
                tenor_years=10, curve_type='government_ytm', source='https://tushare.pro'))

    def test_automatic_dividend_selects_skill_and_recovers_frozen_route(self):
        self.enable_bundle()
        self.fixture.request['tasks'][0]['data_pack_meta']['research_route'] = self.route()
        self.fixture.write_request()
        run = self.prepare()
        prompt = (run/'execution/SH-600066/codex/prompt.txt').read_bytes()
        self.assertIn('使用 dividend-research 技能'.encode(), prompt)
        self.assertIn('除息后剩余价值'.encode(), prompt)
        self.assertNotIn('先按stock_research_common.md的C0和用户持有目的'.encode(), prompt)
        self.assertIn('dividend_report_template.md'.encode(), prompt)
        self.assertNotIn('仅普通策略命中'.encode(), prompt)
        self.assertNotIn('读取本批 drug_pipeline_supplement.md'.encode(), prompt)
        self.assertIn('"threshold_pp": 2'.encode(), prompt)
        runner.verify_prepared(run, (run/'request.json').read_bytes(), self.root)
        self.assertEqual(prompt, (run/'execution/SH-600066/codex/prompt.txt').read_bytes())

    def test_automatic_non_dividend_and_invalid_routes(self):
        self.enable_bundle()
        route = self.route('non_dividend')
        self.fixture.request['tasks'][0]['data_pack_meta']['research_route'] = route
        self.fixture.write_request()
        run = self.prepare()
        prompt = (run/'execution/SH-600066/codex/prompt.txt').read_text()
        self.assertIn('使用 stock-research 技能', prompt)
        self.assertIn('少数核心管线的成败会明显改变公司整体估值时', prompt)
        route['status'] = 'pending'
        self.fixture.write_request()
        with self.assertRaises(ValueError):
            runner.read_request(self.fixture.request_path)

    def test_independent_prompts_keep_dates_and_filings_without_scheduling_or_trade_decisions(self):
        self.enable_bundle()
        task = self.fixture.request['tasks'][0]
        dates = dict(ai_analysis_time='2026-10-05 04:00:00', ai_call_failed_at=None, anchor_date='2026-10-01')
        sell = dict(dates, peak_drawdown_review_required=True, stop_loss_reduced=True, dominant_layer='硬纪律',
                    ai_action='复核', current_observation={'dominant_reason': 'private-sell-reason'},
                    holding_controls={'legacy': 'private-note'}, future_flag='private-flag')
        filing = dict(events={'A:600066:report:20260930': dict(ann_date='20261005', downside={'n_income': -20})})
        evidence = dict(sell_agent=sell, candidate_review=dict(last_review_date='2026-10-05', decision='观察'),
                        earnings_disclosure=copy.deepcopy(filing))
        event = evidence['earnings_disclosure']['events']['A:600066:report:20260930']
        event.update(held_as_of='2026-10-04', future_flag='private-holding')
        event['downside']['action'] = 'private-opinion'
        task['sources'] = list(evidence)
        task['data_pack_meta']['research_trigger'] = dict(evidence=evidence, priority=3, event_key='a'*64)
        self.fixture.write_request()
        original = self.fixture.request_path.read_bytes()
        run = self.prepare()
        request, _, packs, inputs = runner.verify_prepared(run, original, self.root)
        self.assertEqual((run/'request.json').read_bytes(), original)
        for (task_id, seat), frozen in inputs.items():
            retry = runner.make_prompt(request, request['tasks'][0], seat, packs[task_id], self.root,
                                       frozen['frameworks'], frozen['targets'], attempt=2,
                                       decision_review=frozen['decision_review'], single_copy_inputs=True,
                                       review_guidance=frozen['review_guidance'])
            for prompt in (frozen['prompt'], retry):
                self.assertNotIn(b'private-', prompt)
                context = json.loads(prompt.decode().split('上游触发与缺口（待核验，不作事实证明）：\n')[1].splitlines()[0])
                self.assertNotIn('candidate_review_response', context['data_pack_meta'])
                trigger = context['data_pack_meta']['research_trigger']
                self.assertNotIn('priority', trigger)
                self.assertEqual(trigger['evidence'], dict(sell_agent=dates, earnings_disclosure=filing,
                                 candidate_review=dict(last_review_date='2026-10-05')))
        self.assertEqual(request['tasks'][0]['data_pack_meta'], task['data_pack_meta'])

    @unittest.skipUnless(AI_PRIORITY.is_file(), 'requires adjacent AI priority rules')
    def test_drawdown_priority_is_frozen_for_queue_only(self):
        self.enable_bundle()
        ai = runpy.run_path(str(AI_PRIORITY))
        event = dict(peak_drawdown_review_required=True, ai_action='复核', dominant_layer='硬纪律',
                     anchor_date='2026-10-01', stop_loss_reduced=False)
        target = ai['ReevalTarget']('宇通客车', '600066', 'A', ['sell_agent'], '2026-10-06', {'sell_agent': event})
        task = self.fixture.request['tasks'][0]
        task['sources'] = target.sources
        task['data_pack_meta']['research_trigger'] = ai['research_trigger'](target)
        self.fixture.write_request()
        run = self.prepare()
        request, _, _, seats = runner.verify_prepared(run, self.fixture.request_path.read_bytes(), self.root)
        trigger = request['tasks'][0]['data_pack_meta']['research_trigger']
        self.assertEqual(trigger['priority'], 4)
        self.assertEqual(trigger['evidence']['sell_agent'], event)
        for seat in seats.values():
            context = json.loads(seat['prompt'].decode().split('上游触发与缺口（待核验，不作事实证明）：\n')[1].splitlines()[0])
            shown = context['data_pack_meta']['research_trigger']
            self.assertEqual(shown['event_key'], trigger['event_key'])
            self.assertNotIn('priority', shown)
            self.assertEqual(shown['evidence']['sell_agent'], {'anchor_date': event['anchor_date']})

    def test_v1_trigger_projection_round_trips_and_freezes_across_attempts(self):
        self.enable_bundle()
        task = self.fixture.request['tasks'][0]
        task['sources'] = ['candidate_review', 'sell_agent', 'third', 'fourth']
        controls = {'status': 'review', 'items': [{'value': 1, 'scope': ['holding']}]}
        evidence = {
            'candidate_review': dict(holding_controls=controls, review='stock-research-audit/v1'),
            'sell_agent': dict(holding_controls=dict(reversed(list(controls.items()))), review='sell'),
            'third': dict(holding_controls=dict(controls, items=[{'value': True, 'scope': ['holding']}])),
            'fourth': dict(holding_controls=dict(controls, items=[{'value': 1, 'scope': ['entry']}])),
        }
        task['data_pack_meta'].update(research_route=self.route(), research_trigger=dict(evidence=evidence))
        self.fixture.write_request()
        run = self.prepare_with_old_guidance('stock-review-guidance/v1')
        request, _, packs, inputs = runner.verify_prepared(run, self.fixture.request_path.read_bytes(), self.root)
        task = request['tasks'][0]
        frozen = inputs[task['task_id'], 'codex']
        self.assertIs(frozen['single_copy_inputs'], True)
        args = (request, task, 'codex', packs[task['task_id']], self.root, frozen['frameworks'], frozen['targets'])
        route = json.dumps(task['data_pack_meta']['research_route'], ensure_ascii=False)
        old = runner.make_prompt(*args).decode()
        self.assertEqual(old.count(route), 2)
        for prompt in (frozen['prompt'], runner.make_prompt(*args, attempt=2, single_copy_inputs=True,
                                                           d5_instances=frozen['d5_instances'],
                                                           review_guidance=frozen['review_guidance'])):
            text = prompt.decode()
            self.assertEqual(text.count('按主模型原式回代'), 1)
            self.assertIn('全部八份框架SHA256', text)
            self.assertIn('--d5-instances', text)
            self.assertEqual(text.count(route), 1)
            self.assertIn(b'<research_data_pack>\n' + packs[task['task_id']] + b'\n</research_data_pack>', prompt)
            context = json.loads(text.split('上游触发与缺口（待核验，不作事实证明）：\n')[1].splitlines()[0])
            self.assertEqual(context['sources'], task['sources'])
            self.assertEqual(context['holding_controls_from'], {'sell_agent': 'candidate_review'})
            records = context['data_pack_meta']['research_trigger']['evidence']
            self.assertNotIn('holding_controls', records['sell_agent'])
            for target, source in context['holding_controls_from'].items():
                records[target]['holding_controls'] = records[source]['holding_controls']
            self.assertEqual(context['data_pack_meta'], task['data_pack_meta'])
        manifest = run/'framework-snapshot/manifest.json'
        snapshot = json.loads(manifest.read_bytes())
        del snapshot['single_copy_inputs']
        manifest.chmod(0o644)
        manifest.write_bytes(runner.encode(snapshot))
        with self.assertRaisesRegex(ValueError, 'prepared prompt mismatch'):
            runner.verify_prepared(run, self.fixture.request_path.read_bytes(), self.root)

    def test_no_payout_route_can_only_resume_an_existing_frozen_batch(self):
        from scripts import dividend_data as dd
        self.enable_bundle()

        def call(endpoint, params):
            if endpoint == 'daily_basic':
                return [dict(ts_code='600066.SH', trade_date='20261006', dv_ttm=None, close=20)]
            self.assertEqual(endpoint, 'dividend')
            return []

        route = dd.classify('600066.SH', '20261006', self.root/'cache', call)
        self.fixture.request['tasks'][0]['data_pack_meta']['research_route'] = route
        self.fixture.write_request()
        with self.assertRaisesRegex(ValueError, 'pending research_route'):
            self.prepare()

        route.update(rule=dd.NO_CASH_RULE, status='classified', strategy='non_dividend', gaps=[],
                     no_cash_evidence=dict(start_exclusive='2025-10-06', end_inclusive='2026-10-06', cash_events=0))
        self.fixture.write_request()
        with self.assertRaisesRegex(ValueError, 'historical'):
            self.prepare()
        self.assertFalse((self.root/'output/runs').exists())

        # Recreate a batch prepared before the new admission check.
        def validate_legacy(route, code, valuation_date, **kwargs):
            return dd.validate_route(route, code, valuation_date, allow_legacy_no_cash=True)

        with patch.object(runner, 'validate_route', side_effect=validate_legacy):
            run = self.prepare()
        prompt = (run/'execution/SH-600066/codex/prompt.txt').read_bytes()
        self.assertIn('使用 stock-research 技能'.encode(), prompt)
        self.assertIn('未查到现金派息'.encode(), prompt)
        self.assertIn('股息率和利差留空'.encode(), prompt)
        runner.verify_prepared(run, (run/'request.json').read_bytes(), self.root)
        self.assertEqual(self.prepare(), run)

    def test_verified_zero_cash_route_prepares_ordinary_research(self):
        from scripts import dividend_data as dd
        self.enable_bundle()
        code = '600066.SH'

        def call(endpoint, params):
            if endpoint == 'daily_basic':
                return [dict(ts_code=code, trade_date='20261006', dv_ttm=None, close=20)]
            if endpoint == 'dividend':
                return [dict(ts_code=code, ann_date='20260829', div_proc='不分配', cash_div_tax=0)]
            return [{'trade_date': '20261006', 'yield': 1.558}]

        route = dd.classify(code, '20261006', self.root/'cache', call)
        self.fixture.request['tasks'][0]['data_pack_meta']['research_route'] = route
        self.fixture.write_request()
        run = self.prepare()
        prompt = (run/'execution/SH-600066/codex/prompt.txt').read_text()
        self.assertIn('使用 stock-research 技能', prompt)
        self.assertIn('"spread_pp": -1.558', prompt)
        self.assertIn('披露股息率、国债利率、利差', prompt)
        self.assertNotIn('股息率和利差留空', prompt)
        runner.verify_prepared(run, (run/'request.json').read_bytes(), self.root)

    def test_automatic_route_refuses_legacy_two_file_bundle(self):
        self.fixture.request['tasks'][0]['data_pack_meta']['research_route'] = self.route()
        self.fixture.write_request()
        with self.assertRaisesRegex(ValueError, 'full strategy framework bundle'):
            self.prepare()

    def test_legacy_pair_snapshot_and_prompt_remain_v1(self):
        run = self.prepare(); hashes, snapshot = runner.snapshot_hashes(run)
        self.assertEqual(set(hashes), set(bundle.CORE))
        self.assertEqual(snapshot['schema_version'], runner.SNAPSHOT_SCHEMA)
        prompt = (run/'execution/SH-600066/codex/prompt.txt').read_text()
        self.assertNotIn('本批采用股票策略拆分依赖包', prompt)

    def test_v3_recovery_keeps_its_seven_files_and_original_prompt(self):
        old = ROOT / 'research/investment/weekly/2026-11-20/evidence/investment-2026-11-20-handoff-methods'
        for name in bundle.AI_BUNDLE:
            shutil.copyfile(old/name, self.root/'framework'/name)
        run = self.prepare()
        hashes, snapshot = runner.snapshot_hashes(run)
        self.assertEqual(snapshot['schema_version'], runner.AI_SNAPSHOT_SCHEMA)
        self.assertEqual(set(hashes), set(bundle.AI_BUNDLE))
        path = run/'execution/SH-600066/codex/prompt.txt'
        prompt = path.read_bytes()
        self.assertIn('全部七份冻结哈希'.encode(), prompt)
        self.assertNotIn(bundle.PIPELINE_SUPPLEMENT.encode(), prompt)
        self.enable_bundle()
        runner.verify_prepared(run, (run/'request.json').read_bytes(), self.root)
        self.assertEqual(path.read_bytes(), prompt)

    def test_pre_marker_v4_v11_replays_original_prompt_after_upgrade(self):
        old = ROOT / 'research/investment/weekly/2026-12-06/evidence/investment-2026-12-06-handoff-methods'
        for name in bundle.BUNDLE:
            shutil.copyfile(old/name, self.root/'framework'/name)
        run = self.prepare()
        folder = run/'execution/SH-600066/codex'
        before = {name: (folder/name).read_bytes() for name in ('prompt.txt', 'input.json')}
        self.assertIn('两份框架SHA256'.encode(), before['prompt.txt'])
        self.assertNotIn(b'--d5-instances', before['prompt.txt'])
        self.enable_bundle()
        _, _, _, inputs = runner.verify_prepared(run, (run/'request.json').read_bytes(), self.root)
        self.assertFalse(inputs['SH-600066', 'codex']['d5_instances'])
        self.assertEqual({name: (folder/name).read_bytes() for name in before}, before)

    def test_early_v2_snapshot_keeps_original_rule_bytes_after_scope_migration(self):
        old = ROOT / 'research/investment/weekly/2026-11-17/evidence/investment-2026-11-17-handoff-r2-methods'
        for name in bundle.STRATEGY_BUNDLE:
            shutil.copyfile(old/name, self.root/'framework'/name)
        with patch.object(runner, 'NEW_CONTRACT', runner.AVAILABILITY_CONTRACT):
            run = self.prepare()
        hashes, snapshot = runner.snapshot_hashes(run)
        self.assertEqual(snapshot['schema_version'], 'stock-framework-snapshot/v2')
        self.assertEqual(runner.delivery_contract(snapshot), runner.AVAILABILITY_CONTRACT)
        before = (run/'execution/SH-600066/codex/prompt.txt').read_bytes()
        self.assertIn(b'audit-v6', before)
        self.assertNotIn(b'two-price-controls/v10', before)
        self.assertNotIn(bundle.AI_SUPPLEMENT.encode(), before)
        self.assertIn('全部六份冻结哈希'.encode(), before)
        self.enable_bundle()
        runner.verify_prepared(run, (run/'request.json').read_bytes(), self.root)
        self.assertEqual(before, (run/'execution/SH-600066/codex/prompt.txt').read_bytes())
        for name in bundle.STRATEGY_BUNDLE:
            self.assertEqual((run/'framework-snapshot'/name).read_bytes(), (old/name).read_bytes())
        self.assertEqual(runner.framework_compatibility(run, self.root, hashes,
                         '2026-10-06')['classification'], 'needs_review')

    def test_new_dependencies_are_not_implicitly_read_by_old_resume(self):
        run = self.prepare(); before = (run/'execution/SH-600066/codex/prompt.txt').read_bytes()
        self.enable_bundle()
        runner.verify_prepared(run, (run/'request.json').read_bytes(), self.root)
        self.assertEqual(before, (run/'execution/SH-600066/codex/prompt.txt').read_bytes())
        hashes, _ = runner.snapshot_hashes(run)
        result = runner.framework_compatibility(run, self.root, hashes, '2026-10-06')
        self.assertTrue(result['needs_review'])

    def test_dependency_changed_without_resigning_cannot_prepare(self):
        self.enable_bundle()
        path = self.root/'framework/stock_research_common.md'; path.write_text(path.read_text()+'changed')
        with self.assertRaisesRegex(ValueError, 'dependency hash'): self.prepare()

    def test_missing_dependency_cannot_prepare(self):
        self.enable_bundle(); (self.root/'framework/dividend_report_template.md').unlink()
        with self.assertRaises(OSError): self.prepare()

    def test_supplement_is_frozen_and_cannot_be_substituted_or_downgraded(self):
        self.enable_bundle()
        run = self.prepare()
        for name in (bundle.AI_SUPPLEMENT, bundle.PIPELINE_SUPPLEMENT):
            with self.subTest(supplement=name):
                live = self.root / 'framework' / name
                live.write_text('changed after preparation')
                runner.verify_prepared(run, (run/'request.json').read_bytes(), self.root)
                with self.assertRaisesRegex(ValueError, name):
                    bundle.capture(live.parent)
                shutil.copyfile(ROOT/'framework'/name, live)
        manifest = run/'framework-snapshot/manifest.json'
        document = json.loads(manifest.read_bytes())
        manifest.chmod(0o644)
        for version in (runner.AI_SNAPSHOT_SCHEMA, runner.BUNDLE_SNAPSHOT_SCHEMA, [], {}):
            with self.subTest(version=version):
                document['schema_version'] = version
                manifest.write_text(json.dumps(document))
                with self.assertRaisesRegex(ValueError, 'manifest'):
                    runner.snapshot_hashes(run)

    def test_tampered_frozen_dependency_or_omission_rejected(self):
        self.enable_bundle(); run = self.prepare()
        path = run/'framework-snapshot/dividend_framework.md'
        path.chmod(0o644); path.write_text('changed')
        with self.assertRaisesRegex(ValueError,'mismatch'): runner.snapshot_hashes(run)
        shutil.copyfile(ROOT/'framework/dividend_framework.md', path)
        manifest = run/'framework-snapshot/manifest.json'; manifest.chmod(0o644)
        doc=json.loads(manifest.read_text()); doc['frameworks'].pop('dividend_framework.md')
        manifest.write_text(json.dumps(doc))
        with self.assertRaisesRegex(ValueError,'manifest'): runner.snapshot_hashes(run)

    def test_resigned_shared_change_is_method_change_not_state_only(self):
        self.enable_bundle(); run = self.prepare(); hashes, _ = runner.snapshot_hashes(run)
        path = self.root/'framework/stock_research_common.md'; path.write_text(path.read_text()+'\nMethod changed.\n')
        bundle.sync(self.root)
        result = runner.framework_compatibility(run, self.root, hashes, '2026-10-06')
        self.assertEqual(result['classification'], 'needs_review')

    def test_bundle_cannot_downgrade_to_legacy_contract(self):
        self.enable_bundle(); run = self.prepare()
        manifest = run/'framework-snapshot/manifest.json'; manifest.chmod(0o644)
        doc=json.loads(manifest.read_text()); doc['delivery_contract']=runner.OLD_TWO_PRICE_CONTRACT
        doc['research_validation']='stock-research-audit/v2'; manifest.write_text(json.dumps(doc))
        with self.assertRaisesRegex(ValueError,'current frozen delivery'): runner.snapshot_hashes(run)

    def test_dependency_markers_must_agree_and_cannot_duplicate(self):
        self.enable_bundle(); contents=bundle.capture(self.root/'framework')
        contents[bundle.CORE[1]] = b'legacy'
        with self.assertRaisesRegex(ValueError,'closure'): bundle.validate(contents)
        raw=(self.root/'framework'/bundle.CORE[0]).read_bytes()
        with self.assertRaisesRegex(ValueError,'one'): bundle.dependency_map(raw+raw)

    def test_maintenance_freeze_and_validation_include_dependency_closure(self):
        from scripts import investment_maintenance as maintenance
        self.enable_bundle()
        methods = maintenance.freeze_methods(self.root, '2026-11-17')
        maintenance._method_pair(self.root, methods)
        folder = (self.root / methods['canonical']['path']).parent
        self.assertEqual({p.name for p in folder.iterdir()}, set(bundle.BUNDLE))
        (folder/'stock_research_common.md').unlink()
        with self.assertRaises(OSError): maintenance._method_pair(self.root, methods)

    def test_recovery_copies_full_bundle_and_never_live_changes(self):
        self.enable_bundle()
        request = self.fixture.request
        request['schema_version'] = 'stock-research-request/v2'
        request['generators'] = ['dsh']
        self.fixture.write_request()
        config = runner.research_runtime.load_config()
        profile = runner.research_runtime.default_profile('dsh')
        config['profiles'].append(profile); config['active']['dsh'] = profile['profile_id']
        run = runner.prepare_request(self.fixture.request_path, self.root, runtime_config=config)
        parent, _, packs = runner.read_request(run/'request.json')
        child = copy.deepcopy(parent); child['batch_id'] = 'b' * 32
        raw = runner.encode(child)
        changed = self.root/'framework/dividend_framework.md'
        changed.write_text('live method must not enter recovery')
        hashes, snapshot, files = runner._recovery_inputs(child, raw, packs, run, self.root)
        self.assertEqual(set(hashes), set(bundle.BUNDLE))
        for name in bundle.BUNDLE:
            self.assertEqual(files[name], (run/'framework-snapshot'/name).read_bytes())
        self.fixture.request_path.write_bytes(raw)
        recovered = runner.prepare_recovery_request(self.fixture.request_path, run, self.root)
        prompt = (recovered/'execution/SH-600066/dsh/prompt.txt').read_text()
        self.assertIn('全部八份框架SHA256', prompt)
        self.assertIn('--d5-instances', prompt)

    def test_future_default_does_not_invalidate_frozen_bundle_contract(self):
        self.enable_bundle(); run = self.prepare()
        with patch.object(runner, 'NEW_CONTRACT', dict(prompt_template='future-default')):
            _, snapshot = runner.snapshot_hashes(run)
            self.assertEqual(runner.delivery_contract(snapshot), runner.FORECAST_CONTRACT)

    def test_adopted_bundle_mirror_survives_removing_live_maintenance(self):
        self.enable_bundle()
        self.fixture.make_handoff()
        run = self.prepare()
        _, snapshot = runner.snapshot_hashes(run)
        self.assertIsNotNone(snapshot['maintenance'])
        copied = {Path(item['original_path']).name for item in snapshot['maintenance']['sources']}
        self.assertTrue(set(bundle.BUNDLE) <= copied)
        shutil.rmtree(self.root/'research')
        runner.verify_prepared(run, (run/'request.json').read_bytes(), self.root)

    def test_compatible_v2_handoff_dependencies_survive_in_current_mirror(self):
        old = ROOT / 'research/investment/weekly/2026-11-18/evidence/investment-2026-11-18-handoff-methods'
        for name in bundle.STRATEGY_BUNDLE:
            shutil.copyfile(old/name, self.root/'framework'/name)
        prior, reports = self.fixture.make_handoff()
        review = dict(methods=json.loads(prior.read_bytes())['methods'], status='adopted',
                      reason='Reviewed fixture methods', review=reports['change_decision'])
        self.enable_bundle()
        self.fixture.make_handoff(revision=2, supersedes=[prior.stem], compatibility=[review])
        run = self.prepare()
        shutil.rmtree(self.root/'research')
        runner.verify_prepared(run, (run/'request.json').read_bytes(), self.root)
