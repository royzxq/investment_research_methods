"""Read-only, single-producer stock review worksheets for an immutable batch.

Without --as-of only the prepared inputs are consulted. A dated comparison may
attach verified pairs, never update a handoff, supply a prompt or infer closure.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime
import json
from pathlib import Path

if __package__:
    from . import investment_maintenance as maintenance, investment_review_reconcile as reconcile
    from . import research_exchange as exchange, research_paths as paths, research_runner as runner
    from .stock_ai_watchlist import ZONE, cutoff
else:
    import investment_maintenance as maintenance, investment_review_reconcile as reconcile
    import research_exchange as exchange, research_paths as paths, research_runner as runner
    from stock_ai_watchlist import ZONE, cutoff


ANSWERS = {
    "hypothesis": "原判断、证伪条件及原文位置",
    "evidence": "新增证据、公开日期及原文位置",
    "assessment": "支持 / 证伪 / 未决及理由",
    "valuation": "估值影响及依据",
    "entry": "首笔影响",
    "add": "追加影响",
    "holding": "持有逻辑及限制",
    "next_check": "仍缺证据及下次检查事件",
}
LABELS = {
    "no_origin": "交接未指定原报告", "outside_baseline": "原报告不在本端基线中",
    "exact_control": "已定位原审计控制", "check_mapping": "需核对控制映射",
    "check_identity": "需核对原方法或日期", "check_correction": "需单独核对原文纠错",
    "missing": "缺少本端历史", "no_audit": "未找到旧审计", "withdrawn": "来源已撤回",
    "frozen": "已冻结", "check_identity_or_dates": "需核对身份或日期",
    "no_verified_pair": "无合格配对", "dated_reassessment_required": "需补有日期的复评",
    "method_review_required": "需核验方法兼容性", "check_substantive_coverage": "需核对实质回答",
    "entry": "首笔", "add": "追加", "holding": "持有", "dividend": "红利", "non_dividend": "普通",
}


def _strategy(task):
    route = (task.get("data_pack_meta") or {}).get("research_route") or {}
    return route.get("strategy") if route.get("status") == "classified" else None


def _record(folder, snapshot, day, captured, methods):
    frozen = snapshot["maintenance"]
    mirror = folder / "maintenance"
    ref = frozen["handoff"]
    record = maintenance._load_json(maintenance._check_ref(folder, ref))
    # snapshot_hashes has validated the full handoff inside the frozen mirror.
    expected = maintenance.weekly_path(mirror, record["as_of"], "handoff", record.get("revision"))
    exchange.require(maintenance._path(folder, ref["path"]) == expected and record["status"] == "adopted",
                     "expected a dated adopted handoff")
    exchange.require(record["as_of"] <= min(day, captured.date().isoformat()), "future handoff")
    if runner.research_review_inputs.evidence_after(record, min(cutoff(day), captured)):
        raise ValueError("handoff evidence after snapshot cutoff")
    allowed = [record["methods"], *(c["methods"] for c in record.get("compatibility", []))]
    exchange.require(any(reconcile._fingerprints(mirror, pair) == methods for pair in allowed),
                     "handoff does not cover frozen batch methods")
    return record


def _inputs(root, run, request, raw, task, generator, hashes, snapshot, reviews):
    """Read sealed inputs directly. Never run preparation or migrate old snapshots."""
    security = task["task_id"]
    folder = runner.execution_folder(run, task, generator)
    targets = exchange._strict_json((folder / "targets.json").read_bytes(), "targets")
    runner.validate_targets(targets, root, request, task, generator)
    prompt = (folder / "prompt.txt").read_bytes()
    actual = exchange._strict_json((folder / "input.json").read_bytes(), "input record")
    expected = runner.input_record(request, raw, task, generator, prompt, hashes, targets)
    exchange.require(actual == expected, "frozen input record mismatch")
    baseline = snapshot.get("research_baselines", {}).get(security + "/" + generator)
    checklist = runner.research_review_inputs.for_task(reviews, security, generator, baseline)
    projection = runner.research_review_inputs
    prefix = prompt.partition(b"<research_data_pack>\n")[0]
    block = projection.instructions(checklist, task, generator).encode()
    exchange.require(prefix.count(projection.START.encode()) == prefix.count(projection.END.encode())
                     == int(checklist is not None) and (not block or block in prefix),
                     "prepared review checklist mismatch")
    for ref in ((snapshot.get("maintenance") or {}).get("handoff"), baseline):
        if ref:
            exchange.require(ref["sha256"].encode() in prompt, "missing frozen hash in prepared prompt")
    scorecard = runner.scorecard_input(run, snapshot, task, generator)
    return targets, baseline, sorted(scorecard["due"]) if scorecard else None


def _baseline(folder, ref, task, generator, day, withdrawn, corrections):
    if not ref:
        return dict(status="missing"), {}, ""
    if ref["sha256"] in withdrawn:
        return dict(status="withdrawn", sha256=ref["sha256"]), {}, ""
    body = maintenance._check_ref(folder, ref)
    original = Path(ref["original_path"])
    date = maintenance._date(original.parent.parent.name)
    code, market = task["code"].split(".")
    expected = paths.company_path(market, code, date, "research", Path(), generator=generator)
    exchange.require(date <= day and original == expected, "wrong baseline identity or date")
    result = dict(status="frozen", report=ref, valuation_date=date)
    if any(c["source"]["sha256"] == ref["sha256"] for c in corrections):
        # A partial correction is not a whole-report withdrawal. Withhold automatic
        # extracts here so that the disputed text is not recycled as evidence.
        return dict(result, status="check_correction"), {}, ""
    text = body.decode()
    if runner.research_consistency.START not in text:
        return dict(result, status="no_audit"), {}, ""
    audit = runner.research_consistency.extract_audit(text)
    identity = audit["identity"]
    exchange.require((identity["code"], identity["generator"], identity["valuation_date"]) ==
                     (task["code"], generator, date), "wrong baseline audit identity")
    sections = exchange._report_sections(body)
    result.update(conclusion=sections[8].strip().split("\n\n")[0][:500],
                  release_all_of=audit.get("release_all_of"))
    return result, audit, sections[0]


def _control(audit, ident):
    matches = [c for c in audit.get("constraints", []) if ident and c["id"] == ident]
    if len(matches) != 1:
        return None
    return {k: matches[0].get(k) for k in
            ("id", "status", "action", "scope", "reason", "release_conditions", "lifecycle")}


def _origin(row, previous, audit, header):
    digest = row.get("origin_report_sha256")
    origin = dict(control_id=row.get("origin_control"), report_sha256=digest,
                  method_file_sha256=row.get("origin_method_file_sha256"),
                  valuation_date=row.get("origin_valuation_date"), lines=row.get("origin_lines"))
    if not digest:
        return dict(origin, status="no_origin")
    if digest != previous.get("report", {}).get("sha256"):
        return dict(origin, status="outside_baseline")
    if previous["status"] != "frozen":
        return dict(origin, status=previous["status"])
    if (origin["valuation_date"] != previous["valuation_date"] or not origin["method_file_sha256"]
            or origin["method_file_sha256"] not in header):
        return dict(origin, status="check_identity")
    control = _control(audit, origin["control_id"])
    return dict(origin, status="exact_control" if control else "check_mapping", control=control)


def _pair(root, target, task, generator, by, withdrawn, batches, *, run=None, baseline=None):
    """Accept only an exact producer, report and batch. No latest or peer fallback."""
    # Isolated revisions need separate promotion. Do not treat a revision as formal history.
    if not Path(target["price_map_path"]).name.endswith(f"-price-map-{generator}.json"):
        return None
    price = maintenance._path(root, target["price_map_path"])
    if not price.is_file():
        return None
    try:
        pair = reconcile._delivery(root, price, by, batches)
        if (pair["security"] != task["task_id"] or pair["generator"] != generator
                or pair["report"]["path"] != target["report_path"]
                or pair["price_map"]["path"] != target["price_map_path"]
                or maintenance._uses_withdrawn(pair, withdrawn)):
            return None
        if run is not None and (pair["batch_id"] != run.name or pair["valuation_date"] != run.parent.name
                                or pair["pack_sha256"] != task["data_pack"]["sha256"]):
            return None
        if baseline and pair["report"]["sha256"] != baseline["sha256"]:
            return None
        document = exchange._strict_json(maintenance._check_ref(root, pair["price_map"]), "price map")
        request = exchange._strict_json(maintenance._check_ref(root, pair["request"]), "paired request")
        original, = (t for t in request["tasks"] if t["task_id"] == task["task_id"])
        return dict(pair, strategy=_strategy(original), currency=document["meta"].get("currency"),
                    valuation=document["price_map"],
                    monitoring=document.get("monitoring"))
    except (ValueError, KeyError, TypeError, OSError):
        # A file without a valid, visible receipt is not an observable delivery.
        return None


def _reference_diff(previous, current):
    before, after = set(previous), set(current)
    return dict(retained=sorted(before & after), added=sorted(after - before),
                no_longer_listed=sorted(before - after))


def _changes(previous, current):
    """Retain every old reference per scope, even when the aggregate status is unchanged."""
    if not previous or not current:
        return None
    result = {}
    for scope in ("entry", "add", "holding"):
        old = (previous.get("controls") or {}).get(scope)
        new = (current.get("controls") or {}).get(scope)
        if not old or not new:
            result[scope] = None
            continue
        result[scope] = dict(before=old["status"], after=new["status"],
                             **_reference_diff(old["refs"], new["refs"]))
    if previous.get("monitoring") is not None and current.get("monitoring") is not None:
        result["monitoring"] = _reference_diff([v["id"] for v in previous["monitoring"]],
                                               [v["id"] for v in current["monitoring"]])
    return result


def _compare(root, run, task, generator, by, captured, targets, previous, withdrawn, batches):
    prior = None
    if previous["status"] == "frozen":
        report = previous["report"]
        path = Path(report["original_path"])
        price = path.with_name(path.name.replace("-research-", "-price-map-")).with_suffix(".json")
        prior = _pair(root, dict(report_path=str(path), price_map_path=str(price)), task, generator,
                      captured, withdrawn, batches, baseline=report)
    current = _pair(root, targets, task, generator, by, withdrawn, batches, run=run)
    before, after = prior and prior["strategy"], _strategy(task)
    audit = {}
    if current and current["contract"].get("audit_schema"):
        audit = runner.research_consistency.extract_audit(maintenance._check_ref(root, current["report"]).decode())
    comparison = dict(previous=prior, current=current, scope_changes=_changes(prior, current),
                      strategy_changed=(before != after) if before and after else None)
    return comparison, audit


def _question(mirror, record, position, row, questions, duplicate, previous, audit, header, comparison, new_audit):
    # The mirror binds original method file references, but may not contain
    # the old supplementary templates. Do not claim to have replayed them.
    issue = reconcile.review_basis(mirror, record, position, row, questions, duplicate, check_original=False)
    issue.update(current_followup=row.get("current_followup"), original_methods=row.get("methods"),
                 origin=_origin(row, previous, audit, header), manual_review=dict.fromkeys(ANSWERS))
    if comparison is not None:
        pair = comparison["current"]
        day = issue["required_through"]
        candidates = [dict(covers_cutoff=day and pair["valuation_date"] >= day,
                           methods_match=pair["fingerprints"] == issue["required_fingerprints"])] if pair else []
        finding = reconcile.review_finding(day, candidates)
        # Even an identical ID with status clear is a navigation hint, never an answer.
        issue.update(finding=finding, same_id_control=_control(new_audit, row.get("origin_control")))
    return issue


def _locate_answers(root, issues, comparison):
    """Only visible sections of a verified pair. A reference is not evidence of an answer."""
    pair = comparison["current"] if comparison else None
    sections = exchange._report_sections(maintenance._check_ref(root, pair["report"])) if pair else None
    for q in issues:
        label = f"【复评#{q['position']}】"
        q["report_sections"] = ([n for n, text in sections.items() if label in text]
                                if sections is not None else None)


def collect(root, run, generator="codex", *, by=None, company=None):
    root = Path(root).resolve()
    run = (root / run).resolve()
    folder = run / "framework-snapshot"
    exchange.require(run.parent.parent == root / "output/runs/investment", "expected an archived batch")
    request_ref = maintenance.file_ref(root, run / "request.json")
    manifest = maintenance.file_ref(root, folder / "manifest.json")
    request, raw, _ = runner.read_request(run / "request.json")
    day = request["valuation_date"]
    exchange.require((day, request["batch_id"]) == (run.parent.name, run.name), "batch identity mismatch")
    hashes, snapshot = runner.snapshot_hashes(run)
    exchange.require(snapshot["origin"] == "prepared", "requires an original prepared snapshot")
    captured = cutoff(snapshot["captured_at"])
    created = cutoff(request["created_at"])
    parent = snapshot.get("evidence_parent_request")
    if parent is not None:
        # A DSH recovery inherits the original capture. Verify its exact lineage
        # before allowing the later child request to use that earlier snapshot.
        parent_request = maintenance._load_json(maintenance._check_ref(root, parent))
        parent_path = maintenance._path(root, parent["path"])
        exchange.require(parent_path.name == "request.json" and parent_path.parent != run,
                         "invalid recovery parent")
        runner.verify_recovery_prepared(run, parent_path.parent, root)
        exchange.require(cutoff(parent_request["created_at"]) <= min(captured, created),
                         "recovery precedes parent request")
    else:
        exchange.require(captured >= created, "request after snapshot capture")
    if by is not None:
        by = by.astimezone(ZONE)
        if by < max(captured, created):
            raise ValueError("comparison precedes batch capture or request")
    plan = runner.research_runtime.load_plan(run, request, raw, snapshot)
    exchange.require(generator in runner.planned_generators(request, plan), "generator outside frozen plan")
    tasks = {t["task_id"]: t for t in request["tasks"]}
    exchange.require(company is None or company in tasks, "security outside frozen batch")
    methods = reconcile._fingerprints(root, reconcile._methods(root, folder))
    result = dict(schema="investment-review-checklist/v1", diagnostic_only=True,
                  batch_id=run.name, valuation_date=day, generator=generator, company_filter=company,
                  request=request_ref, snapshot=manifest, captured_at=snapshot["captured_at"],
                  compared_through=by.isoformat() if by else None, fingerprints=methods,
                  handoff=None, companies=None, summary=None)
    mirror = folder / "maintenance"
    record, questions, withdrawn = None, {}, set()
    groups = defaultdict(list)
    if company:
        # Explicit company replay also covers strategy changes without a weekly trigger.
        groups[company] = []
    if snapshot.get("maintenance") is None:
        result["reason"] = "no_frozen_handoff"
        if not company:
            return result
    else:
        record = _record(folder, snapshot, day, captured, methods)
        withdrawn = {ref["sha256"] for ref in record.get("withdrawn_sources", [])}
        if maintenance._uses_withdrawn(record, withdrawn):
            raise ValueError("frozen handoff cites a withdrawn source")
        result["handoff"] = dict(snapshot["maintenance"]["handoff"], id=record["id"], as_of=record["as_of"],
                                 change_decision=record["reports"]["change_decision"])
        questions = reconcile._questions(mirror, record)
        for position, row in enumerate(record.get("reviews", []), 1):
            if row["status"] == "pending" and row["company"] in tasks and company in (None, row["company"]):
                groups[row["company"]].append((position, row))
    reviews = runner.research_review_inputs.index(folder, snapshot, request)
    companies, batches = [], {}
    for security, rows in groups.items():
        task = tasks[security]
        targets, ref, due = _inputs(root, run, request, raw, task, generator, hashes, snapshot, reviews)
        corrections = [c for c in (record or {}).get("statement_corrections", []) if c["company"] == security
                       and c["status"] == "invalidated"]
        previous, audit, header = _baseline(folder, ref, task, generator, day, withdrawn, corrections)
        comparison, new_audit = None, {}
        if by is not None:
            comparison, new_audit = _compare(root, run, task, generator, by, captured, targets,
                                             previous, withdrawn, batches)
        counts = Counter(maintenance._review_key(r) for _, r in rows)
        issues = [_question(mirror, record, pos, r, questions, counts[maintenance._review_key(r)] > 1,
                            previous, audit, header, comparison, new_audit) for pos, r in rows]
        if security in reviews:
            _locate_answers(root, issues, comparison)
        companies.append(dict(company=security, name=task["name"], strategy=_strategy(task),
                              pack_sha256=task["data_pack"]["sha256"], due_forecasts=due,
                              baseline=previous, corrections=corrections, issues=issues if record else None,
                              comparison=comparison))
    for source in (manifest, request_ref, *maintenance._used_sources([c["comparison"] for c in companies])):
        maintenance._check_ref(root, source)
    if record is None:
        return dict(result, companies=companies)
    all_issues = [q for stock in companies for q in stock["issues"]]
    summary = dict(batch_tasks=len(tasks), securities=len(companies), pending=len(all_issues),
                   origins=dict(Counter(q["origin"]["status"] for q in all_issues)))
    if "review_checklist" in snapshot:
        result["review_checklist"] = snapshot["review_checklist"]
        summary["prepared_questions"] = sum("report_sections" in q for q in all_issues)
        if by is not None:
            visible = [q for q in all_issues if q.get("report_sections") is not None]
            summary.update(with_visible_pair=len(visible),
                           with_locator=sum(bool(q["report_sections"]) for q in visible))
    if by is not None:
        summary.update(verified_pairs=sum(c["comparison"]["current"] is not None for c in companies),
                       findings=dict(Counter(q["finding"] for q in all_issues)))
    return dict(result, companies=companies, summary=summary)


def markdown(result):
    lines = [f"# 个股复评接续清单 · {result['valuation_date']} · {result['generator']}", "",
             f"批次 {result['batch_id']}，冻结于 {result['captured_at']}。仅供独立核对，不能据此销项或解除限制。"]
    summary = result["summary"]
    if result["handoff"] is None:
        lines += ["", "本批没有冻结可用交接，待办数量未知。仅能对照本端历史。"]
        if not result["companies"]:
            return "\n".join(lines)
    else:
        lines += ["", f"交接 {result['handoff']['id']}，本次范围内 {summary['securities']} 只证券、"
                  f"{summary['pending']} 项待复评。编号沿用该交接 reviews 顺序。"]
    if result["compared_through"]:
        pairs = sum(c['comparison']['current'] is not None for c in result['companies'])
        lines += [f"比对截止 {result['compared_through']}，已验证本端本批 {pairs} 对交付。"
                  "同名控制仅作定位，缺少配对不能推断未开展研究。"]
    else:
        lines += ["仅使用准备时冻结的输入，未查询后续交付。"]
    if result.get("review_checklist"):
        lines += [f"已核验本端准备提示中的 {summary['prepared_questions']} 项问题。"
                  "正文标记只帮助定位。是否实质回答仍须独立核对。"]
    for stock in result["companies"]:
        previous = stock["baseline"]
        lines += ["", f"## {stock['name']}（{stock['company']}） · {LABELS.get(stock['strategy'], '策略待核')}", "",
                  f"本端基线{LABELS[previous['status']]}。"]
        if previous.get("report"):
            lines += [f"原文 {previous['report']['path']}，见 §8 与审计控制。", "",
                      previous.get("conclusion", "请回原文核对，不自动提取结论。")]
        for c in stock["corrections"]:
            lines += ["", f"**已撤回的表述**　{c['scope']}。{c.get('limit', '')}"]
        comparison = stock["comparison"]
        if comparison:
            if comparison["strategy_changed"]:
                strategy = LABELS[comparison["previous"]["strategy"]]
                lines += ["", f"**主策略由{strategy}切换为{LABELS[stock['strategy']]}，需逐项核对所有历史限制。**"]
            for label, pair in (("上期", comparison["previous"]), ("本期", comparison["current"])):
                if not pair:
                    lines += ["", f"{label}没有可展示的已核验配对。"]
                    continue
                scopes = "、".join(f"{LABELS.get(k, k)} {v['status']}" for k, v in (pair["controls"] or {}).items())
                lines += ["", f"{label} {pair['research_at']}　{scopes}", "", pair["report"]["path"]]
            for scope, change in (comparison["scope_changes"] or {}).items():
                if change and (change["added"] or change["no_longer_listed"] or comparison["strategy_changed"]):
                    title = "监控变量" if scope == "monitoring" else LABELS[scope] + "控制引用"
                    lines += ["", f"{title}需逐条核实，移出或更名不代表限制解除。"]
                    for field, label in (("no_longer_listed", "本期未列"), ("added", "本期新列"), ("retained", "两期均列")):
                        if change[field]:
                            lines += [f"- {label}　" + "、".join(change[field])]
        for q in stock["issues"] or []:
            lines += ["", f"### #{q['position']}　{q['trigger_id']} · {q['trigger_date'] or '日期待核'}", "",
                      f"至少核至 {q['required_through'] or '待核'}，{LABELS[q['origin']['status']]}。"]
            if q.get("finding"):
                lines += [f"交付核对结果为{LABELS[q['finding']]}。"]
            if q.get("report_sections") is not None:
                locations = "、".join(f"§{n}" for n in q["report_sections"]) or "未找到标记，请查正文"
                lines += [f"本期【复评#{q['position']}】　{locations}。"]
            if q["note"]:
                lines += ["", q["note"]]
            lines += ["", f"**{result['handoff']['as_of']} 交接原问题**", ""]
            if q["current_followup"]:
                lines += [q["current_followup"]]
            else:
                lines += [r["question"] for r in q["decision_rows"]]
                lines += [e["summary"] for e in q["trigger_evaluations"] if e.get("summary")]
            for label, control in (("原控制", q["origin"].get("control")), ("本期同名控制", q.get("same_id_control"))):
                if control:
                    lines += ["", f"{label} {control['id']}（{control['status']}）　{control['reason']}"]
                    lines += [f"- 原文条件　{v}" for v in control.get("release_conditions") or []]
            lines += ["", *[f"- [ ] {label}" for label in ANSWERS.values()]]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=paths.ROOT)
    parser.add_argument("--batch", type=Path, required=True, help="prepared run directory relative to data root")
    parser.add_argument("--generator", default="codex", choices=paths.REPORT_GENERATORS)
    parser.add_argument("--company", help="exact task ID, also show history without a pending review")
    parser.add_argument("--as-of", help="also compare verified pairs through Shanghai date or ISO instant")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args()
    by = None
    if args.as_of:
        now, by = datetime.now(ZONE), cutoff(args.as_of)
        if by.date() > now.date() or (len(args.as_of) > 10 and by > now):
            parser.error("future review cutoff")
        by = min(now, by)
    result = collect(args.data_root, args.batch, args.generator, by=by, company=args.company)
    print(markdown(result) if args.format == "markdown" else
          json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
