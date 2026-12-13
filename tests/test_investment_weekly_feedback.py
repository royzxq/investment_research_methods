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
        other = feedback.summarize(rows[1:], self.after, self.by)
        self.assertEqual(other["different_groups"]["entry"], 1)
        self.assertEqual(other["entry_eligibility_diff"], 0)

    def test_late_peer_brings_old_baseline_without_recounting_it(self):
        rows = [self.row("codex", when="2026-10-05"), self.row("grok", "unknown", "2026-10-07"),
                self.row("dsh", "blocked", "2026-10-08")]
        out = feedback.summarize(rows, self.after, self.by)
        self.assertEqual((out["new_reports"], out["new_forecasts"]), (1, 2))
        self.assertEqual(out["review_records"], {"unavailable": 1})
        self.assertEqual(out["groups"][0]["generators"], ["codex", "grok"])
        self.assertFalse(feedback.summarize(rows[:1], self.after, self.by)["groups"])

    def test_do_not_compare_other_method_batch_security_pack_or_duplicate(self):
        a, b = self.row("codex"), self.row("dsh", "blocked")
        for key in ("security", "batch_id", "method_file_sha256", "pack_sha256"):
            different = deepcopy(b)
            different[key] = "other"
            self.assertEqual(feedback.summarize([a, different], self.after, self.by)["groups"], [])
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
        price.write_bytes(price.read_bytes() + b" ")
        self.assertEqual(data, json.loads(price.read_bytes()))
        changed = feedback.collect(root, self.after, self.by)
        self.assertEqual((changed["new_reports"], changed["comparable_groups"]), (1, 0))
        self.assertEqual(len(changed["gaps"]), 1)
