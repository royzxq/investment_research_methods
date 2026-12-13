"""Replay the 2026-11-19 Hengrui baseline and the pipeline materiality sensitivities."""
import hashlib
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
RUN = ROOT / 'output/runs/investment/2026-11-19/13123950dbaa4c07996c022b8b493bb0'
EXECUTION = RUN / 'execution/SH-600276/codex'
METHODS = ROOT / 'research/investment/weekly/2026-11-21/evidence/investment-2026-11-21-handoff-methods'
D = Decimal
SHARE_UNIT = D('100000000')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked(path, expected):
    if digest(path) != expected:
        raise ValueError(f'Frozen source changed: {path}')
    return path


def read(path):
    return json.loads(path.read_text(), parse_float=D)


def price(value):
    return value.quantize(D('0.01'), rounding=ROUND_HALF_UP)


def run():
    request_path = RUN / 'request.json'
    accepted = read(EXECUTION / 'accepted.json')
    checked(request_path, accepted['request_sha256'])
    request = read(request_path)
    task = next(item for item in request['tasks'] if item['task_id'] == 'SH-600276')
    pack = checked(RUN / task['data_pack']['path'], task['data_pack']['sha256'])
    result = next(item for item in accepted['results'] if item['task_id'] == 'SH-600276' and item['generator'] == 'codex')
    if result['status'] != 'completed':
        raise ValueError('The old result was incomplete')
    report = checked(ROOT / result['report']['path'], result['report']['sha256'])
    quotes = checked(ROOT / result['price_map']['path'], result['price_map']['sha256'])
    facts_path = EXECUTION / 'agent/shared-evidence/bundle.json'
    checked(facts_path, '608be971dccca68051a3d7fb87bd2dfcbe63efd1fc5e03ac4bbf5aded9bd9386')
    facts = read(facts_path)
    assert facts['input_pack_sha256'] == digest(pack)
    for source in facts['sources']:
        assert source['published_at'] < request['valuation_date']
        for part in ('original', 'text'):
            entry = source[part]
            checked(facts_path.parent / entry['path'], entry['sha256'])
    audit_block = report.read_text().split('<!-- research-audit:start -->')[1].split('```')[1]
    audit = json.loads(audit_block.removeprefix('json'), parse_float=D)
    model = audit['valuation']
    shares = D(model['shares']) / SHARE_UNIT
    discount = D('1')
    for entry in audit['discounts'].values():
        discount *= 1 - entry['value']
    old_map = read(quotes)['price_map']
    replay = {}
    for name, s in model['scenarios'].items():
        profit = s['revenue'] * s['net_margin'] + sum(x['amount'] for x in s['adjustments'])
        equity = profit * s['pe'] + sum(x['amount'] for x in s['equity_adjustments'])
        assert profit == s['profit'] and equity == s['equity_value']
        v50 = equity / shares
        assert price(v50) == old_map['v50'][name] and price(v50 * discount) == old_map['p1'][name]
        replay[name] = dict(equity_cny_100m=equity, v50=price(v50), p1=price(v50*discount))

    base = model['scenarios']['base']
    fx, ke = D('6.7118'), D('0.085')  # Prior report's FX and FCFE cross-check.
    market = D('46.90') * shares
    # An illustration of conditional cash flows. Years are measured from valuation.
    # Approved case earns ten years of royalties. Delay keeps the end year fixed.
    finite_royalties = {}
    for start in (4, 6):
        pv = sum((1 + ke) ** -y for y in range(start, 14))
        finite_royalties[f'years_{start}_to_13'] = {
            str(rate): price(D('10') * fx * rate * D('0.85') * pv / shares)
            for rate in [D('0.05'), D('0.10')]}
    # China's 2025 metabolic/cardiovascular segment revenue. Using its entire
    # scale as one candidate's additional recurring sales is a stress test only.
    domestic_sales = D('24.3639221539')
    domestic_delta = domestic_sales * base['net_margin'] * base['pe'] / shares
    pv_ten_years = sum((1 + ke) ** -y for y in range(4, 14))
    combined = {str(rate): price(domestic_delta + D('50') * fx * rate * D('0.85') * pv_ten_years / shares)
                for rate in (D('0.05'), D('0.10'))}
    supplement = checked(METHODS / 'drug_pipeline_supplement.md',
                         'b46e798612996a92b5be8665681ecd49c5595df32846131d62fa8e21cb63eb0d')
    return dict(
        valuation_date=request['valuation_date'], evidence_cutoff='2026-11-19T04:31+08:00',
        market_date='2026-11-18', run_date='2026-11-21', route=task['data_pack_meta']['research_route']['strategy'],
        old_accepted_sha256=digest(EXECUTION / 'accepted.json'), old_request_sha256=digest(request_path),
        pack_sha256=digest(pack), facts_sha256=digest(facts_path), archived_sources_checked=len(facts['sources']),
        old_report_sha256=digest(report), old_quotes_sha256=digest(quotes),
        old_frameworks={k:v['sha256'] for k,v in read(RUN/'framework-snapshot/manifest.json')['frameworks'].items()},
        dated_supplement_sha256=digest(supplement),
        researcher_gate=dict(status='not_activated', basis='material_value_spread_not_established', separate_pipeline_value=None),
        replay=replay, p1_factor=discount, t1=old_map['t1'], share_count=model['shares'],
        price_gap_equity_cny_100m=price(market-base['equity_value']),
        annual_profit_equivalent_cny_100m=price((market-base['equity_value'])/base['pe']),
        v50_per_cny_100m_recurring_attributable_profit=price(base['pe']/shares),
        normalized_licensing_delta_5_cny_100m=price(5*base['net_margin']*base['pe']/shares),
        novo_undiscounted_pretax_per_share={str(n):price(n*fx/shares) for n in (3,23,26)},
        kailera_group_undiscounted_pretax_per_share={str(n):price(n*fx/shares) for n in (2,57)},
        royalty_only_conditional_delta_per_share_per_usd_1bn_annual_sales=finite_royalties,
        joint_scale_test=dict(domestic_incremental_annual_sales_cny_100m=domestic_sales,
                              overseas_annual_net_sales_usd_100m=50,
                              domestic_delta_per_share=price(domestic_delta),
                              combined_delta_per_share_by_royalty_rate=combined),
        research_controls={k:v['status'] for k,v in read(quotes)['research_controls'].items()})


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, ensure_ascii=False, default=str))
