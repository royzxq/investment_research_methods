"""Read authenticated original and recovered stock research seals."""
from hashlib import sha256
from pathlib import Path
try:
    from .research_exchange import (_artifact, _contained_path, _strict_json, _report_sections,
                                    ORDERED_SEAL, load_request, seal_schema)
    from .research_brief import load_results
    from .stock_price_map import fields, require
except ImportError:
    from research_exchange import (_artifact, _contained_path, _strict_json, _report_sections,
                                   ORDERED_SEAL, load_request, seal_schema)
    from research_brief import load_results
    from stock_price_map import fields, require

ORDERED_KEYS = {'execution_plan_sha256', 'quota_fallback'}

BASE_KEYS = {'schema_version', 'task_id', 'batch_id', 'event_key', 'request',
             'request_sha256', 'budget_date', 'results'}


def sha(raw):
    return sha256(raw).hexdigest()


def read(path):
    return _strict_json(Path(path).read_bytes(), str(path))


def load_base(path, methods, exchange):
    methods, exchange = Path(methods).resolve(), Path(exchange).resolve()
    path = Path(path).resolve(strict=True)
    require(path.is_relative_to(methods/'output/research_queue/sealed'), 'base seal outside research queue')
    seal = read(path)
    if seal.get('schema_version') == 'research-sealed-recovery/v1':
        # Only the recovery validator may authorize the private single-seat
        # seal. Each report remains bound to its own request and batch.
        try:
            from .research_recovery import load_supplement as load_recovery
        except ImportError:
            from research_recovery import load_supplement as load_recovery
        base_path, recovery_path, verified = load_recovery(path, methods, exchange)
        base = load_original_base(base_path, methods, exchange)
        if base['seal']['schema_version'] == ORDERED_SEAL:
            # load_recovery authenticated the original attempts and the exact
            # replacement manifest. It is not a second scheduler attempt.
            require(base['base_sha256'] == verified['base_seal']['sha256'], 'recovery parent changed')
            _, raw = _artifact(verified['recovery_seal'], methods, 'recovery seal')
            documents, entries = _load_receipts(_strict_json(raw, 'recovery seal'), base['request'],
                                                base['request_path'], base['task'], methods)
            recovered = dict(documents=documents, entries=entries)
        else:
            recovered = load_original_base(recovery_path, methods, exchange)
        generators = verified['recovered_generators']
        require(set(generators) <= set(recovered['documents']), 'recovery opinions incomplete')
        require(not set(base['documents']) & set(generators), 'recovery replaced a completed opinion')
        return dict(base, seal=verified, path=path, base_sha256=sha(path.read_bytes()),
                    round_path=base_path, documents=dict(base['documents'], **{
                        g:recovered['documents'][g] for g in generators}),
                    entries=dict(base['entries'], **{g:recovered['entries'][g] for g in generators}))
    return load_original_base(path, methods, exchange)


def fallback_path(run, task_id):
    return run/'execution'/task_id/'quota-fallback.json'


def _grok_quota_exhausted(process):
    return process.get('failure_kind') == 'grok_quota_exhausted' and process.get('retryable') is False


