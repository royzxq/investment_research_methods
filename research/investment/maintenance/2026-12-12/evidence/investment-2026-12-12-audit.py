"""Read-only audit. Run from the repo root. Requires the original local company files and batches.
Emits JSON on stdout. No API, no trading, no production writes. Reference checkout 6311914.
"""
from scripts import investment_maintenance as im, earnings_scorecard as ec, research_valuation as rv
from scripts import research_paths as paths, research_consistency as rc, stock_price_map as prices
import collections as c
import copy
import hashlib
import json
import math
import statistics as st
import sys
from pathlib import Path
from decimal import Decimal as D
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
CUT = '2026-12-11'  # complete valuation dates only, Shanghai
START = '2026-12-08'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p): return json.loads(p.read_text())
def median(xs): return round(st.median(xs), 6) if xs else None
def count(rs, k): return c.Counter(r[k] for r in rs)
def num(x): return None if x is None else float(x)


def fp(path):
    b = path.read_bytes()
    return im.method_fingerprint(b), json.loads(b.decode().split(im.START)[1].split('```json')[1].split('```')[0])['as_of']


canonical = 'investment_framework.md'
compact = 'investment_framework_compact.md'
methods = {name: fp(ROOT/'framework'/name) for name in [canonical, compact]}
old = load(ROOT/'research/investment/weekly/2026-12-06/investment-2026-12-06-handoff.json')
pending = [i for i in old['reviews'] if i['status'] == 'pending']
pending_codes = {i['company'] for i in pending}
runs = {}
for req in sorted((ROOT/'output/runs/investment').glob('20??-??-??/*/request.json')):
    if not START <= req.parent.parent.name <= CUT:
        continue
    root = req.parent
    snap = root/'framework-snapshot'
    if not (snap/'manifest.json').exists():
        continue
    man = load(snap/'manifest.json')
    if man.get('origin') != 'prepared':
        continue
    tasks = load(req)['tasks']
    sources = man['frameworks']
    assert all(sha(snap/x['path']) == x['sha256'] for x in sources.values())
    tags = {f: fp(snap/f) for f in methods}
    runs[root.name] = dict(date=root.parent.name, tasks=len(tasks), maintenance=man.get('maintenance') is not None,
                           same_method=all(tags[n][0] == methods[n][0] for n in methods) and len(sources) == 8 and
                           all(sha(ROOT/'framework'/f) == sources[f]['sha256']
                               for f in sources if f not in methods),
                           template=man['delivery_contract']['prompt_template'], observations=tags[canonical][1],
                           pending_intersection=sorted({t['task_id'] for t in tasks} & pending_codes))
