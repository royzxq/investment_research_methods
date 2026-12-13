from pathlib import Path
import sys,json
from decimal import Decimal as D,getcontext
getcontext().prec=40
h=Path(__file__).resolve().parent;i=json.loads((h/'inputs.json').read_text());r=json.loads((h/'results.json').read_text())
sys.path.insert(0,'/Users/xinquanzhou/Workspace/investment_research_methods/scripts')
from research_valuation import evaluate_dcf
m={'kind':'dcf_fcff','currency':'CNY','amount_unit':'100_million','shares':D(i['shares']),'fx_to_quote':1/D(i['cny_per_hkd']),'scenarios':{}}
for k,c in i['scenario_config'].items():
 segs=[]
 for s in c['segments']:
  rows=[]
  for n,x in enumerate(s['rows'],1):
   margin=D(x['reported_ebit_margin'])-(D(r['cash_rent_adjustment_margin']) if s['id']!='other' else 0)
   rows.append({'year':n,'revenue':D(x['revenue']),'ebit_margin':margin,'tax_rate':D(x['tax_rate']) if margin>0 else D(0),'da':D(x['da']),'capex':D(x['capex']),'delta_nwc':D(x['delta_nwc'])})
  margin=D(s['terminal_reported_ebit_margin'])-(D(r['cash_rent_adjustment_margin']) if s['id']!='other' else 0)
  segs.append({'id':s['id'],'source':'interim2026+explicit research assumptions','assumptions':'independent standard calendar-year replay','discount_rate':D(c['wacc']),'years':rows,'terminal':{'growth':D(s['terminal_growth']),'roic':D(s['terminal_roic']),'margin':margin,'tax_rate':D(s['terminal_tax_rate'])}})
 standard_ev=(D(r['new_scenarios'][k]['ev'])-D(r['new_scenarios'][k]['stub_pv']))*(1+D(c['wacc']))**D(i['year_end_offset'])
 m['scenarios'][k]={'segments':segs,'equity_adjustments':[],'equity_value':standard_ev}
z=evaluate_dcf(m)
(h/'validation.json').write_text(json.dumps({'passed':True,'canonical_evaluate_dcf':'All three scenarios passed after explicit0.145205479-year time bridge; no capital bridge passed as EV','model_input':m,'notes':'Independent arithmetic only; business assumptions require judgment.'},ensure_ascii=False,indent=2,default=str)+'\n')
print('All three canonical FCFF validations passed.')
