from pathlib import Path
import json,sys,hashlib,copy
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'engine'))
from research_valuation import _scenario

def segment(ident,rev,growth,margins,capex,da,rate,terminal_margin,g,roic,tax=.25,nwc=.02):
    years=[]
    for i,(gr,margin) in enumerate(zip(growth,margins)):
        prev=rev;rev*=1+gr
        years.append(dict(year=i+1,revenue=rev*10,ebit_margin=margin,tax_rate=tax if margin>0 else 0,da=(da[i] if isinstance(da,list) else rev*da)*10,capex=(capex[i] if isinstance(capex,list) else rev*capex)*10,delta_nwc=(rev-prev)*nwc*10))
    return dict(id=ident,source='S1 PDF pp4,7-8,15,23; S12 PDF pp206,238; A1-A5 evidence.md',assumptions='Forward 12-month periods from 2026-11-09; economic EBIT includes SBC; rentals stay operating expense; DA excludes lease principal/land rights; amounts CNY100m.',discount_rate=rate,years=years,terminal=dict(growth=g,roic=roic,margin=terminal_margin,tax_rate=tax))

def cap_bridge(label):
    p={'low':dict(cfo=20,capex=80,op_cash=60,other= -15,nci=75,listed=.85,private=.55,debt=.8,ant_profit=4,ant_pe=12,other_eq_profit=1.3,other_eq_pe=10),
       'base':dict(cfo=35,capex=70,op_cash=45,other=0,nci=57.272,listed=.925,private=.75,debt=.9,ant_profit=6.252,ant_pe=14,other_eq_profit=1.774,other_eq_pe=12),
       'high':dict(cfo=45,capex=60,op_cash=30,other=15,nci=40,listed=.98,private=.9,debt=1,ant_profit=8,ant_pe=17,other_eq_profit=2.2,other_eq_pe=14)}[label]
    days=132;period=91
    net_cash=474.505-266.530+79.7*.85712+(p['cfo']-p['capex'])*days/period-17.25-1.6+p['other']-p['op_cash']
    listed=100.594*p['listed']; private=130.447*p['private'];debt=10.880*p['debt']
    # March non-treasury bucket = 241.921; June residual under unchanged restricted treasury 4.017 = 250.193.
    residual=(431.148-(474.505-142.914-154.653)-4.017-241.921)*p['private']
    ant=p['ant_profit']*p['ant_pe'];other_equity=p['other_eq_profit']*p['other_eq_pe']
    items=[('net_cash_ex_operating',net_cash,'June cash minus five debt buckets; placing and pre-valuation forecast flows; no future capex reserve'),('listed_securities',listed,'March composition anchor with realizability/tax assumption'),('private_securities',private,'March carrying values adjusted for tax and exit/mark-to-model uncertainty'),('debt_investments',debt,'Net March carrying basis with further collection sensitivity'),('june_unallocated_delta',residual,'June aggregate bridge; not claimed as verified category allocation'),('ant_equity',ant,'Alibaba share of sustainable earnings times explicit equity multiple; excludes all equity-method earnings from FCFF'),('other_equity_method',other_equity,'Earnings approach excluding Ant; no addition of full carrying value'),('nci',-p['nci'],'Consolidated FCFF to common equity; book anchor range, not exact fair value'),('mezzanine',-7.584,'Latest redeemable request rights at carrying amount')]
    return p,dict(net_cash_before_operating_reserve=net_cash+p['op_cash'],net_cash_after_reserve=net_cash,quarter_equivalents=days/period,dividend_estimate=17.25,buyback_estimate=1.6,other_financial_assets=listed+private+debt+residual,ant_equity=ant,other_equity_method=other_equity,nci=p['nci'],mezzanine=7.584,total=sum(x[1] for x in items)),[dict(id=a,amount=b*10,reason=c,source='S1 pp15,20-21; S12 pp232-233,237,251; S17 p2; A6 evidence.md') for a,b,c in items]

cfg={
 'low':dict(cg=[.01]*5+[0]*5,cm=[.16]*10,cr=.115,ct=.16,cgterm=.015,croic=.20,ag=[.25,.20,.15,.12,.10,.08,.06,.05,.04,.03],am=[.08,.09,.10,.11,.12,.13,.14,.14,.14,.14],labs=[-60,-60,-55,-50,-40,-30,-20,-15,-10,-5],labgrowth=.15,ar=.125,aterm=.12,agterm=.025,aroic=.12,cap=[230,220,210,200,190,190,185,180,175,175],da=[55,80,110,140,160,170,170,165,160,150],res=[-20,-18,-15,-12,-10,-8,-6,-4,-2,0]),
 'base':dict(cg=[.04]*5+[.03]*5,cm=[.18,.18,.18,.18,.18,.18,.18,.18,.18,.18],cr=.10,ct=.18,cgterm=.02,croic=.25,ag=[.35,.30,.25,.20,.15,.12,.10,.08,.06,.04],am=[.10,.12,.14,.16,.18,.19,.20,.20,.20,.20],labs=[-56.944,-51.5,-41.5,-31.5,-21.5,-11.5,-1.5,3.5,8.5,13.5],labgrowth=.25,ar=.11,aterm=.19,agterm=.03,aroic=.15,cap=[220,210,200,195,190,185,185,185,185,185],da=[55,80,110,140,165,175,175,170,165,155],res=[-17.298,-12.55,-8.55,-4.55,-.55,-.55,-.55,-.55,-.55,-.55]),
 'high':dict(cg=[.06]*5+[.04]*5,cm=[.185,.19,.195,.20,.20,.20,.20,.20,.20,.20],cr=.09,ct=.20,cgterm=.025,croic=.30,ag=[.45,.35,.30,.25,.20,.15,.12,.10,.08,.05],am=[.11,.14,.17,.19,.21,.23,.24,.24,.24,.24],labs=[-50,-40,-25,-10,0,10,20,30,40,50],labgrowth=.35,ar=.10,aterm=.23,agterm=.035,aroic=.18,cap=[240,235,230,225,220,215,210,210,210,210],da=[55,85,120,150,180,200,205,205,200,195],res=[-14,-8,-4,0,2,3,4,5,5,5])}
