"""12/13 定向复核。需本地正式公司档案与冻结批次。只读，结果写 stdout。"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
from investment_event_window import evaluate
from investment_review_reconcile import collect as reconcile
from investment_weekly_feedback import collect, cutoff
from research_consistency import extract_audit
from research_valuation import evaluate_dcf

PREFIX = 'investment-2026-12-13-'
END = '2026-12-13T19:45:00+08:00'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def compare(groups, paired=False):
    out = []
    for group in groups:
        rows = [r for r in group if not paired or r['generator'] in ('codex', 'dsh') and r['baseline']]
        if len(rows) < 2:
            continue
        scopes, flips = [], []
        for scope in ('entry', 'add', 'holding'):
            values = {r['controls'][scope]['status'] for r in rows}
            if len(values) > 1:
                scopes.append(scope)
                if scope != 'holding' and 'eligible' in values:
                    flips.append(scope)
        out.append(dict(security=rows[0]['security'], different=scopes, eligibility=flips))
    return dict(n=len(out), any_difference=sum(bool(row['different']) for row in out),
                different={s: sum(s in r['different'] for r in out) for s in ('entry', 'add', 'holding')},
                eligibility={s: [r['security'] for r in out if s in r['eligibility']] for s in ('entry', 'add')},
                groups=out)


def replay(model, shock):
    # 单位为人民币亿元。替换收入增速，按基准各年实际现金税/EBIT及原增量营运资本假设联动。
    base = model['scenarios']['base']
    seg = base['segments'][0]
    previous = new_previous = 837.0
    bridge = sum(a['amount'] for a in base['equity_adjustments'])
    years, pv = [], 0.0
    for i, row in enumerate(seg['years'], 1):
        old = row['revenue']
        new = new_previous * (old / previous + shock[i-1])
        delta_wc = row['delta_nwc'] + .25 * ((new - new_previous) - (old - previous))
        cash_tax = row['cash_tax'] * new / old
        fcff = new * row['ebit_margin'] - cash_tax + row['da'] - row['capex'] - delta_wc
        pv += fcff / (1 + seg['discount_rate']) ** (i + model['year_end_offset'])
        years.append([2026+i, round(new, 4), round(fcff, 4)])
        previous, new_previous = old, new
    tv = seg['terminal']
    capital = tv['invested_capital'] + .25 * (new_previous - previous)
    nopat = new_previous * (1 + tv['growth']) * tv['margin'] * (1 - tv['tax_rate'])
    terminal = (nopat - capital * tv['growth']) / (seg['discount_rate'] - tv['growth'])
    terminal_pv = terminal / (1 + seg['discount_rate']) ** (len(years) + model['year_end_offset'])
    equity = pv + terminal_pv + bridge
    return dict(year_revenue_fcff=years, terminal_capital=round(capital, 5),
                explicit_pv=round(pv, 5), terminal_pv=round(terminal_pv, 5),
                equity=round(equity, 5), cny_per_share=round(equity * 1e8 / model['shares'], 6))


def main():
    ref = HERE / (PREFIX + 'weekly-feedback-r2.json')
    old = read(ref)
    first, last = cutoff(old['after_exclusive']), cutoff(old['through_inclusive'])
    data = collect(ROOT, first, last)
    after = collect(ROOT, last, cutoff(END))
    assert data['groups'] == old['groups']
    assert [{k: r[k] for k in old['deliveries'][0]} for r in data['deliveries']] == old['deliveries']
    all_rows = data['deliveries']
    key = lambda t: tuple(t[k] for k in ['batch_id', 'security', 'pack_sha256', 'method_file_sha256'])
    groups = [[r for r in all_rows if key(g) == key(r)] for g in data['groups']]
    assert all(len({r['strategy'] for r in group}) == 1 for group in groups)
    slices = {}
    for track in ('non_dividend', 'dividend'):
        sample = [group for group in groups if group[0]['strategy'] == track]
        slices[track] = dict(all=compare(sample), codex_dsh_both_with_baseline=compare(sample, True))
    batches = {}
    for r in all_rows:
        run = next(p for p in Path(r['receipt']).parents if p.name == r['batch_id'])
        frozen = ROOT / run / 'framework-snapshot' / 'investment_framework.md'
        batches[r['batch_id']] = dict(created=read(ROOT / run / 'request.json')['created_at'],
                                      method=frozen.read_text().splitlines()[1], sha256=digest(frozen))
    rows = {(r['security'], r['generator']): r for r in all_rows}
    assert len(rows) == len(all_rows) == 77 and len(groups) == 29
    handoff = HERE.parent / (PREFIX + 'handoff-r2.json')
    inventory = HERE / (PREFIX + 'review-inventory-r2.json')
    check = reconcile(ROOT, cutoff(END), handoff)
    prior = {r['report']['sha256']: r['security'] for r in read(inventory)['verified_pairs']}
    current = {r['report']['sha256']: r['security'] for r in check['deliveries']}
    assert current.items() <= prior.items()
    no_longer_in_scope = Counter(prior[h] for h in prior.keys() - current.keys())
    assert no_longer_in_scope == {'HK-00700': 5, 'HK-09988': 2, 'HK-01810': 2}
    smic = rows['SH-688981', 'dsh']
    model = extract_audit((ROOT / smic['report']['path']).read_text())['valuation']
    source_dir = (ROOT / rows['SH-688981','codex']['receipt']).parent / 'agent/shared-evidence'
    month = next(s for s in read(source_dir / 'bundle.json')['sources'] if s['id'] == 'HM')
    assert digest(source_dir / month['original']['path']) == month['original']['sha256']
    assert 6014700894 + 2547775982 + 8165060 + 174433 + 9409551 == model['shares']
    values = evaluate_dcf(model, input_bridges=True)['values']
    model = json.loads(json.dumps(model, default=float))
    scenarios = dict(base=replay(model, [0]*7), growth_2027_only_minus_4pp=replay(model, [-.04]+[0]*6),
                     growth_2027_to_2033_minus_2pp=replay(model, [-.02]*7))
    assert abs(scenarios['base']['cny_per_share'] - float(values['base'])) < 1e-6
    for item in scenarios.values():
        item['fixed_discount_check'] = round(item['cny_per_share'] * 0.706906, 2)
    assert scenarios['base']['fixed_discount_check'] == smic['valuation']['p1']['base']
    xm = rows['HK-01810', 'dsh']['reverse_check']
    assert abs(xm['price_check'] - xm['market_price']) < 1e-8
    windows = []
    for company, time, event, planned in [
        ('SH-688356', None, 'Board', '2026-12-08T10:30:00-05:00'),
        ('SH-688356', None, 'FOMC', '2026-12-09T14:00:00-05:00'),
        ('HK-01952', None, 'FOMC', '2026-12-09T14:00:00-05:00'),
        ('SH-600036', END, 'NBS-housing', '2026-12-15T09:30:00+08:00'),
        ('HK-01810', old['through_inclusive'], 'NBS-retail', '2026-12-15T10:00:00+08:00'),
        ('HK-01810', '2026-12-13T10:00:00+08:00', 'NBS-retail', '2026-12-15T10:00:00+08:00'),
        ('HK-01810', END, 'NBS-retail', '2026-12-15T10:00:00+08:00')]:
        time = time or batches[rows[company,'codex']['batch_id']]['created']
        # 只测时钟，暴露和预案均留未决。
        result = evaluate(company=company, event_id=event, as_of=time, scheduled_at=planned)
        windows.append({k: result[k] for k in ('company','event_id','as_of','scheduled_at','phase','remaining_seconds')})
    assert [r['phase'] for r in windows] == ['in_window','outside_window','in_window',
                                            'in_window','outside_window','in_window','in_window']
    evidence = [ref, HERE / 'market.json', handoff, inventory,
                HERE.parent / (PREFIX + 'market-research.md'), HERE.parent / (PREFIX + 'change-decision-r2.md'),
                ROOT / 'projects/meta_investment_analysis/INSTRUCTIONS.md',
                ROOT / 'projects/investment_change_analysis/INSTRUCTIONS.md',
                ROOT / '.agents/skills/investment-weekly-review/SKILL.md',
                *[ROOT / 'scripts' / (name + '.py') for name in
                  ('investment_event_window', 'investment_review_reconcile', 'investment_weekly_feedback',
                   'investment_valuation_reconcile', 'research_valuation')]]
    return dict(diagnostic_only=True, generator='codex', as_of=END,
                inputs={str(p.relative_to(ROOT)): digest(p) for p in evidence},
                reports=len(all_rows), groups=len(groups), batches=batches, by_strategy=slices,
                pending_recheck=check['summary'], removed_from_pending_scope=dict(sorted(no_longer_in_scope.items())),
                pending_findings=[{k: row[k] for k in ('position','company','trigger_id','trigger_date','finding')}
                                  for row in check['issues']],
                verified_against_r2=True, later_formal_reports=after['new_reports'], later_gaps=after['gaps'],
                no_baseline=Counter(r['generator'] for r in all_rows if not r['baseline']),
                reverse=Counter(r['reverse_check']['status'] for r in all_rows),
                xiaomi_formal_1209=xm, timing_only=windows, smic_scenarios=scenarios,
                smic_monthly_sha256=month['original']['sha256'], smic_input=model['scenarios']['base'],
                smic_offset=model['year_end_offset'], smic_shares=model['shares'])


if __name__ == '__main__':
    print(json.dumps(main(), ensure_ascii=False, indent=2, allow_nan=False, default=float))
