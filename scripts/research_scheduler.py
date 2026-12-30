"""Methods-owned durable daily research queue. Explicit run; plan is read-only.

The daily budget counts listings, shared by both CLI generators. Sealed per-stock
receipts are the only input to the AI repository's preview/writeback consumer.
"""
from __future__ import annotations

import argparse
from collections import deque
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from contextlib import contextmanager
from datetime import date, datetime, timedelta
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from threading import Event
from zoneinfo import ZoneInfo
from uuid import uuid4

try:
    from .research_runner import (ROOT, read_request, run_provider, manifest, group_alive,
                                  check_codex_cli, observed_model, cancellation_scope, stop_group, wait_for_process,
                                  prepare_request, execution_folder, retryable_failure,
                                  execution_profile, preflight_profile, default_cli, snapshot_hashes, planned_generators)
    from .research_exchange import _strict_json, _timestamp, ENTRY_KEYS, DEFAULT_GENERATORS, seal_schema
    from .research_loop_log import record
    from . import research_runtime, research_brief, research_grok_review, research_grok_draft, research_sol_pilot
    from . import research_refresh
    from .research_candidate_packs import SOURCE as CANDIDATE_SOURCE, due_candidates
except ImportError:
    from research_runner import (ROOT, read_request, run_provider, manifest, group_alive,
                                 check_codex_cli, observed_model, cancellation_scope, stop_group, wait_for_process,
                                 prepare_request, execution_folder, retryable_failure,
                                 execution_profile, preflight_profile, default_cli, snapshot_hashes, planned_generators)
    from research_exchange import _strict_json, _timestamp, ENTRY_KEYS, DEFAULT_GENERATORS, seal_schema
    from research_loop_log import record
    import research_runtime, research_brief, research_grok_review, research_grok_draft, research_sol_pilot
    import research_refresh
    from research_candidate_packs import SOURCE as CANDIDATE_SOURCE, due_candidates

DAILY_LIMIT = 5
MAX_CONCURRENCY = 5
CANDIDATE_PACK_CONCURRENCY = 4
RESEARCH_INTERVAL = timedelta(days=7)
MAX_COOLDOWN_WAIT = timedelta(minutes=3)
LISTING = r'(?:SH|SZ)-\d{6}|HK-\d{5}'
ZONE = ZoneInfo('Asia/Shanghai')


def journal(path, event, **fields):
    if path is None:
        return
    record(path, repository='investment_research_methods', stage='research', event=event, **fields)


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode()
    fd, name = tempfile.mkstemp(dir=path.parent, prefix='.queue-')
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


@contextmanager
def queue_lock(root, *, shared=False):
    root.mkdir(parents=True, exist_ok=True)
    with (root / 'queue.lock').open('a') as stream:
        mode = fcntl.LOCK_SH if shared else fcntl.LOCK_EX
        fcntl.flock(stream, mode | fcntl.LOCK_NB)
        try:
            yield
        finally:
            fcntl.flock(stream, fcntl.LOCK_UN)


def new_state():
    return dict(schema_version='research-queue/v1', entries={}, days={}, completed_events={}, last_started={})


def load_state(path):
    if not path.exists():
        if (path.parent/'initialized.json').exists() or any((path.parent/'sealed').glob('*.json')):
            raise ValueError('queue ledger missing after initialization; restore it before running')
        return new_state()
    state = _strict_json(path.read_bytes(), 'queue')
    if (not isinstance(state, dict) or set(state) not in (set(new_state()), set(new_state())-{'last_started'})
            or state['schema_version'] != 'research-queue/v1'
            or any(not isinstance(state[k], dict) for k in ('entries', 'days', 'completed_events'))):
        raise ValueError('invalid queue ledger; refuse resetting daily budget')
    history = state.setdefault('last_started', {})
    if not isinstance(history, dict):
        raise ValueError('invalid research start history')
    for task, started in history.items():
        if (not re.fullmatch(LISTING, task) or not isinstance(started, dict)
                or set(started) != {'started_at', 'batch_id', 'request_sha256'}
                or not isinstance(started['batch_id'], str)
                or not re.fullmatch(r'[0-9a-f]{32}', started['batch_id'])
                or not isinstance(started['request_sha256'], str)
                or not re.fullmatch(r'[0-9a-f]{64}', started['request_sha256'])):
            raise ValueError('invalid research start history')
        _timestamp(started['started_at'], 'research started_at')
    for day, used in state['days'].items():
        datetime.strptime(day, '%Y-%m-%d')
        if not isinstance(used, dict) or len(used) > DAILY_LIMIT:
            raise ValueError('invalid daily budget ledger')
    for key, entry in state['entries'].items():
        if (not isinstance(entry, dict) or entry.get('task_id') != key
                or entry.get('status') not in {'pending','reserved','running','interrupted','completed','failed'}):
            raise ValueError('invalid queue entry')
        if entry['status'] in {'reserved','running','interrupted'} and key not in state['days'].get(entry.get('budget_date'), {}):
            raise ValueError('active entry missing durable daily reservation')
    return state


def evidence_consumers(run, request, raw):
    if set(request['generators']) != {'codex', 'dsh'}:
        return ()
    _, snapshot = snapshot_hashes(run)
    if not snapshot.get('evidence_workflow'):
        return ()
    plan = research_runtime.load_plan(run, request, raw, snapshot)
    if research_runtime.grok_first(plan):
        return ('grok', 'dsh')
    return tuple(g for g in planned_generators(request, plan) if g != 'codex')


def sync_started(state, methods):
    """Rebuild missing starts from immutable runner evidence, never from reservations.

    New launched_at timestamps follow Popen; legacy preflight timestamps use
    completion instead. A PID proves launch; missing evidence remains conservative.
    Both providers in a batch share its earliest start, including resumed runs.
    """
    rounds, uncertain = {}, {}
    for request_path in sorted((methods/'output/runs/investment').glob('*/*/request.json')):
        if not re.fullmatch(r'[0-9a-f]{32}', request_path.parent.name):
            continue  # The retired runner used a different layout and no current contract.
        claims = sorted([*request_path.parent.glob('execution/*/*/launched.json'),
                         *request_path.parent.glob('execution/*/*/retry-1/launched.json')])
        if not claims:
            continue
        if (request_path.parent/'recovery-link.json').exists():
            # Explicit failed-seat recovery is part of its original round.
            # Validate the full immutable authorization/input binding before
            # excluding it; a marker alone cannot bypass cooldown accounting.
            try:
                from .research_recovery import validate_recovery_run
            except ImportError:
                from research_recovery import validate_recovery_run
            validate_recovery_run(request_path.parent, methods)
            continue
        request, raw, _ = read_request(request_path)
        if (request['batch_id'] != request_path.parent.name
                or request['valuation_date'] != request_path.parent.parent.name):
            raise ValueError('research history request path mismatch')
        digest = hashlib.sha256(raw).hexdigest()
        tasks = {task['task_id'] for task in request['tasks']}
        generators = request['generators']
        if any('grok' in path.relative_to(request_path.parent).parts for path in claims):
            generators = set(generators).union(evidence_consumers(request_path.parent, request, raw))
        for claim_path in claims:
            folder = claim_path.parent
            endpoint = folder.parent if folder.name == 'retry-1' else folder
            task, generator = endpoint.parent.name, endpoint.name
            claim = _strict_json(claim_path.read_bytes(), 'research claim')
            if (task not in tasks or generator not in generators
                    or not isinstance(claim, dict) or set(claim) != {'claimed_at', 'request_sha256'}
                    or claim['request_sha256'] != digest):
                raise ValueError('invalid research history claim')
            claimed = _timestamp(claim['claimed_at'], 'research claimed_at')
            if claimed < _timestamp(request['created_at'], 'request created_at'):
                raise ValueError('research claim precedes request')
            started, proven = datetime.now(ZONE), False
            process_path = folder/'process.json'
            if process_path.exists():
                process = _strict_json(process_path.read_bytes(), 'research process')
                if (not isinstance(process, dict) or process.get('task_id') != task
                        or process.get('generator') != generator
                        or process.get('status') not in {'starting','running','completed','failed'}):
                    raise ValueError('invalid research history process')
                started = _timestamp(process.get('started_at'), 'research process started_at')
                if started < claimed:
                    raise ValueError('research process precedes claim')
                pid = process.get('pid')
                if pid is None and process['status'] == 'failed':
                    continue  # Runner positively recorded a failure before Popen.
                if pid is not None and (type(pid) is not int or pid <= 0):
                    raise ValueError('invalid research process pid')
                if process['status'] in {'running','completed'} and pid is None:
                    raise ValueError('launched research process missing pid')
                proven = pid is not None
                if process.get('launched_at') is not None:
                    launched = _timestamp(process['launched_at'], 'research launched_at')
                    if not proven or launched != started:
                        raise ValueError('invalid actual research launch timestamp')
                elif process.get('completed_at') is not None:
                    completed = _timestamp(process['completed_at'], 'research process completed_at')
                    if completed < started:
                        raise ValueError('invalid research process chronology')
                    started = completed  # Legacy started_at preceded Popen; delay safely.
                else:
                    started = datetime.now(ZONE)  # Unfinished legacy evidence has no safe exact start.
            elif (folder/'entry.json').exists():
                result = _strict_json((folder/'entry.json').read_bytes(), 'research entry')
                if (not isinstance(result, dict) or set(result) not in (ENTRY_KEYS, ENTRY_KEYS | {'t1_review'}, ENTRY_KEYS | {'brief'})
                        or result['task_id'] != task or result['generator'] != generator
                        or result['status'] not in {'completed','failed'}):
                    raise ValueError('invalid research history entry')
                started = _timestamp(result['started_at'], 'research entry started_at')
                completed = _timestamp(result['completed_at'], 'research entry completed_at')
                if not claimed <= started <= completed:
                    raise ValueError('invalid research entry chronology')
                started, proven = completed, result['status'] == 'completed'
            identity = (task, request['batch_id'], digest)
            evidence = rounds if proven else uncertain
            evidence[identity] = min(evidence.get(identity, started), started)
    for identity, started in uncertain.items():
        rounds.setdefault(identity, started)
    for (task, batch, digest), started in rounds.items():
        previous = state['last_started'].get(task)
        if previous:
            old = _timestamp(previous['started_at'], 'research started_at')
            if (previous['batch_id'], previous['request_sha256']) != (batch, digest) and old >= started:
                continue
        state['last_started'][task] = dict(started_at=started.astimezone(ZONE).isoformat(),
                                           batch_id=batch, request_sha256=digest)
    return rounds


