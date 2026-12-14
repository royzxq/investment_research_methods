#!/usr/bin/env python3
"""Independent arithmetic and isolation checks for this research artifact only."""
from pathlib import Path
from datetime import date
import hashlib
import json
import math
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads((ROOT / path).read_text())


def near(a, b, label, tolerance=1e-7):
    assert math.isclose(float(a), float(b), rel_tol=tolerance, abs_tol=tolerance), (label, a, b)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_protected(filename):
    manifest = read(filename)
    changed = [p for p, expected in manifest.items() if not Path(p).is_file() or sha(Path(p)) != expected]
    assert not changed, changed
    return len(manifest)


def alibaba():
    inputs = read('09988/inputs.json')
    results = read('09988/results.json')
    m = inputs['model']
    for name, scenario in m['scenarios'].items():
        ev = 0.0
        for segment in scenario['segments']:
            rate = segment['discount_rate']
            for j, row in enumerate(segment['years'], 1):
                assert row['year'] == j
                ebit = row['revenue'] * row['ebit_margin']
                if ebit < 0:
                    assert row['tax_rate'] == 0
                flow = ebit * (1 - row['tax_rate']) + row['da'] - row['capex'] - row['delta_nwc']
                ev += flow / (1 + rate) ** j
            terminal = segment['terminal']
            growth, roic = terminal['growth'], terminal['roic']
            assert rate > growth and 0 <= growth < roic
            nopat = row['revenue'] * (1 + growth) * terminal['margin'] * (1 - terminal['tax_rate'])
            ev += nopat * (1 - growth / roic) / (rate - growth) / (1 + rate) ** len(segment['years'])
        bridge = sum(x['amount'] for x in scenario['equity_adjustments'])
        value = (ev + bridge) * 1e8 / m['shares'] * m['fx_to_quote']
        near(value, results['scenario_summary'][name]['v50_hkd'], ('09988', name))
        near(bridge, inputs['capital'][name]['bridge']['total'] * 10, ('09988 capital units', name))
    for name in ('codex', 'dsh'):
        frozen = read(f'09988/frozen/inputs/investment-09988-2026-11-09-price-map-{name}.json')
        assert results['old_controls_preserved'][name] == frozen['research_controls']
    assert results['production_eligible'] is False
    return 'independent FCFF, terminal reinvestment, CNY billion/100m bridge, FX, original controls'


def xiaomi():
    inputs = read('01810/inputs.json')
    results = read('01810/results.json')
    facts = {k: float(v) for k, v in inputs['facts'].items()}
    rent = (facts['h1_lease_cash'] - facts['h1_rou_da']) / facts['h1_revenue']
    offset = float(inputs['year_end_offset'])
    for name, config in inputs['scenario_config'].items():
        rate = float(config['wacc'])
        ev = float(config['stub_fcff']) / (1 + rate) ** offset
        for segment in config['segments']:
            for j, row in enumerate(segment['rows'], 1):
                revenue = float(row['revenue'])
                margin = float(row['reported_ebit_margin']) - (rent if segment['id'] != 'other' else 0)
                ebit = revenue * margin
                tax = float(row['tax_rate']) if ebit > 0 else 0
                flow = ebit * (1 - tax) + float(row['da']) - float(row['capex']) - float(row['delta_nwc'])
                ev += flow / (1 + rate) ** (j + offset)
            growth, roic = float(segment['terminal_growth']), float(segment['terminal_roic'])
            margin = float(segment['terminal_reported_ebit_margin']) - (rent if segment['id'] != 'other' else 0)
            assert rate > growth and 0 <= growth < roic
            terminal_nopat = revenue * (1 + growth) * margin * (1 - float(segment['terminal_tax_rate']))
            ev += terminal_nopat * (1 - growth / roic) / (rate - growth) / (1 + rate) ** (len(segment['rows']) + offset)
        output = results['new_scenarios'][name]
        near(ev, output['ev'], ('01810 EV', name))
        bridge = sum(float(x) for x in output['capital_bridge']['components'].values())
        near(bridge, output['capital_bridge']['total'], ('01810 bridge', name))
        near((ev + bridge) * 1e8 / float(inputs['shares']) / float(inputs['cny_per_hkd']), output['v50'], ('01810 per share', name))
        assert 'lease_liabilities' not in output['capital_bridge']['components']
        assert 'loan_receivables_net' not in output['capital_bridge']['components']
        assert float(output['p1_operating_hurdle_before_independent_tail']) < float(output['v50'])
    near(sum(facts[k] for k in ['ordinary_equity_investments', 'preferred_investments', 'fund_investments', 'equity_method_assets', 'treasury_investments', 'short_fvtpl', 'long_amortized']), facts['gross_excluded_portfolio_dsh'], 'all-asset/LP pairing perimeter')
    return 'independent cash-rent FCFF, calendar timing, terminal reinvestment, capital arithmetic and per-share units'


