"""Offline integration through the actual stock queue and its immutable artifacts."""
import json
import hashlib
import os
import unittest
from threading import Event
from unittest.mock import patch

import test_research_grok as fixtures
from scripts import research_runtime as runtime, research_grok_review as routing
from scripts import research_synthesis_review as panel, research_paths


class SynthesisTests(unittest.TestCase):
    def setUp(self):
        self.f = f = fixtures.GrokSupplementTests()
        self.addCleanup(f.doCleanups)
        f.setUp()
        f.grok_first()
        f.fake.write_text(f.fake.read_text().replace('--approve-for-me', r'--model\n  --approve-for-me'))
        f.config['synthesis'] = runtime.SYNTHESIS
        for profile in f.config['profiles']:
            profile['t1_reviewer'] = dict(model='offline', effort='high')
            if profile['producer'] == 'codex':
                profile['models']['main'] = dict(model='offline', effort='high')
        self.mode = 'none'
        self.triage = 0

    def test_policy_is_frozen_and_cannot_downgrade_or_mix_with_dsh_first(self):
        f = self.f
        raw = f.request_path.read_bytes()
        plan = runtime.build_plan(f.request, raw, f.config)
        self.assertEqual(plan['schema_version'], runtime.SYNTHESIS_PLAN_SCHEMA)
        for k, v in (('research_order','dsh_first'), ('synthesis','bad')):
            with self.assertRaises(ValueError):
                runtime.validate_config(dict(f.config, **{k: v}))
        with self.assertRaises(ValueError):
            runtime.validate_plan(dict(plan, schema_version=runtime.ORDERED_PLAN_SCHEMA), f.request, raw)
        f.config.pop('synthesis')
        old = runtime.build_plan(f.request, raw, f.config)
        self.assertEqual(old['schema_version'], runtime.ORDERED_PLAN_SCHEMA)
        self.assertNotIn('synthesis', old)
        self.assertEqual(runtime.validate_plan(plan, f.request, raw), plan)

    def test_focused_review_policy_only_marks_new_v5_plans(self):
        f = self.f
        raw = f.request_path.read_bytes()
        old = runtime.build_plan(f.request, raw, f.config)
        self.assertNotIn('triage', old)
        current = runtime.build_plan(f.request, raw, dict(f.config, synthesis=runtime.BRIEF))
        self.assertEqual(current['triage'], runtime.FOCUSED_REVIEW)
        legacy = dict(current)
        legacy.pop('triage')
        self.assertEqual(runtime.validate_plan(legacy, f.request, raw), legacy)
        for invalid in [dict(old, triage=runtime.FOCUSED_REVIEW), dict(current, triage='wrong')]:
            with self.assertRaises(ValueError):
                runtime.validate_plan(invalid, f.request, raw)

    def stub_review(self, fields, reports, *args, **kwargs):
        if 'signals' not in fields:
            return self.collect(fields, reports, *args, **kwargs)
        self.triage += 1
        self.assertFalse(self.f.seal.exists())
        self.assertEqual(set(reports), {'A','B'})
        citations = {k:next(line.strip()[:100] for line in text.splitlines()
                            if len(line.strip()) >= 8 and '〔' not in line) for k, text in reports.items()}
        review = dict(reason='需核实现金流覆盖' if self.mode!='none' else '差异可由原文核实',
                      citations=citations, question='经营现金是否足以覆盖扩产需求？' if self.mode!='none' else '')
        if kwargs.get('output_schema'):
            kind = getattr(self, 'kind', {'none':'resolved', 'counter':'counter', 'independent':'rebuild'}[self.mode])
            return dict(review, kind=kind, target='holding' if self.mode!='none' else 'none',
                        test='从半年报扣除新增应付款，现金不足则复核持有逻辑' if self.mode!='none' else '')
        return dict(review, mode=self.mode)

    def scheduled_round(self, *, diverge=False):
        from scripts import research_synthesis as synthesis
        from test_research_synthesis_report import draft_fixture
        f = self.f
        self.collect = panel.research_quote_review.collect_review
        def generate(run, methods, request, task_id, prompt, *args):
            self.assertFalse(f.seal.exists())
            draft = draft_fixture(methods, run, task_id, prompt)
            with patch.object(synthesis.report, '_run_cli', return_value=draft):
                return original(run, methods, request, task_id, prompt, *args)
        original = synthesis.report.generate
        with patch.object(panel.research_quote_review, 'collect_review', side_effect=self.stub_review), \
             patch.object(synthesis.report, 'generate', side_effect=generate):
            f.assembled_round(diverge=diverge, note_fixture=getattr(self,'note_fixture',None))
        self.assertEqual(self.triage, 1)
        self.assertEqual(list(f.seal.parent.glob('*.json')), [f.seal])
        with patch.object(panel, 'review', side_effect=AssertionError), \
             patch.object(synthesis.report, 'generate', side_effect=AssertionError):
            parent, wrapper = synthesis.load_synthesis(f.seal, f.methods, f.exchange)
        self.assertEqual(wrapper, f.read(f.seal))
        self.assertEqual(wrapper['schema_version'], synthesis.BRIEF_SCHEMA if runtime.brief_enabled(f.config) else synthesis.SCHEMA)
        self.assertEqual(parent.parent.parent, (f.execution/'synthesis').resolve())
        self.assertIn('/synthesis/', wrapper['final']['report']['path'])
        self.assertNotEqual(wrapper['final']['report'], f.read(f.execution/'codex/entry.json')['report'])
        self.assertEqual(research_paths.latest_synthesis('SH', '600066', f.day, f.methods, exchange=f.exchange),
                         f.methods.resolve()/wrapper['final']['price_map']['path'])
        self.assertIsNone(research_paths.latest_synthesis('SH', '600066', '2001-01-01',
                                                         f.methods, exchange=f.exchange))
        return parent, wrapper

    def enable_briefs(self):
        self.f.config['synthesis'] = runtime.BRIEF
        emit = r"""
import hashlib
body, meta = prompt.splitlines()[-2:]
note = json.loads(body)
assert '独立补充研究' in prompt and 'research_control_links.py' not in prompt
source = b'Additional source for independent review.'
evidence = Path('agent/evidence/1.txt')
evidence.write_bytes(source)
for key in ('conclusion','assumptions','alternative','counterevidence','impact','uncertainty'):
    note[key] = '独立核查经营现金与收入的匹配程度 ' + key + ' F1'
note['evidence'] = ['F1',dict(path=str(evidence),sha256=hashlib.sha256(source).hexdigest(),
                        quote=source.decode(),as_of='2000-01-01',url='https://issuer.example/file',locator='p.3')]
if note['valuation'] is not None:
    note['valuation'].update(low=15,base=22,high=25,calculation='中性每股盈利2元乘11倍')
path.write_text(json.dumps(note))
checksum = hashlib.sha256(path.read_bytes()).hexdigest()
"""
        self.note_fixture = emit + """
print(json.dumps(dict(type='system', subtype='init', session_id=session, model='offline')))
print(json.dumps(dict(type='result',subtype='success',is_error=False,session_id=session,
                      result='GROK_DRAFT_READY ' + checksum)))
sys.exit()
"""
        cli = self.f.dsh_cli
        script = cli.read_text()
        start = script.index('capture=io.StringIO()')
        end = script.index('session=', start)
        script = script[:start] + """
prompt=sys.stdin.read()
path=Path('agent/note.json')
""" + emit + """
identity = json.loads(meta.split(' ',1)[1])
receipt = dict(identity, status='completed',summary=checksum,reason=None,report_path=None,price_map_path=None)
result=dict(structured_output=receipt)
success=True
""" + script[end:]
        cli.write_text(script)

    def test_notes_are_private_bound_evidence_without_quotes(self):
        from scripts import research_synthesis as synthesis
        self.enable_briefs()
        self.mode = 'counter'
        f = self.f
        parent, wrapper = self.scheduled_round()
        self.assertEqual(set(wrapper['briefs']), {'grok','dsh'})
        self.assertEqual(f.read(f.methods/wrapper['route']['path'])['price_signal'], 'not_applicable')
        for name, ref in wrapper['briefs'].items():
            entry = f.read(f.execution/name/'entry.json')
            self.assertEqual(entry['brief'], ref)
            self.assertIsNone(entry['price_map'])
            self.assertNotIn('t1_review', entry)
        index = next((f.execution/'synthesis/decision').glob('attempt-*/stock-workspace/evidence/r14/index.json'))
        self.assertEqual(len([r for r in f.read(index) if r['field']=='supplement']), 2)
        original = f.methods/wrapper['briefs']['grok']['path']
        original.write_bytes(original.read_bytes() + b' ')
        with self.assertRaises(ValueError):
            synthesis.load_synthesis(f.seal, f.methods, f.exchange)

    def test_material_risk_note_upgrades_to_full_grok_report(self):
        from textwrap import indent
        self.enable_briefs()
        before, ack = self.note_fixture.split("print(json.dumps(dict(type='system'",1)
        self.note_fixture = """
if retry:
    assert '升级完整独立研究' in prompt and 'agent/grok-draft.json' in prompt
    assert '九节补充投研' in prompt and '升级完整研究' in prompt
    fixture = Path(__file__).parent/'draft-fixture.json'
    path.write_bytes(fixture.read_bytes())
    checksum = hashlib.sha256(path.read_bytes()).hexdigest()
else:
""" + indent(before.replace("path.write_text(json.dumps(note))", """note['checks']['entry']='escalate'
path.write_text(json.dumps(note))"""),'    ') + "print(json.dumps(dict(type='system'" + ack
        f = self.f
        _, wrapper = self.scheduled_round()
        self.assertEqual(wrapper['briefs'], {})
        original = f.read(f.execution/'grok/entry.json')
        self.assertIn('升级完整研究', original['reason'])
        final = f.read(f.execution/'grok/retry-1/entry.json')
        self.assertIsNotNone(final['price_map'])
        self.assertIn('t1_review', final)
        usage = f.read(f.methods/'output/audits/investment'/f.day/'token-usage'/(f.run.name+'.json'))
        self.assertEqual(usage['by_stage']['independent']['attempts'], 2)

    def escalated_dsh_round(self):
        from textwrap import indent
        f = self.f
        cli = f.dsh_cli
        full = cli.read_text()
        self.enable_briefs()
        self.mode = 'independent'
        note = cli.read_text().replace("path.write_text(json.dumps(note))",
            "note['checks']['entry']='escalate'\npath.write_text(json.dumps(note))")
        prefix, rest = note.split('prompt=sys.stdin.read()', 1)
        body, suffix = rest.split("session='session-offline-dsh'", 1)
        retry = full[full.index('capture=io.StringIO()'):full.index("session='session-offline-dsh'")]
        retry += """
assert '完成回执的两个字段' in delivery
out = result['structured_output']
out['price_map_path'] = out['report_path']
"""
        cli.write_text(prefix + "if folder.name == 'retry-1':\n" + indent(retry, '    ') +
                       "else:\n" + indent('prompt=sys.stdin.read()' + body, '    ') +
                       "session='session-offline-dsh'" + suffix)
        return self.scheduled_round()[1]

    def test_dsh_escalation_duplicate_report_path_uses_only_frozen_price_file(self):
        from scripts import research_synthesis as synthesis
        f = self.f
        wrapper = self.escalated_dsh_round()
        attempt = f.execution/'dsh/retry-1'
        original = f.read(attempt/'cli-receipt.json')
        self.assertEqual(f.read(attempt.parent/'process.json')['brief_outcome'], 'risk_check')
        self.assertEqual(f.read(attempt/'process.json')['prior_note_sha256'],
                         hashlib.sha256((attempt.parent/'stock-workspace/agent/note.json').read_bytes()).hexdigest())
        targets = f.read(attempt/'targets.json')
        self.assertEqual(original['price_map_path'], targets['report_path'])
        audit = attempt/'runner/receipt-path-correction.json'
        self.assertEqual(f.read(attempt/'process.json')['receipt_correction_sha256'],
                         hashlib.sha256(audit.read_bytes()).hexdigest())
        self.assertEqual(f.read(audit)['corrected'], dict(original, price_map_path=targets['price_map_path']))
        entry = wrapper['third_entry']
        self.assertEqual(entry['price_map']['path'], targets['price_map_path'])
        self.assertEqual(entry['t1_review'], f.read(attempt/'runner/t1-review.json'))
        self.assertEqual(set(wrapper['briefs']), {'grok'})
        inputs = attempt/'input.json'
        raw = inputs.read_bytes()
        inputs.write_text(json.dumps(dict(f.read(inputs), targets={})))
        with self.assertRaisesRegex(ValueError, 'DSH correction does not match frozen inputs'):
            synthesis.load_synthesis(f.seal, f.methods, f.exchange)
        inputs.write_bytes(raw)
        audit.write_bytes(audit.read_bytes() + b' ')
        with self.assertRaisesRegex(ValueError, 'DSH receipt correction mismatch'):
            synthesis.load_synthesis(f.seal, f.methods, f.exchange)

    def test_note_recovery_preserves_original_failure_and_requires_exhausted_retry(self):
        from scripts import research_runner as runner, research_synthesis as synthesis
        self.enable_briefs()
        self.mode = 'independent'
        f = self.f
        cli = f.dsh_cli
        cli.write_text(cli.read_text().replace(" + key + ' F1'", " + key")
                       .replace("['F1',dict(path=", "['F1']*41+[dict(path="))
        _, wrapper = self.scheduled_round()
        folder = f.execution/'dsh'
        result = folder/'note-recovery'
        (result/'runner').mkdir(parents=True)
        for name in ['entry.json','accepted.json','queue-result.json','runner/framework-compatibility.json',
                     'runner/evidence-citations.json']:
            if (folder/name).is_file():
                (folder/name).rename(result/name)
        original = f.read(folder/'process.json')
        failed = dict(original, status='failed', reason='missing or excessive evidence', retryable=True)
        for key in ['framework_compatibility','needs_review']:
            failed.pop(key)
        entry = dict(f.read(result/'entry.json'), status='failed', reason=failed['reason'])
        entry.pop('brief')
        (folder/'process.json').write_bytes(runner.encode(failed))
        (folder/'entry.json').write_bytes(runner.encode(entry))
        def failed_manifest(row):
            return runner.encode(runner.manifest(f.request, f.request_path.read_bytes(), [row]))
        (folder/'queue-result.json').write_bytes(failed_manifest(entry))
        (result/'process.json').write_bytes(runner.encode(dict(original, original_process_sha256=runner.sha(runner.encode(failed)))))
        retry = folder/'retry-1'
        retry.mkdir()
        retry_proc = dict(failed, attempt=2, exit_code=1, reason='max-tokens', retryable=False)
        retry_proc.pop('brief_mode')
        retry_row = dict(entry, reason=retry_proc['reason'])
        (retry/'process.json').write_bytes(runner.encode(retry_proc))
        (retry/'entry.json').write_bytes(runner.encode(retry_row))
        (retry/'queue-result.json').write_bytes(failed_manifest(retry_row))
        events = [dict(type='session', sessionId='session-offline'), dict(type='status', phase='turn_start', turn=1),
                  dict(type='status', phase='turn_end', turn=1, reason=dict(kind='max-tokens')),
                  dict(type='final', text='unfinished')]
        (retry/'events.jsonl').write_text('\n'.join(map(json.dumps, events)))
        wrapper['supplement']['manifest'] = (result/'queue-result.json').relative_to(f.methods).as_posix()
        f.seal.write_bytes(runner.encode(wrapper))
        self.assertEqual(synthesis.load_synthesis(f.seal, f.methods, f.exchange)[1], wrapper)
        for path, edit in [(retry/'process.json', dict(task_id='SZ-000001')),
                           (retry/'process.json', dict(execution_plan_sha256='a'*64)),
                           (retry/'queue-result.json', dict(request_sha256='b'*64)),
                           (folder/'queue-result.json', dict(request_sha256='c'*64))]:
            raw = path.read_bytes()
            path.write_bytes(runner.encode(dict(f.read(path), **edit)))
            with self.subTest(path=path, edit=edit), self.assertRaises(ValueError):
                synthesis.load_synthesis(f.seal, f.methods, f.exchange)
            path.write_bytes(raw)
        (retry/'events.jsonl').write_text('\n'.join(map(json.dumps, events)).replace('max-tokens','completed'))
        with self.assertRaisesRegex(ValueError, 'exhausted retry'):
            synthesis.load_synthesis(f.seal, f.methods, f.exchange)

    def test_continuation_binds_original_exhaustion_session_and_review(self):
        import shutil
        from scripts import research_runner as runner, research_synthesis as synthesis
        f = self.f
        wrapper = self.escalated_dsh_round()
        retry = f.execution/'dsh/retry-1'
        resumed = retry/'continuation'
        # Build two consecutive turns from the same offline CLI fixture.
        for path in list(retry.iterdir()):
            dst = resumed/path.name
            if path.is_dir():
                shutil.copytree(path, dst)
            else:
                dst.parent.mkdir(exist_ok=True)
                shutil.copyfile(path, dst)
        log = retry/'events.jsonl'
        (retry/'accepted.json').unlink()
        events = [json.loads(line) for line in log.read_bytes().splitlines()]
        for event in events:
            if 'turn' in event:
                event['turn'] = 2
        (resumed/'events.jsonl').write_text('\n'.join(map(json.dumps, events)))
        session = events[0]['sessionId']
        history = next((retry/'dsh-sessions').glob('*/*/session.v4.jsonl'))
        history.write_bytes(history.read_bytes().splitlines(keepends=True)[0])
        events[1]['turn'] = events[2]['turn'] = 1
        events[2]['reason']['kind'] = 'max-tokens'
        events[3]['text'] = ''
        log.write_text('\n'.join(map(json.dumps, events)))
        process = f.read(retry/'process.json')
        failed = dict(process, status='failed', exit_code=1, reason='max-tokens')
        entry = dict(wrapper['third_entry'], status='failed', reason=failed['reason'], report=None, price_map=None)
        entry.pop('t1_review')
        (retry/'entry.json').write_bytes(runner.encode(entry))
        (retry/'queue-result.json').write_bytes(runner.encode(dict(f.read(retry/'queue-result.json'), results=[entry])))
        (retry/'process.json').write_bytes(runner.encode(failed))
        process.update(original_process_sha256=runner.sha(runner.encode(failed)),
                       original_events_sha256=runner.sha(log.read_bytes()), resume_session_id=session,
                       original_session_sha256=runner.sha(history.read_bytes()))
        (resumed/'process.json').write_bytes(runner.encode(process))
        citations = resumed/'runner/evidence-citations.json'
        if not citations.exists():
            citations.write_bytes(runner.encode(dict(status='not_exercised', report_sha256=wrapper['third_entry']['report']['sha256'])))
        wrapper['supplement']['manifest'] = (resumed/'queue-result.json').relative_to(f.methods).as_posix()
        f.seal.write_bytes(runner.encode(wrapper))
        self.assertEqual(synthesis.load_synthesis(f.seal, f.methods, f.exchange)[1], wrapper)
        stream = resumed/'events.jsonl'
        original = stream.read_bytes()
        stream.write_bytes(original.replace(b'"turn": 2', b'"turn": 1'))
        with self.assertRaises(ValueError):
            synthesis.load_synthesis(f.seal, f.methods, f.exchange)
        stream.write_bytes(original)
        for path in [log, history, resumed/'runner/t1-review.json', citations]:
            raw = path.read_bytes()
            path.write_bytes(b'{}')
            with self.subTest(path=path.name), self.assertRaises(ValueError):
                synthesis.load_synthesis(f.seal, f.methods, f.exchange)
            path.write_bytes(raw)

    def test_recovered_dsh_manifest_requires_the_original_path_only_failure(self):
        from scripts import research_runner as runner, research_synthesis as synthesis
        f = self.f
        wrapper = self.escalated_dsh_round()
        attempt = f.execution/'dsh/retry-1'
        recovery = attempt/'receipt-recovery'
        (recovery/'runner').mkdir(parents=True)
        for path in ('accepted.json', 'entry.json', 'queue-result.json', 'runner/receipt-path-correction.json',
                     'runner/framework-compatibility.json'):
            (attempt/path).rename(recovery/path)
        # Simulate the old runner, which saved a terminal failure before T1.
        process = f.read(attempt/'process.json')
        failure = dict(process, status='failed', reason='research receipt price_map_path mismatch')
        for key in ('receipt_correction_sha256', 'framework_changed_during_run', 'framework_compatibility', 'needs_review'):
            failure.pop(key)
        failed = dict(wrapper['third_entry'], status='failed', reason=failure['reason'], report=None, price_map=None)
        failed.pop('t1_review')
        (attempt/'entry.json').write_bytes(runner.encode(failed))
        (attempt/'queue-result.json').write_bytes(runner.encode(dict(f.read(recovery/'queue-result.json'), results=[failed])))
        (attempt/'process.json').write_bytes(runner.encode(failure))
        process['original_process_sha256'] = runner.sha(runner.encode(failure))
        (recovery/'process.json').write_bytes(runner.encode(process))
        wrapper['supplement']['manifest'] = str((recovery/'queue-result.json').relative_to(f.methods))
        f.seal.write_bytes(runner.encode(wrapper))
        self.assertEqual(synthesis.load_synthesis(f.seal, f.methods, f.exchange)[1], wrapper)
        prior = attempt/'queue-result.json'
        raw = prior.read_bytes()
        prior.write_bytes(runner.encode(dict(f.read(prior), request_sha256='0'*64)))
        with self.assertRaisesRegex(ValueError, 'request bytes mismatch'):
            synthesis.load_synthesis(f.seal, f.methods, f.exchange)
        prior.write_bytes(raw)
        (attempt/'process.json').write_bytes(runner.encode(dict(failure, exit_code=1)))
        with self.assertRaisesRegex(ValueError, 'DSH recovery does not match'):
            synthesis.load_synthesis(f.seal, f.methods, f.exchange)

    def test_dsh_path_repair_never_substitutes_another_file_or_identity(self):
        from scripts import research_runner as runner
        f = self.f
        task = f.request['tasks'][0]
        targets = runner.targets_for_revision(f.methods, f.request, task, 'dsh')
        schema = runner.receipt_schema(f.request, task, 'dsh', targets)
        identity = {k: spec['enum'][0] for k, spec in schema['properties'].items() if 'enum' in spec}
        bad = dict(identity, reason=None, summary='done', price_map_path=targets['report_path'])
        for change in (dict(status='failed'), dict(generator='grok'), dict(generator='codex'),
                       dict(reason='failed'), dict(price_map_path=None), dict(price_map_path='other.json'),
                       dict(report_path='other.md', price_map_path='other.md')):
            receipt = dict(bad, **change)
            self.assertIs(runner.correct_dsh_receipt(receipt, targets), receipt)
        def accept(receipt):
            corrected = runner.correct_dsh_receipt(receipt, targets)
            return runner.accepted_entry(corrected, f.request, task, 'dsh', '', '', f.methods, {}, targets)
        with self.assertRaisesRegex(ValueError, 'code mismatch'):
            accept(dict(bad, code='000001.SZ'))
        report = f.methods/targets['report_path']
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text('report')
        (report.parent/'other.json').write_text('{}')
        with self.assertRaises((ValueError, FileNotFoundError)):
            accept(bad)
        self.assertEqual(bad['price_map_path'], targets['report_path'])

    def test_no_dsh_or_auxiliary_t1_on_sufficient_notes(self):
        self.enable_briefs()
        self.kind = 'unavailable'
        f = self.f
        _, wrapper = self.scheduled_round()
        self.assertEqual(set(wrapper['briefs']), {'grok'})
        telemetry = f.read(f.methods/'output/audits/investment'/f.day/'token-usage'/(f.run.name+'.json'))
        self.assertNotIn('supplement', telemetry['by_stage'])
        self.assertNotIn('independent_t1', telemetry['by_stage'])
        self.assertIn('primary_t1', telemetry['by_stage'])
        self.assertIn('triage', telemetry['by_stage'])
        triage = next(x for x in telemetry['stocks'][0]['stages'] if x['stage']=='triage')
        self.assertEqual(triage['dsh_triage'], 'unavailable')
        self.assertIsNone(telemetry['total'])

    def test_hard_risk_dispatches_full_dsh_without_spending_note_attempt(self):
        f = self.f
        full = f.dsh_cli.read_text()
        self.enable_briefs()
        f.dsh_cli.write_text(full)
        self.mode, self.kind = 'independent', 'hard_risk'
        _, wrapper = self.scheduled_round()
        self.assertEqual(set(wrapper['briefs']), {'grok'})
        self.assertIn('t1_review', wrapper['third_entry'])
        proc = f.read(f.execution/'dsh/process.json')
        self.assertNotIn('brief_mode', proc)
        self.assertEqual(proc['dsh_triage'], 'hard_risk')
        self.assertFalse((f.execution/'dsh/retry-1').exists())

    def test_bounded_dispute_enters_final_without_full_dsh_or_price_vote(self):
        f = self.f
        self.enable_briefs()
        self.mode = 'independent'
        f.dsh_cli.write_text(f.dsh_cli.read_text().replace(
            "path.write_text(json.dumps(note))", "note['resolution']='bounded'\npath.write_text(json.dumps(note))"))
        _, wrapper = self.scheduled_round()
        self.assertEqual(set(wrapper['briefs']), {'grok','dsh'})
        self.assertIsNone(wrapper['third_entry']['price_map'])
        self.assertFalse((f.execution/'dsh/retry-1').exists())
        triage = f.read(f.execution/'synthesis/triage.json')['review']
        self.assertEqual(triage['kind'], 'rebuild')
        prompt = (f.execution/'synthesis/decision/attempt-1/stock-workspace/case.txt').read_text()
        self.assertIn('"resolution":"bounded"', prompt)
        self.assertNotIn(triage['test'], prompt)
        usage = f.read(f.methods/'output/audits/investment'/f.day/'token-usage'/(f.run.name+'.json'))
        self.assertNotIn('supplement_t1', usage['by_stage'])
        row = next(x for x in usage['stocks'][0]['stages'] if x['stage']=='supplement')
        self.assertEqual((row['brief_resolution'], row['dsh_triage']), ('bounded','rebuild'))

    def test_custom_queue_restarts_after_publication_before_state_update(self):
        from scripts import research_scheduler as scheduler, research_synthesis as synthesis
        from test_research_synthesis_report import draft_fixture
        self.enable_briefs()
        f = self.f
        queue = f.root/'isolated-queue'
        f.seal = queue/'sealed'/f.seal.name
        state = queue/'state.json'
        self.collect = panel.research_quote_review.collect_review
        before = []

        def tick():
            return scheduler.tick(f.exchange, f.methods, state_root=queue, execute=True,
                                  clis=f.clis, timeout=15, runtime_config=f.config, max_concurrency=2)

        def draft(folder, *args):
            before.append(state.read_bytes())
            prompt = (folder/'stock-workspace/case.txt').read_text()
            return draft_fixture(f.methods.resolve(), f.run.resolve(), f.task_id, prompt)

        with patch.object(f, 'tick', tick), \
             patch.object(panel.research_quote_review, 'collect_review', side_effect=self.stub_review), \
             patch.object(synthesis.report, '_run_cli', side_effect=draft):
            f.assembled_round(note_fixture=self.note_fixture)
        sealed = f.seal.read_bytes()
        # Recreate the last durable queue state if the worker stops just after publication.
        state.write_bytes(before[0])
        self.assertEqual(f.read(state)['entries'][f.task_id]['status'], 'running')
        with patch.object(scheduler, 'run_provider', side_effect=AssertionError), \
             patch.object(synthesis.report, 'generate', side_effect=AssertionError), \
             patch.object(panel, 'review', side_effect=AssertionError):
            self.assertEqual(tick()['failures'], [])
        restored = f.read(state)['entries'][f.task_id]
        self.assertEqual(restored['status'], 'completed')
        self.assertEqual(restored['sealed'], str(f.seal))
        self.assertEqual(f.seal.read_bytes(), sealed)
        with self.assertRaisesRegex(ValueError, 'invalid synthesis publication location'):
            synthesis.load_synthesis(f.seal, f.methods, f.exchange)
        with self.assertRaisesRegex(ValueError, 'invalid synthesis publication location'):
            synthesis._load_synthesis(f.seal, f.methods, f.exchange, state_root=f.root)
        candidate = queue/'candidate-sealed'/f.seal.name
        candidate.parent.mkdir(exist_ok=True)
        candidate.write_bytes(sealed)
        with self.assertRaisesRegex(ValueError, 'synthesis identity or queue mismatch'):
            synthesis._load_synthesis(candidate, f.methods, f.exchange, state_root=queue)
        link = queue/'sealed'/'linked.json'
        link.symlink_to(f.seal)
        with self.assertRaisesRegex(ValueError, 'invalid synthesis publication link'):
            synthesis._load_synthesis(link, f.methods, f.exchange, state_root=queue)

    def test_gpt_can_resolve_a_numeric_gap_and_replay_fails_closed(self):
        from scripts import research_synthesis as synthesis
        f = self.f
        parent, wrapper = self.scheduled_round(diverge=True)
        route = f.read(f.methods/wrapper['route']['path'])
        self.assertEqual((route['price_signal'], route['status']), ('triggered','skipped'))
        original = (f.methods/wrapper['route']['path']).read_bytes()
        route['review']['reason'] = '外部改写的理由'
        (f.methods/wrapper['route']['path']).write_text(json.dumps(route))
        with self.assertRaisesRegex(ValueError, 'no longer matches'):
            synthesis.execute(parent, parent.parent/'blocked.json', f.methods.resolve(),
                              f.exchange.resolve(), str(f.fake), 15, Event(), None)
        (f.methods/wrapper['route']['path']).write_bytes(original)
        self.assertIsNone(wrapper['third_entry'])
        self.assertFalse((f.execution/'dsh/launched.json').exists())
        with self.assertRaises(ValueError):
            synthesis.verify_trigger(f.run.resolve(), f.request, f.task_id, f.methods.resolve())
        raw = f.seal.read_bytes()
        f.seal.write_bytes(parent.read_bytes())
        with self.assertRaisesRegex(ValueError, 'private'):
            routing.seals.load_base(f.seal, f.methods, f.exchange)
        wrapper['final']['fields']['p1']['value'] = 888
        f.seal.write_text(json.dumps(wrapper))
        with self.assertRaises(ValueError):
            synthesis.load_synthesis(f.seal, f.methods, f.exchange)
        f.seal.write_bytes(raw)
        parent.write_bytes(parent.read_bytes() + b' ')
        with self.assertRaises(ValueError):
            synthesis.load_synthesis(f.seal, f.methods, f.exchange)

    def test_counter_opinion_on_agreement_never_emits_median_seal(self):
        from scripts import research_synthesis as synthesis
        self.mode = 'counter'
        f = self.f
        parent, wrapper = self.scheduled_round()
        route = f.read(f.methods/wrapper['route']['path'])
        self.assertEqual((route['price_signal'], route['status']), ('skipped','triggered'))
        self.assertEqual(wrapper['third_entry']['generator'], 'dsh')
        self.assertEqual(set(wrapper['aliases'].values()), {'codex','grok','dsh'})
        sealed = f.seal.read_bytes()
        altered = dict(wrapper, supplement=dict(wrapper['supplement'], actual_model='unexpected'))
        f.seal.write_text(json.dumps(altered))
        with self.assertRaisesRegex(ValueError, 'DSH model receipt mismatch'):
            synthesis.load_synthesis(f.seal, f.methods, f.exchange)
        f.seal.write_bytes(sealed)
        prompt = (f.execution/'dsh/jev-runtime-prompt.txt').read_text()
        self.assertIn('经营现金是否足以覆盖扩产需求', prompt)
        self.assertIn('只作压力测试', prompt)
        self.assertNotIn('需核实现金流覆盖', prompt)
        target = parent.parent/'blocked.json'
        with self.assertRaisesRegex(ValueError, 'requested DSH review failed'):
            synthesis.execute(parent, target, f.methods.resolve(), f.exchange.resolve(),
                              str(f.fake), 15, Event(), lambda: ('failed', {}))
        self.assertFalse(target.exists())
        index = next((f.execution/'synthesis/decision').glob('attempt-*/stock-workspace/evidence/r14/index.json'))
        saved = index.read_bytes()
        index.write_bytes(saved + b' ')
        with self.assertRaisesRegex(ValueError, 'workspace input changed'):
            synthesis.load_synthesis(f.seal, f.methods, f.exchange)
        index.write_bytes(saved)
        route['review']['question'] = '改写之后的问题'
        (f.methods/wrapper['route']['path']).write_text(json.dumps(route))
        with self.assertRaises(ValueError):
            synthesis.load_synthesis(f.seal, f.methods, f.exchange)

    def test_independent_dsh_receives_the_question_without_the_initial_verdict(self):
        self.mode = 'independent'
        _, wrapper = self.scheduled_round(diverge=True)
        prompt = (self.f.execution/'dsh/jev-runtime-prompt.txt').read_text()
        self.assertIn('独立核查以下争点', prompt)
        self.assertIn('经营现金是否足以覆盖扩产需求', prompt)
        self.assertNotIn('需核实现金流覆盖', prompt)
        self.assertNotIn('只作压力测试', prompt)
        self.assertEqual(wrapper['third_entry']['generator'], 'dsh')
        workspace = next((self.f.execution/'synthesis/decision').glob('attempt-*/stock-workspace'))
        refs = self.f.read(workspace/'evidence/r14/index.json')
        ref = next(row for row in refs if row['quote'] == 'Independent offline primary excerpt')
        self.assertEqual(wrapper['aliases'][ref['side']], 'grok')
        self.assertEqual((workspace/ref['path']).read_text(), ref['quote'])

    def test_r14_transfers_same_stock_text_once_and_limits_other_paths_to_excerpts(self):
        from scripts import research_synthesis as synthesis, research_acceptance as acceptance
        f = self.f
        body = b'issuer disclosure'
        digest = hashlib.sha256(body).hexdigest()
        refs = []
        for task in (f.task_id, 'SH-600000'):
            path = f'output/stock-research-{task}-2026-09-01-grok/evidence.txt'
            (f.methods/path).parent.mkdir(parents=True, exist_ok=True)
            (f.methods/path).write_bytes(body)
            refs.append(dict(path=path, sha256=digest, quote='issuer', as_of='2026-09-01'))
        doc = dict(r14=dict(inputs=dict(exposure=dict(sources=refs))))
        text = acceptance.START + '\n```json\n' + json.dumps(doc) + '\n```\n' + acceptance.END
        files = synthesis._r14_files(f.methods, f.task_id, f.day, {'grok': text, 'dsh': text},
                                     {'A':'grok', 'B':'dsh'})
        index = files.pop('evidence/r14/index.json')
        rows = json.loads(index)
        self.assertEqual([row['side'] for row in rows], ['A','A','B','B'])
        self.assertEqual(files, {rows[0]['path']:body})
        self.assertIsNone(rows[1]['path'])
        self.assertNotIn(b'grok', index)
        (f.methods/refs[0]['path']).write_bytes(body + b' ')
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            synthesis._r14_files(f.methods, f.task_id, f.day, {'grok': text}, {'A':'grok'})

    def test_missing_second_seat_does_not_publish_codex_alone(self):
        f = self.f
        f.write_quota_cli()
        with patch.dict(os.environ, {'MOCK_PARALLEL_FAIL': f.task_id + ':dsh'}):
            res = f.tick()
        self.assertTrue(res['failures'])
        self.assertFalse(f.seal.exists())
        self.assertEqual(res['used'], 1)

    def test_brief_quota_substitution_still_requires_a_full_dsh_report(self):
        self.f.config['synthesis'] = runtime.BRIEF
        self.check_quota_substitution()
        self.assertIn('t1_review', self.f.read(self.f.execution/'dsh/entry.json'))
        self.assertEqual(self.f.read(self.f.seal)['briefs'], {})

    def test_grok_quota_substitution_restart_reuses_initial_review(self):
        self.check_quota_substitution()

    def test_dsh_quota_fallback_replays_the_path_correction(self):
        from scripts import research_synthesis as synthesis
        f = self.f
        f.config['synthesis'] = runtime.BRIEF
        cli = f.dsh_cli
        cli.write_text(cli.read_text().replace("success=result.get",
            "out = result['structured_output']\nout['price_map_path'] = out['report_path']\nsuccess=result.get"))
        self.check_quota_substitution()
        audit = f.execution/'dsh/runner/receipt-path-correction.json'
        self.assertTrue(audit.is_file())
        audit.write_text('{}')
        with self.assertRaisesRegex(ValueError, 'DSH receipt correction mismatch'):
            synthesis.load_synthesis(f.seal, f.methods, f.exchange)

    def check_quota_substitution(self):
        from scripts import research_synthesis as synthesis
        from test_research_synthesis_report import draft_fixture
        f = self.f
        f.write_quota_cli()
        def final_draft(folder, *args):
            text = (folder/'stock-workspace/case.txt').read_text()
            return draft_fixture(f.methods.resolve(), f.run.resolve(), f.task_id, text)
        def purpose(generator, t1, condition, visible, *args, **kwargs):
            return dict(status='holding_return', value=t1, reason='offline',
                        citation=next(line for line in visible.splitlines() if len(line.strip()) > 6))
        self.collect = panel.research_quote_review.collect_review
        with patch.object(panel.research_quote_review, 'collect_review', side_effect=self.stub_review), \
             patch.object(panel.research_quote_review, 'review_t1_purpose', side_effect=purpose):
            with patch.object(synthesis.report, 'generate', side_effect=RuntimeError('interrupted')):
                self.assertTrue(f.tick()['failures'])
            self.assertFalse(f.seal.exists())
            f.config.pop('synthesis')  # A restart uses the original immutable plan.
            with patch.object(synthesis.report, '_run_cli', side_effect=final_draft):
                result = f.tick()
        self.assertEqual(result['failures'], [])
        self.assertEqual((self.triage, result['used']), (1, 1))
        parent, wrapper = synthesis.load_synthesis(f.seal, f.methods, f.exchange)
        self.assertTrue(f.read(parent)['quota_fallback'])
        self.assertEqual(set(wrapper['aliases'].values()), {'codex', 'dsh'})
        self.assertIsNone(wrapper['third_entry'])
        self.assertEqual(len(f.read(f.trace)['events']), 4)
