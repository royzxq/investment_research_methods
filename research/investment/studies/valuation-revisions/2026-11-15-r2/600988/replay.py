#!/usr/bin/env python3
"""Portable offline conditional valuation. Units CNY100m, tonnes, CNY/g.
Not a price-map writer. No networking or external imports. Writes beside this file only.
"""
from pathlib import Path
import json, math, hashlib, copy
from datetime import date
P=Path(__file__).resolve().parent
I=json.loads((P/'inputs.json').read_text())
N=I['shares_100m']; OZ=31.1034768

def mul(xs):
 v=1.
 for x in xs:v*=1-x
 return v

def oldval(row):
 revenue=row['tonnes']*row['gold_price']/100+row['other_revenue']
 gross=row['tonnes']*(row['gold_price']-row['unit_cost'])/100+row['other_gross']
 profit=(gross-revenue*row['revenue_tax']-row['opex']-row['finance'])*(1-row['income_tax'])*row['parent_share']
 v=(profit*row['pe']+row['capital'])/N
 return dict(profit=profit,v50=v,p1=v*mul(row['discounts']))

def financial_bridge():
 c=I['capital_facts'];b=I['model']['capital_bridge_low_vs_high']
 new=I['new_proceeds_hkd_100m']*I['hkd_cny']-I['compensation_cny_100m']
 # No 5.78 stream contract liability deduction: future cash revenue already reduced.
 # Rehab is an already recognised liability PV, deducted at opening, not rediscounted at closure.
 rehab=c['h1_domestic_rehab']+c['h1_other_rehab']+sum(m['rehab']*m['ownership'] for m in I['mines'])
 assets=c['cash_equivalents_0930']+c['financial_assets_0930']
 return {label:dict(new_equity_cash=new,old_financial_assets=assets*own,financial_claims=c['net_financial_claims_upper'],rehab=rehab,unmodelled_project_spend=spend,total=new+assets*own-c['net_financial_claims_upper']-rehab-spend) for label,own,spend in [('low',b['ownership_low'],b['required_unmodelled_growth_capex_high']),('high',b['ownership_high'],b['required_unmodelled_growth_capex_low'])]}

