"""Offline index for the weekly stock review. Research evidence only, never an adoption.

Group comparable formal deliveries by frozen batch, security and data pack.
The interval applies to verified research receipt times in Asia/Shanghai,
not valuation dates, peer availability, price publication or trade times.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
import argparse
import hashlib
import json

if __package__:
    from . import earnings_scorecard as cards, research_exchange as exchange, research_paths as paths
    from . import research_runner as runner
    from .stock_ai_watchlist import ZONE, cutoff
else:
    import earnings_scorecard as cards, research_exchange as exchange, research_paths as paths
    import research_runner as runner
    from stock_ai_watchlist import ZONE, cutoff


SCOPES = ("entry", "add", "holding")


def _receipt(run, root, task_id, generator, report, price, by):
    """A report alone (including a recovery candidate) cannot date the pair."""
    folder = run / "execution" / task_id / generator
    for attempt in (folder, folder / "retry-1"):
        path = attempt / "accepted.json"
        if not path.is_file():
            continue
        raw = exchange._strict_json(path.read_bytes(), "acceptance manifest")
        if not isinstance(raw, dict) or not isinstance(raw.get("results"), list):
            raise ValueError("malformed acceptance manifest")
        if cutoff(raw["created_at"]) > by:
            continue
        candidate = [x for x in raw["results"] if x["task_id"] == task_id
                     and x["generator"] == generator and x["status"] == "completed"]
        if not candidate or candidate[0]["report"] != report or candidate[0]["price_map"] != price:
            continue
        accepted = exchange.load_results(path, run / "request.json", root, grok_supplement=generator == "grok")
        exchange.require(accepted == raw, "acceptance manifest changed during review")
        return path.relative_to(root).as_posix(), max(cutoff(raw["created_at"]), cutoff(candidate[0]["completed_at"]))
    raise ValueError("no verified paired acceptance within cutoff")


def _descriptor(root, path, raw):
    return dict(path=path.relative_to(root).as_posix(), sha256=hashlib.sha256(raw).hexdigest())


def _delivery(root, item, by, batches):
    run, generator, report, card, available, price_path = item
    security = price_path.parent.name
    price_raw = price_path.read_bytes()
    report_raw = report.read_bytes()
    ref, price_ref = _descriptor(root, report, report_raw), _descriptor(root, price_path, price_raw)
    receipt, accepted_at = _receipt(run, root, security, generator, ref, price_ref, by)
    if run not in batches:
        request = exchange.load_request(run / "request.json")
        hashes, snapshot = runner.snapshot_hashes(run)
        exchange.require(request["batch_id"] == run.name and request["valuation_date"] == run.parent.name,
                         "request identity mismatch")
        batches[run] = request, hashes, snapshot
    request, hashes, snapshot = batches[run]
    task, = (x for x in request["tasks"] if x["task_id"] == security)
    context = runner.scorecard_input(run, snapshot, task, generator)
    exchange.require(context is not None, "no frozen earnings input")
    baseline = snapshot["research_baselines"].get(security + "/" + generator)
    if baseline is not None:
        path = (run / "framework-snapshot" / baseline["path"]).relative_to(root).as_posix()
        baseline = dict(report_path=path, sha256=baseline["sha256"])
    frozen = dict(delivery=runner.delivery_contract(snapshot), earnings_input=context,
                  research_validation=snapshot["research_validation"], research_baseline=baseline,
                  d5_instances=runner.research_consistency.d5_instances_enabled(
                      (run / "framework-snapshot" / runner.FRAMEWORKS[0]).read_bytes()))
    document = exchange._strict_json(price_raw, "formal price map")
    body = report_raw.decode()
    exchange.require(cards.extract(body) == card, "scorecard changed during review")
    runner.validate_research_report(body, document, frozen, request, root, new_delivery=False)
    controls = document["research_controls"]
    return dict(batch_id=run.name, security=security, valuation_date=request["valuation_date"],
                pack_sha256=task["data_pack"]["sha256"], method_file_sha256=hashes[runner.FRAMEWORKS[0]],
                generator=generator, research_at=max(available, accepted_at).isoformat(),
                receipt=receipt, report=ref, price_map=price_ref,
                controls={scope: controls[scope] for scope in SCOPES},
                n_forecasts=len(card["forecasts"]), review_statuses=[r["status"] for r in card["reviews"]])


def summarize(rows, after, by):
    """Include a prior seat for a delayed peer, but never count the old report twice."""
    groups = defaultdict(list)
    for row in rows:
        if cutoff(row["research_at"]) <= by:
            key = tuple(row[k] for k in ("batch_id", "security", "pack_sha256", "method_file_sha256"))
            groups[key].append(row)
    comparisons, fresh = [], []
    for key, members in sorted(groups.items()):
        new = [r for r in members if after < cutoff(r["research_at"])]
        if not new:
            continue
        exchange.require(len({r["generator"] for r in members}) == len(members), "ambiguous producer in group")
        fresh.extend(new)
        if len(members) < 2:
            continue
        differences = [s for s in SCOPES if len({r["controls"][s]["status"] for r in members}) > 1]
        comparisons.append(dict(batch_id=key[0], security=key[1], pack_sha256=key[2],
                                generators=sorted(r["generator"] for r in members), different_scopes=differences,
                                eligibility_diff=len({r["controls"]["entry"]["status"] == "eligible"
                                                       for r in members}) > 1))
    return dict(new_reports=len(fresh), new_forecasts=sum(r["n_forecasts"] for r in fresh),
                review_records=dict(Counter(s for r in fresh for s in r["review_statuses"])),
                comparable_groups=len(comparisons),
                different_groups={s: sum(s in g["different_scopes"] for g in comparisons) for s in SCOPES},
                entry_eligibility_diff=sum(g["eligibility_diff"] for g in comparisons),
                groups=comparisons)


def collect(root, after, by):
    """Read only named v4 scorecard pairs. Missing artifacts are gaps, not negative calls."""
    root = Path(root).resolve()
    if not after < by:
        raise ValueError("empty or reversed research window")
    candidates, gaps = defaultdict(list), []
    first = (after + timedelta(microseconds=1)).date().isoformat()
    last = by.date().isoformat()
    for market, code in paths.company_identities(root):
        for gen in cards.PRODUCERS:
            for path in paths.company_runs(market, code, last, root, generator=gen):
                day = path.parent.parent.name
                report = paths.company_path(market, code, day, "research", root, generator=gen)
                try:
                    raw = report.read_bytes()
                    card = cards.extract(raw.decode(), required=False)
                    if card is None:
                        continue
                    exchange.require((card["code"], card["generator"], card["valuation_date"]) ==
                                     (code + "." + market, gen, day), "scorecard identity mismatch")
                    stamp = cards.completion(root, report, hashlib.sha256(raw).hexdigest(), card)
                    if stamp is None:
                        raise ValueError("no verified completion time")
                    available = cutoff(stamp)
                    if available <= by:
                        run = root / "output/runs/investment" / day / card["batch_id"]
                        candidates[(run, path.parent.name)].append((run, gen, report, card, available, path))
                except (ValueError, KeyError, TypeError, OSError) as exc:
                    if day >= first:
                        gaps.append(dict(report=report.relative_to(root).as_posix(), reason=str(exc)))
    rows, batches = [], {}
    for members in candidates.values():
        accepted = []
        for item in members:
            try:
                accepted.append(_delivery(root, item, by, batches))
            except (ValueError, KeyError, TypeError, OSError) as exc:
                if item[4] > after or item[0].parent.name >= first:
                    gaps.append(dict(report=item[2].relative_to(root).as_posix(), reason=str(exc)))
        if any(cutoff(r["research_at"]) > after for r in accepted):
            rows.extend(accepted)
    return dict(diagnostic_only=True, after_exclusive=after.isoformat(), through_inclusive=by.isoformat(),
                scope="formal v4 scorecard pairs with verifiable research receipts, not publication or returns",
                **summarize(rows, after, by), gaps=gaps, deliveries=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=paths.ROOT)
    parser.add_argument("--after", required=True, help="prior cutoff, exclusive (Shanghai date or ISO instant)")
    parser.add_argument("--as-of", required=True, help="inclusive Shanghai date or ISO instant")
    args = parser.parse_args()
    now = datetime.now(ZONE)
    by = cutoff(args.as_of)
    if by.date() > now.date() or (len(args.as_of) > 10 and by > now):
        parser.error("future review date")
    print(json.dumps(collect(args.data_root, cutoff(args.after), min(by, now)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
