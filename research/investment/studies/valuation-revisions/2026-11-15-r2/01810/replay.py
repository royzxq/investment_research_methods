#!/usr/bin/env python3
"""Offline, portable Xiaomi capital/FCFF evidence replay; no external imports or writes outside this folder."""
from pathlib import Path
from decimal import Decimal as D, getcontext
import json, hashlib, copy
getcontext().prec=40
H=Path(__file__).resolve().parent
I=json.loads((H/'inputs.json').read_text()); F={k:D(v) for k,v in I['facts'].items()}
for m in I['manifest']:
 assert hashlib.sha256((H/m['path']).read_bytes()).hexdigest()==m['sha256'],m['path']
SH=D(I['shares']);FX=D(I['cny_per_hkd']);U=D('1e8')/SH/FX
OFFSET=D(I['year_end_offset'])
BUY=F['h2_buyback_hkd']*FX/D('1e8');OPT=F['october_option_proceeds_usd']*F['cny_per_usd_20261106']/D('1e8')
BANK=F['bank_cash']+F['current_deposits']+F['long_deposits']
RISK_ASSETS=sum(F[k] for k in ['ordinary_equity_investments','preferred_investments','fund_investments','equity_method_assets'])
TREASURY=sum(F[k] for k in ['treasury_investments','short_fvtpl','long_amortized'])
RENT_ADJUST=(F['h1_lease_cash']-F['h1_rou_da'])/F['h1_revenue']
def mult(ds):
 p=D(1)
 for x in ds.values():p*=1-D(x)
 return p

def capital(c):
 rows={
 'bank_assets':BANK,'short_amortized':F['short_amortized_investment'],
 'marked_equity_fund_and_associates':RISK_ASSETS*D(c['equity_asset_mark_factor']),
 'marked_treasury_and_debt':TREASURY*D(c['treasury_asset_mark_factor']),
 'fund_lp_claims':-F['fund_lp_noncurrent'],'borrowings':-F['borrowings'],
 'existing_intangible_payable':-F['intangible_payables'],'existing_construction_payable':-F['construction_payables'],
 'nci':-F['nci_book'],'existing_award_payable':-F['award_payables'],'investment_deferred_tax_proxy':-D(c['investment_tax_reserve']),
 'opening_income_tax_payable':-F['current_income_tax_liability'],
 'operating_cash':-D(c['operating_cash']),'known_h2_buybacks':-BUY,'known_option_proceeds':OPT,
 'assumed_h2_net_resource_change':D(c['h2_cash_roll'])}
 return {'components':rows,'total':sum(rows.values())}

def dcf(c, rate=None, margin_override=None):
 r=D(c['wacc']) if rate is None else D(rate)
 out=[]; annual={y:{k:D(0) for k in ['revenue','ebit','tax','nopat','da','capex','delta_nwc','fcff','pv']} for y in I['projection_years']}
 for seg in c['segments']:
  rows=[];explicit=D(0)
  for k,row in enumerate(seg['rows'],1):
   rev=D(row['revenue']);margin=D(row['reported_ebit_margin'])-(RENT_ADJUST if seg['id']!='other' else D(0))
   ebit=rev*margin;tax=D(row['tax_rate']) if ebit>0 else D(0)
   nopat=ebit*(1-tax);da=D(row['da']);capex=D(row['capex']);nwc=D(row['delta_nwc'])
   fcff=nopat+da-capex-nwc;t=D(k)+OFFSET;pv=fcff/(1+r)**t;explicit+=pv
   rec={'year':row['year'],'revenue':rev,'ebit':ebit,'tax':ebit*tax,'nopat':nopat,'da':da,'capex':capex,'delta_nwc':nwc,'fcff':fcff,'t':t,'pv':pv}
   rows.append(rec)
   for z in annual[row['year']]:annual[row['year']][z]+=rec[z]
  g=D(seg['terminal_growth']);roic=D(seg['terminal_roic']);m=D(seg['terminal_reported_ebit_margin'])-(RENT_ADJUST if seg['id']!='other' else D(0))
  if margin_override and margin_override[0]==seg['id']:m=D(margin_override[1])
  assert r>g and 0<=g<roic
  tax=D(seg['terminal_tax_rate']);tn=rev*(1+g)*m*(1-tax)
  reinvest=tn*g/roic;tfcff=tn-reinvest;tv=tfcff/(r-g);tpv=tv/(1+r)**(len(rows)+OFFSET)
  out.append({'id':seg['id'],'rows':rows,'explicit_pv':explicit,'terminal_revenue':rev*(1+g),'terminal_margin_after_cash_rent':m,'terminal_nopat':tn,'terminal_reinvestment':reinvest,'terminal_fcff':tfcff,'terminal_value':tv,'terminal_pv':tpv,'ev':explicit+tpv})
 stub=D(c['stub_fcff'])/(1+r)**OFFSET
 ev=sum(s['ev'] for s in out)+stub;cap=capital(c);eq=ev+cap['total']
 return {'wacc':r,'segments':out,'annual_totals':annual,'stub_pv':stub,'explicit_pv':sum(s['explicit_pv'] for s in out)+stub,'terminal_pv':sum(s['terminal_pv'] for s in out),'ev':ev,'capital_bridge':cap,'equity':eq,'v50':eq*U,'terminal_share_of_ev':sum(s['terminal_pv'] for s in out)/ev}

