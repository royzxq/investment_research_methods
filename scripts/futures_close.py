"""Local after-close research. Keep dated attempts, actual detection times and original windows."""
from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

try:
    from . import futures_continuity as continuity, futures_coverage as coverage
    from . import futures_handoff as handoff, futures_refresh as refresh
    from .dividend_data import request_rows
except ImportError:
    import futures_continuity as continuity, futures_coverage as coverage
    import futures_handoff as handoff, futures_refresh as refresh
    from dividend_data import request_rows

ROOT = Path(__file__).resolve().parents[1]
ZONE = coverage.ZONE


def calendar(first, last):
    import os
    days = {}
    for venue in sorted(set(coverage.VENUES.values())):
        rows = request_rows(os.environ.get("TUSHARE_TOKEN"), "trade_cal",
                            dict(exchange=venue, start_date=first, end_date=last),
                            fields="exchange,cal_date,is_open")
        days[venue] = coverage.sessions(rows, venue, first, last)
    return days


def baseline(root, published, store, day):
    """Consume only actual published manifests, using a matching effective method locally."""
    def commit(folder, ref):
        return subprocess.check_output(["git", "-C", str(folder), "rev-parse", "--verify", ref],
                                       text=True, stderr=subprocess.DEVNULL).strip()
    head = commit(published, "HEAD")
    if head != commit(root, "origin/main"):
        raise ValueError("published_checkout_not_origin_main")
    method = handoff.method_fingerprint(root)["sha256"]
    if method != handoff.method_fingerprint(published)["sha256"]:
        raise ValueError("effective_rules_or_calculation_dependency_mismatch")
    result = dict(commit=head, effective_method=method, published={}, missing=[])
    manifests = set()
    for kind in ("market-research", "execution-audit", "change-decision"):
        resolved = handoff.resolve(published, day, scope="published", kind=kind)
        if resolved["status"] == "missing":
            result["missing"].append(kind)
            continue
        manifest = resolved["manifest"]
        result["published"][kind] = dict(path=manifest, sha256=resolved["manifest_sha256"])
        if manifest not in manifests:
            continuity.publish(published, store, manifest=manifest, producer="weekly")
            manifests.add(manifest)
    return result


def load_attempts(store, day):
    return [continuity.read_json(p) for p in sorted((store / "close" / day).glob("*.json"))]


def record(store, attempt):
    now = datetime.now(ZONE)
    path = store / "close" / attempt["day"] / (now.strftime("%Y%m%dT%H%M%S%f") + ".json")
    continuity.atomic(path, continuity.encoded(attempt))
    return attempt


def detections(report, attempts, venues):
    seen = {}
    for attempt in attempts:
        for item in attempt.get("detections", []):
            seen.setdefault(item["identity"], item["first_seen_at"])
    result = []
    for row in report["trend"] + report["economic_reversion"]:
        if row.get("signal") != "triggered" or row["status"] != "valid":
            continue
        legs = [row["contract"]] if "contract" in row else [row["near_contract"], row["far_contract"]]
        if refresh.contract_exchange(legs[0]) not in venues or row["signal_date"] != report["as_of_date"]:
            continue
        key = "|".join([row["signal_date"], *legs, row["side"]])
        result.append(dict(identity=key, valid_until=row["valid_until"],
                           first_seen_at=seen.get(key, report["evaluated_at"]), registered_at=None,
                           review_completed_at=None, execution_permission="not_evaluated"))
    return result


def assess(root, published, store, attempt, prior):
    day = attempt["day"]
    base = baseline(root, published, store, day)
    directory = root / "output/runs/futures" / day
    directory.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="close-", dir=directory)) / "continuity"
    continuity.collect(root, store, day, folder)
    plans, anchors, history = [continuity.read_json(folder / name)
                               for name in ("plans.json", "anchors.json", "continuity.json")]
    # Only this call's expendable export is removed. The immutable evidence
    # objects, entry IDs and complete review scope stay available to the reviewer.
    sources = folder / "sources"
    if sources.exists():  # No source copies are exported when no entries are eligible.
        shutil.rmtree(sources)
    attempt.update(baseline=base, continuity=str(folder.relative_to(root)),
                   continuity_status=history["status"], conflicts=len(history["conflicts"]),
                   review_scope=len(history["review_scope"]))
    extra = coverage.requested(plans, anchors, history)
    raw, snapshot, error = refresh.fetch_isolated(root, refresh.stamp(day), sys.executable, extra=extra)
    if error:
        raise ValueError(error)
    payload, raw_hash = refresh.load_json(raw, with_digest=True)
    report = refresh.evaluate(payload, snapshot, day, datetime.now(ZONE), plans=plans, anchors=anchors,
                              continuity=history)
    if report.get("coverage"):
        for venue, latest in report["coverage"]["latest"].items():
            if (latest == refresh.stamp(day)) != (venue in attempt["open_venues"]):
                raise ValueError("calendar_changed_during_collection")
    hits = detections(report, prior, attempt["open_venues"])
    report["after_close"] = dict(baseline=base, detections=hits, backfill=attempt["backfill"],
                                 continuity_status=history["status"], conflicts=history["conflicts"],
                                 economic_review_completed_at=None, account=None)
    report["method"]["collector_sources"] = {
        name: refresh.digest((root / "scripts" / name).read_bytes())
        for name in ("future_data.py", "futures_coverage.py", "futures_observations.py", "futures_public_risk.py", "futures_close.py")}
    files = [("market-inputs", raw, raw_hash), ("data-snapshot", snapshot, report.get("evaluated_snapshot_sha256"))]
    for name, value, role in (("plans", plans, "registered-plans"), ("anchors", anchors, "frozen-anchors"),
                              ("continuity", history, "continuity")):
        files.append((role, folder / (name + ".json"), refresh.digest(continuity.encoded(value))))
    target, _ = refresh.save_report(report, root, files, close_store=store)
    stale = any("stale" in str(r.get("missing_fields", [])) or "stale" in str(r.get("reason", ""))
                for r in report["trend"] + report["economic_reversion"])
    attempt.update(status="stale" if stale else report["refresh_status"], report=str(target.relative_to(root)),
                   sha256=refresh.digest(target.read_bytes()), evaluated_at=report["evaluated_at"],
                   observation_status=report.get("observations", {}).get("status", "unknown"),
                   observation_issues=report.get("observations", {}).get("issues", []),
                   detections=hits, issues=report["issues"], trend_count=len(report["trend"]),
                   spread_count=len(report["economic_reversion"]), plan_count=len(report["registered_plan_windows"]))
    return attempt


