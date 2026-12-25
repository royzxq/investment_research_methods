"""Final Codex report rendering, frozen controls, T1 eligibility and offline replay."""
import json
import os
from threading import Event
import unittest
from unittest.mock import patch

import test_research_grok as fixtures
from scripts import earnings_scorecard, research_acceptance, research_consistency, research_runner as runner
from scripts import research_synthesis_report as report, research_synthesis_review as panel


def draft_fixture(methods, run, task_id, prompt):
    """Turn an offline Codex fixture into a six-field draft for the isolated adjudicator."""
    folder = run/'execution'/task_id/'codex'
    if (folder/'retry-1/accepted.json').is_file():
        folder /= 'retry-1'
    entry = json.loads((folder/'accepted.json').read_bytes())['results'][0]
    doc = json.loads((methods/entry['price_map']['path']).read_bytes())
    body = (methods/entry['report']['path']).read_text()
    audit = research_consistency.extract_audit(body)
    card = earnings_scorecard.extract(body)
    sections = ['offline evidence'] * 9
    for side, text in panel.final_reports(prompt).items():
        snippet = next(line for line in text.splitlines() if len(line.strip()) >= 6 and '〔已隐去〕' not in line)
        sections[0] += f'\n裁决 {side}｜部分采纳｜{snippet}｜原件可核实，预测有不确定性。'
    sections[0] += ''.join('\n'+title+'｜测试预期有据，持有资格仍需复评。' for title in report.preflight.SYNTHESIS_NOTES)
    if runner.research_decision_review.FENCE in body:
        sheet = runner.research_decision_review.extract(body)
        sections[7] += '\n' + runner.research_decision_review.FENCE + '\n' + json.dumps(sheet, default=float) + '\n```'
    value = dict(bundle_sha256=runner.sha((folder/'runner/shared-evidence/bundle.json').read_bytes()),
                 sections=sections, quote={k:doc['price_map'][k] for k in ('mode','reason','p1','t1')},
                 audit={k:v for k,v in audit.items() if k not in ('schema_version','release_all_of','identity')},
                 earnings={k:card[k] for k in ('forecasts','forecast_gap','reviews')},
                 r14=research_acceptance.extract(body)['r14'])
    value['quote'].update(monitoring=doc['monitoring'], statuses={k:v['status'] for k,v in doc['research_controls'].items()})
    return json.dumps(value, default=report.draft.stock_price_map.json_number).encode()