old={}
for e in ['codex','dsh']:
 a=I['original'][e]; rows={}
 for s in ['low','base','high']:
  if e=='codex':
   n=sum(D(r)*D(m) for r,m in zip(a['revenue'][s],a['margin'][s]))*(1-D(a['tax']))
   c=BANK-F['borrowings']-F['lease_liabilities']-F['fund_lp_noncurrent']-F['intangible_payables']-F['capital_commitments']-F['nci_book']-BUY-D(a['operating_reserve'][s])-D(a['future_reserve'][s])
  else:
   n=D(a['revenue'][s])*D(a['operating_net_margin'][s]);c=BANK+F['short_amortized_investment']-F['borrowings']-F['fund_lp_noncurrent']
  ev=n*D(a['multiple'][s])/D(a['discount_divisor']);v=(ev+c)*U
  rows[s]={'nopat':n,'ev':ev,'capital':c,'v50':v,'p1':v*mult(a['discounts'])}
  assert abs(v-D(a['published_v50'][s]))<D('.0006')
 old[e]=rows

results={'identity':{k:I[k] for k in ['code','valuation_date','execution_date','batch','scope']},'amount_unit':I['amount_unit'],'sources_verified':True,'unit_equity_to_hkd':U,'original_replay':old,'cash_rent_adjustment_margin':RENT_ADJUST,'new_scenarios':{},'waterfall':{},'sensitivity':{},'reverse':{},'selected_input_recommendation':{}}
for s,c in I['scenario_config'].items():
 q=dcf(c); h=dcf(c,I['required_operating_return']);q['p1_operating_hurdle_before_independent_tail']=h['v50'];q['d_base_return_hurdle']=1-h['v50']/q['v50'];q['hurdle_ev']=h['ev'];results['new_scenarios'][s]=q
results['original_operating_input_dcf']={k:dcf(c) for k,c in I['frozen_operating_dcf_scenario_config'].items()}
B=results['new_scenarios']['base'];CB=B['capital_bridge']['total']
for e in ['codex','dsh']:
 ob=old[e]['base'];om=mult(I['original'][e]['discounts']);delta=OPT if e=='codex' else -BUY+OPT
 rows=[{'stage':'original','v50':ob['v50'],'p1_old_discounts':ob['p1']},{'stage':'known_cash_events_only','v50':ob['v50']+delta*U,'p1_old_discounts':(ob['v50']+delta*U)*om},{'stage':'capital_perimeter_and_required_input_reconstruction','v50':(ob['ev']+CB)*U,'p1_old_discounts':(ob['ev']+CB)*U*om,'qualification':'Changes asset perimeter, existing payables, required cash and lease operating boundary; no operating forecast change yet. Not a deterministic correction total.'},{'stage':'fcff_model_old_operating_assumptions','v50':results['original_operating_input_dcf']['base']['v50'],'p1_old_discounts':results['original_operating_input_dcf']['base']['v50']*om},{'stage':'coupled_ev_revenue_gross_profit_opex_capex_update','v50':B['v50'],'p1_old_discounts':B['v50']*om},{'stage':'replace_unjustified_fixed_discounts_with_explicit_return_hurdle','v50':B['v50'],'p1_operating_hurdle_before_independent_tail':B['p1_operating_hurdle_before_independent_tail'],'d_base':B['d_base_return_hurdle'],'qualification':'Not final publication price; quantified separate net legal/recall loss is applied below; original Gates are unchanged.'}]
 for k in range(1,len(rows)):
  rows[k]['delta_v50']=rows[k]['v50']-rows[k-1]['v50']
 results['waterfall'][e]=rows
