"""Frozen quotations and semantic decisions are separate inputs to aggregation."""
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from scripts import research_quote_review as review
from scripts import research_grok_review as grok


class QuoteReviewTests(unittest.TestCase):
    def setUp(self):
        self.rows = {'codex': dict(value=10.43, status='quoted'), 'dsh': dict(value=None, status='withheld'),
                     'grok': dict(value=10.95, status='quoted')}
        self.fields = {'p1': self.rows}
        self.reports = {s: s + ' completed research and reviewed its cash assumptions.' for s in self.rows}
        self.decision = dict(supported=['codex', 'grok'], reason='各报价均已计入现金缺口',
                             citations=self.reports.copy())

    def test_review_outcomes_and_provenance(self):
        for seats, expected in [(['codex', 'grok'], 10.69), (['grok'], 10.95), (['codex'], 10.43), ([], None)]:
            reviews = dict(p1=dict(self.decision, supported=seats))
            review.validate_review(reviews, self.fields, self.reports)
            row = review.aggregate(self.fields, reviews)['p1']
            self.assertEqual(row['value'], expected)
            self.assertEqual(row['statuses']['dsh'], 'withheld')
            self.assertEqual(row['supported'], seats)

    def test_rejects_unbound_reasons_or_nonquotes(self):
        for change in [dict(supported=['dsh']), dict(supported=['codex', 'codex']), dict(reason=' '),
                       dict(citations={}), dict(citations=dict(self.reports, grok='invented evidence'))]:
            with self.assertRaises(ValueError):
                review.validate_review(dict(p1=dict(self.decision, **change)), self.fields, self.reports)

    def test_each_field_aggregates_independently(self):
        t1 = {s: dict(status='quoted', value=v) for s,v in zip(self.rows, (11.15, 16.02, 11.65))}
        result = review.aggregate(dict(self.fields, t1=t1), dict(p1=dict(self.decision, supported=[])))
        self.assertEqual(result['p1']['method'], 'withhold')
        self.assertEqual(result['t1']['value'], 11.65)
        self.rows['dsh']['status'] = 'interval_only'
        self.assertFalse(review.needs_review(self.rows))
        self.assertEqual(review.aggregate(self.fields, {})['p1']['value'], 10.69)
        empty = {s: dict(status='withheld', value=None) for s in self.rows}
        self.assertEqual(review.aggregate({'t1': empty}, {})['t1']['method'], 'withhold')

    def test_seal_replay_validates_saved_review_without_requerying(self):
        opinions = {s: dict(mode='tracking', p1=row['value'], p1_quotes=None,
                            t1=14, t1_condition='股价≥14元/股') for s,row in self.rows.items()}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'runner').mkdir()
            parent = root/'base.json'
            parent.write_text('{"schema_version":"research-sealed/v2"}')
            entries = {}
            for seat, excerpt in self.reports.items():
                raw = '\n'.join(f'## {n}. 正文\n{excerpt}' for n in range(9)).encode()
                (root/seat).write_bytes(raw)
                entries[seat] = dict(report=dict(path=seat, sha256=grok.seals.sha(raw)))
            route = dict(opinions={s:opinions[s] for s in grok.SEATS}, seal_sha256='base-hash')
            args = (route, entries['grok'], opinions['grok'], parent, root, root/'request', root)
            base = dict(entries={s: entries[s] for s in grok.SEATS})
            with patch.object(grok.seals, 'load_original_base', return_value=base), patch.object(
                    review, 'collect_review', return_value={'p1': self.decision}) as model:
                original = grok.reviewed_prices(*args, reviewer=('codex', 10))
                self.assertEqual(original['p1']['value'], 10.69)
                self.assertEqual(grok.reviewed_prices(*args, reviewer=None), original)
                model.assert_called_once()
                receipt = root/'runner/field-review.json'
                record = json.loads(receipt.read_bytes())
                record['reviews']['p1']['citations']['codex'] = 'text absent from report'
                receipt.write_text(json.dumps(record))
                with self.assertRaisesRegex(ValueError, 'citation not found'):
                    grok.reviewed_prices(*args, reviewer=None)

    def test_review_failure_is_retried_and_isolated_to_failed_field(self):
        fields = dict(self.fields, t1=self.rows)
        bad = dict(self.decision, citations={})
        for error in (TimeoutError(), ValueError()):
            with self.subTest(error=type(error).__name__):
                with patch.object(review, 'collect_review', side_effect=[
                        dict(p1=self.decision, t1=bad), error]) as model:
                    results = review.adjudicate(fields, self.reports, 'codex', 1)
                    self.assertEqual(list(model.call_args.args[0]), ['t1'])
                self.assertEqual(results['p1'], self.decision)
                self.assertEqual(results['t1'], dict(supported=[], error=type(error).__name__))
                self.assertEqual(review.aggregate(fields, results)['t1']['method'], 'review_failed')

    def test_reviewer_reads_reports_and_requires_matching_excerpts(self):
        with tempfile.TemporaryDirectory() as tmp:
            cli = Path(tmp)/'mock-codex'
            cli.write_text(
                '#!/usr/bin/env python3\nimport json, sys\nfrom pathlib import Path\n'
                'assert "read-only" in sys.argv\n'
                'prompt, raw = sys.stdin.read().split("\\n", 1)\n'
                'data = json.loads(raw)\n'
                'schema = json.loads(Path(sys.argv[sys.argv.index("--output-schema")+1]).read_bytes())\n'
                'assert "T1" not in prompt and "p1" in prompt\n'
                'assert schema["required"] == list(data["fields"]) == ["p1"]\n'
                'assert schema["additionalProperties"] is False\n'
                'properties = schema["properties"]["p1"]["properties"]\n'
                'assert properties["supported"]["items"]["enum"] == ["codex", "grok"]\n'
                'assert set(properties["citations"]["required"]) == set(data["reports"])\n'
                'assert data["reports"]["dsh"].startswith("dsh completed research")\n'
                'out = Path(sys.argv[sys.argv.index("--output-last-message") + 1])\n'
                'out.write_text(' + repr(json.dumps(dict(p1=self.decision))) + ')\n')
            cli.chmod(0o700)
            self.assertEqual(review.collect_review(self.fields, self.reports, str(cli), 10)['p1'], self.decision)

    def test_extra_field_is_rejected_with_diagnostic(self):
        reply = dict(p1=self.decision, t1=self.decision)
        with patch.object(review, 'collect_review', return_value=reply) as model:
            result = review.adjudicate(self.fields, self.reports, 'offline', 1)
        self.assertEqual(model.call_count, 2)
        self.assertEqual(result, {'p1': dict(supported=[], error='unexpected field in review')})

    def test_schema_tracks_each_retry_and_each_fields_quoted_seats(self):
        fields = dict(self.fields, t1=dict(self.rows, codex=dict(status='withheld', value=None)))
        schema = review._field_review_schema(fields, self.reports)
        self.assertEqual(set(schema['required']), {'p1', 't1'})
        retry = review._field_review_schema({'t1': fields['t1']}, self.reports)
        self.assertEqual(list(retry['properties']), ['t1'])
        self.assertEqual(retry['properties']['t1']['properties']['supported']['items']['enum'], ['grok'])

    def test_manual_pricing_requires_its_own_explicit_exchange_and_candidate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            batch = root/'output/manual-research-2026-12-11'
            seal = batch/'candidate-sealed/abc-SH-600000.json'
            seal.parent.mkdir(parents=True)
            seal.touch()
            exchange = batch/'inputs/600000.SH/exchange'
            path = exchange/'requests/abc/request.json'
            path.parent.mkdir(parents=True)
            task = dict(code='600000.SH', task_id='SH-600000', sources=['research_candidate'])
            path.write_text(json.dumps(dict(batch_id='abc', tasks=[task])))
            self.assertFalse(grok._pricing_parent_allowed(seal, root, path, None))
            self.assertFalse(grok._pricing_parent_allowed(seal, root, path, batch))
            self.assertTrue(grok._pricing_parent_allowed(seal, root, path, exchange))
            other = batch/'inputs/600001.SH/exchange'
            other.mkdir(parents=True)
            self.assertFalse(grok._pricing_parent_allowed(seal, root, path, other))
            wrong_seal = seal.with_name('other-SH-600000.json')
            wrong_seal.touch()
            self.assertFalse(grok._pricing_parent_allowed(wrong_seal, root, path, exchange))
            path.write_text(json.dumps(dict(batch_id='abc', tasks=[task, task])))
            self.assertFalse(grok._pricing_parent_allowed(seal, root, path, exchange))
            task['sources'] = ['candidate_review']
            path.write_text(json.dumps(dict(batch_id='abc', tasks=[task])))
            self.assertFalse(grok._pricing_parent_allowed(seal, root, path, exchange))

    def test_t1_purpose_is_checked_even_for_three_numeric_quotes(self):
        reports = {'codex': '价格达到102.98时复评继续持有的回报。',
                   'dsh': '达到61.491时，持有回报依赖新订单兑现。',
                   'grok': '54.252是证据下限，只用于下行情景跟踪。'}
        prices = dict(codex=102.98, dsh=61.491, grok=54.252)
        opinions = {}
        for seat, value in prices.items():
            status = 'other_purpose' if seat == 'grok' else 'holding_return'
            verdict = dict(status=status, reason='核对报告用途', citation=reports[seat])
            condition = '接近V50下沿时复核'
            with patch.object(review, 'collect_review', return_value=verdict):
                result = review.review_t1_purpose(seat, value, condition, reports[seat], 'offline', 1, None, {})
            self.assertEqual(result['status'], status)
            self.assertEqual(review.eligible_t1(value, result), None if seat == 'grok' else value)
            opinions[seat] = dict(p1=None, p1_quotes=None, mode='tracking',
                                  t1=review.eligible_t1(value, result), t1_condition=condition, t1_review=result)
        rows = review.observations(opinions, 't1')
        self.assertFalse(review.needs_review(rows))
        self.assertEqual(review.aggregate({'t1':rows}, {})['t1']['value'], 82.2355)
        self.assertEqual(rows['grok']['status'], 'purpose_other_purpose')
        for status in ('unresolved', 'review_failed'):
            opinions['grok']['t1_review']['status'] = status
            rows = review.observations(opinions, 't1')
            self.assertFalse(review.needs_review(rows))
            self.assertEqual(review.aggregate({'t1': rows}, {})['t1']['value'], 82.2355)
        with patch.object(review, 'collect_review', return_value=dict(verdict, citation='编造的引文')):
            failed = review.review_t1_purpose('grok', 54.252, condition, reports['grok'], 'offline', 1, None, {})
        self.assertEqual(failed['status'], 'review_failed')
        self.assertIsNone(review.eligible_t1(54.252, failed))

    def test_explicit_quota_does_not_retry_field_adjudication(self):
        with patch.object(review, 'collect_review', side_effect=review.CodexQuotaExhausted('quota')) as model:
            verdict = review.adjudicate(self.fields, self.reports, 'offline', 1)
        self.assertEqual(model.call_count, 1)
        self.assertEqual(verdict['p1'], dict(supported=[], error='quota'))

    def test_codex_quota_only_uses_current_failed_turn_or_terminal_stderr(self):
        from scripts.research_quota import codex_quota_reason
        quota = dict(type='error', message="You've hit your usage limit. Try again at 6:33 PM.")
        generic = dict(type='turn.failed', error=dict(message='execution failed'))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for events, stderr, code, expected in (
                    ([quota, generic], '', 1, True),
                    ([generic], 'ERROR: ' + quota['message'], 1, True),
                    ([quota, {'type': 'turn.completed'}], '', 1, False),
                    ([quota, {'type': 'turn.started'}, generic], '', 1, False),
                    ([dict(type='item.completed', item=quota), generic], '', 1, False),
                    ([dict(type='turn.failed', error=dict(message='429 requests per minute'))], '', 1, False),
                    ([quota], '', 0, False)):
                (root/'events.jsonl').write_text('\n'.join(json.dumps(e) for e in events))
                (root/'stderr.log').write_text(stderr)
                self.assertEqual(bool(codex_quota_reason(root, code)), expected)
