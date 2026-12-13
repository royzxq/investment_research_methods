"""Reproduce this dated check. Does not start a model or publish results."""
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT))
from scripts import investment_weekly_feedback as weekly
from scripts import investment_event_window as window
from scripts import investment_valuation_reconcile as valuation
from scripts import research_runner as runner

PREFIX = "investment-2026-12-13-"
ISOLATED = ROOT / "output/dual-stock-20261213"


def check():
    weekly_path = ROOT / "research/investment/weekly/2026-12-13/evidence" / (PREFIX+"weekly-feedback-r2.json")
    prior = json.loads(weekly_path.read_bytes())
    lo = datetime.fromisoformat(prior["after_exclusive"])
    hi = datetime.fromisoformat(prior["through_inclusive"])
    archive = weekly.collect(ROOT, lo, hi)
    for key in ("groups","entry_eligibility_diff","different_groups","comparable_groups",
                "new_reports","new_forecasts","review_records","gaps"):
        assert archive[key] == prior[key], key
    reviews = archive["control_reviews"]
    assert len(reviews) == 21 and archive["add_eligibility_diff"] == 3
    cmb, = [r for r in reviews if r["security"]=="SH-600036"]
    assert cmb["eligibility_flips"] == ["entry"] and set(cmb["different_scopes"]) == {"entry", "holding"}
    assert all(r["baseline"] for r in cmb["evidence"])
    assert not any(r["security"]=="HK-01810" for r in reviews)
    times = [hi.isoformat(), (ISOLATED/"cutoff.txt").read_text().strip()]
    event = dict(scheduled_at="2026-12-15T10:00:00+08:00", event_id="CN-NBS-20261215")
    cases = [window.evaluate(**event, as_of=t, company="HK-01810", exposure="material",
                             basis="手机与汽车销售影响存货回收。固定同一份可用预案，仅比较时点。", plan="ready")
             for t in times]
    cases.append(window.evaluate(**event, as_of=times[1], company="SH-600036",
                                 exposure="unknown", basis="单月社零向招行借款人实际信用损失的传导程度待核"))
    assert [x["restriction"] for x in cases] == ["not_triggered","freeze","retain_pending_evidence"]
    assert all(not x["automatic_release"] for x in cases)
    inputs = HERE / (PREFIX + "reconciliation-cases.json")
    results = valuation.reconcile(valuation.load_json(inputs))
    rev, hold, assets = results["cases"]
    assert (rev["status"], hold["status"], assets["status"]) == ("mismatch","mismatch","possible_overlap")
    assert round(float(rev["implied_ratio"]),2) == 2.10
    assert round(float(hold["required_profit"]),2) == 316.02
    assert assets["duplicate_amount"] is None
    # An ongoing v11 investigation uses the original prompt, even after upgrading the runner.
    batches = []
    for name in ("mainpair","deepseek"):
        root = ISOLATED / name
        run = Path((root/"run.path").read_text().strip())
        _,_,_,frozen = runner.verify_prepared(run, (run/"request.json").read_bytes(), root, include_supplement=True)
        assert all(f["review_guidance"] is None for f in frozen.values())
        batches.append(dict(batch=run.name, preceding_v11_prompts_verified=len(frozen)))
    return dict(diagnostic_only=True, prior_sha256=sha256(weekly_path.read_bytes()).hexdigest(),
                old_group_totals_unchanged=True, reports=archive["new_reports"],
                comparable=archive["comparable_groups"], scopes=archive["different_groups"],
                entry_flips=archive["entry_eligibility_diff"], add_flips=archive["add_eligibility_diff"],
                both_flips=sum(len(x["eligibility_flips"])==2 for x in reviews),
                distinct_disagreement_groups=len(reviews), cmb_review=cmb,
                calendar=cases, calculations=results["cases"], preserved=batches)


if __name__ == "__main__":
    print(json.dumps(check(), default=valuation.json_number, ensure_ascii=False, allow_nan=False, indent=2))
