#!/usr/bin/env python3
"""Offline, isolated reconstruction of 600988's 2026-11-12 r2 valuation.

All monetary aggregates are CNY 100 million (亿元), shares 100 million (亿股),
gold output tonnes, unit prices CNY/gram. This is NOT a production price map.
Run with the repository's myenv/bin/python. Only writes alongside this file.
"""
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import csv
import hashlib
import json

HERE = Path(__file__).resolve().parent
D = Decimal
N = D("22.11313909")
NET_PROCEEDS_HKD = D("91.8")
FX = D("0.85643")
COMPENSATION_RESERVE = D("0.7805")
NET_PROCEEDS_CNY = NET_PROCEEDS_HKD * FX
Q_MAX_DIAGNOSTIC = NET_PROCEEDS_CNY - COMPENSATION_RESERVE
ORIGINAL_MARKET_PRICE = D("39.30")  # 2026-11-11; no current market lookup.
FIELDS = ["tonnes", "gold_price", "unit_cost", "other_revenue", "other_gross", "revenue_tax", "opex", "finance", "income_tax", "parent_share", "pe"]
ROWS = {
    "codex": [
        ["12", "850", "430", "15", "3", ".075", "7", "1.5", ".35", ".80", "12"],
        ["13", "900", "420", "16.5", "4", ".075", "6.8", "1", ".34", ".82", "15"],
        ["14.7", "1000", "400", "18", "5", ".08", "7", "1", ".33", ".82", "18"],
    ],
    "dsh": [
        ["12.5", "800", "425", "16", "5", ".08", "7.8", "0", ".35", ".81", "12"],
        ["13.5", "845", "405", "17", "6", ".075", "7.5", "0", ".345", ".815", "15"],
        ["15", "900", "385", "18", "7", ".072", "7.3", "0", ".34", ".82", "18"],
    ],
}
DISCOUNTS = {
    "codex": dict(zip(["d_base", "r_chip", "r_v5", "r_gov", "r_terminal"], map(D, [".20", ".03", ".12", "0", "0"]))),
    "dsh": dict(zip(["d_base", "r_chip", "r_v5", "r_gov", "r_terminal"], map(D, [".20", ".02", ".16", "0", "0"]))),
}
NAMES = ["low", "base", "high"]


def cents(x):
    return x.quantize(D(".01"), rounding=ROUND_HALF_UP)


def factor(model):
    value = D(1)
    for discount in DISCOUNTS[model].values():
        value *= 1 - discount
    return value


def calculate(row, capital_adjustment, discount_factor):
    revenue = row["tonnes"] * row["gold_price"] / 100 + row["other_revenue"]
    gross = row["tonnes"] * (row["gold_price"] - row["unit_cost"]) / 100 + row["other_gross"]
    pretax = gross - revenue * row["revenue_tax"] - row["opex"] - row["finance"]
    parent_profit = pretax * (1 - row["income_tax"]) * row["parent_share"]
    operating_equity = parent_profit * row["pe"]
    v50 = (operating_equity + capital_adjustment) / N
    return {
        "revenue_cny_100m": revenue, "gross_cny_100m": gross,
        "pretax_profit_cny_100m": pretax, "parent_profit_cny_100m": parent_profit,
        "operating_equity_cny_100m": operating_equity,
        "capital_adjustment_cny_100m": capital_adjustment,
        "v50_unrounded": v50, "v50_display": cents(v50),
        "p1_unrounded": v50 * discount_factor, "p1_display": cents(v50 * discount_factor),
    }


def serializable(value):
    if isinstance(value, D):
        return float(value)
    if isinstance(value, dict):
        return {k: serializable(v) for k, v in value.items()}
    if isinstance(value, list):
        return [serializable(v) for v in value]
    return value


