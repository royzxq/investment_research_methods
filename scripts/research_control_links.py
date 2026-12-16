"""Check action scopes and monitoring-to-audit links, also inside a single-stock Grok workspace."""
from decimal import Decimal
import json
from pathlib import Path
import sys

MONITOR_SCOPE = {'entry_constraint': 'entry', 'add_constraint': 'add',
                 'thesis_invalidation': 'holding', 'exit_condition': 'holding'}
MONITOR_STATES = {'triggered': ('blocking',), 'unknown': ('unknown',),
                  'cleared': ('clear', 'not_applicable'), 'watching': ('clear', 'not_applicable')}


def scope_errors(rule):
    action, targets = rule.get('action'), rule.get('scope')
    if not isinstance(targets, list) or not all(isinstance(s, str) for s in targets):
        return ['constraint.scope: expected a list of scopes']
    scopes = set(targets)
    errors = []
    if action in ('freeze', 'reject', 'unavailable') and not {'entry', 'add'} <= scopes:
        errors.append('global restriction must cover entry and add')
    if action in ('review_holding', 'invalidated', 'exit_required') and 'holding' not in scopes:
        errors.append('holding action must include holding scope')
    if action in ('invalidated', 'exit_required') and rule.get('status') == 'blocking' and not {'entry','add','holding'} <= scopes:
        errors.append('confirmed invalidation/exit must block entry and add')
    if action == 'review_holding' and scopes != {'holding'}:
        errors.append('holding review does not silently restrict exposure')
    if action == 'eligibility' and not scopes <= {'entry', 'add'}:
        errors.append('eligibility restriction has exposure scope')
    return errors


def monitoring_errors(item, rules):
    kind, state, ident = item.get('kind'), item.get('state'), item.get('id')
    if kind == 'general':
        return []
    if not isinstance(kind, str) or kind not in MONITOR_SCOPE:
        return ['invalid monitoring kind']
    if not isinstance(state, str) or state not in MONITOR_STATES:
        return ['invalid monitoring state']
    if not isinstance(ident, str) or not ident.strip():
        return ['monitoring.id: expected a nonempty string']
    if ident not in rules:
        if state == 'watching':
            return []
        return [f'control monitoring requires audit ID: {ident} (scope={MONITOR_SCOPE[kind]}, status={"/".join(MONITOR_STATES[state])})']
    rule = rules[ident]
    errors = []
    if rule.get('status') not in MONITOR_STATES[state]:
        errors.append(f'monitoring state differs from audit: expected {"/".join(MONITOR_STATES[state])}')
    clearance = rule.get('clearance')
    if state == 'cleared' and not (isinstance(clearance, dict) and clearance.get('evidence')):
        errors.append('cleared monitoring requires evidence')
    scope = rule.get('scope')
    if not isinstance(scope, list) or MONITOR_SCOPE[kind] not in scope:
        errors.append('monitoring kind differs from audit scope: expected ' + MONITOR_SCOPE[kind])
    return errors


def draft_errors(constraints, monitoring):
    errors, rules = [], {}
    if not isinstance(constraints, list):
        errors.append('audit.constraints: expected list')
        constraints = []
    for i, rule in enumerate(constraints):
        label = f'audit.constraints[{i}]'
        if not isinstance(rule, dict):
            errors.append(f'{label}: expected object')
            continue
        ident = rule.get('id')
        if isinstance(ident, str) and ident.strip():
            if ident in rules:
                errors.append(f'{label}: duplicate constraint ID {ident}')
            rules[ident] = rule
        else:
            errors.append(f'{label}: missing constraint ID')
        if 'stage' in rule:
            errors.append(f'{label} ({ident}): move stage to clearance.stage with clearance.evidence; no top-level stage')
        if rule.get('status') in ('blocking', 'unknown') and rule.get('lifecycle') != 'persistent':
            errors.append(f'{label} ({ident}): active research restrictions must be persistent. '
                          'Keep runtime price triggers in price conditions, and justify ongoing research controls separately.')
        errors.extend(f'{label} ({ident}): {msg}' for msg in scope_errors(rule))
    if not isinstance(monitoring, list):
        return errors + ['quote.monitoring: expected list']
    for i, item in enumerate(monitoring):
        label = f'quote.monitoring[{i}]'
        if not isinstance(item, dict):
            errors.append(f'{label}: expected object')
            continue
        errors.extend(f'{label} ({item.get("id")}): {msg}' for msg in monitoring_errors(item, rules))
    return errors


def cross_checks(draft):
    # Keep this diagnostic usable inside the stock-only workspace without imports.
    errors = []
    audit, earnings, r14 = (draft.get(k) or {} for k in ('audit', 'earnings', 'r14'))
    if len(earnings.get('forecasts') or []) >= 2 and earnings.get('forecast_gap') is not None:
        errors.append('earnings.forecast_gap must be null with two or three forecasts')
    review = (audit.get('valuation_review') or {}).get('neutral_review')
    bridge = (review or {}).get('capital_bridge', {})
    if not isinstance(bridge, dict):
        errors.append('capital_bridge: expected object')
        bridge = {}
    rows = bridge.get('rows')
    if bridge.get('status') in ('reconciled', 'approximate'):
        if not isinstance(rows, list) or not rows:
            errors.append('capital_bridge requires numeric rows or status=unavailable with rows=[]')
        else:
            for i, row in enumerate(rows):
                missing = [key for key in ('opening', 'capex', 'da', 'other', 'closing')
                           if not isinstance(row, dict) or type(row.get(key)) not in (int, float, Decimal)]
                if missing:
                    errors.append(f"capital_bridge.rows[{i}]: {', '.join(missing)} must be numeric. "
                                  '缺少可靠分项时用 status=unavailable、rows=[] 并解释缺口，勿用零占位。')
    elif bridge.get('status') in ('unavailable', 'not_applicable') and rows != []:
        errors.append('capital_bridge: unavailable/not_applicable requires rows=[]')
    if review and 'risk_pricing' in review and 'risks' in audit:
        expected = {r['id'] for r in audit['risks'] if r.get('owner') != 'eligibility'}
        ids = [r.get('risk_id') for r in review['risk_pricing']]
        duplicate = {i for i in ids if ids.count(i) > 1}
        if duplicate or set(ids) != expected:
            errors.append(f'risk_pricing: missing {expected-set(ids)}, unexpected {set(ids)-expected}, duplicate {duplicate}')
    if r14.get('stress_test') in ('failed', 'unknown'):
        rules = {r.get('id'): r for r in audit['constraints']}
        for ident in r14.get('constraint_ids', []):
            if 'R14' not in rules.get(ident, {}).get('reason', ''):
                errors.append(f'r14: {ident} must bind its own R14 claim in reason')
    return errors


if __name__ == '__main__':
    try:
        draft = json.loads(Path(sys.argv[1]).read_bytes())
        issues = draft_errors(draft['audit']['constraints'], draft['quote']['monitoring'])
        issues.extend(cross_checks(draft))
    except (OSError, ValueError, IndexError, KeyError, TypeError, AttributeError) as exc:
        sys.exit(f'Invalid draft: {exc}')
    if issues:
        sys.exit('\n'.join(issues))
    print('Control scopes and monitoring links passed.')
