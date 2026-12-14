"""Inspect the isolated 2026-12-13 runs without publishing or synthesizing a model vote."""
import json
import hashlib
from decimal import Decimal
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT))
from scripts import research_runner as runner, research_exchange as exchange
from scripts import earnings_scorecard as cards
from scripts import investment_valuation_reconcile as reconcile
from scripts import investment_event_window as events
from scripts.research_consistency import extract_audit

PREFIX = 'investment-2026-12-13-'
BASE = ROOT / 'output/dual-stock-20261213'
HISTORY = json.loads((HERE / (PREFIX+'pair-check.json')).read_bytes())['historical']


def read_ref(root, descriptor):
    p = root / descriptor['path']
    assert p.resolve().is_relative_to(root) and not p.is_symlink()
    raw = p.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == descriptor['sha256'], p
    return raw


def summarize(doc):
    pm = doc['price_map']
    return dict(currency=doc['meta']['currency'], mode=pm['mode'], v50=pm['v50'],
                p1=pm['p1']['base'] if pm['p1'] else None, t1=pm['t1']['price_condition'],
                controls={s:doc['research_controls'][s] for s in ('entry','add','holding')})


def archived(key):
    if key not in HISTORY:
        return None
    sec,gen=key.split('/')
    ref=HISTORY[key]
    day=ref['valuation_date']
    path=ROOT / 'research/investment/companies' / day / sec
    mp=path / f'investment-{sec[3:]}-{day}-price-map-{gen}.json'
    raw=read_ref(ROOT,dict(path=mp.relative_to(ROOT), sha256=ref['map_sha256']))
    doc=json.loads(raw)
    body=read_ref(ROOT,dict(path=doc['meta']['report_path'],sha256=ref['report_sha256'])).decode()
    return dict(date=day, reverse=reconcile.report_reverse(body), **summarize(doc))


def xiaomi_dsh_checks(report, reverse):
    """Test transcribed claims only against the actual, unchanged forward bridge."""
    model=extract_audit(report)['valuation']
    assert all(x in report for x in ('1.51倍', '21.821', '171.75', '140.25', '190.6', '316.0'))
    params=dict(shares=model['shares'], fx_to_quote=model['fx_to_quote'],
                multiple=reverse['multiple'], net_assets=reverse['net_assets'])
    base=reverse['base_profit']
    assert base==Decimal('140.25') and reverse['multiple']==15 and reverse['market_price']==Decimal('24.1')
    # The 11% NOPAT growth case is a sensitivity, not a correction to management guidance.
    forward=base*Decimal('1.11')
    t1=Decimal('21.821')
    cases=[
        dict(**params, kind='reverse', id='market', source='L493–494,1397',
             price=reverse['market_price'], base_profit=base, reported_ratio=Decimal('1.51'),
             model_basis='after_tax', base_basis='after_tax', tolerance=Decimal('0.005')),
        dict(**params, kind='holding', id='holding', source='L1420–1422, conditional NOPAT growth',
             price=t1, annual_return=Decimal('0.1'), distributions=[0,0], reported_profit=forward,
             tolerance=Decimal('0.005'))]
    outcome=reconcile.reconcile(dict(cases=cases))['cases']
    assert outcome[0]['status']=='mismatch' and outcome[0]['implied_ratio']==reverse['implied_ratio']
    start=outcome[1]['price_from_reported_profit']
    terminal=start*Decimal('1.21')
    return dict(inputs=cases, checks=outcome, terminal_price_hkd=terminal,
                annual_at_t1=(terminal/t1).sqrt()-1,
                annual_at_market=(terminal/reverse['market_price']).sqrt()-1)