def _major_downside(kind, facts):
    if not isinstance(facts, dict):
        return False
    if kind == 'forecast' and set(facts) == {'type'}:
        return facts['type'] in ('首亏', '续亏', '预亏')
    if kind == 'forecast':
        if set(facts) != {'type', 'p_change_min', 'p_change_max'} or facts['type'] != '预减':
            return False
        low, high = facts['p_change_min'], facts['p_change_max']
        return all(type(n) in (float, int) and math.isfinite(n) for n in (low, high)) and low <= high <= -50
    if not all(type(n) in (float, int) and math.isfinite(n) for n in facts.values()):
        return False
    if kind == 'express' and set(facts) == {'yoy_net_profit'}:
        return facts['yoy_net_profit'] <= -50
    return kind in ('report', 'express') and set(facts) == {'n_income'} and facts['n_income'] < 0


def _held_earnings_exception(entry, started, now):
    """Only a new dated disclosure in today's immutable request can shorten the interval."""
    today = now.astimezone(ZONE).date()
    if (entry.get('valuation_date') != today.isoformat()
            or not re.fullmatch(r'(SH|SZ)-[0-9]{6}', entry['task_id'])
            or 'candidate_order' in entry):
        return None
    try:
        request, raw, _ = read_request(Path(entry['request']))
        created = _timestamp(request['created_at'], 'created_at')
        if (hashlib.sha256(raw).hexdigest() != entry['request_sha256']
                or request['batch_id'] != entry['batch_id'] or request['valuation_date'] != today.isoformat()
                or created.astimezone(ZONE).date() != today or created > now):
            return None
        task, = [t for t in request['tasks'] if t['task_id'] == entry['task_id']]
        if 'earnings_disclosure' not in task['sources']:
            return None
        trigger = task['data_pack_meta']['research_trigger']
        if trigger['event_key'] != entry['event_key']:
            return None
        code = entry['task_id'].split('-')[1]
        source = trigger['evidence']['earnings_disclosure']
        since = max(started.astimezone(ZONE).date(), date.fromisoformat(source['anchor_date']))
        for key, event in source['events'].items():
            try:
                if not event.get('held_as_of') or not event.get('downside'):
                    continue
                market, ticker, kind, period = key.split(':')
                if (market != 'A' or ticker != code or period != event['period_end']
                        or not re.fullmatch(r'[0-9]{8}', period) or not re.fullmatch(r'[0-9]{8}', event['ann_date'])):
                    continue
                date.fromisoformat(f'{period[:4]}-{period[4:6]}-{period[6:]}')
                ann = event['ann_date']
                announced = date.fromisoformat(f'{ann[:4]}-{ann[4:6]}-{ann[6:]}')
                held = date.fromisoformat(event['held_as_of'])
                notified = date.fromisoformat(event['notified_on'])
                if (since < announced <= notified <= today and today - RESEARCH_INTERVAL <= held <= today
                        and (kind == 'forecast' or period <= ann)
                        and _major_downside(kind, event['downside'])):
                    return dict(event=key, announced=ann, held_as_of=held.isoformat(), downside=event['downside'])
            except (ValueError, KeyError, TypeError, AttributeError, OverflowError):
                # Each disclosure must qualify independently. An invalid sibling is not a veto.
                continue
    except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError):
        # Incomplete legacy or damaged proof must never shorten the original interval.
        return None
    return None


def cooldown_until(state, entry, now):
    previous = state['last_started'].get(entry['task_id'])
    if previous:
        started = _timestamp(previous['started_at'], 'research started_at')
        eligible = started + RESEARCH_INTERVAL
        if now < eligible and not _held_earnings_exception(entry, started, now):
            return eligible.astimezone(ZONE).isoformat()
    return None


def release_reservation(state, entry):
    state['days'].get(entry.get('budget_date'), {}).pop(entry['task_id'], None)
    entry.pop('budget_date', None)
    entry['status'] = 'pending'


def apply_cooldown(state, methods, now, held):
    started_rounds = sync_started(state, methods)
    skipped = []
    for entry in state['entries'].values():
        identity = (entry['task_id'], entry['batch_id'], entry['request_sha256'])
        active = entry['status'] in {'reserved','running','interrupted'}
        if (entry['task_id'], entry['event_key']) in held:
            if active:
                # Retire a stopped automatic round before merging fresh evidence.
                # Keep its files, charged quota and launch history; a live or
                # uncertain process still blocks replacement and new admission.
                execution = methods/'output/runs/investment'/entry['valuation_date']/entry['batch_id']/'execution'/entry['task_id']
                for claim in [*execution.glob('*/launched.json'), *execution.glob('*/retry-1/launched.json')]:
                    require_stopped_process(claim.parent)
                if identity in started_rounds:
                    entry.update(status='failed', error='manual handoff; original automatic round retained')
                else:
                    release_reservation(state, entry)
            continue
        if active and identity in started_rounds:
            continue  # Completing the original pair is not a fresh round.
        next_eligible = cooldown_until(state, entry, now)
        if active and (next_eligible or entry['budget_date'] != now.astimezone(ZONE).date().isoformat()):
            release_reservation(state, entry)
        if (next_eligible and entry['status'] == 'pending'
                and (entry['task_id'], entry['event_key']) not in held):
            skipped.append(dict(task_id=entry['task_id'], batch_id=entry['batch_id'],
                                event_key=entry['event_key'], next_eligible_at=next_eligible))
    return sorted(skipped, key=lambda item: item['task_id'])


def load_manual_holds(root):
    """User-declared handoffs suppress an event, without claiming completion."""
    path = Path(root)/'manual_holds.json'
    if not path.exists():
        return set()
    document = _strict_json(path.read_bytes(), 'manual holds')
    if (not isinstance(document, dict) or set(document) != {'schema_version', 'tasks'}
            or document['schema_version'] != 'research-manual-holds/v1'
            or not isinstance(document['tasks'], dict)):
        raise ValueError('invalid manual holds document')
    held = set()
    for task, entry in document['tasks'].items():
        if (not re.fullmatch(r'(?:SH|SZ)-\d{6}|HK-\d{5}', task)
                or not isinstance(entry, dict) or set(entry) != {'event_key', 'reason', 'created_at'}
                or not isinstance(entry['event_key'], str)
                or not re.fullmatch(r'[0-9a-f]{64}', entry['event_key'])
                or not isinstance(entry['reason'], str) or not entry['reason'].strip()):
            raise ValueError('invalid manual hold entry')
        _timestamp(entry['created_at'], 'manual hold created_at')
        held.add((task, entry['event_key']))
    return held


