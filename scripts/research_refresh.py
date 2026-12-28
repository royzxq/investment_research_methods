"""Project the methods queue onto refresh demand, without relaxing the writeback fence."""
from __future__ import annotations

import csv
import json
from datetime import date
from functools import cache
from hashlib import sha256
from pathlib import Path

if __package__:
    from . import research_position_exits
    from .research_exchange import SHA256, _strict_json, _timestamp, _validate_request
else:
    import research_position_exits
    from research_exchange import SHA256, _strict_json, _timestamp, _validate_request


BAD_PROOF = (OSError, ValueError, TypeError, KeyError, AttributeError, csv.Error, RuntimeError)


def _read(path, digest=None):
    raw = path.read_bytes()
    if digest is not None and sha256(raw).hexdigest() != digest:
        raise ValueError('changed evidence')
    return _strict_json(raw, path.name)


def _original_task(entry, exchange):
    path = Path(entry['request']).resolve()
    if not path.is_relative_to(exchange):
        raise ValueError('request outside exchange')
    if not entry['request_sha256']:
        raise ValueError('missing request binding')
    request = _read(path, entry['request_sha256'])
    if any(request[k] != entry[k] for k in ('batch_id', 'valuation_date', 'created_at')):
        raise ValueError('request identity mismatch')
    task, = [t for t in request['tasks'] if t['task_id'] == entry['task_id']]
    if task['data_pack_meta']['research_trigger']['event_key'] != entry['event_key']:
        raise ValueError('signal changed')
    return task


def _publication(entry, ai, methods, exchange, now):
    """Bind a committed AI receipt to its preview, methods seal and original request.

    This includes manual replacements under methods/output, but never a preview
    alone, an older round, or another listing of the same company.
    """
    task = entry['task_id']
    output = (methods/'output').resolve()
    root = ai/'investment_results/research_writeback'
    for folder in sorted(root.glob(f'*-{task}*')):
        try:
            done = _read(folder/'completion.json')
            if (done['status'] != 'completed' or done['csv_status'] != 'committed'
                    or Path(done['csv_path']).resolve() != ai/'investment_prediction.csv'):
                continue
            preview = _read(folder/'preview.json')
            day = date.fromisoformat(preview['valuation_date'])
            if (preview['task_id'] != task or preview['status'] != 'ready'
                    or preview['control_only'] is not False
                    or not date.fromisoformat(entry['valuation_date']) <= day <= now.date()):
                continue
            path = Path(preview['sealed']).resolve()
            if (not path.is_relative_to(output) or path.stem != folder.name
                    or not done['seal_sha256'] or preview['seal_sha256'] != done['seal_sha256']):
                continue
            seal = _read(path, done['seal_sha256'])
            source = Path(seal['request']).resolve()
            if not (source.is_relative_to(exchange) or source.is_relative_to(output)):
                continue
            if not seal['request_sha256']:
                continue
            request = _read(source, seal['request_sha256'])
            if (seal['task_id'] != task or seal['batch_id'] != request['batch_id']
                    or request['valuation_date'] != preview['valuation_date']
                    or not any(t['task_id'] == task for t in request['tasks'])):
                continue
            stamp = _timestamp(request['created_at'], 'publication request')
            same = (seal['batch_id'] == entry['batch_id']
                    and seal['request_sha256'] == entry['request_sha256'])
            later = (day > date.fromisoformat(entry['valuation_date'])
                     and stamp > _timestamp(entry['created_at'], 'original request'))
            if stamp <= now and (same or later):
                return ('same_publication' if same else 'newer_publication'), folder.name
        except BAD_PROOF:
            continue
    return None


def _reuse(entry, original, ai, now):
    market, code = entry['task_id'].split('-')
    row, = [r for r in _read(ai/'candidate_review_snapshots.json')
            if r['stock_code'] == code and r['market'] == ('HK' if market == 'HK' else 'A')]
    reviewed = date.fromisoformat(row['last_review_date'])
    created = _timestamp(entry['created_at'], 'request time').astimezone(now.tzinfo).date()
    if not max(created, date.fromisoformat(entry['valuation_date'])) < reviewed <= now.date():
        return None
    # A later decision about the same ticker can concern another published
    # baseline. Only reuse a decision bound to this request's own evidence.
    trigger = original['data_pack_meta']['research_trigger']
    controls = trigger['evidence']['candidate_review']['holding_controls']
    ref = controls['evidence_ref']['sha256']
    if not SHA256.fullmatch(ref) or row['research_controls']['evidence_ref']['sha256'] != ref:
        return None
    opinion = _strict_json(row['ai_response'].encode(), 'candidate review')
    follow = opinion['research_followup']
    if (opinion['needs_reanalysis'] is False and follow['route'] == 'reuse'
            and follow['stock_code'] == code and follow['valuation_date'] == row['prediction_update_time']
            and date.fromisoformat(follow['valuation_date']) <= reviewed):
        return reviewed.isoformat()
    return None


def _paused(entry, ai, today):
    code = entry['task_id'].split('-')[1]
    with (ai/'paused_stocks.csv').open(encoding='utf-8-sig', newline='') as stream:
        matches = [row for row in csv.DictReader(stream, skipinitialspace=True) if row['code'] == code]
    if len(matches) == 1 and date.fromisoformat(matches[0]['paused_date']) <= today:
        return matches[0]['paused_date']
    return None


def _failed(entry):
    # A failed preflight returns its slot and goes back to pending for retry.
    return entry['status'] == 'failed' or 'error' in entry


