from pathlib import Path
import json, hashlib, shutil, subprocess, sys, copy
from decimal import Decimal as D
H=Path(__file__).resolve().parent
P=Path('/Users/xinquanzhou/Workspace/investment_research_methods/research/investment/studies/valuation-revisions/2026-11-15/01810')
old=json.loads((P/'inputs.json').read_text())
for n in ['original-codex.md','original-dsh.md','pack.md','monthly-202610.pdf','safe-fx.txt']:
 shutil.copy2(P/'frozen'/n,H/'sources'/n)
F=old['facts']
F.update({'ordinary_equity_investments':'185.82791','preferred_investments':'382.43530','treasury_investments':'198.90149','fund_investments':'86.26543','short_fvtpl':'215.05612','long_amortized':'160.08606','equity_method_assets':'66.14910','deferred_tax_liability_net':'28.22040','deferred_tax_liability_gross':'38.59684','current_income_tax_liability':'35.31512','deposits_payable':'79.13044','loan_receivables_net':'130.89949','award_payables':'3.47152','india_claim_inr':'108332278898','india_attached_deposits_inr':'41570000000','india_interim_restricted_inr':'49170230000','h1_rou_da':'12.69524','h1_lease_cash':'14.07339','h1_core_ebit':'51.96324','h1_revenue':'2080.63227','h1_cogs':'1646.44189','h1_rd':'181.85665','h1_sales':'169.24978','h1_admin':'31.12071','h1_gross_capital_additions_ex_rou':'80.50026'})
I={'schema':'isolated-evidence-dcf/v1','code':'01810.HK','valuation_date':'2026-11-08','execution_date':'2026-11-15','batch':'142ea5b77a734fabb28da81c20cd7f7d','scope':'incremental valuation evidence only; no production write or Gate release','amount_unit':'100_million_CNY','quote_currency':'HKD','shares':old['shares'],'cny_per_hkd':old['cny_per_hkd'],'market_price':'30.38','facts':F,'original':{e:old[e] for e in ['codex','dsh']},'controls_preserved':{'codex':'original frozen; entry/add restrictions including R14 unchanged','dsh':'original tracking; entry/add earnings-quality restrictions unchanged'},'new_research_assumptions':{'investment_mark_scope':'All disclosed consolidated investments plus bank resources, paired with all fund LP debt; no claim of nonrecourse; no separate fund NAV added. Loans remain operating assets in fintech cash flows.','investment_marks_date':'2026-06-30; unchanged midcase marks are a research hypothesis at 2026-11-08, not measured current NAV','tax_reserve':'Net reported DTL used as allocation proxy; gross DTL and zero are sensitivities, no unsupported tax refund','operating_cash':'One month cash operating costs about325 hundred-million CNY; base300, low400, high250; includes finance/subsidiary liquidity; all deposits additionally ring-fenced tested separately','h2_cash_roll':'July1-Nov8 operating/financing-income/working-capital/asset-value change excluding known share events. -60/base0/+60; base zero is net offset scenario, not absence of cash flows. Expense SBC retained as economic cost; additional issuance from July-Oct already in shares. Existing-debt principal settlement changes both cash and debt and is not an extra deduction.','future_investment':'Annual gross additions and working-capital change expressly deducted in FCFF. Existing intangible and construction payable deducted in bridge; no future payment of same asset in capex. Unincurred PP&E commitment included in future capex, investment commitment creates asset (not full loss).','lease':'Operating-cash-rent method: EBIT reduced by annualized (cash lease payment minus ROU DA), scaled with revenue; DA excludes ROU; existing lease liability not deducted; future recurring rent remains in EBIT. This is an assumed normalized rent path, not a claim all contracts renew at same price.','sbc':'Normal SBC retained in segment EBIT; not added back in FCFF, equivalent recurring cash compensation. No separate normal-SBC pricing penalty. Basic issued denominator maintained for original comparison; incremental award dilution is separately tested, not stacked automatically.','fintech':'Internet includes fintech. Loan assets are operating assets (not separately added to NAV); ΔNWC includes funding needs. Required liquidity included in reserve; deposit cash not presumed distributable. Exact finance sub cash/investment allocation remains uncertain, bounded by an all-deposit extra-ringfence sensitivity.','capital_cost':'CNY nominal WACC8.5/9.5/11%, not HK listing currency shortcut. Range combines low CNY debt costs with much larger equity business/competition premium; 9.5% is research assumption, not estimated CAPM. P1 operates at an explicit 12% unlevered operating hurdle and is not a promised 12% stock IRR.','residual_price_risks':'No automatic fixed price charges for unquantified market flows, ordinary costs already in FCFF, or high market implied terminal expectations. Independent legal/recall and capital shocks remain named sensitivities; all original nonprice controls remain.'},'projection_years':list(range(2027,2033)),'year_end_offset':'0.1452054794520547945205479452','stub_days':'53','required_operating_return':'0.12','scenario_config':{},'manifest':[]}
# Ordered phone, IoT, internet including operating fintech, EV+AI, residual related services.
base_rev=[1750,1200,380,1050,20]; low_rev=[1600,1050,350,780,20]; high_rev=[1900,1350,410,1220,20]
names=['phone','iot','internet','ev_ai','other']
configs={
'base':{'r':base_rev,'growth':[.02,.06,.05,.12,0],'m':[[.025,.028,.03,.03,.03,.03],[.04,.045,.05,.05,.05,.05],[.45]*6,[-.02,0,.02,.03,.04,.04],[0]*6],'capex':[[.016]*6,[.03]*6,[.03]*6,[.06,.06,.055,.05,.045,.04],[.02]*6],'da':[.015,.02,.02,.02,.02],'nwc':.02,'wacc':.095,'g':[.02,.02,.02,.02,0],'roic':[.12,.15,.25,.12,.1],'reserve':300,'cash_roll':0,'risk_factor':1,'treasury_factor':1,'dtl':28.22040,'stub_fcff':0},
'low':{'r':low_rev,'growth':[0,.02,.02,.06,0],'m':[[.015,.018,.02,.02,.02,.02],[.03,.032,.035,.035,.035,.035],[.40]*6,[-.05,-.03,-.01,.01,.02,.02],[0]*6],'capex':[[.019]*6,[.035]*6,[.035]*6,[.075,.07,.065,.06,.055,.05],[.02]*6],'da':[.015,.02,.02,.02,.02],'nwc':.05,'wacc':.11,'g':[.015,.015,.015,.015,0],'roic':[.10,.12,.20,.10,.1],'reserve':400,'cash_roll':-60,'risk_factor':.80,'treasury_factor':.98,'dtl':38.59684,'stub_fcff':-12},
'high':{'r':high_rev,'growth':[.04,.08,.07,.16,0],'m':[[.035,.038,.04,.04,.04,.04],[.05,.055,.06,.06,.06,.06],[.48]*6,[.02,.035,.045,.05,.055,.055],[0]*6],'capex':[[.016]*6,[.03]*6,[.03]*6,[.06,.055,.05,.045,.04,.04],[.02]*6],'da':[.015,.02,.02,.02,.02],'nwc':.01,'wacc':.085,'g':[.025,.025,.025,.025,0],'roic':[.15,.18,.30,.15,.1],'reserve':250,'cash_roll':60,'risk_factor':1.1,'treasury_factor':1,'dtl':28.22040,'stub_fcff':12}}
for s,c in configs.items():
 out={'wacc':str(c['wacc']),'operating_cash':str(c['reserve']),'h2_cash_roll':str(c['cash_roll']),'equity_asset_mark_factor':str(c['risk_factor']),'treasury_asset_mark_factor':str(c['treasury_factor']),'investment_tax_reserve':str(c['dtl']),'stub_fcff':str(c['stub_fcff']),'segments':[]}
 for j,n in enumerate(names):
  rows=[];prior=D(str(c['r'][j]))
  for k,y in enumerate(I['projection_years']):
   rev=D(str(c['r'][j]))*(1+D(str(c['growth'][j])))**k
   # Incremental NWC for first projected year uses H1 annualized same-segment sales, not fictional prior capex.
   prev=prior if k else D(str([1727.84028,1119.18320,370.24018,895.20506,48.79582][j]))
   rows.append({'year':y,'revenue':str(rev),'reported_ebit_margin':str(c['m'][j][k]),'tax_rate':'0.20' if c['m'][j][k]>0 else '0','da':str(rev*D(str(c['da'][j]))),'capex':str(rev*D(str(c['capex'][j][k]))),'delta_nwc':str(max(D(0),rev-prev)*D(str(c['nwc'])))})
   prior=rev
  out['segments'].append({'id':n,'rows':rows,'terminal_growth':str(c['g'][j]),'terminal_roic':str(c['roic'][j]),'terminal_reported_ebit_margin':str(c['m'][j][-1]),'terminal_tax_rate':'0.20' if j<4 else '0'})
 I['scenario_config'][s]=out