def scan_requests(exchange, now):
    records, rejected = [], []
    for path in sorted(Path(exchange).glob('requests/*/request.json')):
        try:
            batch_records = []
            request, raw, _ = read_request(path)
            if _timestamp(request['created_at'], 'created_at') > now:
                raise ValueError('future request')
            for task in request['tasks']:
                trigger = task['data_pack_meta'].get('research_trigger')
                if trigger is None:  # Historical/manual requests are not automatic admissions.
                    continue
                if (not isinstance(trigger, dict) or set(trigger) != {'schema_version', 'priority', 'event_key', 'evidence'}
                        or trigger['schema_version'] != 'research-trigger/v1'
                        or type(trigger['priority']) is not int or not 1 <= trigger['priority'] <= 4
                        or not isinstance(trigger['evidence'], dict)):
                    raise ValueError('invalid research scheduling evidence')
                code, market = task['code'].split('.')
                identity = dict(market='HK' if market=='HK' else 'A', code=code,
                                sources=sorted(task['sources']), evidence=trigger['evidence'])
                event_key = hashlib.sha256(json.dumps(identity, sort_keys=True, ensure_ascii=False,
                                                      allow_nan=False).encode()).hexdigest()
                if trigger['event_key'] != event_key:
                    raise ValueError('trigger evidence hash mismatch')
                record = dict(task_id=task['task_id'], event_key=event_key,
                              priority=trigger['priority'], request=str(path.resolve()),
                              request_sha256=hashlib.sha256(raw).hexdigest(),
                              batch_id=request['batch_id'], valuation_date=request['valuation_date'],
                              created_at=request['created_at'])
                if CANDIDATE_SOURCE in task['sources']:
                    source = trigger['evidence'].get(CANDIDATE_SOURCE, {})
                    order = source.get('order') if isinstance(source, dict) else None
                    if (task['sources'] != [CANDIDATE_SOURCE] or type(order) is not int or order < 0
                            or source.get('research_on') != request['valuation_date']):
                        raise ValueError('invalid research candidate evidence')
                    record['candidate_order'] = order
                batch_records.append(record)
            records.extend(batch_records)
        except (ValueError, OSError, KeyError, TypeError) as exc:
            rejected.append(dict(path=str(path), reason=str(exc)))
    return records, rejected


def collect_candidate_packs(methods, exchange, now, state, held, records, cancelled, event_log, run_id):
    day = now.date().isoformat()
    try:
        due = due_candidates(methods/'config/research_candidates.json', day)
    except (OSError, TypeError, ValueError) as exc:
        journal(event_log, 'candidate_pack_failed', run_id=run_id, details={'reason': str(exc)})
        return False, [{'reason': str(exc)}]
    if not due:
        return False, []

    ready = {e['task_id'] for e in records if e['valuation_date'] == day and 'candidate_order' in e}
    held_ids = {task_id for task_id, _ in held}
    used = state['days'].get(day, {})
    if len(used) >= DAILY_LIMIT:
        return False, []
    jobs = []
    for candidate in due:
        code, suffix = candidate['code'].split('.')
        task_id = f'{suffix}-{code}'
        if (task_id not in ready and task_id not in used and task_id not in held_ids
                and cooldown_until(state, {'task_id': task_id}, now) is None):
            jobs.append((task_id, candidate))
    if not jobs:
        return False, []

    def fetch(job):
        task_id, candidate = job
        ai_root = methods.parent/'ai_investment'
        try:
            if cancelled.is_set():
                raise ValueError('scheduler cancelled before candidate pack launch')
            command = [sys.executable, str(methods/'scripts/research_candidate_packs.py'),
                       str(ai_root), str(Path(exchange).resolve()), json.dumps(candidate)]
            with subprocess.Popen(command, cwd=ai_root, start_new_session=True) as process:
                try:
                    wait_for_process(process, 240, cancelled)
                finally:
                    stop_group(process)
            if process.returncode != 0:
                raise ValueError(f'candidate pack process exited with status {process.returncode}')
        except (OSError, ValueError) as exc:
            failure = dict(task_id=task_id, reason=str(exc))
            journal(event_log, 'candidate_pack_failed', run_id=run_id, task_id=task_id, details=failure)
            return failure
        journal(event_log, 'candidate_pack_ready', run_id=run_id, task_id=task_id)
        return None

    with ThreadPoolExecutor(max_workers=min(CANDIDATE_PACK_CONCURRENCY, len(jobs))) as pool:
        return True, [failure for failure in pool.map(fetch, jobs) if failure is not None]


def queue_order(entry):
    order = entry.get('candidate_order')
    return (order is None, order if order is not None else entry['priority'],
            entry['first_seen'], entry['task_id'])


def merge_candidates(state, records, now):
    for record in sorted(records, key=lambda r: (r['created_at'], r['batch_id'])):
        key = record['task_id']
        if record['event_key'] in state['completed_events']:
            continue
        previous = state['entries'].get(key)
        if previous and previous['status'] in {'reserved', 'running', 'interrupted'}:
            continue
        if previous:
            same_day = previous['valuation_date'] == record['valuation_date']
            previous_order = (same_day and 'candidate_order' in previous, previous['created_at'])
            incoming_order = (same_day and 'candidate_order' in record, record['created_at'])
            if previous_order > incoming_order:
                continue
        if previous and previous['status'] == 'failed' and previous['request_sha256'] == record['request_sha256']:
            continue  # Exhausted rounds need fresh input after cooldown; do not reopen a seal.
        if previous and all(previous.get(k) == record.get(k) for k in
                            ('event_key', 'request_sha256', 'batch_id', 'created_at')):
            continue  # Retain the explicit disposition while rescanning the same request.
        disposition = (previous or {}).get('admission', {})
        resolved = (bool(disposition.get('decisions')) and not disposition.get('requires_fresh_input')
                    and all(d.get('disposition') == 'handled' for d in disposition['decisions'])
                    and previous['event_key'] != record['event_key'])
        first = previous['first_seen'] if previous and previous['status'] != 'completed' and not resolved else now.isoformat()
        state['entries'][key] = dict(record, first_seen=first, status='pending')


def _pending_today(state, day, held):
    return [e for e in state['entries'].values()
            if e['status'] == 'pending' and e['valuation_date'] == day
            and (e['task_id'], e['event_key']) not in held
            and e.get('admission', {}).get('date') != day]


def wait_until(state, now, held, due):
    """One bounded wait before packing/reserving, never a second daily admission."""
    day = now.date().isoformat()
    used = state['days'].get(day, {})
    if len(used) >= DAILY_LIMIT or any(e['status'] in {'reserved', 'running', 'interrupted'}
                                      for e in state['entries'].values()):
        return None
    eligible = {e['task_id']: e for e in _pending_today(state, day, held)}
    held_ids = {task for task, _ in held}
    for candidate in due:
        code, suffix = candidate['code'].split('.')
        task = f'{suffix}-{code}'
        if task not in held_ids:
            eligible[task] = dict(task_id=task, candidate_order=candidate['order'], first_seen='')
    deadlines = []
    for task, entry in eligible.items():
        if task in used:
            continue
        stamp = cooldown_until(state, entry, now)
        ready = _timestamp(stamp, 'cooldown end') if stamp else now
        if ready.date() == now.date() and ready <= now + MAX_COOLDOWN_WAIT:
            deadlines.append((queue_order(entry), ready))
    selected = sorted(deadlines)[:DAILY_LIMIT-len(used)]
    return max((ready for _, ready in selected if ready > now), default=None)


def pending_admissions(state, now, *, held=frozenset()):
    """Preview the existing priority/budget rules without claiming quota."""
    today = now.astimezone(ZONE).date().isoformat()
    used = state['days'].get(today, {})
    remaining = max(0, DAILY_LIMIT - len(used))
    candidates = [e for e in _pending_today(state, today, held)
                  if e['task_id'] not in used and cooldown_until(state, e, now) is None]
    candidates.sort(key=queue_order)
    return candidates[:remaining]


