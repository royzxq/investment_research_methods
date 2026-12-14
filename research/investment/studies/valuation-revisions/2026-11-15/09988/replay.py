#!/usr/bin/env python3
"""Offline, portable replay of the 2026-11-09 Alibaba valuation revision study.

Run: python replay.py [--check]
This is research arithmetic, not a production price-map writer. No network calls.
All monetary model inputs are CNY 100 million unless explicitly stated otherwise.
"""
from pathlib import Path
from decimal import Decimal as D
import argparse
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent


def load(path):
    return json.loads((ROOT / path).read_text())


def num(value):
    return D(str(value))


def read_audit(generator):
    p = next((ROOT / 'inputs').glob(f'*research-{generator}.md'))
    match = re.search(r'<!-- research-audit:start -->\s*```json\s*(.*?)\s*```', p.read_text(), re.S)
    assert match, f'audit missing: {generator}'
    return json.loads(match.group(1))


def convert(value):
    if isinstance(value, D):
        return float(value)
    if isinstance(value, dict):
        return {k: convert(v) for k, v in value.items()}
    if isinstance(value, list):
        return [convert(v) for v in value]
    return value


def build():
    manifest = load('inputs/manifest.json')
    for row in manifest['files']:
        p = ROOT / row['path']
        assert p.stat().st_size == row['bytes'], row['path']
        assert hashlib.sha256(p.read_bytes()).hexdigest() == row['sha256'], row['path']
    original = {}
    for generator in ['codex', 'dsh']:
        a = read_audit(generator)
        model = a['valuation']
        assert model['kind'] == 'profit_pe'
        assert model['shares'] == 19901959514
        factor = num(model['fx_to_quote']) * D(10**8) / num(model['shares'])
        discounts = a['discounts']
        multiplier = D(1)
        for k in ['d_base', 'r_chip', 'r_v5', 'r_gov', 'r_terminal']:
            multiplier *= 1 - num(discounts[k]['value'])
        values = {}
        for k, s in model['scenarios'].items():
            assert s['adjustments'] == []
            profit = num(s['revenue']) * num(s['net_margin'])
            equity = profit * num(s['pe'])
            assert profit == num(s['profit']) and equity == num(s['equity_value'])
            values[k] = {'revenue': num(s['revenue']), 'net_margin': num(s['net_margin']),
                         'profit': profit, 'pe': num(s['pe']), 'equity_value': equity,
                         'v50_hkd': equity * factor}
        map_path = next((ROOT / 'inputs').glob(f'*price-map-{generator}.json'))
        pm = json.loads(map_path.read_text())
        published = pm['price_map']
        for k, v in values.items():
            assert abs(v['v50_hkd'] - num(published['v50'][k])) < D('0.0005')
        p1 = values['base']['v50_hkd'] * multiplier
        assert abs(p1 - num(published['p1']['base'])) < D('0.0005')
        original[generator] = {
            'frozen_audit_schema': a['schema_version'], 'valuation_inputs': model,
            'scenarios': values, 'five_discounts': discounts, 'multiplier': multiplier,
            'base_p1_hkd_unrounded': p1, 'published_reference': published,
            'original_controls_preserved': pm['research_controls'],
            'controls_reassessed': False,
        }
    # Both original models have the same operating assumptions and price arithmetic.
    assert original['codex']['scenarios'] == original['dsh']['scenarios']
    base = original['codex']['scenarios']['base']
    share_count = D(19901959514)
    fx = D(1) / D('0.85712')
    factor = D(10**8) * fx / share_count
    v50 = base['equity_value'] * factor
    p1 = v50 * D('.75')

    def price(revenue=D(11500), margin=D('.05'), pe=D(15), discount=D('.25'), capital_delta=D(0)):
        value = (revenue * margin * pe + capital_delta) * factor
        return {'v50_hkd': value, 'conditional_p1_hkd': value * (1 - discount)}

    # Periods: FY to March 2026 less June 2025 plus June 2026; units here CNY million.
    revenue_ttm = D(1023670 - 247652 + 268953)
    group_ng = D(60658 - 33510 + 20715)
    noncash_sbc = D(11180 - 3194 + 2962)
    diluted_ng = D(64438 - 35291 + 20583)
    basic_gaap = D(105904 - 43116 + 10537)
    common_ng_adjustments = D(-41365 + 7734 + 11631)
    basic_proxy = basic_gaap + common_ng_adjustments - noncash_sbc
    group_proxy = group_ng - noncash_sbc
    diluted_proxy = diluted_ng - noncash_sbc
    diagnostic_before_amort = D(27329 - 2962) * D('.75') / D(268953)
    diagnostic_after_amort = D(27329 - 2962 - 665) * D('.75') / D(268953)
    assert (group_ng, noncash_sbc, diluted_ng, basic_proxy, group_proxy, diluted_proxy) == tuple(map(D, [47863,10948,49730,40377,36915,38782]))
    assert 27329 - 2962 - 665 - 8541 == 15161
    assert 22945 - 67660 + 45 == -44670
    facts = {
        'amount_unit': 'CNY_million_unless_stated',
        'ttm_revenue': revenue_ttm, 'ttm_group_non_gaap': group_ng,
        'ttm_noncash_sbc': noncash_sbc, 'ttm_group_less_gross_sbc_proxy': group_proxy,
        'ttm_company_diluted_common_non_gaap_numerator': diluted_ng,
        'ttm_diluted_common_numerator_less_gross_group_sbc_proxy': diluted_proxy,
        'ttm_basic_gaap_plus_diluted_ng_adjustment_less_group_sbc_proxy': basic_proxy,
        'proxy_limit': 'All three SBC-subtracted figures lack a complete common-owner/SBC-tax/dilution bridge; none is a verified normalized ordinary-share profit lower bound.',
        'ttm_group_proxy_margin': group_proxy / revenue_ttm,
        'ttm_diluted_proxy_margin': diluted_proxy / revenue_ttm,
        'sbc_annual_total': 14821, 'sbc_annual_noncash': 11180,
        'sbc_annual_cash_difference': 3641,
        'june_adjusted_ebita': 27329, 'june_noncash_sbc': 2962,
        'june_intangible_amortization': 665, 'june_goodwill_and_other_adjustments': 8541,
        'june_gaap_operating_income': 15161,
        'diagnostic_tax_rate_assumption_not_disclosed': D('.25'),
        'diagnostic_after_sbc_before_amort_after_hypothetical_tax_margin': diagnostic_before_amort,
        'diagnostic_after_sbc_and_amort_after_hypothetical_tax_margin': diagnostic_after_amort,
        'diagnostic_limit': 'Operating after-tax proxies; not common net margin. Tax25% is a research assumption; net interest, associate income, NCI and conversion effects remain unbridged.',
        'june_total_capex': 67678, 'june_fcf_ppe': 67660,
        'capex_difference': 18, 'capex_difference_attribution': None,
        'june_cash_and_liquid_investments': 474505,
        'june_interest_bearing_debt_research_sum': 266530,
        'june_cash_less_debt_arithmetic_only': 207975,
        'june_ocf': 22945, 'june_company_fcf': -44670,
        'ttm_company_fcf': -46609 + 18815 - 44670,
        'june_cash_change': -46319,
        'june_cash_change_explained_major_components': -44670 - 5853 + 11005,
        'june_cash_change_unassigned_residual': -46319 - (-44670 - 5853 + 11005),
        'fy_interest_income': 18806,
        'placing_shares': 710000000, 'placing_completion_date': '2026-08-26',
        'placing_net_proceeds_hkd_100m_approx': 797,
        'placing_planned_uses_hkd_million': [47871, 31914],
        'placing_rounding_note': 'Source headline approx HKD79.7bn differs from rounded purpose amounts totaling79.785bn; use headline only as approximate, never invent exact net cash.',
        'actual_issued_shares_at_2026_10_31': 19901959514,
        'treasury_shares_monthly_return': 0, 'monthly_share_change': 0,
        'fx_quote_date': '2026-11-06', 'hkd_to_cny': D('.85712'),
    }
    corrections = [
        {'id':'C1','category':'deterministic_interpretation_correction',
         'affected_original':'dsh §5.2 and audit.profit_basis; codex already qualifies its proxy',
         'before':'Lower group profit proxy is necessarily a conservative ordinary-share profit proxy.',
         'after':'Group and ordinary-share diluted numerators are different attribution bases; subtracting gross group SBC leaves tax/NCI/dilution unresolved. Lower is not proof of a lower bound.',
         'source':'S1 PDF18,19,24,25; S2 PDF37,38; S12 PDF67,230',
         'v50_delta_hkd':D(0),'p1_delta_hkd':D(0),
         'dependency_reason':'Forecast margins3.5/5/6.5% are explicitly separate assumptions, not a mechanical extrapolation of the proxy. No verified forecast-profit delta follows.'},
        {'id':'C2','category':'deterministic_interpretation_correction',
         'affected_original':'dsh §5.3',
         'before':'6.8% used alongside historical net margins to support a5% net-margin recovery midpoint.',
         'after':'6.795% is after-SBC/pre-intangible-amortization operating income at an assumed25% tax; after amortization it is6.610%, still not common net profit. Remove it as a same-basis net-margin bound.',
         'diagnostic_margin_delta_pp':(diagnostic_after_amort-diagnostic_before_amort)*100,
         'source':'S1 PDF8,18,19,24,25', 'v50_delta_hkd':D(0),'p1_delta_hkd':D(0),
         'dependency_reason':'Do not subtract the diagnostic margin difference from an independently chosen5% forecast; that would be a new forecast rule, not arithmetic correction.'},
        {'id':'C3','category':'deterministic_interpretation_correction',
         'affected_original':'dsh §5.4',
         'before':'18 million difference between total capex and FCF PPE is land/campus construction.',
         'after':'Difference18 is arithmetically known; its attribution is not disclosed in the cited tables. Do not assign it entirely to land/campus.',
         'source':'S1 PDF15,18,26','v50_delta_hkd':D(0),'p1_delta_hkd':D(0),
         'dependency_reason':'Original PE input does not use a capex addback. FCF already uses the correct67660.'},
        {'id':'C4','category':'unsupported_direction_claim_removed',
         'affected_original':'dsh §5.4 placing capital description',
         'before':'Shares included but placing cash not added must make the valuation conservative.',
         'after':'Omitted distributable value depends on spending, asset ownership, liquidity, reinvestment and income already capitalized in PE. Sign and size are conditional.',
         'source':'S17 PDF2; S1 PDF15,18,19; S12 PDF210',
         'v50_delta_hkd':D(0),'p1_delta_hkd':D(0),
         'dependency_reason':'No common-share excess-capital bridge or matched normalized income is proved; do not add cash mechanically.'},
    ]
    # Base R=11500, PE=15, haircut25%; each row changes one parameter only.
    margin_rows = [dict(margin=m, profit=D(11500)*m, **price(margin=m)) for m in map(D,['.035','.04','.05','.06','.065'])]
    pe_rows = [dict(pe=pe, **price(pe=pe)) for pe in map(D,[12,15,18])]
    revenue_rows = [dict(revenue=r, **price(revenue=r)) for r in map(D,[10500,11500,12500])]
    discount_rows = [dict(d_base=d, **price(discount=d),
                          within_original_codex_range=D('.20')<=d<=D('.25'),
                          within_original_dsh_range=D('.15')<=d<=D('.25'))
                     for d in map(D,['.15','.20','.25'])]
    unit = {
        'plus_1pp_common_margin_at_revenue11500_pe15': {'v50_delta_hkd':D(115)*15*factor,'p1_delta_hkd':D(115)*15*factor*D('.75')},
        'plus_10_cny100m_verified_recurring_common_profit_at_pe15':{'v50_delta_hkd':D(10)*15*factor,'p1_delta_hkd':D(10)*15*factor*D('.75')},
        'plus_100_cny100m_net_equity_capital_adjustment':{'v50_delta_hkd':D(100)*factor,'p1_delta_hkd':D(100)*factor*D('.75')},
        'minus_1pp_d_base_with_v50_fixed':{'v50_delta_hkd':D(0),'p1_delta_hkd':v50*D('.01')},
        'plus_1_cny100m_already_capitalized_matching_income_removed_at_pe15':{'v50_delta_hkd':-D(15)*factor,'p1_delta_hkd':-D(15)*factor*D('.75')},
    }
    # Capital de-duplication: V=(P-I)*PE+A, where A and I must cover the same asset bucket.
    # A is net ordinary-share excess capital AFTER obligations/attribution/date adjustment,
    # not gross consolidated cash; I is annual after-tax ordinary profit already in P.
    capital_rows=[]
    for a in map(D,[0,100,500]):
        for i in map(D,[0,10,25]):
            delta=a-D(15)*i
            capital_rows.append({'A_cny100m':a,'I_cny100m_per_year':i,'net_delta_A_minus_15I':delta,
                                 'v50_delta_hkd':delta*factor,'p1_delta_hkd':delta*factor*D('.75'),
                                 **price(capital_delta=delta)})
    placing_cny=D(797)*D('.85712')
    placing_rows=[]
    for fraction in map(D,['0','.5','1']):
        a=placing_cny*fraction
        placing_rows.append({'unspent_accessible_common_equity_fraction_condition':fraction,
                             'A_cny100m_approx':a,'matching_income_already_in_forecast_assumed':D(0),
                             'v50_delta_hkd':a*factor,'p1_delta_hkd':a*factor*D('.75'),
                             **price(capital_delta=a)})
    return convert({
        'schema':'isolated-valuation-revision-study/v1',
        'code':'09988.HK','valuation_date':'2026-11-09','study_date':'2026-11-15',
        'status':'completed_arithmetic_and_definition_review; unique_new_economic_baseline_unsupported',
        'production_eligible':False,'new_unique_v50':None,'new_unique_p1':None,
        'scope':'Valuation section only; original operating/PE/discounts frozen for deterministic correction; no Gate or trading-control reassessment.',
        'freeze_manifest':'inputs/manifest.json',
        'original_pack_sha256':'8816b3490e0597bd0f17641b88f7def6fad01f839261550d1e84dbb7e88be76b',
        'original_market_quote_context_only':{'price_hkd':104.9,'quote_date':'2026-11-06','new_quote_fetched':False,'used_to_fit_inputs':False},
        'original_reports':original,
        'facts':facts,
        'confirmed_corrections':corrections,
        'deterministic_replay':{'operating_assumptions_changed':False,'pe_changed':False,'discounts_changed':False,
                                'base_v50_hkd':v50,'base_p1_hkd':p1,'delta_v50_hkd':D(0),'delta_p1_hkd':D(0),
                                'conclusion':'Arithmetic/units/share count/fx/SBC treatment are already correct. Definition repairs do not identify a numerical change to independent future margins.'},
        'conditional_operating_sensitivities':{
            'status':'Original justified hypothesis range re-examined; sensitivity is not a newly validated forecast or new P1 range.',
            'evidence':'S1 PDF3,7,8 shows cloud growth and EBITA improvement but AI Labs and residual losses; original reports §5.3 give3.5/5/6.5% hypotheses. September results are still unavailable at cutoff.',
            'common_assumptions':'Actual shares19901959514; CNY/HKD0.85712; unvaried R11500, margin5%, PE15, d_base25%, other discounts0; no equity adjustment.',
            'margin':margin_rows,'pe':pe_rows,'revenue':revenue_rows,
            'discount':discount_rows,'discount_interpretation':'Original Codex20%-25% and DSH15%-25% ranges only. No evidence independently establishes the amount of overlapping loss; lower haircut is NOT approved.',
            'adopted_new_assumptions':[],
        },
        'capital_conditions':{
            'formula_cny100m':'equity=(575-I)*15+A; incremental_equity=A-15*I',
            'A_definition':'Incremental net realizable excess capital attributable to ordinary shares at valuation date, from an identified asset bucket, after liquidity/reinvestment/tax/NCI/associated claims and matched debt. Never gross cash or a whole-balance-sheet debt deduction from equity PE.',
            'I_definition':'Annual normalized after-tax ordinary-share income from exactly the same asset bucket already included in575; remove only to prevent double capitalization.',
            'economic_base_case':None,'A':None,'I':None,
            'zero_condition':'A=I=0 is only the original accounting-model slice, not a claim of no economic capital or most-likely value.',
            'matrix_unit_examples_not_probability_range':capital_rows,
            'placing_cash_component_only':placing_rows,
            'placing_conditions':'797HKD100m is approximate issuance-day proceeds. Fraction rows are explicit parameter slices, not forecasts. Cash-only positive contribution requires retained accessible common capital, no overlapping asset value and no corresponding income already in forecast. Spent proceeds can create operating assets and obligations; this table does not value those assets or bound total project value.',
            'break_even_matching_annual_net_income_fraction_at_pe15':D(1)/15,
            'missing_bridge':'2026-06-30 balances + 2026-08-26 proceeds + July-Nov9 OCF/investment/funding/distributions/FX/settlements = valuation-date balances; disaggregate ownership, restrictions, operating cash, commitments and matched income.',
        },
        'unit_sensitivities':unit,
        'unresolved':[
            {'id':'U1','issue':'Common-owner normalized profit, SBC tax benefit and current-vs-if-converted equity attribution','needed':'Per-item common attribution and related tax plus matched dilution; neither lower proxy proves bound.'},
            {'id':'U2','issue':'2026-06-30 to2026-11-09 capital and uses bridge','needed':'Quarterly cash/commitment/settlement detail and matched asset income. November19 results had only been scheduled by cutoff; no later outcomes admitted.'},
            {'id':'U3','issue':'New segment long-run margins/capex/DA/NWC/ROIC','needed':'Evidence-based forecasts and segment reconciliations; do not import October31 experimental10-year DCF inputs.'},
            {'id':'U4','issue':'d_base residual model error independence versus conservative margin/PE','needed':'Quantified causal economic overlap and attribution; similar wording alone does not justify removing25%.'},
            {'id':'U5','issue':'Regulatory settlement/capital obligations','needed':'Already-accrued vs paid vs legally outstanding amounts and ordinary ownership; no fixed reserve penalty in this study.'},
        ],
        'verification':{'frozen_files_hash_checked':len(manifest['files']),
                        'original_audits_prices_recomputed':2,
                        'child_direct_source_review':'Original batch PDFs; locations in report and reviewed-pages text; no new market data.',
                        'parent_independent_review':{'status':'confirmed_by_parent_message','sources':'S1 PDF8,15,18,24-26','scope':'EBITA/SBC/tax/NCI/diluted numerator and capex18 attribution; NOT validation of forecast5%.'},
                        'jev':'output/precise-source-review/jev/summary.json; skipped declared_precise_location, zero backend submissions',
                        'token_usage':'not_available'},
    })


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true',help='Compare recomputation with saved results without writing.')
    args=parser.parse_args()
    result=build()
    p=ROOT/'results.json'
    if args.check:
        assert load('results.json')==result, 'results.json differs from replay'
        print('PASS: 23 frozen input hashes, 2 original models/maps, diagnostic bridges and all conditional tables reproduced.')
    else:
        p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
        print(p)
        print(json.dumps(result['deterministic_replay'],ensure_ascii=False))