def main():
    manifest = json.loads((HERE / "manifest.json").read_text())
    checks = []
    for entry in manifest["files"]:
        assert hashlib.sha256((HERE / entry["frozen_relative_path"]).read_bytes()).hexdigest() == entry["sha256"]
        if "publication_date" in entry:
            assert entry["publication_date"] <= "2026-11-12"
        if "excerpts_relative_path" in entry:
            assert hashlib.sha256((HERE / entry["excerpts_relative_path"]).read_bytes()).hexdigest() == entry["excerpts_sha256"]
    checks.append("11 frozen original files and 6 source extracts match SHA-256; all disclosure dates <= valuation date")
    assert D("16.63911378") + D("5.47402531") == N
    assert D("19.00411178") + D("3.10902731") == N
    assert NET_PROCEEDS_CNY == D("78.620274") and Q_MAX_DIAGNOSTIC == D("77.839774")
    assert factor("codex") == D(".68288") and factor("dsh") == D(".65856")
    checks.append("share count, HKD/CNY direction, compensation reserve and all five original discounts reconcile")
    cash_reconcile = D("67.027095289") + D("31.1653586177") - D("40.3886142426") - D("11.4948497845") - D("2.0818421051")
    assert cash_reconcile == D("44.2271477745")
    checks.append("9M cash-flow statement reconciles; 9M OCF and paid capex are not added/deducted a second time")

    inputs, original = {}, {}
    for model in ROWS:
        inputs[model] = {name: dict(zip(FIELDS, map(D, row))) for name, row in zip(NAMES, ROWS[model])}
        capital = Q_MAX_DIAGNOSTIC if model == "codex" else D(0)
        raw_map = json.loads((HERE / "inputs" / f"{model}-price-map.json").read_text())
        values = {name: calculate(row, capital, factor(model)) for name, row in inputs[model].items()}
        for name in NAMES:
            assert values[name]["v50_display"] == D(str(raw_map["price_map"]["v50"][name]))
        assert values["base"]["p1_display"] == D(str(raw_map["price_map"]["p1"]["base"]))
        if model == "codex":
            for name in ["low", "high"]:
                assert values[name]["p1_display"] == D(str(raw_map["price_map"]["p1"][name]))
        assert raw_map["price_map"]["mode"] == "frozen"
        original[model] = {
            "discounts": DISCOUNTS[model], "discount_factor": factor(model), "scenarios": values,
            "p1_interval_status": "original quoted interval" if model == "codex" else "low/high are original sensitivity only; official map has base only",
            "original_controls_unchanged": raw_map["research_controls"],
            "original_mode": raw_map["price_map"]["mode"],
        }
    checks.append("both r2 maps fully reconstructed to displayed precision, including Codex P1 interval and DSH base-only scope")
    codex_equivalent_pe = {
        name: inputs["codex"][name]["pe"] + Q_MAX_DIAGNOSTIC / original["codex"]["scenarios"][name]["parent_profit_cny_100m"]
        for name in NAMES
    }
    for name in NAMES:
        profit = original["codex"]["scenarios"][name]["parent_profit_cny_100m"]
        encoded = profit * codex_equivalent_pe[name] / N
        assert abs(encoded - original["codex"]["scenarios"][name]["v50_unrounded"]) < D("1e-20")
    checks.append("old equivalent PE encoding equals explicit operating PE + capital bridge; representation correction has zero price delta")

    # q is a diagnostic net capital value, not verified free cash or a chosen fair value.
    # K = Q_MAX_DIAGNOSTIC - q. Commitments below are stale magnitude anchors only.
    anchors = [
        ("q_zero_original_dsh", D(0), "zero contribution is an unproven endpoint, not a default conservative fact"),
        ("q_10", D(10), "diagnostic"), ("q_20", D(20), "diagnostic"),
        ("reserve_50pct_planned_overseas_proceeds", Q_MAX_DIAGNOSTIC - NET_PROCEEDS_CNY * D(".5"), "assume all overseas 50% budget is required for already-valued output; NOT established"),
        ("q_40", D(40), "diagnostic"), ("q_60", D(60), "diagnostic"),
        ("reserve_h1_all_commitments", Q_MAX_DIAGNOSTIC - D("7.011705595"), "6/30 capital+investment commitment magnitude only; NOT verified unpaid at 11/12"),
        ("reserve_h1_capital_commitments", Q_MAX_DIAGNOSTIC - D("4.369125595"), "6/30 capital commitment magnitude only; NOT verified unpaid at 11/12"),
        ("q_full_original_codex", Q_MAX_DIAGNOSTIC, "full net contribution is conditional on no unaccounted required investment/uses, NOT verified free cash"),
    ]
    cases, flat = [], []
    for label, q, meaning in anchors:
        record = {"case": label, "q_cny_100m": q, "K_cny_100m": Q_MAX_DIAGNOSTIC - q, "status": meaning, "models": {}}
        for model in inputs:
            record["models"][model] = {name: calculate(row, q, factor(model)) for name, row in inputs[model].items()}
            for name, v in record["models"][model].items():
                flat.append({"case": label, "model": model, "scenario": name, "q_cny_100m": q, "K_cny_100m": Q_MAX_DIAGNOSTIC-q, "v50": v["v50_display"], "p1": v["p1_display"], "status": meaning})
        cases.append(record)

    dsh_base = original["dsh"]["scenarios"]["base"]
    codex_base = original["codex"]["scenarios"]["base"]
    same_cash_dsh = calculate(inputs["dsh"]["base"], Q_MAX_DIAGNOSTIC, factor("dsh"))
    dsh_full_cash_before_reserve = calculate(inputs["dsh"]["base"], NET_PROCEEDS_CNY, factor("dsh"))
    same_cash_op_codex_discount_dsh = calculate(inputs["codex"]["base"], Q_MAX_DIAGNOSTIC, factor("dsh"))
    decomposition = {
        "path": "DSH original -> add q=77.839774 with DSH assumptions/discounts -> switch to Codex operating assumptions -> switch to Codex discounts; diagnostic attribution only",
        "v50_cash_delta": Q_MAX_DIAGNOSTIC / N,
        "v50_operating_delta": codex_base["v50_unrounded"] - same_cash_dsh["v50_unrounded"],
        "v50_total_delta": codex_base["v50_unrounded"] - dsh_base["v50_unrounded"],
        "p1_cash_delta": same_cash_dsh["p1_unrounded"] - dsh_base["p1_unrounded"],
        "p1_operating_delta": same_cash_op_codex_discount_dsh["p1_unrounded"] - same_cash_dsh["p1_unrounded"],
        "p1_discount_delta": codex_base["p1_unrounded"] - same_cash_op_codex_discount_dsh["p1_unrounded"],
        "p1_total_delta": codex_base["p1_unrounded"] - dsh_base["p1_unrounded"],
    }
    assert abs(sum(decomposition[k] for k in ["p1_cash_delta", "p1_operating_delta", "p1_discount_delta"]) - decomposition["p1_total_delta"]) < D("1e-20")
    checks.append("sequential attribution reconciles exactly; path and interactions disclosed")
    op_waterfall = []
    prior_row = dict(inputs["dsh"]["base"])
    groups = [
        ("gold_price", ["gold_price"]), ("production", ["tonnes"]),
        ("unit_cost", ["unit_cost"]), ("other_revenue", ["other_revenue"]),
        ("other_gross", ["other_gross"]), ("revenue_tax", ["revenue_tax"]),
        ("operating_and_financing_expenses", ["opex", "finance"]),
        ("income_tax", ["income_tax"]), ("parent_share", ["parent_share"]), ("pe", ["pe"]),
    ]
    for label, fields in groups:
        next_row = {**prior_row, **{key: inputs["codex"]["base"][key] for key in fields}}
        before = calculate(prior_row, D(0), factor("dsh"))
        after = calculate(next_row, D(0), factor("dsh"))
        op_waterfall.append({"parameter_group": label, "before": {k: prior_row[k] for k in fields}, "after": {k: next_row[k] for k in fields}, "v50_delta": after["v50_unrounded"]-before["v50_unrounded"], "p1_delta_at_dsh_discounts": after["p1_unrounded"]-before["p1_unrounded"]})
        prior_row = next_row
    assert abs(sum(row["v50_delta"] for row in op_waterfall)-decomposition["v50_operating_delta"]) < D("1e-20")
    checks.append("operating assumption waterfall reconciles; finance grouped with operating expenses to avoid artificial classification effects")
    sensitivities = {}
    for model in inputs:
        base = inputs[model]["base"]
        q_original = Q_MAX_DIAGNOSTIC if model == "codex" else D(0)
        dp_gold100 = base["tonnes"] * (1-base["revenue_tax"]) * (1-base["income_tax"]) * base["parent_share"]
        dv_pe1 = original[model]["scenarios"]["base"]["parent_profit_cny_100m"] / N
        sensitivities[model] = {
            "per_10_cny_100m_capital_v50": D(10)/N,
            "per_10_cny_100m_capital_p1": D(10)/N*factor(model),
            "per_100_cny_gram_gold_price_v50": dp_gold100*base["pe"]/N,
            "per_100_cny_gram_gold_price_p1": dp_gold100*base["pe"]/N*factor(model),
            "per_1x_pe_v50": dv_pe1, "per_1x_pe_p1": dv_pe1*factor(model),
            "pe_12_15_18_at_original_capital": {
                str(pe): calculate({**base, "pe": D(pe)}, q_original, factor(model)) for pe in [12,15,18]
            },
            "rv5_zero_diagnostic_not_adopted_p1": original[model]["scenarios"]["base"]["v50_unrounded"] * factor(model)/(1-DISCOUNTS[model]["r_v5"]),
        }
    dsh_rv5_12 = D(".8")*D(".98")*D(".88")
    sensitivities["dsh"]["rv5_16_to_12_original_capital_p1"] = dsh_base["v50_unrounded"]*dsh_rv5_12
    sensitivities["dsh"]["rv5_16_to_12_original_capital_delta"] = dsh_base["v50_unrounded"]*(dsh_rv5_12-factor("dsh"))
    # Market reverse checks use A-price-equivalent equity, NOT combined traded A+H capitalization.
    reverse = {"market_date": "2026-11-11", "price_a_cny": ORIGINAL_MARKET_PRICE, "a_price_equivalent_equity_cny_100m": ORIGINAL_MARKET_PRICE*N, "combined_a_h_market_cap": None, "cash_cases": {}}
    for label,q,_ in [anchors[0],anchors[-1]]:
        required_profit = (ORIGINAL_MARKET_PRICE*N-q)/15
        base = inputs["codex"]["base"]
        sensitivity_per_one = base["tonnes"]/100*(1-base["revenue_tax"])*(1-base["income_tax"])*base["parent_share"]
        required_gold = base["gold_price"] + (required_profit-codex_base["parent_profit_cny_100m"])/sensitivity_per_one
        reverse["cash_cases"][label] = {"required_parent_profit_at_15pe_cny_100m": required_profit, "codex_other_inputs_fixed_required_gold_price_cny_gram": required_gold}
    checks.append("reverse-price check uses only original 11/11 A-share price; no current quotes or new company data")
    result = {
        "schema": "isolated-targeted-valuation-review/1", "production_compatible": False,
        "stock_code": "600988", "valuation_date": "2026-11-12", "data_pack_sha256": next(x["sha256"] for x in manifest["files"] if x["frozen_relative_path"]=="inputs/data-pack.md"),
        "latest_source": "codex-r2 and dsh-r2; actual publication selection, not unsuffixed filename latest",
        "units": {"money": "CNY 100 million", "shares": "100 million", "price": "CNY/share"},
        "constants": {"shares": N, "net_proceeds_hkd_100m": NET_PROCEEDS_HKD, "hkd_cny": FX, "net_proceeds_cny_100m": NET_PROCEEDS_CNY, "compensation_reserve_cny_100m": COMPENSATION_RESERVE, "q_max_diagnostic_cny_100m": Q_MAX_DIAGNOSTIC},
        "formula": "profit=[tonnes*(gold_price-unit_cost)/100+other_gross-(tonnes*gold_price/100+other_revenue)*revenue_tax-opex-finance]*(1-income_tax)*parent_share; V50=(profit*PE+q)/shares; P1=V50*product(1-discount)",
        "operating_inputs_unchanged": inputs, "original": original,
        "deterministic_corrections": {
            "codex_equivalent_pe_replaced_by_true_operating_pe_plus_explicit_capital": codex_equivalent_pe,
            "codex_v50_delta": 0, "codex_p1_delta": 0,
            "dsh_withdraw_unsupported_all_technical_upgrade_financed_by_october_raise_claim": True,
            "dsh_unique_corrected_v50": None, "dsh_unique_corrected_p1": None,
            "official_base_price_delta_from_certain_numeric_error": 0,
            "dsh_old_full_cash_sensitivity_arithmetic_correction": {
                "old_report_v50": 20.96, "old_report_p1": 13.81,
                "same_gross_cash_recomputed": dsh_full_cash_before_reserve,
                "same_compensation_reserve_as_codex_conditional": same_cash_dsh,
                "scope": "sensitivity only; original official base P1 11.46 is unaffected; compensation reserve is a harmonized assumption, not observed payment",
            },
            "explanation": "Deterministic evidence/encoding correction is not proof of free cash value. Numerical adoption remains conditional.",
        },
        "adoptable_p1": {"codex": None, "dsh": None},
        "conditional_capital_cases": cases, "cross_model_decomposition": decomposition,
        "operating_assumption_waterfall_dsh_to_codex": op_waterfall,
        "sensitivities_not_new_forecasts": sensitivities,
        "reverse_pe_diagnostic_not_dcf": reverse,
        "unresolved": [
            "11/12 actual post-issue cash, final issue costs/FX, paid compensation and parent ownership/restrictions",
            "mine-by-mine budget and remaining cost to achieve original 2027 production, separating existing funded projects, incremental capital and maintenance",
            "rolling 6/30 commitments through 9/30 and 11/12 to avoid deducting already-paid capex twice",
            "remaining old IPO cash use and old cash/assets/debt treatment already implicit in net-profit PE",
            "independent loss calibration for r_v5 beyond lower gold-price assumptions and PE; no mechanical discount removal",
            "mine-life and sustaining/growth capex schedule needed for a defensible DCF; 12/15/18 PE remains original research judgment",
        ],
        "control_policy": "retain original frozen mode and all entry/add/holding constraints; isolated diagnostics do not reopen any gate",
        "diagnostic_interval_warning": "q in 0..77.839774 is a diagnostic parameter interval, NOT a confidence interval or credible fair-value bound; neither endpoint is verified. K may exceed this interval in adverse cases; new assets omitted from operating PE could also add value.",
        "checks_passed": checks,
    }
    (HERE / "results.json").write_text(json.dumps(serializable(result), ensure_ascii=False, indent=2)+"\n")
    with (HERE / "conditional_capital_table.csv").open("w", newline="") as handle:
        writer=csv.DictWriter(handle, fieldnames=list(flat[0]))
        writer.writeheader(); writer.writerows(flat)
    print(json.dumps(serializable({"checks": len(checks), "original_base": {m: original[m]["scenarios"]["base"] for m in original}, "decomposition": decomposition, "sensitivity_per_10_yi": {m: sensitivities[m]["per_10_cny_100m_capital_p1"] for m in sensitivities}}),ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
