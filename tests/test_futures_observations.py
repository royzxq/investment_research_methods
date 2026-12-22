"""Offline checks for time-limited context and the permanent gold/oil observations."""
from copy import deepcopy
from datetime import date, datetime, timedelta, timezone
import unittest
from unittest.mock import patch

from scripts import futures_close, futures_coverage as coverage, futures_observations as obs, futures_refresh
from scripts.futures_strategy import TREND_PRODUCTS, REVERSION_PRODUCTS


AS_OF, CUTOFF = "20261221", "20261220"  # Monday pre-open, following a weekend
NOW = datetime(2026, 12, 21, 8, 4, tzinfo=obs.ZONE)


def dates(params):
    first, end = (datetime.strptime(params[k], "%Y%m%d").date() for k in ("start_date", "end_date"))
    return [first + timedelta(days=i) for i in range((end - first).days + 1)]


def fixture(api, params, fields):
    if api == "trade_cal":
        # A venue-specific holiday must change only that venue's mapping date.
        return [dict(exchange=params["exchange"], cal_date=f"{d:%Y%m%d}",
                     is_open=int(d.weekday() < 5 and not (
                         params["exchange"] == "CFFEX" and d == date(2026, 12, 18))))
                for d in dates(params)]
    if api == "fut_mapping":
        symbol = params["ts_code"]
        return [dict(ts_code=symbol, trade_date=params["end_date"],
                     mapping_ts_code=symbol.replace(".", "2703."))]
    if api == "fut_basic":
        product = params["fut_code"]
        months = ("2708", "2705", "2703", "2707", "2701", "2704") if product == "SC" else ("2703",)
        return [dict(exchange=params["exchange"], fut_code=product,
                     ts_code=product + month + "." + obs.MARKETS[product][1],
                     list_date="20270101" if month == "2705" else "20260701",
                     delist_date="20270226" if month == "2703" else "20270730")
                for month in months]
    assert api == "fut_daily"
    code = params["ts_code"]
    days = [d for d in dates(params) if d.weekday() < 5]
    return [dict(ts_code=code, trade_date=f"{d:%Y%m%d}", high=101 if i < 20 else 110,
                 low=99, close=100 if i < 20 else 102, pre_settle=100.5,
                 settle=102.2 if i == 20 else 100.5, vol=0 if code == "SC2704.INE" else 100+i)
            for i, d in enumerate(days)][::-1]


