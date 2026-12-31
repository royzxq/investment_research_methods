"""Check a report's explicit research calculations without changing its quotes.

The audit lives in the Markdown, not in the lightweight price-map schema.
This validates declared arithmetic and risk ownership, not economic truth or
the completeness of a model's disclosures. Historical reports remain readable.
"""
from __future__ import annotations

import argparse
from datetime import date
from decimal import Context, Decimal, DecimalException, ROUND_HALF_UP, localcontext
import hashlib
import json
from pathlib import Path
import re

try:
    from . import research_control_links
    from .stock_price_map import REPORT_GENERATORS, fields, json_number, load_json, number, require, string, validate_document
except ImportError:
    import research_control_links
    from stock_price_map import REPORT_GENERATORS, fields, json_number, load_json, number, require, string, validate_document

SCHEMA = 'stock-research-audit/v7'
AVAILABILITY_SCHEMA = 'stock-research-audit/v6'
AVAILABILITY_SCHEMAS = {AVAILABILITY_SCHEMA, SCHEMA}
INPUT_BRIDGES_SCHEMA = 'stock-research-audit/v5'
INPUT_BRIDGES_SCHEMAS = {INPUT_BRIDGES_SCHEMA, *AVAILABILITY_SCHEMAS}
VALUATION_SCHEMA = 'stock-research-audit/v4'
VALUATION_SCHEMAS = {VALUATION_SCHEMA, *INPUT_BRIDGES_SCHEMAS}
CAPITAL_SCHEMA = 'stock-research-audit/v3'
SCOPED_SCHEMA = 'stock-research-audit/v2'
LEGACY_SCHEMA = 'stock-research-audit/v1'
SCOPED_SCHEMAS = {SCOPED_SCHEMA, CAPITAL_SCHEMA, *VALUATION_SCHEMAS}
CAPITAL_SCHEMAS = {CAPITAL_SCHEMA, *VALUATION_SCHEMAS}
SUPPORTED_SCHEMAS = {LEGACY_SCHEMA, *SCOPED_SCHEMAS}
PUBLICATION_PRICE_ID = 'PUBLICATION_PRICE_UNAVAILABLE'
D5_INSTANCE_MARKER = b'<!-- d5-instance-stage: v1 -->'
# Existing rebuilding plans retain their exact identities. Other D5_* names
# include applicability checks, so a shared prefix alone is not a restriction.
D5_REBUILD_IDS = {
    'D5_ADD_SUSPENSION', 'D5_DEEPENING', 'D5_DEEPENING_ADD_PAUSE',
    'D5_MARKET_STATE', 'D5_REPAIR', 'D5_REPAIR_20261011', 'D5_REPAIR_20261013',
    'D5_ROTATION_FREEZE',
}
DISCOUNTS = ('d_base', 'r_chip', 'r_v5', 'r_gov', 'r_terminal')
SCENARIOS = ('low', 'base', 'high')
START, END = '<!-- research-audit:start -->', '<!-- research-audit:end -->'
VIEW_START, VIEW_END = '<!-- research-checks:start -->', '<!-- research-checks:end -->'


def strict_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'research audit: duplicate JSON key ' + key)
        result[key] = value
    return result


def extract_audit(report):
    require(report.count(START) == report.count(END) == 1,
            'research audit: require exactly one complete audit block')
    pattern = re.escape(START) + r'\s*```json\s*\n(.*?)\n```\s*' + re.escape(END)
    match = re.search(pattern, report, re.S)
    require(match is not None, 'research audit: malformed JSON block')
    try:
        return json.loads(match[1], parse_float=Decimal, object_pairs_hook=strict_object,
                          parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
    except (ValueError, TypeError) as exc:
        raise ValueError('research audit: invalid JSON: ' + str(exc)) from exc


def text_list(value, label, *, empty=False):
    require(isinstance(value, list) and (empty or bool(value)), label + ': expected list')
    for item in value:
        string(item, label)
    require(len(value) == len(set(value)), label + ': duplicate item')
    return value


def decimal_text(value):
    return format(number(value, 'display').normalize(), 'f')


def cell(value):
    # Preserve the JSON source, but prevent multiline/table syntax in its view.
    return str(value).replace('|', '／').replace('\n', ' ').replace('\r', ' ')


def quote_round(value, currency):
    try:
        return value.quantize(Decimal('.001') if currency == 'HKD' else Decimal('.01'),
                              rounding=ROUND_HALF_UP)
    except DecimalException as exc:
        raise ValueError('research audit price outside calculable precision') from exc


def close(actual, expected, label, tolerance=Decimal('.005')):
    require(abs(number(actual, label) - expected) <= tolerance,
            f'research audit {label}: {actual} != calculated {expected}')


def baseline_values(audit, root):
    baseline = audit['baseline']
    if baseline is None:
        return None
    fields(baseline, {'report_path', 'sha256', 'discounts'}, 'baseline')
    require(root is not None, 'research audit baseline requires repository root')
    root = Path(root).resolve()
    relative = Path(string(baseline['report_path'], 'baseline.report_path'))
    require(not relative.is_absolute() and '..' not in relative.parts, 'baseline path escapes root')
    path = (root / relative).resolve()
    require(path.is_relative_to(root), 'baseline path escapes root')
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == baseline['sha256'], 'baseline report hash mismatch')
    report = raw.decode('utf-8')
    fields(baseline['discounts'], set(DISCOUNTS), 'baseline.discounts')
    result = {}
    prior = extract_audit(report) if START in report else None
    if prior is not None:
        require(isinstance(prior, dict), 'baseline audit must be an object')
        fields(prior, {'identity', 'discounts'}, 'baseline audit', optional=set(prior) - {'identity', 'discounts'})
        fields(prior['identity'], {'code', 'generator', 'valuation_date', 'currency'}, 'baseline identity')
        fields(prior['discounts'], set(DISCOUNTS), 'baseline discounts')
        for key in ('code', 'generator'):
            require(prior['identity'][key] == audit['identity'][key], 'baseline identity mismatch')
        require(prior['identity']['valuation_date'] <= audit['identity']['valuation_date'],
                'baseline is later than valuation cutoff')
    for key, entry in baseline['discounts'].items():
        fields(entry, {'value', 'quote'}, 'baseline.' + key, optional={'range'})
        quote = string(entry['quote'], 'baseline quote')
        require(quote in report, 'baseline quote absent from original report: ' + key)
        if entry['value'] is None:
            require(prior is None or (prior.get('schema_version') in INPUT_BRIDGES_SCHEMAS and
                    prior['discounts'][key].get('value') is None), 'existing audited baseline value cannot be discarded')
            require(entry.get('range') is None, 'missing historical discount cannot have a numeric range')
            result[key] = dict(value=None, range=None)
            continue
        value = number(entry['value'], 'baseline.' + key)
        require(0 <= value < 1, 'baseline discount outside [0,1)')
        if prior is not None:
            require(isinstance(prior['discounts'][key], dict), 'baseline discount must be an object')
            fields(prior['discounts'][key], {'value', 'range'}, 'baseline discount',
                   optional=set(prior['discounts'][key]) - {'value', 'range'})
            require(value == number(prior['discounts'][key]['value'], key),
                    'baseline value disagrees with original audit: ' + key)
        # Legacy values are human extracted, with their exact original quote.
        # Do not pretend a percentage somewhere in prose proves its semantics.
        bounds = prior['discounts'][key]['range'] if prior is not None else entry.get('range')
        if bounds is not None:
            require(isinstance(bounds, list) and len(bounds) == 2, 'baseline range requires two bounds')
            bounds = [number(item, 'baseline range') for item in bounds]
            require(0 <= bounds[0] <= value <= bounds[1] < 1, 'invalid baseline discount range')
        result[key] = dict(value=value, range=bounds)
    return result


