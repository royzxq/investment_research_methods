"""Read authenticated original and recovered stock research seals."""
from hashlib import sha256
from pathlib import Path
try:
    from .research_exchange import (_artifact, _contained_path, _strict_json, _report_sections,
                                    load_request, load_results, seal_schema)
    from .stock_price_map import fields, require
except ImportError:
    from research_exchange import (_artifact, _contained_path, _strict_json, _report_sections,
                                   load_request, load_results, seal_schema)
    from stock_price_map import fields, require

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
        recovered = load_original_base(recovery_path, methods, exchange)
        generators = verified['recovered_generators']
        require(set(generators) <= set(recovered['documents']), 'recovery opinions incomplete')
        require(not set(base['documents']) & set(generators), 'recovery replaced a completed opinion')
        return dict(base, seal=verified, path=path, base_sha256=sha(path.read_bytes()),
                    round_path=base_path, documents=dict(base['documents'], **{
                        g:recovered['documents'][g] for g in generators}),
                    entries=dict(base['entries'], **{g:recovered['entries'][g] for g in generators}))
    return load_original_base(path, methods, exchange)


def load_original_base(path, methods, exchange):
    """Read an original-format seal after the caller verifies its location."""
    seal = read(path)
    fields(seal, BASE_KEYS, 'base seal')
    require(seal['schema_version'] in {'research-sealed/v1', 'research-sealed/v2'}, 'expected original two-model seal')
    request_path = Path(seal['request']).resolve(strict=True)
    require(request_path.is_relative_to(exchange), 'request outside exchange')
    require(sha(request_path.read_bytes()) == seal['request_sha256'], 'request hash mismatch')
    request = load_request(request_path)
    require(seal['schema_version'] == seal_schema(request), 'base seal/request version mismatch')
    require(request['batch_id'] == seal['batch_id'], 'batch mismatch')
    task = next((t for t in request['tasks'] if t['task_id'] == seal['task_id']), None)
    require(task is not None, 'task not in request')
    require(task['data_pack_meta'].get('research_trigger', {}).get('event_key') == seal['event_key'],
            'trigger mismatch')
    require(sorted(item['generator'] for item in seal['results']) == sorted(request['generators']),
            'provider set mismatch')
    documents, provider_entries = {}, {}
    for item in seal['results']:
        fields(item, {'generator', 'manifest', 'manifest_sha256', 'actual_model'}, 'provider')
        manifest = _contained_path(methods, item['manifest'], 'manifest')
        require(sha(manifest.read_bytes()) == item['manifest_sha256'], 'manifest hash mismatch')
        entries = [e for e in load_results(manifest, request_path, methods)['results']
                   if e['task_id'] == task['task_id'] and e['generator'] == item['generator']]
        require(len(entries) == 1, 'provider entry missing or duplicated')
        entry = entries[0]
        provider_entries[item['generator']] = entry
        if entry['status'] == 'completed':
            _, report = _artifact(entry['report'], methods, 'report')
            zero = _report_sections(report)[0]
            require(request['batch_id'] in zero and task['data_pack']['sha256'] in zero,
                    'report input binding missing')
            _, price = _artifact(entry['price_map'], methods, 'price map')
            documents[item['generator']] = _strict_json(price, 'price map')
    return dict(seal=seal, request=request, task=task, documents=documents, path=path,
                entries=provider_entries, base_sha256=sha(path.read_bytes()), request_path=request_path,
                round_path=path)