def apply_admission(state, exchange, now):
    """Reconcile explicit daily demand dispositions; absence never cancels work.

    Keep pending entries in refresh-needed for earnings recovery. Never mark a
    research completion, alter first_seen/budget, or interrupt a started round.
    """
    today = now.astimezone(ZONE).date().isoformat()
    for entry in state['entries'].values():
        entry.pop('admission', None)
    path = Path(exchange) / 'admission/latest.json'
    if not path.exists():
        return []
    try:
        snapshot = path.read_bytes()
        doc = _strict_json(snapshot, 'research admission')
        if doc.get('schema_version') != 'research-admission/v1' or not isinstance(doc.get('listings'), list):
            raise ValueError('invalid research admission schema')
        stamp = _timestamp(doc['created_at'], 'admission created_at')
        observed = _timestamp(doc['observed_at'], 'admission observed_at')
        if doc.get('date') != today or stamp.astimezone(ZONE).date().isoformat() != today or stamp > now:
            return ['准入快照日期无效或过期，保留原需求']
        if observed > stamp or observed.astimezone(ZONE).date().isoformat() != today:
            return ['准入观测时点无效，保留原需求']
        updates, seen = [], set()
        for row in doc['listings']:
            task = row['task_id']
            if task in seen or not re.fullmatch(LISTING, task):
                raise ValueError('duplicate/invalid admission listing')
            seen.add(task)
            entry = state['entries'].get(task)
            if (not entry or entry['status'] != 'pending' or entry['priority'] == 1
                    or 'candidate_order' in entry):
                continue
            if row.get('bypass') == 'monitor_stale':
                continue
            if _timestamp(entry['created_at'], 'request created_at') > observed:
                continue
            exact = entry['event_key'] == row['original_event_key']
            request_path = Path(entry['request']).resolve()
            if not request_path.is_relative_to(Path(exchange).resolve()):
                raise ValueError('admission request outside exchange')
            raw = request_path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != entry['request_sha256']:
                raise ValueError('admission request changed')
            request = _strict_json(raw, 'admission request')
            original = next(t for t in request['tasks'] if t['task_id'] == task)
            sources = set(original['sources'])
            decisions = row['decisions']
            if 'monitor_stale' in sources or not sources <= set(row['original_sources']):
                continue
            eligible = set()
            historical_ref = dict(event_key=entry['event_key'], request_sha256=entry['request_sha256'])
            for decision in decisions:
                if decision.get('disposition') not in {'handled','waiting','needs_evidence'}:
                    continue
                expiry = datetime.strptime(decision['valid_until'], '%Y-%m-%d').date().isoformat()
                if (decision.get('reason') and decision.get('reopen_when') and expiry > today
                        and re.fullmatch(r'[0-9a-f]{64}', decision.get('review_sha256', ''))
                        and (exact or historical_ref in decision.get('supersedes', []))):
                    eligible.add(decision['source'])
            removed = set(row['original_sources']) - set(row['effective_sources'])
            if not removed or not removed <= eligible or not (sources & removed):
                continue
            updates.append((entry, dict(date=today, decisions=decisions,
                                       requires_fresh_input=bool(row['effective_sources']),
                                       snapshot_sha256=hashlib.sha256(snapshot).hexdigest())))
        for entry, disposition in updates:
            entry['admission'] = disposition
        return []
    except (ValueError, OSError, KeyError, TypeError, AttributeError, StopIteration) as exc:
        return [f'准入快照不可用，保留原需求: {exc}']


def reserve(state, now, *, held=frozenset()):
    today = now.astimezone(ZONE).date().isoformat()
    chosen = pending_admissions(state, now, held=held)
    used = state['days'].setdefault(today, {})
    for entry in chosen:
        entry.update(status='reserved', budget_date=today)
        used[entry['task_id']] = entry['event_key']
    return chosen


def prepare_entry(entry, methods, *, runtime_config=None):
    request_path = Path(entry['request'])
    request, raw, _ = read_request(request_path)
    if hashlib.sha256(raw).hexdigest() != entry['request_sha256']:
        raise ValueError('admitted request changed')
    # Prepare once before recording any provider failures; an incomplete run
    # directory must never prevent the second provider from receiving its pack.
    run = (prepare_request(request_path, methods) if runtime_config is None else
           prepare_request(request_path, methods, runtime_config=runtime_config))
    return request, raw, run


def admission_profiles(entries, methods, runtime_config=None):
    """Resolve preflight profiles before reservation; load live config only once.

    Prepared batches select their frozen plan or legacy inherited defaults.
    The returned configs apply only to batches that still need preparation.
    A missing request remains a preparation failure, preserving its existing
    error/release handling without an unnecessary early read.
    """
    profiles, preparation_configs, seen = [], {}, set()
    current = None
    for entry in entries:
        identity = (entry['valuation_date'], entry['batch_id'])
        if identity in seen:
            continue
        seen.add(identity)
        run = methods/'output/runs/investment'/entry['valuation_date']/entry['batch_id']
        request_path = Path(entry['request'])
        request = raw = None
        if request_path.is_file():
            request, raw, _ = read_request(request_path)
            if hashlib.sha256(raw).hexdigest() != entry['request_sha256']:
                raise ValueError('admitted request changed')
        generators = request['generators'] if request is not None else sorted(DEFAULT_GENERATORS)
        if run.exists():
            snapshot_folder = run/'framework-snapshot'
            if snapshot_folder.exists() or snapshot_folder.is_symlink():
                if request is None:
                    raise ValueError('frozen batch requires its admitted request for preflight')
                _, snapshot = snapshot_hashes(run)
                plan = research_runtime.load_plan(run, request, raw, snapshot)
                # An interrupted v3 batch may already have switched individual
                # stocks. Each remaining provider preflights before its own claim.
                if research_runtime.grok_first(plan):
                    generators = ['codex']
                profiles.extend(research_runtime.profile_for_plan(plan, g) for g in generators)
            else:
                # Historical pre-snapshot batches are checked/migrated by the
                # runner before dispatch; they never inherit today's config.
                profiles.extend(research_runtime.default_profile(generator) for generator in generators)
            continue
        if current is None:
            current = (research_runtime.validate_config(runtime_config) if isinstance(runtime_config, dict)
                       else research_runtime.load_config(runtime_config))
        if runtime_config is not None:
            preparation_configs[identity] = current
        if request is not None:
            plan = research_runtime.build_plan(request, raw, current)
            if research_runtime.grok_first(plan):
                generators = ['codex', 'grok']
            profiles.extend(plan['profiles'][g] for g in generators)
        else:
            by_id = {profile['profile_id']: profile for profile in current['profiles']}
            # A vanished request cannot introduce a new provider. Preserve the
            # old missing-input failure path without preflighting every newly
            # supported lookup binding in a production configuration.
            profiles.extend(by_id[current['active'][producer]] for producer in generators
                            if producer in current['active'])
    return profiles, preparation_configs


def require_stopped_process(folder):
    """A durable claim without launch/stop evidence may hide an orphaned CLI."""
    path = folder / 'process.json'
    process = _strict_json(path.read_bytes(), 'process') if path.exists() else {}
    if not isinstance(process, dict):
        raise ValueError('invalid research process record')
    pid = process.get('pid')
    if ((folder / 'launched.json').exists()
            and ('pid' not in process or pid is None and process.get('status') != 'failed')):
        raise RuntimeError(f'previous research launch uncertain; inspect attempt before recovery: {folder}')
    if pid is not None:
        if type(pid) is not int or pid <= 0:
            raise ValueError('invalid research process pid')
        if group_alive(pid):
            raise RuntimeError('research process group still exists; preserve result and concurrency slot')
    return process


class GrokQuota(Event):
    # One dispatch only. Keep the evidence that stopped subsequent launches.
    source = None

    @staticmethod
    def evidence(folder, methods):
        path = folder/'process.json'
        return dict(path=path.relative_to(methods).as_posix(),
                    sha256=hashlib.sha256(path.read_bytes()).hexdigest())

    def exhaust(self, folder, methods):
        self.source = self.evidence(folder, methods)
        self.set()