def validate_input_basis(basis, document, audit):
    """Validate declared evidence states, not source truth or forecast plausibility."""
    fields(basis, {'profit', 'investment', 'tax', 'capital', 'residual_discount'}, 'input_basis')
    cutoff = date.fromisoformat(document['meta']['valuation_date'])
    for key, row in basis.items():
        fields(row, {'status', 'affects', 'evidence', 'explanation', 'gaps'}, 'input_basis.' + key)
        require(row['status'] in ('resolved', 'bounded', 'unresolved', 'not_applicable'), 'invalid input_basis status')
        require(row['affects'] in ('v50', 'p1', 'none'), 'invalid input_basis affects')
        string(row['explanation'], key + '.explanation')
        gaps = text_list(row['gaps'], key + '.gaps', empty=True)
        require(bool(gaps) == (row['status'] in ('bounded', 'unresolved')), key + ': evidence state and gaps disagree')
        require(isinstance(row['evidence'], list), key + ': evidence must be list')
        if row['status'] in ('resolved', 'bounded'):
            require(row['evidence'], key + ': evidence required')
        if row['status'] == 'not_applicable':
            require(row['affects'] == 'none', key + ': not_applicable cannot affect price')
        for item in row['evidence']:
            fields(item, {'source', 'as_of'}, key + '.evidence')
            string(item['source'], key + '.source')
            try:
                day = date.fromisoformat(item['as_of'])
                require(day.isoformat() == item['as_of'] and day <= cutoff, key + ': evidence exceeds cutoff')
            except (ValueError, TypeError) as exc:
                raise ValueError(key + ': invalid evidence date/cutoff') from exc
        if row['status'] == 'unresolved':
            require(row['affects'] != 'none', key + ': unresolved material input needs affected price')
            if row['affects'] == 'v50':
                require(document['price_map']['v50'] is None and audit['valuation']['kind'] == 'unavailable',
                        key + ': unresolved V50 input cannot retain adopted V50')
            require(document['price_map']['p1'] is None, key + ': unresolved input cannot retain P1')


def validate_availability_review(review, basis, document, constraints):
    """Require a visible assessment before withholding quotes, not invented bounds.

    Coverage and nonempty reasoning are checkable. Whether the attempt is
    economically sufficient still requires research judgment.
    """
    missing = any(document['price_map'][key] is None for key in ('v50', 'p1'))
    if review is None:
        require(not missing, 'availability_review required when V50 or P1 is null')
        return
    fields(review, {'decision_reason', 'attempts', 'diagnostic_summary', 'next_evidence'}, 'availability_review')
    for key in ('decision_reason', 'diagnostic_summary', 'next_evidence'):
        string(review[key], 'availability_review.' + key)
    require(isinstance(review['attempts'], list), 'availability_review.attempts must be list')
    confirmed_failure = isinstance(constraints, list) and any(
        isinstance(row, dict) and row.get('status') == 'blocking'
        and row.get('action') in ('reject', 'invalidated', 'exit_required') for row in constraints)
    require(not missing or review['attempts'] or confirmed_failure,
            'availability_review: null quotes need an attempt unless a confirmed hard failure applies')
    covered = set()
    for attempt in review['attempts']:
        fields(attempt, {'inputs', 'method', 'bounds_or_failure', 'impact', 'conclusion'}, 'availability_review.attempt')
        inputs = text_list(attempt['inputs'], 'availability_review.inputs')
        require(set(inputs) <= set(basis), 'availability_review: unknown input')
        require(not covered.intersection(inputs), 'availability_review: duplicate input coverage')
        covered.update(inputs)
        for key in ('method', 'bounds_or_failure', 'impact', 'conclusion'):
            string(attempt[key], 'availability_review.' + key)
    unresolved = {key for key, row in basis.items() if row['status'] == 'unresolved'}
    require(unresolved <= covered, 'availability_review: every unresolved input requires an attempt')


def validate_valuation_review(audit, document):
    review = audit['valuation_review']
    fields(review, {'base_case', 'method_choice', 'pe_crosscheck', 'market_check', 'reverse_dcf'}
           | ({'input_basis'} if audit['schema_version'] in INPUT_BRIDGES_SCHEMAS else set())
           | ({'availability_review'} if audit['schema_version'] in AVAILABILITY_SCHEMAS else set())
           | ({'neutral_review'} if audit['schema_version'] == SCHEMA else set()), 'valuation_review')
    if audit['schema_version'] in INPUT_BRIDGES_SCHEMAS:
        validate_input_basis(review['input_basis'], document, audit)
    if audit['schema_version'] in AVAILABILITY_SCHEMAS:
        validate_availability_review(review['availability_review'], review['input_basis'], document, audit['constraints'])
    for key in ('base_case', 'method_choice', 'pe_crosscheck'):
        string(review[key], 'valuation_review.' + key)
    market = review['market_check']
    fields(market, {'price', 'as_of', 'source', 'explanation'}, 'market_check')
    string(market['source'], 'market source')
    string(market['explanation'], 'market explanation')
    if market['price'] is None:
        require(market['as_of'] is None, 'unknown market price requires null date')
    else:
        number(market['price'], 'market price', positive=True)
        try:
            day = date.fromisoformat(market['as_of'])
            require(day.isoformat() == market['as_of'] and day <= date.fromisoformat(document['meta']['valuation_date']),
                    'market date exceeds valuation cutoff')
        except (TypeError, ValueError) as exc:
            raise ValueError('invalid market date or date exceeds valuation cutoff') from exc
    reverse = review['reverse_dcf']
    fields(reverse, {'status', 'reason', 'cases'}, 'reverse_dcf')
    string(reverse['reason'], 'reverse reason')
    require(reverse['status'] in ('solved', 'no_solution', 'unavailable', 'not_applicable'), 'invalid reverse status')
    require(isinstance(reverse['cases'], list), 'reverse cases must be list')
    if reverse['status'] in ('unavailable', 'not_applicable'):
        require(not reverse['cases'], 'unsolved reverse cannot claim solved cases')
        require(not (reverse['status'] == 'not_applicable' and audit['valuation']['kind'] == 'dcf_fcff'),
                'FCFF reverse is applicable; record missing inputs as unavailable')
        return
    require(audit['valuation']['kind'] == 'dcf_fcff' and reverse['cases'] and market['price'] is not None,
            'solved/no_solution reverse requires FCFF model, market price and cases')
    try:
        from .research_valuation import validate_reverse_dcf, solve_reverse_dcf, ReverseNoSolutionError
    except ImportError:
        from research_valuation import validate_reverse_dcf, solve_reverse_dcf, ReverseNoSolutionError
    for case in reverse['cases']:
        require(isinstance(case, dict), 'reverse case must be object')
        close(case.get('target_price'), number(market['price'], 'market price'), 'reverse target price', Decimal('.000001'))
        if reverse['status'] == 'solved':
            validate_reverse_dcf(audit['valuation'], case, input_bridges=audit['schema_version'] in INPUT_BRIDGES_SCHEMAS)
        else:
            fields(case, {'scenario', 'segment_id', 'variable', 'target_price', 'lower', 'upper'}, 'reverse no_solution case')
            try:
                solve_reverse_dcf(audit['valuation'], input_bridges=audit['schema_version'] in INPUT_BRIDGES_SCHEMAS, **case)
            except ReverseNoSolutionError:
                continue
            raise ValueError('reverse no_solution claim has a solution')


