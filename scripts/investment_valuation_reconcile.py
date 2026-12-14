"""Read-only arithmetic checks on explicit cases or a structured report audit.

With --report, read the one JSON audit block in a report. Use its own profit_pe
base scenario to reverse the recorded market price. Prose is not interpreted.
This is a diagnostic only, not an acceptance check or a change in eligibility.

Run with a JSON file containing {"cases": [...]}. Each case needs id, source and kind.
For reverse and holding, equity = profit * multiple + net_assets. Use 100 million
model-currency units, whole shares, quote currency per model unit (fx_to_quote),
quote currency per share (price and distributions), and fractional rates.

reverse compares reported_ratio with required profit / comparable base profit.
Only a pre_tax vs after_tax difference for the SAME profit stream can be bridged.
holding compares reported_profit on the multiple's basis with the terminal profit
needed at price (T1). Distributions are one net cash flow per year-end, including
the final year. Terminal net_assets must already exclude these distributions.
tolerance is absolute, in ratio or profit units respectively.
Use null for an unavailable or incomparable reported_ratio / reported_profit.
The status compares recalculated minus reported against tolerance. price_check
uses the recalculation, while price_from_reported_* uses the report's claim.

assets considers only explicitly shared, disjoint component IDs in items[].includes.
overlaps[].amount is the proven amount common to EVERY owner, or null if uncertain.
Absence of a declared overlap does not establish that the assets are disjoint.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from decimal import Context, Decimal, DecimalException, Underflow, localcontext
import json
from pathlib import Path

if __package__:
    from . import research_consistency as consistency
    from .research_valuation import AMOUNT_SCALE
    from .stock_price_map import fields, json_number, load_json, number, quote_value, require, string
else:
    import research_consistency as consistency
    from research_valuation import AMOUNT_SCALE
    from stock_price_map import fields, json_number, load_json, number, quote_value, require, string


_COMMON = {'id', 'kind', 'source'}
_MODEL = _COMMON | {'price', 'shares', 'fx_to_quote', 'net_assets', 'multiple', 'tolerance'}


def _identifier(value, label):
    key = string(value, label)
    require(key == key.strip(), label + ': unexpected surrounding whitespace')
    return key


def _model(case):
    price = number(case['price'], 'price', positive=True)
    shares = number(case['shares'], 'shares', positive=True)
    require(shares == shares.to_integral_value(), 'shares: whole shares required')
    scale = quote_value(AMOUNT_SCALE, case['fx_to_quote'])
    assets = number(case['net_assets'], 'net_assets')
    multiple = number(case['multiple'], 'multiple', positive=True)
    tolerance = number(case['tolerance'], 'tolerance')
    require(tolerance >= 0, 'tolerance: must be nonnegative')
    return price, shares, scale, assets, multiple, tolerance


def _comparison(numerator, denominator, reported, tolerance):
    # Compare before division so a recurring decimal cannot move a boundary.
    if reported is None:
        return dict(status='unknown', reason='missing_reported_value', gap=None, tolerance=tolerance)
    difference = numerator - denominator * reported
    status = 'match' if abs(difference) <= tolerance * denominator else 'mismatch'
    return dict(status=status, gap=difference / denominator, tolerance=tolerance)


def _implied(price, shares, scale, assets, multiple):
    residual = price * shares - assets * scale
    profit = residual / (multiple * scale)
    return residual, profit, (profit * multiple + assets) * scale / shares


def report_reverse(report):
    """Use exactly the capital bridge of the baseline, including signed adjustments."""
    audit = consistency.extract_audit(report)
    require(isinstance(audit, dict) and audit.get('schema_version') in consistency.SUPPORTED_SCHEMAS,
            'expected a supported stock audit')
    try:
        with localcontext(Context(prec=50)) as context:
            context.traps[Underflow] = True
            model = audit['valuation']
            kind = model['kind']
            if kind != 'profit_pe':
                return dict(status='not_applicable', model=kind)
            if audit['schema_version'] not in consistency.VALUATION_SCHEMAS:
                return dict(status='unknown', reason='no_frozen_market_check')
            market = audit['valuation_review']['market_check']
            if market['price'] is None:
                return dict(status='unknown', reason='missing_market_price')
            require(model['amount_unit'] == '100_million', 'expected 100_million')
            row = model['scenarios']['base']
            adjustments = row['equity_adjustments']
            require(isinstance(adjustments, list), 'equity_adjustments: expected list')
            assets = sum((number(a['amount'], 'equity adjustment') for a in adjustments), Decimal(0))
            params = dict(price=market['price'], shares=model['shares'], fx_to_quote=model['fx_to_quote'],
                          net_assets=assets, multiple=row['pe'], tolerance=0)
            price, shares, scale, _, multiple, _ = _model(params)
            if model['currency'] == audit['identity']['currency']:
                require(scale == AMOUNT_SCALE, 'same-currency fx must be 1')
            base = number(row['profit'], 'base profit')
            consistency.close(row['equity_value'], base * multiple + assets, 'base.equity_value')
            residual, required, check = _implied(price, shares, scale, assets, multiple)
            info = dict(model=kind, horizon=model['horizon'], profit_basis=model['profit_basis'],
                        currency=model['currency'], quote_currency=audit['identity']['currency'],
                        as_of=market['as_of'], market_price=price, base_profit=base,
                        multiple=multiple, net_assets=assets, required_profit=required, price_check=check)
            if base <= 0 or required <= 0:
                return dict(info, status='unknown', reason='nonpositive_profit')
            return dict(info, status='calculated', implied_ratio=required/base,
                        implied_multiple=residual/(scale*base))
    except (DecimalException, KeyError, TypeError) as exc:
        raise ValueError('invalid structured valuation input: ' + str(exc)) from exc


def _reverse(case):
    fields(case, _MODEL | {'model_basis', 'base_profit', 'base_basis', 'reported_ratio'},
           'reverse', optional={'tax_rate'})
    price, shares, scale, assets, multiple, tolerance = _model(case)
    for key in ('model_basis', 'base_basis'):
        require(case[key] in ('pre_tax', 'after_tax'), key + ': unsupported profit basis')
    base = number(case['base_profit'], 'base_profit')
    tax = case.get('tax_rate')
    if tax is not None:
        tax = number(tax, 'tax_rate')
        require(0 <= tax < 1, 'tax_rate: expected [0, 1)')
    reported = case['reported_ratio']
    if reported is not None:
        reported = number(reported, 'reported_ratio')

    residual, profit, check = _implied(price, shares, scale, assets, multiple)
    result = dict(required_profit=profit, model_basis=case['model_basis'], reported_ratio=reported,
                  price_check=check)
    if base <= 0 or profit <= 0:
        return dict(result, status='unknown', reason='nonpositive_profit')
    divisor = Decimal(1)
    if case['model_basis'] != case['base_basis']:
        if tax is None:
            return dict(result, status='unknown', reason='missing_tax_bridge')
        if case['model_basis'] == 'after_tax':
            base *= 1 - tax
        else:
            divisor = 1 - tax
    normalized = base / divisor
    numerator, denominator = residual * divisor, scale * base * multiple
    result.update(model_base_profit=normalized, implied_ratio=numerator / denominator,
                  implied_multiple=numerator / (scale * base),
                  price_from_reported_ratio=None if reported is None else
                  (normalized * reported * multiple + assets) * scale / shares)
    return dict(result, **_comparison(numerator, denominator, reported, tolerance))


def _holding(case):
    fields(case, _MODEL | {'annual_return', 'distributions', 'reported_profit'}, 'holding')
    price, shares, scale, assets, multiple, tolerance = _model(case)
    rate = number(case['annual_return'], 'annual_return')
    require(rate > -1, 'annual_return: must exceed -1')
    flows = case['distributions']
    require(isinstance(flows, list) and flows, 'distributions: one entry per year required')
    flows = [number(d, 'distribution') if d is not None else None for d in flows]
    require(all(d is None or d >= 0 for d in flows), 'distributions: must be nonnegative')
    reported = case['reported_profit']
    if reported is not None:
        reported = number(reported, 'reported_profit')
    if None in flows:
        return dict(status='unknown', reason='missing_distribution')

    terminal = price
    for distribution in flows:
        terminal = terminal * (1 + rate) - distribution
    numerator, denominator = terminal * shares - assets * scale, multiple * scale
    profit = numerator / denominator

    def present_value(terminal_profit):
        value = (terminal_profit * multiple + assets) * scale / shares
        for distribution in reversed(flows):
            value = (value + distribution) / (1 + rate)
        return value

    result = dict(years=len(flows), terminal_price=terminal, required_profit=profit,
                  reported_profit=reported, price_check=present_value(profit),
                  price_from_reported_profit=None if reported is None else present_value(reported))
    if profit <= 0 or terminal <= 0:
        return dict(result, status='unknown', reason='nonpositive_terminal_value_or_profit')
    return dict(result, **_comparison(numerator, denominator, reported, tolerance))


def _assets(case):
    fields(case, _COMMON | {'items', 'overlaps'}, 'assets')
    require(isinstance(case['items'], list) and len(case['items']) >= 2, 'items: need at least two')
    require(isinstance(case['overlaps'], list), 'overlaps: expected list')
    owners, amounts, known = defaultdict(list), {}, {}
    incomplete = False
    for item in case['items']:
        fields(item, {'id', 'amount', 'includes'}, 'item')
        key = _identifier(item['id'], 'item.id')
        require(key not in amounts, 'duplicate item id')
        amounts[key] = number(item['amount'], 'item.amount', positive=True)
        components = item['includes']
        if components is None:
            incomplete = True
            continue
        require(isinstance(components, list), 'includes: expected list or null')
        for component in components:
            component = _identifier(component, 'component')
            require(key != component and key not in owners[component], 'self or duplicate inclusion')
            owners[component].append(key)

    # A standalone item can itself be a component. Nested totals require a
    # flat list of disjoint components first, otherwise deductions can overlap.
    for component in amounts.keys() & owners.keys():
        require(not any(component in group for group in owners.values()), 'flatten nested components')
        owners[component].append(component)
    shared = {key: group for key, group in owners.items() if len(group) > 1}
    for overlap in case['overlaps']:
        fields(overlap, {'component', 'amount'}, 'overlap')
        key = _identifier(overlap['component'], 'overlap.component')
        require(key in shared and key not in known, 'duplicate or unshared overlap')
        amount = overlap['amount']
        known[key] = None if amount is None else number(amount, 'overlap.amount', positive=True)

    allocated, total, details = defaultdict(Decimal), Decimal(0), []
    uncertain = False
    for component, group in shared.items():
        amount = known.get(component)
        details.append(dict(component=component, items=group, amount=amount))
        if amount is None:
            uncertain = True
            continue
        for key in group:
            allocated[key] += amount
            require(allocated[key] <= amounts[key], 'overlap exceeds item amount')
        total += (len(group) - 1) * amount
    if uncertain:
        status = 'possible_overlap'
    elif incomplete:
        status = 'unknown'
    else:
        status = 'confirmed_overlap' if shared else 'no_declared_overlap'
    return dict(status=status, shared=details, known_duplicate_amount=total or None,
                duplicate_amount=None if uncertain or incomplete or not shared else total)


def reconcile(document):
    """Recompute cases in isolation. Malformed inputs fail before producing a report."""
    fields(document, {'cases'}, 'document')
    cases = document['cases']
    require(isinstance(cases, list) and cases, 'cases: expected nonempty list')
    checks = {'reverse': _reverse, 'holding': _holding, 'assets': _assets}
    results, seen = [], set()
    with localcontext(Context(prec=50)) as context:
        context.traps[Underflow] = True
        for i, case in enumerate(cases):
            require(isinstance(case, dict), f'cases[{i}]: expected object')
            key = _identifier(case.get('id'), f'cases[{i}].id')
            source = string(case.get('source'), key + '.source')
            kind = string(case.get('kind'), key + '.kind')
            require(key not in seen, 'duplicate case id: ' + key)
            require(kind in checks, key + ': unsupported kind')
            seen.add(key)
            try:
                result = checks[kind](case)
            except (DecimalException, ValueError) as exc:
                raise ValueError(f'{key}: {exc}') from exc
            results.append(dict(id=key, source=source, kind=kind, **result))
    return dict(diagnostic_only=True, cases=results)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--report', action='store_true', help='read a report audit instead of manual cases')
    parser.add_argument('input', help='local JSON file, or Markdown report with --report')
    args = parser.parse_args(argv)
    try:
        if args.report:
            result = dict(diagnostic_only=True, reverse=report_reverse(Path(args.input).read_text(encoding='utf-8')))
        else:
            result = reconcile(load_json(args.input))
        print(json.dumps(result, ensure_ascii=False, indent=2, default=json_number, allow_nan=False))
    except (OSError, ValueError, DecimalException) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