def run_provider_entry(entry, generator, request, raw, run, methods, clis, timeout,
                       cancelled, event_log=None, run_id=None, *, grok_quota=None, supplement=None):
    if supplement is None:
        supplement = generator == 'grok'
    task = next(task for task in request['tasks'] if task['task_id']==entry['task_id'])
    profile = execution_profile(run, request, raw, generator)
    cli = (clis or {}).get(generator) or default_cli(generator, profile)
    # Retrying stays in the same worker slot. The coordinator receives only the
    # terminal outcome, so a first failure cannot prematurely seal a stock.
    for attempt in (1, 2):
        folder = execution_folder(run, task, generator, attempt)
        saved = folder / 'entry.json'
        if (folder / 'launched.json').exists() and not saved.exists():
            process = require_stopped_process(folder)
            stamp = datetime.now(ZONE).isoformat()
            atomic_json(saved, dict(task_id=entry['task_id'], generator=generator, status='failed',
                                   reason='interrupted after durable claim; original attempt retained',
                                   started_at=process.get('started_at', stamp), completed_at=stamp,
                                   report=None, price_map=None))
        dispatching = not saved.exists()
        if dispatching:
            if generator == 'grok' and grok_quota is not None and grok_quota.is_set():
                details = dict(failure_kind=research_grok_draft.QUOTA_EXHAUSTED,
                               reason='No new Grok launch after confirmed quota exhaustion in this scheduler run')
                journal(event_log, 'supplement_skipped', run_id=run_id, batch_id=entry['batch_id'],
                        task_id=entry['task_id'], generator=generator, details=details)
                return 'skipped_quota_exhausted', details
            if cancelled.is_set():
                raise RuntimeError('scheduler cancelled; unlaunched provider remains pending')
            try:
                journal(event_log,'provider_dispatch',run_id=run_id,batch_id=entry['batch_id'],
                        task_id=entry['task_id'],generator=generator,
                        details={'execution':str(folder),'attempt':attempt})
                run_provider(run, request, raw, task, generator, cli, methods,
                             timeout, cancelled, launch_date=entry['budget_date'], attempt=attempt,
                             reviewer_cli=(clis or {}).get('codex'))
            except (ValueError, OSError) as exc:
                if not saved.exists():
                    if cancelled.is_set():
                        raise RuntimeError('scheduler cancelled; unlaunched provider remains pending') from exc
                    process_path = folder/'process.json'
                    process = _strict_json(process_path.read_bytes(), 'process') if process_path.exists() else {}
                    if process.get('pid') and group_alive(process['pid']):
                        raise RuntimeError('research process group still exists; preserve active attempt') from exc
                    stamp = datetime.now(ZONE).isoformat()
                    atomic_json(saved, dict(task_id=entry['task_id'], generator=generator,
                                            status='failed', reason=str(exc), started_at=stamp,
                                            completed_at=stamp, report=None, price_map=None))
        result = _strict_json(saved.read_bytes(), 'entry')
        process = require_stopped_process(folder)
        if result['status'] == 'completed' and 'brief' not in result and 't1_reviewer' in profile:
            reviewed = _strict_json((folder/'runner/t1-review.json').read_bytes(), 'T1 purpose receipt')
            if 't1_review' not in result or reviewed != result['t1_review']:
                raise ValueError('completed result differs from required T1 purpose review')
        model = observed_model(folder, generator, profile=profile)
        retry = attempt == 1 and result['status'] == 'failed' and retryable_failure(folder)
        journal(event_log,'provider_finished',run_id=run_id,batch_id=entry['batch_id'],
                task_id=entry['task_id'],generator=generator,status=result['status'],
                details=dict(reason=result['reason'],actual_model=model,attempt=attempt,
                             retryable=retry,report=result.get('report'),
                             price_map=result.get('price_map'),execution=str(folder)))
        result_manifest = folder / 'queue-result.json'
        if not result_manifest.exists():
            atomic_json(result_manifest, manifest(request, raw, [result]))
        checked = research_brief.load_results(result_manifest, Path(entry['request']), methods, grok_supplement=generator == 'grok')
        if checked['results'] != [result]:
            raise ValueError('queue manifest differs from terminal result')
        if retry:
            if cancelled.is_set():
                raise RuntimeError('scheduler cancelled; retry remains pending without a final seal')
            journal(event_log,'provider_retry_scheduled',run_id=run_id,batch_id=entry['batch_id'],
                    task_id=entry['task_id'],generator=generator,
                    details=dict(reason=result['reason'],attempt=2,max_attempts=2,execution=str(folder/'retry-1')))
            continue
        receipt = dict(generator=generator, manifest=str(result_manifest.relative_to(methods)),
                       manifest_sha256=hashlib.sha256(result_manifest.read_bytes()).hexdigest(), actual_model=model)
        if (generator == 'grok' and not supplement and attempt == 2 and result['status'] == 'failed'
                and process.get('failure_kind') == research_grok_draft.ATTEMPTS_EXHAUSTED):
            receipt.update(failure_kind=process['failure_kind'], reason=result['reason'])
        if (generator == 'grok' and result['status'] == 'failed'
                and process.get('failure_kind') == research_grok_draft.QUOTA_EXHAUSTED):
            receipt.update(failure_kind=process['failure_kind'], reason=result['reason'])
            # An interrupted task keeps its substitution, but its saved
            # failure says nothing about quota for other stocks today.
            if dispatching and grok_quota is not None:
                grok_quota.exhaust(folder, methods)
        if supplement and result['status'] == 'completed':
            receipt['comparison'] = research_grok_review.comparison(
                run, task['task_id'], methods, receipt, Path(entry['request']),
                reviewer=((clis or {}).get('codex') or 'codex', min(timeout, 300), cancelled))
        return result['status'], receipt


def seal_entry(entry, state_root, request, results, event_log=None, run_id=None, binding=None):
    generators = request['generators']
    schema = seal_schema(request)
    if binding:
        generators = ['codex', 'dsh' if binding['quota_fallback'] else 'grok']
        schema = research_grok_review.seals.ORDERED_SEAL
    succeeded = any(results[g][0]=='completed' for g in generators)
    seal = dict(schema_version=schema, **(binding or {}), task_id=entry['task_id'],
                batch_id=entry['batch_id'], event_key=entry['event_key'],
                request=entry['request'], request_sha256=entry['request_sha256'],
                budget_date=entry['budget_date'], results=[results[g][1] for g in generators])
    research_only = 'candidate_order' in entry
    seal_dir = 'candidate-sealed' if research_only else 'sealed'
    path = state_root / seal_dir / f"{entry['batch_id']}-{entry['task_id']}.json"
    if path.exists():
        if _strict_json(path.read_bytes(), 'seal') != seal:
            raise ValueError('sealed receipt already exists with different contents')
    else:
        atomic_json(path, seal)
    entry.update(status='completed' if succeeded else 'failed', sealed=str(path))
    journal(event_log,'stock_sealed',run_id=run_id,batch_id=entry['batch_id'],task_id=entry['task_id'],
            status=entry['status'],details={'seal':str(path)})


def run_synthesis(entry, request, raw, run, methods, clis, timeout, cancelled, event_log,
                  run_id, results, binding, state_root):
    if __package__:
        from . import research_synthesis
    else:
        import research_synthesis
    task_id = entry['task_id']
    # No public v3 seal, even briefly. An interrupted worker can reopen the same
    # immutable private pair without claiming another listing or provider.
    private = dict(entry)
    seal_entry(private, research_synthesis.directory(run, task_id), request, results, binding=binding)
    base = Path(private['sealed'])
    target = state_root/base.parent.name/base.name
    def dispatch():
        # GPT synthesis owns pricing. Never call the legacy median publisher.
        return run_provider_entry(entry, 'dsh', request, raw, run, methods, clis, timeout,
                                  cancelled, event_log, run_id, supplement=False)
    cli = (clis or {}).get('codex') or default_cli('codex', execution_profile(run, request, raw, 'codex'))
    wrapper = research_synthesis.execute(base, target, methods, Path(entry['request']).parent,
                                         cli, timeout, cancelled, dispatch, state_root=state_root)
    route = methods/wrapper['route']['path']
    update = dict(status='completed', sealed=str(target), synthesis=wrapper['final']['report'],
                  dsh_route=str(route), review_mode=research_grok_review.seals.read(route)['review']['mode'])
    if not binding['quota_fallback']:
        third = wrapper['supplement']
        update['dsh_supplement'] = dict(status='completed', **third) if third else dict(status='skipped')
    return update


def reject_live_previous_attempts(state, methods):
    """An orphaned old CLI must not sit outside the new concurrency budget."""
    for entry in state['entries'].values():
        if entry['status'] not in {'reserved','running','interrupted'}:
            continue
        execution = methods/'output/runs/investment'/entry['valuation_date']/entry['batch_id']/'execution'/entry['task_id']
        decision = execution/'synthesis/decision'
        if decision.is_dir():
            if __package__:
                from . import research_synthesis_report
            else:
                import research_synthesis_report
            research_synthesis_report.require_stopped(decision)
        for claim in [*execution.glob('*/launched.json'), *execution.glob('*/retry-1/launched.json')]:
            require_stopped_process(claim.parent)


