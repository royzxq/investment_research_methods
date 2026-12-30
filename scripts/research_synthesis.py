"""One public GPT decision per stock. The original pair is an input, never a quote update."""
from pathlib import Path
import re

if __package__:
    from . import research_base_seal as seals, research_grok_review as routing, research_runtime
    from . import research_synthesis_review as panel, research_synthesis_report as report
    from . import research_acceptance, research_brief
    from .research_shared_evidence import regular_bytes
    from .research_exchange import _artifact, _strict_json
    from .stock_price_map import fields, require
else:
    import research_base_seal as seals, research_grok_review as routing, research_runtime
    import research_synthesis_review as panel, research_synthesis_report as report
    import research_acceptance, research_brief
    from research_shared_evidence import regular_bytes
    from research_exchange import _artifact, _strict_json
    from stock_price_map import fields, require

SCHEMA = 'research-sealed-synthesis/v1'
BRIEF_SCHEMA = 'research-sealed-synthesis/v2'
SCHEMAS = (SCHEMA, BRIEF_SCHEMA)
IDENTITY = ('task_id', 'batch_id', 'event_key', 'request', 'request_sha256', 'budget_date',
            'execution_plan_sha256')


def directory(run, task_id):
    return run/'execution'/task_id/'synthesis'


def _descriptor(path, methods):
    return dict(path=str(path.relative_to(methods)), sha256=seals.sha(path.read_bytes()))


def _base(path, methods, exchange):
    ctx = seals.load_original_base(path, methods, exchange)
    seal = ctx['seal']
    request = ctx['request']
    run = methods/'output/runs/investment'/request['valuation_date']/request['batch_id']
    require(seal['schema_version'] == seals.ORDERED_SEAL and 'codex' in ctx['documents']
            and len(ctx['entries']) == 2 and all(e['status'] == 'completed' for e in ctx['entries'].values()),
            'synthesis requires two accepted producers')
    # load_original_base already verified the plan via ordered_binding.
    _, raw = _artifact(dict(path='execution-plan.json', sha256=seal['execution_plan_sha256']),
                       run/'framework-snapshot', 'synthesis plan')
    plan = _strict_json(raw, 'synthesis plan')
    ctx['policy'] = plan.get('synthesis')
    # A replacement DSH already occupies the second seat. It has no third-party dispatch.
    ctx['triage'] = panel.SCHEMA if 'dsh' in ctx['entries'] else plan.get('triage', panel.SCHEMA)
    require(research_runtime.synthesis_enabled(plan), 'synthesis missing from frozen plan')
    for provider in seal['results']:
        process = seals.read((methods/provider['manifest']).with_name('process.json'))
        require(process.get('needs_review') is False, 'unadopted base research requires review')
        require(provider['actual_model'] == process.get('actual_model'), 'base model receipt mismatch')
    return ctx, run, plan['profiles']['codex']['models']['main']


def _inputs(entries, methods):
    reports, opinions = {}, {}
    for seat, entry in entries.items():
        if 'brief' in entry:
            _, raw = _artifact(entry['brief'], methods, 'panel note')
            note = _strict_json(raw, 'panel note')
            # The sealed loader already verified every ID against the frozen bundle.
            ids = {i for i in note['evidence'] if isinstance(i, str)}
            reports[seat] = research_brief.narrative(note) + '\n' + panel._json(
                dict(valuation=note['valuation'], evidence=research_brief.cited_evidence(note, ids),
                     checks=note['checks']))
            opinions[seat] = dict(role='brief', mode=note['mode'], valuation=note['valuation'])
            if 'resolution' in note:
                opinions[seat]['resolution'] = note['resolution']
            continue
        require('t1_review' in entry, 'synthesis requires an audited T1 disposition')
        _, raw = _artifact(entry['price_map'], methods, 'panel price map')
        doc = _strict_json(raw, 'panel price map')
        require(doc['meta']['schema_version'] == 'stock-research/v4', 'synthesis requires v4 research')
        reports[seat] = _artifact(entry['report'], methods, 'panel research')[1].decode()
        opinions[seat] = routing.opinion(doc, entry)
    return reports, opinions


