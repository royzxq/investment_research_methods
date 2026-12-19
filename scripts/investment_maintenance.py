"""Small, offline stock-maintenance provenance checks; not a trading/state engine."""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
import math
import os
import subprocess
from pathlib import Path
import re

try:
    from . import stock_framework_bundle
except ImportError:
    import stock_framework_bundle

SCHEMA = "investment-maintenance/v1"
KINDS = {"market-research", "change-decision", "adaption-report", "handoff"}
CHANGE_KINDS = {"state_refresh", "evidence_correction", "method_change"}
START, END = "<!-- investment-state:start -->", "<!-- investment-state:end -->"


def _date(value):
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError("Expected ISO date")
    return value


def _load_json(text):
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON key")
            result[key] = value
        return result
    def reject_constant(value):
        raise ValueError("Nonfinite JSON constant")
    return json.loads(text, object_pairs_hook=unique_pairs, parse_constant=reject_constant)


def method_fingerprint(raw: bytes) -> str:
    """Exclude only validated observations; mixed rule/state prose stays hashed."""
    text = raw.decode("utf-8")
    if START not in text and END not in text:
        return hashlib.sha256(raw).hexdigest()
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) >= text.index(END):
        raise ValueError("Malformed or repeated investment state markers")
    before, remaining = text.split(START)
    body, after = remaining.split(END)
    match = re.fullmatch(r"\s*```json\s*\n(.*?)\n```\s*", body, re.S)
    if not match:
        raise ValueError("State block must contain one fenced JSON object")
    state = _load_json(match.group(1))
    keys = {"schema", "as_of", "evidence_cutoff", "source_report", "observations"}
    if not isinstance(state, dict) or set(state) != keys or state["schema"] != "investment-state/v1":
        raise ValueError("Unexpected state schema or rule fields")
    _date(state["as_of"])
    _date(state["evidence_cutoff"])
    if state["evidence_cutoff"] > state["as_of"]:
        raise ValueError("Future evidence cutoff")
    if state["source_report"] is not None:
        _relative(state["source_report"])
    if not isinstance(state["observations"], list):
        raise ValueError("Observations must be a list")
    seen = set()
    for obs in state["observations"]:
        if not isinstance(obs, dict) or set(obs) != {"id", "value", "unit", "observed_at", "source", "status"}:
            raise ValueError("Observation contains rule fields or missing provenance")
        if not isinstance(obs["id"], str) or not obs["id"] or obs["id"] in seen:
            raise ValueError("Observation identity must be unique")
        seen.add(obs["id"])
        if isinstance(obs["value"], (dict, list)) or isinstance(obs["value"], bool):
            raise ValueError("Observation value must be a scalar fact")
        if isinstance(obs["value"], float) and not math.isfinite(obs["value"]):
            raise ValueError("Nonfinite observation")
        if obs["observed_at"] is None:
            if obs["status"] == "verified" or obs["value"] is not None:
                raise ValueError("Dated observation required for known value")
        else:
            _date(obs["observed_at"])
            if obs["observed_at"] > state["evidence_cutoff"]:
                raise ValueError("Future observation")
        if obs["status"] not in {"verified", "unknown", "withdrawn"}:
            raise ValueError("Unsupported observation status")
        if not isinstance(obs["unit"], str) or not isinstance(obs["source"], (str, type(None))):
            raise ValueError("Invalid observation provenance")
        if obs["status"] == "verified" and (obs["value"] is None or not obs["source"]):
            raise ValueError("Verified observation requires value and source")
    normalized = (before + START + END + after).encode("utf-8")
    return hashlib.sha256(normalized).hexdigest()


def weekly_path(root, as_of, kind, revision=None):
    _date(as_of)
    if kind not in KINDS:
        raise ValueError("Unknown stock weekly kind")
    if revision is not None and (type(revision) is not int or revision < 2):
        raise ValueError("Revision must be an integer >= 2")
    suffix = "" if revision is None else f"-r{revision}"
    ext = "json" if kind == "handoff" else "md"
    return Path(root) / "research/investment/weekly" / as_of / f"investment-{as_of}-{kind}{suffix}.{ext}"


def discover_reports(root, kind, before=None):
    """Discover exact stock family and revisions; discovery does not imply adoption."""
    if kind not in KINDS:
        raise ValueError("Unknown stock weekly kind")
    if before is not None:
        _date(before)
    ext = "json" if kind == "handoff" else "md"
    pattern = re.compile(rf"investment-(\d{{4}}-\d{{2}}-\d{{2}})-{kind}(?:-r([2-9]|[1-9]\d+))?\.{ext}")
    found = []
    for path in (Path(root) / "research/investment/weekly").glob(f"*/*.{ext}"):
        match = pattern.fullmatch(path.name)
        if not match:
            continue
        try:
            day = _date(match[1])
        except ValueError:
            continue
        if path.parent.name != day or (before is not None and day >= before):
            continue
        found.append((day, int(match[2] or 1), path))
    return [item[2] for item in sorted(found)]


