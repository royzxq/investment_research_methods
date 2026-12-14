#!/usr/bin/env python3
"""Offline Decimal replay. Reads only frozen inputs; writes results.json beside itself."""
import json, hashlib
from decimal import Decimal as D, getcontext
from pathlib import Path
getcontext().prec=40
HERE=Path(__file__).resolve().parent
I=json.loads((HERE/'inputs.json').read_text())
for m in I['manifest']:
    assert hashlib.sha256((HERE/m['file']).read_bytes()).hexdigest()==m['sha256'],m['file']
F={k:D(v) for k,v in I['facts'].items()}
assert sum(D(v) for v in I['buyback_ledger']['interim_post_june_rows_hkd'].values())+sum(D(x['amount_hkd']) for x in I['buyback_ledger']['later_disclosures'])==F['h2_buyback_hkd']
shares=D(I['shares']);fx=D(I['cny_per_hkd']);U=D('1e8')/shares/fx
mul=lambda ds: __import__('functools').reduce(lambda x,y:x*(1-D(y)),ds.values(),D(1))
M={e:mul(I[e]['discounts']) for e in ['codex','dsh']}
BANK=F['bank_cash']+F['current_deposits']+F['long_deposits']
BUY=F['h2_buyback_hkd']*fx/D('1e8')
OPT=F['october_option_proceeds_usd']*F['cny_per_usd_20261106']/D('1e8')
C_PRE=BANK-F['borrowings']-F['lease_liabilities']-F['fund_lp_noncurrent']-F['intangible_payables']-F['capital_commitments']-F['nci_book']-BUY
D_CASH=BANK+F['short_amortized_investment']-F['borrowings']-F['fund_lp_noncurrent']
D_EV_CASH=D_CASH-BUY+OPT-F['lease_liabilities']-F['intangible_payables']
old={}
for e in ['codex','dsh']:
    old[e]={}
    for s in ['low','base','high']:
        if e=='codex':
            rev=sum(map(D,I[e]['revenue'][s]));ebit=sum(D(r)*D(m) for r,m in zip(I[e]['revenue'][s],I[e]['margin'][s]));earn=ebit*(1-D(I[e]['tax']))
            cash=C_PRE-D(I[e]['operating_reserve'][s])-D(I[e]['future_reserve'][s])
        else:
            rev=D(I[e]['revenue'][s]);earn=rev*D(I[e]['operating_net_margin'][s]);ebit=None;cash=D_CASH
        ev=earn*D(I[e]['multiple'][s])/D(I[e]['discount_divisor'])
        eq=ev+cash;v=eq*U
        old[e][s]={'revenue':rev,'ebit':ebit,'capitalized_earnings':earn,'operating_value':ev,'capital_bridge':cash,'equity':eq,'v50':v,'conditional_discounted_value':v*M[e]}
        assert abs(v-D(I[e]['published_v50'][s]))<D('.0006'),(e,s,v)
# Isolate each changed quantity, without altering revenues/margins/multiples.
replay={'code':I['code'],'valuation_date':I['valuation_date'],'execution_date':I['execution_date'],'scope':'isolated valuation revision; not production price map','final_adopted_p1':None,'manifest_verified':True,'amount_unit':'100_million CNY','quote_currency':'HKD','unit_equity_to_hkd_per_share':U,'old':old,'old_discount_multipliers':M,'published_p1':{e:I[e]['published_p1'] for e in ['codex','dsh']},'known_capital_events':{'h2_buyback_cny':BUY,'october_option_receipts_cny':OPT},'deterministic_known_event_replay':{},'conditional_bridge_replay':{},'parameter_sensitivities':{},'risk_replacement_ranges':{},'historical_profit_definition':{},'open_gaps':[]}
for e in ['codex','dsh']:
    delta=OPT if e=='codex' else -BUY+OPT
    replay['deterministic_known_event_replay'][e]={s:{'v50':x['v50']+delta*U,'conditional_p1':(x['v50']+delta*U)*M[e]} for s,x in old[e].items()}
    replay['deterministic_known_event_replay'][e]['delta_equity']=delta
    replay['deterministic_known_event_replay'][e]['qualification']='Only known events are rolled from June cash; remaining H2 operating/investing cash is unchanged/unknown, not proved zero.'
