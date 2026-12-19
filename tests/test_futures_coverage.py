"""Offline roll, provenance and scheduler regressions. No orders or network."""
from datetime import datetime, timedelta
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import futures_close as close, futures_coverage as coverage, futures_refresh as refresh
from scripts.futures_strategy import trend_inputs


class CoverageTests(unittest.TestCase):
    def test_real_december_roll_replay_preserves_8_additional_contract_days(self):
        sample = json.loads((close.ROOT / "research/futures/weekly/2026-12-13/evidence/contract-mapping.json").read_bytes())
        fixed = [p + "2701" for p in coverage.VENUES]
        seen, extra = [], []
        for day in ("20261207", "20261208", "20261209", "20261210", "20261211"):
            mapped = {key.split(".")[0]: coverage.mapping(key.split(".")[0],
                      [r for r in rows if r["trade_date"] == day], day) for key, rows in sample["mapping"].items()}
            roles, _ = coverage.universe(fixed, mapped, [], coverage.requested())
            for sym in coverage.trend_contracts(roles):
                venue = coverage.VENUES[sym[:-4]]
                code = sym + "." + coverage.SUFFIX[venue]
                bars = [r for r in sample["daily"][code]["records"] if r["trade_date"] <= day]
                self.assertTrue(all(r["ts_code"] == code for r in bars))
                cal = sorted(r["cal_date"] for r in sample["calendars"][venue] if str(r["is_open"]) == "1")
                result = trend_inputs(dict(contract=sym, trading_dates=cal, records=bars, as_of_date=day))
                self.assertEqual((result["market_trade_date"], result["status"]), (day, "valid"))
                seen.append((day, sym))
                if sym not in fixed:
                    extra.append(sym)
                    self.assertEqual(result["signal"], "not_triggered")
        self.assertEqual(len(set(seen)), 33)
        self.assertCountEqual(extra, ["CF2705"]*2 + ["RB2705"]*5 + ["SR2705"])

    def test_mapping_is_exactly_one_correct_product_month_venue_and_session(self):
        row = dict(ts_code="RB.SHF", trade_date="20261211", mapping_ts_code="RB2705.SHF")
        for rows in ([], [row, row], [dict(row, trade_date="20261210")], [dict(row, ts_code="M.DCE")],
                     [dict(row, mapping_ts_code="RB2705.DCE")], [dict(row, mapping_ts_code="MA2705.SHF")],
                     [dict(row, mapping_ts_code="RB2713.SHF")], [dict(row, mapping_ts_code="RB.SHF")]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                coverage.mapping("RB", rows, "20261211")

    def test_calendar_requires_the_closed_days_and_venue_too(self):
        rows = [dict(exchange="DCE", cal_date=d, is_open=i)
                for d,i in [("20261218",1), ("20261219",0), ("20261220",0), ("20261221",1)]]
        def parse(items):
            return coverage.sessions(items, "DCE", "20261218", "20261221")
        self.assertEqual(parse(rows), ["20261218", "20261221"])
        for bad in [rows[1:], rows[:1]+rows[2:], rows+[rows[0]], [dict(rows[0],exchange="SHFE")]+rows[1:]]:
            with self.assertRaises(ValueError):
                parse(bad)

    def test_anchors_and_review_scope_do_not_migrate_legacy_plan(self):
        old = dict(contracts=["M2701"], plan=dict(signal_date="2026-12-11"))
        v = dict(contracts=["SR2705","SR2709"],plan=dict(signal_date="2026-12-10"))
        conflict = dict(contracts=["RB2701"], plan=dict(signal_date="2026-12-09"))
        extra = coverage.requested(dict(candidates=[old, v]),
            dict(anchors=[dict(near_contract="MA2705",far_contract="MA2709")]),
            dict(review_scope=[dict(candidates=[conflict, old])]))
        roles, pairs = coverage.universe(["M2705"], {"M":"M2705"}, [["current","SR2705","SR2709"]], extra)
        self.assertEqual(roles["RB2701"], ["review_only"])
        self.assertEqual(roles["M2701"], ["registered"])
        self.assertEqual(roles["M2705"], ["configured","mapped"])
        self.assertEqual(len(pairs), 2)
        self.assertNotIn("SR2709",coverage.trend_contracts(roles))
        with self.assertRaises(ValueError):
            coverage.requested(anchors=[dict(near_contract="M2705",far_contract="M2709")])

    def test_old_pair_under_review_stays_an_ordered_pair_without_a_new_trend(self):
        pair = dict(contracts=["RB2705","RB2709"], plan=dict(signal_date="2026-12-10"))
        extra = coverage.requested(continuity=dict(review_scope=[dict(candidates=[pair])]))
        roles, pairs = coverage.universe(["RB2701"], {}, [], extra)
        self.assertEqual(pairs, [["review_only", "RB2705", "RB2709"]])
        self.assertEqual(coverage.trend_contracts(roles), ["RB2701"])

    def test_mapping_failure_is_unknown_and_snapshot_cannot_invent_month(self):
        def query(endpoint, params, fields):
            if endpoint == "trade_cal":
                return [dict(cal_date=coverage.shift(params["start_date"],i),exchange=params["exchange"],is_open=1)
                        for i in range(346)]
            if params["ts_code"] == "M.DCE":
                return []
            return [dict(ts_code=params["ts_code"],trade_date=params["end_date"],
                         mapping_ts_code=params["ts_code"].replace(".", "2705."))]
        doc, days = coverage.collect(query, "20261211", [p+"2701" for p in coverage.VENUES], [], coverage.requested())
        self.assertTrue(doc["issues"])
        self.assertNotIn("M", doc["mapped"])
        now = datetime(2026, 12, 11, 19, 30, tzinfo=close.ZONE)
        doc["observed_at"] = now.isoformat()
        self.assertEqual(coverage.verify(doc, "20261211", now, None, None), days)
        doc["mapped"]["RB"] = "RB2709"
        with self.assertRaisesRegex(ValueError,"contract_union"):
            coverage.verify(doc, "20261211", now, None, None)


class CloseTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.store = self.root / "store"
        self.now = datetime(2026,12,18,19,30,tzinfo=close.ZONE)

    def execute(self, **kwargs):
        return close.run(self.root,self.root,self.store,self.now,**kwargs)

    def test_first_close_and_backfill_reach_fetch_without_continuity_sources(self):
        # Exercise real manifest discovery and collection in an empty checkout.
        with (patch.object(close.subprocess, "check_output", return_value="same-commit"),
              patch.object(close.handoff, "method_fingerprint", return_value={"sha256": "same-method"}),
              patch.object(close, "calendar", return_value={"DCE": ["20261217", "20261218"]}),
              patch.object(refresh, "fetch_isolated", return_value=(None, None, "offline_probe")) as fetch):
            attempts = self.execute(since="2026-12-17")
        self.assertEqual([call.args[1] for call in fetch.call_args_list], ["20261218", "20261217"])
        self.assertEqual([a["backfill"] for a in attempts], [False, True])
        for attempt in attempts:
            self.assertEqual(attempt["detail"], "offline_probe")
            self.assertEqual(attempt["baseline"]["published"], {})
            self.assertEqual(attempt["continuity_status"], "collected")
            folder = self.root / attempt["continuity"]
            self.assertEqual({p.name for p in folder.iterdir()},
                             {"plans.json", "anchors.json", "continuity.json"})
            self.assertEqual(close.continuity.read_json(folder / "continuity.json")["consumed"], [])

    def test_closed_dates_incomplete_calendar_and_preclose_never_fetch(self):
        with patch.object(close, "assess") as assess, patch.object(close, "calendar", return_value={"DCE":[]}) as cal:
            self.assertEqual(self.execute()[0]["status"],"closed")
            cal.side_effect = ValueError("gap")
            self.assertEqual(self.execute()[0]["status"],"calendar_unavailable")
            self.now = self.now.replace(hour=17)
            self.assertEqual(self.execute()[0]["status"],"before_close")
            assess.assert_not_called()

    def test_backfill_is_dated_failed_today_does_not_prevent_prior_checks_or_retry(self):
        def assess(root, published, store, row, prior):
            if not prior and row["day"] == "2026-12-18":
                raise RuntimeError("no market data")
            path = root/(row["day"]+".json")
            path.write_text(json.dumps(dict(complete=True, as_of_date=row["day"], source_inputs=[])))
            row.update(report=path.name,sha256=refresh.digest(path.read_bytes()),status="fresh")
        with patch.object(close, "calendar",return_value={"CZCE":["20261217","20261218"]}), \
                patch.object(close, "assess",side_effect=assess) as worker:
            first = self.execute(since="2026-12-17")
            self.assertEqual([(a["status"],a["backfill"]) for a in first],[("failed",False),("fresh",True)])
            self.assertEqual(self.execute(since="2026-12-17")[0]["status"],"fresh")
            self.assertTrue(self.execute(since="2026-12-17")[0]["reused"])
            self.assertEqual(worker.call_count,3)
            self.execute(retry=True)
            self.assertEqual(worker.call_count,4)

    def test_partial_history_is_visible_and_retry_only_reopens_gaps_and_today(self):
        def assess(root, published, store, row, prior):
            gap = row["day"] == "2026-12-17" and not prior
            report = root / (row["day"] + str(len(prior)) + ".json")
            report.write_text(json.dumps(dict(complete=True, as_of_date=row["day"], source_inputs=[])))
            row.update(report=report.name, sha256=refresh.digest(report.read_bytes()),
                       status="partial" if gap else "fresh")
        with patch.object(close, "calendar", return_value={"DCE": ["20261216", "20261217", "20261218"]}), \
                patch.object(close, "assess", side_effect=assess) as worker:
            self.execute(since="2026-12-16")
            repeated = self.execute(since="2026-12-16")
            self.assertEqual([(r["day"], r["status"]) for r in repeated],
                             [("2026-12-18", "fresh"), ("2026-12-17", "partial")])
            self.assertEqual(worker.call_count, 3)
            retried = self.execute(since="2026-12-16", retry=True)
            self.assertEqual([(r["day"], r["status"]) for r in retried],
                             [("2026-12-18", "fresh"), ("2026-12-17", "fresh")])
            self.assertEqual(worker.call_count, 5)
            self.assertEqual(len(self.execute(since="2026-12-16")), 1)

    def test_tampered_frozen_source_cannot_be_reused(self):
        source = self.root / "frozen.json"
        source.write_bytes(b"original")
        day = "2026-12-18"
        report = self.root / "report.json"
        report.write_text(json.dumps(dict(complete=True, as_of_date=day, source_inputs=[
            dict(path=source.name, sha256=refresh.digest(source.read_bytes()))])))
        attempt = dict(report=report.name, day=day, sha256=refresh.digest(report.read_bytes()))
        close.verified_report(self.root, attempt)
        source.write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError, "source_changed"):
            close.verified_report(self.root, attempt)

    def test_new_detection_keeps_first_seen_and_never_registers_or_extends(self):
        hit = dict(status="valid",signal="triggered",side="long",contract="M2701",
                   signal_date="2026-12-18",valid_until="2026-12-22")
        report = dict(as_of_date=hit["signal_date"],evaluated_at=self.now.isoformat(),
                      trend=[hit],economic_reversion=[])
        found = close.detections(report, [], ["DCE"])
        self.assertEqual(close.detections(report, [], ["CZCE"]),[])
        report["evaluated_at"] = (self.now + timedelta(days=4)).isoformat()
        repeated = close.detections(report,[dict(detections=found)], ["DCE"])
        self.assertEqual(repeated,found)
        self.assertIsNone(found[0]["registered_at"])
        self.assertIsNone(found[0]["review_completed_at"])
        self.assertEqual(found[0]["valid_until"],"2026-12-22")


if __name__ == "__main__":
    unittest.main()
