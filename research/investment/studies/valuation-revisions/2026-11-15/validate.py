"""Verify isolated replay, original-byte preservation and attribution identities."""
from pathlib import Path
from decimal import Decimal as D
import hashlib
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(name):
    return json.loads((HERE/name).read_text())


def main():
    logs = []
    artifacts = ['screening.json', 'screening.md', 'screening_sources.json', '09988/results.json',
                 '01810/results.json', '600988/results.json', '600988/conditional_capital_table.csv',
                 'comparison.json', 'comparison.md']
    before = {name: sha(HERE/name) for name in artifacts}
    for script in ['screen.py', '09988/replay.py', '01810/replay.py', '600988/replay.py', 'build_comparison.py']:
        run = subprocess.run([sys.executable, str(HERE/script)], cwd='/private/tmp', capture_output=True, text=True)
        if run.returncode:
            raise RuntimeError(f'{script}: {run.stderr}\n{run.stdout}')
        logs.append({'script': script, 'exit_code': run.returncode})
    after = {name: sha(HERE/name) for name in artifacts}
    assert before == after, 'Analytical replay changed outputs unexpectedly'
    frozen_count = 0
    for code, name, key, local_key, original_key in [
        ('09988', 'inputs/manifest.json', 'files', 'path', 'original_path'),
        ('01810', 'inputs.json', 'manifest', 'file', 'source_path'),
        ('600988', 'manifest.json', 'files', 'frozen_relative_path', 'original_path')]:
        for row in load(f'{code}/{name}')[key]:
            assert sha(HERE/code/row[local_key]) == row['sha256']
            assert sha(Path(row[original_key])) == row['sha256']
            frozen_count += 1
    protected = load('production_before.json')
    changed = [name for name, digest in protected.items() if not Path(name).is_file() or sha(Path(name)) != digest]
    assert not changed, f'Protected sources changed: {changed}'
    screen = load('screening.json')
    assert screen['summary']['report_count'] == 118 and screen['summary']['stock_count'] == 60
    assert screen['summary']['errors'] == []
    for name, digest in load('screening_sources.json').items():
        assert sha(Path(name)) == digest
    extra = load('supplemental_screening.json')
    for name, digest in extra['source_hashes'].items():
        assert sha(Path(name)) == digest
    assert extra['numerical_prices_unchanged']
    comp = load('comparison.json')
    assert len(comp['rows']) == 6 and not comp['production_eligible']
    for row in comp['rows']:
        assert row['adopted_new_p1'] is None and row['adopted_new_v50'] is None
        total = sum(D(x['p1_reduction']) for x in row['original_discount_waterfall'])
        assert abs(D(row['original_v50_base_unrounded'])-total-D(row['original_p1_base_unrounded'])) < D('1e-9')
    mi = next(x for x in comp['rows'] if x['code'] == '01810' and x['generator'] == 'dsh')
    r = mi['withdraw_unsupported_terminal_reason_conditional']
    assert abs(D(r['p1'])-D('14.847793170003821')) < D('1e-12')
    assert D(mi['known_numeric_replay']['delta_p1']) < 0 and D(r['total_delta']) > 0
    gold = load('600988/results.json')
    assert gold['adoptable_p1'] == {'codex': None, 'dsh': None}
    for model in ['codex', 'dsh']:
        points = sorted((x['q_cny_100m'], x['models'][model]['base']['p1_unrounded']) for x in gold['conditional_capital_cases'])
        assert all(a[1] < b[1] for a, b in zip(points, points[1:])), 'Capital diagnostic must be monotone'
    d = gold['cross_model_decomposition']
    assert abs(d['p1_cash_delta']+d['p1_operating_delta']+d['p1_discount_delta']-d['p1_total_delta']) < 1e-10
    validation = {
        'status': 'passed_for_isolated_arithmetic_and_source_preservation',
        'valuation_assumptions_validated_as_fair_value': False,
        'execution_date': '2026-11-15', 'interpreter': sys.executable,
        'offline_runs_from_unrelated_cwd': logs, 'replayed_artifacts_byte_stable': after,
        'target_frozen_and_original_files_verified': frozen_count,
        'baseline_reports_validated_under_original_contract': 118,
        'supplemental_isolated_report_validated': 1,
        'latest_source_report_and_map_hashes_verified': 236,
        'protected_original_files_unchanged': len(protected), 'changed_protected_files': changed,
        'numeric_checks': ['six original five-discount waterfalls reconcile', 'Xiaomi cash and terminal corrections sequentially reconcile with interactions', 'Chifeng shared-capital scenarios monotone and cross-model attribution reconciles'],
        'independent_source_review': ['Alibaba original June PDF8,15,18,24-26', 'Xiaomi interim PDF27,51,83,112 and original DSH terminal reason', 'Chifeng completion PDF2-3, proceeds-use PDF4, interim PDF142'],
        'production_action': 'none: no quote publication, no source report replacement, no gate reset, no latest/framework change',
        'remaining_limit': 'No unique new fair value selected; conditional scenarios do not resolve unknown capital ownership, reinvestment or independent risk calibration.'}
    (HERE/'validation.json').write_text(json.dumps(validation, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({k: validation[k] for k in ['status', 'target_frozen_and_original_files_verified', 'protected_original_files_unchanged', 'changed_protected_files']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