replay['ordered_correction_waterfall']={}
for e in ['codex','dsh']:
    oldbase=old[e]['base'];cashbase=replay['deterministic_known_event_replay'][e]['base'];ds=I[e]['discounts'].copy()
    rows=[{'stage':'original','v50':oldbase['v50'],'conditional_p1':oldbase['v50']*M[e],'discounts':ds.copy()}, {'stage':'known_cash_events_only','v50':cashbase['v50'],'conditional_p1':cashbase['conditional_p1'],'discounts':ds.copy()}]
    if e=='dsh':
        ds['r_terminal']='0'
        p=cashbase['conditional_p1']/D('.97')
        rows.append({'stage':'withdraw_unsupported_market_terminal_reason','v50':cashbase['v50'],'conditional_p1':p,'discounts':ds,'condition':'Zero is an isolation toggle for the invalid market-price rationale only, not a finding that independent terminal risk is zero. No lease bridge or operating assumption change in this stage.'})
        cash_delta=cashbase['conditional_p1']-rows[0]['conditional_p1']
        terminal_delta=p-cashbase['conditional_p1']
        replay['ordered_correction_interaction']={'cash_first_p1_delta':cash_delta,'terminal_after_cash_p1_delta':terminal_delta,'total_p1_delta':p-rows[0]['conditional_p1'],'cross_term_vs_old_base_standalone_changes':cash_delta*(D(1)/D('.97')-1)}
        assert p-rows[0]['conditional_p1']==cash_delta+terminal_delta
    replay['ordered_correction_waterfall'][e]=rows
# Unambiguous debt omission under DSH's expressly unlevered EV boundary; boundary itself is conditional.
for s,x in old['dsh'].items():
    v=(x['operating_value']+D_EV_CASH)*U
    replay['conditional_bridge_replay'][s]={'v50':v,'conditional_p1_old_discounts':v*M['dsh'],'conditional_p1_remove_unsupported_market_terminal_charge':v*M['dsh']/(1-D('.03'))}
replay['conditional_bridge_replay']['capital_bridge']=D_EV_CASH
replay['conditional_bridge_replay']['conditions']='DSH profits are unlevered operating earnings as stated; leases/intangible financing debt not already settled in forecast FCFF; no new NAV, no operating reserve added; full H2 cash gap retained.'
# Unit effects: everything else fixed.
for e in ['codex','dsh']:
    x=old[e]['base'];discounts={k:D(v) for k,v in I[e]['discounts'].items()}
    rows={'per_100_cny_equity':{'v50':100*U,'conditional_p1':100*U*M[e]},'per_1_cny_equity':{'v50':U,'conditional_p1':U*M[e]},'remove_each_discount':{},'one_percentage_point_lower_discount':{},'terminal_charge_equivalent_multiple':D(I[e]['multiple']['base'])-(x['equity']*discounts['r_terminal'])*D(I[e]['discount_divisor'])/x['capitalized_earnings'],'rv5_equity_loss_equivalent':x['equity']*discounts['r_v5'],'terminal_equity_loss_equivalent':x['equity']*discounts['r_terminal']}
    for k,r in discounts.items():
        rows['remove_each_discount'][k]=x['v50']*M[e]/(1-r)
        rows['one_percentage_point_lower_discount'][k]=x['v50']*M[e]*D('.01')/(1-r)
    rows['remove_rv5_and_terminal_only']=x['v50']*M[e]/(1-discounts['r_v5'])/(1-discounts['r_terminal'])
    rows['fund_delta_0_to_142_3216']={'v50_low':x['v50'],'v50_high':x['v50']+F['fund_lp_noncurrent']*U,'conditional_p1_low':x['v50']*M[e],'conditional_p1_high':(x['v50']+F['fund_lp_noncurrent']*U)*M[e],'condition':I['conditions']['fund_illustration_bound']}
    replay['parameter_sensitivities'][e]=rows
