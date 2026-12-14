import pytest
import replay_r4 as r


def test_commerce_restoration_not_flat_margin():
    assert r.commerce_profit(3, 15, .02) == pytest.approx(164.996)
    assert r.commerce_profit(10, 15, .02) == pytest.approx(189.52854041946063)
    assert r.commerce_profit(1, 0, .02) == pytest.approx(149.996)


def test_positive_business_tax_is_not_netting_losses():
    assert r.positive_tax(100, -40, .25) == 25
    assert r.positive_tax(-100, -40, .25) == 0


def test_labs_cost_forecast_closes_and_does_not_hide_cost_decline():
    path = r.labs_path(.25, 67.5, .07)
    assert path[2]['cost'] == pytest.approx(67.5)
    assert path[-1]['cost'] == pytest.approx(67.5 * 1.07**7)
    assert all(y['revenue']-y['cost'] == pytest.approx(y['ebit']) for y in path)


def test_capex_delta_includes_only_one_outflow_and_tax_shield():
    v = r.one_cohort_cost_change(20, .7, 5, 20, .25, .11)
    assert -20/1.11 < v < 0
    assert r.one_cohort_cost_change(20, .7, 5, 20, 0, .11) == pytest.approx(-20/1.11)
    assert r.one_cohort_cost_change(0, .7, 5, 20, .25, .11) == 0


def test_core_cost_bridge_keeps_expenses_and_existing_capital():
    low, high = r.xiaomi_core(.149), r.xiaomi_core(.142)
    assert low['conditional_value'] < high['conditional_value']
    assert low['capital_before_unresolved_claims'] == high['capital_before_unresolved_claims']
    for case in [low, high]:
        for y in case['years']:
            assert y['ebit_before_rent'] == pytest.approx(y['gross_profit']-y['operating_expenses'])
        assert case['terminal_reinvestment'] == pytest.approx(case['terminal_invested_capital']*.02)


def test_sensitivities_never_become_adopted_neutral_or_p1():
    out = r.build()
    for stock in out['stocks'].values():
        assert stock['adopted_neutral_v50_range'] is None
        assert stock['adopted_p1_range'] is None
    assert out['stocks']['01810']['residual_discounts']['r_chip'] is None
    assert out['stocks']['01810']['finance_option_current_value'] is None
    assert out['production_eligible'] is False


def test_revenue_change_keeps_working_capital_intensity_not_old_cash_flow():
    case = r.alibaba_case(15, .02, labs=(.20, 75, .08))
    ai = case['segments'][1]['years']
    previous_revenue = 193.748 + 13.352
    for y in ai:
        assert y['delta_nwc'] == pytest.approx((y['revenue']-previous_revenue)*.03)
        previous_revenue = y['revenue']


def test_tax_only_case_keeps_same_productive_capital():
    cases = [r.alibaba_case(15, .02, labs=(.25, 67.5, .07), commerce_tax=t) for t in [.15, .20, .25]]
    reinvestment = [c['segments'][0]['terminal_reinvestment'] for c in cases]
    assert reinvestment[0] == pytest.approx(reinvestment[2])
    assert reinvestment[1] == pytest.approx(reinvestment[2])
    assert cases[0]['conditional_v50'] > cases[1]['conditional_v50'] > cases[2]['conditional_v50']


def test_r3_control_reproduces_original_and_capex_tax_uncertainty_is_explicit():
    out = r.build()['stocks']['09988']
    assert out['r3_replay']['conditional_v50'] == pytest.approx(128.4403031846925)
    assert {c['usable_tax_rate'] for c in out['one_capex_cohort_cases']} == {0, .25}
