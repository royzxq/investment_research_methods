"""Observation only. Never validate, change a price, or provide a routing input."""
from decimal import Decimal, localcontext
import json
from math import prod

EPS = Decimal('1e-10')


def dec(value):
    x = Decimal(str(value))
    if not x.is_finite():
        raise ValueError('nonfinite')
    return x


def basis_for(inputs, key, value, net):
    entry = inputs.get(key) if isinstance(inputs, dict) else None
    if entry == 'v50':
        return value
    if entry == 'net':
        return net
    if isinstance(entry, dict) and isinstance(entry.get('source'), str) and entry['source'].strip():
        try:
            amount = dec(entry.get('amount'))
            if amount > 0 and amount <= Decimal('1e100'):
                return amount
        except ArithmeticError:
            pass
    return None


def flag(amount, lo, hi):
    if amount is None:
        return 'basis_unknown'
    if amount > hi + EPS:
        return 'above'
    if amount < lo - EPS:
        return 'below'
    return 'within'


def _diagnose(audit, sheet, values):
    rows = []
    if not audit['p1_basis']:
        return dict(status='no_p1', rows=[])
    if not sheet['residual']:
        return dict(status='no_charge', rows=[])
    rates = {k: dec(item['value']) for k,item in audit['discounts'].items()}
    declared = sheet.get('discount_basis', {})
    r22 = sheet.get('r22') or {}
    for quote, scenario in audit['p1_basis'].items():
        value = dec(values[scenario])
        full = value * prod(1-d for d in rates.values())
        # Only an explicitly comparable base quote has an independently supported cap.
        capped = quote == 'base' and 'limit' in r22
        before = dec(r22['before']) if capped else rates['d_base']
        for key, residual in sheet['residual'].items():
            lo, hi = map(dec, residual['loss'])
            net = value * prod(1-d for k,d in rates.items() if k != key)
            rate = rates[key]
            ordinary = before if key == 'd_base' else rate
            basis = basis_for(declared.get(quote) if isinstance(declared,dict) else None, key, value, net)
            actual = basis*ordinary if basis is not None else None
            gross = value*ordinary
            marginal = net*ordinary
            row = dict(quote=quote, scenario=scenario, key=key, v50=value, p1=full, loss=[lo,hi],
                       final_rate=rate, business_rate=ordinary, declared_basis=basis, priced=actual,
                       comparison=flag(actual, lo, hi), v50_reference=gross, business_impact=marginal,
                       removed_fixed=net*rate, reference_flag=flag(gross, lo, hi),
                       impact_flag=flag(marginal, lo, hi))
            if marginal > hi + EPS and gross > hi + EPS:
                row['review'] = 'explain_excess'
            elif marginal < lo - EPS and lo-EPS <= gross <= hi+EPS:
                row['review'] = 'multiplication_only'
            if capped:
                limit = dec(r22['limit'])
                before_limit = value * prod(1-d for k,d in rates.items() if k != 'd_base')
                ordinary_p1 = before_limit * (1-before)
                removed = before_limit if key == 'd_base' else ordinary_p1/(1-rate)
                row.update(r22_increment=before_limit*(rates['d_base']-before),
                           r22_uncovered=max(Decimal(0), ordinary_p1-limit),
                           removed_reapplying_r22=min(removed, limit)-min(ordinary_p1, limit))
            rows.append(row)
    return dict(status='observed', rows=rows)


def pricing(audit, values, quotes):
    """One bridge per actual P1. Positive rates mean a reduction vs the stated basis."""
    if not audit['p1_basis']:
        return []
    base = dec(values['base'])
    retained = prod((1-dec(d['value']) for d in audit['discounts'].values()), start=Decimal(1))
    rows = []
    for quote, scenario in audit['p1_basis'].items():
        selected = dec(values[scenario])
        p1 = selected * retained
        rows.append(dict(quote=quote, base_v50=base, scenario=scenario, selected_v50=selected,
                         scenario_reduction=1-selected/base, retained=retained, explicit_discount=1-retained,
                         effective_reduction=1-p1/base, unrounded_p1=p1, quoted_p1=dec(quotes[quote])))
    return rows


def diagnose(audit, sheet, values, *, quotes=None):
    """Use the audit's unrounded per-share scenario values. Keep failures out of delivery."""
    try:
        with localcontext() as ctx:
            ctx.prec = 36
            try:
                result = json.loads(json.dumps(_diagnose(audit, sheet, values), default=float, allow_nan=False))
            except Exception as exc:
                result = dict(status='unavailable', reason=type(exc).__name__, rows=[])
            if quotes is not None:
                # Zero charges still allow substantial shifts from the base case.
                try:
                    result['pricing'] = json.loads(json.dumps(pricing(audit, values, quotes),
                                                             default=float, allow_nan=False))
                except Exception as exc:
                    result.update(pricing=[], pricing_gap=type(exc).__name__)
            return result
    except Exception as exc:
        return dict(status='unavailable', reason=type(exc).__name__, rows=[])


def instructions():
    return ('复算表顶层可选discount_basis，按P1报价键再按收费键填"v50"、"net"（其余折扣后）'
            '或{amount,source}自定每股基数。缺失仅列参考，乘积影响不可加总，R22另列。折扣诊断不阻断。\n')