# Preserve an intermediate DCF using the original 2027 revenue/margin assumption before EV coupling correction.
I['frozen_operating_dcf_scenario_config']=copy.deepcopy(I['scenario_config'])
I['ev_coupled_assumptions']={
 'low':{'units':450000,'asp_cny':210000,'related_revenue':'40','growth':'.10','gross_margin':['.20','.205','.21','.212','.214','.215'],'opex_2027':'300','opex_growth':'.01','cap_margin':None},
 'base':{'units':600000,'asp_cny':220000,'related_revenue':'50','growth':'.12','gross_margin':['.22']*6,'opex_2027':'310.5','opex_growth':'.07','cap_margin':None},
 'high':{'units':700000,'asp_cny':230000,'related_revenue':'60','growth':'.16','gross_margin':['.25']*6,'opex_2027':'360','opex_growth':'.10','cap_margin':'.06'}}
for k,a in I['ev_coupled_assumptions'].items():
 c=I['scenario_config'][k];ev=next(x for x in c['segments'] if x['id']=='ev_ai')
 initial=D(a['units'])*D(a['asp_cny'])/D('1e8')+D(a['related_revenue']);prev=D('895.20506')
 for n,x in enumerate(ev['rows']):
  oldrev=D(x['revenue']);da_rate=D(x['da'])/oldrev;capex_rate=D(x['capex'])/oldrev
  rev=initial*(1+D(a['growth']))**n;op=D(a['opex_2027'])*(1+D(a['opex_growth']))**n;gp=rev*D(a['gross_margin'][n]);ebit=gp-op
  if a['cap_margin'] and ebit/rev>D(a['cap_margin']):ebit=rev*D(a['cap_margin']);op=gp-ebit
  margin=ebit/rev
  x.update(revenue=str(rev),reported_ebit_margin=str(margin),tax_rate='.20' if margin>0 else '0',da=str(rev*da_rate),capex=str(rev*capex_rate),delta_nwc=str(max(D(0),rev-prev)*D(str(configs[k]['nwc']))),gross_profit=str(gp),allocated_operating_expense=str(op))
  prev=rev
 ev['terminal_reported_ebit_margin']=ev['rows'][-1]['reported_ebit_margin']
 I['ev_coupled_assumptions'][k]['revenue_2027']=str(initial)
