"""Read-only independent arithmetic review of R2; writes only this review folder."""
from pathlib import Path
from decimal import Decimal as D, getcontext
import json, copy, hashlib

getcontext().prec = 40
ROOT = Path(__file__).resolve().parent
BASELINE = ROOT.parents[1] / '01810'
I = json.loads((BASELINE / 'inputs.json').read_text())
R = json.loads((BASELINE / 'results.json').read_text())
F = {k: D(v) for k, v in I['facts'].items()}
U = D('1e8') / D(I['shares']) / D(I['cny_per_hkd'])
OFFSET = D(I['year_end_offset'])
RENT = (F['h1_lease_cash'] - F['h1_rou_da']) / F['h1_revenue']

def capital(c):
    return (
        sum(F[k] for k in ('bank_cash', 'current_deposits', 'long_deposits', 'short_amortized_investment'))
        + sum(F[k] for k in ('ordinary_equity_investments', 'preferred_investments', 'fund_investments', 'equity_method_assets')) * D(c['equity_asset_mark_factor'])
        + sum(F[k] for k in ('treasury_investments', 'short_fvtpl', 'long_amortized')) * D(c['treasury_asset_mark_factor'])
        - sum(F[k] for k in ('fund_lp_noncurrent', 'borrowings', 'intangible_payables', 'construction_payables', 'nci_book', 'award_payables', 'current_income_tax_liability'))
        - D(c['investment_tax_reserve']) - D(c['operating_cash'])
        - F['h2_buyback_hkd'] * D(I['cny_per_hkd']) / D('1e8')
        + F['october_option_proceeds_usd'] * F['cny_per_usd_20261106'] / D('1e8')
        + D(c['h2_cash_roll'])
    )

def value(c, rate=None, ev_terminal_capex_ratio=None):
    r = D(c['wacc'] if rate is None else rate)
    segments = []
    for s in c['segments']:
        explicit = D(0)
        for t, row in enumerate(s['rows'], 1):
            rev = D(row['revenue'])
            ebit = rev * (D(row['reported_ebit_margin']) - (RENT if s['id'] != 'other' else 0))
            nopat = ebit * (1 - D(row['tax_rate']) if ebit > 0 else 1)
            fcff = nopat + D(row['da']) - D(row['capex']) - D(row['delta_nwc'])
            explicit += fcff / (1 + r) ** (D(t) + OFFSET)
        g = D(s['terminal_growth'])
        tr = rev * (1 + g)
        tn = tr * (D(s['terminal_reported_ebit_margin']) - (RENT if s['id'] != 'other' else 0)) * (1-D(s['terminal_tax_rate']))
        reinv = tn * g / D(s['terminal_roic'])
        if s['id'] == 'ev_ai' and ev_terminal_capex_ratio is not None:
            reinv = tr * (D(ev_terminal_capex_ratio) - D('.02')) + (tr-rev) * D('.02')
        tv = (tn-reinv) / (r-g) / (1+r) ** (D(len(s['rows']))+OFFSET)
        segments.append({'id':s['id'], 'explicit_pv':explicit, 'terminal_pv':tv, 'terminal_reinvestment':reinv, 'ev':explicit+tv})
    ev = sum(x['ev'] for x in segments) + D(c['stub_fcff']) / (1+r) ** OFFSET
    cap = capital(c)
    return {'ev':ev,'capital':cap,'v':(ev+cap)*U,'segments':segments}

B = I['scenario_config']['base']
base = value(B)
hurdle = value(B, '.12')
assert abs(base['v']-D(R['new_scenarios']['base']['v50'])) < D('1e-30')
tail = D(R['identified_india_tail']['additional_one_case_full_loss_reserve'])

# Intrinsic dilution conditional on subsidiary pre-exercise common equity value.
# E scenarios are algebra examples, NOT an evidence-supported valuation range.
q = D('42.07') / D('142.07')
options = []
for e in (50, 100, 200):
    claim = q * max(D(e)-D('3.8325'), D(0))
    options.append({'subsidiary_equity_E':e, 'intrinsic_claim_C':claim, 'delta_hkd':-claim*U, 'conditional_v50':base['v']-claim*U})

internet = copy.deepcopy(B)
for s in internet['segments']:
    if s['id'] == 'internet':
        for row in s['rows']: row['reported_ebit_margin'] = '0.40'
        s['terminal_reported_ebit_margin'] = '0.40'

