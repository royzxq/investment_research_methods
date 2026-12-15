"""Offline comparison of prepared inputs, not a model run or an evaluation of answers."""
from collections import Counter
import argparse
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path.cwd()))
from scripts import research_review_inputs as inputs, research_runner as runner
from scripts.research_exchange import require


def replay(root, name):
    run = root / "output/runs/investment" / name
    hashes, snap = runner.snapshot_hashes(run)  # Never attempt migration on a missing snapshot.
    require(snap.get("review_guidance") == runner.REVIEW_GUIDANCE and "review_checklist" not in snap,
            "expected original, pre-checklist v11 batch")
    raw = (run / "request.json").read_bytes()
    request, _, packs, frozen = runner.verify_prepared(run, raw, root, include_supplement=True)
    folder = run / "framework-snapshot"
    handoff = snap["maintenance"]["handoff"]
    body = (folder / handoff["path"]).read_bytes()
    require(runner.sha(body) == handoff["sha256"], "handoff mismatch")
    record = json.loads(body)
    index = inputs.index(folder, dict(snap, review_checklist=inputs.VERSION), request)
    tasks = {v["task_id"]: v for v in request["tasks"]}
    rows, counts = [], Counter()
    for (company, generator), original in frozen.items():
        task = tasks[company]
        before = original["prompt"]
        expected = [(i, r["trigger_id"], r.get("trigger_date")) for i, r in enumerate(record["reviews"], 1)
                    if r["company"] == company and r["status"] == "pending"]
        selected = inputs.for_task(index, company, generator, original["research_baseline"])
        args = {k: original[k] for k in ("maintenance", "research_validation", "research_baseline", "delivery",
                "evidence_workflow", "ai_watchlist", "single_copy_inputs", "d5_instances", "review_guidance")}
        after = runner.make_prompt(request, task, generator, packs[company], root, hashes, original["targets"],
                                   review_checklist=selected, **args)
        block = inputs.instructions(selected, task, generator).encode()
        require(inputs.START.encode() not in before, "baseline already includes the worksheet")
        if not expected:
            require(after == before, "changed an unrelated input")
            counts["unchanged_prompts"] += 1
        else:
            require(block and after.count(block) == 1 and after.replace(block, b"") == before,
                    "unexpected change outside the checklist")
            payload = json.loads(after.decode().split(inputs.START)[1].split(inputs.END)[0])
            require((payload["company"], payload["generator"], payload["handoff_sha256"]) ==
                    (company, generator, handoff["sha256"]), "unexpected scope or handoff")
            actual = [(q["position"], q["trigger_id"], q["trigger_date"]) for q in payload["issues"]]
            require(actual == expected, "missing, extra or merged issue")
            for q in payload["issues"]:
                original_row = record["reviews"][q["position"] - 1]
                require(q["question"] == original_row["current_followup"], "question drift")
            counts["affected_prompts"] += 1
            counts["question_copies"] += len(actual)
            counts["old_literal_rule_id"] += sum(key.encode() in before for _, key, _ in expected)
        rows.append(dict(company=company, generator=generator, positions=[n for n, _, _ in expected],
                         original_sha256=runner.sha(before), simulated_sha256=runner.sha(after),
                         extra_bytes=len(after) - len(before)))
    return dict(batch=name, request=runner.sha(raw), snapshot=runner.sha((folder / "manifest.json").read_bytes()),
                handoff=handoff["sha256"], counts=dict(counts), prompts=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=Path.cwd())
    options = parser.parse_args()
    batches = ("2026-12-14/c0a7a63330c44ebe9c1332882b5e3be9", "2026-12-15/25e8739ede684fab99f80b5f8b16094e")
    print(json.dumps([replay(options.data_root.resolve(), name) for name in batches], indent=2))
