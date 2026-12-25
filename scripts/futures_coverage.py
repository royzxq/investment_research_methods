"""Real-month market coverage. Mappings select research inputs only, never roll a plan."""
from datetime import datetime, timedelta
import hashlib
import json
from zoneinfo import ZoneInfo

try:
    from .futures_strategy import TREND_PRODUCTS, REVERSION_PRODUCTS, _contract
except ImportError:
    from futures_strategy import TREND_PRODUCTS, REVERSION_PRODUCTS, _contract

VERSION = "v1.18.5"
VENUES = {"MA": "CZCE", "SR": "CZCE", "CF": "CZCE", "RB": "SHFE", "M": "DCE"}
SUFFIX = {"CZCE": "ZCE", "DCE": "DCE", "SHFE": "SHF"}
ZONE = ZoneInfo("Asia/Shanghai")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def shift(day, n):
    return (datetime.strptime(day, "%Y%m%d") + timedelta(days=n)).strftime("%Y%m%d")


def sessions(rows, venue, first, last):
    """Closed dates are evidence too. A missing date must never shift an entry window."""
    found = {}
    for row in rows:
        day = row["cal_date"]
        if (day in found or row["exchange"] != venue or str(row["is_open"]) not in ("0", "1")
                or not first <= day <= last):
            raise ValueError(f"{venue}:invalid_exchange_calendar")
        found[day] = str(row["is_open"]) == "1"
    if not found or shift(first, len(found) - 1) != last or sorted(found) != [
            shift(first, i) for i in range(len(found))]:
        raise ValueError(f"{venue}:incomplete_exchange_calendar")
    return sorted(day for day, opened in found.items() if opened)


def mapping(product, rows, day):
    suffix = SUFFIX[VENUES[product]]
    if len(rows) != 1 or rows[0]["ts_code"] != f"{product}.{suffix}" or rows[0]["trade_date"] != day:
        raise ValueError(f"{product}:missing_stale_or_duplicate_mapping:{day}")
    code, dot, actual = rows[0]["mapping_ts_code"].partition(".")
    if not dot or actual != suffix or _contract(code, {product})[0] != product:
        raise ValueError(f"{product}:mapping_identity_mismatch")
    return code


def requested(plans=None, anchors=None, continuity=None):
    """Return extra real contracts, keeping conflicted observations outside executable plans."""
    single, pairs = set(), set()
    candidates = plans.get("candidates", plans.get("plans", [])) if isinstance(plans, dict) else plans or []
    for candidate in candidates:
        plan = candidate.get("plan", candidate)
        if not plan:
            continue
        legs = candidate.get("contracts") or [candidate.get("contract", plan.get("contract"))]
        if not isinstance(legs, list) or len(legs) not in (1, 2):
            raise ValueError("invalid_plan_legs")
        if len(legs) == 1:
            single.add(legs[0])
        else:
            pairs.add(tuple(legs))
    for row in anchors.get("anchors", []) if isinstance(anchors, dict) else anchors or []:
        pairs.add((row["near_contract"], row["far_contract"]))
    review, review_pairs = set(), set()
    for scope in (continuity or {}).get("review_scope", []):
        for candidate in scope["candidates"]:
            if (candidate.get("plan") or {}).get("signal_date"):
                legs = candidate["contracts"]
                if not isinstance(legs, list) or len(legs) not in (1, 2):
                    raise ValueError("invalid_review_legs")
                if len(legs) == 2:
                    review_pairs.add(tuple(legs))
                else:
                    review.add(legs[0])
    for contract in single | review:
        _contract(contract, TREND_PRODUCTS)
    for near, far in pairs | review_pairs:
        product, month = _contract(near, REVERSION_PRODUCTS)
        if _contract(far, {product})[1] <= month:
            raise ValueError("invalid_ordered_pair")
    result = dict(registered=sorted(single), review_only=sorted(review - single),
                  pairs=[list(p) for p in sorted(pairs)])
    if review_pairs - pairs:
        result["review_pairs"] = [list(p) for p in sorted(review_pairs - pairs)]
    return result