# Codex risk replacement: use original cash-tail reserve difference, not an invented probability.
C_OTHER=(1-D('.30'))*(1-D('.03'))*(1-D('.03'))
C_CASH=old['codex']['base']['capital_bridge']+OPT
C_N=old['codex']['base']['capitalized_earnings']
cases=[]
for mult in [D('16'),D('18')]:
 for loss in [D('0'),D('350')]:
    eq=C_N*mult/D('1.10')+C_CASH-loss
    cases.append({'multiple':mult,'extra_net_cash_loss':loss,'v50':eq*U,'conditional_p1':eq*U*C_OTHER})
replay['risk_replacement_ranges']['codex']={'cases':cases,'conditional_p1_interval':[min(x['conditional_p1'] for x in cases),max(x['conditional_p1'] for x in cases)],'retained_multiplier':C_OTHER,'conditions':'Only terminal persistence risk is 18-to-16 multiple range and only residual cash loss is 0-to-350 beyond already deducted reserves. Replace r_terminal/r_v5 rather than stack them. Existing d_base/chip/gov held for comparability, not newly calibrated. No probability claim.'}
# DSH replacement cost/persistence scenarios use its pre-existing +/-0.5pp and 14x sensitivity.
D_OTHER=(1-D('.15'))*(1-D('.03'))*(1-D('.02'))
cases=[]
for margin in [D('.0395'),D('.0445')]:
 for mult in [D('14'),D('16')]:
    eq=D('4450')*margin*mult+D_EV_CASH
    cases.append({'operating_net_margin':margin,'multiple':mult,'v50':eq*U,'conditional_p1':eq*U*D_OTHER})
replay['risk_replacement_ranges']['dsh']={'cases':cases,'conditional_p1_interval':[min(x['conditional_p1'] for x in cases),max(x['conditional_p1'] for x in cases)],'retained_multiplier':D_OTHER,'conditions':'EV-consistent bridge; recurrent cost shortfall limited to 0-to-50bp net margin and persistence multiple14-to16; these replace rv5/terminal. No operating reserve or added NAV. Conditions not asserted complete risk bounds.'}
replay['dsh_operating_reserve_sensitivity']=[{'reserve':D(r),'v50':(old['dsh']['base']['operating_value']+D_EV_CASH-D(r))*U,'conditional_p1_no_market_terminal_charge':(old['dsh']['base']['operating_value']+D_EV_CASH-D(r))*U*M['dsh']/(1-D('.03'))} for r in I['conditions']['dsh_reserve_sensitivity']]
replay['codex_tax_shield_sensitivity']={}
for s in ['low','base','high']:
    loss_ebit=sum(min(D(0),D(r)*D(m)) for r,m in zip(I['codex']['revenue'][s],I['codex']['margin'][s]))
    delta_nopat=loss_ebit*D('.20');de=delta_nopat*D(I['codex']['multiple'][s])/D('1.10')
    replay['codex_tax_shield_sensitivity'][s]={'delta_nopat':delta_nopat,'delta_equity':de,'v50_without_immediate_cross_entity_loss_tax_shield':old['codex'][s]['v50']+de*U,'conditional_p1':(old['codex'][s]['v50']+de*U)*M['codex']}
