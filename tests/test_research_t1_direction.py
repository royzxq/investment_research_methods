"""T1 counterfactuals hold the cash path fixed only when they really are single-factor."""
import json
from decimal import Decimal as D
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scripts import research_decision_review as review
from scripts import research_quote_review as reviewer
from scripts import research_t1_selection as selection


class DirectionTests(TestCase):
    def setUp(self):
        self.limit = dict(support_exit=11.04, support_basis='volume', cash_bridge='distributable cash',
                          counter='若利润不足，S下降，T1下移。', lower_required_exit=9.84, upper_required_exit=17.1)
        self.case = dict(start=10, years=2, rate=.1, payouts=[[1, .5], [2, .5]], exit=12, exit_basis='central',
                         required_exit=11.05, driver='orders', required='1.105',
                         lower=dict(price=9, requirement='0.984'), upper=dict(price=15, requirement='1.71'),
                         why='renewal', next='results', selection=self.limit)
        self.doc = dict(meta=dict(currency='CNY'), price_map=dict(
            p1=dict(base=8), v50=dict(low=8, base=10, high=15), t1=dict(price_condition='接近V50基准时复核')))
        self.old = review.MARKER + b'\n' + selection.MARKER
        self.new = self.old + b'\n' + selection.DIRECTION_MARKER

    def test_enabled_only_by_complete_frozen_contract(self):
        task = dict(task_id='SZ-000001', data_pack_meta={})
        old, new = [review.for_task(text, task) for text in (self.old, self.new)]
        self.assertEqual(new, dict(old, t1_direction='v1'))
        self.assertEqual(review.common_inputs(new), review.common_inputs(old))
        self.assertIn('stock-t1-direction/v1', review.instructions(new))
        self.assertNotIn('stock-t1-direction/v1', review.instructions(old))
        with self.assertRaisesRegex(ValueError, 'requires T1 selection'):
            review.for_task(selection.DIRECTION_MARKER, task)
        with self.assertRaisesRegex(ValueError, 'direction version'):
            review.common_inputs(dict(new, t1_direction='v2'))

    def test_draft_and_delivery_detect_same_conflict_and_preserve_history(self):
        self.limit['counter'] = '若经营走弱或公司分红，S需采用更低经营利润或扣除分配后重算，T1上移。'
        previous = review.holding_check(self.case, self.doc, select=True)
        self.assertNotIn('direction', previous['selection'])
        self.assertEqual(selection.preview(self.case, 'CNY'), previous['selection'])
        with self.assertRaisesRegex(ValueError, 'counter direction'):
            review.holding_check(self.case, self.doc, select=True, direction=True)
        with self.assertRaisesRegex(ValueError, 'counter direction'):
            selection.preview(self.case, 'CNY', direction=True)
        self.limit['counter'] = '若经营走弱，S下降则T1下移。若另行分红，需扣除已派现金后重算，净影响未定。'
        self.assertEqual(review.holding_check(self.case, self.doc, select=True, direction=True)['selection'],
                         selection.preview(self.case, 'CNY', direction=True))

    def test_explicit_single_factor_reversals(self):
        for text in ['S下降，T1上移。', 'S下降，复评点上移。', '若支持末值上升，复评起点应当下调', 'S降低时，T1随之上升',
                     'S上调，T1降低', 'S下移则T1应提高', 'S下降，T1下移。若S上升，T1下移。']:
            with self.subTest(text=text):
                self.assertIsNotNone(selection.counter_conflict(text))

    def test_condition_scope_and_independent_judgments(self):
        for text in ['若销量下降，S下移，原价不再有支持。若销量回升，则上移界限。',
                     '若盈利下降但资本开支也下降，T1上移。', 'S下降，T1不能上移。', 'S下降不代表T1上移。',
                     'S下降，T1上移不成立。', 'S下降，T1上移的说法错误。', '若h从9%降至6%，S下降，T1上移。', 'S下移，T1取整持平。', 'S下降，T1下移。若需求更强，T1上调。',
                     'S改用更低盈利或扣除分配后重算，T1下移。', '若S下降，T1上移还是下移取决于分配。',
                     '由于回报要求降低，S下降，T1上移。', 'S下降且分配增加，重算后T1上移。',
                     '若分配增加，S下降，T1上移。', '同时调整期限与S上升，T1下降。',
                     '价格低于P1也能独立设定T1。', '未明确方向，需要核实上游现金。']:
            with self.subTest(text=text):
                self.assertIsNone(selection.counter_conflict(text))

    def test_fixed_path_uses_discounted_payouts_and_actual_horizon(self):
        probe = selection.preview(self.case, 'CNY', direction=True)['direction']
        self.assertAlmostEqual(probe['base']['continuous'], (11.04+1.05)/1.21)
        self.assertAlmostEqual(probe['higher']['continuous']-probe['base']['continuous'], 1/1.21)
        self.assertAlmostEqual(probe['base']['continuous']-probe['lower']['continuous'], 1/1.21)
        self.case.update(years=.5, payouts=[], rate=.21, required_exit=11)
        self.limit.update(lower_required_exit=9.9, upper_required_exit=16.5, support_exit=10.999)
        self.assertAlmostEqual(selection.preview(self.case, 'HKD', direction=True)['direction']['per_unit'], 1/1.1)

    def test_joint_payout_can_reverse_the_net_sign(self):
        # H=1, 10% return, S falls by 1 but the distribution grows by 2.
        def base(s, dividend):
            return selection.direction_probe(D(s), D(dividend)/D('1.1'), D('1.1'), D('.01'))['base']
        self.assertLess(base(10, 0)['continuous'], base(11, 0)['continuous'])
        self.assertGreater(base(10, 2)['continuous'], base(11, 0)['continuous'])

    def test_grid_equality_does_not_force_a_price_move_and_never_probe_negative_S(self):
        probe = selection.direction_probe(D('.0002'), D('4.001'), D(1), D('.01'))
        self.assertEqual(probe['lower']['support_exit'], 0)
        self.assertLess(probe['lower']['continuous'], probe['base']['continuous'])
        self.assertEqual(probe['lower']['first_grid'], probe['base']['first_grid'])
        self.assertIsNone(selection.direction_probe(D(0), D(4), D(1), D('.01'))['lower'])
        self.assertEqual(selection.preview({'holding':None}, 'HKD', direction=True), {'status':'no_quote'})

    def test_reviewer_receives_numeric_probe_only_on_opt_in(self):
        result = dict(status='unresolved', reason='conflicting paths', citation='visible')
        probe = selection.preview(self.case, 'CNY', direction=True)['direction']
        args = ('codex', 10, 'condition', 'visible', 'offline', 1, None, {})
        with patch.object(reviewer, 'collect_review', return_value=result) as collect:
            reviewer.review_t1_purpose(*args, holding=self.case)
            self.assertNotIn('fixed_cash_flow_probe', collect.call_args.args[0])
            self.assertNotIn('逐句核', collect.call_args.kwargs['prompt'])
            reviewer.review_t1_purpose(*args, holding=self.case, direction=probe)
            self.assertEqual(collect.call_args.args[0]['fixed_cash_flow_probe'], probe)
            self.assertIn('逐句核', collect.call_args.kwargs['prompt'])

    def test_standalone_checker_in_single_stock_workspace(self):
        with TemporaryDirectory() as d:
            script = Path(d)/'checker.py'
            script.write_bytes(Path(selection.__file__).read_bytes())
            f = Path(d)/'input.json'
            self.limit['counter'] = 'S上升，T1下降。'
            f.write_text(json.dumps(self.case))
            cmd = [sys.executable, '-I', script, f, '--currency', 'CNY']
            self.assertEqual(run(cmd, cwd=d, capture_output=True).returncode, 0)
            r = run(cmd + ['--t1-direction'], cwd=d, text=True, capture_output=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn('counter direction', r.stderr)
