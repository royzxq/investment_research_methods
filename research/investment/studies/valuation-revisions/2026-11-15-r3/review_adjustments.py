#!/usr/bin/env python3
"""R3 review overlay on immutable R2 study inputs. Only comparison.json is written.

No market refresh, production import, quote writer, or automatic adoption path.
Currency units are explicit: Alibaba bridge in CNY billion; Xiaomi in CNY100m.
"""
from pathlib import Path
import copy
import json
import math

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text())


def incremental_tax(cloud_ebit, labs_ebit, rate):
    """Conditional stand-alone taxable profits; no presumed loss sharing/refund."""
    if not 0 <= rate <= 1:
        raise ValueError('invalid cash tax rate')
    return (max(cloud_ebit, 0) + max(labs_ebit, 0) - max(cloud_ebit + labs_ebit, 0)) * rate


def tax_bridge(inputs, key):
    ai = inputs['model']['scenarios'][key]['segments'][1]
    annual = []
    for part, year in zip(inputs['ai_decomposition_cny_billion'][key], ai['years']):
        # Original model uses 25% on positive combined EBIT, zero on a loss.
        rate = ai['terminal']['tax_rate']
        assert rate == .25
        expected = max(part['cloud_ebit'] + part['labs_ebit'], 0) * rate
        original = year['revenue'] * year['ebit_margin'] * year['tax_rate'] / 10
        assert math.isclose(expected, original, abs_tol=1e-8)
        amount = incremental_tax(part['cloud_ebit'], part['labs_ebit'], rate)
        pv = amount / (1 + ai['discount_rate']) ** part['year']
        annual.append({'year': part['year'], 'additional_tax_cny_bn': amount, 'pv_cny_bn': pv})
    last = inputs['ai_decomposition_cny_billion'][key][-1]
    terminal_increment = 0 if last['cloud_ebit'] >= 0 and last['labs_ebit'] >= 0 else None
    return {'annual': annual, 'pv_cny_bn': sum(x['pv_cny_bn'] for x in annual),
            'terminal_increment': terminal_increment,
            'condition': '25% retained as R2 assumption; no automatic cross-entity loss offset or carryforward. Base/high assume both units remain profitable after explicit years. Low ends with Labs loss and lacks terminal unit split: full revised low price is unresolved. Entity tax map remains unknown; this is not a finding of actual taxes due.'}


def alibaba_value(inputs, row, key='base'):
    if tax_bridge(inputs, key)['terminal_increment'] is None:
        raise ValueError('terminal loss tax treatment remains unresolved')
    ev = 0.0
    for segment in row['segments']:
        rate = segment['discount_rate']
        for y in segment['years']:
            flow = (y['revenue'] * y['ebit_margin'] * (1 - y['tax_rate']) + y['da'] - y['capex'] - y['delta_nwc']) / 10
            ev += flow / (1 + rate) ** y['year']
        t = segment['terminal']
        nopat = y['revenue'] / 10 * (1 + t['growth']) * t['margin'] * (1 - t['tax_rate'])
        ev += nopat * (1 - t['growth'] / t['roic']) / (rate - t['growth']) / (1 + rate) ** len(segment['years'])
    factor = 1e9 / inputs['model']['shares'] * inputs['model']['fx_to_quote']
    capital = sum(x['amount'] / 10 for x in row['equity_adjustments'])
    return (ev + capital - tax_bridge(inputs, key)['pv_cny_bn']) * factor


def terminal_asset_case(inputs, short_share, short_life, long_life):
    row = copy.deepcopy(inputs['model']['scenarios']['base'])
    segment = row['segments'][1]
    terminal = segment['terminal']
    growth = terminal['growth']
    revenue = segment['years'][-1]['revenue'] / 10 * (1 + growth)
    ebit = revenue * terminal['margin']
    fixed_ic = ebit * (1 - terminal['tax_rate']) / terminal['roic']
    # A review assumption, not disclosed terminal depreciation or actual asset mix.
    fixed_ebitda = ebit + segment['years'][-1]['da'] / 10 * (1 + growth)
    ppe_begin = 850
    def vintage(life):
        return sum((1 - age / life) / (1 + growth) ** age for age in range(life))
    multiplier = short_share * vintage(short_life) + (1 - short_share) * vintage(long_life)
    capex = ppe_begin * (1 + growth) / multiplier
    da = capex - ppe_begin * growth
    ebit = fixed_ebitda - da
    nopat = ebit * (1 - terminal['tax_rate'])
    terminal['margin'] = ebit / revenue
    terminal['roic'] = nopat / fixed_ic
    return {'short_asset_share': short_share, 'short_life_years': short_life, 'long_life_years': long_life,
            'capex_cny_bn': capex, 'da_cny_bn': da, 'ebit_cny_bn': ebit,
            'nopat_cny_bn': nopat, 'margin': terminal['margin'], 'roic': terminal['roic'],
            'fixed_ebitda_cny_bn': fixed_ebitda, 'fixed_invested_capital_cny_bn': fixed_ic,
            'conditional_v50': alibaba_value(inputs, row),
            'classification': 'Illustration only; not a company-disclosed asset mix or a neutral scenario. Maintenance is reflected through economic depreciation and matched replacement capex, not deducted twice.'}