def _route(ctx, run, methods, *, reviewer=None):
    """Freeze GPT's routing decision once. Numeric divergence remains an audit signal."""
    path = routing.route_file(run, ctx['task']['task_id'], 'dsh')
    seed = ctx['base_sha256']
    reports, opinions = _inputs(ctx['entries'], methods)
    receipt = directory(run, ctx['task']['task_id'])/'triage.json'
    labels = panel.aliases(reports, seed)
    require(not path.is_symlink() and not receipt.is_symlink(), 'invalid synthesis route')
    saved = seals.read(path) if path.exists() else None
    reuse = receipt.exists()
    if reuse:
        record = seals.read(receipt)
        fields(record, {'aliases', 'review'}, 'synthesis triage receipt')
        require(record['aliases'] == labels, 'synthesis triage seat mismatch')
        review = record['review']
    else:
        require(reviewer is not None and not path.exists(), 'missing synthesis review')
        review = panel.review(reports, opinions, seed, *reviewer, usage_dir=receipt.parent,
                              focused=ctx['triage'] == research_runtime.FOCUSED_REVIEW)
    panel.validate(review, reports, opinions, seed)
    require(review['schema_version'] == ctx['triage'], 'wrong synthesis triage version')
    if not reuse:
        routing.record(receipt, dict(aliases=labels, review=review))
    triggered = review['mode'] != 'none'
    require(not triggered or 'dsh' not in opinions, 'fallback DSH cannot also act as a third seat')
    signals = routing.decision(ctx)
    if any('brief' in e for e in ctx['entries'].values()):
        signals.update(status='not_applicable', reasons=[], gaps=[], opinions=opinions)
    decision = dict(signals, policy=ctx['policy'], price_signal=signals['status'],
                    status='triggered' if triggered else 'skipped', review=review,
                    triage=_descriptor(receipt, methods), seal_path=str(ctx['path']))
    if saved is None:
        require(reviewer is not None, 'missing synthesis review')
        routing.record(path, decision)
    else:
        require(saved == decision, 'synthesis review no longer matches base results')
    return decision


def verify_trigger(run, request, task_id, methods):
    """No interactive/user-supplied question can stand in for a recorded GPT review."""
    path = routing.route_file(run, task_id, 'dsh')
    saved = seals.read(path)
    parent = Path(saved['seal_path'])
    private = directory(run, task_id)
    require(parent.parent in (private/'sealed', private/'candidate-sealed')
            and parent.name == f'{run.name}-{task_id}.json', 'wrong private base')
    ctx, verified_run, _ = _base(parent, methods, Path(seals.read(parent)['request']).parent)
    require(verified_run == run and ctx['request'] == request and ctx['task']['task_id'] == task_id,
            'synthesis task mismatch')
    decision = _route(ctx, run, methods)
    require(decision['status'] == 'triggered', 'DSH requires a verified GPT question')
    return decision


