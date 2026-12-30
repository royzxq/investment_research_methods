"""Read-only candidates for each pending stock review. Never infer that a question was answered."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime
import json
from pathlib import Path

if __package__:
    from . import investment_maintenance as maintenance, investment_weekly_feedback as feedback
    from . import research_exchange as exchange, research_paths as paths, research_runner as runner
    from .stock_ai_watchlist import ZONE, cutoff
else:
    import investment_maintenance as maintenance, investment_weekly_feedback as feedback
    import research_exchange as exchange, research_paths as paths, research_runner as runner
    from stock_ai_watchlist import ZONE, cutoff


ROLES = ("canonical", "compact")


def _methods(root, folder):
    return {role: maintenance.file_ref(root, folder / name) for role, name in zip(ROLES, runner.FRAMEWORKS)}


def _fingerprints(root, refs):
    return dict(zip(ROLES, maintenance._method_pair(root, refs)))


def _receipt(root, security, generator, report, price, day, by):
    """Find paired acceptances even for pre-scorecard deliveries. Never date by file mtime."""
    base = root / "output/runs/investment" / day
    matches = []
    for folder in sorted(base.glob(f"*/execution/{security}/{generator}")):
        run = folder.parents[2]
        try:
            receipt, available = feedback._receipt(run, root, security, generator, report, price, by)
        except feedback.NoPairedReceipt:
            continue
        if available <= by:
            matches.append((run, receipt, available))
    if len(matches) != 1:
        raise ValueError(f"expected one verified paired acceptance by cutoff, found {len(matches)}")
    return matches[0]


def _delivery(root, price, by, batches):
    price_ref = maintenance.file_ref(root, price)
    document = exchange._strict_json(maintenance._check_ref(root, price_ref), "company price map")
    meta = document["meta"]
    generator, day, security = meta["generator"], meta["valuation_date"], price.parent.name
    report = maintenance.file_ref(root, maintenance._path(root, meta["report_path"]))
    raw = maintenance._check_ref(root, report)
    run, receipt, available = _receipt(root, security, generator, report, price_ref, day, by)
    if run not in batches:
        # Do not call prepare/verify_prepared: a missing legacy snapshot must stay missing.
        frozen = run / "framework-snapshot"
        request = exchange.load_request(run / "request.json")
        hashes, snapshot = runner.snapshot_hashes(run)
        exchange.require((request["batch_id"], request["valuation_date"]) == (run.name, day),
                         "wrong frozen batch or valuation date")
        methods = _methods(root, frozen)
        exchange.require(all(methods[role]["sha256"] == hashes[name]
                             for role, name in zip(ROLES, runner.FRAMEWORKS)), "changed frozen methods")
        batches[run] = request, snapshot, methods, _fingerprints(root, methods)
    request, snapshot, methods, fingerprints = batches[run]
    task, = (task for task in request["tasks"] if task["task_id"] == security)
    section = exchange._report_sections(raw)[0]
    exchange.require(all(ref["sha256"] in section for ref in methods.values()), "missing frozen hashes in §0")
    contract = runner.delivery_contract(snapshot)
    exchange.require(meta["schema_version"] == contract["price_schema"], "wrong frozen delivery schema")
    runner.validate_price_references(document)
    if snapshot.get("research_validation"):
        baseline = snapshot.get("research_baselines", {}).get(security + "/" + generator)
        if baseline:
            baseline = dict(report_path=(run / "framework-snapshot" / baseline["path"]).relative_to(root).as_posix(),
                            sha256=baseline["sha256"])
        context = runner.scorecard_input(run, snapshot, task, generator)
        frozen = dict(delivery=contract, research_validation=snapshot["research_validation"],
                      research_baseline=baseline, earnings_input=context,
                      control_catalog=runner.control_catalog(run, snapshot, task, generator),
                      d5_instances=runner.research_consistency.d5_instances_enabled(
                          maintenance._check_ref(root, methods["canonical"])))
        runner.validate_research_report(raw.decode(), document, frozen, request, root, new_delivery=False)
        if context is not None:
            stamp = feedback.cards.completion(root, root / report["path"], report["sha256"],
                                              feedback.cards.extract(raw.decode()))
            exchange.require(stamp and cutoff(stamp) <= by, "no matching scorecard receipt by cutoff")
            available = max(available, cutoff(stamp))
    return dict(security=security, generator=generator, valuation_date=day, research_at=available.isoformat(),
                report=report, price_map=price_ref, receipt=maintenance.file_ref(root, receipt),
                batch_id=run.name, pack_sha256=task["data_pack"]["sha256"],
                request=maintenance.file_ref(root, run / "request.json"),
                snapshot=maintenance.file_ref(root, run / "framework-snapshot/manifest.json"),
                methods=methods, fingerprints=fingerprints, contract=contract,
                controls=document.get("research_controls"))


def _inventory(root, reviews, by, withdrawn):
    """Per generator, check post-trigger pairs and the nearest prior verifiable baseline."""
    by_company = defaultdict(list)
    for row in reviews:
        by_company[row["company"]].append(row)
    deliveries, gaps, batches = [], [], {}
    for company, items in sorted(by_company.items()):
        market, code = company.split("-")
        first = min(r.get("trigger_date") or "" for r in items)
        anchors = {r.get("origin_valuation_date") for r in items}
        for generator in paths.REPORT_GENERATORS:
            baseline = False
            for price in reversed(paths.company_runs(market, code, by.date().isoformat(), root, generator=generator)):
                day = price.parent.parent.name
                if baseline and day < first and day not in anchors:
                    continue
                try:
                    item = _delivery(root, price, by, batches)
                    exchange.require(not maintenance._uses_withdrawn(item, withdrawn), "withdrawn source")
                except (ValueError, KeyError, TypeError, OSError) as exc:
                    gaps.append(dict(company=company, price_map=price.relative_to(root).as_posix(), reason=str(exc)))
                else:
                    deliveries.append(item)
                    baseline |= day < first
    return deliveries, gaps


def _questions(root, record):
    """Optional navigation into the paired decision table. Do not infer a question from neighboring rows."""
    result = defaultdict(list)
    text = maintenance._check_ref(root, record["reports"]["change_decision"]).decode()
    for number, line in enumerate(text.splitlines(), 1):
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 6:
            result[tuple(cells[:3])].append(dict(line=number, question=cells[-1]))
    return result


def _origin(root, review, deliveries):
    if not review.get("origin_report_sha256"):
        return None
    matches = [d for d in deliveries if d["report"]["sha256"] == review["origin_report_sha256"]
               and d["methods"]["canonical"]["sha256"] == review.get("origin_method_file_sha256")
               and d["valuation_date"] == review.get("origin_valuation_date")]
    result = dict(id=review.get("origin_control"), report_sha256=review["origin_report_sha256"])
    if len(matches) != 1:
        return dict(result, status="unverified_origin")
    text = maintenance._check_ref(root, matches[0]["report"]).decode()
    audit = runner.research_consistency.extract_audit(text) if matches[0]["contract"].get("audit_schema") else {}
    claims = [rule for rule in audit.get("constraints", []) if rule["id"] == result["id"]]
    lines = [i for i, line in enumerate(text.splitlines(), 1) if result["id"] and result["id"] in line]
    return dict(result, status="exact_control" if len(claims) == 1 else "check_mapping",
                text_locations=lines, claims=claims)


def _candidate(item, trigger, required_day, required_methods):
    day = item["valuation_date"]
    return dict(report_sha256=item["report"]["sha256"], valuation_date=day, generator=item["generator"],
                research_at=item["research_at"], after_trigger=day >= trigger if trigger else None,
                covers_cutoff=day >= required_day if required_day else None,
                methods_match=item["fingerprints"] == required_methods,
                matches_live_methods=item["matches_live_methods"])


def review_basis(root, record, position, review, questions, duplicate, *, check_original=True):
    """Shared identity and minimum evidence window for live and frozen reviews."""
    key = maintenance._review_key(review)
    triggers = maintenance._review_triggers(record, review)
    dated = key[2] and review.get("evidence_cutoff") and not duplicate
    required_day = max(maintenance._date(key[2]), maintenance._date(review["evidence_cutoff"]),
                       *(event["as_of"] for event in triggers)) if dated else None
    required = _fingerprints(root, review.get("required_completion_methods", record["methods"]))
    return dict(position=position, company=key[0], trigger_id=key[1], trigger_date=key[2],
                identified_at=review.get("identified_at"), status=review["status"],
                original_cutoff=review.get("evidence_cutoff"), required_through=required_day,
                trigger_evaluations=triggers,
                original_fingerprints=(_fingerprints(root, review["methods"])
                                       if check_original and review.get("methods") else None),
                required_fingerprints=required,
                decision_rows=questions.get(key, []), note=review.get("note"))


def review_finding(required_day, candidates):
    if not required_day:
        return "check_identity_or_dates"
    if not candidates:
        return "no_verified_pair"
    current = [c for c in candidates if c["covers_cutoff"]]
    if not current:
        return "dated_reassessment_required"
    if not any(c["methods_match"] for c in current):
        return "method_review_required"
    return "check_substantive_coverage"


def _issue(root, record, position, review, deliveries, questions, duplicate, *, archive=None):
    basis = review_basis(root, record, position, review, questions, duplicate)
    key = maintenance._review_key(review)
    required_day, required = basis["required_through"], basis["required_fingerprints"]
    same = [item for item in deliveries if item["security"] == key[0]]
    candidates = [_candidate(item, key[2], required_day, required) for item in same]
    return dict(**basis, origin=_origin(archive or root, review, same), candidates=candidates,
                finding=review_finding(required_day, candidates), manual_review=None)


def collect(root, by, compare_handoff=None):
    root = Path(root).resolve()
    by = by.astimezone(ZONE)
    day = by.date().isoformat()
    methods = _methods(root, root / "framework")
    diagnostic = maintenance.diagnose_adoption(root, day, methods)
    selected = (None if diagnostic["reason"] == "archive_required"
                else maintenance.select_adopted(root, day, methods))
    result = dict(schema="investment-review-reconcile/v1", diagnostic_only=True, through=by.isoformat(),
                  selection=diagnostic, handoff=None, issues=None, deliveries=[], gaps=[])
    if not selected and not compare_handoff:
        return result
    checkout = root
    if not compare_handoff:
        root = Path(selected.get("source_root", root))
    archive = maintenance.archive_root(checkout)
    path = (root / (compare_handoff or selected["path"])).resolve()
    ref = maintenance.file_ref(root, path)
    record = maintenance.validate_handoff(maintenance._load_json(maintenance._check_ref(root, ref)), root)
    if (record["as_of"] > day or record["status"] != "adopted"
            or path != maintenance.weekly_path(root, record["as_of"], "handoff", record.get("revision"))):
        raise ValueError("comparison must identify an existing dated adopted handoff by cutoff")
    if runner.research_review_inputs.evidence_after(record, by):
        raise ValueError("handoff evidence is later than requested instant")
    selected_now = bool(selected and selected["sha256"] == ref["sha256"] and selected["path"] == ref["path"])
    result["handoff"] = dict(**ref, id=record["id"], selected=selected_now, as_of=record["as_of"],
                             comparison_only=not selected_now, evidence_cutoff=record.get("evidence_cutoff"),
                             lifecycle=maintenance.check_adoption_lifecycle(checkout, day, record),
                             change_decision=record["reports"]["change_decision"],
                             fingerprints=_fingerprints(root, record["methods"]))
    pending = [(i, r) for i, r in enumerate(record.get("reviews", []), 1) if r["status"] == "pending"]
    counts = Counter(maintenance._review_key(r) for _, r in pending)
    withdrawn = {ref["sha256"] for ref in diagnostic["withdrawn_sources"]}
    deliveries, gaps = _inventory(archive, [row for _, row in pending], by, withdrawn)
    for delivery in deliveries:
        delivery["matches_live_methods"] = delivery["fingerprints"] == diagnostic["requested_fingerprints"]
    questions = _questions(root, record)
    issues = [_issue(root, record, i, row, deliveries, questions, counts[maintenance._review_key(row)] > 1,
                     archive=archive)
              for i, row in pending]
    result.update(issues=issues, deliveries=deliveries, gaps=gaps, summary=dict(
        pending=len(issues), securities=len({r["company"] for r in issues}),
        findings=dict(Counter(r["finding"] for r in issues)),
        origin_checks=dict(Counter(r["origin"]["status"] for r in issues if r["origin"])),
        verified_deliveries=len(deliveries), unverified_pairs=len(gaps)))
    for source in methods.values():
        maintenance._check_ref(checkout, source)
    for source in maintenance._used_sources(deliveries):
        maintenance._check_ref(archive, source)
    for source in [ref, record["reports"]["change_decision"]]:
        maintenance._check_ref(root, source)
    if diagnostic != maintenance.diagnose_adoption(checkout, day, methods):
        raise ValueError("handoff history changed during reconciliation")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=paths.ROOT)
    parser.add_argument("--as-of", required=True, help="Shanghai calendar date or ISO instant")
    parser.add_argument("--compare-handoff", type=Path, help="historical comparison only, never overrides selection")
    args = parser.parse_args()
    now, by = datetime.now(ZONE), cutoff(args.as_of)
    if by.date() > now.date() or (len(args.as_of) > 10 and by > now):
        parser.error("future review cutoff")
    print(json.dumps(collect(args.data_root, min(by, now), args.compare_handoff),
                     ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
