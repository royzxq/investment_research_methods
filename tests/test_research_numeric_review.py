"""Offline numeric equivalences and frozen-method compatibility."""
from decimal import Decimal as D
import unittest

from scripts import research_decision_review as decision
from scripts import research_numeric_review as numbers


class NumericEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.audit = dict(identity=dict(currency='CNY'),
                          discounts=dict(d_base=dict(value=D('0.0035'), risk_ids=['estimate'])),
                          valuation_review=dict(neutral_review=dict(risk_pricing=[])))
        self.values = dict(base=D('171.12053091727918'))
        self.sheet = dict(residual={})

    def check(self, text):
        return numbers.check(text, self.audit, self.values, self.sheet)

    def test_marker_is_frozen_and_not_a_new_control(self):
        # Build the historical numeric-only contract independently of later stages.
        code = b'\n'.join((b'<!-- investment-method-version: stock-common-v14-dcf-v4 -->',
                           decision.MARKER, decision.selection.MARKER, decision.selection.DIRECTION_MARKER,
                           decision.research_t1_cash.MARKER, decision.PREFLIGHT_MARKER, decision.NUMERIC_MARKER))
        v13 = code.replace(decision.NUMERIC_MARKER, b'').replace(b'common-v14-', b'common-v13-')
        before = decision.bind_method(v13, dict(constraints=[]))
        after = decision.bind_method(code, dict(constraints=[]))
        self.assertNotIn('numeric_review', before)
        self.assertEqual(after['numeric_review'], 'v1')
        self.assertEqual(decision.common_inputs(before), decision.common_inputs(after))
        self.assertNotIn('逐笔列每股额', decision.instructions(before))
        self.assertIn('逐笔列每股额', decision.instructions(after))
        for bad in (code.replace(decision.NUMERIC_MARKER,b''), code+b'\n'+decision.NUMERIC_MARKER,
                    code.replace(decision.PREFLIGHT_MARKER,b''), code.replace(b'common-v14-', b'common-v13-')):
            with self.assertRaises(ValueError):
                decision.bind_method(bad,{})
        with self.assertRaises(ValueError):
            decision.common_inputs(dict(numeric_review='v1'))

    def test_rate_and_amount_and_generated_risk_ownership(self):
        self.sheet['residual']['d_base'] = dict(sizing='3.5%乘未舍入基准价值为0.598922元。')
        rows = self.audit['valuation_review']['neutral_review']['risk_pricing']
        rows.append(dict(risk_id='estimate', residual_reason='3.5%折扣落在这个区间内。'))
        with self.assertRaises(ValueError) as e:
            self.check('收入30,789,856,832.71元，即30.79亿元。')
        for key in ('residual.d_base.sizing', 'risk_pricing.estimate', '换算'):
            self.assertIn(key, str(e.exception))
        rows[0].update(residual_reason='0.35%折扣落在这个区间内。')
        self.sheet['residual']['d_base'].update(sizing='0.35%乘未舍入基准价值为0.598922元。')
        self.check('营业收入30,789,856,832.71元，即307.8985683271亿元。')

    def test_percent_not_point_or_sensitivity(self):
        self.check('终值增长率3.5%，净利率下降1个百分点。基础折扣为0.35%。'
                   '若基础折扣为3.5%则改价。上轮d_base=4%。本轮基础折扣为0.1%–0.5%。')
        for text in ('d_base=3.5%', '基础折扣为3.50％', 'V50×0.35%=5.989元'):
            with self.assertRaisesRegex(ValueError,'numeric_review'):
                self.check(text)
        self.audit['discounts']['r_chip'] = dict(value=D('0.1'),risk_ids=['forced'])
        self.check('综合折扣为10.315%。')
        with self.assertRaises(ValueError):
            self.check('综合折扣为10.35%。')

    def test_loss_interval_is_not_a_gate(self):
        self.sheet['residual']['d_base'] = dict(sizing='0.35%折扣对应的金额超过上限。', loss=[0,0.01])
        self.sheet['discount_basis'] = {'base':{'d_base':'net'}}
        self.check('0.35%乘未舍入基准价值为0.598922元。')
        self.check('当前未报价。')

    def test_missing_quote_does_not_imply_zero_discount(self):
        self.audit['discounts']['d_base']['value'] = None
        self.values = {}
        self.check('P1暂不报价。若基础折扣为3.5%，需重估。')
        with self.assertRaisesRegex(ValueError, '换算'):
            self.check('P1暂不报价。1亿元即1000万元。')

    def test_subtotals_are_not_additional_payments(self):
        line = '历史分红：0.2元/股×100股=20元、0.4元/股×200股=80元，合计100元。'
        self.check(line)
        with self.assertRaisesRegex(ValueError, '当期分红'):
            self.check(line.replace('80元','81元'))
        with self.assertRaisesRegex(ValueError, '逐笔加总'):
            self.check(line.replace('合计100元','合计200元'))

    def test_conversion_dimensions_and_display_precision(self):
        for text in ('1亿元即10000万元', '29,923,549元，即0.29923549亿元。','100港元=85.591元',
                     '783.91亿元，即3.108元/股。','122.12万股×9.62元≈0.1175亿元',
                     '计1,573.78万元+持股216.26万元≈0.18亿元',
                     '增发2亿股，金额300,000,000元，即3亿元。'):
            self.check(text)
        for text in ('307.89元亿元级口径', '1亿元即1000万元', '6,000,000港元=6万港元',
                     '30,789,856,832.71元，即307.89亿元'):
            with self.assertRaisesRegex(ValueError,'单位|换算'):
                self.check(text)

    def test_actual_payout_share_bases_not_current_shares(self):
        shares = ('历史分红：2025中期0.02元/股×20,526,546,917股，'
                  '年度0.16元/股×20,513,989,817股，2026中期0.02元/股×20,513,989,817股，')
        amounts = '分红已实施：410,530,938.34元、3,282,238,370.72元、410,279,796.34元，'
        for body in (shares, amounts):
            self.check(body+'合计约41.03亿元。')
            with self.assertRaisesRegex(ValueError,'41.03049'):
                self.check(body+'合计约4.10亿元。')
        with self.assertRaisesRegex(ValueError, '参与股数'):
            self.check(shares.replace('×20,526,546,917股','')+'合计约41.03亿元。')

    def test_per_share_total_and_missing_basis(self):
        body = '分红已实施：中期0.02元支付日2026-01-13，年度0.16元支付日2026-07-17，中期0.02元支付日2026-10-23，'
        self.check(body+'合计每股0.20元。')
        self.check(body+'合计0.20元/股。')
        self.check(body+'每股合计0.20元。')
        self.check(body+'缺公告总额，暂不加总。')
        with self.assertRaisesRegex(ValueError,'当期参与股数'):
            self.check(body+'合计约4.10亿元。')
        with self.assertRaisesRegex(ValueError,'加总'):
            self.check(body+'合计每股0.18元。')
        self.check('历史分红1美元和2港元，按汇率折算合计9.8港元。')
        self.check('预计分红首年0.10元，次年0.15元，按现值合计0.22元。')