def chifeng():
    inputs = read('600988/inputs.json')
    results = read('600988/results.json')
    for name, output in results['scenarios'].items():
        total_pv = 0.0
        for year in output['years']:
            period = (date(year['year'], 12, 31) - date.fromisoformat(inputs['valuation_date'])).days / 365.25
            rate = output['parameters']['wacc']
            flow = sum(x['parent_fcff'] for x in year['detail']) + year['other_fcff']
            total_pv += flow / (1 + rate) ** period
        near(total_pv, output['operating_equity_pv'], ('600988 annual PV', name))
        assert output['terminal_value'] == 0
        for mine in output['mines']:
            total = sum(x['tonnes'] for x in mine['cashflows'])
            near(total, mine['total_produced_t'], ('600988 output', name, mine['name']))
            assert total <= mine['opening_recoverable_t'] + mine['incremental_conversion_t'] + 1e-7
            for row in mine['cashflows']:
                assert row['income_tax'] >= 0
                assert row['cash_revenue'] >= 0
        for side, bridge in output['financial_bridge'].items():
            near((total_pv + bridge['total']) / inputs['shares_100m'], output['v50_conditional'][side], ('600988 per share', name, side))
    for path, rows in results['attribution'].items():
        near(rows[0]['p1'] + sum(x.get('delta_p1', 0) for x in rows[1:]), rows[-1]['p1'], ('600988 attribution', path))
    assert results['adoptable_single_price'] is None
    return 'independent dated PV, finite physical inventory, equity denominator, closed attribution; not full-company valuation certification'


def main():
    tests = {name: test() for name, test in [('09988', alibaba), ('01810', xiaomi), ('600988', chifeng)]}
    for code in ['09988', '01810', '600988']:
        before = sha(ROOT / code / 'results.json')
        completed = subprocess.run([sys.executable, str(ROOT / code / 'replay.py')], capture_output=True, text=True)
        assert completed.returncode == 0, (code, completed.stderr[-3000:])
        assert before == sha(ROOT / code / 'results.json'), ('non-deterministic replay', code)
    protected = verify_protected('production_before.json')
    previous = verify_protected('previous_study_manifest.json')
    r2 = verify_protected('r2_protected_manifest.json')
    # Each company directory remains the immutable R2 arithmetic/evidence layer.
    baseline_count = 0
    for path, expected in read('r2_protected_manifest.json').items():
        rel = path.split('/2026-11-15-r2/', 1)[1]
        if rel.split('/')[0] in {'09988', '01810', '600988'}:
            assert sha(ROOT / rel) == expected, ('baseline changed', rel)
            baseline_count += 1
    for code in ['alibaba', 'xiaomi']:
        result_file = ROOT / 'review' / code / 'recalc.json'
        before = sha(result_file)
        result = subprocess.run([sys.executable, str(result_file.with_suffix('.py'))], capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
        assert sha(result_file) == before, ('review replay changed', code)
    import review_adjustments
    assert read('comparison.json') == review_adjustments.build()
    assert all(row['adopted_v50'] is None and row['adopted_p1'] is None for row in read('comparison.json')['stocks'].values())
    for file in read('method_manifest.json')['files']:
        assert sha(ROOT / file['copy']) == file['sha256']
    for file in read('historical_reference/manifest.json')['files']:
        assert sha(ROOT / 'historical_reference' / file['path']) == file['sha256']
    result = {'status': 'passed', 'independent_arithmetic': tests, 'all_three_replays_byte_identical': True, 'review_replays_and_overlay_reproducible': True, 'protected_original_files_unchanged': protected, 'previous_study_files_unchanged': previous, 'r2_archive_files_unchanged': r2, 'r2_company_files_preserved_in_r3': baseline_count, 'historical_and_method_hashes_verified': True, 'economic_limitation': 'Arithmetic and isolation checks do not prove forecast accuracy, investment-asset realizability, future margins or geological conversion. No quote or control update.'}
    (ROOT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
