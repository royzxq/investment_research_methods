"""Offline counterexamples for the v15 T1 prose checks."""
from copy import deepcopy
from decimal import Decimal as D
from pathlib import Path
import unittest
from unittest.mock import patch

from scripts import research_decision_review as review, research_quote_review as judge
from scripts import research_t1_cash as cash, research_t1_claims as claims


def example(start='10.00', moved='0.05', time='1', tick='.01', cross=False):
    # This branch transfers money from the terminal value to a payment.
    # With h=10%, two years and t=1 its PV increases by moved*10%/1.21.
    rate, amount = D('.10'), D(moved)
    s = D('12.1')
    path = dict(bridge='同额提前派发，期末减去已付金额。', payouts=[[D(time), amount]],
                support_exit=s-amount, cash_only=True)
    branches = [dict(condition='提前分配', direction='up' if D(time)<2 else 'flat', paths=[path])]
    case = dict(years=2, rate=rate, start=D(start), payouts=[[D(time), D(0)]],
                selection=dict(support_exit=s, cash_bridge='未派的模型股利差额只在期末加一次。',
                               support_basis='按证据选择。', counter='分配时点改变。'),
                cash_review=dict(basis='不含历史派息。', branches=branches))
    paths = []
    cash.joint(branches, case, D(tick), cash.payments(case['payouts'], D(2)), cross, trace=paths)
    return case, paths