def review_recovered_pairs(state, state_root, methods, clis, timeout, cancelled, held, event_log, run_id, grok_quota):
    """Only revisit currently tracked rounds marked incomplete by the live router."""
    failures = []
    for entry in state['entries'].values():
        task_id = entry['task_id']
        third = 'dsh' if entry.get('research_order') == research_runtime.GROK_FIRST else 'grok'
        if (entry.get(third + '_supplement', {}).get('status') != 'incomplete_pair'
                or entry['status'] != 'completed' or (task_id, entry['event_key']) in held
                or cancelled.is_set()):
            continue
        base = Path(entry['sealed'])
        wrappers = [p for p in base.parent.glob(base.stem+'-recovery-*.json')
                    if not p.stem.endswith(('-grok-pricing', '-dsh-pricing'))]
        if third == 'dsh':
            wrappers = [p for p in wrappers if p.stem == base.stem + '-recovery-grok']
        restore = base.with_name(base.stem+'-publication-restore.json')
        if third == 'grok' and restore.exists():
            wrappers.append(restore)
        if not wrappers:
            continue
        try:
            if len(wrappers) != 1:
                raise ValueError('multiple recovery seals for one routed pair')
            request, raw, _ = read_request(Path(entry['request']))
            run = methods/'output/runs/investment'/request['valuation_date']/request['batch_id']
            route = research_grok_review.live_route(wrappers[0], run, request, task_id, methods)
            dest = research_grok_review.route_file(run, task_id, third).with_name(f'{third}-review-recovered-route.json')
            research_grok_review.record(dest, route)
            entry[third + '_recovered_route'] = str(dest)
            supplement = dict(status=route['status'])
            if route['status'] == 'triggered':
                status, receipt = run_provider_entry(entry, third, request, raw, run, methods, clis,
                                                     timeout, cancelled, event_log, run_id, grok_quota=grok_quota,
                                                     supplement=True)
                supplement = dict(status=status, **receipt)
        except (ValueError, OSError) as exc:
            supplement = dict(status='failed', reason=str(exc))
        entry[third + '_supplement'] = supplement
        if supplement['status'] in ('failed', 'skipped_quota_exhausted'):
            failures.append(dict(task_id=task_id, **supplement))
        atomic_json(state_root/'state.json', state)
    return failures


def _refresh(state, entries, exchange, methods, state_root, now, *, apply):
    pending, audit = research_refresh.project(
        entries, exchange, methods, now, lambda entry: cooldown_until(state, entry, now))
    if apply:
        atomic_json(state_root/'refresh-audit'/f'{now.date()}.json', audit)
        atomic_json(state_root/'refresh-needed.json', pending)
    return len(pending), audit


def refresh_view(exchange, methods, state_root, now, *, apply=False):
    """Rebuild only the refresh view. Never run a check or change queue history."""
    def build():
        if not (state_root/'state.json').is_file():
            raise ValueError('queue ledger missing; cannot rebuild refresh view')
        state = load_state(state_root/'state.json')
        held = load_manual_holds(state_root)
        entries = [e for e in state['entries'].values() if (e['task_id'], e['event_key']) not in held]
        if apply and any(e['status'] in {'reserved', 'running', 'interrupted'} for e in state['entries'].values()):
            raise ValueError('cannot refresh with active queue entries')
        return _refresh(state, entries, exchange, methods, state_root, now, apply=apply)[1]

    if not apply:
        return build()
    with queue_lock(state_root):
        return build()