def validate_audit(audit, document, *, root=None, d5_instances=False, values_out=None):
    validate_document(document)
    require(document['meta'].get('generator') in REPORT_GENERATORS, 'research audit requires declared generator')
    fields(audit, {'schema_version', 'identity', 'valuation', 'discounts', 'risks',
                   'constraints', 'release_all_of', 'baseline', 'p1_basis'}
           | ({'valuation_review'} if audit.get('schema_version') in VALUATION_SCHEMAS else set()), 'research audit')
    require(audit['schema_version'] in SUPPORTED_SCHEMAS, 'research audit schema mismatch')
    require((document['meta']['schema_version'] == 'stock-research/v4') == (audit['schema_version'] in SCOPED_SCHEMAS), 'price/audit contract mismatch')
    fields(audit['identity'], {'code', 'generator', 'valuation_date', 'currency'}, 'audit identity')
    for key, value in audit['identity'].items():
        require(value == document['meta'][key], 'research audit identity mismatch: ' + key)
    pm = document['price_map']
    model = audit['valuation']
    require(isinstance(model, dict), 'valuation: expected object')
    kind = model.get('kind')
    values = None
    if kind == 'profit_pe':
        fields(model, {'kind', 'currency', 'amount_unit', 'shares', 'fx_to_quote',
                       'horizon', 'profit_basis', 'scenarios'}, 'valuation')
        require(model['amount_unit'] == '100_million', 'profit_pe uses explicit 100_million units')
        string(model['currency'], 'valuation.currency')
        string(model['horizon'], 'valuation.horizon')
        string(model['profit_basis'], 'valuation.profit_basis')
        shares = number(model['shares'], 'shares', positive=True)
        require(shares == shares.to_integral_value(), 'shares must be actual whole shares')
        fx = number(model['fx_to_quote'], 'fx_to_quote', positive=True)
        if model['currency'] == document['meta']['currency']:
            require(fx == 1, 'same-currency fx must be 1')
        fields(model['scenarios'], set(SCENARIOS), 'scenarios')
        values = {}
        for label, row in model['scenarios'].items():
            fields(row, {'revenue', 'net_margin', 'adjustments', 'profit', 'pe', 'equity_value'}
                   | ({'equity_adjustments'} if audit['schema_version'] in CAPITAL_SCHEMAS else set()), label)
            revenue = number(row['revenue'], label + '.revenue', positive=True)
            margin = number(row['net_margin'], label + '.net_margin')
            require(-1 <= margin <= 1, 'net_margin uses fraction, not percent points')
            require(isinstance(row['adjustments'], list), label + '.adjustments must be a list')
            adjustment, adjustment_ids = Decimal(0), set()
            for item in row['adjustments']:
                fields(item, {'id', 'amount', 'reason', 'source'}, 'profit adjustment')
                ident = string(item['id'], 'adjustment.id')
                require(ident not in adjustment_ids, 'duplicate profit adjustment')
                adjustment_ids.add(ident)
                string(item['reason'], 'adjustment.reason')
                string(item['source'], 'adjustment.source')
                adjustment += number(item['amount'], 'adjustment.amount')
            profit = revenue * margin + adjustment
            close(row['profit'], profit, label + '.profit')
            pe = number(row['pe'], label + '.pe', positive=True)
            require(profit > 0, 'profit_pe requires positive normalized earnings')
            equity = number(row['profit'], label + '.profit') * pe
            if audit['schema_version'] in CAPITAL_SCHEMAS:
                require(isinstance(row['equity_adjustments'], list), label + '.equity_adjustments must be a list')
                for item in row['equity_adjustments']:
                    fields(item, {'id', 'amount', 'reason', 'source'}, 'equity adjustment')
                    ident = string(item['id'], 'equity_adjustment.id')
                    require(ident not in adjustment_ids, 'duplicate profit/equity adjustment ID')
                    adjustment_ids.add(ident)
                    string(item['reason'], 'equity_adjustment.reason')
                    string(item['source'], 'equity_adjustment.source')
                    equity += number(item['amount'], 'equity_adjustment.amount')
            close(row['equity_value'], equity, label + '.equity_value')
            values[label] = number(row['equity_value'], label + '.equity_value') * Decimal(100_000_000) / shares * fx
            require(pm['v50'] is not None, 'profit_pe requires quoted V50')
            require(quote_round(values[label], document['meta']['currency']) == number(pm['v50'][label], label),
                    'research audit V50 mismatch: ' + label)
    elif kind == 'dcf_fcff':
        require(audit['schema_version'] in VALUATION_SCHEMAS, 'dcf_fcff requires audit-v4 or later')
        try:
            from .research_valuation import evaluate_dcf
        except ImportError:
            from research_valuation import evaluate_dcf
        values = evaluate_dcf(model, input_bridges=audit['schema_version'] in INPUT_BRIDGES_SCHEMAS)['values']
        if model['currency'] == document['meta']['currency']:
            require(number(model['fx_to_quote'], 'fx') == 1, 'same-currency fx must be 1')
        require(pm['v50'] is not None, 'DCF requires quoted V50')
        for key, value in values.items():
            require(quote_round(value, document['meta']['currency']) == number(pm['v50'][key], key),
                    'research audit DCF V50 mismatch: ' + key)
    else:
        fields(model, {'kind', 'reason'} | ({'unrounded_v50'} if kind == 'other' else set()), 'valuation')
        require(kind in ('other', 'unavailable'), 'unsupported audit valuation kind')
        string(model['reason'], 'valuation.reason')
        if kind == 'unavailable':
            require(pm['p1'] is None, 'unavailable valuation cannot retain new P1')
        else:
            fields(model['unrounded_v50'], set(SCENARIOS), 'unrounded_v50')
            require(pm['v50'] is not None, 'other valuation requires V50')
            values = {key: number(value, 'unrounded_v50', positive=True)
                      for key, value in model['unrounded_v50'].items()}
            for key, value in values.items():
                require(quote_round(value, document['meta']['currency']) == number(pm['v50'][key], 'v50'),
                        'research audit unrounded V50 mismatch: ' + key)

    if audit['schema_version'] in VALUATION_SCHEMAS:
        validate_valuation_review(audit, document)

    require(isinstance(audit['risks'], list), 'risks: expected list')
    risks, economic_keys = {}, set()
    for risk in audit['risks']:
        fields(risk, {'id', 'description', 'owner', 'scope', 'source'}
               | ({'economic_key'} if audit['schema_version'] in INPUT_BRIDGES_SCHEMAS else set()), 'risk')
        if audit['schema_version'] in INPUT_BRIDGES_SCHEMAS:
            key = string(risk['economic_key'], 'risk.economic_key')
            require(key not in economic_keys, 'duplicate economic_key: ' + key)
            economic_keys.add(key)
        ident = string(risk['id'], 'risk.id')
        require(ident not in risks, 'duplicate risk ID: ' + ident)
        require(risk['owner'] in (*DISCOUNTS, 'revenue', 'margin', 'multiple', 'eligibility',
                                  *(['equity_adjustment'] if audit['schema_version'] in CAPITAL_SCHEMAS else [])),
                'risk owner must be a single valuation/eligibility/discount bucket')
        for key in ('description', 'scope', 'source'):
            string(risk[key], 'risk.' + key)
        risks[ident] = risk
    if audit['schema_version'] == SCHEMA:
        try:
            from . import research_neutral
        except ImportError:
            import research_neutral
        research_neutral.validate(audit['valuation_review']['neutral_review'], risks.values(), document)
    previous = baseline_values(audit, root)
    fields(audit['discounts'], set(DISCOUNTS), 'discounts')
    factor, charged = Decimal(1), set()
    for key, entry in audit['discounts'].items():
        fields(entry, {'value', 'range', 'risk_ids', 'reason', 'change'}, key)
        value = None if entry['value'] is None else number(entry['value'], key)
        bounds = entry['range']
        if value is None:
            require(audit['schema_version'] in INPUT_BRIDGES_SCHEMAS and pm['p1'] is None, 'unknown discount requires audit-v5 or later and null P1')
            require(audit['valuation_review']['input_basis']['residual_discount']['status'] == 'unresolved',
                    'unknown discount requires unresolved residual_discount')
            require(bounds is None, 'unknown discount range must be null')
            low = high = None
        else:
            require(0 <= value < 1, key + ' outside [0,1)')
            require(isinstance(bounds, list) and len(bounds) == 2, key + ': range requires two bounds')
            low, high = (number(item, key + '.range') for item in bounds)
            require(0 <= low <= value <= high < 1, key + ': value outside justified range')
        string(entry['reason'], key + '.reason')
        ids = text_list(entry['risk_ids'], key + '.risk_ids', empty=value is None or value == 0)
        require(value is None or value > 0 or not ids, 'zero discount must not charge risk IDs')
        for ident in ids:
            require(ident in risks and risks[ident]['owner'] == key,
                    'risk already absorbed elsewhere or wrong owner: ' + ident)
            require(ident not in charged, 'risk charged more than once: ' + ident)
            charged.add(ident)
        change = entry['change']
        fields(change, {'kind', 'reason', 'evidence'}, key + '.change')
        string(change['reason'], key + '.change.reason')
        text_list(change['evidence'], key + '.change.evidence', empty=True)
        if previous is None or previous[key]['value'] is None:
            require(change['kind'] == 'initial', 'no baseline: mark discount as initial')
        elif value == previous[key]['value'] and (previous[key]['range'] is None or [low, high] == previous[key]['range']):
            require(change['kind'] == 'unchanged', 'unchanged discount requires unchanged classification')
        else:
            require(change['kind'] in ('new_evidence', 'correction', 'model_change', 'method_change'),
                    'discount drift without classified justification: ' + key)
            require(change['evidence'], 'changed discount requires evidence/correction reference: ' + key)
        factor = factor * (1 - value) if factor is not None and value is not None else None
    require({ident for ident, risk in risks.items() if risk['owner'] in DISCOUNTS} == charged,
            'residual risk must be charged exactly once, or assigned to its actual non-price owner')
    fields(audit['p1_basis'], set((pm['p1'] or {}).keys()) - ({'base'} if (pm['p1'] or {}).get('base') is None else set()), 'p1_basis')
    for quote, scenario in audit['p1_basis'].items():
        require(values is not None and factor is not None and scenario in SCENARIOS, 'P1 requires an explicit scenario basis')
        require(quote_round(values[scenario] * factor, document['meta']['currency']) == number(pm['p1'][quote], 'P1'),
                'research audit P1 formula disagrees with explicit report quote: ' + quote)

    if values_out is not None and values is not None:
        values_out.update(values)
    if audit['schema_version'] in SCOPED_SCHEMAS:
        unresolved = validate_scoped_controls(audit, document, root=root, d5_instances=d5_instances)
        return {'schema_version': audit['schema_version'], 'status': 'passed', 'discount_factor': float(factor) if factor is not None else None,
                'unresolved_constraints': unresolved,
                'scope': 'declared calculations, typed controls and state consistency; not economic truth or execution'}
    require(isinstance(audit['constraints'], list), 'constraints: expected list')
    unresolved, ids, effects = set(), set(), set()
    for constraint in audit['constraints']:
        fields(constraint, {'id', 'effect', 'status', 'reason', 'release_conditions'}, 'constraint', optional={'clearance'})
        ident = string(constraint['id'], 'constraint.id')
        require(ident not in ids, 'duplicate constraint ID')
        ids.add(ident)
        effect, status = constraint['effect'], constraint['status']
        require(effect in ('freeze', 'eligibility', 'reject', 'unavailable'), 'invalid constraint effect')
        require(status in ('blocking', 'unknown', 'clear', 'not_applicable'), 'invalid constraint status')
        string(constraint['reason'], 'constraint.reason')
        blocked = status in ('blocking', 'unknown')
        text_list(constraint['release_conditions'], 'release_conditions', empty=not blocked)
        if not blocked:
            continue
        unresolved.add(ident)
        effects.add(effect if status == 'blocking' else ('freeze' if effect == 'reject' else effect))
        require(pm['mode'] != 'buy_candidate', 'unresolved constraint forbids buy_candidate: ' + ident)
        if effect == 'freeze':
            require(pm['mode'] in ('frozen', 'rejected', 'unavailable'),
                    'freeze constraint cannot be hidden as tracking/observation: ' + ident)
        if effect == 'reject' and status == 'blocking':
            require(pm['mode'] == 'rejected', 'confirmed rejection requires rejected mode')
        if effect == 'unavailable':
            require(pm['p1'] is None, 'core valuation input missing: no new P1')
        if effect == 'reject' and status == 'unknown':
            require(pm['mode'] in ('frozen', 'rejected', 'unavailable'), 'unresolved red-line review requires freeze')
    release = text_list(audit['release_all_of'], 'release_all_of', empty=True)
    require(set(release) == unresolved,
            'release must require ALL unresolved constraints; no any-of or omitted blocker')
    for constraint in audit['constraints']:
        if constraint['id'] != 'D5' or constraint['status'] == 'not_applicable':
            continue
        clearance = constraint.get('clearance')
        fields(clearance, {'stage', 'evidence'}, 'D5.clearance')
        stage = clearance['stage']
        require(stage in ('deepening', 'unknown', 'waiting_review', 'rebuild_pending_company_review',
                          'rebuild_review_complete'), 'D5: invalid clearance stage')
        text_list(clearance['evidence'], 'D5.clearance.evidence', empty=True)
        if constraint['status'] == 'clear':
            require(stage == 'rebuild_review_complete' and bool(clearance['evidence']),
                    'D5: R21 exit/waiting is not full rebuilding and company review clearance')
        else:
            require(stage != 'rebuild_review_complete', 'D5 clearance stage disagrees with unresolved status')
    if pm['mode'] == 'frozen':
        require(bool(effects & {'freeze', 'unavailable'}), 'frozen mode requires an explicit unresolved freeze/core constraint')
    if pm['mode'] == 'rejected':
        require('reject' in effects, 'rejected mode requires a confirmed rejection constraint')
    if pm['mode'] == 'unavailable':
        require('unavailable' in effects, 'unavailable mode requires an explicit core-input constraint')
    return {'schema_version': LEGACY_SCHEMA, 'status': 'passed', 'discount_factor': float(factor) if factor is not None else None,
            'unresolved_constraints': sorted(unresolved),
            'scope': 'declared calculations, risk ownership and state consistency; not source truth or economic validity'}