class ClaimTests(unittest.TestCase):
    def setUp(self):
        self.case, self.paths = example()
        self.line = '第一笔现金增加0.05元且S减少0.05元时，现金提前使连续边界上移，'

    def verify(self, line):
        claims.check(line, self.case, self.paths)

    def test_all_conflicts_once_and_fix_only_prose(self):
        path = self.case['cash_review']['branches'][0]['paths'][0]
        path['bridge'] = '实付明细见表，少派差额从S扣除。'
        with self.assertRaises(ValueError) as e:
            self.verify('少派的现金要从S扣除后重算净影响。'+self.line+'取整后的10.00元可以不变。')
        for key in ('§7', 'cash_bridge', 'paths[0].bridge', '取整为 10.01'):
            self.assertIn(key, str(e.exception))
        path['bridge'] = '已派现金从期末价值扣除。'
        self.verify('未派的现金加回S。'+self.line+'同一向上取整后的反事实格子是10.01元。本轮报价仍是10.00元。')

    def test_no_automatic_sign_for_loss_or_separate_economic_assumptions(self):
        for t in ('少派的现金不能从S扣除。', '不得从S扣除少派的现金。', '已派现金从S扣除。',
                  '若已计入经营价值，未派现金从S扣除以去重。', '永久损失导致少派差额从S扣除。',
                  '未派现金用途未明，方向未定。', '利润下降使留存增量下降，S减少。'):
            self.verify(t)
        self.paths[0]['condition'] = self.case['cash_review']['branches'][0]['condition'] = '另有建设支出'
        self.case['cash_review']['branches'][0]['paths'][0]['bridge'] = '少派差额从S扣除。'
        self.verify('')
        self.case['selection']['cash_bridge'] = '可用留存已计入净现金。'
        self.verify('未派股利从S扣除。')

    def test_denied_deduction_is_not_an_assertion(self):
        for text in ('并未从S扣除少派的现金。', '没有从期末价值扣除少派现金。',
                     '少派的现金从S扣除并不正确。', '未从S扣除少派差额。'):
            self.verify(text)
        for text in ('未派现金从S扣除。', '未从S扣除少派差额。实际从S扣除少派差额。'):
            with self.assertRaisesRegex(ValueError, '方向相反'):
                self.verify(text)

    def test_counter_and_bridge_checked_even_with_clean_report(self):
        self.case['selection']['counter'] = '从期末价值扣除少派的现金。'
        with self.assertRaisesRegex(ValueError, 'selection.counter'):
            self.verify('')
        self.case['selection']['counter'] = '提前分配时向上取整后为10.01元。'
        self.case['cash_review']['branches'][0]['paths'][0]['bridge'] = '反证报价为10.00元。'
        with self.assertRaisesRegex(ValueError, 'bridge'):
            self.verify('')

    def test_grid_only_compared_to_corresponding_path(self):
        self.verify('若单改S则T1可以上移或取整后不变。')
        self.verify('另一笔现金增加0.05元且S减少0.05元，取整后不变。')
        self.verify('第一笔现金增加0.01元且S减少0.01元，取整后不变。')
        self.verify(self.line+'基准报价不变。')
        self.verify(self.line+'取整后为10.01元。')
        self.verify(self.line+'取整后上移。')
        self.verify('提前分配时取整后为10.01元。')
        for text in ('取整后下移。', '取整后持平。', '取整后仍为10.00元。', '取整后的反事实格子是10.02元。'):
            with self.assertRaisesRegex(ValueError,'取整为 10.01'):
                self.verify(self.line+text)

    def test_repeated_paths_do_not_choose_a_price_from_a_range(self):
        partner = deepcopy(self.paths[0])
        partner.update(path=1, quote=D('10.02'))
        self.paths.append(partner)
        self.case['cash_review']['branches'][0]['paths'].append(dict(bridge='第二个可行组合。'))
        self.verify('提前分配可能取整后为10.02元。')
        with self.assertRaisesRegex(ValueError,'10.02'):
            self.verify('branches[0].paths[1] 取整后为10.01元。')
        self.verify('branches[0].paths[0] 取整后为10.01元。branches[0].paths[1] 取整后为10.02元。')

    def test_cross_equality_continuous_change_without_grid_change(self):
        self.case,self.paths = example(start='10.01', cross=True)
        self.assertGreater(self.paths[0]['delta'],0)
        self.verify(self.line+'取整后的10.01元可以不变。')
        with self.assertRaisesRegex(ValueError,'10.01'):
            self.verify(self.line+'取整后为10.02元。')
        with self.assertRaisesRegex(ValueError,'10.01'):
            self.verify(self.line+'取整后跨档。')

    def test_payout_at_expiry_cancels_and_hkd_uses_mill(self):
        self.case,self.paths = example(time='2')
        self.verify(self.line.replace('连续边界上移','连续边界持平')+'取整后持平。')
        self.case,self.paths = example(tick='.001')
        self.verify(self.line+'取整后为10.005港元。')
        with self.assertRaisesRegex(ValueError,'10.005'):
            self.verify(self.line+'取整后为10.01港元。')

    def test_explicit_pure_transfer_without_narrative_anchor(self):
        self.case['selection']['cash_bridge'] = '无前期留存。'
        self.case['payouts'] = [[1, D('0.10')]]
        self.case['selection']['support_exit'] = D('11.99')
        branch = self.case['cash_review']['branches'][0]
        branch.update(condition='减少当期支付', direction='down')
        branch['paths'][0].update(support_exit=D('12.04'),bridge='少派的现金从S扣除。')
        self.paths = []
        cash.joint([branch],self.case,D('.01'),cash.payments(self.case['payouts'],D(2)),False,
                   trace=self.paths)
        with self.assertRaisesRegex(ValueError, 'cash_only'):
            self.verify('')
        branch['paths'][0]['bridge'] = '少派的现金加回期末价值。'
        self.verify('')

    def test_exclude_other_sections_and_generated_examples(self):
        bad = '少派的现金从S扣除。'
        self.verify('## 6. 假设\n'+bad+'\n## 7. 报价\n'+cash.BEGIN+bad+cash.END+
                    '\n~~~\n'+bad+'\n~~~\n## 8. 其他\n'+bad)
        with self.assertRaisesRegex(ValueError,'方向相反'):
            self.verify('## 7. 报价\n'+cash.BEGIN+cash.END+'\n'+bad)

    def test_v14_variants_and_v15_do_not_infer_each_others_inputs(self):
        raw = (Path(__file__).resolve().parents[1]/'framework/investment_framework.md').read_bytes()
        pilot = raw.replace(review.HOLDING_MARKER, b'').replace(b'-holding-v1', b'')
        v14 = pilot.replace(review.CLAIMS_MARKER, b'').replace(b'common-v15-', b'common-v14-')
        held = v14.replace(review.NUMERIC_MARKER, review.HOLDING_MARKER)
        stages = {'numeric_review', 'holding_disposition', 't1_claims'}
        for text, expected in ((raw, stages), (pilot, {'numeric_review', 't1_claims'}),
                               (v14, {'numeric_review'}), (held, {'holding_disposition'})):
            with self.subTest(expected=expected):
                bound = review.bind_method(text, dict(constraints=[]))
                self.assertEqual(stages.intersection(bound), expected)
                self.assertEqual(review.common_inputs(bound), dict(constraints=[]))
        for bad in (raw.replace(review.HOLDING_MARKER, b''), v14.replace(review.NUMERIC_MARKER, b'')):
            with self.assertRaises(ValueError):
                review.bind_method(bad, {})

    def test_frozen_versions(self):
        raw = (Path(__file__).resolve().parents[1]/'framework/investment_framework.md').read_bytes()
        raw = raw.replace(review.HOLDING_MARKER, b'').replace(b'-holding-v1', b'')
        v14 = raw.replace(review.CLAIMS_MARKER,b'').replace(b'common-v15-',b'common-v14-')
        old = review.bind_method(v14,dict(constraints=[]))
        new = review.bind_method(raw,dict(constraints=[]))
        self.assertEqual(new,dict(old,t1_claims='v1'))
        self.assertEqual(review.common_inputs(new),review.common_inputs(old))
        self.assertNotIn('各路径bridge',review.instructions(old))
        self.assertIn('各路径bridge',review.instructions(new))
        for wrong in (raw.replace(review.NUMERIC_MARKER,b''),raw.replace(review.CLAIMS_MARKER,b''),
                      v14+b'\n'+review.CLAIMS_MARKER,raw+b'\n'+review.CLAIMS_MARKER):
            with self.assertRaises(ValueError):
                review.bind_method(wrong,{})
        with self.assertRaises(ValueError):
            review.common_inputs(dict(t1_claims='v1'))

    def test_independent_reviewer_gets_only_versioned_guidance(self):
        with patch.object(judge,'collect_review',return_value=dict(status='holding_return',
                       reason='reviewed',citation='test')) as submit:
            for flag in (False, True):
                r=judge.review_t1_purpose('grok',10,'test','test','cli',10,None,{},t1_claims=flag)
                self.assertEqual(r['status'],'holding_return')
                self.assertEqual('少派现金仍在期末' in submit.call_args.kwargs['prompt'],flag)
                self.assertEqual('核对期限和折现期数' in submit.call_args.kwargs['prompt'],flag)