class FinalReportTests(unittest.TestCase):
    def setUp(self):
        fixtures.GrokSupplementTests.setUp(self)
        fixtures.GrokSupplementTests.grok_first(self)
        self.model = dict(model='offline', effort='high')
        for profile in self.config['profiles']:
            profile['t1_reviewer'] = self.model
        self.config['profiles'][0]['models']['main'] = self.model
        self.config['synthesis'] = runner.research_runtime.SYNTHESIS
        self.fake.write_text(self.fake.read_text().replace('--approve-for-me', r'--model\n  --approve-for-me'))
        self.prompt = 'review\n@@SYNTHESIS-INPUT@@\n' + json.dumps(dict(A='公司费用压力持续较高', B='本轮盈利假设需复核'))
        self.args = (self.run, self.methods, self.request, self.task_id)
        self.cancelled = Event()
        self.generate = (*self.args, self.prompt, str(self.fake), 15, self.cancelled, self.model)

    def prepare(self):
        with patch.object(report.purpose, 'review_t1_purpose', return_value=self.verdict()):
            runner.run_batch(self.request_path, self.methods, generator='codex', cli=str(self.fake),
                             timeout=15, runtime_config=self.config)
        return draft_fixture(self.methods, self.run, self.task_id, self.prompt)

    @staticmethod
    def verdict(status='holding_return'):
        return dict(value=24, status=status, reason='held exit review', citation='offline evidence')

    def test_isolated_codex_draft_replay_and_reject_changed_inputs(self):
        raw = self.prepare()
        previous = (self.execution/'codex/accepted.json').read_bytes()
        with patch.object(report, '_run_cli', return_value=raw) as invoke, \
             patch.object(report.purpose, 'review_t1_purpose', return_value=self.verdict()) as check:
            result = report.generate(*self.generate)
            self.assertEqual(report.generate(*self.generate), result)
            self.assertEqual(result, report.verify(*self.args, result, prompt=self.prompt))
            self.assertEqual((invoke.call_count, check.call_count), (1, 1))
        self.assertEqual((self.execution/'codex/accepted.json').read_bytes(), previous)
        path = self.methods/result['report']['path']
        self.assertEqual(path.parent.parent.name, 'synthesis')
        self.assertEqual(earnings_scorecard.extract(path.read_text())['generator'], 'codex')
        doc = json.loads((self.methods/result['price_map']['path']).read_bytes())
        self.assertEqual(doc['meta']['report_path'], result['report']['path'])
        self.assertEqual(doc['meta']['generator'], 'codex')
        self.assertEqual(result['fields'], dict(p1=dict(value=12), t1=dict(value=24)))
        self.assertNotIn(self.methods/result['price_map']['path'],
                         runner.company_runs('SH','600066',self.day,self.methods,generator='codex'))
        with self.assertRaisesRegex(ValueError, 'inputs changed'):
            report.verify(*self.args, result, prompt=self.prompt + ' changed')
        with self.assertRaisesRegex(ValueError, 'differs from verified'):
            report.verify(*self.args, dict(result, fields=dict(p1=dict(value=30))))
        path.write_text('tampered')
        with self.assertRaisesRegex(ValueError, 'changed synthesis artifact'):
            report.verify(*self.args, result)

    def test_decline_false_citation_and_undocumented_dissent(self):
        value = json.loads(self.prepare())
        for bad in ('公司费用压力持续较高', '控制变化', '裁决 B'):
            section = value['sections'][0].replace(bad, 'omitted')
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'synthesis'):
                report.preflight.validate_synthesis(section, panel.final_reports(self.prompt))
        raw = json.dumps(value, ensure_ascii=False).replace('公司费用压力持续较高', 'omitted').encode()
        with patch.object(report.purpose, 'review_t1_purpose') as check:
            with patch.object(report, '_run_cli', return_value=raw) as cli:
                with self.assertRaisesRegex(ValueError, 'synthesis quotation'):
                    report.generate(*self.generate)
                with self.assertRaisesRegex(ValueError, 'attempts exhausted'):
                    report.generate(*self.generate)
                self.assertEqual(cli.call_count, 2)
            check.assert_not_called()
        self.assertFalse((self.execution/'synthesis/decision/final.json').exists())

    def test_t1_unresolved_cannot_become_a_final_price(self):
        with patch.object(report, '_run_cli', return_value=self.prepare()), \
             patch.object(report.purpose, 'review_t1_purpose', return_value=self.verdict('unresolved')):
            result = report.generate(*self.generate)
        self.assertEqual(result['fields'], dict(p1=dict(value=12), t1=dict(value=None)))
        self.assertEqual(result['t1_review']['value'], 24)
        self.assertEqual(result, report.verify(*self.args, result))

    def test_interrupted_archive_resumes_only_accepted_bytes(self):
        persist = report._persist
        def interrupted(path, raw):
            if path.name.endswith('-price-map-codex.json'):
                raise OSError('interrupted publication')
            persist(path, raw)
        with patch.object(report, '_run_cli', return_value=self.prepare()) as cli, \
             patch.object(report.purpose, 'review_t1_purpose', return_value=self.verdict()) as check:
            with patch.object(report, '_persist', side_effect=interrupted), \
                 self.assertRaisesRegex(OSError, 'interrupted publication'):
                report.generate(*self.generate)
            decision = self.execution/'synthesis/decision'
            self.assertFalse((decision/'final.json').exists())
            accepted = (decision/'accepted.json').read_bytes()
            result = report.generate(*self.generate)
            self.assertEqual(runner.encode(result), accepted)
            self.assertEqual((cli.call_count, check.call_count), (1, 1))

    def test_cancel_before_final_never_launches(self):
        self.prepare()
        self.cancelled.set()
        with patch.object(report, '_run_cli') as cli, self.assertRaisesRegex(ValueError, 'cancelled'):
            report.generate(*self.generate)
        cli.assert_not_called()

    def test_fresh_retry_uses_previous_failure_without_reusing_stale_authorization(self):
        raw = self.prepare()
        with patch.object(report, '_run_cli', side_effect=[b'{}', raw]) as cli, \
             patch.object(report.purpose, 'review_t1_purpose', return_value=self.verdict()) as check:
            result = report.generate(*self.generate)
        self.assertEqual((cli.call_count, check.call_count), (2, 1))
        prev, current = (args.args[0] for args in cli.call_args_list)
        self.assertNotEqual(prev, current)
        self.assertEqual((prev/'failure.json').read_bytes(),
                         (current/'stock-workspace/previous-failure.json').read_bytes())
        self.assertEqual((current/'stock-workspace/previous-submitted.json').read_bytes(), b'{}')
        self.assertEqual(result, report.verify(*self.args, result))

    def test_live_process_preserves_slot(self):
        self.prepare()
        process = self.execution/'synthesis/decision/attempt-1/process.json'
        process.parent.mkdir(parents=True)
        process.write_text(json.dumps({'pid':os.getpgrp()}))
        with patch.object(report, '_run_cli') as cli, self.assertRaisesRegex(RuntimeError, 'preserve live'):
            report.generate(*self.generate)
        cli.assert_not_called()

    def test_quota_exhaustion_does_not_start_retry_even_after_restart(self):
        self.prepare()
        self.fake.write_text("#!/usr/bin/env python3\nprint('{\"type\":\"error\",\"error\":\"insufficient_quota\"}')\nraise SystemExit(1)\n")
        for _ in range(2):
            with self.assertRaises(runner.research_quota.CodexQuotaExhausted):
                report.generate(*self.generate)
        self.assertFalse((self.execution/'synthesis/decision/attempt-2').exists())

    def test_fresh_process_runs_real_preflight_and_binds_t1_probes(self):
        from test_research_t1_cash import METHOD
        decision = runner.research_decision_review
        (self.methods/'framework/investment_framework.md').write_bytes(
            b'\n'.join((METHOD, decision.PREFLIGHT_MARKER, decision.NUMERIC_MARKER, decision.CLAIMS_MARKER)))
        raw = self.prepare()
        (self.root/'submission.json').write_bytes(raw)
        self.fake.write_text('''#!/usr/bin/env python3
import hashlib, json, subprocess, sys
from pathlib import Path
assert {'--ephemeral','--no-daemon','--ignore-user-config'} <= set(sys.argv)
assert '--approve-for-me' in sys.argv and '--output-schema' in sys.argv
assert sys.argv[sys.argv.index('--model')+1]=='offline'
assert '综合研究草稿' in sys.stdin.read()
assert not list(Path('framework-snapshot').rglob('*-grok.json'))
draft=Path('agent/grok-draft.json')
raw=Path(__file__).with_name('submission.json').read_bytes()
broken=json.loads(raw)
broken['sections'][0]=broken['sections'][0].replace('公司费用压力持续较高', '假摘要').replace('估值重算', '漏项')
draft.write_text(json.dumps(broken))
bad=subprocess.run([sys.executable,'-B','research_grok_preflight.py',str(draft)],capture_output=True)
errors=json.loads(bad.stdout)['errors']
assert bad.returncode==1 and len(errors)==2 and 'quotation' in errors[0] and '估值重算' in errors[1], errors
draft.write_bytes(raw)
preflight=subprocess.run([sys.executable,'-B','research_grok_preflight.py',str(draft)],capture_output=True)
assert json.loads(preflight.stdout)['status']=='passed', (preflight.stdout,preflight.stderr)
target=Path(sys.argv[sys.argv.index('--output-last-message')+1])
target.write_text(json.dumps({'sha256':hashlib.sha256(raw).hexdigest()}))
''')
        with patch.object(report.purpose, 'review_t1_purpose', return_value=self.verdict()) as check:
            try:
                result = report.generate(*self.generate)
            except ValueError as exc:
                logs = list((self.execution/'synthesis/decision').glob('*/stderr.log'))
                self.fail(str(exc)+' '+''.join(p.read_text() for p in logs))
        self.assertEqual(result['fields']['t1']['value'], 24)
        self.assertTrue({'direction', 'cash_review', 't1_claims', 'holding'} <= set(check.call_args.kwargs))
