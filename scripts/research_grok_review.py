"""Route independent third opinions and bind their field prices to the base seal."""
import argparse
from collections import Counter
from datetime import date
from decimal import Decimal
import json
import os
import tempfile
from pathlib import Path
import re

try:
    from . import research_quote_review, research_runtime
    from . import research_base_seal as seals
    from .research_exchange import _artifact, _contained_path, _strict_json, _report_sections, load_results
    from .stock_price_map import validate_t1_delivery
except ImportError:
    import research_quote_review, research_runtime
    import research_base_seal as seals
    from research_exchange import _artifact, _contained_path, _strict_json, _report_sections, load_results
    from stock_price_map import validate_t1_delivery

ROOT = Path(__file__).resolve().parents[1]
LEGACY_POLICY = 'base-divergence/v1'
PRICE_POLICY_V2 = 'base-divergence/v2'
POLICY = 'base-divergence/v3'
PRICING = 'triggered-quotes/v1'
PRICING_SEAL = 'research-sealed-grok-pricing/v1'
GAP_THRESHOLDS_PCT = {
    PRICE_POLICY_V2: {'p1': 10, 't1': 10},
    POLICY: {'p1': 15, 't1': 20},
}
SEATS = ('codex', 'dsh')
GROK_PAIR = ('codex', 'grok')
DSH_PRICING_SEAL = 'research-sealed-dsh-pricing/v1'
P1_GAP_QUESTION = '从原件复算P1折扣链，量化最影响报价的假设与反证。'
T1_GAP_QUESTION = '从原件独立计算T1复核起点，说明影响报价的假设、依据与敏感性。'
QUESTIONS = {
    'p1_gap_gt_10pct': P1_GAP_QUESTION,
    't1_gap_gt_10pct': T1_GAP_QUESTION,
    'p1_gap_gt_15pct': P1_GAP_QUESTION,
    't1_gap_gt_20pct': T1_GAP_QUESTION,
    'p1_cross': '核定冻结收盘与独立P1触及条件，区分观察价和首笔资格。',
    't1_cross': '独立计算持有回报复核起点，说明冻结收盘是否触及T1。',
    'entry_conflict': '核验决定首笔资格的证据、适用性及解除条件。',
    'add_conflict': '核验追加资格和独立阻断条件。',
    'holding_conflict': '核验存量持有逻辑、复评依据以及反证。',
    't1_withheld_vs_quoted': '核验持有回报与经营证据是否足以支持数字T1，列明原始依据。',
    'p1_withheld_vs_quoted': '核实正式估值所需的输入是否足以支持P1，并明确缺口。',
}


def price(value):
    if type(value) not in (float, int, Decimal):
        return None
    number = Decimal(str(value))
    return number if number.is_finite() and number > 0 else None


def frozen_close(context):
    task = context['task']
    _, raw = _artifact(task['data_pack'], context['request_path'].parent, 'market pack')
    lines = re.findall(r'^- 最新收盘(?:（未复权）)?[:：]([^\n]*)', raw.decode(), re.M)
    market = task['data_pack_meta'].get('market_data')

    def day(value):
        if not re.fullmatch(r'\d{8}|\d{4}-\d{2}-\d{2}', value):
            raise ValueError('invalid frozen market date')
        compact = value.replace('-', '')
        result = date.fromisoformat(f'{compact[:4]}-{compact[4:6]}-{compact[6:]}')
        if result.isoformat() > context['request']['valuation_date']:
            raise ValueError('future market close')
        return result.isoformat()

    close = trade_day = None
    if 'market_data' in task['data_pack_meta']:
        if not isinstance(market, dict) or not isinstance(market.get('latest'), dict):
            raise ValueError('invalid structured market close')
        close = price(market['latest'].get('close'))
        if close is None or not isinstance(market.get('trade_date'), str):
            raise ValueError('invalid structured market close')
        trade_day = day(market['trade_date'])
    if lines:
        number = r'(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?'
        if len(lines) == 1 and close is None and re.fullmatch(number, lines[0].strip()):
            return None, None  # Older undated display cannot be used for a price crossing.
        match = re.fullmatch(rf'\s*({number})\s*\(([\d-]+)\)\s*', lines[0])
        if len(lines) != 1 or not match:
            raise ValueError('ambiguous frozen market close')
        shown = price(Decimal(match[1].replace(',', '')))
        shown_day = day(match[2])
        if shown is None or (close is not None and
                (trade_day != shown_day or close.quantize(shown) != shown)):
            raise ValueError('inconsistent frozen market close')
        if close is None:
            close, trade_day = shown, shown_day
    return (float(close) if close is not None else None), trade_day