def preserves_active_action(previous, current):
    """Compare only declared conservative transitions, not an action total order.

    Missing core inputs and confirmed rejection have distinct release evidence;
    a different restriction cannot silently replace either under the same ID.
    Legacy audit/v1 stores the same exposure action as ``effect``.
    """
    old_action = previous.get('action', previous.get('effect'))
    conservative_actions = {
        'eligibility': {'eligibility', 'freeze', 'reject', 'unavailable', 'invalidated', 'exit_required'},
        'freeze': {'freeze', 'reject'},
        'reject': {'reject'},
        'unavailable': {'unavailable'},
        'review_holding': {'review_holding', 'invalidated', 'exit_required'},
        'invalidated': {'invalidated', 'exit_required'},
        'exit_required': {'exit_required'},
    }
    if current['action'] not in conservative_actions.get(old_action, set()):
        return False
    if previous['status'] == 'blocking' and old_action in {'reject', 'invalidated', 'exit_required'}:
        return current['status'] == 'blocking'
    return True


def d5_instances_enabled(canonical):
    """Use the report's verified method bytes, independent of the live method."""
    return D5_INSTANCE_MARKER in canonical.splitlines()


def _requires_d5_stage(ident, d5_instances):
    if not d5_instances:
        return ident == 'D5'
    # Whitespace cannot bypass the stage check. Keep the full original ID in
    # the scope, evidence and baseline lookups below.
    ident = ident.strip()
    if ident.startswith('D5:'):
        string(ident[3:], 'D5 instance')
        return True
    return ident == 'D5' or ident in D5_REBUILD_IDS


