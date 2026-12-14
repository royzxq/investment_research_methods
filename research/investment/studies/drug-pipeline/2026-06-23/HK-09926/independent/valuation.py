"""Independent historical SOTP. The model reads only this directory's operating inputs."""

import json
from collections import defaultdict
from copy import deepcopy
from pathlib import Path


def interpolate(start, end, weight):
    return start + (end - start) * weight


def core_business(data, case, distance):
    target = data["target_year"]
    tax = data["tax_rate"]
    rate = data["discount_rate"][case]
    product_sales = {}
    for name, product in data["products"].items():
        patients, price = product["patients_10000"], product["net_cny_10000"]
        product_sales[name] = interpolate(patients[1], patients[case], distance) * interpolate(price[1], price[case], distance)
    total = sum(product_sales.values())
    sales_start = data["domestic_start_proxy_2025"]
    annual = {}
    for offset, progress in enumerate(data["growth_progress_2026_to_2031"]):
        year = 2026 + offset
        step = offset / (target - 2026)
        sales = sales_start * (total / sales_start) ** progress
        margins = {}
        for key in ("gross_margin", "selling_cost", "admin_cost"):
            margins[key] = interpolate(data[key + "_2026"], data[key + "_2031"][case], step)
        rd = interpolate(data["group_rd_2026"], data["group_rd_2031"][case], step)
        ebit = sales * (margins["gross_margin"] - margins["selling_cost"] - margins["admin_cost"]) - rd
        reinvestment = interpolate(data["net_reinvestment_2026"], total * data["net_reinvestment_share_2031"][case], step)
        minority = sales * product_sales["派安普利"] / total * data["penpulimab_minority_share"] * data["penpulimab_after_tax_margin"]
        annual[year] = {"sales": sales, "group_rd": rd, "ebit": ebit, "reinvestment": reinvestment,
                        "minority": minority, "owner_fcf": ebit - max(0, ebit) * tax - reinvestment - minority}

    def factor(first_erosion_year):
        growth = data["post_2031_growth_to_2035"][case]
        decay = data["annual_decline_from_2039"][case]
        before_erosion = sum((1+growth)**min(y-target,4) / (1+rate)**(y-target)
                             for y in range(target + 1, first_erosion_year))
        peak = (1+growth)**4
        tail = peak * (1-decay) / (rate+decay) / (1+rate)**(first_erosion_year-1-target)
        return before_erosion + tail

    cad_share = product_sales["卡度尼利三项国内已批"] / total
    multiplier = cad_share * factor(2037) + (1-cad_share) * factor(2039)
    return product_sales, annual, annual[target]["owner_fcf"] * multiplier, multiplier


def named_pipelines(data, case):
    result = {}
    ramp = data["project_ramp"]
    life = data["full_project_life"]
    tail = data["project_tail"]
    for asset in data["research_projects"]:
        run_rate = asset["mature_cash_if_success"][case] * asset["realization"][case]
        flows = {}
        for age in range(life + len(tail)):
            factor = ramp[min(age, len(ramp)-1)] if age < life else tail[age-life]
            year = asset["launch"]+age
            if "erosion_from" in asset and year >= asset["erosion_from"]:
                ceiling = (1-data["annual_decline_from_2039"][case]) ** (year-asset["erosion_from"]+1)
                factor = min(ceiling, factor)
            flows[year] = run_rate * factor
        result[asset["name"]] = flows
    return result


def licensed_cash(data, case):
    lic = data["royalty"]
    first_yr, tail = lic["last_full_year"], lic["tail"]
    usd_bn_to_yi_cny = 10 * data["cny_per_usd"]
    usd_conversion = usd_bn_to_yi_cny * (1-data["tax_rate"])
    net_share = lic["rate"][case] * (1-lic["incremental_fulfilment_rate"]) * usd_conversion

    def sales(start, peak):
        if start is None:
            return {}
        by_year = {}
        for year in range(start, first_yr+len(tail)+1):
            erosion = 1 if year <= first_yr else tail[year-first_yr-1]
            by_year[year] = peak * lic["ramp"][min(year-start,len(lic["ramp"])-1)] * erosion
        return by_year

    lung, milestones = defaultdict(float), defaultdict(float)
    path_values = {}
    for path in lic["joint_lung_paths"]:
        weight = path["weight"][case]
        narrow = sales(path["post_tki"], lic["post_tki_peak_usd_bn"])
        broad = sales(path["frontline"], lic["frontline_peak_usd_bn"])
        flows, payments = {}, defaultdict(float)
        for year in sorted(narrow.keys() | broad.keys()):
            flows[year] = net_share * (narrow.get(year, 0) + broad.get(year, 0))
            lung[year] += weight * flows[year]
        if flows:
            payments[min(flows)] += lic["first_launch_milestone_usd_bn"][case] * usd_conversion
        crossing = [y for y,v in broad.items() if v >= lic["illustrative_sales_trigger_usd_bn"]]
        if crossing:
            payments[min(crossing)] += lic["sales_milestone_usd_bn"][case] * usd_conversion
        for year, amount in payments.items():
            milestones[year] += weight * amount
        path_values[path["name"]] = flows
    assert abs(sum(p["weight"][case] for p in lic["joint_lung_paths"])-1) < 1e-10
    non_lung = {y: v * net_share * lic["non_lung_probability"][case]
                for y,v in sales(lic["non_lung_first_sale"],lic["non_lung_peak_usd_bn"][case]).items()}
    return {"海外肺癌提成": lung, "海外非肺癌提成": non_lung, "海外或有里程碑": milestones}, path_values