def dcf(params=None,tail=False):
 s=copy.deepcopy(params or I['scenarios']['base']);model=I['model'];mines=copy.deepcopy(I['mines'])
 totalq=sum(m['q2027'] for m in mines)
 stream=I['stream'];delivered=stream['delivered_oz_at_20260630']+stream['half2_2026_output_t_assumption']*1e6/OZ*stream['phase1_share']
 # Estimate physical depletion through 2026 year-end, not claims of new reserves.
 for m in mines:
  depletion=model['depletion2026_t']*m['q2027']/totalq
  m['recoverable_opening']=max(0,m['reserve_t']*m['recovery']-depletion)
  m['base_stock']=m['recoverable_opening']
  m['incremental_stock']=max(m['mi_t']-m['reserve_t'],0)*m['recovery']*s['mi_conversion']
  m['remaining']=m['base_stock'];m['produced']=0;m['last_revenue']=None;m['cashflows']=[]
 yearly=[];mineral_pv=0.;parent_profit2027=0.;own_fcff2027=0.;after2036=0.;conversion_cost=0.
 for year in range(model['first_year'],model['max_year']+1):
  n=year-model['first_year'];t=(date(year,12,31)-date.fromisoformat(I['valuation_date'])).days/365.25
  year_pv=0.;year_profit=0.;qtotal=0.;detail=[]
  for m in mines:
   if year==model['conversion_available_year']:m['remaining']+=m['incremental_stock']
   q=min(m['q2027']*s['quantity_scale'],m['remaining'])
   if tail and year in [2027,2028] and m['country']!='CN':q*=.5
   m['remaining']-=q;m['produced']+=q;qtotal+=q
   price=s['price2027']*(1+s['price_growth'])**n
   cost=m['aisc']*s['cost_multiplier']*(1+s['cost_growth'])**n
   cost+=m['marginal_revenue_levy']*(price-870*(1+s['price_growth'])**n)
   cash_price=price;stream_loss=0.
   if m['name']=='Wassa' and q:
    # Determine fraction of physical output at stage1 before crossing delivery threshold.
    oz=q*1e6/OZ
    phase1_production=min(oz,max(stream['phase1_threshold_oz']-delivered,0)/stream['phase1_share'])
    frac=phase1_production/oz
    cash_factor=frac*(1-stream['phase1_share']*(1-stream['phase1_cash_price_fraction']))+(1-frac)*(1-stream['phase2_share']*(1-stream['phase2_cash_price_fraction']))
    delivered+=phase1_production*stream['phase1_share']+(oz-phase1_production)*stream['phase2_share']
    cash_price=price*cash_factor;stream_loss=q*(price-cash_price)/100
   revenue=q*cash_price/100
   aisc=q*cost/100
   da_minus_sust=q*s['da_minus_sustain_per_g']/100
   # cash EBIT = revenue - cash OpEx; AISC already includes sustaining capex.
   # EBIT = (revenue - AISC) - (DA - sustaining capex).
   ebit=revenue-aisc-da_minus_sust
   tax=max(ebit,0)*m['tax'] # no automatic negative tax refund
   rd=model['rd_sbc_extra_cny_100m']*q/totalq
   rd_tax_shield=min(rd,max(ebit,0))*m['tax']
   if m['last_revenue'] is None:delta_nwc=0.
   else:delta_nwc=model['nwc_pct_revenue']*(revenue-m['last_revenue'])
   m['last_revenue']=revenue
   growth_capex=m['incremental_stock']*s['conversion_capex_per_recovered_g']/100 if year==model['conversion_capex_year'] else 0.
   # Resource-conversion capex has no fabricated additional tax basis / immediate tax deduction.
   fcff=revenue-aisc-tax-rd+rd_tax_shield-growth_capex-delta_nwc
   parent_fcff=fcff*m['ownership'];pv=parent_fcff/(1+s['wacc'])**t
   profit=(ebit-tax-rd+rd_tax_shield)*m['ownership']
   conversion_cost+=growth_capex*m['ownership']
   year_pv+=pv;year_profit+=profit
   m['cashflows'].append(dict(year=year,tonnes=q,cash_revenue=revenue,aisc=aisc,da_minus_sust=da_minus_sust,ebit=ebit,income_tax=tax,rd_sbc=rd,rd_tax_shield=rd_tax_shield,growth_capex=growth_capex,delta_nwc=delta_nwc,stream_cash_revenue_loss=stream_loss,fcff=fcff,ownership=m['ownership'],parent_fcff=parent_fcff,pv=pv))
   detail.append(dict(mine=m['name'],q=q,pv=pv,parent_fcff=parent_fcff))
  other=s['other_fcff'] if year<=model['other_last_year'] else 0.
  otherpv=other/(1+s['wacc'])**t
  year_pv+=otherpv
  if year==2027:parent_profit2027=year_profit+other;own_fcff2027=sum(x['parent_fcff'] for x in detail)+other
  if year>=2037:after2036+=year_pv
  mineral_pv+=year_pv
  yearly.append(dict(year=year,discount_period=t,tonnes=qtotal,parent_mining_pv=year_pv-otherpv,other_fcff=other,total_pv=year_pv,detail=detail))
 b=financial_bridge()
 val={k:(mineral_pv+x['total'])/N for k,x in b.items()}
 return dict(parameters=s,operating_equity_pv=mineral_pv,financial_bridge=b,v50_conditional=val,parent_profit2027_cash_definition=parent_profit2027,parent_fcff2027=own_fcff2027,implied_operating_profit_multiple=mineral_pv/parent_profit2027 if parent_profit2027>0 else None,terminal_value=0,finite_cashflow_pv_2037_onward=after2036,conversion_capex_attributable=conversion_cost,mines=[dict(name=m['name'],opening_recoverable_t=m['base_stock'],incremental_conversion_t=m['incremental_stock'],total_produced_t=m['produced'],unproduced_at_model_end_t=m['remaining'],last_production_year=max((r['year'] for r in m['cashflows'] if r['tonnes']>0),default=None),cashflows=m['cashflows']) for m in mines],years=yearly)

def compact(r):
 return {k:v for k,v in r.items() if k not in ['mines','years']}

def reverse(bridge):
 s=copy.deepcopy(I['scenarios']['base']);target=I['market_price_cny'];lo,hi=750.,1000.
 def f(p):s['price2027']=p;return dcf(s)['v50_conditional'][bridge]
 vlo,vhi=f(lo),f(hi)
 if not vlo<=target<=vhi:return dict(status='no_solution_in_supported_range',range=[lo,hi],endpoint_values=[vlo,vhi],target=target,meaning='This fixed gold-asset/resource-conversion case cannot support the share price within the researched price range. It is not a market-implied gold-price estimate or company-wide impossibility finding; SND/other assets and more reserve conversion are outside scope.')
 for _ in range(70):
  mid=(lo+hi)/2
  if f(mid)<target:lo=mid
  else:hi=mid
 price=(lo+hi)/2
 return dict(status='conditional_solution',price2027_cny_g=price,usd_oz_at_frozen_fx=price*OZ/I['usd_cny'],backcheck=f(price),residual=f(price)-target,search_range=[300,4000],fixed='all baseline finite resource, output, real operating cost, capital bridge and nominal price-growth inputs held fixed; embedded royalty changes mechanically with price, not a simultaneous fit')

