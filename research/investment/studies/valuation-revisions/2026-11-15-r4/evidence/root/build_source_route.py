"""Record actually read public pages; no source discovery or financial decisions."""
from pathlib import Path
import hashlib
import json
import subprocess

ROOT = Path(__file__).resolve().parent
STUDY = ROOT.parent.parent
execution = ROOT/'output/source_route'
materials = execution/'jev/materials'
materials.mkdir(parents=True, exist_ok=True)
specs = [
 ('09988/sources/annual2026.pdf', [219,220,221,222], 'https://www.hkexnews.hk/listedco/listconews/sehk/2026/0618/2026061800844.pdf'),
 ('evidence/alibaba_business/sources/june2026-call.pdf', [8,11,12,13,14], 'https://data.alibabagroup.com/ecms-files/1567773279/9a0e4864-83fe-4a69-aa1e-e5c14f5b2e73/EN%20Jun%202026%20Q%20-%20Alibaba%20Earnings%20Call.pdf'),
 ('01810/sources/interim-2026.pdf', [30,111,114,125], 'https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0923/2026092300296.pdf'),
 ('evidence/xiaomi_capital/sources/xiaomi-bond-20201218.pdf', [163,350], 'https://www1.hkexnews.hk/listedco/listconews/sehk/2020/1218/2020121800220_c.pdf'),
 ('evidence/xiaomi_capital/sources/xiaomi-annual-2025.pdf', [346,349,391], 'https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0428/2026042800526.pdf'),
]
rows=[]
for relative,pages,url in specs:
    source=STUDY/relative
    for page in pages:
        content=subprocess.check_output(['pdftotext','-f',str(page),'-l',str(page),str(source),'-']).decode()
        dest=materials/f'{source.stem}-{page}.txt'
        dest.write_text(content)
        rows.append(dict(id=f'R{len(rows)+1:02}',path=str(dest),sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),start=0,end=len(content),public_url=url,title=f'{source.stem} PDF {page}'))
for name,url in [('presentation-read.json','https://ir.mi.com/static-files/bdeea0b9-246c-45be-8cb4-ab4faaddf80a'),('primary-read.json','https://12366.chinatax.gov.cn/bzds/058/058-5-1.html')]:
    content=json.loads((ROOT/name).read_text())['web_tool_text']
    # primary-read contains three public sources, all retained; URL is a declared
    # primary entry only. Its body gives the presentation, tax law and court mirror URLs.
    dest=materials/(Path(name).stem+'.txt');dest.write_text(content)
    rows.append(dict(id=f'R{len(rows)+1:02}',path=str(dest),sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),start=0,end=len(content),public_url=url,title=name+' public tool extract; source URLs in body'))
manifest=dict(schema_version='research-jev-candidates/v1',purpose='annual_sections',query='已定位的资本归属、费用率、云必要投入与纳税原文复核',selection_complete=True,candidates=rows)
(execution/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
config=json.loads((STUDY/'evidence/xiaomi_capital/output/source_cashflow_route/jev/config.json').read_text())
config.update(root=str(ROOT),execution_dir=str(execution),materials_dir=str(materials),task_id='r4-root-precise-evidence',valuation_date='2026-11-08')
(execution/'jev/config.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'candidates':len(rows),'characters':sum(x['end'] for x in rows),'manifest':str(execution/'manifest.json')}))