def verified_fallback(run, task_id, methods, plan_hash):
    # Pins the originating Grok failure even for another stock still waiting
    # in the same dispatch. The provider error survives restarts of this task.
    path = fallback_path(run, task_id)
    if not path.exists() and not path.is_symlink():
        return None
    require(not path.is_symlink(), 'invalid quota fallback path')
    proof = read(path)
    # v3 calls this slot quota_fallback. Only the original untagged proof is
    # transferable across listings. Retry exhaustion is local to this stock.
    if isinstance(proof, dict) and proof.get('kind') == 'grok_attempts_exhausted':
        fields(proof, {'task_id', 'execution_plan_sha256', 'source', 'first', 'kind'}, 'retry fallback')
        require(proof['task_id'] == task_id and proof['execution_plan_sha256'] == plan_hash,
                'retry fallback plan mismatch')
        first = path.parent/'grok'
        for n, (folder, key) in enumerate(((first, 'first'), (first/'retry-1', 'source')), 1):
            src, data = _artifact(proof[key], methods, 'Grok failed attempt')
            process = _strict_json(data, 'Grok failed process')
            entry = read(folder/'entry.json')
            claim = read(folder/'launched.json')
            require(src == folder/'process.json' and not (folder/'accepted.json').exists()
                    and process.get('generator') == 'grok' and process.get('task_id') == task_id
                    and process.get('execution_plan_sha256') == plan_hash and process.get('attempt') == n
                    and process.get('status') == 'failed' and process.get('completed_at')
                    and process.get('retryable') is (n == 1)
                    and process.get('failure_kind') == (None if n == 1 else proof['kind'])
                    and type(process.get('pid')) is int and process['pid'] > 0
                    and claim['request_sha256'] == sha((run/'request.json').read_bytes())
                    and all(process[k] == entry[k] for k in ('task_id','generator','status','reason','started_at','completed_at'))
                    and entry['report'] is None and entry['price_map'] is None,
                    'retry fallback requires two failed Grok attempts for this task')
        return proof
    fields(proof, {'task_id', 'execution_plan_sha256', 'source'}, 'quota fallback')
    require(proof['task_id'] == task_id and proof['execution_plan_sha256'] == plan_hash,
            'quota fallback plan mismatch')
    source, raw = _artifact(proof['source'], methods, 'quota failure')
    process = _strict_json(raw, 'quota failure')
    folder = source.parent.parent if source.parent.name == 'retry-1' else source.parent
    require(source.name == 'process.json' and folder.name == 'grok'
            and folder.parent.name == process.get('task_id') and folder.parent.parent.name == 'execution'
            and source.is_relative_to(methods/'output/runs/investment')
            and process.get('status') == 'failed' and process.get('generator') == 'grok'
            and _grok_quota_exhausted(process),
            'missing confirmed Grok quota failure')
    for attempt in (path.parent/'grok', path.parent/'grok/retry-1'):
        require(not (attempt/'accepted.json').exists(), 'cannot replace an accepted Grok result')
        if (attempt/'launched.json').exists():
            require(read(attempt/'process.json').get('status') == 'failed', 'Grok attempt not terminal')
    return proof


def correction_allows_dsh(process):
    # Quota exhaustion stops Grok before publication. Other non-retryable
    # failures may already have published files.
    return (process.get('status') == 'failed' and process.get('generator') == 'grok'
            and (process.get('retryable') is True or _grok_quota_exhausted(process)))


def dsh_fallback(run, task_id, methods, plan_hash):
    # A later authorized correction cannot change the original v3 binding.
    original = verified_fallback(run, task_id, methods, plan_hash)
    folder = run/'execution'/task_id/'grok/recovery'
    path = folder/'dsh-fallback.json'
    if not path.exists() or original:
        return original
    proof = read(path)
    fields(proof, {'kind', 'task_id', 'execution_plan_sha256', 'source', 'intent'}, 'correction fallback')
    require(not path.is_symlink() and proof['kind'] == 'grok_correction_failed'
            and proof['task_id'] == task_id and proof['execution_plan_sha256'] == plan_hash,
            'invalid correction fallback')
    src, raw = _artifact(proof['source'], methods, 'Grok correction failure')
    authorization, data = _artifact(proof['intent'], methods, 'Grok correction intent')
    process, intent = _strict_json(raw, 'correction'), _strict_json(data, 'intent')
    parent, _ = _artifact(intent['base_seal'], methods, 'original sealed pair')
    previous, _ = _artifact(intent['previous'], methods, 'original failed retry')
    require(src == folder/'process.json' and authorization == folder/'intent.json'
            and previous == folder.parent/'retry-1/process.json'
            and parent == methods/'output/research_queue/sealed'/f'{run.name}-{task_id}.json'
            and intent['schema_version'] == 'grok-correction/v1' and intent['authorization'].strip()
            and correction_allows_dsh(process)
            and process.get('task_id') == task_id and process.get('execution_plan_sha256') == plan_hash
            and process.get('completed_at') and process.get('pid')
            and process['correction_of'] == read(previous)['grok_draft_sha256']
            and process['correction_of'] == sha((previous.parent/'runner/grok-draft.json').read_bytes())
            and read(folder/'launched.json')['request_sha256'] == sha((run/'request.json').read_bytes())
            and read(folder/'entry.json')['status'] == 'failed' and not (folder/'accepted.json').exists(),
            'DSH requires a failed, authorized Grok correction')
    base = load_original_base(parent, methods, Path(read(parent)['request']).parent)
    require(set(base['documents']) == {'codex'} and base['entries']['grok']['status'] == 'failed'
            and base['seal']['execution_plan_sha256'] == plan_hash, 'cannot replace an accepted seat')
    return proof