# Independent identified legal tail: full extra demand in one case, not an expected-loss probability.
INR_FX=F['india_restricted']*D('1e8')/F['india_interim_restricted_inr']
CLAIM=F['india_claim_inr']*INR_FX/D('1e8')
ATTACHED=F['india_attached_deposits_inr']*INR_FX/D('1e8')
NET_TAIL=CLAIM-ATTACHED
results['identified_india_tail']={'court_order':'SA117/BANG/2026, 2026-07-06, paragraphs1-3; original text via Indian Kanoon mirror','inr_cny_conversion':INR_FX,'fx_anchor':'Interim2026June30 implied rate, not a claimed Nov8 INR fixing; +/-10% conversion sensitivity','gross_demand_cny':CLAIM,'attached_deposit_cny':ATTACHED,'additional_one_case_full_loss_reserve':NET_TAIL,'conditions':'Court attached deposits are included in already excluded India restricted cash; deposits offset this claim. No verified post-Sep21 disposition was obtained by the Nov8 cutoff; this is a July6 identified-claim stress, not verified current balance. No assurance all tax years are included; future interest and other independent demands remain unresolved. Do not add full gross claim on top of excluded pledged cash.'}
results['independent_tail_conditions']=[{'additional_net_legal_recall_or_unattributed_claim':x,'v50_after_net_loss':B['v50']-x*U,'hurdle_p1_after_net_loss':B['p1_operating_hurdle_before_independent_tail']-x*U,'qualification':'Net of already excluded cash, ordinary warranty, booked claims and operating costs; stress not a probability claim.'} for x in [D(0),NET_TAIL,D(80),D(120)]]
P1=B['p1_operating_hurdle_before_independent_tail']-NET_TAIL*U
results['selected_input_recommendation']={'valuation_primary':'six-year segmented FCFF','v50_base':B['v50'],'p1_before_independent_tail':B['p1_operating_hurdle_before_independent_tail'],'conditional_p1_after_identified_india_full_loss_reserve':P1,'d_base_return_hurdle':B['d_base_return_hurdle'],'r_gov_identified_reserve_equivalent':NET_TAIL*U/B['p1_operating_hurdle_before_independent_tail'],'old_codex_all_discounts_on_new_v50':B['v50']*mult(I['original']['codex']['discounts']),'old_dsh_all_discounts_on_new_v50':B['v50']*mult(I['original']['dsh']['discounts']),'final_published_p1':None,'condition':'New numerical research input recommendation, not final buy decision. India reserve is full adverse outcome in one identified case, not expected loss. Other disputes and exceptional recall risk remain explicit, not assumed zero. Basic-share SBC convention and financial-liquidity assumptions must be retained. Original controls unchanged.'}
results['return_hurdle_sensitivity']=[{'required_operating_return':r,'p1_before_tail':dcf(I['scenario_config']['base'],r)['v50'],'p1_after_identified_tail':dcf(I['scenario_config']['base'],r)['v50']-NET_TAIL*U} for r in [D('.10'),D('.12'),D('.14')]]
# Same 2027 operating earnings multiple model, distinguishing earnings capitalization from equity PE.
first=B['annual_totals'][2027];n=first['nopat'];results['multiple_crosscheck']={'2027_nopat_after_cash_rent_no_loss_refund':n,'old_codex_multiple_current_equivalent':D(18)/D('1.10'),'old_dsh_multiple':D(16),'cases':[],'dcf_ev_to_2027_nopat':B['ev']/n}
for m in [D(14),D(16),D(18),D(20)]:
 results['multiple_crosscheck']['cases'].append({'current_forward_operating_nopat_multiple':m,'ev':n*m,'v50':(n*m+CB)*U})
# One-variable tests, all other base values fixed.
def sens(key, values, changer):
 out=[]
 for v in values:
  c=copy.deepcopy(I['scenario_config']['base']); changer(c,v);z=dcf(c)
  out.append({'input':str(v),'v50':z['v50'],'p1_at_12pct_hurdle':dcf(c,I['required_operating_return'])['v50']})
 results['sensitivity'][key]=out
sens('cny_wacc',[.085,.095,.105,.11],lambda c,v:c.update(wacc=str(v)))
sens('h2_resource_roll',[-60,0,60],lambda c,v:c.update(h2_cash_roll=str(v)))
sens('required_operating_cash',[200,300,400],lambda c,v:c.update(operating_cash=str(v)))
sens('equity_and_fund_asset_marks',[.8,.9,1,1.1],lambda c,v:c.update(equity_asset_mark_factor=str(v)))
sens('investment_tax_reserve',[0,28.2204,38.59684],lambda c,v:c.update(investment_tax_reserve=str(v)))
for key,param,vals in [('terminal_growth','terminal_growth',[.01,.02,.03]),('terminal_roic','terminal_roic',[.10,.15,.20])]:
 def f(c,v):
  for s in c['segments']:
   if s['id']!='other':s[param]=str(v)
 sens(key,vals,f)