def opinion(doc, entry=None):
    pm = doc['price_map']
    try:
        t1 = validate_t1_delivery(doc)
    except ValueError:
        t1 = None  # Historical free text has no unique v1 comparison rule.
    purpose = (entry or {}).get('t1_review')
    t1 = research_quote_review.eligible_t1(t1, purpose)
    return dict(**({'t1_review': purpose} if purpose is not None else {}), mode=pm['mode'], v50=(pm.get('v50') or {}).get('base'),
                p1=(pm.get('p1') or {}).get('base'), p1_quotes=pm.get('p1'),
                t1=float(t1) if t1 is not None else None,
                t1_condition=(pm.get('t1') or {}).get('price_condition'),
                controls={k: v['status'] for k, v in doc.get('research_controls', {}).items()})


def _decide_v1(opinions, close):
    """Reproduce decisions and recoveries for frozen v1 plans."""
    reasons, gaps = [], []
    if set(opinions) != set(SEATS):
        return dict(status='incomplete_pair', reasons=[], gaps=['missing_accepted_seat'])
    a, b = (opinions[g] for g in SEATS)
    p, q = price(a['p1']), price(b['p1'])
    current = price(close)
    spread = None
    if p is not None and q is not None:
        low, high = sorted((p, q))
        spread = float((high/low - 1) * 100)
        if high > low * Decimal('1.10'):
            reasons.append('p1_gap_gt_10pct')
        if current is not None and low < current <= high:
            reasons.append('p1_cross')
    else:
        gaps.append('p1_base')
    t, u = price(a['t1']), price(b['t1'])
    if t is None or u is None:
        gaps.append('t1_numeric')
    elif current is not None and min(t, u) <= current < max(t, u):
        reasons.append('t1_cross')
    if current is None:
        gaps.append('frozen_close')
    for scope in ('entry', 'add', 'holding'):
        states = {side['controls'].get(scope) for side in (a, b)}
        if 'unknown' in states or None in states:
            gaps.append(scope)
        elif len(states) == 2:
            reasons.append(scope + '_conflict')
    if any(side['mode'] in ('rejected', 'unavailable', 'frozen') and side['p1_quotes'] is None
           and any(price(v) is not None for v in (other['p1_quotes'] or {}).values()) for side, other in ((a, b), (b, a))):
        reasons.append('p1_withheld_vs_quoted')
    if any(side['t1_condition'] in ('当前不适用', '本轮不提供T1报价') and price(other['t1']) is not None
           for side, other in ((a, b), (b, a))):
        reasons.append('t1_withheld_vs_quoted')
    return dict(status='triggered' if reasons else 'skipped', reasons=reasons,
                gaps=gaps, p1_spread_pct=spread)


def decide(opinions, policy=POLICY, seats=SEATS):
    """Compare accepted P1 and T1 quotes; the frozen close and controls are irrelevant."""
    if policy not in GAP_THRESHOLDS_PCT:
        raise ValueError('unsupported third-opinion routing policy')
    if set(opinions) != set(seats):
        return dict(status='incomplete_pair', reasons=[], gaps=['missing_accepted_seat'])

    reasons, gaps, spreads = [], [], {}
    for field, threshold in GAP_THRESHOLDS_PCT[policy].items():
        values, availability = [], []
        for seat in seats:
            side = opinions[seat]
            value = price(side[field])
            if value is not None:
                values.append(value)
                availability.append('quoted')
            elif field == 'p1':
                # In a validated map, null is an explicit no-quote. An interval
                # without a base is still a quote, but has no comparable point.
                availability.append('withheld' if side['p1_quotes'] is None else 'quoted')
            else:
                condition = ''.join((side['t1_condition'] or '').split())
                availability.append('withheld' if condition in ('当前不适用', '本轮不提供T1报价') else 'unknown')

        spread = None
        if len(values) == 2:
            low, high = sorted(values)
            spread = float((high / low - 1) * 100)
            if high * 100 > low * (100 + threshold):
                reasons.append(f'{field}_gap_gt_{threshold}pct')
        elif set(availability) == {'quoted', 'withheld'}:
            reasons.append(field + '_withheld_vs_quoted')
        elif availability != ['withheld', 'withheld']:
            gaps.append('p1_base' if field == 'p1' else 't1_numeric')
        spreads[field + '_spread_pct'] = spread
    return dict(status='triggered' if reasons else 'skipped', reasons=reasons, gaps=gaps, **spreads)


