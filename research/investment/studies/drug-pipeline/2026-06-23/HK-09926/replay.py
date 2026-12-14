"""Replay the Akeso paired historical experiment. Amounts are HKD/share unless indicated."""

import json
from datetime import date
from pathlib import Path


def calculate(data):
    old = data["legacy"]
    facts = data["disclosed"]
    model = data["trial_assumptions"]
    shares = facts["shares_issued"]
    hkd_per_usd = facts["cny_per_usd"] / facts["cny_per_hkd"]
    bn_usd_per_share = 1e9 * hkd_per_usd / shares
    as_of = date.fromisoformat(data["as_of"])
    target = date.fromisoformat(model["target_date"])
    years_to_target = (target - as_of).days / 365.25
    old_eps = {key: old["eps_2028_hkd"] * (1 + growth) ** old["growth_years"]
               for key, (growth, _) in old["paths"].items()}
    old_target = {key: eps * old["paths"][key][1] for key, eps in old_eps.items()}
    base_eps = old_eps[model["common_eps_growth_path"]]
    common_pe = old["paths"][model["common_pe_path"]][1]
    base = base_eps * common_pe
    narrow = model["narrow"]
    peak_narrow = (facts["us_post_tki_eligible_patients_reference"] * narrow["share_treated"]
                   * narrow["net_usd_per_treated_patient"] * narrow["territory_to_us_multiplier"] / 1e9)
    first_line = model["first_line"]
    peak_first = first_line["market_bn_usd"] * first_line["accessible_licensed_fraction"] * first_line["product_share"]
    ramp = model["annual_ramp"]
    last_full = model["last_full_economic_year"]
    tail = model["subsequent_sales_factors"]

    def tranche(start, peak, rate, royalty):
        before = after = 0.0
        if start is not None:
            for year in range(start, last_full + len(tail) + 1):
                launch_factor = ramp[min(year - start, len(ramp) - 1)]
                erosion = 1.0 if year <= last_full else tail[year - last_full - 1]
                after_tax = peak * launch_factor * erosion * royalty * (1 - model["incremental_cost_share_of_royalty"]) * (1 - model["cash_tax_rate"])
                cash = after_tax * bn_usd_per_share
                if year <= target.year:
                    before += cash * (1 + model["cash_return_to_2031"]) ** (target.year - year)
                else:
                    after += cash / (1 + rate) ** (year - target.year)
        return {"retained_to_2031": before, "post_2031_pv": after, "total": before + after}

    def run_path(name, rate=model["discount_rate"], royalty=model["royalty_rate"], first_peak=peak_first):
        narrow_start, first_start = model["conditional_first_sales_years"][name]
        post_tki = tranche(narrow_start, peak_narrow, rate, royalty)
        frontline = tranche(first_start, first_peak, rate, royalty)
        price = base + post_tki["total"] + frontline["total"]
        return {"post_tki": post_tki, "first_line": frontline, "target_2031": price,
                "equivalent_2026": price / (1 + rate) ** years_to_target}

    paths = {name: run_path(name) for name in model["conditional_first_sales_years"]}
    comparisons = {}
    matched_paths = {"bear": "neither", "middle": "both_delayed_first_line", "bull": "both_timely"}
    for old_case, new_case in matched_paths.items():
        leg = paths[new_case]
        old_pe = old["paths"][old_case][1]
        bridge = {"normalize_pe_on_original_eps": old_eps[old_case] * (common_pe - old_pe),
                  "replace_old_earnings_at_common_pe": (base_eps - old_eps[old_case]) * common_pe,
                  "add_post_tki": leg["post_tki"]["total"], "add_first_line": leg["first_line"]["total"]}
        difference = leg["target_2031"] - old_target[old_case]
        assert abs(sum(bridge.values()) - difference) < 1e-8
        comparisons[old_case] = {"new_case": new_case, "delta_2031": difference,
                                 "pct": 100 * difference / old_target[old_case], "bridge": bridge}
    timely = paths["both_timely"]
    market_equivalent_2031 = old["price_hkd"] * (1 + model["discount_rate"]) ** years_to_target
    first_unit = timely["first_line"]["total"] / peak_first
    implied_peak = (market_equivalent_2031 - base - timely["post_tki"]["total"]) / first_unit
    assert abs(run_path("both_timely", first_peak=implied_peak)["equivalent_2026"] - old["price_hkd"]) < 1e-8
    delayed = paths["both_delayed_first_line"]
    delayed_rights = delayed["target_2031"] - base
    neutral_anchor_base = old_target["middle"] - delayed_rights
    root_growth = (neutral_anchor_base / (common_pe * old["eps_2028_hkd"])) ** (1 / old["growth_years"]) - 1
    neutral_anchored = {name: leg["target_2031"] - base + neutral_anchor_base for name, leg in paths.items()}
    factor = (1 + model["discount_rate"]) ** years_to_target
    neutral_changes = {}
    for old_case, new_case in matched_paths.items():
        old_pe = old["paths"][old_case][1]
        leg = paths[new_case]
        bridge = {"normalize_pe_on_original_eps": old_eps[old_case] * (common_pe - old_pe),
                  "replace_old_earnings_at_common_pe": neutral_anchor_base - old_eps[old_case] * common_pe,
                  "add_post_tki": leg["post_tki"]["total"], "add_first_line": leg["first_line"]["total"]}
        difference = neutral_anchored[new_case] - old_target[old_case]
        assert abs(sum(bridge.values()) - difference) < 1e-8
        neutral_changes[old_case] = {"target_2031": neutral_anchored[new_case],
                                     "equivalent_2026": neutral_anchored[new_case] / factor,
                                     "delta_2031": difference, "delta_2026": difference / factor,
                                     "delta_pct": 100 * difference / old_target[old_case], "bridge": bridge}
    neutral_implied_peak = (market_equivalent_2031 - neutral_anchor_base - timely["post_tki"]["total"]) / first_unit
    assert abs((neutral_anchor_base + timely["post_tki"]["total"] + first_unit * neutral_implied_peak) / factor - old["price_hkd"]) < 1e-8
    return {"as_of": data["as_of"], "target_date": model["target_date"], "old_exact": old_target,
            "old_pv_at_trial_rate": {k: v / (1+model["discount_rate"])**years_to_target for k, v in old_target.items()},
            "hkd_per_usd": hkd_per_usd, "years": years_to_target,
            "peak_bn_usd": {"post_tki": peak_narrow, "first_line": peak_first},
            "old_middle_anchored": {"base": neutral_anchor_base, "implied_residual_growth": root_growth,
                                    "targets": neutral_anchored, "paired_changes": neutral_changes,
                                    "required_timely_first_line_peak_bn_usd": neutral_implied_peak},
            "old_bear_earnings_25x": {"base": base, "paths": paths, "paired_changes": comparisons},
            "sensitivity": {
                "timely_grid": [{"discount": r, "royalty": y, "target_2031": run_path("both_timely", r, y)["target_2031"]}
                                for r in (0.08, 0.10, 0.12) for y in (0.10, 0.12, 0.14)],
                "common_base_by_pe": {str(pe): base_eps * pe for pe in (12, 25, 35)},
                "base_shift_if_remaining_earnings_follow_old_middle": old_eps["middle"] * common_pe - base,
                "milestone_100m_usd_paid_by_2031_after_tax": .1 * bn_usd_per_share * (1-model["cash_tax_rate"]),
                "timely_2031_hkd_per_first_line_peak_bn_usd": first_unit,
                "market_equivalent_target_hkd": market_equivalent_2031,
                "required_timely_first_line_peak_bn_usd": implied_peak,
                "market_test_max_accessible_bn_usd": first_line["market_bn_usd"] * first_line["accessible_licensed_fraction"],
                "conditional_max_at_accessible_market_2026": run_path("both_timely", first_peak=first_line["market_bn_usd"]*first_line["accessible_licensed_fraction"])["equivalent_2026"]},
            "unconditional_new_v50": None}


if __name__ == "__main__":
    inputs = Path(__file__).with_name("inputs.json")
    print(json.dumps(calculate(json.loads(inputs.read_text())), indent=2, ensure_ascii=False))
