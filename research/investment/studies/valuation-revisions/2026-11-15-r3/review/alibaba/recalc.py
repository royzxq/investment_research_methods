"""Independent read-only R2 review; writes only adjacent review output.

All working amounts below are CNY billion. Cases are conditional sensitivities,
not a replacement adopted valuation and not findings of realized cash flows.
"""
from pathlib import Path
import copy
import json

ROOT = Path(__file__).resolve().parent
# The unmodified R2 baseline travels inside the same R3 archive.
BASE = ROOT.parents[1] / '09988'
data = json.loads((BASE / 'inputs.json').read_text())
model = data['model']
base = model['scenarios']['base']
factor = 1e9 / model['shares'] * model['fx_to_quote']


def valuation(row):
    ev = 0.0
    for segment in row['segments']:
        rate = segment['discount_rate']
        for year in segment['years']:
            ebit = year['revenue'] * year['ebit_margin'] / 10
            fcff = ebit * (1 - year['tax_rate']) + (year['da'] - year['capex'] - year['delta_nwc']) / 10
            ev += fcff / (1 + rate) ** year['year']
        terminal = segment['terminal']
        nopat = segment['years'][-1]['revenue'] / 10 * (1 + terminal['growth']) * terminal['margin'] * (1 - terminal['tax_rate'])
        ev += nopat * (1 - terminal['growth'] / terminal['roic']) / (rate - terminal['growth']) / (1 + rate) ** len(segment['years'])
    return (ev + sum(item['amount'] / 10 for item in row['equity_adjustments'])) * factor


baseline = valuation(base)
stored = json.loads((BASE / 'results.json').read_text())['new_research_v50']
assert abs(baseline - stored) < 1e-9
output = {'baseline_v50': baseline, 'baseline_p1': baseline * .75, 'factor_hkd_per_cny_bn': factor, 'cases': []}


def add(name, value, **extra):
    output['cases'].append(dict(name=name, v50=value, p1_at_25pct=value * .75, delta_v50=value - baseline, **extra))


ai_parts = data['ai_decomposition_cny_billion']['base']
tax_rows = []
tax_extra_pv = 0.0
for row in ai_parts:
    combined_tax = max(row['combined_ebit'], 0) * .25
    separated_tax = max(row['cloud_ebit'], 0) * .25 + max(row['labs_ebit'], 0) * .25
    extra = separated_tax - combined_tax
    tax_extra_pv += extra / 1.11 ** row['year']
    tax_rows.append(dict(year=row['year'], combined_tax=combined_tax, separated_tax=separated_tax, extra_tax=extra))
add('cloud_labs_separate_positive_tax_no_loss_offset', baseline - tax_extra_pv * factor,
    tax_extra_pv_cny_bn=tax_extra_pv, annual_tax=tax_rows,
    condition='No proven cross-entity offset or carryforward benefit; terminal unchanged because both businesses profitable.')

hq_ratio = 3.376 / 823.448
for margin in [.16, .17, .18, .20]:
    row = copy.deepcopy(base)
    commerce = row['segments'][0]
    for year in commerce['years']:
        year['ebit_margin'] = margin - hq_ratio
    commerce['terminal']['margin'] = margin - hq_ratio
    add(f'commerce_pre_hq_margin_{margin:.0%}_all_years', valuation(row), condition='Maintains original HQ charge; unlike R2 sensitivity, input is pre-HQ margin.')

row = copy.deepcopy(base)
for year, margin in zip(row['segments'][0]['years'], [.14, .16, .17] + [.18] * 7):
    year['ebit_margin'] = margin - hq_ratio
add('commerce_14_16_17_then18_pre_hq', valuation(row), condition='Competitive spending stress only; no evidence establishes this as the neutral forecast.')