def estimate(data, case, distance=None):
    target = data["target_year"]
    rate = data["discount_rate"][case]
    if distance is None:
        distance = data["volume_price_distance_from_central"]
    unit = 1e8 / data["shares"] / data["cny_per_hkd"]
    sales, annual, core, factor = core_business(data, case, distance)
    pipelines = named_pipelines(data, case)
    overseas, paths = licensed_cash(data, case)
    supply = {y: data["supply_service_incremental_annual_cash"][case] for y in range(2026,data["service_end_year"]+1)}

    def value(flows):
        return sum(cash / (1+rate)**max(y-target,0) for y,cash in flows.items())

    net_fulfilment = data["opening_deferred_revenue"] * data["reserved_fulfilment_cost_fraction"][case]
    opening = data["opening_net_cash"] - net_fulfilment
    stake = data["summit_shares"] * data["summit_usd_share_reference"] * data["cny_per_usd"] / 1e8 * data["summit_realizable_fraction"][case]
    pieces = {
        "国内已上市业务（2032年起）": core,
        "期初净金融资产扣预收履约准备": opening,
        "国内经营及集团研发2026–31留存": sum(a["owner_fcf"] for a in annual.values()),
        "已签济川固定款": data["jumpcan_net_cash_once"][case],
        "供货服务等增量现金": value(supply),
        "Summit股权": stake,
        "国内及其他在研项目": sum(value(f) for f in pipelines.values()),
        **{key: value(flows) for key,flows in overseas.items()}
    }
    running = opening
    for year, row in annual.items():
        pipeline_cash = sum(f.get(year,0) for f in pipelines.values())
        overseas_cash = sum(f.get(year,0) for f in overseas.values())
        extra = data["jumpcan_net_cash_once"][case] if year == 2026 else 0
        running += row["owner_fcf"] + pipeline_cash + overseas_cash + supply[year] + extra
        row.update({"pipeline_cash": pipeline_cash, "licensed_cash": overseas_cash, "net_cash_ex_stake": running})
    later = {**pipelines, **overseas, "供货": supply}
    check = running + stake + core + sum(value({y:v for y,v in flows.items() if y>target}) for flows in later.values())
    assert abs(check-sum(pieces.values())) < 1e-7
    return {"target_hkd": sum(pieces.values()) * unit, "hkd_per_yi_cny":unit,
            "value_hkd_by_component":{k:v*unit for k,v in pieces.items()},
            "pipeline_hkd":{k:value(v)*unit for k,v in pipelines.items()},
            "lung_path_hkd_ex_milestones":{k:value(v)*unit for k,v in paths.items()},
            "china_sales_2031_yi": sales, "annual_yi_cny":annual,
            "core_post2031_cash_multiple":factor, "min_year_end_net_cash_ex_stake":min(a["net_cash_ex_stake"] for a in annual.values())}


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("inputs.json").read_text())
    result = {name:estimate(data,i) for i,name in enumerate(("cautious","central","constructive"))}
    one_at_a_time = {}
    for factor in (0.85, 1.15):
        adjusted = deepcopy(data)
        for product in adjusted["products"].values():
            product["patients_10000"][1] *= factor
        one_at_a_time[f"domestic_volume_{factor:.2f}"] = estimate(adjusted,1)["target_hkd"]
    for rd in (14.8,18.8):
        adjusted = deepcopy(data)
        adjusted["group_rd_2031"][1] = rd
        one_at_a_time[f"rd_2031_{rd}"] = estimate(adjusted,1)["target_hkd"]
    result["central_one_at_a_time"] = one_at_a_time
    failed_cash = {}
    cumulative_project_receipts = 0
    for year, row in result["cautious"]["annual_yi_cny"].items():
        cumulative_project_receipts += row["licensed_cash"] + row["pipeline_cash"]
        failed_cash[year] = row["net_cash_ex_stake"] - cumulative_project_receipts
    result["cautious_no_new_pipeline_or_overseas_receipts_net_cash_yi_cny"] = failed_cash
    print(json.dumps(result,ensure_ascii=False,indent=2))