def _corrected_pair(seal):
    return (seal['schema_version'] == 'research-sealed-recovery/v1'
            and seal.get('recovered_generators') == ['grok'] and 'execution_plan_sha256' in seal)


def decision(context, policy=POLICY):
    if set(context['request']['generators']) != set(SEATS):
        raise ValueError('routing requires the formal Codex and DSH pair')
    opinions = {g: opinion(doc, context['entries'][g]) for g, doc in context['documents'].items()}
    routing = {seat: dict(side, t1=side['t1_review']['value']) if 't1_review' in side else side
               for seat, side in opinions.items()}
    ordered = context['seal']['schema_version'] == seals.ORDERED_SEAL or _corrected_pair(context['seal'])
    seats = GROK_PAIR if ordered and not context['seal']['quota_fallback'] else SEATS
    if policy == LEGACY_POLICY:
        close, trade_day = frozen_close(context)
        result = dict(close=close, trade_date=trade_day, opinions=opinions, **_decide_v1(routing, close))
    else:
        result = dict(opinions=opinions, **decide(routing, policy, seats))
    return dict(policy=policy, task_id=context['task']['task_id'], name=context['task']['name'],
                batch_id=context['request']['batch_id'], valuation_date=context['request']['valuation_date'],
                seal_sha256=context['base_sha256'], request_sha256=context['seal']['request_sha256'],
                pack_sha256=context['task']['data_pack']['sha256'], price_map_sha256={
                    g:e['price_map']['sha256'] for g,e in context['entries'].items() if e['status']=='completed' and 'brief' not in e},
                **result)


def route_file(run, task_id, third='grok'):
    return run / 'execution' / task_id / f'{third}-review-route.json'


def current_route_file(run, task_id, third='grok'):
    original = route_file(run, task_id, third)
    recovered = original.with_name(f'{third}-review-recovered-route.json')
    return recovered if recovered.exists() else original


def record(path, value):
    raw = (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+'\n').encode()
    # Publish complete bytes once, including when a previous process crashed.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(raw)
        tmp.flush()
        os.fsync(tmp.fileno())
    try:
        try:
            os.link(tmp.name, path)
        except FileExistsError:
            if path.is_symlink() or path.read_bytes() != raw:
                raise ValueError('existing review record differs')
    finally:
        Path(tmp.name).unlink()


def live_route(path, run, request, task_id, methods):
    # Queue seals (including candidate research) may use a custom state root.
    # Resolve from the hash-bound plan, never from a mutable routing receipt.
    if __package__:
        from .research_runner import execution_profile
    else:
        from research_runner import execution_profile
    run = Path(run).resolve(strict=True)
    methods = Path(methods).resolve(strict=True)
    raw = (run/'request.json').read_bytes()
    profile = execution_profile(run, request, raw, 'grok')
    # Unversioned profiles previously used the 10% / 10% price policy.
    policy = profile.get('tools', {}).get('routing', PRICE_POLICY_V2)
    seal = seals.read(path)
    if not isinstance(seal, dict) or not isinstance(seal.get('request'), str):
        raise ValueError('invalid third-opinion routing seal')
    if seal.get('schema_version') == 'research-sealed-recovery/v1':
        original = seals.read(route_file(run, task_id, 'dsh' if _corrected_pair(seal) else 'grok'))
        request_path = Path(seal['request'])
        if request_path.parent.parent.name != 'requests':
            raise ValueError('recovery parent request outside original exchange requests')
        context = seals.load_base(path, methods, request_path.parents[2])
        if (not isinstance(original, dict) or original.get('status') != 'incomplete_pair'
                or original.get('seal_path') != str(context['round_path'])
                or original != live_route(context['round_path'], run, request, task_id, methods)):
            raise ValueError('Grok recovery must complete the original routed pair')
        return dict(decision(context, policy), seal_path=str(path.resolve()))
    if (path.name != f"{request['batch_id']}-{task_id}.json" or path.parent.name not in ('candidate-sealed', 'sealed')
            or seal.get('batch_id') != request['batch_id'] or seal.get('task_id') != task_id):
        raise ValueError('third-opinion routing seal identity mismatch')
    request_path = Path(seal['request'])
    context = seals.load_original_base(path, methods, request_path.parent)
    if context['request'] != request or seals.sha(raw) != seal['request_sha256']:
        raise ValueError('third-opinion routing request mismatch')
    for item in seal['results']:
        parent = run/'execution'/task_id/item['generator']
        manifest = _contained_path(methods, item['manifest'], 'routing manifest')
        if manifest not in (parent/'queue-result.json', parent/'retry-1/queue-result.json'):
            raise ValueError('third-opinion routing requires same-run queue manifests')
    return dict(decision(context, policy), seal_path=str(path.resolve()))