def validate_scoped_controls(audit, document, *, root=None, d5_instances=False):
    """Audit is authoritative; lightweight controls are a checked projection."""
    scopes = {'entry', 'add', 'holding'}
    actions = {'freeze', 'eligibility', 'reject', 'unavailable', 'review_holding', 'invalidated', 'exit_required'}
    require(isinstance(audit['constraints'], list), 'constraints: expected list')
    rules = {}
    unresolved = {scope: [] for scope in scopes}
    for rule in audit['constraints']:
        fields(rule, {'id', 'scope', 'status', 'action', 'reason', 'release_conditions'}, 'constraint', optional={'clearance', 'lifecycle'})
        ident = string(rule['id'], 'constraint.id')
        require(ident not in rules, 'duplicate constraint ID')
        rules[ident] = rule
        targets = text_list(rule['scope'], 'constraint.scope')
        require(set(targets) <= scopes, 'invalid constraint scope')
        status, action = rule['status'], rule['action']
        require(isinstance(status, str) and status in {'blocking', 'unknown', 'clear', 'not_applicable'}, 'invalid constraint status')
        require(isinstance(action, str) and action in actions, 'invalid constraint action')
        string(rule['reason'], 'constraint.reason')
        active = status in {'blocking', 'unknown'}
        require(rule.get('lifecycle', 'persistent') in {'persistent', 'runtime', 'observation'}, 'invalid constraint lifecycle')
        require(not active or rule.get('lifecycle', 'persistent') == 'persistent',
                'only persistent research restrictions enter unresolved controls')
        text_list(rule['release_conditions'], 'release_conditions', empty=not active)
        issues = research_control_links.scope_errors(rule)
        if issues:
            raise ValueError(ident + ': ' + ' | '.join(issues))
        if active:
            for scope in targets:
                unresolved[scope].append(ident)
        clearance = rule.get('clearance')
        if status == 'clear' or clearance is not None:
            fields(clearance, {'evidence'}, 'clearance', optional={'stage', 'covers'})
            text_list(clearance['evidence'], 'clearance.evidence', empty=status != 'clear')
            if 'covers' in clearance:
                coverage = text_list(clearance['covers'], 'clearance.covers', empty=True)
                require(all(re.fullmatch(r'[0-9a-f]{64}', item) for item in coverage), 'invalid clearance claim coverage')
        if _requires_d5_stage(ident, d5_instances) and status != 'not_applicable':
            fields(clearance, {'stage', 'evidence'}, 'D5.clearance', optional={'covers'})
            require(clearance['stage'] in {'deepening', 'unknown', 'waiting_review', 'rebuild_pending_company_review', 'rebuild_review_complete'}, 'invalid D5 stage')
            if status == 'clear':
                require(clearance['stage'] == 'rebuild_review_complete' and clearance['evidence'], 'D5 waiting is not full clearance')
            else:
                require(clearance['stage'] != 'rebuild_review_complete', 'D5 clearance contradicts unresolved status')
    fields(audit['release_all_of'], scopes, 'release_all_of')
    for scope in scopes:
        text_list(audit['release_all_of'][scope], 'release_all_of.' + scope, empty=True)
        require(set(audit['release_all_of'][scope]) == set(unresolved[scope]), 'release must include ALL scope blockers: ' + scope)
    # A fresh eligible summary cannot erase a previously unresolved restriction.
    if audit['baseline'] is not None:
        prior_text = (Path(root) / audit['baseline']['report_path']).read_text(encoding='utf-8')
        if START in prior_text:
            prior = extract_audit(prior_text)
            for old in prior.get('constraints', []):
                if old.get('status') not in {'blocking', 'unknown'}:
                    continue
                ident = old['id']
                # Publication state in an older report is history. Only the CSV
                # publisher may carry it forward or clear it against a new quote.
                if ident == PUBLICATION_PRICE_ID and ident not in rules:
                    continue
                require(ident in rules, 'unresolved baseline constraint omitted: ' + ident)
                row = rules[ident]
                old_scopes = set(old.get('scope', ['entry', 'add']))
                if row['status'] in {'blocking', 'unknown'}:
                    require(old_scopes <= set(row['scope']), 'unresolved baseline scope narrowed: ' + ident)
                    require(preserves_active_action(old, row),
                            'unresolved baseline restriction must be explicitly cleared before downgrade or replacement: ' + ident)
                else:
                    clearance = row.get('clearance')
                    require(isinstance(clearance, dict) and bool(clearance.get('evidence')), 'baseline release requires evidence: ' + ident)
                    # Only untagged historical baselines retain the old omission
                    # allowance; dropping lifecycle from this report cannot opt in.
                    if 'lifecycle' in old or 'covers' in clearance:
                        require(constraint_claim_sha256(old) in clearance.get('covers', []),
                                'baseline release coverage misses unresolved claim: ' + ident)
                    if _requires_d5_stage(ident, d5_instances):
                        require(clearance.get('stage') == 'rebuild_review_complete',
                                'D5 baseline release requires completed rebuilding and company review')
    pm = document['price_map']
    active_entry = [rules[k] for k in unresolved['entry']]
    if any(r['action'] == 'reject' and r['status'] == 'blocking' for r in active_entry):
        require(pm['mode'] == 'rejected', 'confirmed rejection requires rejected mode')
    if any(r['action'] == 'freeze' or (r['action'] == 'reject' and r['status'] == 'unknown') for r in active_entry):
        require(pm['mode'] in {'frozen', 'rejected', 'unavailable'}, 'freeze cannot hide in observation')
    if any(r['action'] == 'unavailable' for r in active_entry):
        require(pm['p1'] is None, 'core input unavailable cannot retain new P1')
    required = {'frozen': {'freeze', 'unavailable', 'reject'}, 'rejected': {'reject'}, 'unavailable': {'unavailable'}}
    if pm['mode'] in required:
        require(any(r['action'] in required[pm['mode']] for r in active_entry), 'restricted mode needs actual entry constraint')
    controls = document['research_controls']
    for scope in ('entry', 'add'):
        rows = [rules[k] for k in unresolved[scope]]
        expected = 'blocked' if any(r['status'] == 'blocking' for r in rows) else ('unknown' if rows else 'eligible')
        require(controls[scope]['status'] == expected, 'control summary differs from audit: ' + scope)
        require(set(controls[scope]['refs']) == set(unresolved[scope]), 'control refs must cover exact scope blockers: ' + scope)
    hold = [rules[k] for k in unresolved['holding']]
    confirmed = {r['action'] for r in hold if r['status'] == 'blocking'}
    expected = ('exit_required' if 'exit_required' in confirmed else 'invalidated' if 'invalidated' in confirmed
                else 'review_required' if hold else 'normal')
    allowed = {expected, 'unknown'} if hold and all(r['status'] == 'unknown' for r in hold) else {expected}
    require(controls['holding']['status'] in allowed, 'holding summary differs from audit')
    require(set(controls['holding']['refs']) == set(unresolved['holding']), 'holding refs differ from audit')
    for item in document['monitoring']:
        issues = research_control_links.monitoring_errors(item, rules)
        if issues:
            raise ValueError(item['id'] + ': ' + ' | '.join(issues))
    return {scope: sorted(ids) for scope, ids in unresolved.items()}


def render_checks(audit, document):
    # New DCF views are independent of a notebook/CLI caller's Decimal context.
    # Frozen legacy rendering retains its original implementation.
    if audit['schema_version'] in VALUATION_SCHEMAS:
        with localcontext(Context(prec=50)):
            return _render_checks(audit, document)
    return _render_checks(audit, document)


