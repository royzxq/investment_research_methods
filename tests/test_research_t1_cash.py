"""Cross-check cash timing and joint changes independently of the researcher's assumptions."""
from copy import deepcopy
from decimal import Decimal as D
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scripts import research_decision_review as review, research_t1_selection as selection
from scripts import research_t1_cash as cash, research_discount_diagnostics as shadow
from scripts import research_grok_draft as grok, research_runner as runner

DAY = '2026-12-20'
TICK = D('.01')
METHOD = b'\n'.join((review.MARKER, selection.MARKER, selection.DIRECTION_MARKER, cash.MARKER))


def event(i):
    return dict(id=str(i), period=f'{2026+i} interim', payer='parent', status='forecast',
                ex_date=None, pay_date=f'{2026+i}-12-20', available=i*.5,
                basis='new forecast using prior dividend and parent free cash after obligations')


class CashTests(TestCase):
    def setUp(self):
        self.data = dict(basis='holder, pretax CNY, net of retained cash', day_basis=365.25, equality='at',
                         events=[event(1), event(2)], branches=[])
        self.h = dict(start=10, years=2, rate=.1, payouts=[[1,.5],[2,.5]], exit=12, exit_basis='central',
                      required_exit=11.05, driver='orders', required='1.105', cash_review=self.data,
                      lower=dict(price=9, requirement='0.984'), upper=dict(price=15, requirement='1.71'),
                      why='renewal', next='results', selection=dict(
                          support_exit=11.04, support_basis='volume', cash_bridge='parent capacity',
                          counter='若利润不足，S下降，T1下移。', lower_required_exit=9.84, upper_required_exit=17.1))
        self.doc = dict(meta=dict(currency='CNY', valuation_date=DAY), price_map=dict(
            p1=dict(base=9), v50=dict(low=7,base=10,high=15), t1=dict(price_condition='股价≥10元/股')))
        self.audit = dict(valuation=dict(kind='other'), constraints=[], p1_basis=dict(base='base'),
                          discounts=dict(d_base=dict(value=.1)), risks=[dict(economic_key='error', owner='d_base')])
        self.sheet = dict(capital=dict(basis='company', funding='debt', risk='ERP', weights='equity',
                                      rates=[.08], reinvestment='net', multiple=None),
                          residual=dict(d_base=dict(absorbed=[], residual='error', loss=[.1,.5],
                                                    sizing='history', counter='stable')),
                          holding=self.h, r22=dict(before=.1,gap='no forecast'))
        self.prior = review.bind_method(METHOD, dict(constraints=[]))

    def view(self):
        return cash.check(self.h, DAY, TICK)

    def body(self):
        return review.FENCE+'\n'+json.dumps(self.sheet)+'\n'+chr(96)*3

    def validate(self, table):
        return review.validate(table+'\n'+self.body(), self.audit, self.doc, self.prior, values=dict(base=10))

    def test_method_compatibility_and_corruption(self):
        old = METHOD.split(cash.MARKER)[0]
        for bad in [cash.MARKER, old+b'-common-v12-', METHOD+b'\n'+cash.MARKER,
                    METHOD.replace(cash.MARKER, b'<!-- stock-t1-cash: v2 -->'),
                    METHOD+b'\n<!-- investment-method-version: x-common-v11-x -->']:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                review.bind_method(bad, {})
        plain = review.bind_method(old,dict(constraints=[]))
        self.assertEqual(review.common_inputs(self.prior), review.common_inputs(plain))
        self.assertNotIn('cash_review', review.instructions(plain))
        self.assertIn('cash_review', review.instructions(self.prior))
        with self.assertRaisesRegex(ValueError, 'missing direction'):
            review.common_inputs(dict(t1_cash='v1'))
        with self.assertRaisesRegex(ValueError,'cash_review'):
            review.validate(self.body(),self.audit,self.doc,plain)
        del self.h['cash_review']
        self.assertIsNotNone(review.validate(self.body(),self.audit,self.doc,plain)['holding'])
        with self.assertRaisesRegex(ValueError,'cash_review'):
            self.validate('')

    def test_generated_table_and_diagnostics(self):
        result = self.view()
        self.assertEqual(result['first_year_count'], 1)
        self.assertEqual(result['total'], 1)
        self.assertEqual(result['first_year_min'], .5)
        table = cash.render(result)
        for wrong in ['',table+table,table.replace('落入 1 笔','落入 2 笔'),table+'\n## 7. price\n']:
            with self.assertRaisesRegex(ValueError, 'stale cash table'):
                self.validate(wrong)
        assembled = grok.render_cash_section(self.body(),DAY,'CNY')
        self.assertEqual(assembled,table+'\n\n'+self.body())
        self.assertEqual(grok.render_cash_section(assembled,DAY,'CNY'),assembled)
        stale = assembled.replace('落入 1 笔','落入 2 笔')
        with self.assertRaisesRegex(ValueError,'stale cash table'):
            review.validate(grok.render_cash_section(stale,DAY,'CNY'),self.audit,self.doc,self.prior)
        saved = deepcopy(self.doc)
        self.sheet['discount_basis'] = dict(base=dict(d_base='net'))
        audit = self.validate(table)
        self.assertEqual(audit['holding']['cash_review'],result)
        full = '\n'.join(f'## {i}. heading\nbody\n'+(assembled if i == 7 else '') for i in range(9))
        review.verify_visible_cash(full,audit['holding'])
        for hidden in (full.replace(table,'~~~\n'+table+'\n~~~'),full.replace(table,'').replace('## 7.',table+'\n## 7.')):
            with self.assertRaisesRegex(ValueError,'visible in section 7'):
                review.verify_visible_cash(hidden,audit['holding'])
        self.assertEqual(audit['discount_diagnostics']['rows'][0]['comparison'],'above')
        with patch.object(shadow, '_diagnose', side_effect=RuntimeError):
            self.assertEqual(self.validate(table)['discount_diagnostics']['status'],'unavailable')
        self.assertEqual(saved,self.doc)
        self.prior['strategy'] = 'dividend'
        with self.assertRaisesRegex(ValueError, 'distribution coverage'):
            self.validate(table)
        self.h['coverage'] = dict(available=2,needed=1,basis='parent')
        self.validate(table)

    def test_preflight_groups_independent_errors_and_rechecks_the_quoted_upper(self):
        self.prior.update(delivery_preflight='v1')
        self.sheet['discount_basis'] = {'base': {'d_base': 'v50'}}
        table = cash.render(self.view())
        row = self.sheet['residual'].pop('d_base')
        self.h['upper']['price'] = 14.9955
        self.h['selection']['upper_required_exit'] = 17.094555
        self.sheet['r22']['before'] = .09999
        with self.assertRaises(ValueError) as failure:
            self.validate(table)
        for fragment in ("missing ['d_base']", 'r22:', 'holding.upper.price', 'V50.high = 15',
                         'upper_required_exit = 17.100000000'):
            self.assertIn(fragment, str(failure.exception))
        self.sheet.pop('residual')
        with self.assertRaisesRegex(ValueError, "missing .*residual.*holding.upper.price"):
            self.validate(table)
        self.sheet['residual'] = dict(d_base=row)
        self.sheet['r22']['before'] = .1
        self.h['upper']['price'] = 15
        with self.assertRaisesRegex(ValueError, 'upper_required_exit'):
            self.validate(table)
        self.h['selection']['upper_required_exit'] = 17.1
        before = deepcopy(self.doc)
        self.assertEqual(self.validate(table)['discount_diagnostics']['pricing'][0]['quoted_p1'],9)
        with patch.object(shadow, 'pricing', side_effect=ArithmeticError):
            result = self.validate(table)
            self.assertEqual(result['discount_diagnostics']['pricing_gap'], 'ArithmeticError')
            self.assertEqual(result['discount_diagnostics']['rows'][0]['comparison'],'above')
        self.assertEqual(self.doc,before)

    def test_withheld_and_zero_distribution(self):
        self.h.update(payouts=[], start=10, rate=0)
        self.h['selection'].update(support_exit=10)
        self.data.update(events=[], basis='no incremental cash, reinvested')
        self.assertEqual(self.view()['total'],0)
        self.data['equality']='cross'
        with self.assertRaisesRegex(ValueError,'equality'):
            self.view()
        self.h.update(start=10.01)
        self.view()
        self.sheet['holding']=None
        self.doc['price_map']['t1']['price_condition']='本轮不提供T1报价'
        self.assertIsNone(self.validate('')['holding'])
        self.assertIsNone(cash.preview(self.sheet,'CNY',DAY))
        with self.assertRaisesRegex(ValueError,'without T1'):
            self.validate(cash.render(self.view()))

    def test_rights_and_cumulative_payment_errors(self):
        self.data['events'][0].update(status='announced',ex_date='2027-12-01')
        self.view()
        for wrong in [dict(status='paid'),dict(ex_date=DAY),dict(ex_date=None),
                      dict(ex_date='2027-12-21'),dict(pay_date='2026-05-20'),
                      dict(pay_date='2027-07-01'),dict(available=.49),dict(basis=' ')]:
            h = deepcopy(self.h)
            h['cash_review']['events'][0].update(wrong)
            with self.subTest(wrong=wrong), self.assertRaises(ValueError):
                cash.check(h,DAY,TICK)
        self.data['events'][1]['available']=.5
        with self.assertRaisesRegex(ValueError, 'cumulative need'):
            self.view()
        self.data['events'][1].update(available=1,id='1')
        with self.assertRaisesRegex(ValueError,'duplicate'):
            self.view()
        self.data['events'][1]=dict(self.data['events'][0],id='3',available=1)
        self.h['payouts'][1][0]=1
        with self.assertRaisesRegex(ValueError,'same payer'):
            self.view()

    def test_forecast_window_leap_calendar_and_new_money(self):
        self.data['events'][0].update(pay_date=['2027-12-15','2027-12-25'])
        result = self.view()
        self.assertEqual((result['first_year_min'],result['first_year_max']),(0,.5))
        self.data['events'][1].update(pay_date=['2028-12-18','2029-01-30'])
        with self.assertRaisesRegex(ValueError, 'extends past'):
            self.view()
        self.data['events']=[dict(event(1),pay_date='2029-02-28')]
        leap = cash.ledger(self.data,cash.iso('2028-02-29'),[(D(1),D('.5'))])
        self.assertEqual(leap['first_year_count'],1)

    def test_joint_direction_small_change_and_cancellation(self):
        path=dict(bridge='cash from terminal',payouts=[[1,.52],[2,.5]],support_exit=11.02,cash_only=True)
        branch=dict(condition='earlier dividend',direction='up',paths=[path])
        self.data['branches']=[branch]
        result=self.view()['branches'][0]['paths'][0]
        self.assertGreater(result['delta'],0)
        self.assertEqual(result['grid_change'],0)
        branch.update(direction='unknown',gap='claimed uncertainty')
        with self.assertRaisesRegex(ValueError,'expected up'):
            self.view()
        path.update(payouts=[[1,.5],[2,.52]])
        branch['direction']='flat'
        self.assertAlmostEqual(self.view()['branches'][0]['paths'][0]['delta'],0)
        path.update(support_exit=11.04)
        with self.assertRaisesRegex(ValueError,'counted twice'):
            self.view()
        del path['support_exit']
        with self.assertRaisesRegex(ValueError,'reconcile'):
            self.view()

    def test_missing_or_mixed_inputs_and_independent_rate(self):
        branch=dict(condition='financing',direction='unknown',paths=[])
        self.data['branches']=[branch]
        with self.assertRaisesRegex(ValueError,'gap'):
            self.view()
        branch['gap']='rate not disclosed'
        self.view()
        branch['paths']=[dict(bridge='rate',rate=.11),dict(bridge='rate',rate=.09)]
        self.view()
        branch['paths'][1].update(rate=.12)
        with self.assertRaisesRegex(ValueError,'expected down'):
            self.view()
        branch['direction']='down'
        self.view()

    def test_grok_workspace_preview_and_frozen_retry(self):
        with TemporaryDirectory() as temp:
            root=Path(temp).resolve()
            blob=b'{"sources":[]}'
            runner.write_new(root/'data.json',blob)
            task=dict(data_pack=dict(path='data.json',sha256=runner.sha(blob)))
            frozen=dict(frameworks={},maintenance=None,research_baseline=None,earnings_input=None,
                        decision_review=self.prior)
            def setup(folder):
                folder.mkdir()
                return grok.stock_workspace(root,folder,root,task,frozen,root/'data.json',runner.sha(blob),runner.write_new)
            first=root/'first'
            workspace,_,hashes=setup(first)
            checker='research_t1_cash.py'
            runner.write_new(first/'runner/workspace-inputs.json',json.dumps(hashes).encode())
            draft=dict(sections=['']*7+[self.body()],quote=dict(t1=self.doc['price_map']['t1']))
            (workspace/'draft.json').write_text(json.dumps(draft))
            cmd=[sys.executable,'-B',checker,'draft.json','--as-of',DAY,'--currency','CNY','--table']
            self.assertEqual(subprocess.check_output(cmd,cwd=workspace,text=True).strip(),cash.render(self.view()))
            (workspace/checker).write_bytes(b'corrupt')
            with self.assertRaisesRegex(ValueError,'workspace input changed'):
                setup(first/'retry-1')