def _exit_evidence(entry, task, exchange, now, proof):
    """Bind an exit to this exact pre-sale alert, including a stale cache repack."""
    if not proof or task['sources'] != ['sell_agent']:
        return None
    venue, code = entry['task_id'].split('-')
    if task['code'] != f'{code}.{venue}':
        return None
    trigger = task['data_pack_meta']['research_trigger']
    facts = trigger['evidence']
    if (set(facts) != {'sell_agent'} or not isinstance(facts['sell_agent'], dict)
            or not facts['sell_agent'] or facts['sell_agent'].get('ai_call_failed_at')):
        return None
    identity = dict(market='HK' if venue == 'HK' else 'A', code=code, sources=task['sources'], evidence=facts)
    raw = json.dumps(identity, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()
    if sha256(raw).hexdigest() != entry['event_key']:
        return None
    closed = date.fromisoformat(proof['closed_on'])
    if closed > now.date() or (closed == now.date() and now.hour < 9):
        return None

    # Trades are date-only. A same-day request is unambiguously earlier only
    # before the trading session. Never use first_seen alone: it spans events.
    def predates_exit(request):
        created = _timestamp(request['created_at'], 'request time').astimezone(now.tzinfo)
        return (created.date() == date.fromisoformat(request['valuation_date'])
                and (created.date() < closed or created.date() == closed and created.hour < 9))

    # Holding confirmations live outside the event hash. A later confirmed
    # position takes precedence even if the cached sell alert is identical.
    original = predates_exit(entry)
    holding = task['data_pack_meta'].get('holding_proof')
    if holding is not None:
        held = date.fromisoformat(holding['held_as_of'])
        if (holding['code'] != task['code'] or held > date.fromisoformat(entry['valuation_date'])
                or (not original and held >= closed)):
            return None
    if original:
        return proof
    first = _timestamp(entry['first_seen'], 'first seen').astimezone(now.tzinfo)
    if first.date() > closed:
        return None
    for path in (exchange/'requests').glob('*/request.json'):
        try:
            if not path.resolve().is_relative_to(exchange):
                continue
            raw = path.read_bytes()
            request = _strict_json(raw, path.name)
            if request['batch_id'] != path.parent.name or not predates_exit(request):
                continue
            if date.fromisoformat(request['valuation_date']) < first.date():
                continue
            for earlier in request['tasks']:
                if (earlier['task_id'] == entry['task_id'] and earlier['code'] == task['code']
                        and earlier['sources'] == task['sources']
                        and earlier['data_pack_meta']['research_trigger'] == trigger):
                    # Unlike the queued request this file has no trusted digest.
                    # Validate the original batch and its packs before using it.
                    _validate_request(request, path.parent)
                    return dict(proof, original_request_sha256=sha256(raw).hexdigest())
        except BAD_PROOF:
            continue
    return None


def _history(entry, exchange, methods, now, exits):
    # The producer owns these local files. Never infer the AI root for a
    # different exchange layout (e.g. a manual or test exchange).
    if exchange.parts[-3:] != ('investment_rawdata', 'data_packs', 'research_exchange'):
        return None
    ai = exchange.parents[2]
    original = _original_task(entry, exchange)
    sources = set(original['sources'])
    receipt = _publication(entry, ai, methods, exchange, now)
    if receipt:
        return ('retired', *receipt)
    if not _failed(entry) and sources == {'sell_agent'}:
        proof = _exit_evidence(entry, original, exchange, now, exits(ai).get(entry['task_id']))
        if proof:
            return 'retired', 'position_closed', proof
        return None
    # A pause or a later candidate review must not suppress a failure,
    # independent holding trigger, explicit candidate or earnings recovery.
    if (_failed(entry) or not sources
            or not sources <= {'candidate_review', 'monitor_stale'}):
        return None
    if sources == {'candidate_review'}:
        try:
            reviewed = _reuse(entry, original, ai, now)
            if reviewed:
                return 'retired', 'review_reuse', reviewed
        except BAD_PROOF:
            pass
    paused = _paused(entry, ai, now.date())
    if paused:
        return 'paused', 'monitor_paused', paused
    return None


def project(entries, exchange, methods, now, cooldown):
    """Keep unproven items. Recheck evidence each time, including removal of a pause."""
    entries = list(entries)

    @cache
    def exits(ai):
        tasks = [e['task_id'] for e in entries if e['status'] == 'pending'
                 and e['valuation_date'] < now.date().isoformat() and not _failed(e)]
        return research_position_exits.read_exits(ai, now, tasks)

    pending, items = [], []
    exchange = Path(exchange).resolve()
    for entry in entries:
        if entry['status'] not in {'pending', 'failed'}:
            continue
        row = {k: entry[k] for k in ('task_id', 'batch_id', 'event_key', 'valuation_date', 'status')}
        old = entry['valuation_date'] < now.date().isoformat()
        if old:
            try:
                result = _history(entry, exchange, methods, now, exits)
            except BAD_PROOF:
                result = None
            if result:
                row['category'], row['reason'], row['evidence'] = result
                items.append(row)
                continue
        pending.append(entry)
        admission = entry.get('admission') or {}
        until = cooldown(entry) if entry['status'] == 'pending' else None
        if until:
            row['next_eligible_at'] = until
        if _failed(entry):
            row['category'] = 'failed'
        elif admission.get('date') == now.date().isoformat():
            row['category'] = 'admission_wait'
            row['decisions'] = [d.get('disposition') for d in admission.get('decisions', [])]
        elif until:
            row['category'] = 'cooldown'
        else:
            row['category'] = 'stale_input' if old else 'pending'
        items.append(row)
    return pending, dict(schema_version='research-refresh/v1', as_of=now.isoformat(), items=items)