def _render_checks(audit, document):
    """Single human-readable calculation table, bound to the audit inputs."""
    model, pm = audit['valuation'], document['price_map']
    lines = [VIEW_START, '研究一致性核算（金额为模型币种亿元，价格为报价币种/股）：']
    if model['kind'] == 'profit_pe':
        lines += ['', '| 情景 | 收入 | 经常净利率 | 利润调整 | 经常归母利润 | PE | 权益价值 | V50 |',
                  '|---|---:|---:|---:|---:|---:|---:|---:|']
        if audit['schema_version'] in CAPITAL_SCHEMAS:
            lines[-2] = lines[-2].replace('| 权益价值 |', '| 权益调整 | 权益价值 |')
            lines[-1] += '---:|'
        for key in SCENARIOS:
            row = model['scenarios'][key]
            adjustment = sum((number(item['amount'], 'adjustment') for item in row['adjustments']), Decimal(0))
            entries = [key, row['revenue'], decimal_text(number(row['net_margin'], 'margin') * 100) + '%',
                       adjustment, row['profit'], row['pe'], row['equity_value'], pm['v50'][key]]
            if audit['schema_version'] in CAPITAL_SCHEMAS:
                entries.insert(6, sum((number(item['amount'], 'equity_adjustment') for item in row['equity_adjustments']), Decimal(0)))
            lines.append('| ' + ' | '.join(cell(decimal_text(v) if isinstance(v, (Decimal, float, int)) else v) for v in entries) + ' |')
    elif model['kind'] == 'dcf_fcff':
        try:
            from .research_valuation import evaluate_dcf
        except ImportError:
            from research_valuation import evaluate_dcf
        result = evaluate_dcf(model, input_bridges=audit['schema_version'] in INPUT_BRIDGES_SCHEMAS)
        lines += ['', '| 情景 | 经营价值 | 权益调整 | 权益价值 | V50 |', '|---|---:|---:|---:|---:|']
        for key in SCENARIOS:
            row = result['details'][key]
            entries = [key, row['enterprise_value'], row['equity_adjustments'], row['equity_value'], pm['v50'][key]]
            lines.append('| ' + ' | '.join(cell(decimal_text(v) if isinstance(v, (Decimal, float, int)) else v) for v in entries) + ' |')
        lines += ['', '| 情景 | 分部 | 年 | NOPAT | FCFF | 现值 |', '|---|---|---:|---:|---:|---:|']
        for key in SCENARIOS:
            for segment in result['details'][key]['segments']:
                for year in segment['years']:
                    entries = [key, segment['id'], year['year'], *[format(year[k], '.6f') for k in ('nopat','fcff','present_value')]]
                    lines.append('| ' + ' | '.join(cell(v) for v in entries) + ' |')
        lines += ['', '| 情景 | 分部 | 显式期现值 | 终值首年NOPAT | 终值再投资 | 终值现值 |', '|---|---|---:|---:|---:|---:|']
        for key in SCENARIOS:
            for segment in result['details'][key]['segments']:
                entries = [key, segment['id'], *[format(segment[k], '.6f') for k in ('explicit_pv','terminal_nopat','terminal_reinvestment','terminal_pv')]]
                lines.append('| ' + ' | '.join(cell(v) for v in entries) + ' |')
    else:
        lines += ['', '估值链适用性：' + cell(model['kind'] + '；' + model['reason'])]
    if audit['schema_version'] in VALUATION_SCHEMAS:
        review = audit['valuation_review']
        lines += ['', '估值假设与市价差异（检查声明及算术，不证明预测正确）：']
        for key in ('base_case', 'method_choice', 'pe_crosscheck'):
            lines.append('- ' + key + '：' + cell(review[key]))
        lines += ['- 市价核对：' + cell(json.dumps(review['market_check'], ensure_ascii=False, sort_keys=True, default=json_number)),
                  '- 反向DCF条件解：' + cell(json.dumps(review['reverse_dcf'], ensure_ascii=False, sort_keys=True, default=json_number))]
    if audit['schema_version'] in INPUT_BRIDGES_SCHEMAS:
        lines += ['', '输入依据与未决缺口：' + cell(json.dumps(audit['valuation_review']['input_basis'], ensure_ascii=False, sort_keys=True, default=json_number))]
    if audit['schema_version'] in AVAILABILITY_SCHEMAS and audit['valuation_review']['availability_review'] is not None:
        availability = audit['valuation_review']['availability_review']
        lines += ['', '估值可用性复核：' + cell(availability['decision_reason']),
                  '', '| 输入 | 已尝试的方法 | 边界依据或失败原因 | 价值影响 | 裁决 |',
                  '|---|---|---|---|---|']
        for attempt in availability['attempts']:
            values = [', '.join(attempt['inputs'])] + [attempt[key] for key in ('method', 'bounds_or_failure', 'impact', 'conclusion')]
            lines.append('| ' + ' | '.join(cell(value) for value in values) + ' |')
        lines += ['', '条件结果及适用限制：' + cell(availability['diagnostic_summary']),
                  '下一项有效证据：' + cell(availability['next_evidence'])]
    if audit['schema_version'] == SCHEMA:
        try:
            from . import research_neutral
        except ImportError:
            import research_neutral
        lines += research_neutral.render(audit['valuation_review']['neutral_review'], cell)
    lines += ['', '| 折扣 | 取值 | 论证区间 | 独占风险ID | 变化分类 |', '|---|---:|---|---|---|']
    factor = Decimal(1)
    for key in DISCOUNTS:
        entry = audit['discounts'][key]
        if entry['value'] is None:
            factor = None
            lines.append(f"| {key} | 未决 | 未决 | {cell(', '.join(entry['risk_ids']))} | {cell(entry['change']['kind'])} |")
            continue
        value = number(entry['value'], key)
        factor = factor * (1 - value) if factor is not None else None
        bounds = '—'.join(decimal_text(number(v, key) * 100) + '%' for v in entry['range'])
        lines.append(f"| {key} | {decimal_text(value * 100)}% | {bounds} | {cell(', '.join(entry['risk_ids']) or '无额外扣减')} | {cell(entry['change']['kind'])} |")
    lines += ['', '总折扣乘数：' + (decimal_text(factor) if factor is not None else '未决') + '；用途：' + pm['mode'] + '。',
              '明确报价：P1=' + json.dumps(pm['p1'], ensure_ascii=False, sort_keys=True, default=json_number) +
              ('；T1=' + json.dumps(pm['t1'], ensure_ascii=False, sort_keys=True, default=json_number) if audit['schema_version'] in SCOPED_SCHEMAS else '；P2=' + json.dumps(pm['p2'], ensure_ascii=False, sort_keys=True, default=json_number)) + '。',
              '', '| 约束 | 作用 | 状态 | 依据 |', '|---|---|---|---|']
    for row in audit['constraints']:
        values = [row[k] for k in ('id', 'action' if audit['schema_version'] in SCOPED_SCHEMAS else 'effect', 'status', 'reason')]
        if audit['schema_version'] in SCOPED_SCHEMAS:
            values[1] = ','.join(row['scope']) + ': ' + values[1]
        lines.append('| ' + ' | '.join(cell(v) for v in values) + ' |')
    if audit['schema_version'] in SCOPED_SCHEMAS:
        lines += ['', '| 范围 | 当前研究状态 | 未解约束ID |', '|---|---|---|']
        for scope in ('entry', 'add', 'holding'):
            control = document['research_controls'][scope]
            lines.append('| ' + ' | '.join(cell(v) for v in (scope, control['status'], ', '.join(control['refs']) or '无')) + ' |')
    lines += ['', '恢复前须同时解除全部仍有效约束：' + cell(json.dumps(audit['release_all_of'], ensure_ascii=False, sort_keys=True) if audit['schema_version'] in SCOPED_SCHEMAS else ('、'.join(audit['release_all_of']) or '无未解约束')) + '。', VIEW_END]
    return '\n'.join(lines)


def constraint_claim_sha256(rule):
    """Shared cross-repository content identity; not proof of evidence truth."""
    content = {k:v for k,v in rule.items() if k not in {
        'scope', 'status', 'clearance', 'variants', 'claims', 'latest_review', 'conflicting_evidence'}}
    if content.get('lifecycle') == 'persistent':
        content.pop('lifecycle')
    raw = json.dumps(content, sort_keys=True, ensure_ascii=False, separators=(',', ':'),
                     allow_nan=False, default=json_number).encode()
    return hashlib.sha256(raw).hexdigest()


