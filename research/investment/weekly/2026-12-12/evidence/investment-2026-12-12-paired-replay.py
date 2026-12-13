"""Offline review of the original sample. Run from this checkout.
PYTHONPATH=. python3 <this_file> <original_local_checkout>
Reads original evidence with its original contract. The D5 comparison is
counterfactual only. No adoption, score changes or API calls.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import hashlib
import json
import sys
from decimal import Decimal

from scripts import earnings_scorecard as cards, research_consistency as rc
from scripts import research_paths as paths, stock_price_map as prices


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def review(root):
    audit_dir = root / 'research/investment/maintenance/2026-12-12'
    source = audit_dir / 'evidence/investment-2026-12-12-metrics.json'
    metrics = json.loads(source.read_text())
    groups, rows = {}, []
    for record in metrics['pairs']:
        pair = []
        day, security = record['date'], record['security']
        market, code = security.split('-')
        run = root / 'output/runs/investment' / day / record['batch']
        request = json.loads((run / 'request.json').read_text())
        task, = [t for t in request['tasks'] if t['task_id'] == security]
        pack_hash = sha(run / task['data_pack']['path'])
        assert pack_hash == task['data_pack']['sha256']
        canonical = (run / 'framework-snapshot/investment_framework.md').read_bytes()
        assert not rc.d5_instances_enabled(canonical)
        for gen in ('codex', 'dsh'):
            pm = paths.company_path(market, code, day, 'price-map', root, generator=gen)
            data = prices.load_json(pm)
            report = root / data['meta']['report_path']
            assert report == paths.company_path(market, code, day, 'research', root, generator=gen)
            raw = report.read_text()
            card = cards.extract(raw)
            assert card['batch_id'] == record['batch'] and cards.completion(root, report, sha(report), card)
            options = dict(root=root, require_lifecycle=True, require_acceptance=True, expected_schema=rc.SCHEMA)
            rc.validate_report(raw, data, d5_instances=False, **options)
            try:
                rc.validate_report(raw, data, d5_instances=True, **options)
                stage = 'ok'
            except ValueError as exc:
                stage = str(exc)
                assert 'D5' in stage or 'clearance' in stage
            controls = data['research_controls']
            t = prices.validate_t1_delivery(data)
            pair.append(dict(generator=gen, name=data['meta']['name'], mode=data['price_map']['mode'],
                             p1=(data['price_map']['p1'] or {}).get('base'), t1=float(t) if t else None,
                             status={k: v['status'] for k, v in controls.items()},
                             refs={k: v['refs'] for k, v in controls.items()},
                             original_contract='ok', new_stage_check_only=stage,
                             report=str(report.relative_to(root)), report_hash=sha(report), map_hash=sha(pm)))
        x, y = pair
        changed = [s for s in ('entry', 'add', 'holding') if x['status'][s] != y['status'][s]]
        assert all(record[s] == (s in changed) for s in ('entry', 'add', 'holding'))
        for name in ('p1', 't1'):
            if x[name] and y[name]:
                assert abs(max(float(x[name]),float(y[name]))/min(float(x[name]),float(y[name])) - 1 - record[name]) < 1e-7
        both_small = (record.get('p1',1) <= .15 and record.get('t1',1) <= .20)
        groups[security] = dict(date=day, batch=record['batch'], pack_sha256=pack_hash,
                                different_scopes=changed, results=pair,
                                below_both_example_gaps=both_small if 'p1' in record and 't1' in record else None)
        rows.extend(pair)
    assert len(groups) == len(metrics['pairs']) == 25
    diffs = Counter(s for g in groups.values() for s in g['different_scopes'])
    flips = sum('entry' in g['different_scopes'] and
                any(r['status']['entry']=='eligible' for r in g['results']) for g in groups.values())
    below = [s for s,g in groups.items() if 'entry' in g['different_scopes'] and g['below_both_example_gaps']]
    return dict(scope='Read-only historical comparison, no repricing or reclassification',
                metrics_sha256=sha(source), n=len(groups), original_contract_pass=len(rows),
                hypothetical_d5=Counter(r['new_stage_check_only'] for r in rows),
                different=diffs, entry_eligibility_diff=flips, below_example_gaps=below, pairs=groups)


def cases():
    # Worked examples only. Do not use as a production eligibility engine.
    def at_least(k, *args):
        known = sum(a is True for a in args)
        return True if known >= k else (False if known + args.count(None) < k else None)

    def chase(fund, sector, pe, pb, no_near):
        return at_least(3, at_least(1,fund,sector), at_least(1,pe,pb),no_near)

    assert chase(True, None, True, False, True) is True
    assert chase(None, None, False, False, True) is False
    assert chase(None, False, True, False, True) is None
    assert at_least(2, True, None) is None
    assert at_least(2, True, True, False) is True
    assert at_least(2, False, True, None) is None
    assert at_least(2, False, True, False) is False
    # Fixed other assumptions. All prices and EPS are illustrative.
    def shortfall(low, high):
        return False if low*30 >= 3*40 else True if high*30 < 3*40 else None
    assert shortfall(3.3,3.3) is True and shortfall(4,4) is False and shortfall(3,5) is None
    assert Decimal('3.3') * 30 / 120 == Decimal('0.825')
    assert min(Decimal('0.1')*Decimal(x) for x in ('.8','.7')) == Decimal('.07')
    combinations = [dict(cpi_pct=cpi, pressure_eps=eps, r2=cpi>4,
                         r3=shortfall(eps,eps)) for cpi,eps in product([4,4.1],[3.3,4])]
    return dict(illustrations_only=True, fixed_positive_implicit_bp_and_zero_cut_expectation=combinations)


if __name__ == '__main__':
    result = review(Path(sys.argv[1]).resolve())
    result['boundaries'] = cases()
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
