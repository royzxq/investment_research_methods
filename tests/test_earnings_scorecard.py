"""Frozen forecasts through real prepare, both offline CLI seats, publication and re-prepare."""
from copy import deepcopy
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from scripts import earnings_scorecard as scores, research_runner as runner
import test_research_shared_evidence as shared_fixtures


class EarningsFlowTests(unittest.TestCase):
    def setUp(self):
        self.f = shared_fixtures.SharedEvidenceTests('test_scheduler_orders_each_pair_and_still_parallelizes_stocks')
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.f.request['tasks'] = self.f.request['tasks'][:1]
        self.task = self.f.request['tasks'][0]

    def prepare(self, day, tag, earnings=False):
        self.f.request.update(valuation_date=day, created_at=day+'T09:00:00+08:00', batch_id=tag*32)
        self.task['sources'] = ['earnings_disclosure'] if earnings else ['candidate_review']
        self.f.request_path.write_bytes(runner.encode(self.f.request))
        return self.f.prepare()

    def publish(self, day, tag, *, earnings=False, mode='success'):
        self.prepare(day, tag, earnings)
        cards = {}
        with patch.dict(os.environ, MOCK_MODE=mode), patch.object(runner, 'stamp', return_value=day+'T10:00:00+08:00'):
            for generator in ('codex', 'dsh'):
                entry = json.loads(self.f.execute(generator).read_text())['results'][0]
                self.assertEqual(entry['status'], 'completed', entry['reason'])
                cards[generator] = scores.extract((self.f.methods/entry['report']['path']).read_text())
        return cards

    def test_both_seats_keep_vintages_settle_and_skip_repeat(self):
        self.publish('2026-10-06', 'a')
        self.publish('2026-12-02', 'b')  # intervening price-driven review
        pending = self.publish('2027-01-08', 'c', earnings=True)  # preliminary release, no comparable actual
        for card in pending.values():
            self.assertEqual([r['status'] for r in card['reviews']], ['unavailable']*4)
        settled = self.publish('2027-03-01', 'd', earnings=True, mode='score_actual')
        for generator, card in settled.items():
            self.assertEqual(len(card['reviews']), 4)
            delta = 2 if generator == 'codex' else 4
            for row in card['reviews']:
                self.assertIn('-research-'+generator, row['original']['report'])
                self.assertEqual(row['errors'], dict(signed=delta, absolute=delta, benchmark_absolute=8, improvement=8-delta))
                self.assertTrue(row['valuation_changed'])
                self.assertFalse(row['holding_changed'])
        run = self.prepare('2027-03-02', 'e', earnings=True)
        _, snapshot = runner.snapshot_hashes(run)
        for generator in settled:
            self.assertEqual(runner.scorecard_input(run, snapshot, self.task, generator)['due'], {})

    def test_missing_scorecard_or_omitted_due_review_blocks_publication(self):
        self.prepare('2026-10-06', 'a')
        with patch.dict(os.environ, MOCK_MODE='missing_scorecard'):
            entry = json.loads(self.f.execute('codex').read_text())['results'][0]
            self.assertIn('scorecard block', entry['reason'])
            self.assertIsNone(entry['report'])
        self.publish('2026-10-07', 'b')
        self.prepare('2027-03-01', 'c', earnings=True)
        with patch.dict(os.environ, MOCK_MODE='skip_earnings_review'), patch.object(runner, 'stamp', return_value='2027-03-01T10:00:00+08:00'):
            entry = json.loads(self.f.execute('codex').read_text())['results'][0]
            self.assertEqual(entry['status'], 'failed')
            self.assertIsNone(entry['price_map'])

    def test_old_frozen_delivery_and_historical_receipt_gaps(self):
        with patch.object(runner, 'NEW_CONTRACT', runner.NEUTRAL_CONTRACT):
            old = self.prepare('2026-10-05', 'a')
        previous = (old/'execution'/self.task['task_id']/'codex/prompt.txt').read_bytes()
        runner.verify_prepared(old, self.f.request_path.read_bytes(), self.f.methods)
        self.assertNotIn(b'earnings-scorecard', previous)
        self.publish('2026-10-06', 'b')
        receipt = self.f.run/'execution'/self.task['task_id']/'codex/entry.json'
        receipt.unlink()
        run = self.prepare('2027-03-01', 'c', earnings=True)
        _, snap = runner.snapshot_hashes(run)
        context = runner.scorecard_input(run, snap, self.task, 'codex')
        self.assertTrue(context['due'])
        self.assertTrue(all(r['available_at'] is None for r in context['due'].values()))
        path = run/'framework-snapshot'/runner.scorecard_path(self.task, 'codex')
        path.chmod(0o600)
        path.write_text('{}')
        with self.assertRaisesRegex(ValueError, 'file mismatch'):
            runner.verify_prepared(run, self.f.request_path.read_bytes(), self.f.methods)


