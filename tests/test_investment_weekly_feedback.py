"""Weekly report comparisons run on historical receipts, with no live data."""
from copy import deepcopy
from pathlib import Path
import json
import unittest
from tempfile import TemporaryDirectory

from scripts import investment_weekly_feedback as feedback
from scripts.stock_ai_watchlist import cutoff
import test_earnings_scorecard as fixtures


class WeeklyFeedbackTests(unittest.TestCase):
    def setUp(self):
        self.after = cutoff("2026-10-05")
        self.by = cutoff("2026-10-07")

    def row(self, generator, status="eligible", when="2026-10-06"):
        return dict(batch_id="a", security="HK-09988", pack_sha256="p", method_file_sha256="m",
                    generator=generator, research_at=cutoff(when).isoformat(), n_forecasts=2,
                    review_statuses=["unavailable"],
                    controls=dict(entry=dict(status=status), add=dict(status="unknown"),
                                  holding=dict(status="normal")))

    def test_three_producers_one_group_and_three_independent_scopes(self):
        rows = [self.row("codex"), self.row("grok", "unknown"), self.row("dsh", "blocked")]
        rows[2]["controls"]["holding"]["status"] = "review_required"
        out = feedback.summarize(rows, self.after, self.by)
        self.assertEqual(out["comparable_groups"], 1)
        self.assertEqual(out["entry_eligibility_diff"], 1)
        self.assertEqual(out["different_groups"], {"entry": 1, "add": 0, "holding": 1})
        review, = out["control_reviews"]
        self.assertEqual(review["different_scopes"], ["entry", "holding"])
        self.assertEqual(review["eligibility_flips"], ["entry"])
        self.assertEqual([r["generator"] for r in review["evidence"]], ["codex", "dsh", "grok"])
        other = feedback.summarize(rows[1:], self.after, self.by)
        self.assertEqual(other["different_groups"]["entry"], 1)
        self.assertEqual(other["entry_eligibility_diff"], 0)
        self.assertEqual(other["control_reviews"][0]["eligibility_flips"], [])

    def test_equal_prices_keep_add_review_with_original_refs_and_sources(self):
        rows = [self.row("dsh"), self.row("codex")]
        for r, status, refs in zip(rows, ("eligible", "blocked"), ([], ["ADD_PAUSE", "R14_CREDIT"])):
            name = r["generator"]
            r.update(valuation={"p1": {"base": 35}}, receipt=name + "/accepted.json",
                     report=dict(path=name + ".md", sha256=name + "-report"),
                     price_map=dict(path=name + ".json", sha256=name + "-map"),
                     baseline=dict(report_path=name + "-prior.md", sha256=name + "-prior"))
            r["controls"]["add"] = dict(status=status, refs=refs)
        original = deepcopy(rows)
        out = feedback.summarize(rows, self.after, self.by)
        self.assertEqual(rows, original)
        self.assertEqual((out["entry_eligibility_diff"], out["add_eligibility_diff"]), (0, 1))
        self.assertFalse(out["groups"][0]["eligibility_diff"])
        review, = out["control_reviews"]
        self.assertEqual(review["different_scopes"], ["add"])
        self.assertEqual(review["eligibility_flips"], ["add"])
        for k in ("batch_id", "security", "method_file_sha256", "pack_sha256"):
            self.assertEqual(review[k], rows[0][k])
        for source, evidence in zip(reversed(rows), review["evidence"], strict=True):
            for k in ("generator", "research_at", "receipt", "report", "price_map", "baseline"):
                self.assertEqual(evidence[k], source[k])
            self.assertEqual(evidence["controls"], {"add": source["controls"]["add"]})

    def test_missing_prices_and_legacy_rows_retain_status_only_reviews(self):
        a, b = self.row("codex"), self.row("dsh")
        a["controls"]["holding"]["status"] = "review_required"
        b["controls"]["holding"]["status"] = "exit_required"
        review, = feedback.summarize([a, b], self.after, self.by)["control_reviews"]
        self.assertEqual(review["different_scopes"], ["holding"])
        self.assertEqual(review["eligibility_flips"], [])
        self.assertEqual([r["controls"]["holding"]["status"] for r in review["evidence"]],
                         ["review_required", "exit_required"])
        self.assertIsNone(review["evidence"][0]["baseline"])
        self.assertIsNone(review["evidence"][0]["price_map"])
        b["controls"]["add"]["status"] = "blocked"
        out = feedback.summarize([a, b], self.after, self.by)
        self.assertEqual(out["control_reviews"][0]["different_scopes"], ["add", "holding"])
        self.assertEqual(out["add_eligibility_diff"], 0)

    def test_equal_statuses_with_different_prices_and_refs_do_not_create_status_review(self):
        a, b = self.row("codex", "blocked"), self.row("dsh", "blocked")
        a["controls"]["entry"]["refs"] = ["A"]
        b["controls"]["entry"]["refs"] = ["B"]
        a["valuation"], b["valuation"] = {"p1": {"base": 20}}, {"p1": {"base": 35}}
        out = feedback.summarize([a, b], self.after, self.by)
        self.assertEqual(out["comparable_groups"], 1)
        self.assertEqual(out["control_reviews"], [])

    def test_late_peer_brings_old_baseline_without_recounting_it(self):
        rows = [self.row("codex", when="2026-10-05"), self.row("grok", "unknown", "2026-10-07"),
                self.row("dsh", "blocked", "2026-10-08")]
        out = feedback.summarize(rows, self.after, self.by)
        self.assertEqual((out["new_reports"], out["new_forecasts"]), (1, 2))
        self.assertEqual(out["review_records"], {"unavailable": 1})
        self.assertEqual(out["groups"][0]["generators"], ["codex", "grok"])
        review, = out["control_reviews"]
        self.assertEqual([(r["generator"], r["new_in_window"]) for r in review["evidence"]],
                         [("codex", False), ("grok", True)])
        self.assertFalse(feedback.summarize(rows[:1], self.after, self.by)["groups"])

    def test_do_not_compare_other_method_batch_security_pack_or_duplicate(self):
        a, b = self.row("codex"), self.row("dsh", "blocked")
        for key in ("security", "batch_id", "method_file_sha256", "pack_sha256"):
            different = deepcopy(b)
            different[key] = "other"
            out = feedback.summarize([a, different], self.after, self.by)
            self.assertEqual(out["groups"], [])
            self.assertEqual(out["control_reviews"], [])
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            feedback.summarize([a, a], self.after, self.by)

    def test_missing_archive_has_no_comparable_sample(self):
        with TemporaryDirectory() as folder:
            out = feedback.collect(folder, self.after, self.by)
            self.assertEqual((out["new_reports"], out["comparable_groups"]), (0, 0))
            self.assertTrue(out["diagnostic_only"])
            with self.assertRaisesRegex(ValueError, "window"):
                feedback.collect(folder, self.by, self.after)

    def test_formal_receipts_only_and_changed_map_is_quarantined(self):
        flow = fixtures.EarningsFlowTests("test_both_seats_keep_vintages_settle_and_skip_repeat")
        flow.setUp()
        self.addCleanup(flow.doCleanups)
        flow.publish("2026-10-06", "a")
        root = Path(flow.f.methods)
        self.assertEqual(feedback.collect(root, self.after, cutoff("2026-10-06T09:59:00+08:00"))["new_reports"], 0)
        before = feedback.collect(root, self.after, self.by)
        self.assertEqual(before["gaps"], [])
        self.assertEqual((before["new_reports"], before["comparable_groups"]), (2, 1))
        price = root / before["deliveries"][0]["price_map"]["path"]
        data = json.loads(price.read_bytes())
        receipt = before["deliveries"][0]
        self.assertEqual(receipt["valuation"], data["price_map"])
        self.assertEqual(receipt["currency"], data["meta"]["currency"])
        self.assertEqual(before["groups"][0]["method_file_sha256"], receipt["method_file_sha256"])
        self.assertIn("strategy", receipt)
        self.assertIn("baseline", receipt)
        self.assertIn(receipt["reverse_check"]["status"], ("calculated", "unknown", "not_applicable"))
        self.assertNotIn("returns", receipt)
        price.write_bytes(price.read_bytes() + b" ")
        self.assertEqual(data, json.loads(price.read_bytes()))
        changed = feedback.collect(root, self.after, self.by)
        self.assertEqual((changed["new_reports"], changed["comparable_groups"]), (1, 0))
        self.assertEqual(changed["control_reviews"], [])
        self.assertEqual(len(changed["gaps"]), 1)