def xiaomi_grok_check(report, reverse):
    """The published total and the sum of financial assets are not interchangeable."""
    assert all(x in report for x in ('2,051.64732', '708.08607', '34.60725', '96,803,144', '2.55'))
    components=list(map(Decimal, ('384.42969','42.34142','563.24577','565.37448',
                                '22.47158','123.21762','152.69608','197.87068')))
    total=sum(components)
    financial=total+Decimal('905.95675')-components[-1]-Decimal('454.53711')-Decimal('34.60725')
    assert financial==reverse['net_assets']
    model=extract_audit(report)['valuation']
    shares=Decimal(model['shares'])
    per_unit=Decimal('1e8')/shares/Decimal('.85653')
    value=(reverse['base_profit']*reverse['multiple']+financial)*per_unit
    assert round(value,3)==Decimal('15.717') and round(reverse['implied_ratio'],2)==Decimal('2.55')
    return dict(source='L52–54, L68–74, L151', component_sum=total,
                unresolved_resource_gap=total-1969, exact_duplicate_amount=None,
                financial_assets_net=financial, value=value,
                value_if_all_restricted_cash_excluded=value-(components[1]-Decimal('34.60725'))*per_unit,
                buyback_outflow_only_hkd_per_issued_share=Decimal(96803144)/shares)


def cmb_grok_check(report):
    """Reproduce the original report's equal-year timing and one-factor solutions."""
    assert all(x in report for x in ('33.328101', '23/365', '209/365', '2.0546', '8.5%', '2.5%'))
    dps=(4.57+(143874e6/25219845601-4.57/1.0316)*1.02)*.35

    def value(k,g):
        assert k>g
        interim=1.043/(1+k)**(23/365)
        flows=sum((dps*1.025**i-(1.043 if not i else 0))/(1+k)**(209/365+i) for i in range(5))
        terminal=dps*1.025**4*(1+g)/(k-g)/(1+k)**(209/365+4)
        return interim+flows,terminal,interim+flows+terminal

    def solve(lo,hi,fn):
        assert fn(lo)<0<fn(hi)
        for _ in range(72):
            mid=(lo+hi)/2
            if fn(mid)>0:
                hi=mid
            else:
                lo=mid
        assert abs(fn(mid))<1e-9
        return mid

    cash,terminal,base=value(.085,.02)
    assert round(base,6)==33.328101 and round(base*.92*.95,2)==29.13
    k=solve(.03,.15,lambda x:42.51-value(x,.02)[2])
    g=solve(-.02,.08,lambda x:value(.085,x)[2]-42.51)
    return dict(source='L78–92, L172', dps=dps, explicit_pv=cash, terminal_pv=terminal,
                terminal_share=terminal/base, value=base, value_at_codex_cost_only=value(.105,.02)[2],
                cost_at_price=k, cost_price_check=value(k,.02)[2],
                growth_at_price=g, growth_price_check=value(.085,g)[2])