def verify_trigger(run, request, task_id, methods, third='grok'):
    route = seals.read(current_route_file(run, task_id, third))
    if (not isinstance(route, dict) or route.get('status') != 'triggered'
            or set(route.get('opinions', {})) != set(GROK_PAIR if third == 'dsh' else SEATS)
            or not isinstance(route.get('seal_path'), str)
            or live_route(Path(route['seal_path']), run, request, task_id, methods) != route):
        raise ValueError(f'{third} requires a verified divergent base pair')
    return route


def field_prices(route, supplement):
    """Only real point quotes in a triggered field may change its formal price."""
    updates = {}
    for field, threshold in GAP_THRESHOLDS_PCT[POLICY].items():
        gap = f'{field}_gap_gt_{threshold}pct'
        withheld = field + '_withheld_vs_quoted'
        reason = next((r for r in route['reasons'] if r in (gap, withheld)), None)
        if not reason or price(supplement[field]) is None:
            continue
        quotes = {s: route['opinions'][s][field] for s in SEATS}
        quotes['grok'] = supplement[field]
        numbers = sorted(n for value in quotes.values() if (n := price(value)) is not None)
        if reason == gap and len(numbers) == 3:
            method, value = 'median', numbers[1]
        elif reason == withheld and len(numbers) == 2:
            method, value = 'mean', sum(numbers) / 2
        else:
            continue
        updates[field] = dict(reason=reason, method=method, quotes=quotes, value=float(value))
    return updates


def third_provider(route):
    pair = set(route['opinions'])
    if pair == set(GROK_PAIR):
        return 'dsh'
    if pair == set(SEATS):
        return 'grok'
    raise ValueError('third opinion requires a complete base pair')


def reviewed_prices(route, entry, supplement, parent, methods, request_path, folder, reviewer, model_options=None):
    third = third_provider(route)
    if entry.get('generator', third) != third:
        raise ValueError('third opinion duplicates a base provider')
    sides = {**route['opinions'], third: supplement}
    fields = {f: research_quote_review.observations(sides, f) for f in ('p1', 't1')}
    disputed = {f: rows for f, rows in fields.items() if research_quote_review.needs_review(rows)}
    if not disputed:
        return research_quote_review.aggregate(fields, {})
    if seals.read(parent)['schema_version'] == 'research-sealed-recovery/v1':
        base = seals.load_base(parent, methods, request_path.parents[2])
    else:
        base = seals.load_original_base(parent, methods, request_path.parent)
    entries = {**base['entries'], third: entry}
    reports = {}
    for seat, item in entries.items():
        _, raw = _artifact(item['report'], methods, seat + ' review source')
        reports[seat] = '\n'.join(_report_sections(raw).values())
    binding = dict(base=route['seal_sha256'], reports={s: item['report']['sha256'] for s, item in entries.items()},
                   reviewer=dict(generator='codex', main=model_options), fields=disputed)
    path = folder / 'runner' / 'field-review.json'
    if reviewer and not path.exists():
        reviews = research_quote_review.adjudicate(disputed, reports, *reviewer, model_options=model_options)
        record(path, dict(binding=binding, reviews=reviews))
    if path.is_symlink():
        raise ValueError('invalid field review path')
    result = seals.read(path)
    if result.get('binding') != binding:
        raise ValueError('field review input mismatch')
    reviews = result.get('reviews')
    if not isinstance(reviews, dict) or reviews.keys() != disputed.keys():
        raise ValueError('field review coverage mismatch')
    for field, decision in reviews.items():
        if (isinstance(decision, dict) and set(decision) == {'supported', 'error'}
                and decision['supported'] == [] and isinstance(decision['error'], str) and decision['error']):
            continue
        research_quote_review.validate_review({field: decision}, {field: disputed[field]}, reports)
    return research_quote_review.aggregate(fields, reviews)


