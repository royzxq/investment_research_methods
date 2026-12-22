"""Read-only market context. Product selection never enters the execution universe."""
from datetime import datetime
from decimal import Decimal
import math
import re

try:
    from .futures_coverage import ZONE, digest, sessions, shift
    from .price_evidence import completed_day_cutoff
except ImportError:
    from futures_coverage import ZONE, digest, sessions, shift
    from price_evidence import completed_day_cutoff

SCHEMA = "futures-observations/v1"
SOURCE = "Tushare Pro"
TRIAL_START, TRIAL_END = "20261221", "20270117"
MARKETS = {"AU": ("SHFE", "SHF"), "SC": ("INE", "INE"),
           "T": ("CFFEX", "CFX"), "AL": ("SHFE", "SHF")}
FIELDS = {"trade_cal": "exchange,cal_date,is_open",
          "fut_mapping": "ts_code,trade_date,mapping_ts_code",
          "fut_basic": "ts_code,exchange,fut_code,list_date,delist_date",
          "fut_daily": "ts_code,trade_date,high,low,close,settle,pre_settle,vol"}


def _date(day):
    if not isinstance(day, str) or not re.fullmatch(r"[0-9]{8}", day) or shift(day, 0) != day:
        raise ValueError("invalid_observation_date")
    return day


def trial_active(as_of):
    return TRIAL_START <= _date(as_of) <= TRIAL_END


def products(as_of):
    return ("AU", "SC", "T", "AL") if trial_active(as_of) else ("AU", "SC")


def _require(condition, issue):
    if not condition:
        raise ValueError(issue)


def _number(value):
    _require(isinstance(value, (float, int)) and not isinstance(value, bool)
             and math.isfinite(value) and value > 0, "invalid_price")
    return value


def _volume(value):
    _require(type(value) in (int, float) and math.isfinite(value)
             and value >= 0 and int(value) == value, "invalid_volume")
    return value


def _contract(product, code):
    _, suffix = MARKETS[product]
    _require(isinstance(code, str) and re.fullmatch(
        rf"{product}[0-9]{{2}}(0[1-9]|1[0-2])\.{suffix}", code), "contract_mismatch")
    return code


def _listing(row, product, day):
    _require(row["exchange"] == MARKETS[product][0] and row["fut_code"] == product,
             "listing_identity")
    first, last = _date(row["list_date"]), _date(row["delist_date"])
    _require(first <= last, "invalid_listing_dates")
    return first <= day <= last


def _daily(read, code, days):
    rows = read("fut_daily", ts_code=code, start_date=days[0], end_date=days[-1])
    bars = {}
    for row in rows:
        day = row["trade_date"]
        _require(row["ts_code"] == code and day in days and day not in bars, "daily_mismatch")
        _require(row.get("is_complete", True) is True, "incomplete_bar")
        bars[day] = row
    _require(days[-1] in bars, "missing_latest_bar")
    return bars


def _prices(item, bars, days):
    latest = bars[days[-1]]
    _require(_volume(latest["vol"]) > 0, "no_latest_volume")
    close = _number(latest["close"])
    _require(_number(latest["low"]) <= close <= _number(latest["high"]), "invalid_latest_range")
    item.update(close=close, settle=_number(latest["settle"]), pre_settle=_number(latest["pre_settle"]))
    _require(len(bars) == len(days) == 21, "incomplete_21_sessions")
    window = [bars[d] for d in days]
    _require(_number(window[-2]["settle"]) == latest["pre_settle"], "pre_settle_mismatch")
    for row in window[:-1]:
        _require(_number(row["low"]) <= _number(row["close"]) <= _number(row["high"]), "invalid_range")
    high = max(row["high"] for row in window[:-1])
    low = min(row["low"] for row in window[:-1])
    item.update(status="ok", change20_pct=round((close / window[0]["close"] - 1) * 100, 6),
                volume20=sum(_volume(row["vol"]) for row in window[1:]) / 20,
                prior20_high=high, prior20_low=low,
                range_position="above" if close > high else "below" if close < low else "inside")


def _oil(read, item, listings):
    """An absent quote is not evidence that a nearer listed month traded zero lots."""
    day, near = item["trade_date"], item["ts_code"]
    _require(item["settle"] is not None and item["issues"] in ([], ["incomplete_21_sessions"]),
             "near_unknown")
    later = {}
    for row in listings:
        code = _contract("SC", row["ts_code"])
        if code > near and _listing(row, "SC", day):
            _require(code not in later, "duplicate_listing")
            later[code] = row
    for code in sorted(later):
        bar = _daily(read, code, [day])[day]
        if _volume(bar["vol"]) == 0:
            continue
        far = _number(bar["settle"])
        spread = Decimal(str(item["settle"])) - Decimal(str(far))
        return dict(status="ok", trade_date=day, near=near, far=code, near_settle=item["settle"],
                    far_settle=far, spread=float(spread), issues=[])
    raise ValueError("no_traded_far_month")