def tick(exchange, methods=ROOT, state_root=None, *, execute=False, clis=None, timeout=3600,
         once_daily=False,event_log=None,max_concurrency=MAX_CONCURRENCY,runtime_config=None):
    if type(max_concurrency) is not int or not 1 <= max_concurrency <= MAX_CONCURRENCY:
        raise ValueError(f'max_concurrency must be an integer from 1 to {MAX_CONCURRENCY}')
    methods = Path(methods).resolve()
    state_root = Path(state_root or methods / 'output/research_queue')
    now = datetime.now(ZONE)
    if execute and once_daily and now.hour < 5:
        # Calendar wakeups are only a clock gate, not a research check. A host
        # timezone change or DST must never consume today's marker before 05:00.
        return dict(mode='run', status='not_due', failures=[], rejected=[])
    if not execute:
        records, rejected = scan_requests(exchange, now)
        held = load_manual_holds(state_root)
        state = load_state(state_root / 'state.json')
        apply_cooldown(state, methods, now, held)
        merge_candidates(state, records, now)
        cooldown_skipped = apply_cooldown(state, methods, now, held)
        admission_warnings = apply_admission(state, exchange, now)
        selected = reserve(state, now, held=held)
        manual_held = sorted(e['task_id'] for e in state['entries'].values()
                             if (e['task_id'], e['event_key']) in held)
        return dict(selected=selected, rejected=rejected, mode='plan', manual_held=manual_held,
                    cooldown_skipped=cooldown_skipped, admission_warnings=admission_warnings,
                    admission_deferred=[e['task_id'] for e in state['entries'].values() if e.get('admission')])
    with queue_lock(state_root), cancellation_scope() as cancelled:
        grok_quota = GrokQuota()
        run_id='research-'+uuid4().hex
        check_path=state_root/'daily-check.json'
        if once_daily and check_path.exists():
            checked=_strict_json(check_path.read_bytes(),'daily research check')
            if (not isinstance(checked,dict) or set(checked)!={'checked_on','checked_at'}
                    or not isinstance(checked['checked_on'],str)
                    or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',checked['checked_on'])
                    or checked['checked_on']>now.date().isoformat()
                    or _timestamp(checked['checked_at'],'checked_at').astimezone(ZONE).date().isoformat()!=checked['checked_on']):
                raise ValueError('invalid daily research check; refuse a second admission')
            if checked['checked_on']==now.date().isoformat():
                journal(event_log,'already_checked',run_id=run_id)
                return dict(mode='run',status='already_checked',failures=[],rejected=[])
        journal(event_log,'check_started',run_id=run_id)
        held = load_manual_holds(state_root)
        state_path = state_root / 'state.json'
        state = load_state(state_path)
        reject_live_previous_attempts(state, methods)
        if once_daily:
            atomic_json(check_path,dict(checked_on=now.date().isoformat(),checked_at=now.isoformat()))
        records, rejected = scan_requests(exchange, now)
        apply_cooldown(state, methods, now, held)
        merge_candidates(state, records, now)
        if once_daily:
            # Resolve current demand first so a waiting disclosure cannot delay
            # the check. The pack/admission gates run again at the actual clock.
            apply_admission(state, exchange, now)
            try:
                due = due_candidates(methods/'config/research_candidates.json', now.date().isoformat())
            except (OSError, TypeError, ValueError):
                due = []  # collect_candidate_packs records the configuration error.
            deadline = wait_until(state, now, held, due)
            if deadline:
                journal(event_log, 'cooldown_wait', run_id=run_id, details={'until': deadline.isoformat()})
                delay = min(MAX_COOLDOWN_WAIT, deadline - datetime.now(ZONE))
                if delay.total_seconds() > 0 and cancelled.wait(delay.total_seconds()):
                    return dict(mode='run', status='cancelled', failures=[], rejected=rejected)
                now = datetime.now(ZONE)
                if now.date() != deadline.date():
                    raise ValueError('day changed during cooldown wait')
                # The queue lock does not lock the upstream pack publisher.
                # Re-read before selecting a batch or checking its admission.
                records, rejected = scan_requests(exchange, now)
                merge_candidates(state, records, now)
        attempted, failures = collect_candidate_packs(methods, exchange, now, state, held, records,
                                                       cancelled, event_log, run_id)
        if cancelled.is_set():
            return dict(mode='run', status='cancelled', failures=failures, rejected=rejected)
        if attempted:
            now = datetime.now(ZONE)
            records, rejected = scan_requests(exchange, now)
            merge_candidates(state, records, now)
        cooldown_skipped = apply_cooldown(state, methods, now, held)
        admission_warnings = apply_admission(state, exchange, now)
        for warning in admission_warnings:
            journal(event_log, 'admission_warning', run_id=run_id, details={'reason': warning})
        for entry in state['entries'].values():
            if entry.get('admission'):
                journal(event_log, 'admission_deferred', run_id=run_id, task_id=entry['task_id'], details=entry['admission'])
        for skipped in cooldown_skipped:
            journal(event_log,'cooldown_skipped',run_id=run_id,task_id=skipped['task_id'],
                    batch_id=skipped['batch_id'],details=skipped)
        eligible = [e for e in state['entries'].values() if (e['task_id'], e['event_key']) not in held]
        manual_held = sorted(e['task_id'] for e in state['entries'].values()
                             if (e['task_id'], e['event_key']) in held)
        journal(event_log,'queue_checked',run_id=run_id,
                details=dict(candidates=len(eligible),manual_held=manual_held,rejected=rejected))
        active = any(e['status'] in {'reserved','running','interrupted'} for e in eligible)
        ready = pending_admissions(state, now, held=held)
        if not active and not ready:
            atomic_json(state_path, state)
            deferred, _ = _refresh(state, eligible, exchange, methods, state_root, datetime.now(ZONE), apply=True)
            recovered_failures = review_recovered_pairs(state, state_root, methods, clis, timeout, cancelled,
                                                        held, event_log, run_id, grok_quota)
            journal(event_log,'no_research',run_id=run_id,details=dict(deferred=deferred))
            return dict(mode='run', used=len(state['days'].get(now.date().isoformat(), {})),
                        deferred=deferred, rejected=rejected, failures=failures, manual_held=manual_held,
                        cooldown_skipped=cooldown_skipped, supplement_failures=recovered_failures)
        admissions = [e for e in eligible if e['status'] in {'reserved', 'running', 'interrupted'}]
        admissions.extend(ready)
        profiles, preparation_configs = admission_profiles(admissions, methods, runtime_config)
        # Every selected profile must pass before claiming daily slots. The
        # callback remains the scheduler's public compatibility/patch point.
        checked_profiles = set()
        for profile in profiles:
            identity = research_runtime.canonical_bytes(profile)
            if identity in checked_profiles:
                continue
            checked_profiles.add(identity)
            generator = profile['producer']
            cli = (clis or {}).get(generator) or default_cli(generator, profile)
            if not cli or not os.access(cli, os.X_OK):
                raise ValueError(f'{generator} executable unavailable; no quota reserved')
            preflight_profile(cli, profile, methods, codex_check=check_codex_cli)
        selected = reserve(state, now, held=held)
        atomic_json(state_path, state)
        for entry in selected:
            previous = state['last_started'].get(entry['task_id'])
            if previous:
                started = _timestamp(previous['started_at'], 'research started_at')
                if now < started + RESEARCH_INTERVAL:
                    journal(event_log, 'held_earnings_admitted', run_id=run_id, task_id=entry['task_id'],
                            batch_id=entry['batch_id'], details=_held_earnings_exception(entry, started, now))
        journal(event_log,'quota_reserved',run_id=run_id,details=dict(
            used=len(state['days'][now.date().isoformat()]),
            selected=[dict(task_id=e['task_id'],priority=e['priority'])
                      for e in sorted(eligible, key=queue_order) if e['status']=='reserved']))
        if not (state_root/'initialized.json').exists():
            atomic_json(state_root/'initialized.json', dict(created_at=now.isoformat()))
        contexts, jobs, outcomes, errors = {}, deque(), {}, {}
        consumers, sealed, bindings, thirds = {}, {}, {}, {}
        syntheses = set()
        supplement_failures = []
        partial_successes = []
        def persist_entry(entry, error=None):
            if error is not None:
                entry.update(status='interrupted', error=str(error))
                failures.append(dict(task_id=entry['task_id'], reason=str(error)))
                journal(event_log,'stock_failed',run_id=run_id,task_id=entry['task_id'],details={'reason':str(error)})
            elif entry['status']=='completed':
                entry.pop('error', None)
                state['completed_events'][entry['event_key']] = entry['sealed']
            elif entry['status']=='failed':
                failures.append(dict(task_id=entry['task_id'], reason=entry.get('error', 'all providers failed')))
            started_rounds = sync_started(state, methods)
            identity = (entry['task_id'], entry['batch_id'], entry['request_sha256'])
            if identity not in started_rounds:
                state['days'].get(entry.get('budget_date'), {}).pop(entry['task_id'], None)
                if entry['status'] == 'interrupted':
                    entry['status'] = 'pending'
                    entry.pop('budget_date', None)
            atomic_json(state_path, state)

        for entry in sorted(eligible, key=queue_order):
            if entry['status'] not in {'reserved', 'running', 'interrupted'}:
                continue
            if cancelled.is_set():
                break
            actual_today = datetime.now(ZONE).date().isoformat()
            run = methods/'output/runs/investment'/entry['valuation_date']/entry['batch_id']
            if entry['budget_date'] != actual_today and not any(
                    run.glob(f"execution/{entry['task_id']}/*/launched.json")):
                state['days'][entry['budget_date']].pop(entry['task_id'], None)
                entry['status'] = 'pending'
                atomic_json(state_path, state)
                continue
            entry['status'] = 'running'
            atomic_json(state_path, state)
            try:
                selected_config = preparation_configs.get((entry['valuation_date'], entry['batch_id']))
                request, raw, run = (prepare_entry(entry, methods) if selected_config is None else
                                     prepare_entry(entry, methods, runtime_config=selected_config))
                task_id = entry['task_id']
                chain = evidence_consumers(run, request, raw)
                if chain == ('grok', 'dsh'):
                    binding = research_grok_review.seals.ordered_binding(run, request, raw, task_id, methods)
                    bindings[task_id] = binding
                    entry['research_order'] = research_runtime.GROK_FIRST
                    plan = research_runtime.load_plan(run, request, raw, snapshot_hashes(run)[1])
                    if research_runtime.synthesis_enabled(plan):
                        syntheses.add(task_id)
                    if binding['quota_fallback']:
                        chain = ('dsh',)
                consumers[task_id] = chain
                thirds[task_id] = chain[1] if len(chain) == 2 else None
                contexts[entry['task_id']] = (entry, request, raw, run)
                outcomes[entry['task_id']] = {}
                generators = ['codex'] if consumers[entry['task_id']] else request['generators']
                jobs.extend((entry, generator, request, raw, run) for generator in generators)
            except (ValueError, OSError, RuntimeError) as exc:
                persist_entry(entry, exc)
        if once_daily and state_root == methods/'output/research_queue':
            try:
                research_sol_pilot.bind(methods, jobs, now.date().isoformat(), atomic_json)
            except (ValueError, OSError, KeyError) as exc:
                journal(event_log, 'sol_pilot_assignment_failed', run_id=run_id, details={'reason': str(exc)})
        journal(event_log,'parallel_dispatch_started',run_id=run_id,
                details=dict(max_concurrency=max_concurrency, max_attempts=2,
                             providers=sum(len(c[1]['generators']) + ('grok' in consumers[k]) for k, c in contexts.items())))
        active, continuations, supplements = {}, deque(), deque()
        with ThreadPoolExecutor(max_workers=max_concurrency) as pool:
            try:
                while active or (jobs or continuations or supplements) and not cancelled.is_set():
                    while (jobs or continuations or supplements) and len(active)<max_concurrency and not cancelled.is_set():
                        # Complete ready pairs promptly. With multiple slots,
                        # keep an upstream producer moving as well: draining
                        # every follow-up before the last Codex would lengthen the tail.
                        keep_producer_moving = (max_concurrency > 1 and jobs
                            and jobs[0][1] == 'codex'
                            and not any(g == 'codex' for _, g in active.values()))
                        queue = jobs if keep_producer_moving or not continuations else continuations
                        # Give ready base seats priority over supplementary reports.
                        if not queue:
                            queue = supplements
                        entry, generator, request, raw, run = queue.popleft()
                        if generator == 'synthesis':
                            task_id = entry['task_id']
                            future = pool.submit(run_synthesis, dict(entry), request, raw, run, methods, clis,
                                                 timeout, cancelled, event_log, run_id, outcomes[task_id],
                                                 bindings[task_id], state_root)
                        else:
                            future = pool.submit(run_provider_entry, entry, generator, request, raw, run,
                                                 methods, clis, timeout, cancelled, event_log, run_id,
                                                 grok_quota=grok_quota, supplement=generator == thirds[entry['task_id']])
                        active[future] = (entry, generator)
                    if not active:
                        break
                    finished, _ = wait(active, timeout=.25, return_when=FIRST_COMPLETED)
                    for future in finished:
                        entry, generator = active.pop(future)
                        task_id = entry['task_id']
                        third = thirds[task_id]
                        if generator == 'synthesis':
                            try:
                                entry.update(future.result())
                            except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
                                if isinstance(exc, RuntimeError):
                                    cancelled.set()
                                if cancelled.is_set():
                                    errors[task_id] = str(exc)
                                    continue
                                entry.update(status='failed', error=f'synthesis failed: {exc}')
                                journal(event_log, 'stock_failed', run_id=run_id, task_id=task_id,
                                        details={'reason':entry['error']})
                            else:
                                journal(event_log, 'stock_sealed', run_id=run_id, task_id=task_id,
                                        batch_id=entry['batch_id'], status='completed',
                                        details=dict(seal=entry['sealed'], review_mode=entry['review_mode']))
                            persist_entry(entry)
                            continue
                        try:
                            outcomes[task_id][generator] = future.result()
                        except (ValueError, OSError, RuntimeError) as exc:
                            if isinstance(exc, RuntimeError):
                                # Cancellation or an old group still occupies a slot:
                                # stop admission rather than release it into new work.
                                cancelled.set()
                            if generator != third or isinstance(exc, RuntimeError):
                                errors[task_id] = str(exc)
                            else:
                                entry[third + '_supplement'] = dict(status='failed', reason=str(exc))
                            outcomes[task_id][generator] = None
                        _, request, raw, run = contexts[task_id]
                        results = outcomes[task_id]
                        chain = consumers[task_id]
                        binding = bindings.get(task_id)
                        try:
                            if task_id in errors:
                                continue
                            if generator == 'codex' and chain and not cancelled.is_set():
                                continuations.append((entry, chain[0], request, raw, run))
                            if (binding and generator == 'grok' and results['grok'][1].get('failure_kind') in (
                                    research_grok_draft.QUOTA_EXHAUSTED, research_grok_draft.ATTEMPTS_EXHAUSTED)):
                                # Keep the failed attempt for restart without binding
                                # an interrupted substitution or sealing a partial pair.
                                if cancelled.is_set():
                                    continue
                                status, receipt = results['grok']
                                source = grok_quota.source
                                if status == 'failed':
                                    source = grok_quota.evidence((methods/receipt['manifest']).parent, methods)
                                proof = dict(task_id=task_id, execution_plan_sha256=binding['execution_plan_sha256'],
                                             source=source)
                                if receipt['failure_kind'] == research_grok_draft.ATTEMPTS_EXHAUSTED:
                                    proof.update(kind=receipt['failure_kind'], first=grok_quota.evidence(
                                        run/'execution'/task_id/'grok', methods))
                                seals = research_grok_review.seals
                                research_grok_review.record(seals.fallback_path(run, task_id), proof)
                                bindings[task_id] = seals.ordered_binding(run, request, raw, task_id, methods)
                                entry['grok_fallback'] = dict(status=status, **receipt)
                                journal(event_log, 'grok_fallback', run_id=run_id, task_id=task_id,
                                        batch_id=entry['batch_id'], details=entry['grok_fallback'])
                                consumers[task_id], thirds[task_id] = ('dsh',), None
                                continuations.append((entry, 'dsh', request, raw, run))
                                continue
                            if generator == third:
                                key = third + '_supplement'
                                if results[third] is not None:
                                    status, receipt = results[third]
                                    entry[key] = dict(status=status, **receipt)
                                if entry[key]['status'] in ('failed', 'skipped_quota_exhausted'):
                                    supplement_failures.append(dict(task_id=task_id, **entry[key]))
                            base = ('codex', chain[0]) if chain else request['generators']
                            if task_id not in sealed and all(g in results for g in base):
                                if task_id in syntheses:
                                    supplements.append((entry, 'synthesis', request, raw, run))
                                    continue
                                # Publish the pair before any conditional review.
                                seal_entry(entry, state_root, request, results, event_log, run_id, binding)
                                missing = [g for g in base if results[g][0] != 'completed']
                                if entry['status'] == 'completed' and missing:
                                    issue = dict(task_id=task_id, missing=missing,
                                        reasons=[_strict_json((methods/results[g][1]['manifest']).read_bytes(),
                                            'failed provider')['results'][0]['reason'] for g in missing])
                                    partial_successes.append(issue)
                                    journal(event_log, 'partial_success', run_id=run_id, task_id=task_id,
                                            batch_id=entry['batch_id'], status='partial_success', details=issue)
                                sealed[task_id] = entry['status']
                                if third:
                                    key = third + '_supplement'
                                    route_path = research_grok_review.route_file(run, task_id, third)
                                    try:
                                        route = research_grok_review.live_route(
                                            Path(entry['sealed']), run, request, task_id, methods)
                                        research_grok_review.record(route_path, route)
                                        entry[third + '_route'] = str(route_path)
                                        if route['status'] == 'triggered':
                                            supplements.append((entry, third, request, raw, run))
                                        else:
                                            entry[key] = dict(status=route['status'])
                                            results[third] = None
                                    except (OSError, ValueError) as exc:
                                        entry[key] = dict(status='failed', reason=str(exc))
                                        supplement_failures.append(dict(task_id=task_id, **entry[key]))
                                        results[third] = None
                                entry['status'] = 'running'
                            if task_id in sealed and (not third or third in results):
                                entry['status'] = sealed[task_id]
                                persist_entry(entry)
                        except (ValueError, OSError, RuntimeError) as exc:
                            cancelled.set()
                            errors[task_id] = str(exc)
            except BaseException:
                cancelled.set()
                raise
        for task_id, (entry, request, raw, run) in contexts.items():
            if task_id in errors or entry['status'] == 'running':
                persist_entry(entry, errors.get(task_id, 'scheduler cancelled; unlaunched provider remains pending'))
        deferred, _ = _refresh(state, eligible, exchange, methods, state_root, datetime.now(ZONE), apply=True)
        supplement_failures.extend(review_recovered_pairs(state, state_root, methods, clis, timeout, cancelled,
                                                          held, event_log, run_id, grok_quota))
        for run in {run for _, _, _, run in contexts.values()}:
            try:
                if __package__:
                    from . import research_token_usage
                else:
                    import research_token_usage
                audit = methods/'output/audits/investment'/run.parent.name/'token-usage'/(run.name+'.json')
                atomic_json(audit, research_token_usage.summarize(run))
            except Exception as exc:
                # Metering failures must not change the stock's acceptance or consume a new slot.
                journal(event_log, 'usage_unavailable', run_id=run_id, batch_id=run.name,
                        details={'error':type(exc).__name__})
        journal(event_log,'finished',run_id=run_id,details=dict(deferred=deferred, failures=failures,
                                                               supplement_failures=supplement_failures,
                                                               partial_successes=partial_successes))
        return dict(mode='run', used=len(state['days'].get(now.date().isoformat(), {})),
                    deferred=deferred, rejected=rejected, failures=failures, supplement_failures=supplement_failures,
                    partial_successes=partial_successes,
                    manual_held=manual_held, cooldown_skipped=cooldown_skipped)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('plan', 'run', 'refresh'))
    parser.add_argument('--apply-refresh', action='store_true', help='Rebuild only the refresh list and its audit')
    parser.add_argument('--exchange', type=Path, default=ROOT.parent / 'ai_investment/investment_rawdata/data_packs/research_exchange')
    parser.add_argument('--state-root', type=Path)
    parser.add_argument('--codex-cli', default=None)
    parser.add_argument('--claude-cli', default=None)
    parser.add_argument('--dsh-cli', default=None)
    parser.add_argument('--grok-cli', default=None)
    parser.add_argument('--runtime-config', type=Path,
                        help='Explicit nonsecret runtime profile configuration for newly prepared batches')
    parser.add_argument('--timeout-seconds', type=float, default=3600)
    parser.add_argument('--max-concurrency',type=int,choices=range(1,MAX_CONCURRENCY+1),default=MAX_CONCURRENCY,
                        help='Maximum live research CLI processes across all generators (default: %(default)s)')
    parser.add_argument('--scheduled',action='store_true',help='Consume the daily check even when no input exists; no later admission today')
    args = parser.parse_args(argv)
    if args.mode == 'refresh':
        if args.scheduled:
            parser.error('refresh cannot consume a daily check')
        try:
            view = refresh_view(args.exchange, ROOT, args.state_root or ROOT/'output/research_queue',
                                datetime.now(ZONE), apply=args.apply_refresh)
        except (OSError, ValueError, RuntimeError) as exc:
            parser.error(str(exc))
        print(json.dumps(view, ensure_ascii=False, indent=2))
        return 0
    if args.apply_refresh:
        parser.error('--apply-refresh requires refresh')
    if args.timeout_seconds <= 0:
        parser.error('timeout must be positive')
    clis = {producer: cli for producer, cli in (('codex', args.codex_cli), ('claude', args.claude_cli), ('dsh', args.dsh_cli), ('grok', args.grok_cli))
            if cli is not None}
    try:
        result = tick(args.exchange, state_root=args.state_root, execute=args.mode=='run',
                      clis=clis, timeout=args.timeout_seconds,
                      once_daily=args.scheduled,
                      max_concurrency=args.max_concurrency,
                      runtime_config=args.runtime_config,
                      event_log=ROOT.parent/'ai_investment/logs/research_loop/events.jsonl' if args.mode=='run' else None)
    except BlockingIOError:
        result = dict(mode=args.mode, status='already_running')
    except (ValueError,OSError,RuntimeError) as exc:
        journal(ROOT.parent/'ai_investment/logs/research_loop/events.jsonl','check_failed',details={'reason':str(exc)})
        result=dict(mode=args.mode,failures=[{'reason':str(exc)}],rejected=[])
    print(json.dumps(result, ensure_ascii=False))
    return 2 if result.get('failures') or result.get('rejected') or result.get('supplement_failures') else 0


if __name__ == '__main__':
    raise SystemExit(main())