def _pricing_parent_allowed(parent, methods, request_path, directed_exchange):
    if parent.parent in (methods/'output/research_queue/sealed', methods/'output/research_queue/candidate-sealed'):
        return True
    # A directed manual batch retains its original paths and hashes. It must
    # never enter the scheduled consumer or implicitly enable rehearsal queues.
    if directed_exchange is None or parent.parent.name != 'candidate-sealed':
        return False
    batch = parent.parent.parent
    if batch.parent != methods/'output' or not batch.name.startswith('manual-research-'):
        return False
    request = seals.read(request_path)
    if len(request['tasks']) != 1 or request['tasks'][0]['sources'] != ['research_candidate']:
        return False
    task = request['tasks'][0]
    expected = batch/'inputs'/task['code']/'exchange'
    return (Path(directed_exchange).resolve(strict=True) == expected
            and request_path.resolve(strict=True) == expected/'requests'/request['batch_id']/'request.json'
            and parent == parent.resolve(strict=True)
            and parent.name == f"{request['batch_id']}-{task['task_id']}.json")


def verified_supplement(run, methods, route, request_path, descriptor, third):
    """Check the third opinion before either numeric aggregation or GPT review."""
    if __package__:
        from .research_runner import execution_profile, snapshot_hashes, verify_dsh_correction, verify_dsh_continuation
        from .research_shared_evidence import regular_bytes
    else:
        from research_runner import execution_profile, snapshot_hashes, verify_dsh_correction, verify_dsh_continuation
        from research_shared_evidence import regular_bytes
    request = seals.read(request_path)
    task_id = route['task_id']
    delivery_profile = execution_profile(run, request, request_path.read_bytes(), third)
    folder = run/'execution'/task_id/third
    manifest, _ = _artifact(descriptor, methods, 'supplemental pricing manifest')
    recovered = (third == 'dsh' and route.get('policy') == research_runtime.BRIEF
                 and manifest == folder/'retry-1/receipt-recovery/queue-result.json')
    note_recovery = (third == 'dsh' and route.get('policy') == research_runtime.BRIEF
                     and manifest == folder/'note-recovery/queue-result.json')
    continued = (third == 'dsh' and route.get('policy') == research_runtime.BRIEF
                 and manifest == folder/'retry-1/continuation/queue-result.json')
    if not (recovered or note_recovery or continued) and manifest not in (folder/'queue-result.json', folder/'retry-1/queue-result.json'):
        raise ValueError('supplemental pricing manifest outside this attempt')
    accepted = manifest.with_name('accepted.json')
    entries = seals.load_results(manifest, request_path, methods, grok_supplement=third == 'grok')['results']
    if (accepted.is_symlink() or len(entries) != 1
            or seals.load_results(accepted, request_path, methods, grok_supplement=third == 'grok')['results'] != entries
            or entries[0]['task_id'] != task_id or entries[0]['generator'] != third
            or entries[0]['status'] != 'completed' or (note_recovery and 'brief' not in entries[0])):
        raise ValueError('supplemental pricing requires a matching accepted terminal delivery')
    process = _strict_json(regular_bytes(manifest.parent, 'process.json'), 'supplemental pricing execution')
    dependency_raw = regular_bytes(folder, 'runner/evidence-dependency.json')
    dependency = _strict_json(dependency_raw, 'supplemental evidence binding')
    plan = snapshot_hashes(run)[1]['execution_plan']['sha256']
    if (not isinstance(process, dict) or not isinstance(dependency, dict)
            or process.get('status') != 'completed' or process.get('exit_code') != 0
            or process.get('generator') != third or process.get('task_id') != task_id
            or process.get('execution_profile') != delivery_profile or process.get('execution_plan_sha256') != plan
            or process.get(third + '_route_seal_sha256') != route['seal_sha256']
            or process.get('shared_evidence_dependency_sha256') != seals.sha(dependency_raw)
            or dependency.get('task_id') != task_id or dependency.get('consumer_request_sha256') != route['request_sha256']):
        raise ValueError('third opinion not bound to the pricing plan, base seal and evidence')
    if third == 'dsh':
        if continued:
            verify_dsh_continuation(manifest.parent, request_path, entries[0], methods, process)
        verify_dsh_correction(manifest.parent, request_path, entries[0], methods, process, recovered=recovered)
    compatibility = _strict_json(regular_bytes(manifest.parent, 'runner/framework-compatibility.json'),
                                 'supplemental framework compatibility')
    if (not isinstance(compatibility, dict) or compatibility.get('schema_version') != 'stock-framework-compatibility/v1'
            or type(process.get('needs_review')) is not bool
            or compatibility.get('needs_review') is not process['needs_review']
            or compatibility.get('classification') != process.get('framework_compatibility')):
        raise ValueError('supplemental framework compatibility receipt mismatch')
    if process['needs_review']:
        # The completed report is archived for review. Only adopted methods can set formal prices.
        return None
    if (continued or note_recovery) and 'maintenance_review_sha256' in compatibility:
        review = regular_bytes(folder.parent/'synthesis', 'maintenance-review.json')
        if seals.sha(review) != compatibility['maintenance_review_sha256']:
            raise ValueError('recovery maintenance review changed')
    codex = folder.parent/'codex'
    source, _ = _artifact(dependency.get('accepted'), methods, 'accepted Codex evidence source')
    bundle, _ = _artifact(dependency.get('bundle'), methods, 'shared facts')
    original = load_results(source, request_path, methods)['results']
    if (source not in (codex/'accepted.json', codex/'retry-1/accepted.json')
            or bundle != source.parent/'runner/shared-evidence/bundle.json'
            or len(original) != 1 or original[0]['generator'] != 'codex' or original[0]['task_id'] != task_id
            or original[0]['status'] != 'completed' or original[0]['price_map']['sha256'] != route['price_map_sha256']['codex']):
        raise ValueError('supplemental facts do not match the accepted base Codex delivery')
    entry = entries[0]
    return entry, manifest, accepted, plan, dependency, process


