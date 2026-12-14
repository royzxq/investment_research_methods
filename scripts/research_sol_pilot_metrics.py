"""Read the one-batch pilot's immutable CLI events and independently reviewed evidence."""
from __future__ import annotations

import argparse
import hashlib
import json
import shlex
from datetime import datetime
from pathlib import Path
from statistics import mean
from urllib.parse import urldefrag

try:
    from .research_sol_pilot import ROOT, STATE, read
    from .research_scheduler import atomic_json
    from .research_runner import retryable_failure
except ImportError:
    from research_sol_pilot import ROOT, STATE, read
    from research_scheduler import atomic_json
    from research_runner import retryable_failure

AUDIT = Path('output/audits/investment/sol-facts-pilot-v1')


def uncached(path):
    """Each measured CLI is a fresh, single-prompt exec. Accept one metered terminal turn."""
    started = False
    usage = None
    try:
        with path.open() as stream:
            for line in stream:
                event = json.loads(line)
                if event['type'] == 'turn.started':
                    if started:
                        return None
                    started = True
                elif event['type'] in ('turn.completed', 'turn.failed'):
                    if not started or usage is not None:
                        return None
                    u = event['usage']
                    tokens, cached = u['input_tokens'], u['cached_input_tokens']
                    if type(tokens) is not int or type(cached) is not int or not 0 <= cached <= tokens:
                        return None
                    usage = tokens - cached
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return usage


def known_sum(values):
    return None if None in values else sum(values)


def native_rechecks(folders, facts):
    visits = {}
    try:
        for folder in folders:
            with (folder/'agent/sol-page-visits.jsonl').open() as stream:
                for line in stream:
                    row = json.loads(line)
                    visit, source, ids = row['visit_id'], row['source'], row['fact_ids']
                    if (not isinstance(visit, str) or not visit or not isinstance(ids, list) or not ids
                            or any(facts[i]['source'] != source for i in ids)):
                        return None
                    if visits.setdefault(visit, row) != row:
                        return None
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return len(visits)


def command_openings(command, aliases):
    """Recognize direct reads of the supplied originals. Custom shell lookups still need review."""
    try:
        args = shlex.split(command)
        if len(args) == 3 and Path(args[0]).name in ('sh', 'zsh', 'bash') and 'c' in args[1]:
            args = shlex.split(args[2])
    except ValueError:
        return False, set()
    if not args:
        return False, set()
    if len(args) > 2 and Path(args[1]).name == 'research_sol_pilot.py' and args[2] == 'recheck':
        return True, set()
    if Path(args[0]).name in ('cat', 'head', 'tail', 'sed', 'grep', 'rg', 'pdftotext', 'curl', 'wget'):
        originals = {aliases[arg] for arg in args[1:] if arg in aliases and arg != aliases[arg]}
        for arg in args[1:]:
            if arg.startswith(('https://', 'http://')) or Path(arg).suffix.lower() == '.pdf':
                original = urldefrag(arg).url
                originals.add(aliases.get(original, original))
        return False, originals
    return False, set()


def external_rechecks(folder, facts, sources):
    """Count evidenced openings, independently per attempt (CLI item IDs are attempt-local)."""
    try:
        rows = read(folder/'agent/sol-rechecks.json')
        if not isinstance(rows, list):
            return None
        aliases = {sid: sid for sid in sources}
        aliases.update({source[k]: sid for sid, source in sources.items()
                        for k in ('document_url', 'resolved_url') if source.get(k)})
        first = folder.parent if folder.name == 'retry-1' else folder
        docs = first/'runner/sol-facts/documents'
        for sid in sources:
            for ext in ('pdf', 'txt'):
                path = docs / f'{sid}.{ext}'
                for alias in (str(path), path.name, 'documents/' + path.name):
                    aliases[alias] = sid
        # Several fields from the same opening (or duplicate rows) have one key.
        declared = {}
        for row in rows:
            event, source, ids = row['event_id'], row['source'], row['fact_ids']
            purpose = row.get('purpose', 'recheck')
            if (not all(isinstance(x, str) and x.strip() for x in (event, source, row['reason'], row['finding']))
                    or purpose not in ('recheck', 'other') or not isinstance(ids, list)
                    or (purpose == 'recheck' and not ids) or any(i not in facts for i in ids)):
                return None
            source = urldefrag(source).url
            original = aliases.get(source, source)
            if declared.setdefault(event, {}).setdefault(original, purpose) != purpose:
                return None
        verified = set()
        helper_calls = set()
        with (folder/'events.jsonl').open() as stream:
            for line in stream:
                event = json.loads(line)
                if event['type'] != 'item.completed':
                    continue
                item = event['item']
                eid, kind = item['id'], item['type']
                reported = declared.get(eid, {})
                if kind == 'web_search':
                    action = item.get('action') or {}
                    if action.get('type') not in ('open_page', 'find_in_page', 'open', 'find'):
                        continue
                    url = urldefrag(action.get('url') or '').url
                    actual = aliases.get(url, url)
                    if action['type'] in ('open_page', 'open') and url in aliases and actual not in reported:
                        return None  # A known original was opened without recording its purpose.
                    if reported and (len(reported) != 1 or (url.startswith(('http://', 'https://')) and actual not in reported)):
                        return None
                elif kind == 'command_execution' and item.get('exit_code') == 0:
                    helper, opened = command_openings(item.get('command', ''), aliases)
                    if helper:
                        helper_calls.add(eid)
                    elif not (opened & sources.keys()) <= reported.keys() or not reported.keys() <= opened:
                        # Custom scripts and shell indirection require manual reconciliation.
                        return None
                elif kind != 'mcp_tool_call' or item.get('error') or item.get('status') != 'completed':
                    continue
                elif len(reported) > 1:
                    return None  # Multiple originals in one opaque tool call need independent reconciliation.
                verified.add(eid)
        if not declared.keys() <= verified:
            return None
        return sum(purpose == 'recheck' for eid, originals in declared.items()
                   if eid not in helper_calls for purpose in originals.values())
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def attempts(folder):
    return [p for p in (folder, folder/'retry-1') if (p/'launched.json').is_file()
            or (p/'queue-result.json').is_file() or (p/'process.json').is_file()]