class ShadowTests(TestCase):
    def setUp(self):
        self.audit=dict(p1_basis=dict(base='low'),discounts=dict(d_base=dict(value=.2),r=dict(value=.1)))
        self.sheet=dict(residual=dict(d_base=dict(loss=[1,2]),r=dict(loss=[.91,1.1])),
                        r22=dict(before=.1,limit=7.2))

    def test_marginal_vs_pricing_and_r22(self):
        values=dict(low=10,base=15)
        self.sheet['discount_basis']=dict(base=dict(d_base=dict(amount=12,source='cash'),r='v50'))
        base, risk=shadow.diagnose(self.audit,self.sheet,values)['rows']
        self.assertEqual(base['priced'],1.2)
        self.assertEqual(base['r22_increment'],.9)
        self.assertEqual(base['removed_fixed'],1.8)
        self.assertEqual(base['removed_reapplying_r22'],0)
        self.assertEqual(risk['review'],'multiplication_only')
        self.assertEqual(risk['comparison'],'within')
        self.assertEqual(risk['business_impact'],.8)
        self.assertEqual(risk['removed_reapplying_r22'],0)

    def test_endpoints_no_p1_zero_and_missing_basis(self):
        self.audit.update(p1_basis=dict(low='low',high='high'))
        rows=shadow.diagnose(self.audit,self.sheet,dict(low=10,high=12))['rows']
        self.assertEqual(len(rows),4)
        self.assertTrue(all(r['comparison']=='basis_unknown' and 'r22_increment' not in r for r in rows))
        self.assertEqual(shadow.diagnose(self.audit,dict(residual={}),{})['status'],'no_charge')
        self.assertEqual(shadow.diagnose(dict(p1_basis={}),{},None)['status'],'no_p1')
        self.assertEqual(shadow.diagnose(self.audit,self.sheet,dict(low=float('inf')))['status'],'unavailable')


    def test_scenario_is_separate_even_with_no_charges(self):
        quotes = dict(base=6)
        self.audit['discounts'] = dict(d_base=dict(value=0))
        no_cost = shadow.diagnose(self.audit, dict(residual={}), dict(low=6,base=10), quotes=quotes)
        self.assertEqual(no_cost['status'],'no_charge')
        item, = no_cost['pricing']
        self.assertEqual((item['scenario'],item['explicit_discount'],item['effective_reduction']),('low',0,.4))
        self.audit.update(p1_basis=dict(low='low',high='high'),discounts=dict(d_base=dict(value=.1)))
        quotes = dict(low=5.4, base=None, high=10.8)
        data = shadow.diagnose(self.audit,dict(residual={},discount_basis=[]),
                               dict(base=10,low=6,high=12),quotes=quotes)
        low, high = data['pricing']
        self.assertEqual(low['effective_reduction'],.46)
        self.assertEqual(low['scenario_reduction'],.4)
        self.assertEqual(high['effective_reduction'],-.08)
        self.assertEqual(high['scenario_reduction'],-.2)
        self.assertNotIn('pricing', shadow.diagnose(dict(p1_basis={}),{},None,quotes=None))


