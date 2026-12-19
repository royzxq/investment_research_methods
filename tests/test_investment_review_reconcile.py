"""Offline issue reconciliation, including real synthetic runner receipts."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from scripts import investment_review_reconcile as reconcile
from scripts import investment_maintenance as maintenance
from scripts.stock_ai_watchlist import cutoff
import test_investment_maintenance as handoffs
import test_earnings_scorecard as earnings


class ReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.fixture = handoffs.MaintenanceTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root = self.fixture.root
        self.by = cutoff('2026-10-11')

    def record(self):
        row = self.fixture.package()
        for day in ('2026-10-07', '2026-10-08'):
            row['rule_evaluations'].append(dict(rule_id='rate', rule_status='adopted', result='triggered',
                as_of='2026-10-11', trigger_date=day, affected_objects=['HK-06886'],
                evidence=[row['reports']['market_research']]))
            row['reviews'].append(dict(company='HK-06886', trigger_id='rate', trigger_date=day,
                evidence_cutoff='2026-10-11', status='pending', methods=row['methods']))
        return row

    def delivery(self, generator='codex', security='HK-06886', day='2026-10-11'):
        report = self.root / f'{security}-{day}-{generator}.md'
        report.write_text(report.name)
        return dict(security=security, generator=generator, valuation_date=day,
                    research_at='2026-10-11T15:00:00+08:00', report=maintenance.file_ref(self.root, report),
                    fingerprints=reconcile._fingerprints(self.root, self.fixture.live_methods()))

    def test_no_history_or_mismatched_method_is_not_zero_pending(self):
        self.assertIsNone(reconcile.collect(self.root, self.by)['issues'])
        path = maintenance.write_handoff(self.root, self.record())
        (self.root / 'framework/investment_framework.md').write_text('new method')
        self.assertIsNone(reconcile.collect(self.root, self.by)['issues'])
        out = reconcile.collect(self.root, self.by, path)
        self.assertIsNone(out['selection']['selected_id'])
        self.assertTrue(out['handoff']['comparison_only'])
        self.assertEqual(out['summary']['findings'], {'no_verified_pair': 2})
        with self.assertRaisesRegex(ValueError, 'cutoff'):
            reconcile.collect(self.root, cutoff('2026-10-10'), path)

    def test_two_windows_same_company_and_peers_never_count_as_multiple_closures(self):
        record = self.record()
        decision = self.root / record['reports']['change_decision']['path']
        decision.write_text('|HK-06886|rate|2026-10-08|10/11|fixture|second question|\n')
        record['reports']['change_decision'] = maintenance.file_ref(self.root, decision, as_of=record['as_of'])
        path = maintenance.write_handoff(self.root, record)
        before = path.read_bytes()
        deliveries = [self.delivery(), self.delivery('dsh'), self.delivery(security='SH-601688')]
        with patch.object(reconcile, '_inventory', return_value=(deliveries, [])):
            out = reconcile.collect(self.root, self.by)
        self.assertEqual(out['summary']['findings'], {'check_substantive_coverage': 2})
        self.assertEqual([r['trigger_date'] for r in out['issues']], ['2026-10-07', '2026-10-08'])
        self.assertEqual(out['issues'][0]['decision_rows'], [])
        self.assertEqual(out['issues'][1]['decision_rows'][0]['question'], 'second question')
        for item in out['issues']:
            self.assertEqual(len(item['candidates']), 2)
            self.assertEqual(item['status'], 'pending')
            self.assertIsNone(item['manual_review'])
            self.assertEqual([e['trigger_date'] for e in item['trigger_evaluations']], [item['trigger_date']])
        self.assertEqual(path.read_bytes(), before)

    def test_later_receipt_does_not_move_valuation_cutoff_or_waive_compatibility(self):
        path = maintenance.write_handoff(self.root, self.record())
        former = self.delivery(day='2026-10-10')
        (self.root / 'framework/investment_framework.md').write_text('updated rules')
        current = self.delivery()
        with patch.object(reconcile, '_inventory', return_value=([former], [])):
            out = reconcile.collect(self.root, self.by, path)
        self.assertEqual(out['summary']['findings'], {'dated_reassessment_required': 2})
        with patch.object(reconcile, '_inventory', return_value=([current], [])):
            out = reconcile.collect(self.root, self.by, path)
        self.assertEqual(out['summary']['findings'], {'method_review_required': 2})
        self.assertTrue(out['issues'][0]['candidates'][0]['matches_live_methods'])
        self.assertFalse(out['issues'][0]['candidates'][0]['methods_match'])

    def test_focused_evidence_can_be_later_than_weekly_cutoff(self):
        record = dict(self.record(), evidence_cutoff='2026-10-11T02:00:00+08:00',
                      focused_evidence_cutoff='2026-10-11T19:45:00+08:00')
        path = maintenance.write_handoff(self.root, record)
        for compare in (None, path):
            with self.assertRaisesRegex(ValueError, 'later than requested'):
                reconcile.collect(self.root, cutoff('2026-10-11T19:44:59+08:00'), compare)
            out = reconcile.collect(self.root, cutoff('2026-10-11T19:45:00+08:00'), compare)
            self.assertEqual(out['summary']['pending'], 2)

    def test_future_handoff_or_changed_source_cannot_be_used(self):
        record = dict(self.record(), evidence_cutoff='2026-10-11T09:00:00+08:00')
        path = maintenance.write_handoff(self.root, record)
        with self.assertRaisesRegex(ValueError, 'later than requested'):
            reconcile.collect(self.root, cutoff('2026-10-11T08:59:00+08:00'), path)
        (self.root / record['reports']['market_research']['path']).write_text('changed')
        with self.assertRaisesRegex(ValueError, 'hash changed'):
            reconcile.collect(self.root, self.by, path)

    def test_verified_pair_receipts_and_withdrawal_are_independent_from_file_discovery(self):
        flow = earnings.EarningsFlowTests('test_both_seats_keep_vintages_settle_and_skip_repeat')
        flow.setUp()
        self.addCleanup(flow.doCleanups)
        flow.publish('2026-10-06', 'a')
        root = Path(flow.f.methods).resolve()
        reviews = [dict(company='SH-600066', trigger_date='2026-10-05')]
        early = cutoff('2026-10-06T09:59:00+08:00')
        self.assertEqual(reconcile._inventory(root, reviews, early, set())[0], [])
        rows, gaps = reconcile._inventory(root, reviews, self.by, set())
        self.assertEqual(gaps, [])
        self.assertEqual({r['generator'] for r in rows}, {'codex', 'dsh'})
        self.assertEqual(reconcile._origin(root, dict(origin_report_sha256=rows[0]['report']['sha256'],
            origin_valuation_date='2026-10-06', origin_method_file_sha256='0' * 64), rows)['status'],
            'unverified_origin')
        kept, gaps = reconcile._inventory(root, reviews, self.by, {rows[0]['report']['sha256']})
        self.assertEqual(kept, rows[1:])
        self.assertIn('withdrawn source', gaps[0]['reason'])
        price = root / rows[1]['price_map']['path']
        price.write_bytes(price.read_bytes() + b' ')
        self.assertIsInstance(json.loads(price.read_text()), dict)
        kept, gaps = reconcile._inventory(root, reviews, self.by, set())
        self.assertEqual(kept, rows[:1])
        self.assertEqual(len(gaps), 1)