def pricing_record(run, methods, route, request_path, descriptor, *, reviewer=None, replay=False,
                   directed_exchange=None):
    """Build the same publication proof on dispatch and consumption."""
    if __package__:
        from .research_runner import execution_profile
    else:
        from research_runner import execution_profile
    request = seals.read(request_path)
    profile = execution_profile(run, request, request_path.read_bytes(), 'grok')
    pricing = profile.get('tools', {}).get('pricing')
    if replay:
        # Only the explicit, separately stored historical overlay calls this path.
        pricing = research_quote_review.POLICY
    if pricing not in (PRICING, research_quote_review.POLICY):
        return None
    parent = Path(route['seal_path'])
    if not _pricing_parent_allowed(parent, methods, request_path, directed_exchange):
        return None
    seal = seals.read(parent)
    task_id = route['task_id']
    third = third_provider(route)
    if third == 'dsh' and (replay or (seal['schema_version'] != seals.ORDERED_SEAL and not _corrected_pair(seal))
                           or seal['quota_fallback']):
        raise ValueError('DSH review requires a Codex/Grok base')
    verified = verified_supplement(run, methods, route, request_path, descriptor, third)
    if verified is None:
        return None
    entry, manifest, accepted, plan, dependency, _ = verified
    _, raw = _artifact(entry['price_map'], methods, 'accepted supplemental prices')
    supplement = opinion(_strict_json(raw, 'accepted supplemental prices'), entry)
    if replay and any(price(side[f]) is None for side in (*route['opinions'].values(), supplement)
                      for f in ('p1', 't1')):
        raise ValueError('historical median replay requires three accepted points per field')
    if pricing == PRICING:
        fields = field_prices(route, supplement)
    else:
        model_options = execution_profile(run, request, request_path.read_bytes(), 'codex')['models']['main']
        fields = reviewed_prices(route, entry, supplement, parent, methods, request_path, manifest.parent,
                                 reviewer, model_options=model_options)
    if not fields:
        return None
    return dict(schema_version=DSH_PRICING_SEAL if third == 'dsh' else PRICING_SEAL, pricing=pricing,
                **{key: seal[key] for key in ('task_id', 'batch_id', 'event_key', 'request', 'request_sha256', 'budget_date')},
                base_seal=dict(path=str(parent.relative_to(methods)), sha256=route['seal_sha256']),
                route_sha256=seals.sha(current_route_file(run, task_id, third).read_bytes()),
                accepted_sha256=seals.sha(accepted.read_bytes()), manifest=descriptor,
                execution_plan_sha256=plan, shared_facts=dependency['bundle'],
                report=entry['report'], price_map=entry['price_map'], fields=fields)