# Historical definition: keep data direction and avoid claiming complete tax-attributed recurring profit.
assert F['h1_total_profit']+F['sbc']-F['nonifrs_fv_adjustment']+F['acquisition_amortization']+F['investor_liability_value_adjustment']+F['nonifrs_tax_effect']==F['adjusted_profit']
dsh_hist=F['h1_parent_profit']-F['nonifrs_fv_adjustment']-F['other_gains']+F['investor_liability_value_adjustment']
dsh_hist_op=dsh_hist-(F['finance_income']-F['finance_cost'])-F['equity_method_profit']
research_total=F['adjusted_profit']-F['sbc']-F['acquisition_amortization'] # retains normal SBC + amortization; company's joint tax adjustment not reallocable
replay['historical_profit_definition']={'dsh_declared_formula_exact_recurring_parent':dsh_hist,'dsh_declared_formula_exact_recurring_operating':dsh_hist_op,'dsh_reported_recurring_parent':'90.33','dsh_reported_recurring_operating':'78.36','company_adjusted_minus_normal_sbc_and_amortization_total_profit':research_total,'profit_scope':'total-group, not parent; includes joint company nonIFRS tax adjustments, not proof of desired operational tax allocation','missing_joint_tax_effect_if_using_DSH_line_labels':F['nonifrs_tax_effect'],'double_count_candidate_other_gains':F['other_gains'],'finance_fund_adjustment_overlap_candidate':F['fund_liability_losses_in_finance'],'exact_corrected_recurring_operating_profit':None,'forecast_translation':'No automatic shift of FY2027 margin; historical anchor is mislabeled and needs component/tax/ownership decomposition.'}
# Independent factor and projection checks.
assert M['codex']==D('.54534564') and M['dsh']==D('.744581215')
assert abs(old['codex']['base']['v50']-D('16.95852559219636337367093482'))<D('1e-24')
assert abs(old['dsh']['base']['v50']-D('19.41425949474779'))<D('.00002')
replay['capital_bridge_difference_dsh_minus_codex_base']=D_CASH-old['codex']['base']['capital_bridge']
replay['factor_decomposition_dsh_minus_codex']={'operating_value_effect':(old['dsh']['base']['operating_value']-old['codex']['base']['operating_value'])*U,'capital_bridge_effect':(D_CASH-old['codex']['base']['capital_bridge'])*U,'total_v50_difference':old['dsh']['base']['v50']-old['codex']['base']['v50']}
replay['dsh_one_year_timing_only']={'v50':(old['dsh']['base']['operating_value']/D('1.10')+D_CASH)*U,'conditional_p1':(old['dsh']['base']['operating_value']/D('1.10')+D_CASH)*U*M['dsh'],'condition':'Only if 16x is value at FY2027 date, not an already-current forward multiple. Not asserted deterministic error.'}
replay['open_gaps']=['Fund cash/other assets/complete LP claims/recourse and ordinary-share NAV remain unknown.','H2 full cash/debt movements unavailable; known-event replay is not a verified 11/08 balance.','DSH historical tax and fund-related fair-value/finance overlap not decomposed; no exact corrected earnings anchor.','Minimum operating cash, future net capex, sustained growth cost and tax-loss utilization must be made explicit.','Residual risk probabilities and d_base return requirement not calibrated; conditional ranges are not confidence intervals.']
def ser(x):
 if isinstance(x,D): return str(x)
 raise TypeError(type(x).__name__)
(HERE/'results.json').write_text(json.dumps(replay,ensure_ascii=False,indent=2,default=ser)+'\n')
print(json.dumps({'known_events':replay['known_capital_events'],'old_base':{e:old[e]['base']['v50'] for e in old},'known_event_base':{e:replay['deterministic_known_event_replay'][e]['base'] for e in old},'ev_bridge_base':replay['conditional_bridge_replay']['base'],'ranges':{e:replay['risk_replacement_ranges'][e]['conditional_p1_interval'] for e in old},'historical_profit_definition':replay['historical_profit_definition'],'v50_decomposition':replay['factor_decomposition_dsh_minus_codex']},ensure_ascii=False,indent=2,default=ser))