ai = base['segments'][1]
term = ai['terminal']
terminal_revenue = ai['years'][-1]['revenue'] / 10 * 1.03
terminal_ebit = terminal_revenue * term['margin']
terminal_nopat = terminal_ebit * .75
capital_begin = terminal_nopat / term['roic']
terminal_da_assumed = ai['years'][-1]['da'] / 10 * 1.03
terminal_ebitda_assumed = terminal_ebit + terminal_da_assumed
output['terminal_review'] = dict(revenue=terminal_revenue, ebit=terminal_ebit, implied_da_if_last_year_grows_3pct=terminal_da_assumed,
    implied_ebitda=terminal_ebitda_assumed, ppe_begin=850, invested_capital_begin=capital_begin,
    note='R2 does not disclose terminal DA. 155*1.03 is an explicit review assumption, not a reported fact.')


def vintage_multiplier(life, growth=.03):
    # Purchases occur at year end; depreciation starts next year. Straight line,
    # no salvage, unchanged replacement prices, investment grows at growth.
    return sum((1 - age / life) / (1 + growth) ** age for age in range(life))


for short_share, short_life, long_life in [(.6, 5, 20), (.7, 5, 20), (.8, 4, 20), (.8, 3, 20)]:
    multiplier = short_share * vintage_multiplier(short_life) + (1 - short_share) * vintage_multiplier(long_life)
    # 850 is closing year-10 / opening year-11 PPE. At 3% growth, closing
    # year-11 PPE is 875.5. The multiplier includes year-11 year-end capex
    # (age zero, no depreciation yet), so capex = closing PPE / multiplier.
    capex = 850 * 1.03 / multiplier
    da = capex - 850 * .03
    # Independently sum year-11 depreciation of prior year-end purchases.
    # Ages 1..life include the cohort taking its final depreciation this year.
    cohort_da = capex * sum(
        weight * sum(1 / 1.03 ** age for age in range(1, life + 1)) / life
        for weight, life in [(short_share, short_life), (1 - short_share, long_life)]
    )
    assert abs(da - cohort_da) < 1e-10
    ebit = terminal_ebitda_assumed - da
    row = copy.deepcopy(base)
    t = row['segments'][1]['terminal']
    t['margin'] = ebit / terminal_revenue
    t['roic'] = ebit * .75 / capital_begin
    add(f'terminal_vintage_{short_share:.0%}_{short_life}yr_rest{long_life}yr_fixed_EBITDA', valuation(row),
        terminal_capex=capex, terminal_da=da, terminal_margin=t['margin'], terminal_roic=t['roic'],
        condition='Conditional mature asset mix; fixes EBITDA and invested capital rather than double-counting maintenance in both EBIT and FCFF. Mix is not company disclosed.')

# Investor-level equity-method adjustments contain a mix of purchase accounting,
# real SBC, and disposal gains/losses; no unsupported allocation to recurring cost.
ttm_other_adjustments = 3.872 - .989 + 1.234
for recurring_share in [0, .25, .5, 1]:
    loss = ttm_other_adjustments * recurring_share
    add(f'equity_method_adjustment_recurring_share_{recurring_share:.0%}_PE12', baseline - loss * 12 * factor,
        recurring_expense=loss, ttm_mixed_adjustment=ttm_other_adjustments,
        condition='Scale illustration, not supported expense allocation; do not subtract all mixed adjustment as a fact.')

# Isolate latest-quarter annualization versus actual TTM for Ant; same PE14.
ant_ttm = 5.048 - 1.547 + 1.563
add('ant_TTM_instead_of_quarter_annualized_same14PE', baseline - (6.252 - ant_ttm) * 14 * factor,
    condition='Alternative normalizing convention; neither observation uniquely establishes sustainable profit.')

output['cash_claim_unit_sensitivity'] = dict(each_unsettled_cny_bn_v50=factor,
    historical_ppe_payables_33_685_max_if_wholly_unpaid=33.685 * factor,
    historical_investment_consideration_7_13_max_if_wholly_unpaid=7.13 * factor,
    note='These are NOT cumulative corrections. July-November forecast cash flows may already settle all or part; current balance unobserved.')

(ROOT / 'recalc.json').write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(output, ensure_ascii=False, indent=2))
