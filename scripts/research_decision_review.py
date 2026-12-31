"""Single-stock review of declared inputs. Never pick a rate, price, or trade.

Only the signed stock-decision-review method enables this requirement.
The report carries a separate worksheet. v4 price maps and v7 audit stay intact.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from datetime import datetime
from decimal import Decimal, DecimalException, localcontext
from pathlib import Path
from zoneinfo import ZoneInfo

try:
    from . import research_t1_selection as selection, research_t1_cash, research_discount_diagnostics
    from . import research_consistency as audit_rules
    from .stock_price_map import (fields, iso_date, no_duplicates, number, quantum, reject_constant,
                                  require, string, validate_t1_delivery)
except ImportError:
    import research_t1_selection as selection, research_t1_cash, research_discount_diagnostics
    import research_consistency as audit_rules
    from stock_price_map import (fields, iso_date, no_duplicates, number, quantum, reject_constant,
                                 require, string, validate_t1_delivery)

MARKER = b'<!-- stock-decision-review: v1 -->'
HOLDING_MARKER = b'<!-- stock-holding-disposition: v1 -->'
DISPOSITIONS = dict(normal='继续持有', review_required='复核持仓', unknown='补证后复核',
                    invalidated='持有逻辑失效，评估减仓或退出', exit_required='要求退出')
DISPOSITION_FIELDS = {'status', 'reason', 'thesis', 'evidence', 'reduce_if', 'exit_if', 'next_review', 'counterevidence'}
PREFLIGHT_MARKER = b'<!-- stock-delivery-preflight: v1 -->'
NUMERIC_MARKER = b'<!-- stock-numeric-review: v1 -->'
CLAIMS_MARKER = b'<!-- stock-t1-claims: v1 -->'
FENCE = '```stock-review-v1'
START, END = '<stock_control_inputs>', '</stock_control_inputs>'


def controls(task):
    """Project frozen active claims, not prior prices, producer opinions or portfolio decisions."""
    trigger = task['data_pack_meta'].get('research_trigger') or {}
    grouped = {}
    for source, event in (trigger.get('evidence') or {}).items():
        prior = event.get('holding_controls') if isinstance(event, dict) else None
        if not prior:
            continue
        require(isinstance(prior, dict), 'invalid holding_controls')
        if 'constraints' not in prior and 'schema_version' not in prior:
            continue  # Historical trigger notes without a scoped control contract.
        require(prior.get('schema_version', 'research-controls/v1') == 'research-controls/v1'
                and isinstance(prior.get('constraints'), list), 'unsupported holding_controls')
        digest = (prior.get('evidence_ref') or {}).get('sha256')
        if digest is not None:
            require(isinstance(digest, str) and re.fullmatch('[a-f0-9]{64}', digest), 'bad control evidence hash')
        for rule in prior['constraints']:
            require(isinstance(rule, dict) and rule.get('status') in ('blocking', 'unknown', 'clear', 'not_applicable'),
                    'invalid prior control status')
            if rule['status'] in ('clear', 'not_applicable'):
                continue
            ident = string(rule.get('id'), 'prior control id')
            if ident == audit_rules.PUBLICATION_PRICE_ID or rule.get('lifecycle', 'persistent') != 'persistent':
                continue
            scope = rule.get('scope')
            require(isinstance(scope, list) and scope and set(scope) <= {'entry', 'add', 'holding'},
                    f'invalid prior scope: {ident}')
            claims = rule.get('claims')
            require(isinstance(claims, list) and claims and all(isinstance(h, str)
                    and re.fullmatch('[0-9a-f]{64}', h) for h in claims), f'invalid prior claims: {ident}')
            stage = (rule.get('clearance') or {}).get('stage')
            action = string(rule.get('action'), 'prior control action')
            require(stage is None or isinstance(stage, str), 'invalid control clearance stage')
            key = ident, action, rule['status'], stage, tuple(sorted(set(claims))), tuple(sorted(scope))
            row = grouped.setdefault(key, dict(id=ident, scope=[], action=action, status=rule['status'],
                                                stage=stage, claims=list(key[4]), origins=[]))
            for target in scope:
                if target not in row['scope']:
                    row['scope'].append(target)
            origin = dict(source=source, available_at=prior.get('available_at'), sha256=digest)
            if origin not in row['origins']:
                row['origins'].append(origin)
    return dict(company=task['task_id'], strategy=(task['data_pack_meta'].get('research_route') or {}).get('strategy'),
                constraints=list(grouped.values()))


def validate_proof(proof, code, valuation_day):
    """Validate only the two permitted fields. A request alone cannot establish a holding."""
    fields(proof, {'code', 'held_as_of'}, 'holding proof')
    require(proof['code'] == code and re.fullmatch(r'[0-9]{6}\.(SH|SZ)|[0-9]{5}\.HK', code),
            'holding proof listing mismatch')
    held = iso_date(proof['held_as_of'], 'holding proof date')
    require(0 <= (iso_date(valuation_day, 'valuation date') - held).days <= 7, 'holding proof outside valuation window')
    return held


def live_proof(methods, code, valuation_day):
    """Use the independent ledger owner. Never log stdout/stderr or pass trade data."""
    ai = Path(methods).resolve().parent/'ai_investment'
    try:
        result = subprocess.run([str(ai/'myenv/bin/python'), 'scripts/research_holding.py',
                                 '--code', code, '--as-of', valuation_day],
                                cwd=ai, capture_output=True, check=True, timeout=30)
        proof = json.loads(result.stdout, object_pairs_hook=no_duplicates, parse_constant=reject_constant)
    except (OSError, subprocess.SubprocessError, ValueError):
        raise ValueError('holding verification unavailable') from None
    fields(proof, {'code', 'held_as_of'}, 'holding proof')
    require(proof['code'] == code, 'holding proof listing mismatch')
    if proof['held_as_of'] is None:
        return None
    held = validate_proof(proof, code, valuation_day)
    return proof if 0 <= (datetime.now(ZoneInfo('Asia/Shanghai')).date() - held).days <= 7 else None


def freeze_proofs(methods, request):
    proofs = {}
    for task in request['tasks']:
        if 'holding_proof' not in task['data_pack_meta']:
            continue
        code, day = task['code'], request['valuation_date']
        original = validate_proof(task['data_pack_meta']['holding_proof'], code, day)
        current = live_proof(methods, code, day)
        if current and validate_proof(current, code, day) >= original:
            proofs[task['task_id']] = current
    return proofs


def verify_launch(methods, prior, task, valuation_day):
    """Only a real provider start can check live holdings again, never a historical replay."""
    proof = (prior or {}).get('holding_proof')
    if proof is None:
        return
    code = task['code']
    held = validate_proof(proof, code, valuation_day)
    current = live_proof(methods, code, valuation_day)
    require(current is not None and validate_proof(current, code, valuation_day) >= held
            and 0 <= (datetime.now(ZoneInfo('Asia/Shanghai')).date() - held).days <= 7,
            'holding no longer confirmed, cannot launch the frozen held research')


def holding_method(canonical):
    # Both historical v14 variants exist. A numeric-only snapshot did not
    # capture holding proofs and must never query the live ledger on replay.
    legacy = b'-common-v14-' in canonical and b'stock-numeric-review:' not in canonical
    if not legacy and b'stock-holding-disposition:' not in canonical and b'-holding-v1' not in canonical:
        return False
    require(canonical.splitlines().count(HOLDING_MARKER) == canonical.count(b'stock-holding-disposition:') == 1,
            'missing, duplicated or unsupported holding disposition marker')
    return True


def manual_holding_method(root, report, meta):
    """Only a matching historical batch can exempt a v4 check from installed rules."""
    root = Path(root)
    canonical = root/'framework/investment_framework.md'
    if not canonical.is_file() or not holding_method(canonical.read_bytes()):
        return False
    if __package__:
        from .research_exchange import _report_sections, load_request
    else:
        from research_exchange import _report_sections, load_request
    header = _report_sections(report.encode('utf-8'))[0]
    day = iso_date(meta['valuation_date'], 'valuation date').isoformat()
    for batch in re.findall(r'(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])', header):
        run = root/'output/runs/investment'/day/batch
        path = run/'framework-snapshot/investment_framework.md'
        if not path.is_file():
            continue
        original = path.read_bytes()
        if not holding_method(original) and hashlib.sha256(original).hexdigest() in header:
            request = load_request(run/'request.json')
            if (request['batch_id'] == batch and request['valuation_date'] == day
                    and any(task['code'] == meta['code'] for task in request['tasks'])):
                return False
    return True


def bind_method(canonical, prior):
    lines = canonical.splitlines()
    disposition = holding_method(canonical)
    if disposition:
        prior = dict(prior, holding_disposition='v1')
    claims = b'stock-t1-claims:' in canonical or b'-common-v15-' in canonical
    if claims:
        require(lines.count(CLAIMS_MARKER) == canonical.count(b'stock-t1-claims:') == 1,
                'missing, duplicated or unsupported T1 claims marker')
        prior = dict(prior, t1_claims='v1')
    numeric = claims or b'stock-numeric-review:' in canonical
    if numeric:
        require(lines.count(NUMERIC_MARKER) == canonical.count(b'stock-numeric-review:') == 1,
                'missing, duplicated or unsupported numeric review marker')
        prior = dict(prior, numeric_review='v1')
    preflight = numeric or disposition or b'stock-delivery-preflight:' in canonical or b'-common-v13-' in canonical
    if preflight:
        require(lines.count(PREFLIGHT_MARKER) == canonical.count(b'stock-delivery-preflight:') == 1,
                'missing, duplicated or unsupported delivery preflight marker')
        prior = dict(prior, delivery_preflight='v1')
    if preflight or b'stock-t1-cash:' in canonical or b'-common-v12-' in canonical:
        require(lines.count(research_t1_cash.MARKER) == canonical.count(b'stock-t1-cash:') == 1,
                'missing, duplicated or unsupported T1 cash marker')
        version = (b'-common-v15-' if claims else b'-common-v14-' if numeric or disposition else
                   b'-common-v13-' if preflight else b'-common-v12-')
        require(not any(b'investment-method-version:' in line and version not in line for line in lines),
                'T1 cash and method version disagree')
        require(lines.count(selection.DIRECTION_MARKER) == 1, 'T1 cash requires direction')
        require(lines.count(selection.MARKER) == lines.count(MARKER) == 1, 'T1 cash requires selection and review')
        prior = dict(prior, t1_cash='v1')
    if selection.DIRECTION_MARKER in lines:
        require(selection.MARKER in lines, 'T1 counter direction requires T1 selection')
        prior = dict(prior, t1_direction='v1')
    if selection.MARKER in lines:
        require(MARKER in lines, 'T1 selection requires a decision worksheet')
        return dict(prior, t1_selection=selection.VERSION)
    return prior if MARKER in lines else None


def for_task(canonical, task, snapshot=None, valuation_day=None):
    if (not holding_method(canonical) and b'stock-t1-claims:' not in canonical and b'-common-v15-' not in canonical and
            b'stock-numeric-review:' not in canonical and b'-common-v14-' not in canonical and
            b'stock-delivery-preflight:' not in canonical and b'-common-v13-' not in canonical and
            b'stock-t1-cash:' not in canonical and b'-common-v12-' not in canonical and
            not set(canonical.splitlines()).intersection({MARKER, selection.MARKER, selection.DIRECTION_MARKER})):
        return None
    prior = bind_method(canonical, controls(task))
    if prior.get('holding_disposition'):
        proofs = (snapshot or {}).get('holding_proofs')
        require(isinstance(proofs, dict), 'missing frozen holding proofs')
        proof = proofs.get(task['task_id'])
        if proof is not None:
            requested = task['data_pack_meta'].get('holding_proof')
            original = validate_proof(requested, task['code'], valuation_day)
            held = validate_proof(proof, task['code'], valuation_day)
            captured = datetime.fromisoformat(snapshot['captured_at'])
            require(captured.utcoffset() is not None and 0 <= (captured.astimezone(ZoneInfo('Asia/Shanghai')).date() - held).days <= 7
                    and held >= original, 'invalid frozen holding proof')
        prior['holding_proof'] = proof
    return prior


def common_inputs(prior):
    # The method version is frozen separately from the projected control facts.
    require(prior.get('t1_selection') in (None, selection.VERSION), 'unknown T1 selection version')
    require(prior.get('t1_direction') is None or
            (prior.get('t1_direction') == 'v1' and prior.get('t1_selection') == selection.VERSION),
            'unknown T1 direction version or missing selection')
    require(prior.get('t1_cash') is None or
            (prior.get('t1_cash') == 'v1' and prior.get('t1_direction') == 'v1'),
            'unknown T1 cash version or missing direction')
    require(prior.get('delivery_preflight') is None or
            (prior.get('delivery_preflight') == 'v1' and prior.get('t1_cash') == 'v1'),
            'unknown delivery preflight or missing T1 cash')
    require(prior.get('numeric_review') is None or
            (prior.get('numeric_review') == 'v1' and prior.get('delivery_preflight') == 'v1'),
            'unknown numeric review or missing delivery preflight')
    require(prior.get('t1_claims') is None or
            (prior.get('t1_claims') == 'v1' and prior.get('numeric_review') == 'v1'),
            'unknown T1 claims version or missing numeric review')
    if 'holding_disposition' in prior or 'holding_proof' in prior:
        require(prior.get('holding_disposition') == 'v1' and prior.get('delivery_preflight') == 'v1',
                'holding disposition requires delivery preflight')
    return {k: v for k, v in prior.items()
            if k not in ('t1_selection', 't1_direction', 't1_cash', 'delivery_preflight',
                         'numeric_review', 't1_claims', 'holding_disposition', 'holding_proof')}


def _trigger_facts(source, event):
    # New discipline tags and nested current_observation must stay local by default.
    dates = {
        'sell_agent': ('ai_analysis_time', 'ai_call_failed_at', 'anchor_date'),
        'candidate_review': ('last_review_date',),
        'monitor_stale': ('anchor_date',),
        'earnings_disclosure': ('anchor_date',),
        'research_candidate': ('research_on',),
    }
    facts = {k: v for k, v in event.items() if k in dates.get(source, ()) and (v is None or isinstance(v, str))}
    if source == 'earnings_disclosure' and isinstance(event.get('events'), dict):
        # The request also carries held_as_of for local cooldown checks. Only a
        # separately revalidated holding proof may be used for research.
        facts['events'] = {}
        for key, row in event['events'].items():
            if not isinstance(row, dict):
                continue
            filing = {k: v for k, v in row.items() if k in ('notified_on', 'ann_date', 'period_end', 'observed_on')
                      and (v is None or isinstance(v, str))}
            if isinstance(row.get('downside'), dict):
                filing['downside'] = {k: v for k, v in row['downside'].items()
                                      if k in ('type', 'p_change_min', 'p_change_max', 'n_income', 'yoy_net_profit')
                                      and isinstance(v, (str, int, float))}
            facts['events'][key] = filing
    return facts


def without_opinions(meta, *, legacy=False):
    """Keep dates and disclosure facts. Active controls come from controls() separately."""
    meta = {k: v for k, v in meta.items() if k != 'holding_proof' and (legacy or k != 'candidate_review_response')}
    trigger = meta.get('research_trigger') or {}
    evidence = trigger.get('evidence')
    if not legacy and trigger:
        facts = {source: _trigger_facts(source, event) for source, event in (evidence or {}).items()
                 if isinstance(event, dict)}
        identity = {k: trigger[k] for k in ('schema_version', 'event_key') if k in trigger}
        return dict(meta, research_trigger=dict(identity, evidence=facts))

    # Frozen pre-v2 prompts are verified byte for byte, including unstructured notes.
    if not evidence:
        return meta
    projected = {}
    for source, event in evidence.items():
        if not isinstance(event, dict):
            projected[source] = event
            continue
        old = event.get('holding_controls')
        if isinstance(old, dict) and 'constraints' not in old and 'schema_version' not in old:
            projected[source] = event  # Legacy unstructured trigger notes retain the original format.
            continue
        omit = {'decision', 'review', 'ai_action', 'dominant_reason', 'breach_T1',
                'position_cap_exceeded', 'stop_loss_exit_triggered', 'stop_loss_triggered',
                'peak_drawdown_exit_triggered', 'cost_basis_unusable'}
        if isinstance(old, dict) and 'constraints' in old:
            omit.add('holding_controls')  # Replaced with the same allow-listed projection for all seats.
        projected[source] = {k: v for k, v in event.items() if k not in omit}
    return dict(meta, research_trigger=dict(trigger, evidence=projected))


def control_errors(prior, rules):
    """Retain the exact plan and scope or close all its independent claims with evidence."""
    by_id = {r['id']: r for r in rules}
    errors = []
    for old in prior['constraints']:
        ident = old['id']
        row = by_id.get(ident)
        if not row or not set(old['scope']) <= set(row['scope']):
            errors.append(f'{ident}: missing prior scope {old["scope"]}')
        elif row['status'] in ('blocking', 'unknown'):
            if not audit_rules.preserves_active_action(old, row):
                errors.append(f'{ident}: old action weakened without clearance')
        else:
            proof = row.get('clearance') or {}
            missing = set(old['claims']) - set(proof.get('covers', []))
            if not proof.get('evidence') or missing:
                errors.append(f'{ident}: missing clearance evidence or claim coverage {sorted(missing)}')
            if audit_rules._requires_d5_stage(ident, True) and proof.get('stage') != 'rebuild_review_complete':
                errors.append(f'{ident}: D5 requires completed rebuild and company review')
    return list(dict.fromkeys(errors))


def extract(report):
    blocks = re.findall(r'^' + FENCE + r'[ \t]*\n(.*?)^\x60{3}[ \t]*$', report, re.M | re.S)
    require(len(blocks) == 1 and report.count(FENCE) == 1, 'require one fenced stock-review-v1 JSON worksheet')
    return json.loads(blocks[0], parse_float=Decimal, object_pairs_hook=no_duplicates, parse_constant=reject_constant)


def _disposition(sheet, document, *, required):
    if not required:
        require('holding_disposition' not in sheet, 'holding_disposition without a verified holding and a missing quote')
        return None
    value = sheet.get('holding_disposition')
    fields(value, DISPOSITION_FIELDS, 'holding_disposition')
    for key in DISPOSITION_FIELDS:
        text = string(value[key], 'holding_disposition.' + key)
        require(text == text.strip() and len(text.splitlines()) == 1 and re.search(r'\w', text)
                and text.casefold() not in {'无', '待补', '待定', '无意见', '不适用', '未知', 'null', 'none', 'n/a', 'tbd'},
                'holding_disposition.' + key + ': provide a substantive single line')
    explanations = {value[key].casefold() for key in DISPOSITION_FIELDS - {'status'}}
    require(len(explanations) > 1 and any(len(text) > 1 for text in explanations),
            'holding_disposition: explanations cannot all be identical or single characters')
    status = value['status']
    require(status in DISPOSITIONS and status == document['research_controls']['holding']['status'],
            'holding_disposition status disagrees with holding controls')
    return value


def _unpriced(document):
    pm = document['price_map']
    t1 = validate_t1_delivery(document)
    return (pm['p1'] or {}).get('base') is None or t1 is None


def verify_visible_disposition(report, value):
    if value is None and '已有持仓处置｜' not in report:
        return
    if __package__:
        from .research_exchange import _report_sections
    else:
        from research_exchange import _report_sections
    location = '<stock-review-worksheet-location>'
    require(location not in report, 'ambiguous stock-review-v1 location')
    # Mark the start before removing fenced content. The JSON cannot supply visible prose.
    marked = report.replace(FENCE, location + '\n' + FENCE, 1)
    sections = _report_sections(marked.encode('utf-8'))
    headings = [(index, line.strip()) for index, section in sections.items()
                for line in section.splitlines() if '已有持仓处置｜' in line]
    if value is None:
        require(not headings, 'visible holding_disposition without an authorized opinion')
        return
    require(location in sections[7], 'holding_disposition worksheet must be in section 7')
    sections[7] = sections[7].replace(location, '')
    heading = '已有持仓处置｜' + DISPOSITIONS[value['status']]
    require(headings == [(1, heading)]
            and all(value[key] in sections[1] or value[key] in sections[7]
                    for key in DISPOSITION_FIELDS - {'status'}),
            'holding_disposition must be visible in the summary and price section')


def holding_disposition(report, document, *, held_as_of):
    """Read one verified report. A missing T1 leaves the T1 worksheet itself null."""
    if held_as_of is not None:
        meta = document['meta']
        validate_proof(dict(code=meta['code'], held_as_of=held_as_of), meta['code'], meta['valuation_date'])
    value = _disposition(extract(report), document, required=held_as_of is not None and _unpriced(document))
    verify_visible_disposition(report, value)
    return value


def frozen_review(document, *, task, methods, batch_id, generator):
    """Use the verified frozen request, not a newer account snapshot or freeform text."""
    if __package__:
        from . import research_runner as runner
    else:
        import research_runner as runner
    meta = document['meta']
    day = meta['valuation_date']
    iso_date(day, 'valuation date')
    require(re.fullmatch('[0-9a-f]{32}', batch_id) and meta['code'] == task['code']
            and meta['generator'] == generator, 'holding disposition identity mismatch')
    root = Path(methods).resolve(strict=True)
    run = root/'output/runs/investment'/day/batch_id
    require(run.resolve() == run and (run/'framework-snapshot/manifest.json').is_file(),
            'missing frozen holding snapshot')
    raw = (run/'request.json').read_bytes()
    request, _, _, prepared = runner.verify_prepared(run, raw, root, include_supplement=generator == 'grok')
    frozen = prepared.get((task['task_id'], generator))
    require(request['batch_id'] == batch_id and request['valuation_date'] == day and task in request['tasks']
            and frozen is not None, 'holding disposition request mismatch')
    return frozen.get('decision_review') or {}


def published_disposition(report, document, *, task, methods, batch_id, generator):
    prior = frozen_review(document, task=task, methods=methods, batch_id=batch_id, generator=generator)
    if 'holding_proof' not in prior:  # Older contracts never requested this opinion.
        return None
    return holding_disposition(report, document, held_as_of=(prior['holding_proof'] or {}).get('held_as_of'))


def _texts(obj, names):
    for name in names.split():
        string(obj[name], name)


def _capital(cap, audit, pm, tick):
    if pm['v50'] is None:
        require(cap is None, 'capital must be null without V50')
        return
    model = audit['valuation']
    fields(cap, {'basis', 'funding', 'risk', 'weights', 'rates', 'reinvestment', 'multiple'}, 'capital')
    require(cap['basis'] in ('company', 'bounded_proxy'), 'use company capital cost or a bounded proxy')
    _texts(cap, 'funding risk weights reinvestment')
    require(isinstance(cap['rates'], list) and cap['rates'], 'capital rates missing')
    rates = [number(x, 'capital rate') for x in cap['rates']]
    require(all(r > -1 for r in rates), 'invalid capital rate')
    if model['kind'] == 'dcf_fcff':
        expected = [number(s['discount_rate'], 'WACC') for s in model['scenarios']['base']['segments']]
        require(len(rates) == len(expected) and all(abs(a - b) <= Decimal('1e-12')
                for a, b in zip(rates, expected)), 'base segment discount rates differ from audit')
    m = cap['multiple']
    if model['kind'] != 'profit_pe':
        require(m is None, 'non-PE valuation must use null multiple')
        return
    fields(m, {'basis', 'years', 'return', 'distribution', 'bridge'}, 'multiple', optional={'gordon'})
    _texts(m, 'years return distribution bridge')
    require(m['basis'] in ('staged', 'comparable', 'gordon', 'other'), 'unsupported multiple basis')
    if m['basis'] != 'gordon':
        require('gordon' not in m, 'misclassified Gordon bridge')
        return
    case = model['scenarios']['base']
    g = m['gordon']
    fields(g, {'growth', 'reinvest_return', 'adjustment', 'stress_rate', 'stress_v50'}, 'gordon')
    growth, roi, adj, stress, alternative = (number(g[k], k) for k in
        ('growth', 'reinvest_return', 'adjustment', 'stress_rate', 'stress_v50'))
    require(len(rates) == 1 and roi > 0 and growth < min(rates[0], stress) and rates[0] != stress,
            'invalid single-rate Gordon comparison')
    payout = 1 - growth / roi
    require(payout > 0, 'steady Gordon payout must be positive')

    def pe(rate):
        return payout / (rate - growth) + adj

    require(abs(pe(rates[0]) - number(case['pe'], 'base PE')) <= Decimal('.005'),
            'forward Gordon multiple inconsistent with growth, reinvestment and adjustment')
    change = (pe(stress) - number(case['pe'], 'base PE')) * number(case['profit'], 'profit')
    stressed = ((number(case['equity_value'], 'equity') + change) * Decimal('1e8')
                * number(model['fx_to_quote'], 'fx') / number(model['shares'], 'shares', positive=True))
    require(abs(stressed - alternative) <= tick / 2, 'capital sensitivity must hold adjustment and equity bridge fixed')


def _residual(rows, audit):
    # The v7 validator already binds risk_ids to the correct and unique owners.
    positive = {k for k, d in audit['discounts'].items() if d['value'] is not None and d['value'] > 0}
    fields(rows, positive, 'residual')
    charged = {r['economic_key'] for r in audit['risks'] if r['owner'] in positive}
    known = {r['economic_key'] for r in audit['risks'] if r['owner'] not in audit['discounts']
             and r['owner'] != 'eligibility'}
    for name, item in rows.items():
        fields(item, {'absorbed', 'residual', 'loss', 'sizing', 'counter'}, name)
        _texts(item, 'residual sizing counter')
        absorbed = item['absorbed']
        require(isinstance(absorbed, list) and all(isinstance(key, str) and key.strip() for key in absorbed),
                f'{name}: absorbed must list the already modelled economic keys')
        require(charged.isdisjoint(absorbed), f'{name}: loss already priced elsewhere')
        require(set(absorbed) <= known, f'{name}: absorbed risks need valuation owners in the audit')
        bounds = item['loss']
        require(isinstance(bounds, list) and len(bounds) == 2, f'{name}: need residual per-share estimate range')
        lo, hi = (number(x, name) for x in bounds)
        require(0 <= lo <= hi and hi > 0, f'{name}: no measurable residual loss or estimation uncertainty')


def _cashflows(case, rate):
    years = number(case['years'], 'years', positive=True)
    require(rate > -1, 'annual return must exceed -100%')
    require(isinstance(case['payouts'], list), 'payouts must be a list')
    pv = Decimal(0)
    for row in case['payouts']:
        require(isinstance(row, list) and len(row) == 2, 'expected [year, cash per share]')
        year, cash = (number(x, 'payout') for x in row)
        require(0 < year <= years and cash >= 0, 'payout before ownership, after horizon or negative')
        pv += cash / (1 + rate) ** year
    return pv, (1 + rate) ** years


def _r22(r, audit, pm, tick, *, allow_export=False):
    current = audit['discounts']['d_base']['value']
    if r is None:
        require(pm['p1'] is None, 'P1 needs the R22 determination')
        return
    if isinstance(r, dict) and 'gap' in r:
        fields(r, {'before', 'gap'}, 'unquantified R22')
        string(r['gap'], 'R22 evidence gap')
        before, actual = number(r['before'], 'R22.before'), number(current, 'd_base')
        if allow_export and actual < before and Decimal(str(float(actual))) == before:
            # A worksheet copied from the old JSON export can contain its exact
            # shorter representation. Never accept even a tiny increase in d_base.
            return dict(kind='legacy_float_export', before=str(before), audited=str(actual))
        require(before == actual, 'missing ETF forecast or comparability cannot tighten d_base')
        return
    fields(r, {'years', 'payouts', 'exit', 'cost', 'etf', 'extra', 'floor', 'comparable',
               'source', 'before', 'limit'}, 'R22')
    require(pm['p1'] and pm['p1'].get('base') is not None,
            'quantified R22 needs a comparable base P1')
    require(r['comparable'] is True, 'R22 risk and horizon must be comparable')
    string(r['source'], 'R22 ETF forward return evidence')
    extra, floor, etf, cost, before = (number(r[k], 'R22.' + k) for k in ('extra', 'floor', 'etf', 'cost', 'before'))
    require(extra >= 0 and floor > 0 and cost >= 0 and 0 <= before < 1, 'invalid R22 inputs')
    pv, factor = _cashflows(r, max(floor, etf + extra))
    limit = pv + number(r['exit'], 'R22.exit') / factor - cost
    require(limit > 0 and abs(number(r['limit'], 'R22.limit') - limit) <= tick / 2, 'invalid R22 limit')
    a = number(pm['v50'][audit['p1_basis']['base']], 'P1 reference V50', positive=True)
    for k, d in audit['discounts'].items():
        if k != 'd_base':
            a *= 1 - number(d['value'], k)
    # A uses the displayed V50. Its allowed rounding error shrinks with each multiplier.
    d_final = number(audit['discounts']['d_base']['value'], 'd_base')
    require(d_final >= before and abs(a * (1 - d_final) - min(a * (1 - before), limit)) <= tick / 2,
            'R22 may only tighten d_base by the uncovered amount')


def required_terminal(case, document):
    """Arithmetic only. Never infer a missing independent exit or a business rationale."""
    start = validate_t1_delivery(document)
    require(start is not None and number(case['start'], 'start') == start,
            'holding must start at delivered T1, not close or P1')
    cash, factor = _cashflows(case, number(case['rate'], 'rate'))
    return (start - cash) * factor, cash, factor


def holding_check(case, document, *, select=False, direction=False):
    """Reconstruct terminal wealth required at the delivered T1, independent of valuation choice."""
    select = select or direction
    pm = document['price_map']
    start = validate_t1_delivery(document)
    if start is None:
        require(case is None, 'withheld T1 requires null holding')
        return None
    fields(case, {'start', 'years', 'rate', 'payouts', 'exit', 'exit_basis', 'required_exit',
                  'driver', 'required', 'lower', 'upper', 'why', 'next'} | ({'selection'} if select else set()),
           'holding', optional={'overlap', 'coverage'})
    _texts(case, 'exit_basis driver required why next')
    required, cash, factor = required_terminal(case, document)
    end = number(case['exit'], 'exit')
    tick = quantum(document['meta']['currency'])
    require(abs(required - number(case['required_exit'], 'required_exit')) <= tick / 2,
            'required_exit mismatch at delivered T1')
    for which in ('lower', 'upper'):
        alternative = case[which]
        fields(alternative, {'price', 'requirement'}, which)
        string(alternative['requirement'], which + ' business requirement')
        value = alternative['price']
        if which == 'lower':
            require(number(value, 'lower', positive=True) < start, 'lower comparison must precede T1')
        elif pm['v50'] is not None:
            high = number(pm['v50']['high'], 'V50.high')
            if number(value, 'upper') != high:
                hint = (f'; recompute selection.upper_required_exit = {(high-cash)*factor:.9f}'
                        ' and its business requirement' if select else '')
                raise ValueError(f'holding.upper.price: upper must use V50.high = {high} (quoted), got {value}{hint}')
        else:
            require(value is None, 'explain alternative sensitivity when high is missing')
    p1 = pm['p1'] or {}
    if any(start <= number(amount, 'P1') for amount in p1.values() if amount is not None):
        string(case.get('overlap'), 'explain overlapping entry and holding conditions')
    if 'coverage' in case:
        cov = case['coverage']
        fields(cov, {'available', 'needed', 'basis'}, 'distribution coverage')
        string(cov['basis'], 'coverage.basis')
        require(number(cov['available'], 'available') >= number(cov['needed'], 'needed', positive=True),
                'chosen cash distribution exceeds supported capacity')
    result = dict(required_exit=float(required), scenario_pv=float(cash + end / factor))
    for label, amount in result.items():
        number(amount, label)
    if select:
        result['selection'] = selection.check(case, tick, cash=cash, factor=factor, direction=direction)
    return result


def verify_visible_cash(report, holding_result):
    if not holding_result:
        return
    if __package__:
        from .research_exchange import _report_sections
    else:
        from research_exchange import _report_sections
    visible = _report_sections(report.encode('utf-8'))[7]
    table = research_t1_cash.render(holding_result['cash_review']).splitlines()[1:-1]
    require('\n'.join(table) in visible, 'T1 cash: generated table must be visible in section 7')


def _claims():
    if __package__:
        from . import research_t1_claims
    else:
        import research_t1_claims
    return research_t1_claims


def _numbers():
    # Older stock-only workspaces intentionally have no numeric module.
    if __package__:
        from . import research_numeric_review
    else:
        import research_numeric_review
    return research_numeric_review


def validate(report, audit, document, prior, *, values=None, prose=None):
    common_inputs(prior)  # Validate the version pair even on manual or maintenance checks.
    errors = control_errors(prior, audit['constraints'])
    if errors:
        errors = ['frozen controls: ' + ' | '.join(errors)]
    sheet = extract(report)
    cash_enabled = prior.get('t1_cash') == 'v1'
    require(isinstance(sheet, dict), 'stock-review-v1: expected object')
    tick = quantum(document['meta']['currency'])
    pm = document['price_map']
    # These groups depend on the same quote, not on one another. Never infer
    # missing inputs or use the success of one group to override another.
    def check(label, fn, *args, **kwargs):
        try:
            with localcontext() as ctx:
                ctx.prec = 36
                return fn(*args, **kwargs)
        except (ValueError, KeyError, TypeError, AttributeError, ArithmeticError, IndexError) as exc:
            message = 'invalid worksheet arithmetic' if isinstance(exc, DecimalException) else str(exc)
            errors.append(message if message.startswith(label + ':') else f'{label}: {message}')

    optional = {'discount_basis'} if cash_enabled else set()
    disposition = None
    if prior.get('holding_disposition'):
        optional.add('holding_disposition')
        # Maintenance has neither a request nor a ledger. Validate a recorded opinion
        # there without inventing a historical account fact or authorizing a new one.
        proof = prior.get('holding_proof')
        if proof is not None:
            validate_proof(proof, document['meta']['code'], document['meta']['valuation_date'])
        held = proof is not None or ('holding_proof' not in prior and 'holding_disposition' in sheet)
        disposition = check('holding_disposition', _disposition, sheet, document, required=held and _unpriced(document))
    check('stock-review-v1', fields, sheet, {'capital', 'residual', 'r22', 'holding'}, 'stock-review-v1',
          optional=optional)
    if 'capital' in sheet:
        check('capital', _capital, sheet['capital'], audit, pm, tick)
    if 'residual' in sheet:
        if pm['v50'] is not None:
            check('residual', _residual, sheet['residual'], audit)
        else:
            check('residual', require, sheet['residual'] == {}, 'no V50, no new residual pricing')
    projection = None
    if 'r22' in sheet:
        projection = check('r22', _r22, sheet['r22'], audit, pm, tick,
                           allow_export=prior.get('delivery_preflight') == 'v1')
    numeric = None
    if prior.get('numeric_review'):
        numeric = check('numeric_review', _numbers().check, report if prose is None else prose,
                        audit, values, sheet)
    if 'holding' not in sheet:
        raise ValueError(' | '.join(errors))
    holding = sheet['holding']
    legacy = ({k: v for k, v in holding.items() if k != 'cash_review'}
              if cash_enabled and isinstance(holding, dict) else holding)
    result = check('holding', holding_check, legacy, document, select=prior.get('t1_selection') == selection.VERSION,
                   direction=prior.get('t1_direction') == 'v1')
    if cash_enabled:
        view = None
        if holding is not None:
            trace = [] if prior.get('t1_claims') else None
            view = check('cash_review', research_t1_cash.check, holding, document['meta']['valuation_date'],
                         tick, **({} if trace is None else dict(trace=trace)))
            if trace is not None and view is not None:
                check('t1_claims', _claims().check, report, holding, trace)
            if result is not None:
                result['cash_review'] = view
        if holding is None or view is not None:
            check('cash_review', research_t1_cash.verify_view, report, view)
    if prior.get('strategy') == 'dividend' and isinstance(holding, dict) and holding.get('payouts'):
        check('holding', require, 'coverage' in holding, 'dividend path needs distribution coverage')
    if errors:
        raise ValueError(' | '.join(errors))
    # Removing one charge at a time holds every other charge fixed. These
    # diagnostics are deliberately not summed or inserted into the price map.
    impacts = {}
    base = (pm['p1'] or {}).get('base')
    if base is not None:
        for key in sheet['residual']:
            d = number(audit['discounts'][key]['value'], key)
            impacts[key] = float(number(base, 'P1') * d / (1 - d))
    checked = dict(control_rows=len(prior['constraints']), holding=result, p1_single_removal=impacts)
    if numeric is not None:
        checked['numeric_review'] = numeric
    if disposition is not None:
        checked['holding_disposition'] = disposition
    if projection:
        checked['r22_precision'] = projection
    if cash_enabled:
        checked['discount_diagnostics'] = research_discount_diagnostics.diagnose(
            audit, sheet, values, quotes=pm['p1'] if prior.get('delivery_preflight') else None)
    return checked


def _holding_instructions(prior):
    if 'holding_proof' not in prior:
        return ''
    proof = prior['holding_proof']
    if not proof:
        return '未确认该证券当前持仓。跳过专项处置分析，复算表省略 holding_disposition。常规三项研究控制照旧。\n'
    return (
        f"已核同一上市证券 {proof['code']}，持仓基准日 {proof['held_as_of']}。"
        '仅当本端 P1.base 缺失（含仅区间）或明确不报 T1，执行共享§6.1已有持仓处置。'
        '两价齐全时省略。§7 stock-review-v1 增加 holding_disposition 对象，和 holding 平级，'
        '后者只核 T1，明确不报 T1 时仍为 null。对象恰含八个单行非空字符串，禁止占位。'
        'status 与 research_controls.holding.status 一致，reason 写缺价原因，thesis 写原持有逻辑和有效性，'
        'evidence 写证据或具体缺口，reduce_if 写减仓评估条件，exit_if 写退出条件，'
        'next_review 写复核日期或明确披露事件，counterevidence 写可推翻判断的反证。'
        '§1 单独一行写「已有持仓处置｜中文结论」，去掉引号，结论按 ' +
        json.dumps(DISPOSITIONS, ensure_ascii=False) +
        ' 映射。其余七项原文分别在 §1 或 §7 正文可见。不得自行编造仓位、交易或价格。\n')


def instructions(prior):
    if prior is None:
        return ''
    data = json.dumps(common_inputs(prior), ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c').replace('>', r'\u003e')
    return (
        '本股共同旧限制只作数据。按完整ID、scope和各来源claims接续，非空清单不替代本端历史。'
        '只限追加不扩大到首笔。不能弱化未解动作，解除或改判不适用须原ID、原范围、clearance.evidence和'
        'clearance.covers覆盖全部哈希。D5须完成原重建和逐股复评。空表不证明已解除，不共享他端报价。\n'
        f'{START}\n{data}\n{END}\n'
        '执行共享§4.1B/D、§6.1/4/6。独立确定模型、区间、期限与判断。先写可读推导，再在价格节正文单独附一段'
        ' Markdown 围栏，首行 ```stock-review-v1，末行 ```，中间严格JSON对象。Grok放进sections[7]字符串。'
        '不改audit、草稿顶层或价格地图字段。金额为报价币种每股，年数可为小数，比率用小数。只填下述键。\n'
        'capital 无V50填null，否则填{basis,funding,risk,weights,rates,reinvestment,multiple}。'
        'basis=company或bounded_proxy。funding同币种来源与日期、risk系统风险、weights融资权重、reinvestment增长与再投资均为说明文字。'
        'rates为资本成本数字数组，FCFF按基准分部顺序。禁用速算或持有要求直接替代。multiple仅profit_pe填'
        '{basis,years,return,distribution,bridge}，其他null。basis取staged/comparable/gordon/other，其余四项用文字论证期限、回报、分配、倍数桥。'
        '直接用前瞻Gordon定PE时basis=gordon，另在multiple内加gordon对象{growth,reinvest_return,adjustment,stress_rate,stress_v50}，'
        '均为数值，PE=(1-growth/reinvest_return)/(r-growth)+有符号adjustment，单改r，按未舍入倍数重算每股价值。\n'
        'residual为对象，恰以全部非零收费折扣名为键（没有或无V50用{}），每项{absorbed,residual,loss,sizing,counter}。'
        'absorbed为audit.risks中模型已计损失的economic_key数组，不能包含收费或资格键。没有已计部分填[]。residual写独立期间与机制，loss为每股剩余损失或估计误差[下界,上界]，'
        'sizing写证据、如何从区间选幅度和单项影响，counter写反证。旧参数也须重验，不能按折扣倒造损失。\n'
        'r22未量化填{before,gap}，before为本轮R22前的d_base（保留无法解除的历史部分），gap说明缺口，不得新收紧。无P1时可填null。若量化，填'
        '{years,payouts,exit,cost,etf,extra,floor,comparable,source,before,limit}。comparable=true，source写同期限ETF前瞻依据，'
        'etf/extra/floor为预期回报/主动要求/绝对门槛，cost为起始买入费用，before为收紧前基础折扣，limit为U。\n'
        'holding仅明确不报T1时为null，否则填{start,years,rate,payouts,exit,exit_basis,required_exit,driver,required,lower,upper,why,next}。'
        'start等于交付T1，rate为年回报参照。两种测算的payouts均为[[距今年数,期间分配],...]，无分配写[]并说明，exit为独立估算的除息后末值。'
        'exit_basis写末值来源、回报依据及假设。required_exit=start×(1+rate)^years−Σ分配×(1+rate)^(years−支付年数)，'
        '保留足够精度，按报价最小单位半格校验。driver和required为经营变量、对应要求及有日期证据的文字。'
        'lower、upper各为{price,requirement}，分别填更低正价与V50上沿及所需经营条件，缺上沿仅其price填null并解释替代检验。'
        'why写最早需复评的依据，next写下一证据。T1≤任一已报P1另加overlap说明。红利路径含分配时另加coverage对象'
        '{available,needed,basis}，按关键支付时点可派与所需每股金额、母公司或适用支付主体依据填写。'
        '情景价值、现价或买入上限不能独自证明T1。\n\n') + (selection.instructions() if prior.get('t1_selection') else '') + (
        selection.direction_instructions() if prior.get('t1_direction') else '') + (
        research_t1_cash.instructions() + research_discount_diagnostics.instructions() if prior.get('t1_cash') else '') + (
        '交付前按共享§6.1核对。金额及比率用十进制原值跨表复用。未量化R22时before与d_base.value精确相等。'
        '每个非零折扣均须在residual有依据。holding.upper.price取价格地图已舍入的V50.high，'
        '并重算upper_required_exit及相应经营条件。估值计算仍用未舍入输入。'
        '折扣观察分列基准、选用情景、显式折扣及相对基准的总变动，零收费也列，不作为改价或退回依据。'
        '可选discount_basis示例 {"base":{"d_base":"v50","r_gov":"net"}}，基数由本端独立说明。\n'
        if prior.get('delivery_preflight') else '') + (_numbers().instructions() if prior.get('numeric_review') else '') + (
        _claims().instructions() if prior.get('t1_claims') else '') + _holding_instructions(prior)



if __name__ == '__main__':
    import sys
    template = dict(company='手工研究，另核原始控制', constraints=[])
    if '--t1-claims' in sys.argv:
        template['t1_claims'] = 'v1'
    if '--numeric-review' in sys.argv or 't1_claims' in template:
        template['numeric_review'] = 'v1'
    if '--delivery-preflight' in sys.argv or 'numeric_review' in template:
        template['delivery_preflight'] = 'v1'
    if '--t1-cash' in sys.argv or 'delivery_preflight' in template:
        template['t1_cash'] = 'v1'
    if '--t1-direction' in sys.argv or 't1_cash' in template:
        template['t1_direction'] = 'v1'
    if '--t1-selection' in sys.argv or 't1_direction' in template:
        template['t1_selection'] = selection.VERSION
    print(instructions(template))