def ordered_binding(run, request, raw, task_id, methods):
    if __package__:
        from . import research_runtime, research_runner, research_shared_evidence
    else:
        import research_runtime, research_runner, research_shared_evidence
    _, snapshot = research_runner.snapshot_hashes(run)
    plan = research_runtime.load_plan(run, request, raw, snapshot)
    require(research_runtime.grok_first(plan)
            and snapshot.get('evidence_workflow') == research_shared_evidence.GROK_WORKFLOW
            and (run/'request.json').read_bytes() == raw, 'expected frozen grok_first batch')
    digest = snapshot['execution_plan']['sha256']
    return dict(execution_plan_sha256=digest, quota_fallback=verified_fallback(run, task_id, methods, digest))


def verify_ordered_receipts(run, seal, entries, methods, request_path, *, corrected_grok=False):
    # A v2 request names the original seats. Only an authenticated v3 plan
    # can substitute Grok for the second seat, never a hand-edited v2 seal.
    task = seal['task_id']
    plan = read(run/'framework-snapshot/execution-plan.json')
    for item in seal['results']:
        generator = item['generator']
        folder = run/'execution'/task/generator
        path = _contained_path(methods, item['manifest'], 'ordered manifest')
        attempt = folder/'retry-1' if (folder/'retry-1/entry.json').exists() else folder
        if corrected_grok and generator == 'grok':
            attempt = folder/'recovery'
        entry = entries[generator]
        require(path == attempt/'queue-result.json' and read(attempt/'entry.json') == entry,
                'ordered result differs from terminal attempt')
        if entry['status'] != 'completed':
            continue
        accepted = load_results(attempt/'accepted.json', request_path, methods, grok_supplement=generator=='grok')
        process = read(attempt/'process.json')
        require(accepted['results'] == [entry] and process.get('task_id') == task
                and process.get('generator') == generator and process.get('status') == 'completed'
                and process.get('exit_code') == 0
                and process.get('execution_profile') == plan['profiles'][generator]
                and process.get('execution_plan_sha256') == seal['execution_plan_sha256'],
                'ordered delivery differs from accepted result')
        if generator == 'codex':
            continue
        if generator == 'dsh':
            if __package__:
                from .research_runner import verify_dsh_correction
            else:
                from research_runner import verify_dsh_correction
            verify_dsh_correction(attempt, request_path, entry, methods, process)
        require(process.get('quota_fallback') == seal['quota_fallback']
                and not process.get(generator + '_route_seal_sha256'),
                'cannot reuse a third opinion as a base delivery')
        dep = folder/'runner/evidence-dependency.json'
        binding = read(dep)
        source, _ = _artifact(binding['accepted'], methods, 'ordered Codex evidence source')
        bundle, _ = _artifact(binding['bundle'], methods, 'ordered shared facts')
        codex = folder.parent/'codex'
        require(process.get('shared_evidence_dependency_sha256') == sha(dep.read_bytes())
                and binding['task_id'] == task and binding['consumer_request_sha256'] == seal['request_sha256']
                and source in (codex/'accepted.json', codex/'retry-1/accepted.json')
                and read(source)['results'] == [entries['codex']]
                and bundle == source.parent/'runner/shared-evidence/bundle.json',
                'ordered delivery does not reference the accepted Codex evidence')


