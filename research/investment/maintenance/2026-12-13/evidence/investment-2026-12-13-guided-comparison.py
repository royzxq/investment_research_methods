"""Re-verify both isolated sets of research receipts. Run locally with Python 3.11.
No network access or mutation. Report correctness still requires reading the originals.
"""
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import json
import runpy
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
PREFIX = "investment-2026-12-13-"
PREVIOUS = HERE / (PREFIX+"compare-models.json")
OUT = ROOT / "output/dual-stock-20261213-guided"
sys.path.insert(0, str(ROOT))
from scripts import research_runner as runner, research_exchange as exchange
from scripts import research_prompt_inputs as prompts, earnings_scorecard as cards
from scripts import investment_valuation_reconcile as reconcile
from scripts import investment_event_window as events
from scripts import investment_weekly_feedback as weekly

VERSION = "stock-review-guidance/v1"
old = runpy.run_path(str(PREVIOUS.with_suffix('.py')))


def plain(v):
    return json.loads(json.dumps(v, ensure_ascii=False, default=reconcile.json_number, allow_nan=False))


def read(p):
    return json.loads(p.read_bytes())


def folder(root):
    p = Path((root/'run.path').read_text().strip())
    assert p.is_relative_to(root) and p.resolve() == p
    return p


def runtime(path, version):
    meta = read(path/'process.json')
    raw = (path/'jev-runtime-prompt.txt').read_bytes()
    assert meta['stdin_transport']=='frozen_file'
    digest = sha256(raw).hexdigest()
    assert digest == meta['jev_runtime_prompt_sha256']
    scoped = meta['generator']=='grok'
    instruction = prompts.review_instructions(VERSION, scoped=scoped).encode()
    assert raw.count(instruction) == (1 if version else 0)
    assert raw.count("按主模型原式回代现价反解".encode()) == (1 if version else 0)
    if version and scoped:
        assert meta['shared_evidence_dependency_sha256']
    return dict(runtime_sha256=digest, guidance=version, attempt=meta['attempt'],
                started_at=meta['started_at'], profile=meta['execution_profile']['profile_id'],
                observed_model=meta.get('actual_model'), submitted_at=meta.get('completed_at'),
                public_evidence_dependency=meta.get('shared_evidence_dependency_sha256'))


def calendar_checks(stamp):
    return [events.evaluate(as_of=stamp, scheduled_at=f'2026-12-15T{hour}:00+08:00')
            for hour in ('09:30','10:00')]


def announcements(old_run, run, security):
    def at(path):
        doc = read(path/'execution'/security/'codex/runner/stock-announcements.json')
        query = doc.pop('queried_at')
        assert doc['status']=='indexed' and doc['category']=='all'
        assert not doc['truncated'] and not doc['rejected_rows'] and len(doc['filings'])==doc['provider_total']
        return query,doc
    t1,before=at(old_run)
    t2,after=at(run)
    assert after == before
    return dict(filings=len(after['filings']), source=after['source'], same_directory=True,
                start=after['start_date'], end=after['end_date'], previous_lookup=t1, current_lookup=t2)


def bridge():
    # Published amounts in RMB thousand. Term deposits split into LT and ST.
    terms = ['cash','restricted','deposit_lt','deposit_st','st_amortized','st_fvtpl','lt_amortized','treasury_fvtpl']
    amounts = [
        ('FY2025','annual.pdf',[32,272,368],2326,[26914377,4578635,92045627,51308666,200000,29273546,13405600,21562313]),
        ('H1 2026','h1.pdf',[26,32,40],2193,[37252369,4138063,65710773,62465572,500000,21505612,16008606,19890149]),
        ('Q3 2026','q3.pdf',[27,34,42],1969,[38442969,4234142,56324577,56537448,2247158,12321762,15269608,19787068])]
    src=folder(old['BASE']/'mainpair')/'execution/HK-01810/codex/runner/shared-evidence/sources'
    for period,source,pages,announced,values in amounts:
        total=Decimal(sum(values))/100000
        yield dict(period=period, document=str((src/source).relative_to(ROOT)),
                   sha256=sha256((src/source).read_bytes()).hexdigest(), pdf_pages=pages,
                   components_RMB_thousands=dict(zip(terms,values,strict=True)),
                   announced_RMB_100m=announced, sum_RMB_100m=total, unresolved_RMB_100m=total-announced,
                   proven_overlap_RMB_100m=None)