def alibaba(inputs):
    old = read('09988/results.json')
    scenarios = {}
    for key, row in inputs['model']['scenarios'].items():
        tax = tax_bridge(inputs, key)
        value = alibaba_value(inputs, row, key) if tax['terminal_increment'] is not None else None
        scenarios[key] = {'conditional_v50': value, 'conditional_p1_at_25pct': value * .75 if value is not None else None,
                          'tax_pv_cny_bn': tax['pv_cny_bn'], 'terminal_increment': tax['terminal_increment']}
    base = scenarios['base']['conditional_v50']
    cases = []
    for margin in [.16, .17, .18, .20]:
        row = copy.deepcopy(inputs['model']['scenarios']['base'])
        commerce = row['segments'][0]
        net = margin - 3.376 / 823.448
        for y in commerce['years']:
            y['ebit_margin'] = net
        commerce['terminal']['margin'] = net
        value = alibaba_value(inputs, row)
        cases.append({'pre_hq_margin': margin, 'post_hq_margin': net,
                      'conditional_v50': value, 'conditional_p1_at_25pct': value * .75})
    return {'valuation_date': inputs['valuation_date'], 'batch': inputs['batch_id'], 'currency': 'HKD',
            'frozen_original_v50': old['original_v50'], 'frozen_original_p1': old['original_p1'],
            'r2_v50': old['new_research_v50'], 'r2_p1': old['new_research_p1'],
            'conditional_v50': base, 'conditional_p1_at_legacy_25pct': base * .75,
            'adopted_v50': None, 'adopted_p1': None,
            'adoption_status': 'R2 neutral-point adoption withdrawn. Conditional favorable execution path, with tax sharing no longer presumed; not evidence of a proven accurate price.',
            'tax_bridge': tax_bridge(inputs, 'base'), 'scenarios': scenarios,
            'commerce_margin_cases': cases,
            'terminal_asset_cases': [terminal_asset_case(inputs, *params) for params in [(.6, 5, 20), (.7, 5, 20), (.8, 4, 20), (.8, 3, 20)]],
            'legacy_dbase_for_comparison_only': .25,
            'terminal_share_of_r2_ev': old['scenario_summary']['base']['terminal_share_of_ev'],
            'ordinary_equity_pe_crosscheck': old['pe_crosscheck'],
            'unresolved': ['commerce sustainable margin and competitive spending', 'Labs loss closure and separate entity tax treatment', 'cloud asset mix, replacement lives and terminal margins', 'cash roll, current unpaid capital/investment claims, financial asset realization and NCI fair value'],
            'not_applied': ['No arbitrary new margin base', 'No mechanical maintenance charge on already economically depreciated EBIT', 'No blanket subtraction of historical payables that may already be settled in cash roll']}


def finance_option_intrinsic(equity_cny_100m, already_booked=0):
    """Historical subsidiary option, immediate exercise ONLY, excluding time value.

    42.07m options / 100m existing subsidiary shares; strike RMB3.8325.
    Subsidiary capital/preferences and any same-claim book reserve need reconciliation.
    """
    if equity_cny_100m is None:
        return None
    if equity_cny_100m < 0 or already_booked < 0:
        raise ValueError('negative option input')
    intrinsic = .4207 / 1.4207 * max(equity_cny_100m - 3.8325, 0)
    return max(intrinsic - already_booked, 0)