model=dict(kind='dcf_fcff',currency='CNY',amount_unit='100_million',shares=19901959514,fx_to_quote=1/.85712,scenarios={})
capital={};detail={}
for label,p in cfg.items():
    commerce=segment('commerce',823.448,p['cg'],p['cm'],.016,.012,p['cr'],p['ct'],p['cgterm'],p['croic'],nwc=.03)
    hq_ratio=3.376/823.448
    for year in commerce['years']:year['ebit_margin']-=hq_ratio
    commerce['terminal']['margin']-=hq_ratio
    # Combining cloud and labs preserves the real -415% labs EBITA/revenue ratio without fabricating revenue.
    ai=segment('cloud_and_ai_labs',193.748,p['ag'],p['am'],p['cap'],p['da'],p['ar'],p['aterm'],p['agterm'],p['aroic'],nwc=.03)
    lab_rev=13.352; ai_parts=[]
    for row,loss in zip(ai['years'],p['labs']):
        lab_prev=lab_rev;lab_rev*=1+p['labgrowth']; cloud_rev=row['revenue']/10; cloud_ebit=cloud_rev*row['ebit_margin']; combined_ebit=cloud_ebit+loss
        row['revenue']+=lab_rev*10;row['ebit_margin']=combined_ebit/(cloud_rev+lab_rev);row['tax_rate']=.25 if combined_ebit>0 else 0;row['delta_nwc']+=(lab_rev-lab_prev)*.03*10
        ai_parts.append(dict(year=row['year'],cloud_revenue=cloud_rev,cloud_ebit=cloud_ebit,labs_revenue=lab_rev,labs_ebit=loss,combined_ebit=combined_ebit))
    other_losses=[min(0,x+3.376) for x in p['res']] if label!='high' else [x+3.376 for x in p['res']]
    residual=segment('other_businesses',45.264,[0]*10,[x/45.264 for x in other_losses],.015,.015,.11,0 if label!='high' else 8.376/45.264,0,.10,nwc=0)
    cp,cb,adj=cap_bridge(label);capital[label]=dict(inputs=cp,bridge=cb)
    row=dict(segments=[commerce,ai,residual],equity_adjustments=adj,equity_value=0)
    row['equity_value']=float(_scenario(row,label)['equity_value']);model['scenarios'][label]=row
    detail[label]=ai_parts
data=dict(schema='isolated-valuation-evidence-inputs/v1',production_eligible=False,valuation_date='2026-11-09',batch_id='5fcec3e82e044caaa8e6daa055b722e5',source_manifest='sources/manifest.json',original=dict(revenue_100m=11500,margin=.05,pe=15,d_base=.25,shares=19901959514,cny_per_hkd=.85712),model=model,capital=capital,ai_decomposition_cny_billion=detail,discounts=dict(d_base=dict(base=.25,range=[.20,.25]),r_chip=0,r_v5=0,r_gov=0,r_terminal=0),forecast_timing='10 forward 12-month years 2026-11-09 through 2036-11-09; end-year convention; June operating run-rate anchor is a proxy, not a repetition of elapsed cash flows',unavailable=dict(actual_20261109_cash=None,actual_20261109_financial_asset_breakdown=None,ant_separate_current_book_value=None,exact_nci_fair_value=None),controls_preserved=True)
(ROOT/'inputs.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
manifest=json.loads((ROOT/'sources/manifest.json').read_text())
web=ROOT/'sources/web_primary_snapshot.json'
manifest['files']=[r for r in manifest['files'] if r['path']!=str(web.relative_to(ROOT))]
manifest['files'].append(dict(path=str(web.relative_to(ROOT)),sha256=hashlib.sha256(web.read_bytes()).hexdigest(),bytes=web.stat().st_size,role='web_tool_snapshot',published_at='2026-08-28',note='Primary pages dated 2026-03-23, 2026-05-13, 2026-08-28; retrieval wrapper, not raw HTML. Direct download DNS unavailable.'))
(ROOT/'sources/manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
print('inputs ready')