I['new_research_assumptions']['ev_coupling']='2027 revenue explicitly units*manufacturerASP+related services; gross margin minus R&D/sales/admin/SBC costs; costs grow in nominal CNY, not an independent margin guess. Base60万*22万元+50亿元=1370亿元, gross22%, opex310.5亿元, EBIT-9.1亿元; thereafter12% revenue and7% opex growth. Prior1050/-2% combination held only as original-comparison DCF.'
for p in sorted((H/'sources').iterdir()):
 if p.is_file(): I['manifest'].append({'path':str(p.relative_to(H)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
(H/'inputs.json').write_text(json.dumps(I,ensure_ascii=False,indent=2)+'\n')
# Public exact-location candidates: all complete relevant pages retained.
sys.path.insert(0,'/Users/xinquanzhou/Workspace/investment_research_methods/scripts')
import research_jev as j
ex=H/'output'/'evidence_route'
if not (ex/'jev/config.json').exists(): j.prepare(ex,H,task_id='01810-r2-capital-fcff',day='2026-11-08',generator='codex',mode='auto')
cands=[]
for num,(a,b,label) in enumerate([(25,33,'profit-cash-capex'),(59,66,'statements'),(71,82,'valuation-segments'),(89,99,'investments-leases'),(104,104,'tax'),(112,116,'claims-commitments')],1):
 p=ex/'jev'/'materials'/f'section-{num}.txt'
 t=subprocess.check_output(['pdftotext','-layout','-f',str(a),'-l',str(b),str(H/'sources/interim-2026.pdf'),'-']).decode()
 p.write_text(t);cands.append({'id':f'S{num:02}','path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'start':0,'end':len(t),'public_url':'https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0923/2026092300296.pdf','title':f'2026 Interim PDF {a}-{b}: {label}'})
m=ex/'jev'/'manifest.json';m.write_text(json.dumps({'schema_version':'research-jev-candidates/v1','purpose':'annual_sections','query':'Capital pairing, operating investment and recurring profits','selection_complete':True,'candidates':cands},ensure_ascii=False,indent=2))
service=j.Service(json.loads((ex/'jev/config.json').read_text())); result=service.route(str(m));print(json.dumps(result,ensure_ascii=False))
if not (ex/'jev/summary.json').exists(): j.summarize(ex,persist=True)
