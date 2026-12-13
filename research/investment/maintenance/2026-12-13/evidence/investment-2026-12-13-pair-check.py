"""Check local study inputs and five archived outputs. Does not call or promote a model."""
import json
import re
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
BASE = REPO / "output/dual-stock-20261213"
DAY = "2026-12-13"
PREFIX = "investment-" + DAY + "-"
STOCKS = {"SH-600036": ("2026-12-11", "dividend", 3.2251),
          "HK-01810": ("2026-12-09", "non_dividend", -1.5173)}


def read(p):
    return json.loads(p.read_bytes())


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def verify(root, ref):
    p = root / ref["path"]
    assert digest(p) == ref["sha256"], p
    return p


def collect(tag):
    batch = Path((BASE / tag / "run.path").read_text().strip())
    snap = batch / "framework-snapshot"
    m = read(snap / "manifest.json")
    verify(snap, m["execution_plan"])
    batches = read(batch / "request.json")
    assert digest(batch / "request.json") == read(snap / "execution-plan.json")["request_sha256"]
    assert batches["valuation_date"] == DAY
    assert m["schema_version"] == "stock-framework-snapshot/v4"
    methods = {k: digest(verify(snap, v)) for k, v in m["frameworks"].items()}
    assert len(methods) == 8
    maintenance = m["maintenance"]
    h = verify(snap, maintenance["handoff"])
    assert digest(h) == digest(REPO / "research/investment/weekly" / DAY / (PREFIX + "handoff-r2.json"))
    for item in maintenance["sources"]:
        verify(snap, item)
    for ref in m["research_baselines"].values():
        if ref:
            assert digest(verify(snap, ref)) == digest(REPO / ref["original_path"])
    packs = {}
    for t in batches["tasks"]:
        sid = t["task_id"]
        route = t["data_pack_meta"]["research_route"]
        date, strategy, spread = STOCKS[sid]
        assert route["strategy"] == strategy and route["status"] == "classified"
        assert abs(route["spread_pp"]-spread) < 1e-6
        assert route["comparison"] == ">" and (spread > route["threshold_pp"]) == (strategy == "dividend")
        assert route["government_10y"]["as_of"] == "2026-12-11"
        packs[sid] = dict(sha256=digest(verify(batch, t["data_pack"])), strategy=strategy, spread_pp=spread)
    assert set(packs) == set(STOCKS)
    return dict(batch=batch.name, created=batches["created_at"], methods=methods, packs=packs,
                maintenance_hash=digest(h), source_count=len(maintenance["sources"]),
                prior={k: v and v["sha256"] for k,v in m["research_baselines"].items()},
                launch_records=len(list((batch / "execution").glob("*/*/launched.json"))),
                accepted_records=len(list((batch / "execution").glob("*/*/accepted.json"))))


def compare():
    pair = collect("mainpair")
    dsh = collect("deepseek")
    for name in ("methods","packs","maintenance_hash","created","source_count"):
        assert pair[name] == dsh[name], name
    assert all(pair["prior"][k]==v for k,v in dsh["prior"].items())
    assert pair["prior"]["SH-600036/grok"] is None
    frozen = HERE / (PREFIX + "fixed-inputs.py")
    output = subprocess.check_output([sys.executable, "-B", str(frozen)])
    assert json.loads(output) == read(frozen.with_suffix(".json"))
    result = json.loads(output)
    b = result["SH600036"]
    x = result["HK01810"]
    assert 0 < result["calendar_hours"] <= 48
    assert b["payout_stress"]["stressed_limit_for_35pct"] < .08 < b["payout_stress"]["limit_for_35pct"]
    assert b["v_at_ke"]["0.12"] < b["close"] < b["v_at_ke"]["0.115"]
    assert x["required_hold_margin"] > x["implied_new_segment_ebit_margin"] > .01
    assert x["scenarios"][1]["adjusted"] < x["close"] < x["scenarios"][2]["adjusted"]
    assert all(s["required_nopat_to_preserve_base"]>x["full_year_nopat"]
               for k,s in x["discount_rate_stress"].items() if float(k)>.1)
    checks = {"SH-600036/codex": (50.92,37.26,50.92),
              "SH-600036/dsh": (43.87,34.36,49.14),
              "HK-01810/codex": (15.354,10.426,13.374),
              "HK-01810/dsh": (14.454,10.762,21.835),
              "HK-01810/grok": (16.250,12.219,16.250)}
    old = {}
    for key, vals in checks.items():
        sid, gen = key.split("/")
        date = STOCKS[sid][0]
        folder = REPO / "research/investment/companies" / date / sid
        mp = folder / ("investment-" + sid[3:] + "-" + date + "-price-map-" + gen + ".json")
        data = read(mp)
        report = REPO / data["meta"]["report_path"]
        assert digest(report) == pair["prior"][key]
        pm = data["price_map"]
        t1 = pm["t1"]["price_condition"]
        if t1.startswith("接近V50"):
            mapped = pm["v50"]["high" if "上沿" in t1 else "base"]
        else:
            mapped = float(re.search(r"≥([0-9.]+)",t1)[1])
        assert (pm["v50"]["base"], pm["p1"]["base"], mapped) == vals
        states = [data["research_controls"][k]["status"] for k in ("entry","add","holding")]
        expected = ["eligible","blocked","normal"] if key=="SH-600036/dsh" else ["blocked","blocked","review_required"]
        assert states == expected
        old[key] = dict(valuation_date=date, report_sha256=digest(report), map_sha256=digest(mp),
                        v50=pm["v50"], p1=pm["p1"]["base"], t1=t1, control_states=states)
    links = 0
    for doc in HERE.parent.glob(PREFIX+"*-codex.md"):
        for target in re.findall(r"\]\(([^)]+)\)",doc.read_text()):
            if target.startswith(("http://","https://","#")):
                continue
            assert (doc.parent / target.split("#")[0]).exists(), (doc,target)
            links += 1
    return dict(status="local_replay_only", historical=old, pair=pair, independent=dsh,
                local_links=links, replay_sha256=digest(frozen.with_suffix(".json")))


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2, ensure_ascii=False, allow_nan=False))