def one(root,run,req,task,producer,frozen,before):
    sec = task['task_id']
    assert before['pack']==task['data_pack']['sha256']
    assert before['route']==task['data_pack_meta']['research_route']['strategy']
    previous=runtime((ROOT/before['receipt']).parent, None)
    base=run/'execution'/sec/producer
    folders = [p for p in (base,base/'retry-1') if (p/'accepted.json').exists()]
    row=dict(security=sec,generator=producer,batch=run.name,isolated_root=str(root.relative_to(ROOT)),
             pack=before['pack'],route=before['route'], prior=before['current'],
             old_report=before['report'], old_batch=before['batch'], previous_run=previous,
             old_reverse=before['reverse'],status='pending')
    if not folders:
        if (base/'jev-runtime-prompt.txt').exists():
            row['in_progress']=runtime(base,VERSION)
        return row
    folder,=folders
    receipt=folder/'accepted.json'
    evidence=exchange.load_results(receipt,run/'request.json',root,grok_supplement=producer=='grok')
    entry,=[e for e in evidence['results'] if e['task_id']==sec and e['generator']==producer]
    meta=read(folder/'process.json')
    assert entry['status']==meta['status']=='completed' and not meta.get('needs_review')
    executed=runtime(folder, VERSION)
    assert executed['profile']==previous['profile']
    assert datetime.fromisoformat(executed['started_at']) > datetime.fromisoformat(before['issued_at'])
    report=old['read_ref'](root,entry['report']).decode()
    pm=json.loads(old['read_ref'](root,entry['price_map']))
    assert pm['meta']['report_path']==entry['report']['path'] and pm['meta']['generator']==producer
    assert pm['meta']['code']==task['code'] and pm['meta']['valuation_date']==req['valuation_date']
    runner.validate_research_report(report,pm,frozen,req,root,new_delivery=False)
    runner.validate_price_references(pm)
    runner.validate_delivery_monitoring(pm,frozen['delivery'])
    card=cards.extract(report)
    now=old['summarize'](pm)
    assert now['currency']==row['prior']['currency']
    row.update(status='verified', current_run=executed, issued_at=evidence['created_at'],
               receipt=str(receipt.relative_to(ROOT)), report=entry['report'], price_map=entry['price_map'],
               t1_review=entry.get('t1_review'), forecasts=len(card['forecasts']), current=now,
               reverse=reconcile.report_reverse(report))
    for k in ['v50','p1']:
        a,b=row['prior'][k],now[k]
        if k=='v50':
            a,b=(a or {}).get('base'),(b or {}).get('base')
        row[k+'_change']=None if a is None or b is None else round(b-a,6)
    row['scope_changes']={s:[row['prior']['controls'][s]['status'],v['status']]
        for s,v in now['controls'].items() if v['status']!=row['prior']['controls'][s]['status']}
    return row


def review(rows, after):
    """Run the feedback reader on each archive separately. Do not pool batch identities."""
    by=max(weekly.cutoff(x['issued_at']) for x in rows)
    results={}
    for root in sorted({x['isolated_root'] for x in rows}):
        record=weekly.collect(ROOT/root,weekly.cutoff(after),by)
        subset=[x for x in rows if x['isolated_root']==root]
        assert not record['gaps'] and len(subset)==record['new_reports']
        for item in record['deliveries']:
            pair,=[x for x in subset if item['report']==x['report']]
            assert item['price_map']==pair['price_map'] and item['controls']==pair['current']['controls']
            assert item['reverse_check']==plain(pair['reverse'])
        results[root]=dict(after_exclusive=after, by_inclusive=by.isoformat(),
            counts={k:record[k] for k in ('new_reports','new_forecasts','comparable_groups',
                                          'different_groups','entry_eligibility_diff','add_eligibility_diff')},
            review_flags=[{k:r[k] for k in ('security','different_scopes','eligibility_flips')}
                          for r in record['control_reviews']],
            reverse=[dict(security=d['security'],generator=d['generator'],status=d['reverse_check']['status'])
                     for d in record['deliveries']])
    return results


def compare(partial=False):
    assert __debug__
    previous=read(PREVIOUS)
    assert plain(old['compare']())==previous and previous['verified_count']==6
    rows=[]
    indexes={}
    for tag,producers in [('mainpair',('codex','grok')),('deepseek',('dsh',))]:
        root=OUT/tag
        run=folder(root)
        historic=folder(old['BASE']/tag)
        prior=read(historic/'request.json')
        req,_,_,inputs=runner.verify_prepared(run,(run/'request.json').read_bytes(),root,include_supplement=True)
        assert req['batch_id']!=prior['batch_id']
        assert dict(req,batch_id=prior['batch_id'])==prior
        new=read(run/'framework-snapshot/manifest.json')
        before=read(historic/'framework-snapshot/manifest.json')
        for k in ('frameworks','maintenance','research_baselines','ai_watchlists','evidence_workflow'):
            assert new.get(k)==before.get(k), k
        assert new['review_guidance']==VERSION and not before.get('review_guidance')
        assert all(v['review_guidance']==VERSION for v in inputs.values())
        for task in req['tasks']:
            sec=task['task_id']
            if tag=='mainpair':
                indexes[sec]=announcements(historic,run,sec)
            for gen in producers:
                ref,=[r for r in previous['reports'] if r['security']==sec and r['generator']==gen]
                rows.append(one(root,run,req,task,gen,inputs[sec,gen],ref))
    count=sum(row['status']=='verified' for row in rows)
    assert partial or count==6
    feedback=dict(before=review(previous['reports'],previous['inputs_created']))
    if count==6:
        feedback['after']=review(rows,previous['inputs_created'])
    return dict(isolated=True, request_timestamp_replayed=previous['inputs_created'], methods=previous['methods'],
                handoff=previous['handoff'], baseline_sha256=sha256(PREVIOUS.read_bytes()).hexdigest(),
                directories=indexes, guidance=VERSION, verified_count=count, feedback=feedback,
                windows_at_request=calendar_checks(previous['inputs_created']),
                xiaomi_cash=list(bridge()), xiaomi_unit_cost=previous['xiaomi_unit_cost_check'],reports=rows)


if __name__=='__main__':
    assert sys.argv[1:] in ([], ['--partial'])
    print(json.dumps(plain(compare('--partial' in sys.argv)),ensure_ascii=False,indent=2,allow_nan=False))
