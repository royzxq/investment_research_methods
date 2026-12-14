"""R3 regression checks: an unresolved claim must never become a cleared quote."""
import copy
import json
import hashlib
from pathlib import Path

import pytest

import review_adjustments as review

ROOT = Path(__file__).resolve().parent


def test_separate_tax_does_not_prespend_loss_offsets():
    assert review.incremental_tax(100, -200, .25) == 25
    assert review.incremental_tax(100, -40, .25) == 10
    assert review.incremental_tax(-40, 100, .25) == 10
    assert review.incremental_tax(100, 40, .25) == 0
    assert review.incremental_tax(-100, -40, .25) == 0


def test_tax_repair_is_separate_from_capital_and_terminal_assumptions():
    inputs = review.read('09988/inputs.json')
    before = copy.deepcopy(inputs)
    result = review.alibaba(inputs)
    assert inputs == before
    assert result['conditional_v50'] == pytest.approx(128.4403031846925)
    assert result['tax_bridge']['pv_cny_bn'] == pytest.approx(31.851342936308104)
    assert result['conditional_p1_at_legacy_25pct'] == pytest.approx(96.33022738851938)
    assert result['tax_bridge']['terminal_increment'] == 0
    assert result['adopted_v50'] is None and result['adopted_p1'] is None


def test_maintenance_case_keeps_ebitda_and_capital_consistent():
    inputs = review.read('09988/inputs.json')
    result = review.terminal_asset_case(inputs, .8, 4, 20)
    assert result['da_cny_bn'] == pytest.approx(211.03694148527745)
    assert result['capex_cny_bn'] - result['da_cny_bn'] == pytest.approx(25.5)
    assert result['ebit_cny_bn'] + result['da_cny_bn'] == pytest.approx(result['fixed_ebitda_cny_bn'])
    assert result['nopat_cny_bn'] / result['roic'] == pytest.approx(result['fixed_invested_capital_cny_bn'])
    assert result['conditional_v50'] == pytest.approx(118.49411228207577)


def test_finance_option_dilution_includes_exercise_proceeds():
    # Independent ownership derivation, not simply 42.07% times subsidiary equity.
    equity, n, existing, strike = 100, .4207, 1, 3.8325
    parent_after = existing / (existing + n) * (equity + n * strike)
    assert review.finance_option_intrinsic(equity) == pytest.approx(equity - parent_after)
    assert review.finance_option_intrinsic(2) == 0
    assert review.finance_option_intrinsic(100, already_booked=2) == pytest.approx(equity - parent_after - 2)


def test_unknown_option_value_is_not_zero():
    assert review.finance_option_intrinsic(None) is None
    with pytest.raises(ValueError):
        review.finance_option_intrinsic(-1)


def test_xiaomi_residuals_cannot_be_cleared_by_hurdle_alone():
    result = review.xiaomi()
    assert result['adopted_v50'] is None and result['adopted_p1'] is None
    assert result['residual_discounts']['r_chip'] is None
    assert result['residual_discounts']['r_v5'] is None
    assert result['residual_discounts']['r_terminal'] is None
    assert result['unresolved_finance_option_claim_cny_100m'] is None
    assert result['conditional_v50_before_unresolved_claims'] == pytest.approx(23.670308841840654)
    assert result['r2_p1_diagnostic_not_adopted'] == pytest.approx(19.287854135883254)


def test_old_frozen_inputs_and_chifeng_remain_unmodified():
    for filename in ['09988/inputs.json', '01810/inputs.json', '600988/results.json']:
        manifest = review.read('r2_protected_manifest.json')
        matches = [v for k, v in manifest.items() if k.endswith('/2026-11-15-r2/' + filename)]
        assert len(matches) == 1
        assert hashlib.sha256((ROOT / filename).read_bytes()).hexdigest() == matches[0]
    result = review.build()
    assert result['stocks']['600988']['adopted_v50'] is None
    assert result['stocks']['600988']['adopted_p1'] is None
    assert result['production_eligible'] is False


def test_loss_making_terminal_unit_cannot_silently_clear_its_tax_gap():
    result = review.alibaba(review.read('09988/inputs.json'))
    assert result['scenarios']['low']['conditional_v50'] is None
    assert result['scenarios']['low']['terminal_increment'] is None


def test_supported_alibaba_scenarios_reconcile_without_tax_offset():
    inputs = review.read('09988/inputs.json')
    result = review.alibaba(inputs)
    for key, row in result['scenarios'].items():
        if row['terminal_increment'] is None:
            continue
        old = review.read('09988/results.json')['scenario_summary'][key]['v50_hkd']
        factor = 1e9 / inputs['model']['shares'] * inputs['model']['fx_to_quote']
        assert row['conditional_v50'] == pytest.approx(old - row['tax_pv_cny_bn'] * factor)
        assert row['tax_pv_cny_bn'] >= 0