rows = []
for market, code in paths.company_identities(ROOT):
    for gen in ('codex', 'dsh', 'grok', 'claude'):
        for path in paths.company_runs(market, code, CUT, ROOT, generator=gen):
            data = prices.load_json(path)
            meta = data['meta']
            if meta['schema_version'] != 'stock-research/v4':
                continue
            report = ROOT/meta['report_path']
            text = report.read_text()
            if rc.START not in text:
                continue
            audit = rc.extract_audit(text)
            if audit['schema_version'] != 'stock-research-audit/v7':
                continue
            pm = data['price_map']
            model = audit['valuation']
            v = pm['v50'] or {}
            p = pm['p1'] or {}
            ctrls = data['research_controls']
            day = meta['valuation_date']
            try:
                t = num(prices.validate_t1_delivery(data))
            except ValueError:
                t = None  # historical syntax not retagged
            row = dict(date=day, security=path.parent.name, generator=gen, mode=pm['mode'],
                       entry=ctrls['entry']['status'], add=ctrls['add']['status'], holding=ctrls['holding']['status'],
                       v50=num(v.get('base')), low=num(v.get('low')), high=num(v.get('high')),
                       p1=num(p.get('base')), t1=t, kind=model['kind'], batch=None, strategy=None,
                       report=meta['report_path'], report_hash=sha(report), map_hash=sha(path))
            row['d5'] = [r['id'] for r in audit['constraints'] if r['id'].startswith('D5') and r['status'] in [
                'blocking', 'unknown']]
            row['basis'] = audit['p1_basis'].get('base') if audit['p1_basis'] else None
            row['retained'] = float(math.prod(1-D(x['value'])
                                    for x in audit['discounts'].values())) if row['p1'] else None
            card = ec.extract(text, required=False)
            if card:
                row.update(batch=card['batch_id'], forecasts=len(card['forecasts']),
                           same_as_benchmark=sum(f['value'] == f['benchmark'] for f in card['forecasts']),
                           end_dates=[f['period_end'] for f in card['forecasts']],
                           reviews=[i['status'] for i in card['reviews']],
                           available=ec.completion(ROOT, report, row['report_hash'], card))
            if day >= START and row['batch'] in runs:
                from scripts.research_acceptance import extract
                r14 = extract(text)['r14']
                row.update(oil_scope=r14['applicability'], oil_result=r14['stress_test'])
                b = ROOT/'output/runs/investment'/day/row['batch']
                task = next(t for t in load(b/'request.json')['tasks'] if t['task_id'] == row['security'])
                assert sha(b/task['data_pack']['path']) == task['data_pack']['sha256']
                m = task['data_pack_meta']
                md = m.get('market_data') or {}
                row.update(strategy=m['research_route']['strategy'], pack=task['data_pack']['sha256'],
                           close=(md.get('latest') or {}).get('close'), trade_day=md.get('trade_date'))
                try:
                    rc.validate_report(text, data, root=ROOT, require_lifecycle=True,
                                       require_acceptance=True, expected_schema=rc.SCHEMA)
                    row['recheck'] = 'ok'
                except Exception as e:
                    row['recheck'] = str(e)[:180]
            if model['kind'] == 'dcf_fcff':
                rev = audit['valuation_review']['reverse_dcf']
                if rev['cases']:
                    kwargs = {k: rev['cases'][0][k]
                              for k in ('segment_id', 'variable', 'target_price', 'lower', 'upper')}
                    roots = {}
                    for label in ['low', 'base', 'high']:
                        try:
                            roots[label] = float(rv.solve_reverse_dcf(model, scenario=label,
                                                 input_bridges=True, **kwargs)['parameter'])
                        except rv.ReverseNoSolutionError:
                            roots[label] = None
                    row.update(roots=roots, reported=rev['status'],
                               n_roots=sum(t is not None for t in roots.values()))
                calc = rv.evaluate_dcf(model, input_bridges=True)
                orig = calc['details']['base']
                assert all(rc.quote_round(x, meta['currency']) == v[k] for k, x in calc['values'].items())
                ev = orig['enterprise_value']
                term = sum(s['terminal_pv'] for s in orig['segments'])
                sc = copy.deepcopy(model['scenarios']['base'])
                for seg in sc['segments']:
                    seg['discount_rate'] += D('0.01')
                shocked = rv._scenario(sc, 'base', input_bridges=True, year_end_offset=model['year_end_offset'])
                ratio = shocked['equity_value']/orig['equity_value']
                row.update(tv_share=float(term/ev) if ev > 0 else None, drop=float(1-ratio),
                           shocked_v50=float(calc['values']['base']*ratio))
            rows.append(row)
rows.sort(key=lambda r: (r['date'], r['security'], r['generator']))


def stress(rs):
    d = [x for x in rs if 'drop' in x]
    tv = [x['tv_share'] for x in d if x['tv_share'] is not None]
    return dict(n=len(d), securities=len(count(d, 'security')), median_drop=median([x['drop'] for x in d]),
                drop_gt10=sum(x['drop'] > .1 for x in d), drop_gt15=sum(x['drop'] > .15 for x in d),
                positive_ev=len(tv), median_tv_ev=median(tv), tv_gt80=sum(t > .8 for t in tv), tv_gt100=sum(t > 1 for t in tv))