def compare():
    records = []
    for tag, generators in [('mainpair',('codex','grok')), ('deepseek',('dsh',))]:
        root = BASE / tag
        run = Path((root/'run.path').read_text().strip())
        assert run.is_relative_to(root)
        req,_,_,inputs=runner.verify_prepared(run,(run/'request.json').read_bytes(),root,include_supplement=True)
        snapshot=json.loads((run/'framework-snapshot/manifest.json').read_bytes())
        hashes={name:f['sha256'] for name,f in snapshot['frameworks'].items()}
        assert len(hashes)==8 and all(f['review_guidance'] is None for f in inputs.values())
        if not records:
            expected=hashes
            calendar=req['created_at']
            handoff=snapshot['maintenance']['handoff']['sha256']
        assert hashes==expected and req['created_at']==calendar
        assert snapshot['maintenance']['handoff']['sha256']==handoff
        for gen in generators:
            for task in req['tasks']:
                sec=task['task_id']
                key=f'{sec}/{gen}'
                frozen=inputs[sec,gen]
                route=task['data_pack_meta']['research_route']['strategy']
                prior=archived(key)
                row=dict(security=sec, generator=gen, date=req['valuation_date'], batch=run.name,
                         isolated_root=str(root.relative_to(ROOT)),
                         route=route, pack=task['data_pack']['sha256'], prior=prior, status='unverified')
                records.append(row)
                folder=run / 'execution' / sec / gen
                accepted=[p for p in (folder/'accepted.json',folder/'retry-1/accepted.json') if p.exists()]
                if not accepted:
                    continue
                path,=accepted
                manifest=exchange.load_results(path,run/'request.json',root,grok_supplement=gen=='grok')
                entry,=[e for e in manifest['results'] if e['task_id']==sec and e['generator']==gen]
                if entry['status']!='completed':
                    row['status']=entry['status']
                    continue
                report=read_ref(root,entry['report']).decode()
                price=json.loads(read_ref(root,entry['price_map']))
                assert price['meta']['generator']==gen and price['meta']['valuation_date']==req['valuation_date']
                assert price['meta']['code']==task['code'] and price['meta']['report_path']==entry['report']['path']
                runner.validate_research_report(report,price,frozen,req,root,new_delivery=False)
                runner.validate_price_references(price)
                runner.validate_delivery_monitoring(price,frozen['delivery'])
                process=json.loads((path.parent/'process.json').read_bytes())
                assert process['status']=='completed' and not process.get('needs_review')
                card=cards.extract(report)
                now=summarize(price)
                row.update(status='verified', model=process.get('actual_model'), attempt=process.get('attempt'),
                           configured_profile=process['execution_profile']['profile_id'],
                           issued_at=manifest['created_at'], receipt=str(path.relative_to(ROOT)),
                           report=entry['report'], price_map=entry['price_map'],
                           t1_review=entry.get('t1_review'), forecasts=len(card['forecasts']), current=now,
                           reverse=reconcile.report_reverse(report))
                if key=='HK-01810/dsh':
                    row['original_basis_test']=xiaomi_dsh_checks(report,row['reverse'])
                if key=='SH-600036/grok':
                    row['original_basis_test']=cmb_grok_check(report)
                if key=='HK-01810/grok':
                    row['original_basis_test']=xiaomi_grok_check(report,row['reverse'])
                if prior:
                    assert prior['currency']==now['currency']
                    for field in ('v50','p1'):
                        a,b=prior[field],now[field]
                        if field=='v50':
                            a,b=(a or {}).get('base'),(b or {}).get('base')
                        row[field+'_change']=None if a is None or b is None else round(b-a,6)
                    row['scope_changes']={s:[prior['controls'][s]['status'],v['status']]
                        for s,v in now['controls'].items() if v['status']!=prior['controls'][s]['status']}
    for sec in ('SH-600036','HK-01810'):
        slots=[r for r in records if r['security']==sec]
        assert {r['generator'] for r in slots}=={'codex','grok','dsh'}
        assert len(slots)==3
        assert len({(r['pack'],r['route']) for r in slots})==1
    assert sum(bool(r['prior']) for r in records)==5
    # Schedule only. A time interval does not establish the exposure of a given business.
    schedule=[events.evaluate(as_of=calendar,scheduled_at='2026-12-15T'+stamp+':00+08:00')
              for stamp in ('09:30','10:00')]
    unit_cost_delta=Decimal('41396.7')/Decimal('30.7')-Decimal('40873.5')/Decimal('43.3')
    asp_delta=Decimal('1486.1')-Decimal('1062.8')
    return dict(isolated=True, inputs_created=calendar, methods=expected, handoff=handoff,
                review_guidance_at_freeze=None,
                xiaomi_unit_cost_check=dict(source='Q3 2026 pp 10–11, rounded units, includes mix',
                    currency='CNY', unit_cost_delta=unit_cost_delta, asp_delta=asp_delta,
                    coverage=asp_delta/unit_cost_delta),
                window_at_batch_creation=schedule,
                verified_count=sum(r['status']=='verified' for r in records), reports=records)


if __name__=='__main__':
    print(json.dumps(compare(), ensure_ascii=False,indent=2,allow_nan=False,default=reconcile.json_number))