class EarningsScoringTests(unittest.TestCase):
    def setUp(self):
        self.f = dict(id='margin', metric='gross margin', basis='group', unit='%', period_start='2026-01-01',
                      period_end='2026-12-31', value=0, benchmark=-1.5, benchmark_source='FY25 table 2',
                      benchmark_as_of='2026-03-20', valuation_driver='operating earnings')
        self.context = dict(schema=scores.SCHEMA, generator='dsh', code='00700.HK', valuation_date='2027-03-15',
                            cutoff='2027-03-15T12:00:00+08:00', earnings_trigger=True, due={
                                'a/margin': dict(forecast=self.f, available_at='2027-01-01T08:00:00+08:00', report='prior.md')})
        self.card = {k:self.context[k] for k in ('schema','generator','code','valuation_date')}
        self.card.update(batch_id='b'*32, forecasts=[{**self.f,'period_end':'2027-06-30'},
            {**self.f,'id':'revenue','metric':'revenue','unit':'HKD million','period_end':'2027-06-30'}],
            forecast_gap=None, reviews=[dict(ref='a/margin',status='scored',actual=-0.5,
            actual_basis={k:self.f[k] for k in ('metric','basis','unit','period_start','period_end')},
            published_at='2027-03-14',filing_kind='periodic_report',source='https://issuer.example/annual',locator='table 3',reason='consolidated FY',
            valuation_changed=False,valuation_effect='within bounds',holding_changed=True,holding_effect='cash coverage weakens thesis')])

    def test_checked_arithmetic_identity_deadline_and_basis(self):
        card = scores.complete(self.card, self.context, self.card['batch_id'])
        self.assertEqual(card['reviews'][0]['errors'], dict(signed=0.5, absolute=0.5, benchmark_absolute=1, improvement=0.5))
        price = {'price_map':{'mode':'tracking'}}
        body = scores.render(self.card, self.context, self.card['batch_id'])
        scores.validate_report(body, self.context, self.card['batch_id'], price)
        with self.assertRaisesRegex(ValueError, 'calculated errors'):
            scores.validate_report(body.replace('"signed": 0.5', '"signed": -0.5'), self.context, self.card['batch_id'], price)
        for key, bad in [('published_at','2027-03-15T12:01:00+08:00'), ('published_at','2027-01-01'),
                         ('source',''), ('filing_kind','forecast'), ('actual',True), ('valuation_changed',None),
                         ('actual_basis',{**self.card['reviews'][0]['actual_basis'],'unit':'fraction'})]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                wrong = deepcopy(self.card)
                wrong['reviews'][0][key] = bad
                scores.complete(wrong, self.context, self.card['batch_id'])
        with self.assertRaises(ValueError):
            scores.complete(self.card,{**self.context,'generator':'codex'}, self.card['batch_id'])

    def test_revisions_share_one_actual_and_published_results_cannot_be_forecast_again(self):
        card, context = deepcopy(self.card), deepcopy(self.context)
        context['due']['b/margin'] = deepcopy(context['due']['a/margin'])
        context['due']['b/margin']['forecast']['value'] = 0.3
        card['reviews'].append({**card['reviews'][0], 'ref':'b/margin', 'actual':0.1})
        with self.assertRaisesRegex(ValueError, 'different actuals'):
            scores.complete(card, context, card['batch_id'])
        card['reviews'][1]['actual'] = card['reviews'][0]['actual']
        card['forecasts'][0] = self.f
        with self.assertRaisesRegex(ValueError, 'already disclosed'):
            scores.complete(card, context, card['batch_id'])

    def test_count_duplicates_and_unavailable_exception(self):
        for forecasts in ([], [self.f], [self.f]*2, [self.f]*4):
            with self.assertRaises(ValueError):
                scores.complete({**self.card,'forecasts':forecasts}, self.context, self.card['batch_id'])
        with self.assertRaises(ValueError):
            scores.complete({**self.card,'forecasts':[]}, self.context, self.card['batch_id'], unavailable=True)
        scores.complete({**self.card,'forecasts':[],'forecast_gap':'issuer suspended reporting'}, self.context,
                        self.card['batch_id'], unavailable=True)