def load_pricing(path, methods, exchange):
    methods = Path(methods).resolve()
    wrapper = seals.read(path)
    parent, raw = _artifact(wrapper['base_seal'], methods, 'supplemental pricing parent')
    base = _strict_json(raw, 'supplemental pricing parent')
    task_id = base['task_id']
    third = 'dsh' if wrapper['schema_version'] == DSH_PRICING_SEAL else 'grok'
    allowed = (seals.ORDERED_SEAL,) if third == 'dsh' else ('research-sealed/v2', 'research-sealed-recovery/v1')
    if (Path(path).resolve() != parent.with_stem(parent.stem + f'-{third}-pricing')
            or (base['schema_version'] not in allowed and not (third == 'dsh' and _corrected_pair(base)))):
        raise ValueError('invalid supplemental pricing seal lineage')
    request_path = Path(base['request']).resolve(strict=True)
    if not request_path.is_relative_to(Path(exchange).resolve()):
        raise ValueError('supplemental pricing request outside exchange')
    if not _pricing_parent_allowed(parent, methods, request_path, exchange):
        raise ValueError('invalid supplemental pricing seal lineage')
    request = seals.read(request_path)
    run = methods/'output/runs/investment'/request['valuation_date']/request['batch_id']
    route = verify_trigger(run, request, task_id, methods, third)
    if (route['seal_path'] != str(parent) or
            pricing_record(run, methods, route, request_path, wrapper['manifest'], directed_exchange=exchange) != wrapper):
        raise ValueError('supplemental pricing seal differs from accepted delivery or frozen plan')
    return parent, wrapper


def replay_record(base_path, methods, exchange):
    """Reprice same-batch accepted point quotes, without altering the frozen plan."""
    methods = Path(methods).resolve(strict=True)
    base_path = Path(base_path).resolve(strict=True)
    if base_path.parent != methods/'output/research_queue/sealed':
        raise ValueError('historical repricing requires a formal base seal')
    base = seals.load_base(base_path, methods, exchange)
    request, task_id = base['request'], base['task']['task_id']
    run = methods/'output/runs/investment'/request['valuation_date']/request['batch_id']
    route = verify_trigger(run, request, task_id, methods)
    if Path(route['seal_path']) != base_path:
        raise ValueError('historical route does not bind this base')
    comparison_path = route_file(run, task_id).with_name('grok-review-comparison.json')
    comparison = seals.read(comparison_path)
    proof = pricing_record(run, methods, route, base['request_path'], comparison['manifest'], replay=True)
    if not proof or any(v['method'] != 'median' for v in proof['fields'].values()):
        raise ValueError('historical median replay requires three accepted points per field')
    parent = base_path
    previous = base_path.with_stem(base_path.stem + '-grok-pricing')
    if previous.exists():
        load_pricing(previous, methods, exchange)
        parent = previous
    return dict(proof, schema_version='research-price-replay/v1',
                research_base=proof['base_seal'],
                base_seal=dict(path=parent.relative_to(methods).as_posix(), sha256=seals.sha(parent.read_bytes())))


def load_replay(path, methods, exchange):
    methods = Path(methods).resolve(strict=True)
    path = Path(path).resolve(strict=True)
    if path.parent != methods/'output/price-map-replay':
        raise ValueError('historical replay is only for explicit directed publication')
    wrapper = seals.read(path)
    base, _ = _artifact(wrapper['research_base'], methods, 'original research seal')
    if path.stem != base.stem + '-reviewed-replay' or replay_record(base, methods, exchange) != wrapper:
        raise ValueError('historical replay differs from accepted reports')
    parent, _ = _artifact(wrapper['base_seal'], methods, 'previous price publication')
    return parent, wrapper