def archive_root(root):
    """Only linked worktrees share the primary checkout. Exports opt in explicitly."""
    root = Path(root).resolve()
    explicit = os.environ.get("INVESTMENT_ARCHIVE_ROOT")
    if explicit:
        archive = Path(explicit).expanduser().resolve(strict=True)
        if not (archive / "research/investment/weekly").is_dir():
            raise ValueError("Invalid INVESTMENT_ARCHIVE_ROOT")
        return archive
    if not (root / ".git").is_file():
        return root
    result = subprocess.run(["git", "-C", str(root), "rev-parse", "--git-common-dir"],
                            capture_output=True, text=True, check=True)
    common = (root / result.stdout.strip()).resolve(strict=True)
    if common.name != ".git":
        raise ValueError("Nonstandard checkout. Set INVESTMENT_ARCHIVE_ROOT")
    return common.parent


def _roots(root):
    return tuple(dict.fromkeys((Path(root).resolve(), archive_root(root))))


def _owner(path):
    # Only called on paths returned by exact weekly family discovery.
    return path.parents[4]


def _history_files(root, as_of, before_revision=None):
    files, pins = {}, {}
    def keep(day, revision):
        return day < as_of or (day == as_of and (before_revision is None or revision < before_revision))
    for base in _roots(root):
        for path in discover_reports(base, "handoff"):
            key = (path.parent.name, int(path.stem.partition("-handoff-r")[2] or 1))
            if not keep(*key):
                continue
            if path.resolve() != path:
                raise ValueError("Handoff must be a regular in-tree path")
            raw = path.read_bytes()
            original, copies = files.setdefault(key, (raw, []))
            if original != raw:
                raise ValueError(f"Conflicting handoff bytes: {path.name}")
            copies.append(path)
        for index in (base / "research/investment/weekly").glob("*/evidence/investment-*-archive.json"):
            day = index.parents[1].name
            if index.name != f"investment-{day}-archive.json" or day > as_of:
                continue
            doc = _load_json(index.read_bytes())
            if doc.get("schema") != "investment-archive/v1" or doc["as_of"] != _date(day) or not doc["entries"]:
                raise ValueError("Invalid investment archive index")
            for pin in doc["entries"]:
                rev = pin["revision"]
                if not keep(day, rev):
                    continue
                expected = weekly_path(base, day, "handoff", rev).stem
                if pin["id"] != expected or pins.setdefault((day, rev), pin) != pin:
                    raise ValueError("Conflicting archive identities")
    missing = []
    for key, pin in pins.items():
        if key not in files:
            missing.append(pin)
        elif hashlib.sha256(files[key][0]).hexdigest() != pin["sha256"]:
            raise ValueError(f"Archive digest mismatch: {pin['id']}")
        else:
            raw = _load_json(files[key][0])
            scopes = [_scope(row) for row in raw.get("statement_corrections", [])]
            methods = {k: v["method_sha256"] for k, v in raw["methods"].items()}
            dispositions = {(_review_key(r), r["status"]) for r in raw.get("reviews", [])}
            if (any((_review_key(r), r["status"]) not in dispositions for r in pin.get("verify_locally", []))
                    or scopes != pin.get("invalidated_statements", []) or methods != pin["methods"]
                    or raw["status"] != "adopted" or pin["id"] != raw["id"]):
                raise ValueError("Archive index differs from original adoption")
    return [files[key] for key in sorted(files)], missing, set(p["id"] for p in pins.values())


def next_revision(root, as_of):
    """Allocate one shared suffix for an entire weekly package, never overwrite."""
    _date(as_of)
    _, missing, _ = _history_files(root, as_of)
    if missing:
        raise ValueError("archive_required before allocating a revision")
    paths = [p for base in _roots(root) for kind in KINDS
             for p in discover_reports(base, kind) if p.parent.name == as_of]
    if not paths:
        return None
    return max([int(re.search(r"-r(\d+)\.", p.name)[1]) if re.search(r"-r(\d+)\.", p.name) else 1 for p in paths]) + 1


def _relative(value):
    if not isinstance(value, str) or not value or Path(value).is_absolute() or ".." in Path(value).parts:
        raise ValueError("References must be repository-relative paths")
    return value


def _path(root, value):
    root = Path(root).resolve()
    path = (root / _relative(value)).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Reference escapes repository")
    return path