def main_usage(folder, process, result):
    events = folder/'events.jsonl'
    # A durable reservation can fail before Popen. A lost running CLI log is unknown.
    if result.get('status') == 'failed' and (not events.is_file() or not events.stat().st_size) and (
            (process.get('status') == 'failed' and 'pid' in process and process['pid'] is None
             and not process.get('launched_at')) or
            (not process and not (folder/'launched.json').exists() and (folder/'queue-result.json').is_file())):
        return 0
    return uncached(events)


def t1_usage(folder, process, result, expected):
    events = folder/'runner/t1-events.jsonl'
    if events.is_file():
        return uncached(events)
    review = folder/'runner/t1-review.json'
    verdict = read(review) if review.is_file() else result.get('t1_review')
    if verdict is not None:
        return 0 if verdict.get('status') == 'no_quote' else None
    if process.get('sol_pilot_t1_requested'):
        return None
    if (not expected or (process.get('status') == 'failed' and process.get('sol_pilot_t1_requested') is False)
            or (result.get('status') == 'failed' and not (folder/'events.jsonl').exists()
                and not process.get('pid') and not process.get('launched_at')
                and (not (folder/'launched.json').exists() or process.get('status') == 'failed'))):
        return 0
    return None


def evidence_score(path, batch, task):
    if not path.is_file():
        return None
    audit = read(path)
    if (audit.get('batch_id'),audit.get('task_id')) != (batch,task):
        raise ValueError('counterevidence review belongs to a different run')
    rows = audit['items']
    if (audit.get('coverage') not in ('partial','reviewed') or not audit.get('sources_checked')
            or not isinstance(rows,list) or any(not all(row.get(k) for k in ('source','locator','quote','impact'))
            or row.get('sol') not in ('present','missing','out_of_scope','unassessed')
            or row.get('astra') not in ('present','missing','unassessed') for row in rows)):
        raise ValueError('counterevidence review missing evidence, coverage or verdict')
    sol = [r['sol'] for r in rows if r['sol'] in ('present', 'missing')]
    final = [r['astra'] for r in rows if r['astra'] in ('present', 'missing')]
    return dict(coverage=audit['coverage'], material_items=len(rows),
                sol_in_scope_assessed=len(sol),
                sol_in_scope_missed=sol.count('missing') if sol else None,
                outside_sol_corpus=sum(r['sol']=='out_of_scope' for r in rows),
                sol_unassessed=sum(r['sol']=='unassessed' for r in rows),
                final_assessed=len(final),
                final_missed=final.count('missing') if final else None,
                final_unassessed=sum(r['astra']=='unassessed' for r in rows))