class ObservationTests(unittest.TestCase):
    def build(self, edit=None, as_of=AS_OF, cutoff=CUTOFF, now=NOW):
        def query(api, params, fields):
            self.assertEqual(fields, obs.FIELDS[api])
            rows = fixture(api, params, fields)
            if edit:
                edit(api, params, rows)
            return rows
        with patch.object(obs, "_now", return_value=now.isoformat()):
            doc = obs.collect(query, as_of, cutoff)
        self.assertEqual(obs.verify(doc, as_of, cutoff, now), doc["summary"])
        return doc

    def test_trial_boundaries_use_research_day_and_never_change_execution(self):
        for day, active in [("20261220", False), (AS_OF, True), ("20270117", True), ("20270118", False)]:
            now = datetime.strptime(day, "%Y%m%d").replace(hour=19, tzinfo=obs.ZONE)
            doc = self.build(as_of=day, cutoff=day, now=now)
            self.assertEqual(doc["summary"]["ma_priority"], active)
            self.assertEqual(list(doc["summary"]["products"]), ["AU", "SC"] + (["T", "AL"] if active else []))
            self.assertEqual("fut_mapping:T.CFX" in doc["evidence"], active)
            self.assertEqual("fut_basic:AL" in doc["evidence"], active)
        self.assertEqual(set(coverage.VENUES), {"RB", "M", "CF", "MA", "SR"})
        self.assertEqual(TREND_PRODUCTS, set(coverage.VENUES))
        self.assertEqual(REVERSION_PRODUCTS, {"MA", "RB", "SR"})

    def test_refresh_validates_only_the_current_dated_observation_block(self):
        doc = self.build()
        lines = ["observations_sha256=" + coverage.digest(doc)]
        payload = dict(observations=doc, script_version=coverage.VERSION, as_of_date=AS_OF)
        context = futures_refresh.observation_context(payload, lines, AS_OF, NOW)
        self.assertEqual(context["status"], "complete")
        report = dict(trend=[], economic_reversion=[], observations=context)
        self.assertEqual(futures_close.detections(report, [], ["SHFE", "CFFEX"]), [])
        for bad_lines, date, now in [([], AS_OF, NOW), (lines*2, AS_OF, NOW),
                                     (lines, "20261222", NOW+timedelta(days=1)),
                                     (lines, AS_OF, NOW.replace(hour=19))]:
            status = futures_refresh.observation_context(payload, bad_lines, date, now)
            self.assertEqual(status["status"], "unknown")
            self.assertNotIn("products", status)
        legacy = dict(payload, script_version="v1.18.4")
        self.assertEqual(futures_refresh.observation_context(legacy, lines, AS_OF, NOW)["status"],
                         "not_collected")

    def test_expired_gold_and_oil_do_not_fall_back_to_static_contracts(self):
        def expire(api, params, rows):
            if api == "fut_basic" and params["fut_code"] in {"AU", "SC"}:
                for row in rows:
                    if "2703" in row["ts_code"]:
                        row["delist_date"] = "20261215"
        doc = self.build(expire)
        summary = doc["summary"]
        self.assertEqual(summary["sc_spread"]["status"], "unknown")
        for product in ("AU", "SC"):
            self.assertIsNone(summary["products"][product]["ts_code"])
            self.assertFalse(any(k.startswith("fut_daily:" + product) for k in doc["evidence"]))
        self.assertEqual(summary["products"]["AL"]["status"], "ok")

    def test_exact_contract_prices_and_exchange_specific_sessions(self):
        doc = self.build()
        summary = doc["summary"]
        self.assertEqual(summary["issues"], [])
        self.assertEqual(summary["products"]["T"]["trade_date"], "20261217")
        p = summary["products"]["AL"]
        self.assertEqual((p["ts_code"], p["trade_date"]), ("AL2703.SHF", "20261218"))
        self.assertEqual((p["close"], p["settle"], p["pre_settle"]), (102, 102.2, 100.5))
        self.assertEqual((p["prior20_high"], p["prior20_low"], p["range_position"]), (101, 99, "above"))
        self.assertEqual((p["change20_pct"], p["volume20"]), (2, 110.5))
        spread = summary["sc_spread"]
        self.assertEqual((spread["near"], spread["far"], spread["spread"]),
                         ("SC2703.INE", "SC2707.INE", 1.7))
        self.assertIn("fut_daily:SC2704.INE", doc["evidence"])
        self.assertNotIn("fut_daily:SC2705.INE", doc["evidence"])
        self.assertNotIn("fut_daily:SC2708.INE", doc["evidence"])
        self.assertIn("1.7 元/桶", "\n".join(obs.render(summary)))
        for field in ("direction", "signal", "plan", "execution_permission", "final_lots"):
            self.assertNotIn(field, str(summary))

    def test_equal_previous_high_is_inside_and_below_is_distinct(self):
        for close, expected in ((101, "inside"), (99, "inside"), (98, "below")):
            def change(api, params, rows):
                if api == "fut_daily" and params["ts_code"] == "T2703.CFX":
                    rows[0].update(close=close, low=97)
            self.assertEqual(self.build(change)["summary"]["products"]["T"]["range_position"], expected)

    def test_sc_no_skipping_unproven_far_month_or_stale_quote(self):
        for mutate in (lambda rows: rows.clear(), lambda rows: rows[0].update(trade_date="20261217"),
                       lambda rows: rows[0].update(ts_code="SC2712.INE"), lambda rows: rows[0].update(vol=None),
                       lambda rows: rows[0].update(vol=1, settle=None)):
            def change(api, params, rows):
                if api == "fut_daily" and params["ts_code"] == "SC2704.INE":
                    mutate(rows)
            doc = self.build(change)
            self.assertEqual(doc["summary"]["products"]["SC"]["status"], "ok")
            self.assertEqual(doc["summary"]["sc_spread"]["status"], "unknown")
            self.assertNotIn("fut_daily:SC2707.INE", doc["evidence"])

    def test_identity_gaps_and_incomplete_bars_are_local(self):
        cases = [
            ("trade_cal", lambda rows: rows.pop()),
            ("fut_mapping", lambda rows: rows.append(rows[0])),
            ("fut_mapping", lambda rows: rows[0].update(trade_date="20261216")),
            ("fut_mapping", lambda rows: rows[0].update(mapping_ts_code="TL2703.CFX")),
            ("fut_mapping", lambda rows: rows[0].update(mapping_ts_code="T2703.SHF")),
            ("fut_mapping", lambda rows: rows[0].update(mapping_ts_code="T2713.CFX")),
            ("fut_basic", lambda rows: rows[0].update(list_date="20261218")),
            ("fut_basic", lambda rows: rows[0].update(delist_date="20261216")),
            ("fut_basic", lambda rows: rows[0].update(fut_code="TL")),
            ("fut_daily", lambda rows: rows[0].update(ts_code="TL2703.CFX")),
            ("fut_daily", lambda rows: rows[0].update(is_complete=False)),
            ("fut_daily", lambda rows: rows[0].update(pre_settle=100)),
            ("fut_daily", lambda rows: rows[0].update(vol=False)),
            ("fut_daily", lambda rows: rows[0].update(close=float("nan"))),
            ("fut_daily", lambda rows: rows.pop(0)),
            ("fut_daily", lambda rows: rows.pop(5)),
            ("fut_daily", lambda rows: rows.append(rows[0])),
        ]
        for endpoint, mutate in cases:
            def change(api, params, rows):
                if api == endpoint and (params.get("exchange") == "CFFEX" or
                                        params.get("ts_code", "").endswith(".CFX")):
                    mutate(rows)
            with self.subTest(endpoint=endpoint, failure=mutate):
                summary = self.build(change)["summary"]
                self.assertEqual(summary["products"]["T"]["status"], "unknown")
                self.assertEqual(summary["products"]["T"]["range_position"], "unknown")
                self.assertTrue(summary["issues"])
                self.assertEqual(summary["products"]["AL"]["status"], "ok")
                self.assertIn("待核", "\n".join(obs.render(summary)))

    def test_provider_failure_never_leaks_exception_text(self):
        def fail(api, params, rows):
            if api == "trade_cal" and params["exchange"] == "SHFE":
                raise RuntimeError("redacted_api_error")
        doc = self.build(fail)
        self.assertNotIn("redacted_api_error", str(doc))
        self.assertEqual(doc["summary"]["issues"], ["AU:trade_cal_unavailable", "AL:trade_cal_unavailable"])
        self.assertEqual(doc["summary"]["products"]["SC"]["status"], "ok")

    def test_replay_rejects_mutated_inputs_and_out_of_time_sources(self):
        doc = self.build()
        self.assertEqual(obs.verify(doc, AS_OF, CUTOFF, NOW.astimezone(timezone.utc)), doc["summary"])
        with self.assertRaises(ValueError):
            obs.verify(doc, AS_OF, CUTOFF, NOW.replace(tzinfo=None))
        with self.assertRaises(ValueError):
            obs.verify(dict(doc, evidence_sha256="0" * 64), AS_OF, CUTOFF, NOW)
        for mutate in (lambda d: d["summary"]["products"]["T"].update(close=0),
                       lambda d: d["summary"]["sc_spread"].update(far="SC2708.INE"),
                       lambda d: d["summary"].update(ma_priority=False),
                       lambda d: d["summary"].update(observed_at="2026-12-21T09:00:00+08:00"),
                       lambda d: d["evidence"]["fut_daily:T2703.CFX"]["rows"][0].update(close=101),
                       lambda d: d["evidence"]["trade_cal:INE"].update(fetched_at="2026-12-20T17:59:59+08:00"),
                       lambda d: d["evidence"]["trade_cal:INE"]["params"].update(exchange="SHFE"),
                       lambda d: d["evidence"].pop("fut_basic:AU")):
            modified = deepcopy(doc)
            mutate(modified)
            modified["evidence_sha256"] = coverage.digest(modified["evidence"])
            with self.assertRaises(ValueError):
                obs.verify(modified, AS_OF, CUTOFF, NOW)
        for day, cutoff in [("20261222", CUTOFF), (AS_OF, "20261219"), (AS_OF, AS_OF)]:
            with self.assertRaises(ValueError):
                obs.verify(doc, day, cutoff, NOW)


if __name__ == "__main__":
    unittest.main()