class DeliveryPreflightTests(TestCase):
    def test_decimal_roundtrip_and_one_way_export_only(self):
        from scripts import research_consistency as rules
        original = D('0.01398912823863672687927997703224819520937')
        before = D('0.013989128238636727')
        audit = dict(discounts=dict(d_base=dict(value=original)),text='[1.0] "中文"', array=[None,True,original])
        raw = rules.audit_json(audit)
        self.assertEqual(json.loads(raw,parse_float=D),audit)
        with self.assertRaises(ValueError):
            rules.audit_json([D('NaN')])
        with self.assertRaises(ValueError):
            rules.audit_json([float('inf')])
        def check(x, legacy=False):
            return review._r22(dict(before=x,gap='missing'),audit,{},TICK,allow_export=not legacy)
        self.assertIsNone(check(original))
        self.assertEqual(check(before)['kind'],'legacy_float_export')
        for x, legacy in [(before,True), (D('0.01398912823863672687927997703224819520936'),False),
                          (D('0.01398912823863672687927997703224819520938'),False),
                          (D('0.013989128238636728'),False)]:
            with self.assertRaisesRegex(ValueError, 'cannot tighten'):
                check(x,legacy)
        audit['discounts']['d_base']['value']=D('0.100000000000000001')
        with self.assertRaisesRegex(ValueError,'cannot tighten'):
            check(D('.1'))  # Even when a float cannot distinguish the increase.

    def test_frozen_method_marker_and_workspace_isolation(self):
        from scripts import research_grok_preflight as preflight
        marker = review.PREFLIGHT_MARKER
        current = METHOD+b'\n'+marker
        for invalid in (METHOD+b'\n-common-v13-', current+b'\n'+marker, current.replace(cash.MARKER,b''),
                        current.replace(marker,marker.replace(b'v1',b'v2')),
                        current+b'\n<!-- investment-method-version: x-common-v12-x -->'):
            with self.assertRaises(ValueError):
                review.bind_method(invalid,dict(constraints=[]))
        prior = review.bind_method(current,dict(constraints=[],strategy=None))
        with self.assertRaises(ValueError):
            review.common_inputs(dict(delivery_preflight='v1'))
        self.assertNotIn('delivery_preflight',review.common_inputs(prior))
        self.assertNotIn('holding.upper.price', review.instructions(review.bind_method(METHOD,dict(constraints=[]))))
        with TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            data=b'{"sources":[],"facts":[]}'
            bundle=root/'bundle.json'
            bundle.write_bytes(data)
            task=dict(code='000001.SZ',name='test',data_pack=dict(path='bundle.json',sha256=runner.sha(data)),
                      data_pack_meta=dict(market_data=dict(latest=dict(close=12,opinion='SECRET')),
                                          research_trigger=dict(other_quote='SECRET')))
            request=dict(valuation_date=DAY,batch_id='test',tasks=['SECRET'])
            frozen=dict(frameworks={},maintenance=None,research_baseline=None,earnings_input=None,decision_review=prior,
                        targets={},research_validation='v7',d5_instances=True,ai_watchlist=None,delivery={},
                        other_result='SECRET')
            def copy(folder):
                folder.mkdir()
                return grok.stock_workspace(root,folder,root,task,frozen,bundle,runner.sha(data),
                                            runner.write_new,request=request)
            first=root/'grok'
            ws, _, hashes = copy(first)
            runner.write_new(first/'runner/workspace-inputs.json',runner.encode(hashes))
            self.assertNotIn('SECRET',(ws/preflight.CONTEXT).read_text())
            self.assertNotIn('research_runner.py',hashes)
            self.assertNotIn('research_grok_review.py',hashes)
            draft = ws/grok.DRAFT
            draft.write_bytes(b'{"audit":{},"audit":{}}')
            command=[sys.executable,'-B','research_grok_preflight.py',grok.DRAFT]
            run=subprocess.run(command,cwd=ws,capture_output=True,text=True)
            self.assertEqual(run.returncode,1,run.stderr)
            self.assertIn('duplicate key',json.loads(run.stdout)['errors'][0])
            self.assertEqual(json.loads(run.stdout)['draft_sha256'],runner.sha(draft.read_bytes()))
            with self.assertRaises(ValueError):
                preflight.preview(ws,'../runner/grok-draft.json')
            self.assertFalse((ws/grok.SUBMITTED).exists())
            self.assertEqual(copy(first/'retry-1')[2],hashes)
            (ws/'research_grok_preflight.py').write_text('modified')
            with self.assertRaisesRegex(ValueError, 'input changed'):
                grok.check_workspace(ws,hashes)
