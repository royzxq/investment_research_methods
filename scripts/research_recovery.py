"""Explicit, finite recovery of failed seats; immutable supplements for normal consumption."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import fcntl
import hashlib
from pathlib import Path
import re
import uuid

try:
    from . import research_runner as runner
    from .research_base_seal import BASE_KEYS, ORDERED_KEYS, ORDERED_SEAL, correction_allows_dsh, load_original_base
    from .research_exchange import (_strict_json, _contained_path, load_request,
                                    load_results, seal_schema, _timestamp)
except ImportError:
    import research_runner as runner
    from research_base_seal import BASE_KEYS, ORDERED_KEYS, ORDERED_SEAL, correction_allows_dsh, load_original_base
    from research_exchange import (_strict_json, _contained_path, load_request,
                                   load_results, seal_schema, _timestamp)

ROOT = Path(__file__).resolve().parents[1]


SEAL_SCHEMA = 'research-sealed-recovery/v1'
INTENT_SCHEMA = 'research-seat-recovery/v1'
PUBLICATION_SCHEMA = 'research-publication-restore/v1'
EXTRA_KEYS = {'base_seal', 'recovery_seal', 'recovery_intent', 'recovered_generators'}
INTENT_KEYS = {'schema_version', 'recovery_id', 'created_at', 'authorized_at',
               'authorization', 'generator', 'max_attempts', 'timeout_seconds',
               'request', 'parents', 'parent_snapshot'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return _strict_json(Path(path).read_bytes(), str(path))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def descriptor(path, root):
    path, root = Path(path).resolve(strict=True), Path(root).resolve(strict=True)
    require(path.is_relative_to(root), 'recovery descriptor outside methods')
    return dict(path=path.relative_to(root).as_posix(), sha256=sha(path))


def bound(value, root):
    require(isinstance(value, dict) and set(value) == {'path', 'sha256'}, 'invalid recovery descriptor')
    path = _contained_path(Path(root).resolve(), value['path'], 'recovery descriptor')
    require(sha(path) == value['sha256'], 'recovery descriptor hash mismatch')
    return path


def require_failed(entry):
    require(entry.get('status') == 'failed' and entry.get('report') is None
            and entry.get('price_map') is None, 'recovery requires explicit failed seat without artifacts')


def validate_wrapper(value, base):
    require(isinstance(value, dict) and set(value) == BASE_KEYS | EXTRA_KEYS,
            'invalid recovery supplement fields')
    require(value['schema_version'] == SEAL_SCHEMA and value['recovered_generators'] == ['dsh'],
            'recovery supplement must restore exactly the dsh seat')
    require(all(value[key] == base[key] for key in BASE_KEYS - {'schema_version'}),
            'recovery supplement changed original seal identity or results')


def load_base(path, methods, exchange, *, private=False):
    methods, exchange = Path(methods).resolve(), Path(exchange).resolve()
    path = Path(path).resolve(strict=True)
    permitted = methods / ('output/research_recovery' if private else 'output/research_queue/sealed')
    require(path.is_relative_to(permitted), 'recovery base/private seal outside permitted directory')
    return load_original_base(path, methods, exchange)


def parent_run(context, methods):
    request = context['request']
    return Path(methods) / 'output/runs/investment' / request['valuation_date'] / request['batch_id']


def validate_failed_parent(context, methods):
    require(context['seal']['schema_version'] != ORDERED_SEAL
            and context['request']['generators'] == ['codex', 'dsh'], 'recovery requires original codex/dsh pair')
    require_failed(context['entries']['dsh'])
    require(context['entries']['codex']['status'] == 'completed', 'recovery must preserve a completed codex seat')
    result = next(x for x in context['seal']['results'] if x['generator'] == 'dsh')
    folder = bound(dict(path=result['manifest'], sha256=result['manifest_sha256']), methods).parent
    attempts = [runner.execution_folder(parent_run(context, methods), context['task'], 'dsh', n)
                for n in (1, 2)]
    require(folder in attempts, 'failed parent manifest outside original endpoint attempts')
    sealed_at = max(_timestamp(read(bound(dict(path=item['manifest'], sha256=item['manifest_sha256']), methods))['created_at'],
                               'original manifest created_at') for item in context['seal']['results'])
    for generator in context['request']['generators']:
        for n in (1, 2):
            attempt = runner.execution_folder(parent_run(context, methods), context['task'], generator, n)
            if not (attempt / 'launched.json').exists():
                require(not (attempt / 'process.json').exists(), 'original attempt has no durable claim')
                continue
            prior = read(attempt / 'process.json')
            prior_entry = read(attempt / 'entry.json')
            if generator == 'dsh':
                require_failed(prior_entry)
            require(all(prior.get(key) == prior_entry.get(key) for key in
                        ('task_id', 'generator', 'status', 'reason', 'started_at', 'completed_at'))
                    and prior.get('task_id') == context['task']['task_id']
                    and prior.get('generator') == generator and prior.get('completed_at') is not None
                    and prior.get('status') in {'completed', 'failed'},
                    'original attempt lacks matching terminal process evidence')
            claim = read(attempt / 'launched.json')
            require(claim.get('request_sha256') == context['seal']['request_sha256'],
                    'original attempt claim belongs to another request')
            claimed_at = _timestamp(claim.get('claimed_at'), 'original claim time')
            require(claimed_at <= _timestamp(prior['started_at'], 'original process start')
                    <= _timestamp(prior['completed_at'], 'original process end') <= sealed_at,
                    'original attempt terminal process chronology contradicts seal')
            if n == 2:
                first = read(attempt.parent / 'process.json')
                require(_timestamp(first['completed_at'], 'original first attempt end') <= claimed_at,
                        'original retry overlaps its first attempt')
    process = read(folder / 'process.json')
    entry = context['entries']['dsh']
    require(all(process.get(key) == entry.get(key) for key in
                ('task_id', 'generator', 'status', 'reason', 'started_at', 'completed_at')),
            'failed recovery seat lacks matching terminal process evidence')
    require(process.get('completed_at') is not None, 'recovery original seat still in flight')
    return process


def validate_completed(context, methods, folder, *, new_delivery=True):
    """Revalidate persisted success read-only, including native terminal evidence."""
    request, task = context['request'], context['task']
    entry = context['entries']['dsh']
    require(entry['status'] == 'completed', 'recovery attempt did not complete')
    folder = Path(folder).resolve(strict=True)
    run = parent_run(context, methods)
    require(folder in [runner.execution_folder(run, task, 'dsh', attempt).resolve()
                       for attempt in (1, 2)], 'recovery terminal attempt path mismatch')
    process = read(folder / 'process.json')
    require(all(process.get(key) == entry.get(key) for key in
                ('task_id', 'generator', 'status', 'reason', 'started_at', 'completed_at'))
            and process.get('exit_code') == 0 and type(process.get('pid')) is int
            and process['pid'] > 0, 'recovery entry lacks matching successful terminal process')
    require(read(folder / 'entry.json') == entry, 'recovery entry differs from persisted original attempt')
    require(read(folder / 'launched.json').get('request_sha256') == sha(context['request_path']),
            'recovery terminal claim belongs to another request')
    _, _, _, verified = runner.verify_prepared(run, context['request_path'].read_bytes(), methods)
    frozen = verified[(task['task_id'], 'dsh')]
    require(process.get('execution_profile') == frozen['execution_profile']
            and process.get('execution_plan_sha256') == frozen['execution_plan_sha256'],
            'recovery terminal execution profile changed')
    require(process.get('jev_runtime_prompt_sha256') == sha(folder / 'jev-runtime-prompt.txt'),
            'recovery runtime prompt changed')
    require(process.get('jev_config_sha256') == sha(folder / 'jev/config.json'),
            'recovery Jev routing configuration changed')
    runtime_path = folder/'dsh-runtime.json'
    runtime_version = read(runtime_path).get('schema_version')
    runtime_hash = process.get('dsh_runtime_sha256')
    # v1 predates the durable hash; preserve only that historical exception.
    # This is replay consistency, not the live runner's in-memory trust root.
    if runtime_version != 'research-dsh-runtime/v1' or 'dsh_runtime_sha256' in process:
        require(isinstance(runtime_hash, str) and re.fullmatch('[0-9a-f]{64}', runtime_hash)
                and runtime_hash == sha(runtime_path), 'recovery DSH runtime binding changed or missing')
    adapter = runner.research_harness.get_adapter(frozen['execution_profile']['harness'])

    def already_written(path, raw):
        require(Path(path).read_bytes() == raw, 'recovery native receipt differs from original')

    receipt = adapter.receipt(folder, _strict_json, already_written, runner.encode)
    actual = runner.accepted_entry(receipt, request, task, 'dsh', entry['started_at'],
                                   entry['completed_at'], methods, frozen['frameworks'], frozen['targets'], frozen['ai_watchlist'])
    if 't1_reviewer' in frozen['execution_profile']:
        actual['t1_review'] = read(folder / 'runner/t1-review.json')
    require(actual == entry, 'recovery terminal receipt differs from result entry')
    if frozen['research_validation']:
        report = _contained_path(methods, entry['report']['path'], 'recovery report').read_bytes()
        price = read(_contained_path(methods, entry['price_map']['path'], 'recovery price'))
        runner.validate_delivery_monitoring(price, frozen['delivery'])
        runner.validate_research_report(report.decode(), price, frozen, request, methods, new_delivery=new_delivery)


def intent_claim(root, parent_descriptor):
    return Path(root) / 'output/research_recovery/claims' / (parent_descriptor['sha256'] + '-dsh.json')


def load_intent(path, methods, exchange):
    methods, exchange = Path(methods).resolve(), Path(exchange).resolve()
    path = Path(path).resolve(strict=True)
    value = read(path)
    require(isinstance(value, dict) and set(value) == INTENT_KEYS and value['schema_version'] == INTENT_SCHEMA,
            'invalid recovery intent')
    recovery_id = value['recovery_id']
    require(isinstance(recovery_id, str) and re.fullmatch('[0-9a-f]{32}', recovery_id), 'invalid recovery id')
    require(path == methods / 'output/research_recovery' / recovery_id / 'intent.json', 'recovery intent location mismatch')
    require(value['generator'] == 'dsh' and type(value['max_attempts']) is int and value['max_attempts'] in (1, 2)
            and type(value['timeout_seconds']) is int and 0 < value['timeout_seconds'] <= 3600,
            'invalid finite recovery limits')
    require(isinstance(value['authorization'], str) and value['authorization'].strip(), 'recovery requires explicit authorization')
    require(_timestamp(value['authorized_at'], 'recovery authorized_at') <= _timestamp(value['created_at'], 'recovery created_at'),
            'recovery authorization chronology mismatch')
    request_descriptor = value['request']
    require(isinstance(request_descriptor, dict) and set(request_descriptor) == {'path', 'sha256'}, 'invalid recovery request descriptor')
    request_path = Path(request_descriptor['path']).resolve(strict=True)
    require(request_path == exchange / 'recoveries' / recovery_id / 'request.json'
            and sha(request_path) == request_descriptor['sha256'], 'recovery child request binding mismatch')
    request = load_request(request_path)
    require(request['batch_id'] == recovery_id and request['generators'] == ['dsh'], 'recovery request must be dsh-only')
    require(isinstance(value['parents'], list) and value['parents'], 'recovery parents missing')
    contexts = []
    for parent in value['parents']:
        context = load_base(bound(parent, methods), methods, exchange)
        validate_failed_parent(context, methods)
        claim = read(intent_claim(methods, parent))
        require(claim == descriptor(path, methods), 'recovery authorization already claimed by another intent')
        contexts.append(context)
    require(len({c['task']['task_id'] for c in contexts}) == len(contexts), 'duplicate recovery parent task')
    require(len({c['request']['batch_id'] for c in contexts}) == 1, 'recovery cannot mix original rounds')
    original_run = parent_run(contexts[0], methods)
    require((original_run / 'request.json').read_bytes() == contexts[0]['request_path'].read_bytes(),
            'recovery original execution request changed')
    require(bound(value['parent_snapshot'], methods) == original_run / 'framework-snapshot/manifest.json',
            'recovery original frozen snapshot changed')
    runner.snapshot_hashes(original_run)
    require(request['tasks'] == [c['task'] for c in contexts]
            and all(request['valuation_date'] == c['request']['valuation_date'] for c in contexts),
            'recovery changed frozen task, pack, event or valuation date')
    require(_timestamp(request['created_at'], 'child created_at') >= _timestamp(value['authorized_at'], 'authorized_at'),
            'recovery request precedes authorization')
    return value, request_path, contexts


def validate_recovery_run(run, methods, exchange=None):
    """History reconstruction folds verified recovery into its original round."""
    run, methods = Path(run).resolve(), Path(methods).resolve()
    link = read(run / 'recovery-link.json')
    intent_path = bound(link, methods)
    if exchange is None:
        intent = read(intent_path)
        exchange = Path(intent['request']['path']).resolve().parents[2]
    intent, request_path, contexts = load_intent(intent_path, methods, exchange)
    require(run == methods / 'output/runs/investment' / contexts[0]['request']['valuation_date'] / intent['recovery_id'],
            'recovery execution location mismatch')
    require((run / 'request.json').read_bytes() == request_path.read_bytes(), 'recovery execution request changed')
    runner.verify_recovery_prepared(run, parent_run(contexts[0], methods), methods)
    return contexts


def load_supplement(path, methods, exchange):
    methods = Path(methods).resolve()
    path = Path(path).resolve(strict=True)
    require(path.is_relative_to(methods / 'output/research_queue/sealed'), 'recovery supplement outside queue')
    value = read(path)
    require(isinstance(value, dict) and set(value) in (BASE_KEYS | EXTRA_KEYS, BASE_KEYS | EXTRA_KEYS | ORDERED_KEYS),
            'invalid recovery supplement fields')
    intent_path = bound(value['recovery_intent'], methods)
    intent_schema = read(intent_path).get('schema_version')
    if intent_schema == 'grok-correction/v1':
        base_path = bound(value['base_seal'], methods)
        base = load_base(base_path, methods, exchange)
        target, private, expected = grok_correction(base, methods)
        require(path == target and value == expected, 'invalid Grok correction wrapper')
        return base_path, private, value
    if intent_schema == PUBLICATION_SCHEMA:
        return load_publication_restore(path, methods, exchange)
    base_path = bound(value['base_seal'], methods)
    base = load_base(base_path, methods, exchange)
    validate_wrapper(value, base['seal'])
    intent_path = bound(value['recovery_intent'], methods)
    intent, request_path, parents = load_intent(intent_path, methods, exchange)
    require(base_path in [c['path'] for c in parents], 'recovery supplement parent outside authorization')
    recovery_path = bound(value['recovery_seal'], methods)
    require(recovery_path == intent_path.parent / 'seals' / (value['task_id'] + '.json'), 'private recovery seal location mismatch')
    recovered = load_base(recovery_path, methods, exchange, private=True)
    require(recovered['request_path'] == request_path and recovered['task'] == base['task'], 'recovery supplement changed task/request')
    require(recovered['entries']['dsh']['status'] == 'completed', 'failed recovery cannot supersede original seal')
    run = parent_run(recovered, methods)
    validate_recovery_run(run, methods, exchange)
    result = recovered['seal']['results'][0]
    folder = bound(dict(path=result['manifest'], sha256=result['manifest_sha256']), methods).parent
    validate_completed(recovered, methods, folder, new_delivery=False)
    return base_path, recovery_path, value


class CorrectionNeedsReview(ValueError):
    """An accepted but isolated report is not a publishable recovery seal."""
    def __init__(self, generator, report):
        super().__init__('correction framework requires review')
        self.generator = generator
        self.report = report


def _check_correction_date(valuation_date, today, historical_date):
    if historical_date is None:
        require(valuation_date == today, 'historical correction requires the explicit frozen valuation date')
    else:
        require(historical_date == valuation_date < today, 'historical date must match a past frozen valuation date')


def correct_grok(seal, exchange, methods=ROOT, *, authorization, cli=None, reviewer_cli=None, timeout=2400,
                 fallback_dsh=False, dsh_cli=None, historical_date=None):
    """One explicitly authorized correction of a sealed, failed Grok draft."""
    if __package__:
        from . import research_scheduler as scheduler
    else:
        import research_scheduler as scheduler
    methods = Path(methods).resolve()
    require(isinstance(authorization, str) and authorization.strip(), 'explicit authorization required')
    with locked(methods), scheduler.queue_lock(methods/'output/research_queue'), runner.cancellation_scope() as cancelled:
        base = load_base(seal, methods, exchange)
        task, request, raw = base['task'], base['request'], base['request_path'].read_bytes()
        run = parent_run(base, methods)
        require(base['seal']['schema_version'] == ORDERED_SEAL and not base['seal']['quota_fallback']
                and set(base['documents']) == {'codex'}, 'requires partial Codex/Grok seal')
        authorized_at = runner.stamp()
        today = authorized_at[:10]
        _check_correction_date(request['valuation_date'], today, historical_date)
        require_failed(base['entries']['grok'])
        first = runner.execution_folder(run, task, 'grok')
        folder = first/'recovery'
        frozen = runner.verify_prepared(run, raw, methods, include_supplement=True)[3][task['task_id'], 'grok']
        profile = frozen['execution_profile']
        require(runner.research_grok_draft.scoped(profile) and frozen['grok_first'], 'requires scoped Grok draft')
        if not (folder/'queue-result.json').exists():
            for prev in (first, first/'retry-1'):
                require(scheduler.require_stopped_process(prev)['status'] == 'failed'
                        and not (prev/'accepted.json').exists(), 'prior Grok attempt not failed')
            require(sha(first/'retry-1/runner/grok-draft.json') == read(first/'retry-1/process.json')['grok_draft_sha256'],
                    'missing verified previous draft')
            runner.upstream_evidence(run, request, raw, task, methods)
            cli = cli or runner.default_cli('grok', profile)
            runner.preflight_profile(cli, profile, methods)
            require(not any((methods/name).exists() for name in frozen['targets'].values()), 'occupied formal target')
            intent = dict(schema_version='grok-correction/v1', base_seal=descriptor(base['path'], methods),
                          authorization=authorization, created_at=authorized_at,
                          previous=descriptor(first/'retry-1/process.json', methods))
            if historical_date:
                intent['historical_date'] = historical_date
            runner.write_new(folder/'intent.json', runner.encode(intent))
            for name in ('input.json', 'targets.json', 'receipt-schema.json', 'prompt.txt'):
                runner.write_new(folder/name, (first/name).read_bytes())
            claim = dict(claimed_at=runner.stamp(), request_sha256=runner.sha(raw))
            runner.write_new(folder/'launched.json', runner.encode(claim))
            result = runner.execute_task(run, request, raw, task, 'grok', cli, methods, timeout, cancelled,
                expected_runtime=(profile, frozen['execution_plan_sha256']), grok_recovery=True, reviewer_cli=reviewer_cli)
            runner.write_new(folder/'queue-result.json', runner.encode(runner.manifest(request, raw, [result])))
        process = scheduler.require_stopped_process(folder)
        if process.get('status') == 'failed':
            require(fallback_dsh and correction_allows_dsh(process) and not cancelled.is_set(),
                    'Grok correction failed: ' + str(process.get('reason')))
            proof = dict(kind='grok_correction_failed', task_id=task['task_id'],
                         execution_plan_sha256=base['seal']['execution_plan_sha256'],
                         source=descriptor(folder/'process.json', methods), intent=descriptor(folder/'intent.json', methods))
            runner.research_grok_review.record(folder/'dsh-fallback.json', proof)
            entry = dict(task_id=task['task_id'], request=str(base['request_path']),
                         batch_id=request['batch_id'], budget_date=today)
            status, receipt = scheduler.run_provider_entry(entry, 'dsh', request, raw, run, methods,
                dict(dsh=dsh_cli, codex=reviewer_cli), timeout, cancelled, supplement=False)
            require(status == 'completed', 'DSH fallback did not pass: ' + receipt['manifest'])
        return grok_correction(base, methods, publish=True)[0]


def grok_correction(base, methods, *, publish=False):
    """Bind one authorized correction to the failed Grok seat, preserving the original pair."""
    seals = runner.research_grok_review.seals
    methods = Path(methods).resolve()
    original, task = base['seal'], base['task']
    require(original['schema_version'] == ORDERED_SEAL and not original['quota_fallback']
            and set(base['documents']) == {'codex'}, 'expected partial Codex/Grok parent')
    require_failed(base['entries']['grok'])
    run = parent_run(base, methods)
    first = runner.execution_folder(run, task, 'grok')
    prior, folder = first/'retry-1', first/'recovery'
    intent = read(folder/'intent.json')
    parent = descriptor(base['path'], methods)
    require(intent['schema_version'] == 'grok-correction/v1' and intent['base_seal'] == parent
            and isinstance(intent['authorization'], str) and intent['authorization'].strip()
            and bound(intent['previous'], methods) == prior/'process.json',
            'invalid correction authorization or parent')
    _check_correction_date(base['request']['valuation_date'], intent['created_at'][:10], intent.get('historical_date'))
    for attempt in (first, prior):
        require(read(attempt/'process.json')['status'] == 'failed' and not (attempt/'accepted.json').exists(),
                'cannot replace an accepted Grok report')
    process = read(folder/'process.json')
    claim = read(folder/'launched.json')
    previous = read(prior/'process.json')
    require(all(read(folder/name) == read(first/name) for name in ('input.json', 'targets.json', 'receipt-schema.json'))
            and sha(folder/'prompt.txt') == sha(first/'prompt.txt'), 'Grok correction frozen input changed')
    require(previous['reason'] == base['entries']['grok']['reason']
            and process['correction_of'] == previous['grok_draft_sha256'] == sha(prior/'runner/grok-draft.json')
            and claim['request_sha256'] == original['request_sha256']
            and _timestamp(previous['completed_at'], 'parent') <= _timestamp(intent['created_at'], 'authorization')
            <= _timestamp(claim['claimed_at'], 'claim') <= _timestamp(process['started_at'], 'correction'),
            'correction does not match failed draft or timeline')
    require(process.get('status') in ('completed', 'failed'), 'Grok correction not terminal')
    fallback = seals.dsh_fallback(run, task['task_id'], methods, original['execution_plan_sha256'])
    if fallback:
        generator = 'dsh'
        delivery = first.parent/'dsh'
        if (delivery/'retry-1/entry.json').exists():
            delivery /= 'retry-1'
    else:
        generator, delivery = 'grok', folder
        require(process.get('grok_draft_sha256') == sha(folder/'runner/grok-draft.json'), 'changed Grok draft')
    delivered = read(delivery/'process.json')
    result = delivery/'queue-result.json'
    receipt = dict(generator=generator, manifest=result.relative_to(methods).as_posix(),
                   manifest_sha256=sha(result), actual_model=delivered['actual_model'])
    rows = [receipt if row['generator']=='grok' else row for row in original['results']]
    private = folder/'recovered-seal.json'
    binding = dict(original, results=rows, quota_fallback=fallback)
    _, entries = seals._load_receipts(binding, base['request'], base['request_path'], task, methods)
    require(entries[generator]['status'] == 'completed', 'corrected seat did not pass')
    seals.verify_ordered_receipts(run, binding, entries, methods, base['request_path'], corrected_grok=True)
    compatibility = read(delivery/'runner/framework-compatibility.json')
    require(isinstance(compatibility, dict) and type(compatibility.get('needs_review')) is bool
            and compatibility['needs_review'] is delivered.get('needs_review')
            and compatibility.get('classification') == delivered['framework_compatibility'],
            'correction compatibility record mismatch')
    if delivered.get('needs_review') is True:
        report = entries[generator]['report']['path']
        require(compatibility['classification'] == 'needs_review'
                and compatibility['published_targets']['report_path'] == report
                and compatibility['published_targets']['price_map_path'] == entries[generator]['price_map']['path'],
                'isolated correction targets changed')
        raise CorrectionNeedsReview(generator, report)
    require(delivered.get('needs_review') is False and compatibility['classification'] in
            ('exact', 'state_only', 'reviewed_compatible'), 'correction framework requires review')
    if publish and not private.exists():
        runner.write_new(private, runner.encode(binding))
    require(read(private) == binding, 'correction receipts changed')
    wrapper = dict(binding, schema_version=SEAL_SCHEMA, base_seal=parent,
                   recovery_seal=descriptor(private, methods), recovery_intent=descriptor(folder/'intent.json', methods),
                   recovered_generators=[generator])
    path = base['path'].with_stem(base['path'].stem + '-recovery-' + generator)
    if publish and not path.exists():
        runner.write_new(path, runner.encode(wrapper))
    require(read(path) == wrapper, 'correction wrapper mismatch')
    return path, private, wrapper


def staged_publication(context, methods, *, check_stopped=True, new_delivery=True):
    """Reaccept the exact native completion lost to a publication-file collision.

    This deliberately has no CLI launch, retry, new request or research path.
    The failed process, native receipt and pre-error candidate remain immutable.
    """
    generator = 'codex'
    ordered = context['seal']['schema_version'] == ORDERED_SEAL
    if ordered:
        # Without accepted Codex evidence the dependent seat cannot run.
        second = 'dsh' if context['seal']['quota_fallback'] else 'grok'
        require_failed(context['entries'][second])
        dependent = parent_run(context, methods)/'execution'/context['task']['task_id']/second
        require(not any((attempt/name).exists() for attempt in (dependent, dependent/'retry-1')
                        for name in ('launched.json', 'accepted.json')),
                'ordered publication restore requires an unlaunched dependent seat')
    else:
        require(context['request']['generators'] == ['codex', 'dsh']
                and context['entries']['dsh']['status'] == 'completed',
                'publication restore requires the original accepted DSH seat')
    require_failed(context['entries'][generator])
    source = next(x for x in context['seal']['results'] if x['generator'] == generator)
    folder = bound(dict(path=source['manifest'], sha256=source['manifest_sha256']), methods).parent
    run = parent_run(context, methods)
    task, request = context['task'], context['request']
    require(folder in [runner.execution_folder(run, task, generator, n) for n in (1, 2)],
            'publication restore manifest outside original attempt')
    process = read(folder / 'process.json')
    failed = context['entries'][generator]
    require(all(process.get(k) == failed.get(k) for k in
                ('task_id', 'generator', 'status', 'reason', 'started_at', 'completed_at'))
            and read(folder / 'entry.json') == failed, 'publication failure evidence mismatch')
    require(process.get('exit_code') == 0 and type(process.get('pid')) is int
            and process['pid'] > 0 and (not check_stopped or not runner.group_alive(process['pid'])),
            'publication restore requires a stopped, exit-zero native process')
    reason = process.get('reason', '')
    require('[Errno 17] File exists' in reason and any(
        str(folder / name) in reason and (folder / name).is_file()
        for name in ('research-validation.json', 'framework-compatibility.json',
                     'runner/research-validation.json', 'runner/framework-compatibility.json')),
        'publication restore requires the recorded validation-file collision')
    raw = context['request_path'].read_bytes()
    _, _, _, verified = runner.verify_prepared(run, raw, methods)
    frozen = verified[(task['task_id'], generator)]
    require(read(folder / 'launched.json')['request_sha256'] == runner.sha(raw),
            'publication launch request changed')
    require(process.get('execution_profile') == frozen['execution_profile']
            and process.get('execution_plan_sha256') == frozen['execution_plan_sha256']
            and process.get('jev_runtime_prompt_sha256') == sha(folder / 'jev-runtime-prompt.txt')
            and process.get('jev_config_sha256') == sha(folder / 'jev/config.json'),
            'publication execution inputs changed')
    if ordered:
        require(isinstance(process.get('shared_evidence'), dict), 'missing original shared evidence')
        runner.research_shared_evidence.read_frozen(folder, process['shared_evidence'], request, task)
    adapter = runner.research_harness.get_adapter(frozen['execution_profile']['harness'])
    require(adapter.harness_id == 'codex-cli', 'publication restore requires Codex native completion')
    receipt = adapter.receipt(folder, _strict_json, runner.write_new, runner.encode)
    candidate_path = folder / 'candidate-result.json'
    staged = runner.staging_root(methods, request, task, generator, process['attempt'])
    candidates = load_results(candidate_path, context['request_path'], staged)['results']
    require(len(candidates) == 1 and candidates[0]['status'] == 'completed',
            'publication restore requires the original completed candidate')
    candidate = candidates[0]
    actual = runner.accepted_entry(receipt, request, task, generator, candidate['started_at'],
        candidate['completed_at'], staged, frozen['frameworks'], frozen['targets'], frozen['ai_watchlist'])
    if 't1_reviewer' in frozen['execution_profile']:
        actual['t1_review'] = read(folder / 'runner/t1-review.json')
    require(actual == candidate and candidate['started_at'] == process['started_at']
            and _timestamp(candidate['completed_at'], 'native completion')
                <= _timestamp(process['completed_at'], 'publication failure'),
            'publication candidate differs from native completion')
    _, report_raw = runner._artifact(candidate['report'], staged, 'report')
    _, price_raw = runner._artifact(candidate['price_map'], staged, 'price map')
    document = _strict_json(price_raw, 'price map')
    require(document['meta']['schema_version'] == frozen['delivery']['price_schema'],
            'publication delivery version differs from original contract')
    runner.validate_price_references(document)
    runner.validate_t1_delivery(document)
    runner.validate_delivery_monitoring(document, frozen['delivery'])
    audit = runner.validate_research_report(report_raw.decode(), document, frozen, request, methods, new_delivery=new_delivery)
    audit.update(report_sha256=runner.sha(report_raw), price_map_sha256=runner.sha(price_raw))
    return folder, staged, candidate, frozen, audit


def publication_seals(path, methods):
    """Resolve the sealed, post-publication result without depending on the exchange archive."""
    methods = Path(methods).resolve()
    wrapper = read(path)
    base_path = bound(wrapper['base_seal'], methods)
    base = read(base_path)
    ordered = base.get('schema_version') == ORDERED_SEAL
    keys = BASE_KEYS | ORDERED_KEYS if ordered else BASE_KEYS
    second = 'grok' if ordered and not base.get('quota_fallback') else 'dsh'
    require(set(base) == keys and sorted(row['generator'] for row in base['results']) == ['codex', second],
            'publication restore requires both original producer records')
    sealed = methods / 'output/research_queue/sealed'
    require(base_path.is_relative_to(sealed)
            and Path(path).resolve() == sealed / (base_path.stem + '-publication-restore.json'),
            'publication supplement location mismatch')
    require(set(wrapper) == keys | EXTRA_KEYS and wrapper['recovered_generators'] == ['codex']
            and wrapper['schema_version'] == SEAL_SCHEMA
            and all(wrapper[k] == base[k] for k in keys - {'schema_version'}),
            'publication supplement changed original seal')
    output = methods / 'output/research_recovery' / ('publication-' + wrapper['base_seal']['sha256'] + '-codex')
    private = bound(wrapper['recovery_seal'], methods)
    require(private == output / 'seals' / (base['task_id'] + '.json'), 'publication private seal location mismatch')
    result = output / 'result.json'
    expected = [dict(row, manifest=result.relative_to(methods).as_posix(), manifest_sha256=sha(result))
                if row['generator'] == 'codex' else row for row in base['results']]
    require(read(private) == dict(base, results=expected), 'publication supplement changed result binding')
    return base_path, private, wrapper, result


def load_restored_receipt(run, task_id, methods):
    """Read the Codex pair and its publication time from the sealed restore."""
    batch = run.name
    wrapper = methods / 'output/research_queue/sealed' / f'{batch}-{task_id}-publication-restore.json'
    if not wrapper.is_file():
        return None
    _, _, seal, result = publication_seals(wrapper, methods)
    restored = load_results(result, run / 'request.json', methods)
    require((seal['batch_id'], seal['task_id'], seal['request_sha256']) ==
            (batch, task_id, restored['request_sha256']), 'publication restore identity mismatch')
    if len(restored['results']) != 1:
        return None
    entry = restored['results'][0]
    if (entry['task_id'], entry['generator'], entry['status']) != (task_id, 'codex', 'completed'):
        return None
    return result, entry, _timestamp(restored['created_at'], 'restored research publication')


def load_publication_restore(path, methods, exchange):
    """Validate the immutable supplement without rewriting its failed parent."""
    methods = Path(methods).resolve()
    base_path, recovery_path, wrapper, result = publication_seals(path, methods)
    base = load_base(base_path, methods, exchange)
    intent_path = bound(wrapper['recovery_intent'], methods)
    intent = read(intent_path)
    require(set(intent) == {'schema_version', 'created_at', 'authorization', 'base_seal', 'inputs'}
            and intent['schema_version'] == PUBLICATION_SCHEMA
            and isinstance(intent['authorization'], str) and intent['authorization'].strip()
            and intent['base_seal'] == wrapper['base_seal'], 'invalid publication restore intent')
    _timestamp(intent['created_at'], 'publication restore authorization')
    require(intent_path.parent == methods / 'output/research_recovery' /
            ('publication-' + wrapper['base_seal']['sha256'] + '-codex'), 'publication intent location mismatch')
    folder, staged, candidate, frozen, audit = staged_publication(base, methods, check_stopped=False, new_delivery=False)
    require(intent['inputs'] == publication_inputs(folder, parent_run(base, methods), methods),
            'publication restore original evidence changed')
    # publication_seals pins all other manifests to the verified parent.
    require(load_results(result, base['request_path'], methods)['results'] == [candidate],
            'publication supplement changed candidate or another generator')
    require(read(intent_path.parent / 'research-validation.json') == audit,
            'publication independent acceptance changed')
    compatibility = read(intent_path.parent / 'framework-compatibility.json')
    require(compatibility.get('snapshot_sha256') == frozen['frameworks']
            and compatibility.get('needs_review') is False, 'publication compatibility unverified')
    return base_path, recovery_path, wrapper


def publication_inputs(folder, run, methods):
    names = ('process.json', 'entry.json', 'launched.json', 'cli-receipt.json',
             'candidate-result.json', 'prompt.txt', 'input.json', 'targets.json',
             'jev-runtime-prompt.txt', 'events.jsonl', 'jev/config.json', 'jev/calls.jsonl')
    return [descriptor(folder / name, methods) for name in names] + [
        descriptor(run / 'framework-snapshot/manifest.json', methods)]


def restore_publication(seal_path, exchange, methods=ROOT, *, authorization):
    """Publish existing bytes and an additive correction; never rerun research."""
    try:
        from .research_scheduler import queue_lock
    except ImportError:
        from research_scheduler import queue_lock
    methods = Path(methods).resolve()
    require(isinstance(authorization, str) and authorization.strip(), 'explicit restore authorization required')
    with locked(methods), queue_lock(methods / 'output/research_queue'):
        base = load_base(seal_path, methods, exchange)
        with runner.stock_lock(methods, base['task']['task_id'], 'codex'):
            parent = descriptor(base['path'], methods)
            output = methods / 'output/research_recovery' / ('publication-' + parent['sha256'] + '-codex')
            intent_path = output / 'intent.json'
            wrapper_path = methods / 'output/research_queue/sealed' / (base['path'].stem + '-publication-restore.json')
            if wrapper_path.exists():
                load_supplement(wrapper_path, methods, exchange)
                return wrapper_path
            folder, staged, candidate, frozen, audit = staged_publication(base, methods, new_delivery=True)
            intent = dict(schema_version=PUBLICATION_SCHEMA, created_at=runner.stamp(),
                authorization=authorization, base_seal=parent,
                inputs=publication_inputs(folder, parent_run(base, methods), methods))
            if not intent_path.exists():
                runner.write_new(intent_path, runner.encode(intent))
            else:
                saved = read(intent_path)
                require({k:v for k,v in saved.items() if k not in ('created_at', 'authorization')}
                        == {k:v for k,v in intent.items() if k not in ('created_at', 'authorization')},
                        'publication restore intent changed')
            compatibility = runner.framework_compatibility(parent_run(base, methods), methods,
                frozen['frameworks'], base['request']['valuation_date'], frozen['maintenance'])
            require(not compatibility['needs_review'], 'publication restore requires method compatibility review')
            for name, value in (('research-validation.json', audit),
                                ('framework-compatibility.json', compatibility),
                                ('jev-summary.json', runner.research_jev.summarize(folder, persist=False))):
                target = output / name
                if not target.exists():
                    runner.write_new(target, runner.encode(value))
                elif name != 'framework-compatibility.json':
                    require(read(target) == value, 'publication acceptance changed')
            saved_compatibility = read(output / 'framework-compatibility.json')
            require(saved_compatibility.get('snapshot_sha256') == frozen['frameworks']
                    and saved_compatibility.get('needs_review') is False,
                    'publication compatibility record changed')
            destinations = [methods / candidate[k]['path'] for k in ('report', 'price_map')]
            if not any(p.exists() or p.is_symlink() for p in destinations):
                runner.publish_pair(candidate, staged, methods)
            else:
                for key in ('report', 'price_map'):
                    runner._artifact(candidate[key], methods, key)
            result = output / 'result.json'
            if not result.exists():
                runner.write_new(result, runner.encode(runner.manifest(base['request'],
                    base['request_path'].read_bytes(), [candidate])))
            require(load_results(result, base['request_path'], methods)['results'] == [candidate],
                    'publication result changed')
            private = output / 'seals' / (base['task']['task_id'] + '.json')
            rows = [dict(row, manifest=result.relative_to(methods).as_posix(), manifest_sha256=sha(result))
                    if row['generator'] == 'codex' else row for row in base['seal']['results']]
            if not private.exists():
                runner.write_new(private, runner.encode(dict(base['seal'], results=rows)))
            require(read(private) == dict(base['seal'], results=rows), 'publication private seal changed')
            wrapper = dict(base['seal'], schema_version=SEAL_SCHEMA, base_seal=parent,
                recovery_seal=descriptor(private, methods), recovery_intent=descriptor(intent_path, methods),
                recovered_generators=['codex'])
            runner.write_new(wrapper_path, runner.encode(wrapper))
            load_supplement(wrapper_path, methods, exchange)
            return wrapper_path


@contextmanager
def locked(methods):
    folder = Path(methods) / 'output/research_recovery'
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / 'recovery.lock').open('a') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def prepare(seals, exchange, methods=ROOT, *, authorization, authorized_at,
            recovery_id=None, max_attempts=2, timeout_seconds=3600):
    methods, exchange = Path(methods).resolve(), Path(exchange).resolve()
    with locked(methods):
        require(type(max_attempts) is int and max_attempts in (1, 2)
                and type(timeout_seconds) is int and 0 < timeout_seconds <= 3600,
                'invalid finite recovery limits')
        require(isinstance(authorization, str) and authorization.strip(), 'explicit recovery authorization required')
        _timestamp(authorized_at, 'recovery authorized_at')
        contexts = [load_base(p, methods, exchange) for p in seals]
        require(contexts, 'no recovery targets')
        require(len({c['task']['task_id'] for c in contexts}) == len(contexts)
                and len({c['request']['batch_id'] for c in contexts}) == 1,
                'recovery targets must be unique tasks from one original round')
        for context in contexts:
            validate_failed_parent(context, methods)
            for generator in context['request']['generators']:
                for n in (1, 2):
                    attempt = runner.execution_folder(parent_run(context, methods), context['task'], generator, n)
                    if (attempt / 'process.json').exists():
                        process = read(attempt / 'process.json')
                        if process.get('pid') is not None:
                            require(type(process['pid']) is int and process['pid'] > 0
                                    and not runner.group_alive(process['pid']), 'original process group still in flight')
        parents = [descriptor(c['path'], methods) for c in contexts]
        require(all(not intent_claim(methods, p).exists() for p in parents), 'failed seat recovery already authorized')
        recovery_id = recovery_id or uuid.uuid4().hex
        require(re.fullmatch('[0-9a-f]{32}', recovery_id) is not None, 'invalid recovery id')
        folder = methods / 'output/research_recovery' / recovery_id
        require(not folder.exists(), 'recovery id already exists')
        child_folder = exchange / 'recoveries' / recovery_id
        require(not child_folder.exists(), 'recovery request id already exists')
        original = contexts[0]['request']
        request = dict(original, batch_id=recovery_id, created_at=runner.stamp(), generators=['dsh'],
                       tasks=[c['task'] for c in contexts])
        for context in contexts:
            pack = context['request_path'].parent / context['task']['data_pack']['path']
            runner.write_new(child_folder / context['task']['data_pack']['path'], pack.read_bytes())
        request_path = child_folder / 'request.json'
        runner.write_new(request_path, runner.encode(request))
        load_request(request_path)
        value = dict(schema_version=INTENT_SCHEMA, recovery_id=recovery_id, created_at=runner.stamp(),
                     authorized_at=authorized_at, authorization=authorization, generator='dsh',
                     max_attempts=max_attempts, timeout_seconds=timeout_seconds,
                     request=dict(path=str(request_path), sha256=sha(request_path)), parents=parents,
                     parent_snapshot=descriptor(parent_run(contexts[0], methods) / 'framework-snapshot/manifest.json', methods))
        intent_path = folder / 'intent.json'
        runner.write_new(intent_path, runner.encode(value))
        for parent in parents:
            runner.write_new(intent_claim(methods, parent), runner.encode(descriptor(intent_path, methods)))
        load_intent(intent_path, methods, exchange)
        run = runner.prepare_recovery_request(request_path, parent_run(contexts[0], methods), methods)
        runner.write_new(run / 'recovery-link.json', runner.encode(descriptor(intent_path, methods)))
        validate_recovery_run(run, methods, exchange)
        return intent_path


def execute(intent_path, exchange, methods=ROOT, *, cli=None):
    methods = Path(methods).resolve()
    with locked(methods), runner.cancellation_scope() as cancelled:
        intent, request_path, parents = load_intent(intent_path, methods, exchange)
        request, raw, _ = runner.read_request(request_path)
        run = parent_run(dict(request=request), methods)
        validate_recovery_run(run, methods, exchange)
        summaries = []
        for task, base in zip(request['tasks'], parents):
            entry, last_folder = None, None
            _, _, _, verified = runner.verify_prepared(run, raw, methods)
            profile = verified[(task['task_id'], 'dsh')]['execution_profile']
            for attempt in range(1, intent['max_attempts'] + 1):
                folder = runner.execution_folder(run, task, 'dsh', attempt)
                if (folder / 'entry.json').exists():
                    entry = read(folder / 'entry.json')
                else:
                    require(not (folder / 'launched.json').exists(), 'incomplete recovery attempt requires audit; no duplicate launch')
                    endpoint_cli = cli or runner.default_cli('dsh', profile)
                    # load_intent/validate_recovery_run above bind this authorized
                    # continuation to the completed original round. It is not a
                    # fresh daily reservation; keep its frozen valuation date
                    # without requiring the new child to have a same-day PID.
                    runner.run_provider(run, request, raw, task, 'dsh', endpoint_cli,
                                        methods, intent['timeout_seconds'], cancelled,
                                        attempt=attempt)
                    entry = read(folder / 'entry.json')
                last_folder = folder
                if entry['status'] == 'completed' or not runner.retryable_failure(folder) or cancelled.is_set():
                    break
            result_path = last_folder / 'recovery-result.json'
            if not result_path.exists():
                runner.write_new(result_path, runner.encode(runner.manifest(request, raw, [entry])))
            saved_result = load_results(result_path, request_path, methods)
            require(saved_result['results'] == [entry], 'recovery manifest differs from terminal attempt')
            seal = dict(schema_version=seal_schema(request), task_id=task['task_id'], batch_id=request['batch_id'],
                        event_key=base['seal']['event_key'], request=str(request_path), request_sha256=sha(request_path),
                        budget_date=base['seal']['budget_date'], results=[dict(generator='dsh',
                        manifest=result_path.relative_to(methods).as_posix(), manifest_sha256=sha(result_path),
                        actual_model=runner.observed_model(last_folder, 'dsh', profile))])
            private = Path(intent_path).parent / 'seals' / (task['task_id'] + '.json')
            if not private.exists():
                runner.write_new(private, runner.encode(seal))
            require(read(private) == seal, 'private recovery seal changed')
            supplement = None
            if entry['status'] == 'completed':
                recovered = load_base(private, methods, exchange, private=True)
                validate_completed(recovered, methods, last_folder, new_delivery=True)
                wrapper = dict(base['seal'], schema_version=SEAL_SCHEMA,
                               base_seal=descriptor(base['path'], methods), recovery_seal=descriptor(private, methods),
                               recovery_intent=descriptor(intent_path, methods), recovered_generators=['dsh'])
                supplement = methods / 'output/research_queue/sealed' / (base['path'].stem + '-recovery-' + intent['recovery_id'] + '.json')
                if not supplement.exists():
                    runner.write_new(supplement, runner.encode(wrapper))
                load_supplement(supplement, methods, exchange)
            summary = dict(task_id=task['task_id'], status=entry['status'], private_seal=str(private),
                           supplement=str(supplement) if supplement else None)
            summaries.append(summary)
            runner.emit(dict(event='recovery_task_finished', **summary))
        return summaries


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'execute', 'check', 'restore-publication', 'correct-grok'])
    parser.add_argument('--exchange', required=True)
    parser.add_argument('--methods', default=str(ROOT))
    parser.add_argument('--seal', action='append', default=[])
    parser.add_argument('--intent')
    parser.add_argument('--authorization')
    parser.add_argument('--authorized-at')
    parser.add_argument('--historical-date', help='Explicit original valuation date for a historical Grok correction')
    parser.add_argument('--fallback-dsh', action='store_true', help='Use DSH after failed authorized Grok correction')
    args = parser.parse_args(argv)
    if args.action == 'correct-grok':
        require(len(args.seal) == 1, 'correction requires one original seal')
        try:
            wrapper = correct_grok(args.seal[0], args.exchange, args.methods, authorization=args.authorization,
                                   fallback_dsh=args.fallback_dsh, historical_date=args.historical_date)
        except CorrectionNeedsReview as review:
            runner.emit(dict(status='needs_review', generator=review.generator, report=review.report,
                             published=False))
            return 2
        result = dict(status='corrected', supplement=str(wrapper))
    elif args.action == 'restore-publication':
        require(len(args.seal) == 1, 'publication restore requires exactly one original seal')
        wrapper = restore_publication(args.seal[0], args.exchange, args.methods, authorization=args.authorization)
        result = dict(status='restored', supplement=str(wrapper), research_rerun=False)
    elif args.action == 'prepare':
        require(args.authorization and args.authorized_at, 'explicit authorization and time required')
        result = str(prepare(args.seal, args.exchange, args.methods, authorization=args.authorization,
                             authorized_at=args.authorized_at))
    elif args.action == 'execute':
        result = execute(args.intent, args.exchange, args.methods)
    else:
        value, _, _ = load_intent(args.intent, args.methods, args.exchange)
        result = dict(recovery_id=value['recovery_id'], valid=True)
    runner.emit(result)


if __name__ == '__main__':
    main()
