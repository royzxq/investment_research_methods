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

    def stub_review(self, fields, reports, *args, **kwargs):
        if 'signals' not in fields:
            return self.collect(fields, reports, *args, **kwargs)
        self.triage += 1
        self.assertFalse(self.f.seal.exists())
        self.assertEqual(set(reports), {'A','B'})
        citations = {k:next(line.strip()[:100] for line in text.splitlines()
                            if len(line.strip()) >= 8 and '〔' not in line) for k, text in reports.items()}
        return dict(mode=self.mode, reason='需核实现金流覆盖' if self.mode!='none' else '差异可由原文核实',
                    citations=citations, question='经营现金是否足以覆盖扩产需求？' if self.mode!='none' else '')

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
            f.assembled_round(diverge=diverge)
        self.assertEqual(self.triage, 1)
        self.assertEqual(list(f.seal.parent.glob('*.json')), [f.seal])
        with patch.object(panel, 'review', side_effect=AssertionError), \
             patch.object(synthesis.report, 'generate', side_effect=AssertionError):
            parent, wrapper = synthesis.load_synthesis(f.seal, f.methods, f.exchange)
        self.assertEqual(wrapper, f.read(f.seal))
        self.assertEqual(wrapper['schema_version'], synthesis.SCHEMA)
        self.assertEqual(parent.parent.parent, (f.execution/'synthesis').resolve())
        self.assertIn('/synthesis/', wrapper['final']['report']['path'])
        self.assertNotEqual(wrapper['final']['report'], f.read(f.execution/'codex/entry.json')['report'])
        self.assertEqual(research_paths.latest_synthesis('SH', '600066', f.day, f.methods, exchange=f.exchange),
                         f.methods.resolve()/wrapper['final']['price_map']['path'])
        self.assertIsNone(research_paths.latest_synthesis('SH', '600066', '2001-01-01',
                                                         f.methods, exchange=f.exchange))
        return parent, wrapper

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

    def test_grok_quota_substitution_restart_reuses_initial_review(self):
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
            f.config.pop('synthesis')  # A restart uses the original immutable v4 plan.
            with patch.object(synthesis.report, '_run_cli', side_effect=final_draft):
                result = f.tick()
        self.assertEqual(result['failures'], [])
        self.assertEqual((self.triage, result['used']), (1, 1))
        parent, wrapper = synthesis.load_synthesis(f.seal, f.methods, f.exchange)
        self.assertTrue(f.read(parent)['quota_fallback'])
        self.assertEqual(set(wrapper['aliases'].values()), {'codex', 'dsh'})
        self.assertIsNone(wrapper['third_entry'])
        self.assertEqual(len(f.read(f.trace)['events']), 4)