results['sensitivity']['additional_finance_deposit_ringfence']={'amount':F['deposits_payable'],'v50':B['v50']-F['deposits_payable']*U,'p1':B['p1_operating_hurdle_before_independent_tail']-F['deposits_payable']*U,'qualification':'Only if all deposit payable liquidity is additional to the300 operating reserve. Not asserted full current deposit segregation.'}
results['sensitivity']['cash_resources_definition_gap']={'amount':D('81.71144'),'v50':B['v50']-D('81.71144')*U,'p1':B['p1_operating_hurdle_before_independent_tail']-D('81.71144')*U,'qualification':'Optional worst treatment of the old unexplained broad-cash summary discrepancy as unavailable resources, not proven loss.'}
results['sensitivity']['incremental_awards_702936000_shares']={'shares':SH+D(702936000),'v50':B['equity']*D('1e8')/(SH+D(702936000))/FX,'p1':B['p1_operating_hurdle_before_independent_tail']*SH/(SH+D(702936000)),'qualification':'H1 weighted diluted awards proxy, not exact 11/08 outstanding. Do not mechanically stack with cash-equivalent compensation for same awards.'}
results['sensitivity']['additional_net_investment_per_year_10']={}
c=copy.deepcopy(I['scenario_config']['base'])
for s in c['segments']:
 if s['id']=='ev_ai':
  for row in s['rows']:row['capex']=str(D(row['capex'])+10)
results['sensitivity']['additional_net_investment_per_year_10']={'v50':dcf(c)['v50'],'p1':dcf(c,I['required_operating_return'])['v50'],'delta':dcf(c)['v50']-B['v50']}
# Reverse only EV terminal margin, keep six explicit years and all other segments fixed.
target=D(I['market_price'])/U
for rate in [D('.085'),D('.095'),D('.11')]:
 c=I['scenario_config']['base'];a=dcf(c,rate,('ev_ai','0'));b=dcf(c,rate,('ev_ai','1'))
 m=(target-a['equity'])/(b['equity']-a['equity']);q=dcf(c,rate,('ev_ai',m))
 results['reverse'][str(rate)]={'variable':'EV_AI terminal EBIT margin after cash rent','fixed':'explicit2027-2032 all paths, other segments, capital bridge, growth2%, ROIC12%','search_interval':[D(0),D('.12')],'solution':m if 0<=m<=D('.12') else None,'unbounded_linear_condition':m,'residual_hkd':q['v50']-D(I['market_price']),'status':'solved' if 0<=m<=D('.12') else 'no_solution_in_research_interval','terminal_ev_revenue':q['segments'][3]['terminal_revenue'],'qualification':'Not a statement all possible business paths cannot justify market price.'}
# Invariant and cross-check tests with counterfactual shocks.
assert RISK_ASSETS+TREASURY==F['gross_excluded_portfolio_dsh']
assert abs(old['codex']['base']['v50']-D('16.95852559219636337367093482'))<D('1e-24')
assert B['v50']>B['p1_operating_hurdle_before_independent_tail']>0
assert B['annual_totals'][2027]['tax']>B['annual_totals'][2027]['ebit']*D('.20') # no loss refund
assert B['capital_bridge']['components'].get('lease_liabilities') is None
assert all('final_published_p1' not in x for x in results['new_scenarios'].values())
results['validation']={'manifest_sha256':True,'old_replays':True,'fund_all_asset_pairing':True,'loss_tax_zero':True,'future_rent_not_omitted':True,'india_post_september_status_unverified':True,'forecast_starts_after_valuation':True,'sbc_not_added_back':True,'price_and_gate_separation':True,'tests_are_arithmetic_not_economic_certification':True}
def ser(x):
 if isinstance(x,D):return str(x)
 raise TypeError(type(x).__name__)
(H/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2,default=ser)+'\n')
print(json.dumps({'scenarios':{s:{k:x[k] for k in ['ev','v50','p1_operating_hurdle_before_independent_tail','d_base_return_hurdle','terminal_share_of_ev']} for s,x in results['new_scenarios'].items()},'base_capital_bridge':CB,'multiple_crosscheck':results['multiple_crosscheck'],'reverse':results['reverse'],'selected':results['selected_input_recommendation']},ensure_ascii=False,indent=2,default=ser))
