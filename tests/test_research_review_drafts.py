"""Offline control continuation in the scoped author and anonymous adjudicator."""
import json
import subprocess
import sys
from unittest import TestCase
from unittest.mock import patch

import test_research_synthesis_report as fixtures
from scripts import research_consistency as checks, research_grok_draft as draft
from scripts import research_grok_preflight as preflight, research_runner as runner
from scripts import research_synthesis as synthesis, research_synthesis_report as report


class ReviewDraftTest(TestCase):
    def test_anonymous_catalog_only_reuses_complete_public_controls(self):
        rule = dict(id='R6', status='unknown', scope=['add'], action='eligibility',
                    lifecycle='persistent', reason='原条件未满足', release_conditions=['同口径披露'])
        rows = [rule, dict(rule, status='clear'), dict(rule, reason='Codex assertions'),
                dict(rule, reason='目标价 12.50'), dict(rule, reason='/Users/private/company'),
                dict(rule, reason='附件', clearance=dict(evidence=['output/evidence/a.md']))]
        body = checks.START + '\n```json\n' + json.dumps(dict(constraints=rows)) + '\n```\n' + checks.END
        reports = dict(grok='short opinion', codex=body, dsh=body)
        opinions = dict(grok=dict(role='brief'), codex={}, dsh={})
        aliases = dict(A='codex', B='grok', C='dsh')
        expected = {'peer-1': rule}
        self.assertEqual(synthesis._peer_controls(reports, opinions, aliases), expected)
        self.assertEqual(synthesis._peer_controls(dict(reversed(list(reports.items()))), opinions, aliases), expected)

    def test_workspace_preflight_and_replay_bind_same_round_peer(self):
        from test_research_t1_cash import METHOD
        from scripts import research_control_review
        case = fixtures.FinalReportTests()
        self.addCleanup(case.doCleanups)
        case.setUp()
        decision = runner.research_decision_review
        (case.methods/'framework/investment_framework.md').write_bytes(
            b'\n'.join((METHOD, decision.PREFLIGHT_MARKER, decision.NUMERIC_MARKER, decision.CLAIMS_MARKER)))
        raw = json.loads(case.prepare())
        rule, = raw['audit']['constraints']
        ident = rule['id']
        raw['audit'].update(constraints=[dict(id=ident)], control_review={
            ident: dict(mode='continue', ref='peer-1', observation='复核仍有相同证据缺口')})
        inputs = report._inputs(case.run.resolve(), case.methods.resolve(), *case.args[2:])
        catalog = dict(baseline={}, peers={}, prior_ids=[])
        marker = preflight.SYNTHESIS_MARKER
        prompt = case.prompt.replace(marker, report.PEERS + json.dumps({'peer-1':rule}) + marker)
        self.assertEqual(preflight.final_reports(prompt), preflight.final_reports(case.prompt))

        def submit(folder, *_args):
            workspace = folder/'stock-workspace'
            agent = workspace/draft.DRAFT
            agent.write_bytes(runner.encode(raw))
            command = [sys.executable, '-B', 'research_grok_preflight.py', draft.DRAFT]
            result = subprocess.run(command, cwd=workspace, capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 0, (result.stdout, result.stderr))
            self.assertIn('audit.control_review', (folder/'prompt.txt').read_text())
            return agent.read_bytes()

        def frozen(*_args):
            return (*inputs[:2], dict(inputs[2], control_catalog=catalog), *inputs[3:])

        with patch.object(report, '_inputs', side_effect=frozen), patch.object(report, '_run_cli', submit), \
             patch.object(report.purpose, 'review_t1_purpose', return_value=case.verdict()):
            result = report.generate(*case.args, prompt, *case.generate[5:])
            text = (case.methods/result['report']['path']).read_text()
            audit = checks.extract_audit(text)
            self.assertEqual(audit['constraints'], [rule])
            items = research_control_review.validate(text, audit, dict(catalog, peers={'peer-1':rule}))
            self.assertEqual(items, raw['audit']['control_review'])
            self.assertEqual(report.verify(*case.args, result, prompt=prompt), result)
            with self.assertRaises(ValueError):
                report.verify(*case.args, result, prompt=case.prompt)
            with self.assertRaises(ValueError):
                report.verify(*case.args, result, prompt=prompt.replace('peer-1', 'peer-2'))
            with self.assertRaises(ValueError):
                report.verify(*case.args, result, prompt=report.PEERS + '{}' + prompt)
        self.assertEqual(catalog['peers'], {})

    def test_grok_uses_its_own_rule_without_leaking_controls_to_short_opinions(self):
        from test_research_t1_cash import METHOD
        case = fixtures.FinalReportTests()
        self.addCleanup(case.doCleanups)
        case.setUp()
        decision = runner.research_decision_review
        (case.methods/'framework/investment_framework.md').write_bytes(
            b'\n'.join((METHOD, decision.PREFLIGHT_MARKER, decision.NUMERIC_MARKER, decision.CLAIMS_MARKER)))
        raw = json.loads(case.prepare())
        run, root = case.run.resolve(), case.methods.resolve()
        frozen = runner.verify_prepared(run, case.request_path.read_bytes(), root, include_supplement=True)[3][
            case.task_id, 'grok']
        rule, = raw['audit']['constraints']
        ident = rule['id']
        frozen['control_catalog'] = dict(baseline={ident:rule}, peers={}, prior_ids=[ident])
        raw['audit'].update(constraints=[dict(id=ident)], control_review={
            ident: dict(mode='continue', ref='baseline', observation='本端仍无法确认')})
        bundle = case.execution.resolve()/'codex/runner/shared-evidence/bundle.json'
        folder = case.execution.resolve()/'grok'
        digest = raw['bundle_sha256']
        args = (root, case.task, frozen, bundle, digest, runner.write_new)
        workspace, _, hashes = draft.stock_workspace(run, folder, *args, request=case.request)
        self.assertIn('research_control_review.py', hashes)
        (workspace/draft.DRAFT).write_bytes(runner.encode(raw))
        result = subprocess.run([sys.executable, '-B', 'research_grok_preflight.py', draft.DRAFT],
                                cwd=workspace, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, (result.stdout, result.stderr))
        text, _ = draft.assemble_bytes(runner.encode(raw), folder, root, case.request, case.task,
                                       frozen, bundle, digest)
        self.assertEqual(checks.extract_audit(text.decode())['constraints'], [rule])
        brief = root/'brief'
        brief.mkdir()
        _, _, hashes = draft.stock_workspace(run, brief, *args, request=case.request, focused=True)
        self.assertNotIn('research_control_review.py', hashes)
        self.assertNotIn(preflight.CONTEXT, hashes)

    def test_independent_preflight_never_receives_peer_or_unmarked_inputs(self):
        frozen = dict.fromkeys(('decision_review', 'frameworks', 'research_validation', 'research_baseline',
                                'targets', 'earnings_input', 'd5_instances', 'ai_watchlist', 'delivery'))
        task = dict(code='600036.SH', name='招商银行', data_pack_meta={}, data_pack=dict(sha256='a'*64))
        request = dict(batch_id='b'*32, valuation_date='2026-12-29')
        def payload():
            return json.loads(preflight.inputs(request, task, frozen, 'c'*64))['frozen']
        self.assertNotIn('control_catalog', payload())
        frozen['control_catalog'] = dict(baseline={}, peers={}, prior_ids=[])
        self.assertEqual(payload()['control_catalog'], frozen['control_catalog'])
        frozen['control_catalog']['peers'] = {'peer-1': {}}
        with self.assertRaises(ValueError):
            payload()