def _validate_delivery_control_ownership(audit, document):
    """Only the publisher can declare price availability. Narrative history is allowed."""
    for field, items in (('audit.constraints', audit.get('constraints')), ('monitoring', document.get('monitoring'))):
        if isinstance(items, list):
            for index, item in enumerate(items):
                if isinstance(item, dict) and item.get('id') == PUBLICATION_PRICE_ID:
                    raise ValueError(f'{PUBLICATION_PRICE_ID} is publisher-owned: {field}[{index}].id')
    controls = document.get('research_controls')
    release = audit.get('release_all_of')
    for scope in ('entry', 'add', 'holding'):
        summary = controls.get(scope) if isinstance(controls, dict) else None
        refs = summary.get('refs') if isinstance(summary, dict) else None
        if isinstance(refs, list) and PUBLICATION_PRICE_ID in refs:
            raise ValueError(f'{PUBLICATION_PRICE_ID} is publisher-owned: research_controls.{scope}.refs')
        required = release.get(scope) if isinstance(release, dict) else None
        if isinstance(required, list) and PUBLICATION_PRICE_ID in required:
            raise ValueError(f'{PUBLICATION_PRICE_ID} is publisher-owned: audit.release_all_of.{scope}')


def validate_report(report, document, *, root=None, expected_baseline=None, require_lifecycle=False,
                    require_acceptance=False, expected_schema=None, new_delivery=False, d5_instances=False, decision_review=None):
    audit = extract_audit(report)
    require(isinstance(audit, dict), 'research audit must be an object')
    if new_delivery and document.get('meta', {}).get('schema_version') == 'stock-research/v4':
        _validate_delivery_control_ownership(audit, document)
        rules = audit.get('constraints')
        for rule in (rules if isinstance(rules, list) else []):
            if not isinstance(rule, dict) or 'clearance' not in rule:
                continue
            clearance = rule['clearance']
            require(isinstance(clearance, dict), 'clearance: expected object (omit when absent)')
            if 'stage' in clearance:
                string(clearance['stage'], 'clearance.stage (omit when absent)')
    if expected_schema is not None:
        require(audit.get('schema_version') == expected_schema, 'frozen audit contract mismatch')
    values = {}
    result = validate_audit(audit, document, root=root, d5_instances=d5_instances, values_out=values)
    if require_lifecycle:
        require(audit['schema_version'] in SCOPED_SCHEMAS, 'new controls semantics require scoped audit')
        for rule in audit['constraints']:
            require('lifecycle' in rule, 'new controls require explicit lifecycle')
    if expected_baseline is not None:
        require(audit['baseline'] is not None, 'prepared research baseline must not be dropped')
        for key in ('report_path', 'sha256'):
            require(audit['baseline'][key] == expected_baseline[key], 'prepared research baseline mismatch: ' + key)
    require(report.count(VIEW_START) == report.count(VIEW_END) == 1,
            'research audit: require exactly one rendered calculation view')
    require(render_checks(audit, document) in report,
            'research audit: visible calculation view differs from audited inputs/quotes')
    try:
        from . import research_acceptance
    except ImportError:
        import research_acceptance
    # Explicit new blocks are never ignored by a legacy/default check.
    if require_acceptance or research_acceptance.START in report or research_acceptance.END in report:
        result['acceptance'] = research_acceptance.validate(
            report, audit, root=root, numeric_review=bool((decision_review or {}).get('numeric_review')))
    if decision_review is not None:
        try:
            from . import research_decision_review
        except ImportError:
            import research_decision_review
        result['decision_review'] = research_decision_review.validate(report, audit, document, decision_review, values=values)
        if decision_review.get('holding_disposition'):
            research_decision_review.verify_visible_disposition(report, result['decision_review'].get('holding_disposition'))
        if decision_review.get('t1_cash'):
            research_decision_review.verify_visible_cash(report, result['decision_review']['holding'])
    return result


def audit_json(value, depth=0):
    """Emit Decimal inputs as JSON numbers without a binary float round trip."""
    if isinstance(value, Decimal):
        require(value.is_finite(), 'nonfinite audit input')
        return str(value)
    if not isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, allow_nan=False)
    if isinstance(value, dict):
        left, right = '{', '}'
        parts = (json.dumps(k, ensure_ascii=False) + ': ' + audit_json(v, depth+1) for k, v in value.items())
    else:
        left, right = '[', ']'
        parts = (audit_json(v, depth+1) for v in value)
    if not value:
        return left + right
    newline = '\n' + '  ' * depth
    indent = newline + '  '
    return left + indent + (',' + indent).join(parts) + newline + right


def encode_audit(audit, *, exact):
    if exact:
        return audit_json(audit)
    # Historical renderings are bound by report and baseline hashes.
    return json.dumps(audit, ensure_ascii=False, indent=2, allow_nan=False, default=json_number)


def isolate_report(report, document, *, root=None, exact=False):
    """Update only isolation state in a derived report; source bytes stay intact."""
    audit = extract_audit(report)
    require('METHOD_COMPATIBILITY' not in {row['id'] for row in audit['constraints']},
            'method compatibility isolation already recorded')
    rule = dict(id='METHOD_COMPATIBILITY', status='blocking',
        reason='发布前方法或采纳证据接续变化，适用性待复核；保留原价格',
        release_conditions=['取得兼容性核验及本公司受影响判断复评凭证'])
    if audit['schema_version'] in SCOPED_SCHEMAS:
        rule.update(action='freeze', scope=['entry', 'add'], lifecycle='persistent')
        for scope in ('entry', 'add'):
            audit['release_all_of'][scope].append('METHOD_COMPATIBILITY')
    else:
        rule['effect'] = 'freeze'
        audit['release_all_of'].append('METHOD_COMPATIBILITY')
    if 'control-review/v1' in report:
        if __package__:
            from . import research_control_review
        else:
            import research_control_review
        report = research_control_review.add_isolation(report, rule)
    audit['constraints'].append(rule)
    pattern = re.escape(START) + r'.*?' + re.escape(END)
    replacement = START + '\n```json\n' + encode_audit(audit, exact=exact) + '\n```\n' + END
    report = re.sub(pattern, lambda _: replacement, report, count=1, flags=re.S)
    report = re.sub(re.escape(VIEW_START) + r'.*?' + re.escape(VIEW_END),
                    lambda _: render_checks(audit, document), report, count=1, flags=re.S)
    try:
        from . import research_acceptance
    except ImportError:
        import research_acceptance
    if research_acceptance.START in report:
        report = research_acceptance.refresh_recovery(report, audit)
    validate_report(report, document, root=root)
    return report


def render_report_block(audit, document, *, root=None, d5_instances=False, values_out=None, exact=False):
    validate_audit(audit, document, root=root, d5_instances=d5_instances)
    encoded = encode_audit(audit, exact=exact)
    # The visible table and downstream reviews bind to the persisted audit.
    serialized = json.loads(encoded, parse_float=Decimal) if audit['schema_version'] in VALUATION_SCHEMAS else audit
    validate_audit(serialized, document, root=root, d5_instances=d5_instances, values_out=values_out)
    return (render_checks(serialized, document) + '\n\n<details><summary>计算、风险归属与解除条件审计输入</summary>\n\n'
            + START + '\n```json\n' + encoded
            + '\n```\n' + END + '\n\n</details>\n')


