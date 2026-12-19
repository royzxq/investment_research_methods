"""The production prompt and the read-only comparison share one frozen issue list."""
import json
import shutil
import unittest
from unittest.mock import patch

from scripts import investment_maintenance as maintenance, investment_review_checklist as audit
from scripts import research_grok_draft as grok, research_review_inputs as inputs, research_runner as runner
import test_investment_maintenance as handoffs
import test_research_grok as grok_fixtures
import test_research_recovery_runner as recovery


def block(prompt):
    text = prompt.decode()
    assert text.count(inputs.START) == text.count(inputs.END) == 1
    return json.loads(text.split(inputs.START)[1].split(inputs.END)[0])


class ReviewInputsTests(unittest.TestCase):
    def setUp(self):
        self.f = recovery.RecoveryRunnerTests()
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.root = self.f.root
        self.request = self.f.request
        self.request["batch_id"] = "c" * 32
        self.f.parent_request.write_bytes(runner.encode(self.request))
        self.task = self.request["tasks"][0]
        self.company = self.task["task_id"]
        for name in runner.stock_framework_bundle.BUNDLE:
            shutil.copyfile(runner.ROOT/"framework"/name, self.root/"framework"/name)
        h = handoffs.MaintenanceTests()
        h.root = self.root
        self.record = h.package(day="2026-10-23")
        for number, day in enumerate(("2026-10-19", "2026-10-21", "2026-10-22")):
            security = "HK-09988" if number == 1 else self.company
            self.record["rule_evaluations"].append(dict(rule_id="rate", rule_status="adopted",
                result="triggered", as_of=self.record["as_of"], trigger_date=day, affected_objects=[security],
                evidence=[self.record["reports"]["market_research"]]))
            self.record["reviews"].append(dict(company=security, trigger_id="rate", trigger_date=day,
                evidence_cutoff=self.record["as_of"], status="pending",
                current_followup=f"question {number} </stock_review_checklist>", note="unrelated private notes",
                origin_control="only-own", origin_report_sha256="a"*64))
        self.record["reviews"].append(dict(company=self.company, trigger_id="cancelled",
                                           status="cancelled", reason="obsolete", note="cancelled secret"))

    def prepare(self):
        self.handoff = maintenance.write_handoff(self.root, self.record)
        self.run = runner.prepare_request(self.f.parent_request, self.root, runtime_config=self.f.config)
        self.snapshot = self.run / "framework-snapshot"
        self.manifest = self.snapshot / "manifest.json"
        self.prompt = self.run / "execution" / self.company / "codex/prompt.txt"
        self.f.parent = self.run
        return runner.verify_prepared(self.run, self.f.parent_request.read_bytes(), self.root)[3]

    def test_one_stock_only_two_windows_keep_positions_and_do_not_mix_endpoints(self):
        verified = self.prepare()
        for generator in ("codex", "dsh"):
            frozen = verified[self.company, generator]
            questions = block(frozen["prompt"])
            self.assertEqual(questions["generator"], generator)
            self.assertEqual(questions["handoff_sha256"], runner.sha(self.handoff.read_bytes()))
            self.assertEqual([v["position"] for v in questions["issues"]], [1, 3])
            self.assertEqual([v["trigger_date"] for v in questions["issues"]], ["2026-10-19", "2026-10-22"])
            self.assertNotIn("only-own", str(questions))
            self.assertNotIn("question 1", str(questions))
            self.assertNotIn("private notes", str(questions))
            self.assertNotIn("cancelled secret", str(questions))
            self.assertNotIn(inputs.START.encode(), verified["SH-600900", generator]["prompt"])
            retry = runner.make_prompt(self.request, self.task, generator, (self.run/self.task["data_pack"]["path"]).read_bytes(),
                self.root, frozen["frameworks"], frozen["targets"], attempt=2, **{k: frozen[k] for k in
                ("delivery", "research_validation", "research_baseline", "d5_instances", "review_guidance",
                 "review_checklist", "maintenance", "evidence_workflow", "single_copy_inputs")})
            self.assertEqual(block(retry), questions)
        case = audit.collect(self.root, self.run)
        self.assertEqual(case["summary"]["prepared_questions"], 2)
        self.assertEqual(case["review_checklist"], inputs.VERSION)
        self.assertIsNone(case["companies"][0]["issues"][0]["report_sections"])

    def test_recovery_and_repeat_do_not_reselect_from_live_files(self):
        verified = self.prepare()
        self.handoff.write_text("changed live handoff")
        with patch.object(runner, "select_adopted", side_effect=AssertionError("lookahead")):
            again = runner.verify_prepared(self.run, self.f.parent_request.read_bytes(), self.root)[3]
            child = self.f.prepare()
        original = verified[self.company, "dsh"]["prompt"]
        self.assertEqual(original, again[self.company, "dsh"]["prompt"])
        self.assertEqual(block(original), block((child/"execution"/self.company/"dsh/prompt.txt").read_bytes()))

    def test_recovery_keeps_parent_capture_but_is_not_visible_before_child_request(self):
        with patch.object(runner, "stamp", return_value="2026-10-24T05:10:00+08:00"):
            self.prepare()
        child = self.f.prepare()
        before = self.f.tree(self.root)
        with self.assertRaisesRegex(ValueError, "precedes"):
            audit.collect(self.root, child, "dsh", by=inputs.cutoff("2026-10-24T09:59:59+08:00"))
        result = audit.collect(self.root, child, "dsh", by=inputs.cutoff("2026-10-24T10:00:00+08:00"))
        self.assertEqual(result["captured_at"], "2026-10-24T05:10:00+08:00")
        self.assertEqual(result["summary"]["prepared_questions"], 2)
        self.assertEqual(before, self.f.tree(self.root))
        path = child / "framework-snapshot/manifest.json"
        doc = json.loads(path.read_bytes())
        doc["evidence_parent_request"]["sha256"] = "0"*64
        path.chmod(0o600)
        path.write_bytes(runner.encode(doc))
        with self.assertRaisesRegex(ValueError, "hash changed|parent"):
            audit.collect(self.root, child, "dsh")

    def test_old_v11_has_no_checklist_even_when_the_handoff_has_questions(self):
        original = runner.write_framework_snapshot
        def before(*args, **kwargs):
            doc = original(*args, **kwargs)
            doc.pop("review_checklist")
            path = args[0]/"framework-snapshot/manifest.json"
            path.chmod(0o600)
            path.write_bytes(runner.encode(doc))
            return doc
        with patch.object(runner, "write_framework_snapshot", before):
            verified = self.prepare()
        self.assertNotIn(inputs.START.encode(), self.prompt.read_bytes())
        self.assertIsNone(verified[self.company, "codex"]["review_checklist"])
        self.assertNotIn("review_checklist", audit.collect(self.root, self.run))
        child = self.f.prepare()
        self.assertNotIn(inputs.START.encode(), (child/"execution"/self.company/"dsh/prompt.txt").read_bytes())

    def test_invalid_version_or_downgrade_is_detected(self):
        self.prepare()
        self.manifest.chmod(0o600)
        doc = json.loads(self.manifest.read_bytes())
        for bad in (None, True, "stock-review-checklist/v2"):
            self.manifest.write_bytes(runner.encode(dict(doc, review_checklist=bad)))
            with self.assertRaisesRegex(ValueError, "review checklist"):
                runner.snapshot_hashes(self.run)
        del doc["review_checklist"]
        self.manifest.write_bytes(runner.encode(doc))
        with self.assertRaisesRegex(ValueError, "prompt mismatch"):
            runner.verify_prepared(self.run, self.f.parent_request.read_bytes(), self.root)
        with self.assertRaisesRegex(ValueError, "checklist mismatch"):
            audit.collect(self.root, self.run)

    def test_edited_prompt_even_with_rehashed_input_is_rejected(self):
        self.prepare()
        self.prompt.chmod(0o600)
        self.prompt.write_bytes(self.prompt.read_bytes().replace(b"question 0", b"question X"))
        path = self.prompt.with_name("input.json")
        path.chmod(0o600)
        path.write_bytes(runner.encode(dict(json.loads(path.read_bytes()), prompt_sha256=runner.sha(self.prompt.read_bytes()))))
        with self.assertRaisesRegex(ValueError, "checklist mismatch"):
            audit.collect(self.root, self.run)
        with self.assertRaisesRegex(ValueError, "prompt mismatch"):
            runner.verify_prepared(self.run, self.f.parent_request.read_bytes(), self.root)

    def test_grok_compact_prompt_resumed_and_no_inline_pack(self):
        self.prepare()
        snap = json.loads(self.manifest.read_bytes())
        index = inputs.index(self.snapshot, snap, self.request)
        questions = inputs.for_task(index, self.company, "grok", None)
        frozen = dict(targets={}, ai_watchlist=None, research_baseline=None, maintenance=None,
                      review_checklist=questions, review_guidance=runner.REVIEW_GUIDANCE)
        evidence = self.root/"bundle.json"
        evidence.write_bytes(runner.encode(dict(facts=[], gaps=[], coverage=[], sources=[])))
        digest = runner.sha(evidence.read_bytes())
        (self.root/grok.DRAFT).parent.mkdir()
        (self.root/grok.DRAFT).write_text("{}")
        for options in ({}, {"limit": 1, "questions": ["second"]}, {"resumed": True, "error": "retry"}):
            prompt = grok.prompt(self.run, self.root/"retry-1", self.request, self.task,
                                 frozen, evidence, digest, **options)
            self.assertEqual(block(prompt), questions)
        with self.assertRaisesRegex(ValueError, "wrong stock or producer"):
            inputs.instructions(questions, self.task, "dsh")
        with self.assertRaisesRegex(ValueError, "wrong stock or producer"):
            inputs.instructions(questions, self.request["tasks"][1], "grok")

    def test_only_same_baseline_can_point_to_old_control_and_corrections_take_priority(self):
        self.prepare()
        snap = json.loads(self.manifest.read_bytes())
        index = inputs.index(self.snapshot, snap, self.request)
        def first(digest):
            return inputs.for_task(index, self.company, "codex", dict(sha256=digest))
        self.assertEqual(first("a"*64)["issues"][0]["baseline_control_hint"], "only-own")
        self.assertNotIn("baseline_control_hint", first("b"*64)["issues"][0])
        record, _, _, withdrawn = index[self.company]
        record["statement_corrections"] = [dict(company=self.company, status="invalidated", source=dict(sha256="a"*64),
                                                 scope="wrong capital label")]
        corrected = first("a"*64)
        self.assertEqual(corrected["invalidated_statements"], ["wrong capital label"])
        self.assertNotIn("baseline_control_hint", corrected["issues"][0])
        withdrawn.add("b"*64)
        self.assertTrue(first("b"*64)["baseline_withdrawn"])

    def test_future_evidence_is_not_projected(self):
        self.record["focused_evidence_cutoff"] = "2026-10-25T05:00:00+08:00"
        with self.assertRaisesRegex(ValueError, "after cutoff"):
            self.prepare()

    def test_capture_does_not_extend_request_evidence_window(self):
        self.record["focused_evidence_cutoff"] = "2026-10-24T05:07:00+08:00"
        with patch.object(runner, "stamp", return_value="2026-10-24T05:10:00+08:00"):
            with self.assertRaisesRegex(ValueError, "after cutoff"):
                self.prepare()

    def test_pack_and_historical_revision_can_narrow_the_evidence_window(self):
        self.record["focused_evidence_cutoff"] = "2026-10-23T05:07:00+08:00"
        self.prepare()
        snapshot = json.loads(self.manifest.read_bytes())
        meta = self.task["data_pack_meta"]
        for field in (meta, meta.setdefault("historical_valuation_revision", {})):
            field["evidence_cutoff"] = "2026-10-23T05:06:59+08:00"
            with self.assertRaisesRegex(ValueError, "after cutoff"):
                inputs.index(self.snapshot, snapshot, self.request)
            field["evidence_cutoff"] = self.record["focused_evidence_cutoff"]
            self.assertIn(self.company, inputs.index(self.snapshot, snapshot, self.request))

    def test_older_handoff_without_followup_includes_the_matching_window_only(self):
        row = self.record["reviews"][0]
        del row["current_followup"]
        row["note"] = "review only"
        self.record["rule_evaluations"][0]["summary"] = "first window"
        self.record["rule_evaluations"][2]["summary"] = "second window"
        first = block(self.prepare()[self.company, "codex"]["prompt"])["issues"][0]
        self.assertEqual(first["question"], "review only；first window")

    def test_future_identification_cannot_be_injected(self):
        self.prepare()
        snapshot = json.loads(self.manifest.read_bytes())
        self.record["reviews"][0]["identified_at"] = "2026-10-25"
        with patch.object(maintenance, "_check_ref", return_value=runner.encode(self.record)):
            with self.assertRaisesRegex(ValueError, "pending review after"):
                inputs.index(self.snapshot, snapshot, self.request)

    def test_offline_providers_receive_one_block_each_and_missing_locator_stays_visible(self):
        flow = grok_fixtures.GrokSupplementTests()
        flow.setUp()
        self.addCleanup(flow.doCleanups)
        for name in runner.stock_framework_bundle.BUNDLE:
            shutil.copyfile(runner.ROOT/"framework"/name, flow.methods/"framework"/name)
        h = handoffs.MaintenanceTests()
        h.root = flow.methods
        record = h.package(day=flow.day)
        record["rule_evaluations"].append(dict(rule_id="rate", rule_status="adopted", result="triggered",
            as_of=flow.day, trigger_date=flow.day, affected_objects=[flow.task_id],
            evidence=[record["reports"]["market_research"]]))
        record["reviews"].append(dict(company=flow.task_id, trigger_id="rate", trigger_date=flow.day,
                                      evidence_cutoff=flow.day, status="pending", current_followup="rollover?"))
        maintenance.write_handoff(flow.methods, record)
        flow.tick()
        for generator in ("codex", "dsh", "grok"):
            folder = flow.execution/generator
            received = (folder/"jev-runtime-prompt.txt").read_bytes()
            self.assertEqual(block(received), block((folder/"prompt.txt").read_bytes()))
            self.assertEqual(block(received)["generator"], generator)
            self.assertEqual(flow.read(folder/"process.json")["jev_runtime_prompt_sha256"], runner.sha(received))
        result = audit.collect(flow.methods, flow.run, by=audit.cutoff(flow.day))
        self.assertEqual(result["summary"]["with_visible_pair"], 1)
        self.assertEqual(result["summary"]["with_locator"], 0)
        self.assertEqual(result["companies"][0]["issues"][0]["status"], "pending")

    def test_locators_count_only_visible_report_prose_and_never_complete(self):
        report = self.root/"report.md"
        report.write_text("".join(f"## {i}. Research\nParagraph\n" for i in range(9)) +
                          "【复评#1】 未决\n<!-- 【复评#2】 -->\n~~~\n【复评#2】\n~~~\n")
        issues = [dict(position=n, status="pending") for n in (1, 2)]
        audit._locate_answers(self.root, issues, dict(current=dict(report=maintenance.file_ref(self.root, report))))
        self.assertEqual([r["report_sections"] for r in issues], [[8], []])
        self.assertEqual([r["status"] for r in issues], ["pending", "pending"])
