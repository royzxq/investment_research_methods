"""Exercise the frozen worksheet with real offline batches and dated receipts."""
import json
import unittest
from unittest.mock import patch

from scripts import investment_maintenance as maintenance, investment_review_checklist as checklist
from scripts import research_runner as runner
from scripts.stock_ai_watchlist import cutoff
import test_earnings_scorecard as earnings
import test_investment_maintenance as handoffs


class ChecklistTests(unittest.TestCase):
    def setUp(self):
        self.flow = earnings.EarningsFlowTests('test_both_seats_keep_vintages_settle_and_skip_repeat')
        self.flow.setUp()
        self.addCleanup(self.flow.doCleanups)
        self.root = self.flow.f.methods.resolve()
        self.h = handoffs.MaintenanceTests()
        self.h.root = self.root
        self.day = '2026-10-11'
        self.by = cutoff(self.day + 'T11:00:00+08:00')
        self.run = self.root / 'output/runs/investment' / self.day / ('b' * 32)
        self.security = self.flow.task['task_id']

    def handoff(self):
        data = self.h.package(day='2026-10-10')
        for i, day in enumerate(['2026-10-07', '2026-10-08', '2026-10-09']):
            company = self.security if i < 2 else 'HK-09988'
            data['rule_evaluations'].append(dict(rule_id='rate', rule_status='adopted',
                result='triggered', as_of=data['as_of'], trigger_date=day, affected_objects=[company],
                evidence=[data['reports']['market_research']]))
            data['reviews'].append(dict(company=company, trigger_id='rate', trigger_date=day,
                identified_at=data['as_of'], evidence_cutoff=data['as_of'], status='pending',
                methods=data['methods'], current_followup='window ' + str(i)))
        return data

    def prepare(self, record=None):
        if record:
            maintenance.write_handoff(self.root, record)
        with patch.object(runner, 'stamp', return_value=self.day + 'T09:00:01+08:00'):
            self.flow.prepare(self.day, 'b')

    def test_absent_handoff_is_not_zero_and_no_migration(self):
        self.prepare()
        result = checklist.collect(self.root, self.run)
        self.assertIsNone(result['companies'])
        self.assertIsNone(result['summary'])
        self.assertIn('数量未知', checklist.markdown(result))
        missing = self.root / 'output/runs/investment' / self.day / ('e' * 32)
        missing.mkdir()
        (missing / 'request.json').write_bytes((self.run / 'request.json').read_bytes())
        with self.assertRaises(FileNotFoundError):
            checklist.collect(self.root, missing)
        self.assertFalse((missing / 'framework-snapshot').exists())

    def test_frozen_only_two_windows_no_live_reads_or_writes(self):
        data = self.handoff()
        self.prepare(data)
        (self.root / data['reports']['change_decision']['path']).write_text('later revision')
        (self.root / 'framework/investment_framework.md').write_text('new method')

        def inventory():
            return {p: p.read_bytes() for p in self.run.rglob('*') if p.is_file()}

        before = inventory()
        with patch.object(checklist.reconcile, '_delivery', side_effect=AssertionError('lookahead')):
            result = checklist.collect(self.root, self.run)
            self.assertEqual(result, checklist.collect(self.root, self.run))
        self.assertEqual(before, inventory())
        self.assertEqual(result['summary']['pending'], 2)
        stock, = result['companies']
        self.assertIsNone(stock['comparison'])
        self.assertEqual(stock['baseline']['status'], 'missing')
        self.assertEqual([q['trigger_date'] for q in stock['issues']], ['2026-10-07', '2026-10-08'])
        self.assertEqual([q['position'] for q in stock['issues']], [1, 2])
        self.assertIn('window 1', checklist.markdown(result))
        self.assertNotIn('HK-09988', checklist.markdown(result))
        with self.assertRaisesRegex(ValueError, 'outside frozen batch'):
            checklist.collect(self.root, self.run, company='HK-09988')
        with self.assertRaisesRegex(ValueError, 'outside frozen plan'):
            checklist.collect(self.root, self.run, 'grok')
        with self.assertRaisesRegex(ValueError, 'precedes batch capture'):
            checklist.collect(self.root, self.run, by=cutoff(self.day + 'T08:00:00+08:00'))

    def test_tampered_frozen_source_fails_without_live_fallback(self):
        data = self.handoff()
        self.prepare(data)
        original = data['reports']['change_decision']['path']
        frozen = self.run / 'framework-snapshot/maintenance' / original
        frozen.chmod(0o600)
        frozen.write_text('changed')
        with self.assertRaisesRegex(ValueError, 'mismatch'):
            checklist.collect(self.root, self.run)

    def test_future_focused_cutoff_fails(self):
        data = self.handoff()
        data['focused_evidence_cutoff'] = '2026-10-11T10:00:00+08:00'
        self.prepare(data)
        with self.assertRaisesRegex(ValueError, 'after snapshot'):
            checklist.collect(self.root, self.run, by=self.by)

    def test_producer_input_cannot_be_swapped(self):
        self.prepare(self.handoff())
        folder = self.run / 'execution' / self.security
        path = folder / 'codex/input.json'
        path.chmod(0o600)
        path.write_bytes((folder / 'dsh/input.json').read_bytes())
        with self.assertRaisesRegex(ValueError, 'input record'):
            checklist.collect(self.root, self.run)

    def test_strategy_switch_retains_scope_history_and_unknown_pending_without_handoff(self):
        self.flow.publish('2026-10-06', 'a')
        self.prepare()
        old = dict(strategy='non_dividend',
                   controls=dict(entry=dict(status='blocked', refs=['R4', 'R6']),
                                 holding=dict(status='review_required', refs=['CF'])),
                   monitoring=[dict(id='margin')])
        new = dict(strategy='dividend', contract={},
                   controls=dict(entry=dict(status='blocked', refs=['R4', 'TEMP']),
                                 holding=dict(status='review_required', refs=['CF'])),
                   monitoring=[dict(id='margin_updated')])
        with patch.object(checklist, '_strategy', return_value='dividend'), \
                patch.object(checklist, '_pair', side_effect=[old, new]):
            result = checklist.collect(self.root, self.run, by=self.by, company=self.security)
        self.assertIsNone(result['summary'])
        stock, = result['companies']
        self.assertIsNone(stock['issues'])
        self.assertTrue(stock['comparison']['strategy_changed'])
        delta = stock['comparison']['scope_changes']
        self.assertEqual(delta['entry']['no_longer_listed'], ['R6'])
        self.assertEqual(delta['entry']['added'], ['TEMP'])
        self.assertEqual(delta['holding']['retained'], ['CF'])
        self.assertIsNone(delta['add'])
        self.assertEqual(delta['monitoring']['no_longer_listed'], ['margin'])

    def test_duplicate_windows_require_identity_review_even_with_a_matching_control(self):
        data = self.handoff()
        row = dict(data['reviews'][0], origin_control='rate')
        item = checklist._question(self.root, data, 1, row, {}, True, {}, {}, '',
                                   {'current': None}, {'constraints': [dict(id='rate', status='clear')]})
        self.assertEqual(item['finding'], 'check_identity_or_dates')
        self.assertEqual(item['same_id_control']['status'], 'clear')
        self.assertEqual(item['status'], 'pending')
        self.assertTrue(all(v is None for v in item['manual_review'].values()))

    def test_other_batch_same_day_or_edited_report_cannot_fill_target(self):
        self.flow.publish('2026-10-06', 'a')
        path = next(self.root.glob('research/investment/companies/*/*/*-price-map-codex.json'))
        report = next(path.parent.glob('*-research-codex.md'))
        targets = dict(report_path=report.relative_to(self.root).as_posix(),
                       price_map_path=path.relative_to(self.root).as_posix())
        run = self.root / 'output/runs/investment/2026-10-06' / ('a' * 32)
        def pair(batch):
            return checklist._pair(self.root, targets, self.flow.task, 'codex', self.by, set(), {}, run=batch)
        self.assertIsNotNone(pair(run))
        self.assertIsNone(pair(run.with_name('b' * 32)))
        report.chmod(0o600)
        report.write_text(report.read_text() + ' changed')
        self.assertIsNone(pair(run))

    def test_pair_requires_batch_receipt_and_never_closes_either_window(self):
        self.flow.publish('2026-10-06', 'a')
        maintenance.write_handoff(self.root, self.handoff())
        with patch.object(runner, 'stamp', return_value=self.day + 'T09:00:01+08:00'):
            self.flow.publish(self.day, 'b')
        result = checklist.collect(self.root, self.run, by=self.by)
        stock, = result['companies']
        self.assertEqual(stock['comparison']['previous']['batch_id'], 'a' * 32)
        self.assertEqual(stock['comparison']['current']['batch_id'], 'b' * 32)
        self.assertEqual(result['summary']['verified_pairs'], 1)
        self.assertEqual(result['summary']['findings'], {'check_substantive_coverage': 2})
        for q in stock['issues']:
            self.assertEqual(q['status'], 'pending')
            self.assertTrue(all(v is None for v in q['manual_review'].values()))
        early = checklist.collect(self.root, self.run, by=cutoff(self.day + 'T09:59:59+08:00'))
        self.assertEqual(early['summary']['findings'], {'no_verified_pair': 2})
        self.assertIsNone(early['companies'][0]['comparison']['current'])
        receipt = self.root / stock['comparison']['current']['receipt']['path']
        receipt.rename(receipt.with_suffix('.hidden'))
        self.assertEqual(checklist.collect(self.root, self.run, by=self.by)['summary']['verified_pairs'], 0)
        dsh = checklist.collect(self.root, self.run, 'dsh', by=self.by)
        self.assertEqual(dsh['summary']['verified_pairs'], 1)
        self.assertEqual(dsh['companies'][0]['comparison']['previous']['generator'], 'dsh')
        json.dumps(dsh, allow_nan=False)

    def test_correction_withholds_extract_and_withdrawn_baseline_is_not_recovered(self):
        self.flow.publish('2026-10-06', 'a')
        report = next(self.root.glob('research/investment/companies/*/*/*-research-codex.md'))
        ref = maintenance.file_ref(self.root, report, as_of='2026-10-06')
        data = self.handoff()
        data['statement_corrections'] = [dict(company=self.security, source=ref, scope='bad ratio',
                                              status='invalidated')]
        self.prepare(data)
        stock, = checklist.collect(self.root, self.run, by=self.by)['companies']
        self.assertEqual(stock['baseline']['status'], 'check_correction')
        self.assertNotIn('conclusion', stock['baseline'])
        self.assertIsNone(stock['comparison']['previous'])
        self.assertIn('bad ratio', checklist.markdown(checklist.collect(self.root, self.run)))
        frozen = stock['baseline']['report']
        result, audit, header = checklist._baseline(self.run / 'framework-snapshot', frozen, self.flow.task,
                                                    'codex', self.day, {ref['sha256']}, [])
        self.assertEqual((result['status'], audit, header), ('withdrawn', {}, ''))

    def test_origin_needs_report_day_method_and_unique_id(self):
        original = dict(origin_report_sha256='abc', origin_method_file_sha256='m1',
                        origin_control='R6', origin_valuation_date='2026-10-06')
        previous = dict(report=dict(sha256='abc'), valuation_date='2026-10-06', status='frozen')
        audit = dict(constraints=[dict(id='R6', status='blocking', release_conditions=['check filing'])])
        exact = checklist._origin(original, previous, audit, 'm1')
        self.assertEqual(exact['control']['release_conditions'], ['check filing'])
        for key, status in [('origin_report_sha256', 'outside_baseline'), ('origin_method_file_sha256', 'check_identity'),
                            ('origin_valuation_date', 'check_identity'), ('origin_control', 'check_mapping')]:
            result = checklist._origin(dict(original, **{key: 'other'}), previous, audit, 'm1')
            self.assertEqual(result['status'], status)
            self.assertIsNone(result.get('control'))
        audit['constraints'] *= 2
        self.assertIsNone(checklist._origin(original, previous, audit, 'm1')['control'])