def _r14_files(methods, task, cutoff, reports, aliases, entries=None):
    """Carry over cited text, never arbitrary files or another security's workspace."""
    scope = re.compile(
        rf'output/(?:runs/investment/[^/]+/[^/]+/execution/{re.escape(task)}/'
        rf'|stock-research-{re.escape(task)}-[^/]+/)')
    files, index = {}, []
    for label, seat in aliases.items():
        entry = (entries or {}).get(seat, {})
        if 'brief' in entry:
            path, raw = _artifact(entry['brief'], methods, 'brief attachments')
            workspace = path.parents[1]
            if seat == 'grok':
                workspace /= 'stock-workspace'
            for source in _strict_json(raw, 'note')['evidence']:
                if isinstance(source, str):
                    continue  # Already included in the shared bundle.
                digest = source['sha256']
                dest = 'evidence/r14/' + digest + '.txt'
                body = regular_bytes(workspace, source['path'])
                require(seals.sha(body) == digest, 'note evidence changed before synthesis')
                files[dest] = body
                index.append(dict(side=label, field='supplement', as_of=source['as_of'],
                                  quote=panel._blind(source['quote']), sha256=digest, path=dest))
            continue
        inputs = research_acceptance.extract(reports[seat])['r14']['inputs']
        for field, item in sorted(inputs.items()):
            for source in item['sources']:
                research_acceptance._source(source, root=methods, cutoff=cutoff)
                path, digest = source['path'], source['sha256']
                row = dict(side=label, field=field, as_of=source['as_of'], quote=panel._blind(source['quote']),
                           sha256=digest, path=None)
                # An older, out-of-scope path may justify an excerpt, never a full file transfer.
                if scope.match(path) and (path.endswith('.txt') or
                                          '/agent/evidence/' in path and path.endswith('.md')):
                    dest = 'evidence/r14/' + digest + '.txt'
                    if dest not in files:
                        body = regular_bytes(methods, path)
                        require(seals.sha(body) == digest, 'R14 source changed before synthesis')
                        files[dest] = body
                    row['path'] = dest
                index.append(row)
    files['evidence/r14/index.json'] = research_runtime.canonical_bytes(index)
    return files


def _peer_controls(reports, opinions, aliases):
    """Only exact, anonymous, active obligations from the sealed full panel."""
    peers = {}
    for side in sorted(aliases):
        seat = aliases[side]
        if opinions[seat].get('role') == 'brief':
            continue
        audit = report.runner.research_consistency.extract_audit(reports[seat])
        for rule in audit['constraints']:
            if (rule['status'] not in ('blocking', 'unknown') or rule in peers.values()
                    or rule['id'] == report.runner.research_consistency.PUBLICATION_PRICE_ID
                    or rule != panel._blind(rule) or re.search(
                        r'P[12]|T1|V50|股价|报价|目标价|买入价|卖出价|元/股|https?://|(?:[.]?[.]/|[A-Z]:\\)', panel._json(rule), re.I)):
                continue
            peers[f'peer-{len(peers)+1}'] = rule
    return peers


def _materials(ctx, run, methods, supplement):
    route = _route(ctx, run, methods)
    task = route['task_id']
    entries = dict(ctx['entries'])
    third = None
    if route['status'] == 'triggered':
        fields(supplement, {'generator','manifest','manifest_sha256','actual_model'}, 'synthesis supplement')
        require(supplement['generator'] == 'dsh', 'DSH review missing')
        descriptor = dict(path=supplement['manifest'], sha256=supplement['manifest_sha256'])
        result = routing.verified_supplement(run, methods, route, ctx['request_path'], descriptor, 'dsh')
        require(result is not None, 'DSH review does not have an adopted framework')
        third, manifest, _, _, _, process = result
        require(supplement['actual_model'] == process.get('actual_model'), 'DSH model receipt mismatch')
        require(seals.read(manifest.with_name('entry.json')) == third
                and process.get('synthesis_route_sha256') == seals.sha(routing.route_file(run, task, 'dsh').read_bytes()),
                'DSH opinion not bound to GPT assignment')
        entries['dsh'] = third
    else:
        require(supplement is None, 'unexpected third opinion')
    reports, opinions = _inputs(entries, methods)
    seed = ctx['base_sha256']
    aliases = panel.aliases(reports, seed)
    prompt = panel.final_prompt(reports, opinions, seed, route['review'])
    if 'control_reviews' in report.runner._verified_snapshot(run)[1]:
        peers = _peer_controls(reports, opinions, aliases)
        marker = report.preflight.SYNTHESIS_MARKER
        prompt = prompt.replace(marker, report.PEERS + panel._json(peers) + marker, 1)
    files = _r14_files(methods, task, ctx['request']['valuation_date'], reports, aliases, entries)
    review = directory(run, task)/'maintenance-review.json'
    if review.is_file():
        files['evidence/maintenance-review.json'] = regular_bytes(review.parent, review.name)
    return prompt, third, aliases, files