def comparison(run, task_id, methods, receipt, request_path, *, reviewer=('codex', 300)):
    third = receipt['generator']
    route = verify_trigger(run, seals.read(request_path), task_id, methods, third)
    descriptor = dict(path=receipt['manifest'], sha256=receipt['manifest_sha256'])
    manifest, _ = _artifact(descriptor, methods, 'supplemental result manifest')
    entries = load_results(manifest, request_path, methods, grok_supplement=third == 'grok')['results']
    entry, = [e for e in entries if e['task_id'] == task_id and e['generator'] == third and e['status']=='completed']
    _, raw = _artifact(entry['price_map'], methods, 'supplemental price map')
    result = dict(policy=route['policy'], seal_sha256=route['seal_sha256'], reasons=route['reasons'],
                  formal_opinions=route['opinions'], supplement=opinion(_strict_json(raw,'supplemental quote'), entry),
                  report=entry['report'], price_map=entry['price_map'], manifest=descriptor,
                  formal_seats=list(GROK_PAIR if third == 'dsh' else SEATS))
    result[third + '_minus_formal'] = {}
    for key in ('v50', 'p1', 't1'):
        value = price(result['supplement'][key])
        result[third + '_minus_formal'][key] = {
            seat: float(value - price(base[key])) if value is not None and price(base[key]) is not None else None
            for seat, base in route['opinions'].items()}
    _, report = _artifact(entry['report'], methods, 'supplemental report')
    result['evidence_section'] = _report_sections(report)[0]
    path = route_file(run, task_id, third).with_name(f'{third}-review-comparison.json')
    pricing = pricing_record(run, methods, route, request_path, descriptor, reviewer=reviewer)
    if pricing:
        parent = Path(route['seal_path'])
        wrapper = parent.with_stem(parent.stem + f'-{third}-pricing')
        result['pricing_seal'] = str(wrapper)
        result['pricing_fields'] = pricing['fields']
        result['base_seats'] = result.pop('formal_seats')
    record(path, result)
    if pricing:
        record(wrapper, pricing)
    return str(path)


def replay(directory, methods, exchange):
    rows, errors, omitted, first_seal = [], [], Counter(), Counter()
    bases, wrappers = {}, {}
    for path in sorted(directory.glob('*.json')):
        try:
            seal = seals.read(path)
            kind = seal['schema_version']
            if kind == 'research-sealed-recovery/v1':
                base = seal['base_seal']['path']
                if base in wrappers:
                    raise ValueError('multiple recovery wrappers for one pair')
                wrappers[base] = path
            elif kind == seals.ORDERED_SEAL or (
                    kind == 'research-sealed/v2' and {r['generator'] for r in seal['results']} == set(SEATS)):
                if path.name != f"{seal['batch_id']}-{seal['task_id']}.json":
                    raise ValueError('noncanonical original seal filename')
                bases[path.relative_to(methods).as_posix()] = path
            else:
                omitted[kind] += 1
        except (ValueError, OSError, KeyError) as exc:
            errors.append(dict(path=str(path), error=str(exc)))
    for key, base in bases.items():
        path = wrappers.pop(key, base)
        try:
            original = decision(seals.load_original_base(base, methods, exchange))
            first_seal[original['status']] += 1
            latest = decision(seals.load_base(path, methods, exchange)) if path != base else original
            rows.append(dict(latest, seal=path.name, recovered=path!=base, first_seal_status=original['status']))
        except (ValueError, OSError, KeyError) as exc:
            errors.append(dict(path=str(path), error=str(exc)))
    status = Counter(row['status'] for row in rows)
    comparable = status['skipped'] + status['triggered']
    return dict(rounds=len(bases), pairs=comparable, status=dict(status), first_seal_status=dict(first_seal),
                triggered_pct_of_pairs=round(100*status['triggered']/comparable, 2) if comparable else None,
                reasons=dict(Counter(r for row in rows for r in row['reasons']).most_common()),
                excluded=dict(omitted), errors=errors, unmatched_recoveries=list(wrappers),
                rows=sorted(rows,key=lambda row:(row['valuation_date'],row['task_id'],row['batch_id'])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['replay'])
    parser.add_argument('--methods', type=Path, default=ROOT)
    parser.add_argument('--exchange', type=Path, default=ROOT.parent/'ai_investment/investment_rawdata/data_packs/research_exchange')
    parser.add_argument('--output', type=Path)
    args=parser.parse_args()
    methods=args.methods.resolve()
    data={group: replay(methods/'output/research_queue'/group, methods, args.exchange.resolve())
          for group in ('sealed','candidate-sealed')}
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        record(args.output, data)
    print(json.dumps({g:{k:v for k,v in d.items() if k!='rows'} for g,d in data.items()},ensure_ascii=False,indent=2))
    return int(any(d['errors'] or d['unmatched_recoveries'] for d in data.values()))


if __name__ == '__main__':
    raise SystemExit(main())
