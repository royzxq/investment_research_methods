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
        with patch.object(review, 'collect_review', side_effect=[
                dict(p1=self.decision, t1=bad), TimeoutError()]) as model:
            results = review.adjudicate(fields, self.reports, 'codex', 1)
            self.assertEqual(list(model.call_args.args[0]), ['t1'])
        self.assertEqual(results['p1'], self.decision)
        self.assertEqual(results['t1'], dict(supported=[], error='TimeoutError'))
        self.assertEqual(review.aggregate(fields, results)['t1']['method'], 'review_failed')

    def test_reviewer_reads_reports_and_requires_matching_excerpts(self):
        with tempfile.TemporaryDirectory() as tmp:
            cli = Path(tmp)/'mock-codex'
            cli.write_text(
                '#!/usr/bin/env python3\nimport json, sys\nfrom pathlib import Path\n'
                'assert "read-only" in sys.argv\n'
                'data = json.loads(sys.stdin.read().split("\\n", 1)[1])\n'
                'assert data["reports"]["dsh"].startswith("dsh completed research")\n'
                'out = Path(sys.argv[sys.argv.index("--output-last-message") + 1])\n'
                'out.write_text(' + repr(json.dumps(dict(p1=self.decision))) + ')\n')
            cli.chmod(0o700)
            self.assertEqual(review.collect_review(self.fields, self.reports, str(cli), 10)['p1'], self.decision)