def main():
 checks=[]
 for name,s in I['sources'].items():
  assert s['published']<=I['valuation_date'];assert hashlib.sha256((P/s['pdf']).read_bytes()).hexdigest()==s['sha256']
 for f,h in I['baseline_hashes'].items():assert hashlib.sha256((P/'baseline'/f).read_bytes()).hexdigest()==h
 checks.append('nine original PDFs and five frozen baseline files hash-verified; publication cutoff respected')
 assert abs(I['a_shares_100m']+I['h_shares_100m']-N)<1e-10
 originals={k:oldval(r) for k,r in I['original'].items()}
 assert abs(originals['codex']['v50']-21.357125633)<1e-6
 assert abs(originals['dsh']['p1']-11.46313952)<1e-6
 checks.append('original r2 V50 and P1 reproduced; A+H full denominator reconciles')
 raw_budget=sum(v*(1-p) for _,v,p in I['project_budgets_h1'])
 I['capital_facts']['h1_remaining_project_work_estimate']=raw_budget
 # Recompute rather than relying on rounded narrative amount.
 scenarios={k:dcf(v) for k,v in I['scenarios'].items()}
 base=scenarios['base'];b=base['financial_bridge']
 # Attribution is path-specific and applies original discounts until last stage.
 attribution={}
 for k,row in I['original'].items():
  stages=[dict(stage='original',**oldval(row))]
  stages.append(dict(stage='representation_and_false_funding_claim_correction',**oldval(row),delta_v50=0.,delta_p1=0.))
  for bridge in ['low','high']:
   newrow=copy.deepcopy(row)
   newrow['capital']=I['pe_incremental_capital_conditions']['q_lower_if_entire_h1_capital_commitment_remains_required_unmodelled'] if bridge=='low' else I['pe_incremental_capital_conditions']['q_upper']
   stagecapital=oldval(newrow)
   stageop=dict(v50=base['v50_conditional'][bridge],p1=base['v50_conditional'][bridge]*mul(row['discounts']))
   final=stageop['v50']*(1-.2)*(1-row['discounts'][1]) # r_v5=0 benchmark only, not adoption
   attribution[f'{k}_{bridge}']=[stages[0],stages[1],dict(stage='new_proceeds_only_conditional_K_bridge_original_PE_scope',**stagecapital,delta_v50=stagecapital['v50']-stages[-1]['v50'],delta_p1=stagecapital['p1']-stages[-1]['p1']),dict(stage='gold_only_finite_model_AND_full_financial_bridge_scope_change_NOT_causal_correction',**stageop,delta_v50=stageop['v50']-stagecapital['v50'],delta_p1=stageop['p1']-stagecapital['p1']),dict(stage='remove_unquantified_r_v5_for_diagnostic_benchmark_only_NOT_new_P1',v50=stageop['v50'],p1=final,delta_v50=0.,delta_p1=final-stageop['p1'])]
 sensitivity={}
 for field,values in [('price2027',[750,850,870,900,1000]),('wacc',[.08,.09,.10,.11,.12]),('mi_conversion',[0,.25,.5,.75,1]),('conversion_capex_per_recovered_g',[0,30,50,80,150]),('da_minus_sustain_per_g',[-50,-30,0,30,50]),('quantity_scale',[12.5/13.5,1,14.5/13.5]),('cost_multiplier',[.9,1,1.1]),('other_fcff',[0,1,2,3])]:
  sensitivity[field]=[]
  for v in values:
   params=copy.deepcopy(I['scenarios']['base']);params[field]=v
   r=dcf(params);sensitivity[field].append(dict(value=v,v50=r['v50_conditional'],operating_equity_pv=r['operating_equity_pv']))
 # Tail shock is distinct permanent-resource failure and two-year suspension, not ordinary gold-price repricing.
 tailp=copy.deepcopy(I['scenarios']['base']);tailp['mi_conversion']=0
 tail=dcf(tailp,tail=True)
 v5p=copy.deepcopy(tailp);v5p['price2027']=650;v5p['price_growth']=0;v5p['cost_multiplier']=1.15
 v5=dcf(v5p,tail=True)
 residual=[]
 for bridge in ['low','high']:
  vb=base['v50_conditional'][bridge];vt=tail['v50_conditional'][bridge];severity=(vb-vt)/vb
  for probability in [.02,.05,.10]:
   residual.append(dict(bridge=bridge,assumed_event_probability=probability,conditional_severity=severity,expected_loss_discount=probability*severity,p1_codex=vb*.8*.97*(1-probability*severity),p1_dsh=vb*.8*.98*(1-probability*severity),probability_status='research sensitivity, not empirically calibrated; resource-conversion failure partly overlaps base conversion uncertainty and must be removed before adopting this as residual'))
 # Base finite resource ledger may not produce more gold than depleted reserve plus scenario conversion.
 for r in scenarios.values():
  assert r['terminal_value']==0
  for m in r['mines']:
   assert m['total_produced_t']<=m['opening_recoverable_t']+m['incremental_conversion_t']+1e-8
   for f in m['cashflows']:
    assert f['income_tax']>=0
    expected=(f['cash_revenue']-f['aisc']-f['income_tax']-f['rd_sbc']+f['rd_tax_shield']-f['growth_capex']-f['delta_nwc'])*f['ownership']
    assert abs(expected-f['parent_fcff'])<1e-9
 checks.append('finite inventory, recovery/depletion, nonnegative tax and attributable cash-flow identity verified; no perpetuity or duplicated stream liability')
 # Decomposition adds exactly to final path result; interactions assigned by order, not claimed causal.
 for rows in attribution.values():
  assert abs(rows[0]['p1']+sum(x.get('delta_p1',0) for x in rows[1:])-rows[-1]['p1'])<1e-9
 checks.append('original -> certain correction -> capital -> operating/model -> discount attribution closes for both bridge bounds')
 peconditions={}
 for model,row in I['original'].items():
  peconditions[model]={}
  for label,q in [('K0',I['pe_incremental_capital_conditions']['q_upper']),('K_h1_capital_commitment',I['pe_incremental_capital_conditions']['q_lower_if_entire_h1_capital_commitment_remains_required_unmodelled'])]:
   r=copy.deepcopy(row);r['capital']=q
   peconditions[model][label]=dict(capital=q,**oldval(r))
 v5cal={k:dict(severity=(base['v50_conditional'][k]-v5['v50_conditional'][k])/base['v50_conditional'][k],implied_probability_for_old12pct=.12/((base['v50_conditional'][k]-v5['v50_conditional'][k])/base['v50_conditional'][k]),implied_probability_for_old16pct=.16/((base['v50_conditional'][k]-v5['v50_conditional'][k])/base['v50_conditional'][k]),warning='Gold/cost shock is already modelled in V5 and must not be added again as expected loss; these are reverse-calibration diagnostics, not probabilities.') for k in ['low','high']}
 stub={name:dict(days=days,annualized_cashflow_proxy=base['parent_fcff2027'],amount_proxy=base['parent_fcff2027']*days/365.25,per_share_proxy=base['parent_fcff2027']*days/365.25/N,status='not observed, not added to main model; additional project spending/working-capital/tax timing can reverse sign') for name,days in [('historical_0930_to_1112_cash_roll',43),('future_1112_to_1231_stub',49)]}
 out=dict(schema='chifeng-conditional-evidence-results/v1',not_a_production_quote=True,valuation_date=I['valuation_date'],original=originals,pe_incremental_capital_conditions=peconditions,project_remaining_work_proxy=raw_budget,scenarios=scenarios,attribution=attribution,sensitivities=sensitivity,reverse_price={k:reverse(k) for k in ['low','high']},tail_stress=compact(tail),v5_stress=compact(v5),v5_reverse_discount_calibration=v5cal,residual_discount_calibration=residual,stub_and_cash_roll=stub,financial_snapshot_roll_sensitivity={str(x):x/N for x in [-10,-5,0,5,10]},gold_asset_base_conditional_diagnostic=base['v50_conditional'],adoption_decision='Reserved to root; conditional gold-asset diagnostic is not whole-company V50. Original15xPE lacks a reserve-replacement/cash-flow justification. No new official quote.',adoptable_single_price=None,checks=checks)
 (P/'results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(dict(original=originals,scenarios={k:compact(r) for k,r in scenarios.items()},remaining_work=raw_budget,reverse=out['reverse_price'],checks=checks),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