def summary(rs):
    d = [x for x in rs if x['p1'] and x['t1']]
    cards = [x for x in rs if 'forecasts' in x]
    return dict(n=len(rs), securities=len(count(rs, 'security')), dates=[min(count(rs, 'date')), max(count(rs, 'date'))], kinds=count(rs, 'kind'),
                modes=count(rs, 'mode'), p1_t1=len(d), inversions=[x['report'] for x in d if x['t1'] <= x['p1']],
                eligible=count(rs, 'entry'), add=count(rs, 'add'), holding=count(rs, 'holding'), stress=stress(rs),
                cards=len(cards), with_receipt=sum(bool(x['available']) for x in cards), forecasts=sum(x['forecasts'] for x in cards),
                benchmark_ties=sum(x['same_as_benchmark'] for x in cards),
                periods=c.Counter(t for x in cards for t in x['end_dates']), reviews=c.Counter(t for x in cards for t in x['reviews']))


subset = [r for r in rows if r['date'] >= START]


def pairs_report(rs):
    pr = []
    groups = c.defaultdict(dict)
    for r in rs:
        if not r.get('pack') or not r.get('available'):
            continue
        groups[(r['batch'], r['security'], r['pack'])][r['generator']] = r
    for key, gs in groups.items():
        if 'codex' not in gs or 'dsh' not in gs:
            continue
        a, b = gs['codex'], gs['dsh']
        rec = dict(batch=key[0], security=key[1], date=a['date'],
                   strategy=a['strategy'], same_model=a['kind'] == b['kind'])
        for k in ['mode', 'entry', 'add', 'holding']:
            rec[k] = a[k] != b[k]
        for k in ['v50', 'p1', 't1']:
            x, y = a[k], b[k]
            if x and y:
                rec[k] = float(max(D(str(x)), D(str(y)))/min(D(str(x)), D(str(y)))-1)
                if a['close']:
                    rec[k+'_split'] = (a['close'] >= x) != (a['close'] >=
                                                            y) if k != 'p1' else (a['close'] <= x) != (a['close'] <= y)
        if a['p1'] and b['p1']:
            rec['discount_gap'] = max(a['retained'], b['retained'])/min(a['retained'], b['retained'])-1
        if a['v50'] and b['v50']:
            rec['no_overlap'] = max(a['low'], b['low']) > min(a['high'], b['high'])
            if a['p1'] and b['p1']:
                lv = math.log(a['v50']/b['v50'])
                ld = math.log(a['retained']/b['retained'])
                rec['value_dominant'] = abs(lv) > abs(ld)
        pr.append(rec)
    return pr


def pair_summary(pr):
    out = dict(n=len(pr), securities=len(count(pr, 'security')), diff={k: sum(x[k] for x in pr) for k in ['mode', 'entry', 'add', 'holding']},
               by_strategy=count(pr, 'strategy'), same_model=count(pr, 'same_model'), no_overlap=sum(x.get('no_overlap', False) for x in pr),
               value_dominant=sum(x.get('value_dominant', False) for x in pr))
    for k in ['v50', 'p1', 't1']:
        gaps = [r[k] for r in pr if k in r]
        out[k] = dict(n=len(gaps), median=median(gaps), over15=sum(x > .15 for x in gaps), over20=sum(x > .20 for x in gaps),
                      with_close=sum(k+'_split' in x for x in pr), split=sum(x.get(k+'_split', False) for x in pr))
    return out


