from pathlib import Path
import sys, json, hashlib, subprocess, importlib.util
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
R4 = ROOT.parent.parent
METHODS = Path('/Users/xinquanzhou/Workspace/investment_research_methods')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
sources = [
 dict(id='CT-S1',path=R4/'09988/sources/annual2026.pdf',url='https://www.hkexnews.hk/listedco/listconews/sehk/2026/0618/2026061800844.pdf',title='Alibaba FY2026 Annual Report',published_at='2026-06-18',read_pages=[95,206,218,219,220,221,222,223,224,238,251,263]),
 dict(id='CT-S2',path=R4/'09988/sources/june2026.pdf',url='https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0820/2026082000745.pdf',title='Alibaba June Quarter 2026 Results',published_at='2026-08-20',read_pages=[5,7,8,9,10,15,23,26]),
 dict(id='CT-S3',path=ROOT.parent/'alibaba_business/sources/june2026-call.pdf',url='https://data.alibabagroup.com/ecms-files/1567773279/9a0e4864-83fe-4a69-aa1e-e5c14f5b2e73/EN%20Jun%202026%20Q%20-%20Alibaba%20Earnings%20Call.pdf',title='June Quarter 2026 Results Conference Call',published_at=None,public_event_date='2026-08-20',artifact_created_at='2026-08-27',publication_basis='Public call 2026-08-20; PDF creation metadata2026-08-27 does not establish web publication; exact transcript upload date unverified',read_pages=[7,10,11,12,16,17]),
]
webs=[
 ('CT-S4','primary_final.json','https://12366.chinatax.gov.cn/bzds/058/058-5-1.html','中华人民共和国企业所得税法','2020-03-23','articles 1,4,5,11,17,18,21,28; articles 41,50,52 separately in capex_plan_read.json'),
 ('CT-S5','primary_final.json','https://fgk.chinatax.gov.cn/zcfgk/c102416/c5202426/content.html','财税〔2018〕76号','2018-07-11','body clauses 1–3; document date'),
 ('CT-S6','tax_full.json','https://www.chinatax.gov.cn/chinatax/n810341/n810765/c102408/202301/c5196137/content.html','研发费用加计扣除：2023年第7号','2023-03-26','body clauses 1–3; signature date'),
 ('CT-S7','tax_full.json','https://shanghai.chinatax.gov.cn/zcfw/zcfgk/qysds/202309/t468599.html','设备器具扣除：2023年第37号','2023-09-07','body clauses 1–2; promulgated 2023-08-18'),
 ('CT-S8','primary_final.json','https://www.alibabacloud.com/blog/603595','2026 Apsara: Eddie Wu full-stack AI roadmap','2026-09-23','lines 85–102; management speech 2026-09-22'),
 ('CT-S9','capex_plan_read.json','https://home.alibabagroup.com/en-US/document-1830678592242057216','Alibaba to Invest RMB380 billion in AI and Cloud Infrastructure','2025-02-24','lines 9–12'),
 ('CT-S10','capex_plan_read.json','https://home.alibabagroup.com/en-US/document-1911884625546838016','Apsara Conference 2025: Full Stack AI + Cloud','2025-09-29','lines 9–13'),
 ('CT-X1','tax_full.json','https://stbrain.kjt.zj.gov.cn/CarrierList.aspx?Code=HT','浙江省高新技术企业名录',None,'row 1 阿里云计算有限公司; date/certification validity absent; excluded from historical tax-rate proof'),
]
for ident,file,url,title,day,loc in webs:
 sources.append(dict(id=ident,path=ROOT/'sources'/file,url=url,title=title,published_at=day,read_location=loc,format='web_tool_snapshot_not_original_html',historical_admissibility='excluded_date_unknown' if day is None else 'pre_cutoff'))
spec=importlib.util.spec_from_file_location('research_jev',METHODS/'scripts/research_jev.py')
jev=importlib.util.module_from_spec(spec);spec.loader.exec_module(jev)
execution=ROOT/'output/source_review'
if not (execution/'jev/config.json').exists():
 jev.prepare(execution,ROOT,task_id='09988-cloud-tax-r4',day='2026-11-09',generator='codex',mode='auto')
materials=execution/'jev/materials'
candidates=[]
for src in sources[:3]:
 raw=subprocess.check_output(['pdftotext','-layout',str(src['path']),'-']).decode()
 pages=raw.split('\f')
 for page in src['read_pages']:
  content=pages[page-1]
  path=materials/f"{src['id']}-p{page}.txt"
  path.write_text(content)
  candidates.append(dict(id=f"{src['id']}-p{page}",path=str(path),sha256=sha(path),start=0,end=len(content),public_url=src['url'],title=f"{src['title']}, PDF page {page}"))
for src in sources:
 src['sha256']=sha(src['path']);src['bytes']=src['path'].stat().st_size;src['path']=str(src['path']);src['retrieved_at']='2026-11-15';src['verification']='read_original' if src.get('format') is None else 'read_official_web_body'
(ROOT/'source_index.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2)+'\n')
manifest=dict(schema_version='research-jev-candidates/v1',purpose='annual_sections',query='已定位云资本购置、设备寿命、折旧、租赁及主体税务完整页面；不请求估值裁决',selection_complete=True,candidates=candidates)
(execution/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
cap=[220,210,200,195,190,185,185,185,185,185]
cases=[]
for w,life,b in [(.6,5,20),(.65,5,20),(.7,5,20),(.8,5,20),(.7,4,20),(.8,3,20),(.7,5,10),(.7,5,50)]:
 rows=[]
 for y in range(1,11):
  da=sum(c*(w/life if 1<=y-i<=life else 0)+c*((1-w)/b if 1<=y-i<=b else 0) for i,c in enumerate(cap,1) if i<y)
  net=sum(c*(w*max(1-(y-i)/life,0)+(1-w)*max(1-(y-i)/b,0)) for i,c in enumerate(cap,1) if i<=y)
  prior=rows[-1]['new_cohort_net_ppe'] if rows else 0
  assert abs(prior+cap[y-1]-da-net)<1e-8
  rows.append(dict(year=y,new_cohort_depreciation=da,new_cohort_net_ppe=net))
 cases.append(dict(equipment_weight=w,equipment_life=life,long_asset_life=b,rows=rows))
output=dict(kind='conditional_cohort_reconciliation_not_valuation',currency='CNY',unit='billion',cash_capex_assumed_equal_to_placed_in_service_cost=True,convention='end-year commissioning; zero salvage; no disposals except fully depreciated retirement; excludes all opening assets',source_schedule='R2 base only, retained unchanged for diagnosis',capex=cap,cases=cases,derived_facts=dict(ttm_group_capex=126.063-38.676+67.678,gross_equipment_share=238.760/433.522,ex_cip_equipment_share=238.760/(433.522-55.637),gross_net_increase_equipment_share=(238.760-157.252)/(433.522-331.765)))
(ROOT/'cohort_check.json').write_text(json.dumps(output,indent=2)+'\n')
print(json.dumps(dict(source_count=len(sources),candidate_count=len(candidates),candidate_characters=sum(x['end'] for x in candidates),ttm_group_capex=output['derived_facts']['ttm_group_capex'])))
