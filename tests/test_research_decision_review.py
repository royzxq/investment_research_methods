"""Offline checks for the opt-in decision worksheet and control projection."""
import json
from decimal import Decimal
from unittest import TestCase
from unittest.mock import patch

from scripts import research_decision_review as check
from scripts import research_quote_review as reviewer
from scripts import research_grok_review as routing


def task_for(*rows):
    events = {'trigger' + str(i): dict(decision='peer price', review='peer choice',
              holding_controls=dict(schema_version='research-controls/v1', constraints=[row],
                                    sources=['not a shared fact'])) for i, row in enumerate(rows)}
    return dict(task_id='HK-09961', data_pack_meta=dict(research_trigger=dict(evidence=events)))


def rule(**overrides):
    return dict(dict(id='D5', scope=['add'], action='eligibility', claims=['a' * 64],
                     status='unknown'), **overrides)


def rendered(sheet):
    return check.FENCE + '\n' + json.dumps(sheet) + '\n```'


class DecisionTests(TestCase):
    def setUp(self):
        self.prior = check.controls(task_for())
        self.pm = dict(t1=dict(price_condition='接近V50基准时复核'), p1=dict(base=9),
                       v50=dict(low=7, base=10, high=15))
        self.doc = dict(meta=dict(currency='CNY'), price_map=self.pm)
        self.audit = dict(valuation=dict(kind='other'), constraints=[],
                          p1_basis=dict(base='base'), discounts={'d_base': dict(value=.1)},
                          risks=[dict(economic_key='uncertainty', owner='d_base'),
                                 dict(economic_key='inventory', owner='margin')])
        self.hold = dict(start=10, years=2, rate=.1, payouts=[[1, .5], [2, .5]], exit=12,
                         exit_basis='operating residual', required_exit=11.05, driver='annual recurring profit',
                         required='1.105 under 10x', lower=dict(price=8, requirement='0.863'),
                         upper=dict(price=15, requirement='1.71'), why='requires renewal', next='annual filing')
        self.cap = dict(basis='company', funding='2026 CNY debt', risk='ERP', weights='equity',
                        rates=[.08], reinvestment='minority distributions excluded', multiple=None)
        self.loss = dict(absorbed=['inventory'], residual='model error', loss=[.5, 2],
                         sizing='previous forecast errors', counter='stable collections')
        self.sheet = dict(capital=self.cap, residual=dict(d_base=self.loss), holding=self.hold,
                          r22=dict(before=.1, gap='missing ETF estimate'))

    def validate(self):
        return check.validate(rendered(self.sheet), self.audit, self.doc, self.prior)

    def test_projection_preserves_source_scope_and_full_claims_not_quotes(self):
        task = task_for(rule(), rule(), rule(claims=['b'*64]), rule(status='clear'),
                        rule(id='PUBLICATION_PRICE_UNAVAILABLE'))
        prior = check.for_task(check.MARKER, task)
        self.assertIsNone(check.for_task(b'old framework', task))
        self.assertEqual([len(r['origins']) for r in prior['constraints']], [2, 1])
        self.assertNotIn('peer', check.instructions(prior))
        self.assertNotIn('peer', str(check.without_opinions(task['data_pack_meta'])))
        self.assertIn('peer', str(task))
        self.assertFalse(check.control_errors(prior, [rule()]))
        self.assertTrue(check.control_errors(prior, [rule(id='D5:new')]))
        proof = dict(evidence=['filing'], stage='rebuild_review_complete', covers=['a'*64])
        closed = rule(status='not_applicable', clearance=proof)
        self.assertTrue(check.control_errors(prior, [closed]))
        proof['covers'].append('b'*64)
        self.assertFalse(check.control_errors(prior, [closed]))
        proof['stage'] = 'waiting_review'
        self.assertTrue(check.control_errors(prior, [closed]))

    def test_no_scope_loss_no_weakening(self):
        old = rule(action='freeze', scope=['entry', 'add'], status='blocking')
        prior = check.controls(task_for(old))
        for row in [rule(action='freeze'), rule(scope=['entry', 'add']), rule(id='D5:alias')]:
            self.assertTrue(check.control_errors(prior, [row]))
        self.assertFalse(check.control_errors(prior, [old]))
        with self.assertRaisesRegex(ValueError, 'claims'):
            check.controls(task_for(rule(claims=[])))

    def test_independent_exit_not_required_exit_and_same_price_allowed(self):
        self.assertAlmostEqual(self.validate()['p1_single_removal']['d_base'], 1)
        result = self.validate()['holding']
        self.assertGreater(result['scenario_pv'], self.hold['start'])
        self.assertEqual(result['required_exit'], 11.05)
        self.pm['p1']['base'] = 10
        with self.assertRaisesRegex(ValueError, 'overlap'):
            self.validate()
        self.hold['overlap'] = 'independent horizons and purposes'
        self.validate()

    def test_start_must_be_delivered_and_comparisons_must_match(self):
        for key, value in dict(start=9, required_exit=11.06, years=0, payouts=[[3, .5]],
                               lower=dict(price=10, requirement='same'),
                               upper=dict(price=14, requirement='not the high'),
                               driver='', why='', rate=True).items():
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.sheet['holding'] = dict(self.hold, **{key: value})
                self.validate()

    def test_fractional_horizon_zero_and_withheld(self):
        self.hold.update(years=.5, rate=.21, payouts=[], required_exit=11)
        self.validate()
        self.pm['t1']['price_condition'] = '本轮不提供T1报价'
        with self.assertRaisesRegex(ValueError, 'withheld'):
            self.validate()
        self.sheet['holding'] = None
        self.validate()
        self.pm.update(p1=None, v50=None)
        self.sheet.update(capital=None, residual={}, r22=None)
        self.validate()

    def test_dividend_and_parent_capacity(self):
        self.prior['strategy'] = 'dividend'
        with self.assertRaisesRegex(ValueError, 'coverage'):
            self.validate()
        self.hold['coverage'] = dict(available=.48, needed=.50, basis='parent cash')
        with self.assertRaisesRegex(ValueError, 'capacity'):
            self.validate()
        self.hold['coverage']['available'] = .50
        self.validate()

    def test_only_residual_charges_not_absorbed_loss(self):
        for data in [{}, {'d_base': dict(self.loss, loss=[0, 0])},
                     {'d_base': dict(self.loss, absorbed=['uncertainty'])},
                     {'d_base': dict(self.loss, absorbed=['typo'])}, {'d_base': dict(self.loss, counter='')}]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.sheet['residual'] = data
                self.validate()

    def test_unquantified_etf_cannot_tighten_and_quantified_never_relaxes(self):
        self.sheet['r22']['before'] = .03
        with self.assertRaisesRegex(ValueError, 'cannot tighten'):
            self.validate()
        r = self.sheet['r22'] = dict(years=1, payouts=[], exit=10, cost=0, etf=.08,
                                    extra=.02, floor=.1, comparable=True, source='ETF', before=.1, limit=9.09)
        self.validate()
        r['before'] = .15
        with self.assertRaisesRegex(ValueError, 'tighten'):
            self.validate()
        r.update(before=.03, exit=9.9, limit=9)
        self.validate()
        self.audit['p1_basis']['base'] = 'low'
        self.pm['p1']['base'] = 6.3
        r.update(before=.1)
        self.validate()
        r.update(etf=None)
        with self.assertRaisesRegex(ValueError, 'etf'):
            self.validate()

    def test_cost_and_fixed_adjustment(self):
        self.cap['basis'] = 'screen'
        with self.assertRaisesRegex(ValueError, 'company'):
            self.validate()
        self.cap['basis'] = 'bounded_proxy'
        self.audit['valuation'] = dict(kind='dcf_fcff', scenarios=dict(base=dict(segments=[dict(discount_rate=.09)])))
        with self.assertRaisesRegex(ValueError, 'segment'):
            self.validate()
        self.cap['rates'] = [.09000000000000001]
        self.validate()
        self.cap['rates'] = [.08]
        self.audit['valuation'] = dict(kind='profit_pe', shares=100000000, fx_to_quote=1,
                                      scenarios=dict(base=dict(pe=13, profit=1, equity_value=13)))
        g = dict(growth=.03, reinvest_return=.10, adjustment=-1, stress_rate=.09, stress_v50=10.67)
        self.cap['multiple'] = {'basis':'gordon', 'years':'steady', 'return':'10%', 'bridge':'transition',
                                'distribution':'70%', 'gordon':g}
        self.validate()
        g['stress_v50'] = 11.67
        with self.assertRaisesRegex(ValueError, 'adjustment'):
            self.validate()
        g['reinvest_return'] = .06
        with self.assertRaisesRegex(ValueError, 'Gordon multiple'):
            self.validate()

    def test_review_call_is_opt_in(self):
        verdict = dict(status='unresolved', reason='uncertain selection', citation='visible')
        with patch.object(reviewer, 'collect_review', return_value=verdict) as collect:
            args = ('codex', 10, 'condition', 'visible', 'offline', 1, None, {})
            reviewer.review_t1_purpose(*args)
            self.assertEqual(collect.call_args.kwargs['prompt'], reviewer.PURPOSE_PROMPT)
            reviewer.review_t1_purpose(*args, holding=dict(self.hold, start=Decimal('10')))
            self.assertEqual(collect.call_args.args[0]['holding']['start'], 10)
            self.assertIn('较低价', collect.call_args.kwargs['prompt'])

    def test_ambiguous_or_duplicate_sheet_rejected(self):
        for raw in ['', rendered(self.sheet)*2, check.FENCE+'\n{"x":2,"x":3}\n```',
                    check.FENCE+'\n{"x":NaN}\n```']:
            with self.assertRaises(ValueError):
                check.extract(raw)

    def test_routing_still_uses_strict_15_and_20(self):
        pair = dict(codex=dict(p1=100, t1=100), grok=dict(p1=115, t1=120))
        self.assertFalse(routing.decide(pair, seats=routing.GROK_PAIR)['reasons'])
        pair['grok'].update(p1=115.01, t1=120.01)
        self.assertEqual(routing.decide(pair, seats=routing.GROK_PAIR)['reasons'],
                         ['p1_gap_gt_15pct', 't1_gap_gt_20pct'])