def xiaomi():
    inputs, old = read('01810/inputs.json'), read('01810/results.json')
    selected = old['selected_input_recommendation']
    factor = 1e8 / float(inputs['shares']) / float(inputs['cny_per_hkd'])
    value = float(selected['v50_base'])
    p1 = float(selected['conditional_p1_after_identified_india_full_loss_reserve'])
    examples = []
    for equity in [50, 100, 200]:
        claim = finance_option_intrinsic(equity)
        examples.append({'assumed_finance_equity_cny_100m': equity, 'option_intrinsic_cny_100m': claim,
                         'value_decrement_hkd': claim * factor,
                         'conditional_v50_after_only_this_claim': value - claim * factor,
                         'r2_hurdle_p1_diagnostic_after_only_this_claim': p1 - claim * factor})
    return {'valuation_date': inputs['valuation_date'], 'batch': inputs['batch'], 'currency': 'HKD',
            'frozen_original': {k: v['base'] for k, v in old['original_replay'].items()},
            'conditional_v50_before_unresolved_claims': value,
            'r2_p1_diagnostic_not_adopted': p1, 'adopted_v50': None, 'adopted_p1': None,
            'adoption_status': 'Withdraw R2 recommendation. Capital ownership not closed; hurdle alone does not clear residual discounts.',
            'capital_bridge_before_unresolved_claims_cny_100m': float(old['new_scenarios']['base']['capital_bridge']['total']),
            'unresolved_finance_option_claim_cny_100m': None,
            'option_intrinsic_formula': '0.4207/1.4207 * max(E - 3.8325, 0); E in CNY100m; assumes whole subsidiary common equity belongs to parent before exercise and no other competing instruments. Reconcile parent ownership, other awards and same-claim reserve before adoption. Option time value through2038 omitted.',
            'option_examples': examples,
            'example_warning': '50/100/200 are free parameters, not estimated finance equity values, probabilities, or a valuation interval. Parent denominator unchanged. Do not substitute loan principal for equity.',
            'per_100m_cny_net_capital_claim_value_decrement_hkd': factor,
            'residual_discounts': {'d_base': None, 'r_chip': None, 'r_v5': None, 'r_gov': None, 'r_terminal': None},
            'r2_hurdle_and_india_diagnostics': {'d_base_equivalent': float(selected['d_base_return_hurdle']), 'india_net_full_loss_reserve_cny_100m': float(old['identified_india_tail']['additional_one_case_full_loss_reserve']), 'r_gov_equivalent': float(selected['r_gov_identified_reserve_equivalent'])},
            'old_discount_counterfactuals_not_recommendations': {'codex': float(selected['old_codex_all_discounts_on_new_v50']), 'dsh': float(selected['old_dsh_all_discounts_on_new_v50'])},
            'residual_risk_mapping': {
                'r_chip': 'Future incremental awards/issuance and cancellation lag are not cleared by retaining ordinary SBC; historical vested subsidiary option is an additional distinct claim.',
                'r_v5': 'Joint liquidity conversion, deposit maturity, buybacks and capex beyond reserves are not cleared by a zero net H2 cash-roll assumption.',
                'r_terminal': 'Product, overseas and IoT operating-perimeter uncertainty needs explicit path/probability treatment; merely listing low/high paths does not clear it.',
                'r_gov': 'One Indian tax-case full-loss stress is neither a complete legal inventory nor expected loss; restricted-deposit overlap is conditional.',
                'd_base': '12% operating return hurdle vs 9.5% WACC is not evidence that remaining model estimation error is fully covered.'},
            'capital_findings': {
                'investment_perimeter': 'Do not discard all investments: recognized FV already embeds asset-specific discounts. LP claims must be paired; no blanket second haircut without residual evidence.',
                'deposits_payable': '79.13044 CNY100m is generic deposits payable, not proved bank-client regulatory ringfence. Keep 300 reserve conditional, do not release guessed80 automatically.',
                'withholding_tax': 'Interim note11(g): no DTL for undistributed PRC profit because distribution not planned. Existing net DTL proxy does not certify all distribution-tax exposure; location/basis/repatriation path required.',
                'historical_option': 'Vested Lei Jun Xiaomi Finance option is not covered by normal future SBC or parent share award proxy without reconciliation.',
                'cash_roll': 'June assets, November shares and net H2 resource roll=0 remain an assumption; unexplained cash resources scope gap81.71144 CNY100m not a proven loss.'},
            'operating_condition_sensitivities_not_corrections': {k: read('review/xiaomi/recalc.json')[k] for k in ['internet_margin_45_to_40pct', 'ev_terminal_transition', 'loan_funding_5pct_growth_illustration_not_claim']},
            'not_applied': ['No option value imputed as zero', 'No arbitrary blanket investment haircut', 'No automatic reinstatement of all old discounts', 'No new point P1 while residuals unquantified']}


def build():
    chifeng = read('600988/results.json')
    return {'schema': 'isolated-valuation-review/v1', 'execution_date': '2026-11-15',
            'production_eligible': False, 'full_research_started': False,
            'original_controls_reassessed': False,
            'baseline_directory_status': '09988/01810/600988 contain preserved R2 replay/evidence; current review conclusions are this file and report.md. R2 numerical results do not supersede R3 non-adoption.',
            'stocks': {'09988': alibaba(read('09988/inputs.json')), '01810': xiaomi(),
                       '600988': {'valuation_date': chifeng['valuation_date'], 'currency': 'CNY',
                                  'adopted_v50': None, 'adopted_p1': None,
                                  'status': 'Unchanged R2 unresolved claims and incomplete finite gold-asset DCF; no new single price.'}}}


if __name__ == '__main__':
    result = build()
    (ROOT / 'comparison.json').write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    print(json.dumps({'status': 'review overlay rebuilt', 'adopted_prices': {k: [v['adopted_v50'], v['adopted_p1']] for k, v in result['stocks'].items()}}, ensure_ascii=False))