pairs = pairs_report(subset)
stats = dict(full=summary(rows), latest_dcf=stress(list({(r['security'], r['generator']): r for r in rows if 'drop' in r}.values())),
             recent=summary(subset), recent_by_producer={g: count([r for r in subset if r['generator'] == g], 'mode') for g in count(subset, 'generator')},
             batches=len(runs), tasks=sum(r['tasks'] for r in runs.values()), frozen=count(list(runs.values()), 'observations'),
             same_method=sum(r['same_method'] for r in runs.values()), maintenance=sum(r['maintenance'] for r in runs.values()),
             rechecks=c.Counter(r.get('recheck') for r in subset), strategies=count(subset, 'strategy'), pairs=pair_summary(pairs),
             by_strategy={s: pair_summary([x for x in pairs if x['strategy'] == s])
                          for s in count(pairs, 'strategy')},
             pairs_latest=pair_summary(list({r['security']: r for r in pairs}.values())))


def d5_control(ident):
    scopes = ('entry', 'add', 'holding')
    a = dict(baseline=None, release_all_of={k: [] for k in scopes}, constraints=[
        dict(id=ident, scope=['entry', 'add'], action='freeze', reason='同一重建约束', status='clear', lifecycle='persistent',
             release_conditions=[], clearance=dict(stage='waiting_review', evidence=['三项达成，只能回等待']))])
    d = dict(price_map=dict(mode='buy_candidate'), monitoring=[], research_controls={
        k: dict(refs=[], status=('normal' if k == 'holding' else 'eligible')) for k in scopes})
    try:
        return rc.validate_scoped_controls(a, d)
    except ValueError as exc:
        return str(exc)


def route_test():
    from scripts import dividend_data as dd
    from unittest.mock import patch

    def mock_fetch(endpoint, params, cache, call):
        if endpoint == 'daily_basic':
            items = [dict(ts_code='600900.SH', trade_date='20261116', close=10,
                          dv_ttm=3.99 if 'start_date' in params else 4.01)]
        else:
            assert endpoint == 'chinabond_10y'
            items = [dict(trade_date='20261116', **{'yield': 2})]
        return dict(status='ok', source=dd.SOURCES[endpoint], rows=items)
    with patch.object(dd, 'fetch', side_effect=mock_fetch):
        result = dd.classify('600900.SH', '20261116', ROOT, None)
    return {k: result[k] for k in ('strategy', 'spread_pp', 'status', 'gaps')}


def pingan():
    # H amounts in RMB before translation. A paid distributions reduce earnings for the remaining fraction of each year.
    k = .1
    z = sum(w/2.73*(1+k)**(1-t/365) for w, t in [(1.75, 222), (.98, 315)])
    h_cash = z*sum(2.73*1.03**(t-1)/(1+k)**t for t in range(1, 6))
    h_terminal = z*(2.73*1.03**4)*1.02/(k-.02)/(1+k)**5
    e = 10443.66/181.07641995
    roe = .115
    a_cash = 0
    for i, q in enumerate([2.7/(e*roe), .39, .37]+[.35]*4):
        d = e*roe*q
        income = e*roe
        for w, t in [(1.72, 253), (.98, 345)]:
            x = d*w/2.7
            a_cash += x/1.11**(i+(t-67)/365)
            income -= x*((1+roe)**(1-t/365)-1)
        e += income-d
    a_terminal = e/1.11**(7-67/365)
    return dict(a_cash=a_cash, a_terminal=a_terminal, h_cash=h_cash, h_terminal=h_terminal,
                h_hkd=(h_cash+h_terminal)/.85596, gap=(a_cash+a_terminal)/(h_cash+h_terminal)-1)


stats.update(d5_controls={k: d5_control(k) for k in ['D5', 'D5_DEEPENING']}, route_test=route_test(), pingan=pingan(),
             d5_ids=c.Counter(t for r in subset for t in r['d5']), p1_basis=count([r for r in subset if r['p1']], 'basis'),
             roots=count([r for r in rows if 'roots' in r], 'n_roots'),
             mixed_no_solution=sum(r.get('n_roots') in (1, 2) and r['reported'] == 'no_solution' for r in rows),
             gap_discount=median([p['discount_gap'] for p in pairs if 'discount_gap' in p]),
             dominant_if_over15=sum(p.get('value_dominant', False) for p in pairs if p.get('p1', 0) > .15))


