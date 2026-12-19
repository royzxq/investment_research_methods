"""Run from repository root. Offline coverage diagnostic only. No order or profit estimates."""
from collections import Counter
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path.cwd()))
from scripts.futures_strategy import trend_inputs

base = Path("research/futures")
source = base / "weekly/2026-12-13/evidence/contract-mapping.json"
calendars = json.loads(source.read_text())["calendars"]
sessions = {k: sorted(r["cal_date"] for r in rows if r["is_open"]) for k,rows in calendars.items()}
runs = ["2026-11-15", "2026-11-22", "2026-11-29", "2026-12-06", "2026-12-13"]
summary = []
for day in runs:
    suffix = "-r2" if day == "2026-11-22" else ""
    path = base / "refresh" / day / (day + "-signal-refresh" + suffix + ".json")
    refresh = json.loads(path.read_text())
    assert refresh["complete"] and refresh["refresh_status"] == "fresh"
    for ref in refresh["source_inputs"]:
        if ref["role"] == "market-inputs":
            raw = Path(ref["path"]).read_bytes()
            assert sha256(raw).hexdigest() == ref["sha256"]
            market = json.loads(raw)
            break
    else:
        raise ValueError("missing market inputs")
    monday = (date.fromisoformat(day) - timedelta(days=6)).strftime("%Y%m%d")
    sunday = day.replace("-", "")
    counts = Counter()
    hits = []
    assert sorted(r['contract'] for r in market["trend"]) == ["CF2701","M2701","MA2701","RB2701","SR2701"]
    for item in market["trend"]:
        m = item["market_inputs"]
        assert m["identity_basis"] == "fut_daily_response_ts_code"
        assert m["contract"] == item["contract"] == m["ts_code"].split(".")[0]
        assert all(r["ts_code"] == r["response_ts_code"] == m["ts_code"] for r in m["records"])
        cal = sessions[m["exchange"]]
        week = [t for t in cal if monday <= t < sunday]
        assert len(week) == 5 and week[-1] == item["market_trade_date"]
        for t in week:
            bars = [r for r in m["records"] if r["trade_date"] <= t]
            result = trend_inputs(dict(m, records=bars, trading_dates=cal, as_of_date=t))
            assert result["market_trade_date"] == t and result["status"] == "valid", result
            if t == week[-1]:
                assert result["signal"] == item["signal"] and result["side"] == item["side"]
            counts[result["signal"]] += 1
            if result["signal"] != "triggered":
                continue
            until = cal[cal.index(t)+2]
            hits.append(dict(contract=item["contract"], date=t, side=result["side"], close=result["signal_close"],
                             threshold=result["prior20_high" if result["side"]=="long" else "prior20_low"],
                             valid_until=until, expired_by_sunday=until < sunday))
    summary.append(dict(as_of=day, source=str(path), input_sha256=ref["sha256"], counts=counts, hits=hits))
print(json.dumps(dict(generator="codex", scope="retrospective_price_coverage_only", calendar_source=str(source),
                      calendar_source_sha256=sha256(source.read_bytes()).hexdigest(), weeks=summary), indent=2))
