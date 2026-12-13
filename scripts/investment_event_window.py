"""Read-only stock R6 check for one company, one event and one evidence cutoff.

Use the schedule and company facts known at that cutoff. Endpoints bound a
single uncertain release time, not two events. Recheck each event separately.
The result neither changes existing controls nor grants execution permission.
"""
from __future__ import annotations

import argparse
from datetime import timedelta, timezone
import json
from zoneinfo import ZoneInfo

if __package__:
    from .research_exchange import _timestamp
else:
    from research_exchange import _timestamp


SHANGHAI = ZoneInfo("Asia/Shanghai")
WINDOW = timedelta(hours=48)
EXPOSURES = ("material", "none", "unknown")
PLANS = ("ready", "missing", "unknown")


def _instant(value, label):
    return _timestamp(value, label).astimezone(timezone.utc)


def _display(moment):
    return moment.astimezone(SHANGHAI).isoformat() if moment else None


def _phase(now, first, last, actual):
    if actual:
        return "published"
    if first is None:
        return "unknown"
    if last <= now:
        return "due_unconfirmed"
    if first > now + WINDOW:
        return "outside_window"
    if now < first and last <= now + WINDOW:
        return "in_window"
    return "unknown"  # The range straddles now or the inclusive 48-hour boundary.


def _restriction(phase, exposure, plan):
    if exposure == "none":
        return "not_applicable"
    if exposure == "unknown":
        return "retain_pending_evidence"
    if phase == "published":
        return "review_required"
    if phase == "in_window" or plan == "missing":
        return "freeze"
    if phase == "outside_window" and plan == "ready":
        return "not_triggered"
    return "retain_pending_evidence"


def evaluate(*, as_of, scheduled_at=None, scheduled_until=None, published_at=None,
             exposure="unknown", basis=None, plan="unknown", company=None, event_id=None):
    """Evaluate only this R6 instance. All supplied instants need an explicit offset.

    A missing schedule is unknown. An actual disclosure after as_of is invisible
    in a historical replay. A passed calendar time never proves publication.
    """
    if exposure not in EXPOSURES or plan not in PLANS:
        raise ValueError("invalid exposure or plan")
    if exposure != "unknown" and not (isinstance(basis, str) and basis.strip()):
        raise ValueError("material or no exposure requires a company-specific basis")
    now = _instant(as_of, "as_of")
    first = _instant(scheduled_at, "scheduled_at") if scheduled_at is not None else None
    last = _instant(scheduled_until, "scheduled_until") if scheduled_until is not None else first
    if last is not None and (first is None or last < first):
        raise ValueError("scheduled_until requires a scheduled_at no later than itself")
    actual = _instant(published_at, "published_at") if published_at is not None else None
    if actual and actual > now:
        actual = None
    phase = _phase(now, first, last, actual)
    remaining = interval = None
    if first and not actual:
        if first == last:
            remaining = (first - now).total_seconds()
        else:
            interval = [(t - now).total_seconds() for t in (first, last)]
    return dict(diagnostic_only=True, automatic_release=False, company=company, event_id=event_id,
                as_of=_display(now), scheduled_at=_display(first),
                scheduled_until=_display(last) if scheduled_until is not None else None,
                published_at=_display(actual), remaining_seconds=remaining,
                remaining_range_seconds=interval, phase=phase, exposure=exposure,
                basis=basis, plan=plan, restriction=_restriction(phase, exposure, plan))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--as-of", required=True, help="research cutoff, ISO timestamp with offset")
    parser.add_argument("--scheduled-at", help="scheduled instant or earliest possible release")
    parser.add_argument("--scheduled-until", help="latest possible release, inclusive")
    parser.add_argument("--published-at", help="verified actual disclosure instant")
    parser.add_argument("--exposure", choices=EXPOSURES, default="unknown")
    parser.add_argument("--basis", help="company-specific transmission or non-applicability evidence")
    parser.add_argument("--plan", choices=PLANS, default="unknown")
    parser.add_argument("--company")
    parser.add_argument("--event-id")
    try:
        print(json.dumps(evaluate(**vars(parser.parse_args())), ensure_ascii=False, indent=2))
    except (ValueError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