def _wrapper(ctx, run, methods, supplement, final):
    task = ctx['task']['task_id']
    prompt, third, aliases, files = _materials(ctx, run, methods, supplement)
    report.verify(run, methods, ctx['request'], task, final, prompt=prompt, attachments=files)
    extra = {}
    if ctx['policy'] == research_runtime.BRIEF:
        seats = dict(ctx['entries'], **({'dsh':third} if third else {}))
        extra['briefs'] = {k:e['brief'] for k,e in seats.items() if 'brief' in e}
    return dict(schema_version=BRIEF_SCHEMA if extra else SCHEMA, **extra, valuation_date=ctx['request']['valuation_date'],
                **{key: ctx['seal'][key] for key in IDENTITY},
                base_seal=_descriptor(ctx['path'], methods),
                route=_descriptor(routing.route_file(run, task, 'dsh'), methods),
                aliases=aliases, supplement=supplement, third_entry=third, final=final)


def load_synthesis(path, methods, exchange):
    """Read-only consumer entry. Rebuild the entire seal without invoking a model."""
    return _load_synthesis(path, methods, exchange, state_root=None)


def _load_synthesis(path, methods, exchange, *, state_root):
    methods, exchange = Path(methods).resolve(), Path(exchange).resolve()
    # Only the scheduler can supply an alternate root. Never infer it from the seal.
    queue = methods/'output/research_queue' if state_root is None else Path(state_root).resolve(strict=True)
    path = Path(path)
    require(not path.is_symlink(), 'invalid synthesis publication link')
    path = path.resolve(strict=True)
    require(path.parent in (queue/'sealed', queue/'candidate-sealed'),
            'invalid synthesis publication location')
    wrapper = seals.read(path)
    require(isinstance(wrapper, dict) and wrapper.get('schema_version') in SCHEMAS, 'invalid synthesis seal')
    parent, _ = _artifact(wrapper['base_seal'], methods, 'synthesis base')
    require(parent.name == path.name and parent.parent.name == path.parent.name,
            'synthesis identity or queue mismatch')
    ctx, run, _ = _base(parent, methods, exchange)
    expected = _wrapper(ctx, run, methods, wrapper['supplement'], wrapper['final'])
    require(research_runtime.canonical_bytes(expected) == research_runtime.canonical_bytes(wrapper),
            'synthesis evidence or final decision changed')
    return parent, expected


def execute(base, target, methods, exchange, cli, timeout, cancelled, dispatch, *, state_root=None):
    """Run in one scheduler slot, including the optional DSH call and final review."""
    if target.exists() or target.is_symlink():
        parent, result = _load_synthesis(target, methods, exchange, state_root=state_root)
        require(parent == base, 'existing synthesis belongs to a different round')
        return result
    ctx, run, model = _base(base, methods, exchange)
    task_id = ctx['task']['task_id']
    route = _route(ctx, run, methods, reviewer=(cli, timeout, cancelled, model))
    supplement = None
    if route['status'] == 'triggered':
        if cancelled.is_set():
            raise RuntimeError('cancelled before DSH review')
        status, supplement = dispatch()
        require(status == 'completed', 'requested DSH review failed; no synthesis published')
    if cancelled.is_set():
        raise RuntimeError('cancelled before final synthesis')
    prompt, _, _, files = _materials(ctx, run, methods, supplement)
    final = report.generate(run, methods, ctx['request'], task_id, prompt, cli, timeout, cancelled, model, files)
    # Reload the private receipts after model execution, not only before it.
    checked, _, _ = _base(base, methods, exchange)
    require(checked['base_sha256'] == ctx['base_sha256'], 'synthesis inputs changed during execution')
    wrapper = _wrapper(checked, run, methods, supplement, final)
    if cancelled.is_set():
        raise RuntimeError('cancelled before publishing synthesis')
    target.parent.mkdir(parents=True, exist_ok=True)
    routing.record(target, wrapper)
    return wrapper
