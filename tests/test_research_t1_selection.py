"""Regression cases for the holding boundary, independent of review and entry pricing."""
import json
import subprocess
import sys
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from scripts import research_decision_review as review
from scripts import research_t1_selection as selection


class SelectionTests(TestCase):
    def setUp(self):
        self.doc = dict(meta=dict(currency='CNY'), price_map=dict(
            p1=dict(base=8), v50=dict(low=8, base=10, high=15), t1=dict(price_condition='接近V50基准时复核')))
        self.limit = dict(support_exit=11.04, support_basis='capacity after renewal',
                          cash_bridge='cash net of reinvestment covers two payments',
                          counter='fewer renewals', lower_required_exit=9.84, upper_required_exit=17.1)
        self.case = dict(start=10, years=2, rate=.1, payouts=[[1, .5], [2, .5]], exit=12,
                         exit_basis='central rollout case', required_exit=11.05, driver='renewals',
                         required='1.105', lower=dict(price=9, requirement='0.984'),
                         upper=dict(price=15, requirement='1.71'), why='requires renewal',
                         next='annual filing', selection=self.limit)

    def check(self):
        return review.holding_check(self.case, self.doc, select=True)

    def draft(self):
        fence = review.FENCE + '\n' + json.dumps(dict(holding=self.case)) + '\n' + chr(96)*3
        return dict(sections=[''] * 7 + [fence], quote=dict(t1=dict(price_condition='股价 ≥ 10 元/股')))

    def test_marker_separate_from_shared_inputs(self):
        task = dict(task_id='SZ-000001', data_pack_meta={})
        old = review.for_task(review.MARKER, task)
        new = review.for_task(review.MARKER+b'\n'+selection.MARKER, task)
        self.assertEqual(review.common_inputs(new), old)
        self.assertIn('stock-t1-selection/v1', review.instructions(new))
        self.assertNotIn('stock-t1-selection/v1', review.instructions(old))
        with self.assertRaisesRegex(ValueError, 'worksheet'):
            review.for_task(selection.MARKER, task)
        with self.assertRaisesRegex(ValueError, 'unknown'):
            review.common_inputs(dict(new, t1_selection='v99'))
        del self.case['selection']
        review.holding_check(self.case, self.doc)
        with self.assertRaises(ValueError):
            self.check()

    def test_distinct_central_exit_does_not_override_operating_breakpoint(self):
        result = self.check()
        self.assertGreater(result['scenario_pv'], 10)
        proof = result['selection']
        self.assertAlmostEqual(proof['previous_required_exit'], 11.0379)
        self.assertAlmostEqual(proof['supported_pv'], 12.09/1.21)
        self.assertEqual(proof, selection.preview(self.draft(), 'CNY'))
        self.case['exit'] = 10  # independently supportable upside above the central case
        self.assertEqual(proof, self.check()['selection'])

    def test_both_edges_and_rounding(self):
        for supported in (11.0379, 11.05):
            self.limit['support_exit'] = supported
            self.check()
        for supported, message in [(9.83, 'lower price'), (10.7, 'preceding quote'),
                                   (11.03789, 'preceding quote'), (11.05001, 'below supported')]:
            self.limit['support_exit'] = supported
            with self.subTest(supported=supported), self.assertRaisesRegex(ValueError, message):
                self.check()

    def test_currency_grid_and_fractional_horizon(self):
        self.case.update(years=.5, payouts=[], rate=.21, required_exit=11)
        self.limit.update(lower_required_exit=9.9, upper_required_exit=16.5, support_exit=10.995)
        self.check()
        self.doc['meta']['currency'] = 'HKD'
        with self.assertRaisesRegex(ValueError, 'preceding quote'):
            self.check()
        self.limit['support_exit'] = 10.999
        self.check()
        with self.assertRaisesRegex(ValueError, 'precision'):
            selection.check(dict(self.case, start=10.0001), Decimal('.001'))

    def test_missing_or_different_inputs_are_rejected(self):
        cases = dict(lower_required_exit=9.85, upper_required_exit=16.9,
                     support_exit=True, support_basis='', cash_bridge=' ', counter=None)
        for k, v in cases.items():
            self.case['selection'] = dict(self.limit, **{k: v})
            with self.subTest(k=k), self.assertRaises(ValueError):
                self.check()
        self.case['selection'] = self.limit
        self.case['upper']['price'] = 14
        self.limit['upper_required_exit'] = 15.89
        with self.assertRaisesRegex(ValueError, 'V50.high'):
            self.check()

    def test_absent_high_or_withheld_quote(self):
        self.doc['price_map']['v50'] = None
        self.doc['price_map']['t1']['price_condition'] = '股价≥10元/股'
        self.case['upper']['price'] = None
        with self.assertRaisesRegex(ValueError, 'requires null'):
            self.check()
        self.limit['upper_required_exit'] = None
        self.check()
        self.doc['price_map']['t1']['price_condition'] = '本轮不提供T1报价'
        self.case = None
        self.assertIsNone(self.check())
        self.assertEqual(selection.preview({'holding': None}, 'CNY'), dict(status='no_quote'))

    def test_draft_matches_its_own_quote_and_payments(self):
        draft = self.draft()
        draft['quote']['t1']['price_condition'] = '股价≥10.01元/股'
        with self.assertRaisesRegex(ValueError, 'quote/start'):
            selection.preview(draft, 'CNY')
        self.case['payouts'][0][0] = 3
        with self.assertRaisesRegex(ValueError, 'distribution'):
            selection.preview(self.draft(), 'CNY')

    def test_checker_runs_in_isolation(self):
        with TemporaryDirectory() as d:
            script = Path(d)/'checker.py'
            script.write_bytes(Path(selection.__file__).read_bytes())
            f = Path(d)/'draft.json'
            for value, ok in ((11.04, True), (10, False)):
                self.limit['support_exit'] = value
                f.write_text(json.dumps(self.draft()))
                r = subprocess.run([sys.executable, '-I', script, f, '--currency', 'CNY'],
                                   cwd=d, text=True, capture_output=True)
                self.assertEqual(r.returncode == 0, ok, r.stderr)
                if ok:
                    self.assertEqual(json.loads(r.stdout), self.check()['selection'])
                else:
                    self.assertIn('preceding quote', r.stderr)

    def test_workspace_gate_and_resumed_checker_immutability(self):
        from scripts import research_grok_draft as grok
        from scripts.research_runner import sha, write_new
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            data = b'{}'
            task = dict(data_pack=dict(path='data.json', sha256=sha(data)))
            write_new(root/'data.json', data)
            bundle = root/'bundle.json'
            write_new(bundle, b'{"sources":[]}')
            frozen = dict(frameworks={}, maintenance=None, research_baseline=None, earnings_input=None)
            checker = 'research_t1_selection.py'

            def setup(folder):
                folder.mkdir()
                return grok.stock_workspace(root, folder, root, task, frozen, bundle,
                                            sha(bundle.read_bytes()), write_new)

            old, _, hashes = setup(root/'old')
            self.assertFalse((old/checker).exists())
            self.assertNotIn(checker, hashes)
            frozen.update(decision_review={'t1_selection': selection.VERSION})
            for corrupt in (False, True):
                first = root/str(corrupt)
                workspace, _, hashes = setup(first)
                self.assertEqual(hashes[checker], sha(Path(selection.__file__).read_bytes()))
                write_new(first/'runner/workspace-inputs.json', json.dumps(hashes).encode())
                if corrupt:
                    (workspace/checker).write_bytes(b'changed')
                    with self.assertRaisesRegex(ValueError, 'workspace input changed'):
                        setup(first/'retry-1')
                else:
                    _, _, retry_hashes = setup(first/'retry-1')
                    self.assertEqual(retry_hashes, hashes)