def review_history():
    # Aggregate only. Neither personal trading details nor individual notifications are copied.
    import csv
    p = ROOT/'research/investment/tracking/trade-journal/周报复盘/估值减仓跟踪/逐笔跟踪.csv'
    if not p.exists():
        return None
    with p.open(encoding='utf-8-sig') as stream:
        history = list(csv.DictReader(stream))
    result = dict(sha256=sha(p))
    for threshold in ('', '20261018', '20261117', '20261208'):
        out = {}
        for n in (5, 20, 60):
            wins = [x for x in history if x[f'{n}日差值百分点'] and min(x['提醒交易日'], x['对照交易日']) >= threshold]
            diffs = [float(x[f'{n}日提醒涨跌%'])-float(x[f'{n}日对照涨跌%']) for x in wins]
            assert all(abs(a-float(x[f'{n}日差值百分点'])) < .00001 for a, x in zip(diffs, wins))
            out[n] = dict(n=len(wins), securities=len({w['代码'] for w in wins}),
                          mean_pp=st.mean(diffs) if diffs else None, median_pp=median(diffs),
                          last_signal=max((w['提醒交易日'] for w in wins), default=None))
        result[threshold or 'all'] = out
    return result


def pair_select():
    current = {k: dict(path='framework/'+n, sha256=sha(ROOT/'framework'/n))
               for k, n in [('canonical', canonical), ('compact', compact)]}

    def select(methods):
        r = im.select_adopted(ROOT, '2026-12-12', methods)
        return r['record']['id'] if r else None
    return dict(current=select(current), old=select(old['methods']), pending=len(pending), securities=len(pending_codes), withdrawals=len(old['withdrawn_sources']))


stats.update(history=review_history(), selection=pair_select(), oil_scope=count(subset, 'oil_scope'), oil_result=count(subset, 'oil_result'),
             oil_unknown_applicable=sum(r['oil_result'] == 'unknown' and r['oil_scope']
                                        == 'applicable' for r in subset),
             oil_scope_disputes=sum(
                 len({r['oil_scope'] for r in subset if r['security'] == k}) > 1 for k in count(subset, 'security')),
             all_mode_disputes=sum(len({r['mode'] for r in subset if r['security'] == k})
                                   > 1 for k in count(subset, 'security')),
             opposing=sum({'buy_candidate', 'frozen'} <= {
                          r['mode'] for r in subset if r['security'] == k} for k in count(subset, 'security')),
             eligible_close_p1=sum(r['entry'] == 'eligible' and r.get(
                 'close') is not None and r['p1'] is not None and r['close'] <= r['p1'] for r in subset),
             price_crosses=sum(r['p1'] is not None and r.get('close')
                               is not None and r['close'] <= r['p1'] for r in subset),
             close_count=sum(r.get('close') is not None for r in subset),
             full_pairs_recomputed=sum('roots' in r for r in rows),
             recent_report_batches=len(count(subset, 'batch')),
             recent_after_valuation_day=sum(r['available'][:10] > r['date']
                                            for r in subset if r.get('available')),
             latest_receipt=max(r['available'] for r in subset if r.get('available')),
             recent_anchors=c.Counter(r['trade_day'].replace('-', '') for r in subset),
             below_both_with_entry_diff=[r['security'] for r in pairs if r['entry']
                                         and r.get('p1', 1) <= .15 and r.get('t1', 1) <= .20],
             p1_entry_conflicts=[r['security'] for r in pairs if r['entry'] and any(
                 x['security'] == r['security'] and x['generator'] in ('codex', 'dsh') and x['entry'] == 'eligible' for x in subset)],
             by_model_kind={k: pair_summary([r for r in pairs if r['same_model'] == eq and 'p1' in r]) for k, eq in [('same', True), ('different', False)]})
print(json.dumps(dict(stats=stats, methods=methods, runs=runs, rows=rows, pairs=pairs), indent=2, ensure_ascii=False))
