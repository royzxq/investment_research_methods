"""Read-only per-stage CLI metering. Never infer cost, missing counts or business outcomes."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ('uncached_input', 'cache_read', 'cache_write', 'output')
SCHEMA = 'research-stage-tokens/v1'


def _read(path):
    if path.is_symlink():
        raise ValueError('linked telemetry')
    return json.loads(path.read_bytes())


def _counts(values):
    if not all(type(x) is int and x >= 0 for x in values):
        raise ValueError('invalid token count')
    return dict(zip(FIELDS, values))


def _native(path, grok):
    # Grok's terminal result already sums assistant messages, including compaction.
    # Codex reports input inclusive of cached input. Reasoning is part of output.
    if path.is_symlink() or not path.is_file():
        raise ValueError('missing events')
    counts = None
    with path.open('rb') as stream:
        for line in stream:
            event = json.loads(line)
            if event.get('type') not in (('result',) if grok else ('turn.completed', 'turn.failed')):
                continue
            if counts is not None:
                raise ValueError('ambiguous terminal usage')
            u = event['usage']
            if grok:
                counts = _counts([u['input_tokens'], u['cache_read_input_tokens'],
                                  u['cache_creation_input_tokens'], u['output_tokens']])
            else:
                cached = u['cached_input_tokens']
                counts = _counts([u['input_tokens'], cached, u.get('cache_write_input_tokens', 0), u['output_tokens']])
                if cached > counts['uncached_input']:
                    raise ValueError('invalid cache hit')
                counts['uncached_input'] -= cached
    if counts is None:
        raise ValueError('no terminal usage')
    return counts


def _dsh_sessions(folder):
    # Use the existing session parser's replacement / retry accounting, not stream deltas.
    path = folder/'runner/dsh-metrics.json'
    if path.is_symlink() or not path.is_file():
        raise ValueError('missing DSH metrics')
    raw = path.read_bytes()
    process = _read(folder/'process.json')
    if hashlib.sha256(raw).hexdigest() != process['dsh_metrics']['sha256']:
        raise ValueError('DSH metrics changed')
    data = json.loads(raw)
    sessions = []
    if data['issues'] or not data['sessions']:
        raise ValueError('unverified sessions')
    for s in data['sessions']:
        if not s['usage_samples'] or s['assistant_records_without_usage'] or s['invalid_records']:
            raise ValueError('missing DSH usage')
        values = []
        for key in ('inputTokens','cacheReadTokens','cacheWriteTokens','outputTokens'):
            metric = s['tokens'][key]
            if metric['missing_samples'] or metric['known_samples'] != s['usage_samples']:
                raise ValueError('incomplete DSH counters')
            values.append(metric['known_sum'])
        sessions.append((s, _counts(values)))
    return process, sessions


def _dsh(folder):
    process, sessions = _dsh_sessions(folder)
    total = Counter()
    for _, counts in sessions:
        total.update(counts)
    if folder.name == 'continuation':
        # Session persistence includes the entire previous turn. A missing or
        # mismatched baseline must never be charged again as a new call.
        prior = folder.parent/'process.json'
        session = process.get('resume_session_id')
        if (not session or prior.is_symlink()
                or hashlib.sha256(prior.read_bytes()).hexdigest() != process.get('original_process_sha256')):
            raise ValueError('unbound DSH continuation')
        def indexed(rows):
            ids = {s['session_id']: counts for s, counts in rows}
            if (len(ids) != len(rows) or not all(ids)
                    or [s['session_id'] for s,_ in rows if s.get('role') == 'main'] != [session]):
                raise ValueError('unmatched DSH sessions')
            return ids
        current = indexed(sessions)
        for key, previous in indexed(_dsh_sessions(folder.parent)[1]).items():
            if key not in current or any(current[key][k] < previous[k] for k in FIELDS):
                raise ValueError('missing or decreasing DSH session counters')
            total.subtract(previous)
        return _counts([total[k] for k in FIELDS])
    return dict(total)


def totals(rows):
    known = {k: sum(r['counts'][k] for r in rows if r['counts'] is not None) for k in FIELDS}
    known['input_including_cache'] = known['uncached_input'] + known['cache_read'] + known['cache_write']
    known['uncached_plus_output'] = known['uncached_input'] + known['output']
    missing = sum(r['counts'] is None for r in rows)
    return dict(attempts=len(rows), missing=missing, known=known,
                total=None if missing or not rows else known)


def _process(folder):
    try:
        value = _read(folder/'process.json')
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError):
        return {}


def _attempted(folder, process):
    # The runner opens the stream before Popen and can write DSH metrics even
    # on a preflight failure. Conversely an archived stream may be gone.
    if (process.get('status') == 'failed' and 'pid' in process
            and process['pid'] is None and not process.get('launched_at')):
        return False
    return (process.get('pid') is not None or bool(process.get('launched_at'))
            or process.get('status') == 'completed'
            or any((folder/name).is_file() for name in
                   ('events.jsonl', 'runner/dsh-metrics.json', 'accepted.json', 'completion.json',
                    'submitted.json', 't1-review.json', 'runner/t1-review.json')))


def stock(task):
    rows = []
    def record(stage, provider, folder, source, attempt=1):
        try:
            counts = _dsh(folder) if provider == 'dsh' else _native(folder/source, provider == 'grok')
        except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError):
            counts = None
        rows.append(dict(stage=stage, provider=provider, attempt=attempt, counts=counts,
                         source=(folder/source).relative_to(task).as_posix()))

    def t1(stage, folder, attempt):
        path = folder/'t1-events.jsonl'
        if not path.exists():
            try:
                if _read(folder/'t1-review.json')['status'] == 'no_quote':
                    return
            except FileNotFoundError:
                return
            except (OSError, ValueError, KeyError, TypeError):
                pass
        record(stage + '_t1', 'codex', folder, path.name, attempt)

    for producer in ('codex', 'grok', 'dsh'):
        first = task/producer
        if any((first/'runner/sol-facts'/name).is_file() for name in ('events.jsonl', 'answer.json')):
            record('filing_extraction', 'codex', first, 'runner/sol-facts/events.jsonl')
        attempts = [first, first/'retry-1']
        if producer == 'dsh':
            attempts.append(first/'retry-1/continuation')
        if producer == 'grok':
            attempts.append(first/'recovery')
        for num, folder in enumerate(attempts, 1):
            process = _process(folder)
            if not _attempted(folder, process):
                continue
            stage = {'codex':'primary', 'grok':'independent', 'dsh':'supplement'}[producer]
            if folder.name == 'recovery':
                stage = 'correction'
            if producer == 'dsh' and (process.get('quota_fallback') or (task/'quota-fallback.json').exists()):
                stage = 'replacement'
            record(stage, producer, folder, 'runner/dsh-metrics.json' if producer == 'dsh' else 'events.jsonl', num)
            if process:
                rows[-1].update(status=process.get('status'), delivery=process.get('brief_mode','full'))
                if folder.name == 'continuation':
                    rows[-1]['delivery'] = 'continuation'
                for key in ('brief_outcome', 'brief_resolution', 'dsh_triage'):
                    if key in process:
                        rows[-1][key] = process[key]
            t1(stage, folder/'runner', num)
    panel = task/'synthesis'
    attempts = {int(m[1]) for log in panel.glob('triage-*-events.jsonl')
                if (m := re.fullmatch(r'triage-([1-9][0-9]{0,3})-events\.jsonl', log.name))}
    if attempts or (panel/'triage.json').is_file():
        for num in range(1, max(attempts, default=1) + 1):
            record('triage', 'codex', panel, f'triage-{num}-events.jsonl', num)
        # Associate the final classification only with the accepted triage attempt.
        try:
            review = _read(panel/'triage.json')['review']
            if isinstance(review, dict) and 'kind' in review:
                rows[-1]['dsh_triage'] = review['kind']
        except (OSError, ValueError, KeyError, TypeError):
            pass
    for folder in sorted((panel/'decision').glob('attempt-[12]')):
        if not _attempted(folder, _process(folder)):
            continue
        num = int(folder.name[-1])
        record('final', 'codex', folder, 'events.jsonl', num)
        t1('final', folder, num)
    grouped = defaultdict(list)
    for row in rows:
        grouped[row['stage']].append(row)
    return dict(task_id=task.name, stages=rows, by_stage={k:totals(v) for k,v in grouped.items()}, **totals(rows))


def summarize(run):
    stocks = []
    stages = defaultdict(list)
    for path in sorted((run/'execution').iterdir()):
        if path.is_symlink() or not re.fullmatch(r'(?:(?:SH|SZ)-\d{6}|HK-\d{5})', path.name):
            continue
        data = stock(path)
        if data['stages']:
            stocks.append(data)
            for row in data['stages']:
                stages[row['stage']].append(row)
    return dict(schema_version=SCHEMA, batch_id=run.name, valuation_date=run.parent.name, stocks=stocks,
                by_stage={k: totals(v) for k,v in stages.items()}, **totals([r for v in stages.values() for r in v]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--date', required=True, help='Shanghai valuation date YYYY-MM-DD')
    p.add_argument('--batch')
    p.add_argument('--json', action='store_true')
    args = p.parse_args()
    if not re.fullmatch(r'\d{4}-\d\d-\d\d',args.date):
        p.error('expected YYYY-MM-DD')
    runs = sorted((ROOT/'output/runs/investment'/args.date).glob('*/execution'))
    reports = [summarize(d.parent) for d in runs if not args.batch or d.parent.name == args.batch]
    if not reports:
        p.error('no research execution for this date/batch')
    if args.json:
        print(json.dumps(reports, ensure_ascii=False, indent=2))
        return
    for data in reports:
        print(data['valuation_date'], data['batch_id'], '股票数', len(data['stocks']))
        print('阶段  已知未缓存输入  已知缓存读取  已知缓存写入  已知输出  未计量次数')
        for key, row in [*data['by_stage'].items(), ('合计', data)]:
            print(key, *(row['known'][k] for k in FIELDS), row['missing'])
        print('已知未缓存输入及输出',data['known']['uncached_plus_output'],'完整合计',
              data['total']['uncached_plus_output'] if data['total'] else '未知')


if __name__ == '__main__':
    main()