def _summary(read, as_of, cutoff):
    calendar, items = {}, {}
    oil = dict(status="unknown", trade_date=None, near=None, far=None,
               near_settle=None, far_settle=None, spread=None, issues=["near_unknown"])
    for product in products(as_of):
        venue, suffix = MARKETS[product]
        item = items[product] = dict(status="unknown", trade_date=None, ts_code=None, close=None,
                                    settle=None, pre_settle=None, change20_pct=None, volume20=None,
                                    prior20_high=None, prior20_low=None, range_position="unknown", issues=[])
        listings = []
        try:
            first = shift(cutoff, -60)
            if venue not in calendar:
                rows = read("trade_cal", exchange=venue, start_date=first, end_date=cutoff)
                calendar[venue] = sessions(rows, venue, first, cutoff)
            days = calendar[venue][-21:]
            _require(days, "no_open_session")
            day = item["trade_date"] = days[-1]
            symbol = product + "." + suffix
            mapped = read("fut_mapping", ts_code=symbol, start_date=day, end_date=day)
            _require(len(mapped) == 1 and mapped[0]["ts_code"] == symbol
                     and mapped[0]["trade_date"] == day, "mapping_mismatch")
            code = _contract(product, mapped[0]["mapping_ts_code"])
            listings = read("fut_basic", exchange=venue, fut_type="1", fut_code=product)
            matches = [row for row in listings if row["ts_code"] == code]
            _require(len(matches) == 1 and _listing(matches[0], product, day), "not_listed")
            item["ts_code"] = code
            eligible = [d for d in days if d >= matches[0]["list_date"]]
            _prices(item, _daily(read, code, eligible), eligible)
        except (KeyError, TypeError, ValueError, OverflowError) as exc:
            item["issues"].append(str(exc) if isinstance(exc, ValueError) else "invalid_response")
        if product == "SC":
            oil.update(trade_date=item["trade_date"], near=item["ts_code"])
            try:
                oil = _oil(read, item, listings)
            except (KeyError, TypeError, ValueError, OverflowError) as exc:
                oil["issues"] = [str(exc) if isinstance(exc, ValueError) else "invalid_response"]
    issues = [p + ":" + i for p, item in {**items, "SC_spread": oil}.items() for i in item["issues"]]
    return dict(as_of=as_of, cutoff=cutoff, ma_priority=trial_active(as_of),
                products=items, sc_spread=oil, issues=issues)


def _now():
    return datetime.now(ZONE).isoformat()


def _build(fetch, as_of, cutoff):
    """Collect and replay share the same query plan, including skipped SC months."""
    _require(_date(cutoff) <= _date(as_of), "invalid_observation_cutoff")
    evidence = {}

    def read(api, **params):
        request = dict(api=api, params=params, fields=FIELDS[api])
        key = api + ":" + (params.get("ts_code") or params.get("fut_code") or params["exchange"])
        if key not in evidence:
            evidence[key] = fetch(key, request)
        record = evidence[key]
        _require(not record.get("error"), api + "_unavailable")
        rows = record["rows"]
        _require(isinstance(rows, list) and all(isinstance(r, dict) for r in rows), api + "_malformed")
        return rows

    summary = _summary(read, as_of, cutoff)
    return summary, evidence


def collect(query, as_of, cutoff):
    def fetch(key, request):
        try:
            rows = query(request["api"], request["params"], request["fields"])
            digest(rows)  # Do not publish non-finite values to the surrounding JSON.
            return dict(**request, fetched_at=_now(), rows=rows)
        except (OSError, RuntimeError, KeyError, TypeError, ValueError, OverflowError) as exc:
            return dict(**request, fetched_at=_now(), error=type(exc).__name__, rows=[])

    summary, evidence = _build(fetch, as_of, cutoff)
    summary["observed_at"] = _now()
    return dict(schema=SCHEMA, source=SOURCE, evidence=evidence, evidence_sha256=digest(evidence),
                summary=summary)


def verify(doc, as_of, cutoff, now):
    """Verify archived observations from response rows, without rerunning any live queries."""
    _require(doc["schema"] == SCHEMA and doc["source"] == SOURCE and now.tzinfo is not None,
             "invalid_observation_source")
    seen = datetime.fromisoformat(doc["summary"]["observed_at"])
    _require(seen.tzinfo is not None and seen <= now and cutoff <= completed_day_cutoff(seen),
             "invalid_observation_time")
    evidence = doc["evidence"]
    _require(digest(evidence) == doc["evidence_sha256"], "observation_digest_mismatch")
    for record in evidence.values():
        stamp = datetime.fromisoformat(record["fetched_at"])
        _require(stamp.tzinfo is not None and stamp <= seen and cutoff <= completed_day_cutoff(stamp),
                 "invalid_fetch_time")

    def replay(key, request):
        record = evidence.get(key, {})
        if any(record.get(k) != v for k, v in request.items()):
            raise RuntimeError("observation_request_mismatch")
        return record

    try:
        summary, used = _build(replay, as_of, cutoff)
    except RuntimeError as exc:
        raise ValueError("observation_request_mismatch") from exc
    summary["observed_at"] = seen.isoformat()
    _require(used.keys() == evidence.keys() and digest(summary) == digest(doc["summary"]),
             "observation_replay_mismatch")
    return summary


def render(summary):
    lines = ["只读市场观察（按交易所最近完整交易日，同一合约比较）"]
    if summary["ma_priority"]:
        lines.append("观察期内甲醇与豆粕、螺纹并列优先。十年期国债期货和沪铝仅作池外观察。")
    for product, item in summary["products"].items():
        label = (item["ts_code"] or product) + " " + (item["trade_date"] or "")
        if item["status"] != "ok":
            lines.append(f"{label} 数据待核（{', '.join(item['issues'])}）")
            continue
        position = {"above": "高于", "below": "低于", "inside": "位于"}[item["range_position"]]
        lines.append(f"{label} 收盘 {item['close']}，结算 {item['settle']}，前结算 {item['pre_settle']}，"
                     f"20 日涨跌 {item['change20_pct']:+.2f}%，均量 {item['volume20']:,.2f} 手，"
                     f"{position}前 20 日区间 [{item['prior20_low']}, {item['prior20_high']}]")
    oil = summary["sc_spread"]
    if oil["status"] == "ok":
        lines.append(f"{oil['trade_date']} 原油 {oil['near']} 减 {oil['far']} 结算差 {oil['spread']} 元/桶")
    else:
        lines.append(f"原油月差待核（{', '.join(oil['issues'])}）")
    return lines