# Fintech funding illustration only: all loan balance grows 5%, without new
# external financing, in explicit years. Terminal ROIC already supplies its
# terminal capital requirement, so no duplicate terminal deduction is added.
loan_growth = copy.deepcopy(B)
loans = F['loan_receivables_net']
for s in loan_growth['segments']:
    if s['id'] == 'internet':
        for row in s['rows']:
            addition = loans * D('.05')
            row['delta_nwc'] = str(max(D(row['delta_nwc']), addition))
            loans += addition

last = next(x for x in B['segments'] if x['id']=='ev_ai')['rows'][-1]
last_net_investment = D(last['capex'])-D(last['da'])+D(last['delta_nwc'])
terminal_rev = D(last['revenue'])*D('1.02')
terminal_reinv = next(x for x in base['segments'] if x['id']=='ev_ai')['terminal_reinvestment']
implied_terminal_capex_ratio = (terminal_reinv - D(last['revenue'])*D('.02')*D('.02'))/terminal_rev + D('.02')

old_rev = sum(D(x) for x in ('863.92014','559.59160','185.12009','24.39791'))*2
old_opex = (D('346.33185')-(F['h1_core_ebit']+D(57)))*2
next_rev = [D(x) for x in ('1750','1200','380','20')]
h1_rev = [D(x) for x in ('863.92014','559.59160','185.12009','24.39791')]
h1_gp = [D(x) for x in ('80.75871','124.87854','141.48315','-.78855')]
next_gp = sum(a*b/c for a,b,c in zip(next_rev,h1_gp,h1_rev))
next_ebit = D('43.75')+D(48)+D(171)

out = {
 'unit_hkd_per_100m_cny':U,
 'baseline_verified':base,
 'hurdle_diagnostic_before_india':hurdle['v'],
 'hurdle_diagnostic_after_one_india_case':hurdle['v']-tail*U,
 'finance_option':{'diluted_fraction_q':q,'pre_exercise_shares':100000000,'option_shares':42070000,'strike_cny':D('3.8325'),'exercise_proceeds_100m_cny':D('1.61233275'),'formula':'intrinsic_C(E)=42.07/142.07 * max(E-3.8325,0); full option FV also has time value; E in CNY 100m','illustrative_E_values_not_estimated_range':options,'h1_eps_numerator_dilution_100m_cny':D('.779'),'annualized_16x_crosscheck_claim':D('.779')*2*16,'annualized_16x_crosscheck_hkd':D('.779')*2*16*U},
 'wht_sensitivity_per_100_cny_100m_undistributed_mainland_earnings':[{'tax_rate':x,'delta_hkd':-D(100)*D(x)*U} for x in ('.05','.10')],
 'internet_margin_45_to_40pct':{'v50':value(internet)['v'],'delta':value(internet)['v']-base['v'],'hurdle_delta':value(internet,'.12')['v']-hurdle['v']},
 'ev_terminal_transition':{'last_net_investment':last_net_investment,'terminal_net_investment':terminal_reinv,'implied_terminal_gross_capex_ratio':implied_terminal_capex_ratio,'keep_4pct_capex_is_sensitivity_not_correction':{'v50':value(B,ev_terminal_capex_ratio='.04')['v'],'delta':value(B,ev_terminal_capex_ratio='.04')['v']-base['v'],'hurdle_delta':value(B,'.12',ev_terminal_capex_ratio='.04')['v']-hurdle['v']}},
 'loan_funding_5pct_growth_illustration_not_claim':{'v50':value(loan_growth)['v'],'delta':value(loan_growth)['v']-base['v'],'hurdle_delta':value(loan_growth,'.12')['v']-hurdle['v']},
 'legacy_opex_conditional_reconciliation':{'assumption':'Use H1 segment gross margins unchanged; actual 2027 margins not disclosed. H1 EV operating loss rounded to57. No finding of mathematical error.','h1_annualized_revenue':old_rev,'h1_annualized_opex':old_opex,'2027_revenue':sum(next_rev),'2027_gp_at_h1_margins':next_gp,'2027_modeled_ebit':next_ebit,'implied_2027_opex':next_gp-next_ebit,'implied_opex_change':(next_gp-next_ebit)/old_opex-1},
 'source_sha256':{n:hashlib.sha256((BASELINE/n).read_bytes()).hexdigest() for n in ('inputs.json','replay.py','results.json','sources/interim-2026.pdf')},
 'qualification':'No formal quote change. Independent residuals, subsidiary option FV and WHT tax-base unknown; illustrations are not probability bands.'
}
(ROOT/'recalc.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ('baseline_verified','source_sha256')},ensure_ascii=False,indent=2,default=str))