def published_control_review(report, *, root, task, request, role):
    """Accept old seals; require the review when the original stock input was marked."""
    root = Path(root).resolve()
    run = root/'output/runs/investment'/request['valuation_date']/request['batch_id']
    manifest = run/'framework-snapshot/manifest.json'
    if not manifest.is_file() or 'control_reviews' not in load_json(manifest):
        require('control-review/v1' not in report and not (manifest.parent/'control-priors').exists(),
                'control review missing frozen input')
        return None
    if __package__:
        from . import research_runner as runner, research_control_review as review
    else:
        import research_runner as runner, research_control_review as review
    require(run.resolve() == run and run.is_relative_to(root), 'control review outside run')
    checked, _, _, prepared = runner.verify_prepared(
        run, (run/'request.json').read_bytes(), root, include_supplement=True)
    generator = 'codex' if role == 'synthesis' else role
    require(checked == request and task in checked['tasks'] and (task['task_id'], generator) in prepared,
            'control review request mismatch')
    if role == 'synthesis':
        # load_synthesis has already replayed the exact anonymous input table.
        catalog = runner.control_catalog(run, runner.snapshot_hashes(run)[1], task, role)
    else:
        catalog = prepared[task['task_id'], role]['control_catalog']
    items = review.validate(report, extract_audit(report), catalog, verified_peers=role == 'synthesis')
    if catalog.get('require_r6_evidence'):
        # Verified releases of unpublished private baselines must never be
        # credited against a restriction first published after this freeze.
        for ident, item in items.items():
            if ident.startswith('R6_') and item['mode'] in ('clear', 'not_applicable'):
                item.setdefault('evidence_by_scope', {})
    return items


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('check', 'render', 'claims'))
    parser.add_argument('--price-map', type=Path)
    parser.add_argument('--report', type=Path)
    parser.add_argument('--audit', type=Path)
    parser.add_argument('--control-catalog', type=Path, help='frozen authoring input for control-review/v1')
    parser.add_argument('--acceptance', type=Path, help='new evidence/recovery JSON, render only')
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--require-lifecycle', action='store_true', help='new controls semantics; legacy check remains readable')
    parser.add_argument('--require-acceptance', action='store_true', help='new evidence/all-of gate; preserve legacy checks')
    parser.add_argument('--d5-instances', action='store_true', help='apply D5 stages to named plans for d5-instance-stage v1')
    parser.add_argument('--t1-claims', action='store_true', help='check T1 retained cash and counterfactual quotes in the report')
    parser.add_argument('--numeric-review', action='store_true', help='check explicit numeric claims and R14 context')
    parser.add_argument('--delivery-preflight', action='store_true', help='use exact decimal audit rendering and report the P1 scenario bridge')
    parser.add_argument('--t1-cash', action='store_true', help='verify distribution ledger and joint T1 branches')
    parser.add_argument('--t1-direction', action='store_true', help='also verify the holding counter direction')
    parser.add_argument('--t1-selection', action='store_true', help='validate the evidence-based T1 boundary')
    parser.add_argument('--decision-review', action='store_true', help='validate the stock-review-v1 worksheet')
    parser.add_argument('--dividend', action='store_true', help='check dividend coverage for a manual review')
    parser.add_argument('--holding-check', action='store_true', help='check held unpriced disposition, using the frozen run when supplied')
    parser.add_argument('--decision-request', type=Path, help='also enforce prior scoped controls in this frozen request')
    parser.add_argument('--expected-schema', choices=sorted(SUPPORTED_SCHEMAS), help='enforce frozen audit version')
    args = parser.parse_args(argv)
    try:
        if args.control_catalog:
            if __package__:
                from . import research_control_review as review
            else:
                import research_control_review as review
            catalog = load_json(args.control_catalog)
        if args.command == 'claims':
            require(args.audit is not None, 'claims requires --audit')
            draft = load_json(args.audit)
            if args.control_catalog:
                review.assemble(draft, catalog)
            require('control_review' not in draft, 'references require --control-catalog')
            rules = draft['constraints']
            print(json.dumps({r['id']:constraint_claim_sha256(r) for r in rules}, ensure_ascii=False))
            return
        require(args.price_map is not None, 'check/render requires --price-map')
        document = load_json(args.price_map)
        if args.t1_claims:
            require(args.command == 'check', '--t1-claims requires a complete report, use check')
            args.numeric_review = True
        if args.numeric_review:
            args.delivery_preflight = True
        if args.command == 'check':
            require(args.report is not None, 'check requires --report')
            prior = None
            report = args.report.read_text()
            if args.control_catalog:
                review.validate(report, extract_audit(report), catalog)
            if __package__:
                from . import research_decision_review, research_exchange
            else:
                import research_decision_review, research_exchange
            if not args.holding_check and document['meta'].get('schema_version') == 'stock-research/v4':
                canonical = (args.decision_request.parent/'framework-snapshot/investment_framework.md'
                             if args.decision_request else None)
                if canonical is not None and canonical.is_file():
                    args.holding_check = research_decision_review.holding_method(canonical.read_bytes())
                else:
                    args.holding_check = research_decision_review.manual_holding_method(args.root, report, document['meta'])
            if args.holding_check:
                args.delivery_preflight = True
            if args.delivery_preflight:
                args.t1_cash = True
            if args.t1_cash or args.t1_direction or args.t1_selection or args.decision_review or args.decision_request or args.dividend:
                prior = {'constraints': [], 'strategy': 'dividend' if args.dividend else None}
                if args.decision_request or args.holding_check:
                    meta = document['meta']
                    if args.decision_request:
                        # Use the runner's request parser for exact equality with the original task.
                        request = (research_exchange.load_request(args.decision_request)
                                   if args.holding_check else load_json(args.decision_request))
                        tasks = [t for t in request['tasks'] if t['code'] == meta['code']]
                        require(len(tasks) == 1 and request['valuation_date'] == meta['valuation_date'],
                                'wrong review request')
                        if args.holding_check:
                            prior = research_decision_review.frozen_review(
                                document, task=tasks[0], methods=args.root, batch_id=request['batch_id'],
                                generator=meta['generator'])
                            require('holding_proof' in prior, 'holding check not enabled for this batch')
                        else:
                            prior = research_decision_review.controls(tasks[0])
                            if args.dividend:
                                prior['strategy'] = 'dividend'
                    else:
                        prior.update(holding_disposition='v1', holding_proof=research_decision_review.live_proof(
                            args.root, meta['code'], meta['valuation_date']))
                if args.numeric_review:
                    prior['numeric_review'] = 'v1'
                if args.t1_claims:
                    prior['t1_claims'] = 'v1'
                if args.delivery_preflight:
                    prior['delivery_preflight'] = 'v1'
                if args.t1_cash:
                    prior['t1_cash'] = 'v1'
                if args.t1_direction or args.t1_cash:
                    prior['t1_direction'] = 'v1'
                if args.t1_selection or args.t1_direction or args.t1_cash:
                    prior['t1_selection'] = 'v1'
            print(json.dumps(validate_report(report, document, root=args.root, decision_review=prior,
                                            d5_instances=args.d5_instances,
                                            require_lifecycle=args.require_lifecycle,
                                            require_acceptance=args.require_acceptance, expected_schema=args.expected_schema), ensure_ascii=False))
        else:
            require(args.audit is not None, 'render requires --audit')
            audit = load_json(args.audit)
            block = review.assemble(audit, catalog) if args.control_catalog else ''
            values = {}
            rendered = render_report_block(audit, document, root=args.root, d5_instances=args.d5_instances,
                                           exact=args.delivery_preflight, values_out=values)
            if args.numeric_review:
                if __package__:
                    from . import research_numeric_review
                else:
                    import research_numeric_review
                research_numeric_review.check(rendered, audit, values)
            if args.acceptance is not None:
                try:
                    from . import research_acceptance
                except ImportError:
                    import research_acceptance
                rendered += '\n\n' + research_acceptance.render_block(
                    load_json(args.acceptance), audit, root=args.root, numeric_review=args.numeric_review)
            print(rendered + ('\n\n' + block if block else ''))
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(2, 'Research consistency failed: ' + str(exc) + '\n')


if __name__ == '__main__':
    main()