def load_original_base(path, methods, exchange):
    """Read an original-format seal after the caller verifies its location."""
    seal = read(path)
    require(isinstance(seal, dict) and isinstance(seal.get('results'), list), 'invalid original seal fields')
    ordered = seal.get('schema_version') == ORDERED_SEAL
    fields(seal, BASE_KEYS | ORDERED_KEYS if ordered else BASE_KEYS, 'base seal')
    require(seal['schema_version'] in {'research-sealed/v1', 'research-sealed/v2', ORDERED_SEAL}, 'expected original two-model seal')
    request_path = Path(seal['request']).resolve(strict=True)
    require(request_path.is_relative_to(exchange), 'request outside exchange')
    require(sha(request_path.read_bytes()) == seal['request_sha256'], 'request hash mismatch')
    request = load_request(request_path)
    generators = request['generators']
    if ordered:
        run = methods/'output/runs/investment'/request['valuation_date']/request['batch_id']
        require(seal['task_id'] in {t['task_id'] for t in request['tasks']}, 'invalid ordered task')
        binding = ordered_binding(run, request, request_path.read_bytes(), seal['task_id'], methods)
        require(all(seal[k] == v for k,v in binding.items()), 'ordered seal plan or fallback mismatch')
        plan = read(run/'framework-snapshot/execution-plan.json')
        if 'synthesis' in plan:
            private = run/'execution'/seal['task_id']/'synthesis'
            require(path.resolve(strict=True).parent in (private/'sealed', private/'candidate-sealed')
                    and path.name == f"{run.name}-{seal['task_id']}.json",
                    'synthesis base is private and cannot be published as a pair')
        generators = ['codex', 'dsh' if binding['quota_fallback'] else 'grok']
    else:
        require(seal['schema_version'] == seal_schema(request, methods), 'base seal/request version mismatch')
    require(request['batch_id'] == seal['batch_id'], 'batch mismatch')
    task = next((t for t in request['tasks'] if t['task_id'] == seal['task_id']), None)
    require(task is not None, 'task not in request')
    require(task['data_pack_meta'].get('research_trigger', {}).get('event_key') == seal['event_key'],
            'trigger mismatch')
    require(sorted(item['generator'] for item in seal['results']) == sorted(generators),
            'provider set mismatch')
    documents, provider_entries = _load_receipts(seal, request, request_path, task, methods)
    if ordered:
        verify_ordered_receipts(run, seal, provider_entries, methods, request_path)
    return dict(seal=seal, request=request, task=task, documents=documents, path=path,
                entries=provider_entries, base_sha256=sha(path.read_bytes()), request_path=request_path,
                round_path=path)


def _load_receipts(seal, request, request_path, task, methods):
    documents, provider_entries = {}, {}
    for item in seal['results']:
        fields(item, {'generator', 'manifest', 'manifest_sha256', 'actual_model'}, 'provider')
        manifest = _contained_path(methods, item['manifest'], 'manifest')
        require(sha(manifest.read_bytes()) == item['manifest_sha256'], 'manifest hash mismatch')
        entries = [e for e in load_results(manifest, request_path, methods, grok_supplement=item['generator']=='grok')['results']
                   if e['task_id'] == task['task_id'] and e['generator'] == item['generator']]
        require(len(entries) == 1, 'provider entry missing or duplicated')
        entry = entries[0]
        provider_entries[item['generator']] = entry
        if 'brief' in entry:
            require(seal['schema_version'] == ORDERED_SEAL and item['generator'] == 'grok',
                    'only an ordered Grok opinion may supplement the base report')
        elif entry['status'] == 'completed':
            _, report = _artifact(entry['report'], methods, 'report')
            zero = _report_sections(report)[0]
            require(request['batch_id'] in zero and task['data_pack']['sha256'] in zero,
                    'report input binding missing')
            _, price = _artifact(entry['price_map'], methods, 'price map')
            documents[item['generator']] = _strict_json(price, 'price map')
    return documents, provider_entries