def universe(configured, mapped, pairs, extra):
    roles, spreads = {}, {}
    def include(contract, role):
        _contract(contract, TREND_PRODUCTS)
        roles.setdefault(contract, set()).add(role)
    for contract in configured:
        include(contract, "configured")
    for contract in mapped.values():
        include(contract, "mapped")
    for role in ("registered", "review_only"):
        for contract in extra[role]:
            include(contract, role)
    additional = [["registered_or_anchor", *pair] for pair in extra["pairs"]]
    additional.extend(["review_only", *pair] for pair in extra.get("review_pairs", []))
    for stage, near, far in pairs + additional:
        product, month = _contract(near, REVERSION_PRODUCTS)
        if _contract(far, {product})[1] <= month:
            raise ValueError("invalid_ordered_pair")
        spreads.setdefault((near, far), stage)
        for contract in (near, far):
            include(contract, "V_" + stage)
    return ({key: sorted(value) for key, value in sorted(roles.items())},
            [[stage, near, far] for (near, far), stage in spreads.items()])


def trend_contracts(roles):
    return sorted(sym for sym, kinds in roles.items() if any(not k.startswith("V_") for k in kinds))


def collect(query, cutoff, configured, pairs, extra):
    first, last = shift(cutoff, -300), shift(cutoff, 45)
    result = dict(configured=configured, configured_pairs=pairs, requested=extra,
                  first=first, last=last, cutoff=cutoff, calendars={}, mapping_rows={}, mapped={},
                  latest={}, issues=[], details={}, source="Tushare Pro trade_cal + fut_mapping")
    days = {}
    for venue in sorted(set(VENUES.values())):
        try:
            rows = query("trade_cal", dict(exchange=venue, start_date=first, end_date=last),
                         "exchange,cal_date,is_open")
            result["calendars"][venue] = rows
            days[venue] = sessions(rows, venue, first, last)
            result["latest"][venue] = max(d for d in days[venue] if d <= cutoff)
        except (RuntimeError, OSError, KeyError, TypeError, ValueError) as exc:
            result["issues"].append(f"{venue}:calendar_unavailable:{type(exc).__name__}")
    for product, venue in sorted(VENUES.items()):
        try:
            day = result["latest"][venue]
            rows = query("fut_mapping", dict(ts_code=f"{product}.{SUFFIX[venue]}", start_date=day, end_date=day),
                         "ts_code,trade_date,mapping_ts_code")
            result["mapping_rows"][product] = rows
            result["mapped"][product] = mapping(product, rows, day)
        except (RuntimeError, OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
            result["issues"].append(f"{product}:mapping_unavailable:{type(exc).__name__}")
    result["observed_at"] = datetime.now(ZONE).isoformat()
    result["roles"], result["pairs"] = universe(configured, result["mapped"], pairs, extra)
    return result, days


def verify(doc, cutoff, now, plans, anchors, continuity=None):
    """Rebuild the union from raw mapping and venue evidence, also when reusing a cache."""
    basis = doc["cutoff"]
    if not basis <= cutoff <= doc["last"] or (doc["first"], doc["last"]) != (shift(basis, -300), shift(basis, 45)):
        raise ValueError("coverage_cutoff_mismatch")
    observed = datetime.fromisoformat(doc["observed_at"])
    if observed.tzinfo is None or observed > now or observed.astimezone(ZONE).strftime("%Y%m%d%H") < basis + "18":
        raise ValueError("coverage_timestamp_mismatch")
    days, mapped = {}, {}
    for venue, rows in doc["calendars"].items():
        days[venue] = sessions(rows, venue, doc["first"], doc["last"])
        if (doc["latest"][venue] != max(d for d in days[venue] if d <= cutoff)
                or doc["latest"][venue] > basis):
            raise ValueError("coverage_session_mismatch")
    if set(days) != set(doc["latest"]) or set(days) - set(VENUES.values()):
        raise ValueError("unexpected_venue_calendar")
    for product, venue in VENUES.items():
        if product in doc["mapped"]:
            mapped[product] = mapping(product, doc["mapping_rows"][product], doc["latest"][venue])
    configured = doc["configured"]
    if sorted(_contract(c, TREND_PRODUCTS)[0] for c in configured) != sorted(TREND_PRODUCTS):
        raise ValueError("configured_product_mismatch")
    extra = requested(plans, anchors, continuity)
    if doc["requested"] != extra:
        raise ValueError("coverage_plan_or_anchor_scope_mismatch")
    roles, pairs = universe(configured, mapped, doc["configured_pairs"], extra)
    if (mapped, roles, pairs) != (doc["mapped"], doc["roles"], doc["pairs"]):
        raise ValueError("coverage_contract_union_mismatch")
    if set(mapped) != TREND_PRODUCTS and not doc["issues"]:
        raise ValueError("incomplete_mapping_unreported")
    return days
