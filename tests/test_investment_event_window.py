import json
from pathlib import Path
import subprocess
import sys
import unittest

from scripts.investment_event_window import evaluate


class EventWindowTests(unittest.TestCase):
    def check_event(self, **updates):
        inputs = dict(company="HK-01810", event_id="CN-NBS-20261215",
                      as_of="2026-12-13T15:48:00+08:00",
                      scheduled_at="2026-12-15T10:00:00+08:00",
                      exposure="material", basis="手机与汽车零售关联库存变现", plan="ready")
        result = evaluate(**{**inputs, **updates})
        self.assertTrue(result["diagnostic_only"])
        self.assertFalse(result["automatic_release"])
        return result

    def test_weekly_and_company_cutoffs_have_distinct_results(self):
        earlier = self.check_event(as_of="2026-12-13T02:00:00+08:00")
        later = self.check_event()
        self.assertEqual((earlier["remaining_seconds"], earlier["phase"], earlier["restriction"]),
                         (56 * 3600, "outside_window", "not_triggered"))
        self.assertEqual((later["remaining_seconds"], later["phase"], later["restriction"]),
                         (151920, "in_window", "freeze"))
        self.assertEqual(later["event_id"], earlier["event_id"])

    def test_strict_positive_inclusive_48h_across_time_zones(self):
        for instant, phase, restriction in (
            ("2026-12-13T01:59:59.999999Z", "outside_window", "not_triggered"),
            ("2026-12-12T21:00:00-05:00", "in_window", "freeze"),
            ("2026-12-15T01:59:59.999999Z", "in_window", "freeze"),
            ("2026-12-15T02:00:00Z", "due_unconfirmed", "retain_pending_evidence"),
            ("2026-12-15T02:00:01Z", "due_unconfirmed", "retain_pending_evidence"),
        ):
            with self.subTest(instant=instant):
                result = self.check_event(as_of=instant)
                self.assertEqual((result["phase"], result["restriction"]), (phase, restriction))

    def test_uncertain_time_ranges_do_not_pick_a_convenient_endpoint(self):
        for start, end, phase in (
            ("13T15:47", "13T15:49", "unknown"),
            ("14T10:00", "15T15:48", "in_window"),
            ("15T15:48", "15T15:49", "unknown"),
            ("15T15:49", "15T16:20", "outside_window"),
            ("13T15:00", "13T15:48", "due_unconfirmed"),
        ):
            with self.subTest(start=start, end=end):
                result = self.check_event(scheduled_at=f"2026-12-{start}+08:00",
                                          scheduled_until=f"2026-12-{end}+08:00")
                self.assertEqual(result["phase"], phase)
                self.assertIsNone(result["remaining_seconds"])
                self.assertEqual(len(result["remaining_range_seconds"]), 2)
        result = self.check_event(scheduled_at=None)
        self.assertEqual((result["phase"], result["restriction"]), ("unknown", "retain_pending_evidence"))

    def test_publication_overrides_schedule_only_when_known(self):
        later = self.check_event(published_at="2026-12-13T07:48:01Z")
        self.assertEqual(later, self.check_event())
        for actual in ("2026-12-13T07:48:00Z", "2026-12-13T07:00:00Z"):
            result = self.check_event(published_at=actual, plan="missing")
            self.assertEqual((result["phase"], result["restriction"]), ("published", "review_required"))
            self.assertIsNone(result["remaining_seconds"])
        result = self.check_event(scheduled_at=None, published_at="2026-12-13T07:00:00Z")
        self.assertEqual(result["published_at"], "2026-12-13T15:00:00+08:00")

    def test_plan_and_exposure_are_distinct_from_time(self):
        outside = "2026-12-13T02:00:00+08:00"
        self.assertEqual(self.check_event(as_of=outside, plan="missing")["restriction"], "freeze")
        self.assertEqual(self.check_event(as_of=outside, plan="unknown")["restriction"],
                         "retain_pending_evidence")
        self.assertEqual(self.check_event(scheduled_at=None, plan="missing")["restriction"], "freeze")
        self.assertEqual(self.check_event(plan="unknown")["restriction"], "freeze")
        self.assertEqual(self.check_event(exposure="none", basis="未经营相关业务", plan="missing")
                         ["restriction"], "not_applicable")
        result = self.check_event(company="SH-600036", exposure="unknown", basis=None, plan="missing")
        self.assertEqual((result["phase"], result["restriction"]), ("in_window", "retain_pending_evidence"))

    def test_invalid_times_and_unsubstantiated_exposure(self):
        for kwargs in (dict(as_of="2026-12-13"), dict(scheduled_at="2026-12-15T10:00"),
                       dict(published_at="2026-12-15"), dict(scheduled_until="2026-12-14T00:00Z"),
                       dict(scheduled_at=None, scheduled_until="2026-12-14T00:00Z"),
                       dict(basis="  "), dict(exposure="none", basis=None), dict(exposure="irrelevant"),
                       dict(plan="done")):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.check_event(**kwargs)

    def test_cli_accepts_explicit_cutoff_and_no_schedule(self):
        path = Path(__file__).resolve().parents[1] / "scripts/investment_event_window.py"
        out = subprocess.run([sys.executable, "-B", str(path), "--as-of", "2026-12-13T01:00:00Z"],
                             check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(out.stdout), evaluate(as_of="2026-12-13T01:00:00Z"))


if __name__ == "__main__":
    unittest.main()