def metrics(root, run, state, tid, group):
    first = run/'execution'/tid/'codex'
    base = first/'runner/sol-facts'
    sheet = read(base/'candidates.json') if (base/'candidates.json').is_file() else {}
    facts = {f['id']: f for f in sheet.get('facts', [])}
    expected_t1 = 't1_reviewer' in read(run/'framework-snapshot/execution-plan.json')['profiles']['codex']
    rows, t1, exposed, external = [], [], [], []
    folders = attempts(first)
    final_state = None
    for folder in folders:
        data = read(folder/'process.json') if (folder/'process.json').is_file() else {}
        marker = folder/'queue-result.json'
        result = {}
        if marker.is_file():
            record = read(marker)
            if (record['request_sha256'] != state['request_sha256'] or record['batch_id'] != state['batch_id']
                    or len(record['results']) != 1):
                raise ValueError('queue result batch binding mismatch')
            result = record['results'][0]
            if (result['generator'], result['task_id']) != ('codex', tid):
                raise ValueError('queue result task binding mismatch')
        final_state = result.get('status')
        rows.append(main_usage(folder, data, result))
        t1.append(t1_usage(folder, data, result, expected_t1))
        main_events = folder/'events.jsonl'
        launched = data.get('pid') or (main_events.is_file() and main_events.stat().st_size)
        if launched and data.get('sol_candidates_supplied'):
            exposed.append(folder)
            external.append(external_rechecks(folder, facts, sheet.get('sources', {})))
    if final_state == 'failed' and folders[-1] == first and retryable_failure(first):
        final_state = 'retry_pending'
    sol_events = base/'events.jsonl'
    sol_invoked = exposed or sheet or any((base/name).exists() for name in
                                          ('invocation.json', 'events.jsonl', 'stderr.log', 'answer.json'))
    sol = uncached(sol_events) if sol_invoked else 0
    main = known_sum(rows) if rows else None
    reviewer = known_sum(t1) if rows else None
    total = known_sum([main, reviewer, sol]) if final_state in ('completed', 'failed') else None
    used = bool(exposed)
    native = native_rechecks(exposed, facts) if used else None
    return dict(task_id=tid,group=group,strategy=state['strategy'][tid],status=final_state,
                sol_supplied=used,candidates=len(facts),attempts=len(rows),
                astra_logged_page_rechecks=native,
                astra_external_rechecks_reported=known_sum(external) if used else None,
                astra_rechecks=known_sum([native, *external]) if used else None,
                sol_uncached=sol,astra_main_uncached=main,astra_t1_uncached=reviewer,
                uncached_by_attempt=[dict(attempt=2 if folder.name == 'retry-1' else 1, astra_main=main_cost, astra_t1=t1_cost)
                                     for folder, main_cost, t1_cost in zip(folders, rows, t1)],
                measured_uncached_subtotal=sum(v for v in [sol, *rows, *t1] if v is not None),
                combined_uncached=total,
                counterevidence=evidence_score(root/AUDIT/(tid+'-counterevidence.json'),state['batch_id'],tid))


def historical_reference(root, run, tid, strategy, model):
    """Last comparable prior task, selected by date before looking at usage or findings."""
    for day in sorted(run.parent.parent.iterdir(), reverse=True):
        if day.name >= run.parent.name or not day.is_dir():
            continue
        comparable = []
        for previous in day.iterdir():
            first = previous/'execution'/tid/'codex'
            folders = attempts(first)
            if not folders:
                continue
            marker = folders[-1]/'process.json'
            if not marker.is_file():
                continue
            process = read(marker)
            if (process.get('status') != 'completed'
                    or process.get('execution_profile', {}).get('models', {}).get('main') != model
                    or process.get('sol_facts_pilot') == 'sol_astra'):
                continue
            old = read(previous/'request.json')
            task = next(t for t in old['tasks'] if t['task_id'] == tid)
            if (task['data_pack_meta'].get('research_route') or {}).get('strategy') == strategy:
                comparable.append((datetime.fromisoformat(process['completed_at']), previous, folders))
        if comparable:
            _, previous, folders = max(comparable)
            return dict(run=str(previous.relative_to(root)), astra_main_uncached=known_sum(
                [uncached(f/'events.jsonl') for f in folders]))
    return None


def collect(root):
    s = read(root/STATE)
    if s['status'] != 'assigned':
        return s
    run = root/s['run']
    if hashlib.sha256((run/'request.json').read_bytes()).hexdigest() != s['request_sha256']:
        raise ValueError('pilot batch no longer matches its original input')
    rows = [metrics(root,run,s,t,g) for t,g in s['groups'].items()]
    model = read(run/'framework-snapshot/execution-plan.json')['profiles']['codex']['models']['main']
    for row in rows:
        baseline = historical_reference(root,run,row['task_id'],row['strategy'],model)
        row['prior_same_company'] = baseline
        row['vs_prior_excluding_t1_pct'] = None
        core = known_sum([row['sol_uncached'], row['astra_main_uncached']])
        if row['status'] == 'completed' and core is not None and baseline and baseline['astra_main_uncached']:
            row['vs_prior_excluding_t1_pct'] = round(100*(core/baseline['astra_main_uncached']-1),2)
    means = {}
    for g in ('sol_astra','astra'):
        values = [r['combined_uncached'] for r in rows if r['group']==g]
        means[g] = mean(values) if values and None not in values else None
    change = None
    received = sum(r['sol_supplied'] for r in rows if r['group'] == 'sol_astra')
    if (received and all(r['status'] == 'completed' for r in rows)
            and means['sol_astra'] is not None and means['astra']):
        change = round(100*(means['sol_astra']/means['astra']-1),2)
    return dict(**s,companies=rows,mean_uncached_per_company=means,sol_companies_receiving_facts=received,change_pct=change)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',action='store_true')
    args = p.parse_args()
    result = collect(ROOT)
    if args.save:
        out = ROOT/AUDIT
        out.mkdir(parents=True,exist_ok=True)
        atomic_json(out/'metrics.json',result)
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