def verified_report(root, attempt):
    path = handoff.safe_path(root, attempt["report"])
    raw = path.read_bytes()
    if refresh.digest(raw) != attempt["sha256"]:
        raise ValueError("after_close_report_changed")
    report = handoff.read_json(raw)
    if report.get("complete") is not True or report["as_of_date"] != attempt["day"]:
        raise ValueError("after_close_report_incomplete")
    for ref in report["source_inputs"]:
        if refresh.digest(handoff.safe_path(root, ref["path"]).read_bytes()) != ref["sha256"]:
            raise ValueError("after_close_source_changed")


def run(root, published, store, now, *, since=None, retry=False):
    """Check today first. Missing sessions are evaluated under their own date and original clock."""
    today = now.astimezone(ZONE).date().isoformat()
    last = refresh.stamp(today)
    if refresh.completed_day_cutoff(now) < last:
        return [dict(day=today, status="before_close", execution_permission="not_evaluated")]
    first = refresh.stamp(since or today)
    if first > last:
        raise ValueError("start_after_today")
    with continuity.locked(store / "close"):
        try:
            days = calendar(first, last)
        except (ValueError, KeyError, RuntimeError, OSError, TypeError) as exc:
            return [record(store, dict(day=today, status="calendar_unavailable", since=first,
                                      observed_at=now.isoformat(), issue=type(exc).__name__,
                                      execution_permission="not_evaluated"))]
        result = []
        for label in sorted({last}.union(*days.values()), reverse=True):
            day = refresh.iso_date(label)
            opened = sorted(v for v, dates in days.items() if label in dates)
            prior = load_attempts(store, day)
            attempt = dict(day=day, observed_at=now.isoformat(), open_venues=opened,
                           backfill=day < today, execution_permission="not_evaluated")
            if not opened:
                result.append(record(store, dict(attempt, status="closed")))
                continue
            previous = next((a for a in reversed(prior) if a.get("report")), None)
            # Historical gaps must remain visible until a successful revision.
            # Retry them explicitly without refetching every prior fresh day.
            if previous and ((previous["status"] == "fresh" and not (retry and day == today))
                             or (previous["status"] == "partial" and day < today and not retry)):
                try:
                    verified_report(root, previous)
                except (ValueError, OSError, TypeError, KeyError) as exc:
                    attempt["previous_evidence_gap"] = type(exc).__name__
                else:
                    if day == today or previous["status"] == "partial":
                        result.append(dict(previous, reused=True))
                    continue
            try:
                assess(root, published, store, attempt, prior)
            except (ValueError, KeyError, OSError, TypeError, RuntimeError, subprocess.SubprocessError) as exc:
                attempt.update(status="failed", issue=type(exc).__name__,
                               detail=str(exc) if isinstance(exc, ValueError) else "check_local_inputs")
            result.append(record(store, attempt))
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--published-root", required=True, type=Path, help="Clean origin/main worktree")
    parser.add_argument("--since", help="First scheduled Shanghai date, inclusive. Backfill missed sessions.")
    parser.add_argument("--retry", action="store_true", help="Reassess today and earlier partial sessions as new revisions")
    args = parser.parse_args()
    store = continuity.default_store(ROOT)
    if store != ROOT / "research/futures/local-continuity":
        parser.error("Run futures_close.py in the primary checkout. Use --published-root for the clean worktree.")
    results = run(ROOT, args.published_root.resolve(), store, datetime.now(ZONE), since=args.since, retry=args.retry)
    print(json.dumps(results, ensure_ascii=False, allow_nan=False, indent=2))
    return 0 if all(a["status"] in ("fresh", "closed") for a in results) else 2


if __name__ == "__main__":
    sys.exit(main())