def file_ref(root, path, *, as_of=None):
    root = Path(root).resolve()
    path = Path(path)
    if not path.is_absolute():
        path = root / path
    relative = path.resolve().relative_to(root).as_posix()
    result = {"path": relative, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    if as_of is not None:
        result["as_of"] = _date(as_of)
    return result


def _check_ref(root, ref):
    if not isinstance(ref, dict) or not {"path", "sha256"}.issubset(ref):
        raise ValueError("Reference needs path and sha256")
    if "as_of" in ref:
        _date(ref["as_of"])
    raw = _path(root, ref["path"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != ref["sha256"]:
        raise ValueError(f"Source hash changed: {ref['path']}")
    return raw


def _check_dated_ref(root, ref, cutoff, label):
    """Evidence availability is required for decisions, unlike content identity."""
    if not isinstance(ref, dict) or "as_of" not in ref:
        raise ValueError(f"{label}: decision evidence requires as_of")
    if _date(ref["as_of"]) > cutoff:
        raise ValueError(f"{label}: evidence comes from the future relative to its decision cutoff")
    return _check_ref(root, ref)


def freeze_methods(root, as_of, revision=None):
    """Exclusive immutable copies; user approval/adoption is never inferred here."""
    stem = weekly_path(root, as_of, "handoff", revision).stem
    folder = Path(root) / "research/investment/weekly" / as_of / "evidence" / (stem + "-methods")
    folder.mkdir(parents=True, exist_ok=True)
    refs = {}
    contents = stock_framework_bundle.capture(Path(root) / "framework")
    for name, raw in contents.items():
        target = folder / name
        if target.exists():
            if target.read_bytes() != raw:
                raise ValueError("Frozen method destination differs; allocate a new revision")
        else:
            with target.open("xb") as stream:
                stream.write(raw)
        if name in stock_framework_bundle.CORE:
            role = ('canonical', 'compact')[stock_framework_bundle.CORE.index(name)]
            refs[role] = {**file_ref(root, target), "method_sha256": method_fingerprint(raw)}
    return refs


def classify_changes(changes):
    flags = {kind: False for kind in sorted(CHANGE_KINDS)}
    for change in changes:
        kind = change.get("kind")
        if kind not in CHANGE_KINDS:
            raise ValueError("Unknown maintenance change kind")
        flags[kind] = True
        if not change.get("summary"):
            raise ValueError("Change needs a concrete summary")
        if kind == "method_change":
            required = ("definition", "economic_reason", "scope", "positive_case", "negative_case", "boundary_case", "compatibility_impact")
            if any(not change.get(field) for field in required):
                raise ValueError("Method proposal lacks definition, economic reason or boundary cases")
            if change.get("status") not in {"proposed", "adopted"}:
                raise ValueError("Method proposal/adoption must be explicit")
    return {**flags, "update_needed": flags["method_change"]}


def _method_pair(root, methods):
    if not isinstance(methods, dict) or set(methods) != {"canonical", "compact"}:
        raise ValueError("Both canonical and compact are required")
    result = []
    for role in ("canonical", "compact"):
        ref = methods[role]
        fingerprint = method_fingerprint(_check_ref(root, ref))
        if ref.get("method_sha256", fingerprint) != fingerprint:
            raise ValueError("Method fingerprint does not match frozen content")
        result.append(fingerprint)
    paths = [_path(root, methods[role]['path']) for role in ('canonical', 'compact')]
    maps = [stock_framework_bundle.dependency_map(path.read_bytes()) for path in paths]
    if any(mapping is not None for mapping in maps):
        if maps[0] != maps[1] or paths[0].parent != paths[1].parent:
            raise ValueError('method pair dependency closure differs')
        contents = {name: path.read_bytes() for name, path in zip(stock_framework_bundle.CORE, paths)}
        contents.update({name: (paths[0].parent / name).read_bytes() for name in maps[0]})
        stock_framework_bundle.validate(contents)
    return tuple(result)


def _review_triggers(record, review):
    company = review["company"]
    scopes = {company, "all", company.split("-")[0], "A" if company.startswith(("SH-", "SZ-", "BJ-")) else "HK"}
    matches = [item for item in record.get("rule_evaluations", [])
               if item["rule_id"] == review["trigger_id"] and item["rule_status"] == "adopted"
               and any(scope in scopes for scope in item["affected_objects"])]
    day = review.get("trigger_date")
    if day is not None:
        # A legacy undated trigger cannot override an explicit invalidation.
        exact = [item for item in matches if item.get("trigger_date") == day]
        matches = exact or [item for item in matches if item.get("trigger_date") is None]
    return [item for item in matches if item["result"] == "triggered"]


def validate_handoff(record, root):
    """Validate provenance/shape, not investment semantics or permission to trade."""
    if record.get("schema") != SCHEMA:
        raise ValueError("Unknown maintenance handoff schema")
    as_of = _date(record["as_of"])
    def check_reference_dates(value):
        if isinstance(value, dict):
            if {"path", "sha256", "as_of"}.issubset(value) and _date(value["as_of"]) > as_of:
                raise ValueError("Referenced evidence comes from the future")
            for nested in value.values():
                check_reference_dates(nested)
        elif isinstance(value, list):
            for nested in value:
                check_reference_dates(nested)
    check_reference_dates(record)
    revision = record.get("revision")
    expected = weekly_path(root, as_of, "handoff", revision).stem
    if record.get("id") != expected:
        raise ValueError("Handoff identity/date/revision mismatch")
    if record.get("status") not in {"proposed", "adopted", "withdrawn"}:
        raise ValueError("Explicit lifecycle status required")
    if not record.get("adoption_basis") and record["status"] in {"adopted", "withdrawn"}:
        raise ValueError("Adoption/withdrawal requires explicit evidence or authorization")
    if record.get("method_status") != "adopted":
        raise ValueError("State must be evaluated against an adopted base method")
    _method_pair(root, record["methods"])
    reports = record.get("reports", {})
    if not {"market_research", "change_decision"}.issubset(reports):
        raise ValueError("Missing paired research/decision provenance")
    for ref in reports.values():
        _check_dated_ref(root, ref, as_of, "reports")
    flags = classify_changes(record.get("changes", []))
    if record.get("classification") != flags:
        raise ValueError("Classification conflicts with itemized changes")
    if record["status"] == "proposed" and (record.get("supersedes") or record.get("withdrawn_sources")):
        raise ValueError("A proposal cannot supersede adopted evidence")
    if record["status"] == "withdrawn" and not (record.get("supersedes") or record.get("withdrawn_sources")):
        raise ValueError("Withdrawal needs explicit target handoffs or sources")
    supersedes = record.get("supersedes", [])
    if not isinstance(supersedes, list) or len(set(supersedes)) != len(supersedes) or expected in supersedes:
        raise ValueError("Invalid supersession identities")
    for ref in record.get("evidence", []):
        _check_dated_ref(root, ref, as_of, "evidence")
    # Withdrawal targets identify old content, not new evidence for a decision.
    # The withdrawal is dated by this record; any supplied target date is still checked above.
    for ref in record.get("withdrawn_sources", []):
        _check_ref(root, ref)
    for compatible in record.get("compatibility", []):
        if compatible.get("status") != "adopted" or not compatible.get("reason"):
            raise ValueError("Cross-method compatibility needs an adopted review")
        _method_pair(root, compatible["methods"])
        _check_dated_ref(root, compatible["review"], as_of, "compatibility.review")
    for evaluation in record.get("rule_evaluations", []):
        if _date(evaluation.get("as_of")) > as_of:
            raise ValueError("Rule evaluation is from the future")
        if evaluation.get("rule_status") not in {"adopted", "proposed"} or evaluation.get("result") not in {"triggered", "not_triggered", "unknown", "invalidated"}:
            raise ValueError("Rule identity/adoption/trigger status must be separate")
        if not evaluation.get("rule_id") or not evaluation.get("affected_objects"):
            raise ValueError("Rule evaluation needs identity and affected scope")
        if evaluation["result"] == "triggered" and not evaluation.get("evidence"):
            raise ValueError("Triggered evaluation requires evidence")
        for ref in evaluation.get("evidence", []):
            _check_dated_ref(root, ref, evaluation["as_of"], "rule_evaluations.evidence")
    for correction in record.get("statement_corrections", []):
        if not correction.get("scope") or not correction.get("company") or correction.get("status") != "invalidated":
            raise ValueError("Invalid statement correction scope")
        source = correction.get("source")
        if isinstance(source, dict) and set(source) == {"sha256", "scope_index"}:
            # This reference carries a prohibition only. It is never positive
            # company evidence and cannot be used as a completion receipt.
            index = _load_json(_check_dated_ref(root, source["scope_index"], as_of, "scope_index"))
            scopes = [item for entry in index["entries"] for item in entry.get("invalidated_statements", [])]
            if (index["schema"] != "investment-archive/v1" or index["as_of"] != source["scope_index"]["as_of"]
                    or _scope(correction) not in scopes):
                raise ValueError("Unverified archived statement scope")
        else:
            _check_dated_ref(root, source, as_of, "statement_corrections")
    for review in record.get("reviews", []):
        for field in ("reassessment", "compatibility_review"):
            if field in review:
                _check_dated_ref(root, review[field], as_of, "reviews." + field)
        if review.get("status") not in {"pending", "completed", "cancelled"} or not review.get("company") or not review.get("trigger_id"):
            raise ValueError("Company review needs scope, trigger and research status")
        applicable = _review_triggers(record, review)
        if review["status"] in {"pending", "completed"} and not applicable:
            raise ValueError("Company review must link to an adopted triggered rule with matching scope and trigger date")
        completion = review.get("completion")
        if review["status"] == "completed":
            if not completion or not {"report", "price_map"}.issubset(completion):
                raise ValueError("Triggered is not completed: paired company artifacts required")
            for ref in completion.values():
                _check_dated_ref(root, ref, as_of, "reviews.completion")
            report = completion["report"]["path"]
            price = completion["price_map"]["path"]
            expected_price = report.replace("-research", "-price-map").removesuffix(".md") + ".json"
            if report == expected_price or not report.endswith(".md") or price != expected_price or f"/{review['company']}/" not in report:
                raise ValueError("Company completion must identify the matching report/JSON pair")
            document = _load_json(_check_ref(root, completion["price_map"]))
            meta = document.get("meta", {})
            try:
                from .research_exchange import _report_sections, _validate_pair
                from .stock_price_map import SUPPORTED_SCHEMAS, validate_price_references
                from .research_decision_review import bind_method
                from .research_consistency import CAPITAL_SCHEMAS, d5_instances_enabled, extract_audit, validate_report
            except ImportError:
                from research_exchange import _report_sections, _validate_pair
                from stock_price_map import SUPPORTED_SCHEMAS, validate_price_references
                from research_decision_review import bind_method
                from research_consistency import CAPITAL_SCHEMAS, d5_instances_enabled, extract_audit, validate_report
            if meta.get("schema_version") not in SUPPORTED_SCHEMAS:
                raise ValueError("Company completion requires a stock-research/v4, v3 or v2 pair")
            market, code = review["company"].split("-")
            pair = {key: {field: value[field] for field in ("path", "sha256")} for key, value in completion.items()}
            pair["generator"] = meta.get("generator")
            _validate_pair(pair, {"code": f"{code}.{market}", "name": meta.get("name")},
                           {"valuation_date": meta.get("valuation_date")}, Path(root))
            validate_price_references(document)
            report_raw = _check_ref(root, completion["report"])
            if meta["schema_version"] == "stock-research/v4":
                text = report_raw.decode("utf-8")
                # audit-v3/v4/v5 only belong to controls-v6/v7/v8, whose existing
                # delivery contracts require both gates. audit-v2 spans older
                # frozen contracts, so do not infer new requirements by date.
                strict = extract_audit(text)["schema_version"] in CAPITAL_SCHEMAS
                canonical = _check_ref(root, review.get("methods", {}).get("canonical"))
                validate_report(text, document, root=Path(root),
                                d5_instances=d5_instances_enabled(canonical),
                                # Handoffs have the method pair but no publisher request.
                                # Recheck the worksheet without inventing historical claims.
                                decision_review=bind_method(canonical, {'constraints': []}),
                                require_lifecycle=strict, require_acceptance=strict)
            report_input = _report_sections(report_raw)[0]
            if any(ref["sha256"] not in report_input for ref in review.get("methods", {}).values()):
                raise ValueError("Company report method provenance differs from review methods")
            valuation_date = _date(meta["valuation_date"])
            cutoff = _date(review.get("evidence_cutoff"))
            trigger_date = max([item["as_of"] for item in applicable] +
                               [ref["as_of"] for item in applicable for ref in item.get("evidence", []) if "as_of" in ref])
            if not trigger_date <= cutoff <= as_of or valuation_date > as_of:
                raise ValueError("Company completion does not cover the trigger evidence date")
            if valuation_date < cutoff:
                reassessment = review.get("reassessment")
                if not reassessment or not cutoff <= _date(reassessment.get("as_of")) <= as_of:
                    raise ValueError("Old company report needs a dated targeted reassessment")
                _check_ref(root, reassessment)
            if _method_pair(root, review.get("methods")) != _method_pair(root, record["methods"]):
                compatibility = review.get("compatibility_review")
                if not compatibility:
                    raise ValueError("Company completion needs a method compatibility review")
                _check_ref(root, compatibility)
        elif completion is not None:
            raise ValueError("Pending/cancelled review cannot claim completion")
    return record


def write_handoff(root, record):
    path = weekly_path(root, record["as_of"], "handoff", record.get("revision"))
    exists = path.exists()
    if not exists and any((base / path.relative_to(root)).exists() for base in _roots(root)):
        raise ValueError("Immutable archive handoff already exists; allocate a new revision")
    if not exists and record.get("status") == "adopted":
        check_continuity(root, record)
    else:
        validate_handoff(record, root)
    raw = json.dumps(record, ensure_ascii=False, indent=2) + "\n"
    if exists:
        if path.read_text() != raw:
            raise ValueError("Immutable handoff already exists; allocate a new revision")
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        stream.write(raw)
    return path


def _validated_copy(raw, copies):
    """Prefer the checkout, but require all evidence in a single root."""
    record = _load_json(raw)
    for path in copies:
        try:
            return path, validate_handoff(record, _owner(path))
        except FileNotFoundError:
            # Only absent evidence can fall back. Hash or provenance errors must surface.
            if path == copies[-1]:
                raise


def _adoption_history(root, as_of, *, before_revision=None):
    """Validate the entire dated history before looking for a method match."""
    records = []
    seen, inactive, withdrawn_sources = set(), set(), {}
    files, missing, indexed = _history_files(root, as_of, before_revision)
    if missing:
        raise ValueError("archive_required: set INVESTMENT_ARCHIVE_ROOT for " +
                         ", ".join(pin["id"] for pin in missing))
    for raw, copies in files:
        path, record = _validated_copy(raw, copies)
        base = _owner(path)
        if path != weekly_path(base, record["as_of"], "handoff", record.get("revision")):
            raise ValueError("Handoff filename differs from identity")
        if any(item not in seen for item in record.get("supersedes", [])):
            raise ValueError("Supersession target is missing or not earlier")
        seen.add(record["id"])
        if record["status"] in {"adopted", "withdrawn"}:
            inactive.update(record.get("supersedes", []))
            for ref in record.get("withdrawn_sources", []):
                withdrawn_sources[ref["sha256"]] = ref
        records.append((path, record))
    candidates = [(path, record) for path, record in reversed(records)
                  if record["status"] == "adopted" and record["id"] not in inactive
                  and not _uses_withdrawn(record, withdrawn_sources)]
    # A later checkout handoff may predate the archive-aware writer. Never
    # freeze it if the merged history still contains uncarried obligations.
    # A replacement must be allowed to restore obligations omitted by a legacy
    # adoption. Continuity preflight checks it against all records below.
    if before_revision is None and (indexed or any(_owner(path) != Path(root).resolve() for path, _ in records)):
        pending, _ = _open_items(records, withdrawn_sources)
        scopes = _corrections(records)
        eligible = []
        for path, candidate in candidates:
            rows = {_review_key(r): r for r in candidate.get("reviews", []) if r["status"] == "pending"}
            missing = [key for key, row in pending.items() if key not in rows or
                       (rows[key].get("evidence_cutoff") or "") < (row.get("evidence_cutoff") or "")]
            dropped = withdrawn_sources.keys() - {r["sha256"] for r in candidate.get("withdrawn_sources", [])}
            lost = scopes.keys() - _corrections([(path, candidate)]).keys()
            if not (missing or dropped or lost):
                eligible.append((path, candidate))
            elif path == candidates[0][0]:
                raise ValueError(f"Archive obligations omitted by {candidate['id']}: "
                                 f"{missing}, {sorted(dropped)}, {sorted(lost)}")
        candidates = eligible
    return records, candidates, withdrawn_sources


def _select_compatible(root, expected_methods, candidates):
    for path, record in candidates:
        base = _owner(path)
        compatible = [_method_pair(base, item["methods"]) for item in record.get("compatibility", [])]
        if expected_methods != _method_pair(base, record["methods"]) and expected_methods not in compatible:
            continue
        source = {"source_root": str(base)} if base != Path(root).resolve() else {}
        raw = path.read_bytes()
        if _load_json(raw) != record:
            raise ValueError("Handoff changed during selection")
        return dict(path=path.relative_to(base).as_posix(), sha256=hashlib.sha256(raw).hexdigest(),
                    record=record, **source)
    return None


def select_adopted(root, as_of, methods):
    """Choose explicit compatible adoption; withdrawal applies across method versions."""
    _date(as_of)
    expected_methods = _method_pair(root, methods)
    _, candidates, _ = _adoption_history(root, as_of)
    return _select_compatible(root, expected_methods, candidates)


def diagnose_adoption(root, as_of, methods):
    """Inventory review obligations only. Never return a consumable handoff."""
    _date(as_of)
    expected = _method_pair(root, methods)
    _, missing, _ = _history_files(root, as_of)
    if missing:
        return dict(diagnostic_only=True, as_of=as_of, reason="archive_required", selected_id=None,
                    pending_reviews=None, missing_archive=missing,
                    requested_fingerprints=dict(zip(("canonical", "compact"), expected)))
    records, candidates, withdrawn = _adoption_history(root, as_of)
    selected = _select_compatible(root, expected, candidates)
    comparison = None
    roles = ("canonical", "compact")
    if candidates:
        path, latest = candidates[0]
        comparison = {**file_ref(_owner(path), path, as_of=latest["as_of"]), "id": latest["id"],
                      "fingerprints": dict(zip(roles, _method_pair(_owner(path), latest["methods"])))}
        reason = "compatible" if selected else "method_mismatch"
    elif any(record["status"] == "adopted" for _, record in records):
        reason = "no_active_adoption"
    else:
        reason = "no_adoption" if records else "no_history"

    pending, revoked = _open_items(records, withdrawn)
    checkout = [(path, row) for path, row in records if _owner(path) == Path(root).resolve()]
    local_withdrawn = {ref["sha256"]: ref for _, row in checkout if row["status"] in {"adopted", "withdrawn"}
                       for ref in row.get("withdrawn_sources", [])}
    prior, _ = _open_items(checkout, local_withdrawn)
    corrections = _corrections(records)
    return {"diagnostic_only": True, "as_of": as_of, "reason": reason,
            "archive_comparison": {
                "archive_only_handoffs": [row["id"] for path, row in records if _owner(path) != Path(root).resolve()],
                "checkout_only_pending": [v for k, v in prior.items() if k not in pending],
                "additional_pending": [v for k, v in pending.items() if k not in prior],
                "statement_corrections": list(corrections.values()),
                "additional_withdrawals": sorted(withdrawn.keys() - local_withdrawn.keys())},
            "selected_id": selected["record"]["id"] if selected else None,
            "requested_fingerprints": dict(zip(roles, expected)), "latest_comparison": comparison,
            "pending_reviews": list(pending.values()), "withdrawn_handoffs": sorted(revoked),
            "withdrawn_sources": list(withdrawn.values())}


def _scope(item):
    return dict(company=item["company"], source_sha256=item["source"]["sha256"], scope=item["scope"])


def _corrections(records):
    return {(item["company"], item["source"]["sha256"], item["scope"]): item
            for _, record in records if record["status"] == "adopted"
            for item in record.get("statement_corrections", []) if item["status"] == "invalidated"}


def _review_key(row):
    return row["company"], row["trigger_id"], row.get("trigger_date")


def _uses_withdrawn(value, withdrawn):
    return any(ref["sha256"] in withdrawn for ref in _used_sources(value))


def _open_items(records, withdrawn):
    """Supersession is not completion. Audit omissions without reviving withdrawn evidence."""
    revoked = {target for _, record in records if record["status"] == "withdrawn"
               for target in record.get("supersedes", [])}
    pending = {}
    for path, record in records:
        if record["status"] != "adopted" or record["id"] in revoked:
            continue
        if withdrawn and hashlib.sha256(path.read_bytes()).hexdigest() in withdrawn:
            continue
        affected = _uses_withdrawn(record, withdrawn)
        for row in record.get("reviews", []):
            if affected:
                # A partially withdrawn package cannot establish closure. Keep
                # only outstanding tasks supported by an independent trigger.
                if (row["status"] != "pending" or _uses_withdrawn(row, withdrawn)
                        or _uses_withdrawn(record["methods"], withdrawn)
                        or not any(not _uses_withdrawn(item, withdrawn) for item in _review_triggers(record, row))):
                    continue
            key = _review_key(row)
            previous_cutoff = pending.get(key, {}).get("evidence_cutoff")
            # A repeated trigger with a shorter review window cannot silently
            # replace or close an outstanding obligation.
            if previous_cutoff and row["status"] != "cancelled" and (
                    not row.get("evidence_cutoff") or _date(row["evidence_cutoff"]) < _date(previous_cutoff)):
                continue
            if row["status"] == "pending":
                summary = {k: row.get(k) for k in ("company", "trigger_id", "trigger_date",
                                                    "identified_at", "evidence_cutoff")}
                pending[key] = {**summary, "last_pending_id": record["id"], "needs_recheck": affected}
            elif row["status"] == "completed" or (
                    row["status"] == "cancelled" and isinstance(row.get("reason"), str) and row["reason"].strip()):
                pending.pop(key, None)
    return pending, revoked


def check_continuity(root, record):
    """Preflight one adoption against strictly earlier history. Never adopt or write."""
    validate_handoff(record, root)
    if record["status"] != "adopted":
        raise ValueError("Continuity check requires an adopted candidate")
    as_of = record["as_of"]
    records, _, withdrawn = _adoption_history(root, as_of, before_revision=record.get("revision") or 1)
    if set(record.get("supersedes", [])) - {prior["id"] for _, prior in records}:
        raise ValueError("Supersession target is missing or not earlier")
    pending, revoked = _open_items(records, withdrawn)
    if _corrections(records).keys() - _corrections([(None, record)]).keys():
        raise ValueError("Missing previously invalidated statement scopes")
    carried = {ref["sha256"] for ref in record.get("withdrawn_sources", [])}
    missing = withdrawn.keys() - carried
    if missing:
        raise ValueError(f"Missing withdrawn sources: {sorted(missing)}")
    # Explicitly withdrawn handoffs stay revoked by ID. They need not be
    # superseded again, but their contents cannot be reused as evidence.
    blocked = carried | {hashlib.sha256(path.read_bytes()).hexdigest() for path, prior in records
                         if prior["id"] in revoked}
    for ref in _used_sources(record):
        if ref["sha256"] in blocked:
            raise ValueError(f"Reused withdrawn source: {ref['path']}")

    seen = set()
    for row in record.get("reviews", []):
        key = _review_key(row)
        if key in seen:
            raise ValueError(f"Duplicate review: {key}")
        seen.add(key)
        old = pending.get(key, {})
        for field in ("trigger_date", "identified_at", "evidence_cutoff"):
            if row.get(field) is not None and _date(row[field]) > as_of:
                raise ValueError(f"Future review {field}: {key}")
        if row["status"] == "cancelled":
            if not isinstance(row.get("reason"), str) or not row["reason"].strip():
                raise ValueError(f"Cancelled review requires a reason: {key}")
        if row["status"] == "pending" and old.get("identified_at") and row.get("identified_at") != old["identified_at"]:
            raise ValueError(f"Pending review must retain identified_at: {key}")
        cutoff = row.get("evidence_cutoff")
        if (old.get("evidence_cutoff") and not cutoff and row["status"] != "cancelled") or (
                cutoff and cutoff < max(old.get("evidence_cutoff") or "", row.get("trigger_date") or "")):
            raise ValueError(f"Missing or regressed review evidence_cutoff: {key}")
    omitted = [key for key in pending if key not in seen]
    if omitted:
        raise ValueError(f"Missing pending reviews: {omitted}")
    return {"id": record["id"], "checked_pending": len(pending),
            "checked_withdrawn_sources": len(withdrawn), "checked_withdrawn_handoffs": len(revoked)}


def _used_sources(record):
    refs = []
    def visit(value):
        if isinstance(value, dict):
            if {"path", "sha256"}.issubset(value):
                refs.append(value)
            else:
                for key, nested in value.items():
                    if key != "withdrawn_sources":
                        visit(nested)
        elif isinstance(value, list):
            for nested in value:
                visit(nested)
    visit(record)
    return refs


def check_adoption_lifecycle(root, as_of, frozen_record):
    """Recheck explicit withdrawal/supersession, not merely a newer state file."""
    _date(as_of)
    identity = frozen_record["id"]
    source_hashes = {ref["sha256"] for ref in _used_sources(frozen_record)}
    result = {"status": "active", "reason": "No adopted withdrawal or supersession", "evidence": []}
    records, _, _ = _adoption_history(root, as_of)
    for path, record in records:
        if record["status"] not in {"adopted", "withdrawn"}:
            continue
        withdrawn = source_hashes.intersection(ref["sha256"] for ref in record.get("withdrawn_sources", []))
        if withdrawn or identity in record.get("supersedes", []):
            status = "withdrawn" if withdrawn or record["status"] == "withdrawn" else "superseded"
            if result["status"] != "withdrawn":
                result["status"] = status
            result["reason"] = "Frozen maintenance source explicitly withdrawn or superseded"
            result["evidence"].append(file_ref(_owner(path), path, as_of=record["as_of"]))
    return result


def evaluate_repair_exit(observations, trading_days, *, calendar=None):
    """R21 only: three supplied consecutive A-share sessions, complete same-day data."""
    if len(trading_days) != 3 or trading_days != sorted(set(trading_days)):
        raise ValueError("Supply exactly three consecutive authoritative A-share trading days")
    for day in trading_days:
        _date(day)
    if calendar is None:
        raise ValueError("Authoritative trading calendar required to establish consecutiveness")
    if calendar != sorted(set(calendar)):
        raise ValueError("Trading calendar must be sorted and unique")
    for day in calendar:
        _date(day)
    positions = [calendar.index(day) if day in calendar else -1 for day in trading_days]
    if positions[0] < 0 or positions != list(range(positions[0], positions[0] + 3)):
        raise ValueError("R21 window skips or invents a trading session")
    by_day = {}
    for row in observations:
        day = _date(row["date"])
        if day not in trading_days or day in by_day:
            raise ValueError("Observation date is outside the declared window or duplicated")
        if row.get("margin_basis") != "complete_daily_change" or row.get("index_basis") != "official_close":
            raise ValueError("R21 requires full margin change and official index close")
        by_day[day] = row
    results = []
    for day in trading_days:
        row = by_day.get(day, {})
        values = [row.get(key) for key in ("turnover_trillion", "margin_change_yi", "star50_close")]
        if any(value is not None and (type(value) not in {int, float} or not math.isfinite(value)) for value in values):
            raise ValueError("R21 values must be finite numbers or null")
        comparisons = [None if value is None else value > threshold if index < 2 else value >= threshold
                       for index, (value, threshold) in enumerate(zip(values, (1.6, -150, 1516.2)))]
        results.append("not_met" if False in comparisons else "unknown" if None in comparisons else "met")
    return "not_met" if "not_met" in results else "unknown" if "unknown" in results else "met"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    sub = parser.add_subparsers(dest="command", required=True)
    path_parser = sub.add_parser("path")
    path_parser.add_argument("--date", required=True)
    path_parser.add_argument("--kind", choices=sorted(KINDS), required=True)
    path_parser.add_argument("--revision", type=int)
    path_parser.add_argument("--next", action="store_true")
    validate_parser = sub.add_parser("validate")
    validate_parser.add_argument("file", type=Path)
    continuity = sub.add_parser("check-continuity", help="Check a proposed adoption file without writing it")
    continuity.add_argument("file", type=Path)
    for command, help_text in (("select", "Select a compatible adopted handoff"),
                               ("diagnose", "Read-only method comparison, pending reviews and withdrawals")):
        method_parser = sub.add_parser(command, help=help_text)
        method_parser.add_argument("--date", required=True)
        method_parser.add_argument("--canonical", default="framework/investment_framework.md")
        method_parser.add_argument("--compact", default="framework/investment_framework_compact.md")
    args = parser.parse_args()
    if args.command == "path":
        revision = next_revision(args.root, args.date) if args.next else args.revision
        print(weekly_path(args.root, args.date, args.kind, revision))
    elif args.command == "validate":
        validate_handoff(_load_json(args.file.read_text()), args.root)
        print("valid: provenance and structure checked; semantics require review")
    elif args.command == "check-continuity":
        try:
            result = check_continuity(args.root, _load_json(args.file.read_text()))
        except (ValueError, KeyError, TypeError, OSError) as exc:
            parser.error(str(exc))
        print(json.dumps({"read_only": True, "passed": True, **result}, ensure_ascii=False, indent=2))
    else:
        methods = {role: file_ref(args.root, getattr(args, role)) for role in ("canonical", "compact")}
        lookup = select_adopted if args.command == "select" else diagnose_adoption
        print(json.dumps(lookup(args.root, args.date, methods), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
