"""Read-only rehearsal of the local Grok assembly. No runner, routing or other seat inputs."""
import hashlib
import json
from pathlib import Path
import sys

if __package__:
    from . import earnings_scorecard, research_consistency, stock_ai_watchlist, stock_price_map
    from . import research_decision_review, research_discount_diagnostics
    from .research_exchange import _strict_json, _report_sections
    from .research_shared_evidence import regular_bytes
else:
    import earnings_scorecard, research_consistency, stock_ai_watchlist, stock_price_map
    import research_decision_review, research_discount_diagnostics
    from research_exchange import _strict_json, _report_sections
    from research_shared_evidence import regular_bytes


# Three helpers (control_links, t1_selection and t1_cash) are already present.
MODULES = (
    'research_grok_preflight', 'research_grok_draft', 'research_decision_review',
    'research_discount_diagnostics', 'research_valuation', 'research_neutral',
    'research_acceptance', 'research_consistency', 'research_exchange', 'research_paths',
    'research_quota', 'research_shared_evidence', 'stock_price_map', 'dividend_data',
    'stock_ai_watchlist', 'earnings_scorecard',
)
CONTEXT = 'preflight-inputs.json'


SYNTHESIS_NOTES = ('最强反证', '未决缺口', '控制变化', '估值重算')
SYNTHESIS_MARKER = '\n@@SYNTHESIS-INPUT@@\n'


def validate_synthesis(section, reports):
    """Report every invalid visible §0 decision before a draft is submitted."""
    seen, errors = set(), []
    for line in section.splitlines():
        key, sep, text = line.strip().partition('｜')
        if not sep or not (key in SYNTHESIS_NOTES or key.startswith('裁决 ')):
            continue
        if key in seen:
            errors.append('duplicate synthesis decision: ' + key)
        seen.add(key)
        if key.startswith('裁决 '):
            side = key.removeprefix('裁决 ')
            fields = text.split('｜')
            if side not in reports or len(fields) != 3 or fields[0] not in ('采纳', '部分采纳', '不采纳', '待核'):
                errors.append('invalid anonymous synthesis decision: ' + key)
                continue
            _, quote, text = fields
            if not (8 <= len(quote.strip()) <= 300 and '〔已隐去〕' not in quote and quote in reports[side]):
                errors.append('synthesis quotation not in the cited report or outside 8–300 characters: ' + key)
        if len(text.strip()) < 8:
            errors.append('missing synthesis explanation: ' + key)
    required = set(SYNTHESIS_NOTES) | {'裁决 ' + side for side in reports}
    if required - seen:
        errors.append('missing visible synthesis decisions: ' + ', '.join(sorted(required - seen)))
    if errors:
        raise ValueError(' | '.join(errors))


def final_reports(prompt):
    """Read exactly the anonymous prose presented to the final author for citation checks."""
    _, marker, payload = prompt.partition(SYNTHESIS_MARKER)
    if not marker:
        raise ValueError('missing synthesis report material')
    bodies = _strict_json(payload.encode(), 'synthesis visible reports')
    if (not isinstance(bodies, dict) or set(bodies) not in ({'A', 'B'}, {'A', 'B', 'C'})
            or not all(isinstance(s, str) and s.strip() for s in bodies.values())):
        raise ValueError('invalid synthesis report material')
    return bodies


def inputs(request, task, frozen, digest, *, synthesis=False):
    """Project only existing stock-local facts, own baseline and method bindings."""
    market = task['data_pack_meta'].get('market_data') or {}
    anchor = dict(trade_date=market.get('trade_date'), latest=dict(close=(market.get('latest') or {}).get('close')))
    data = dict(request={k: request[k] for k in ('batch_id', 'valuation_date')},
                task=dict(name=task['name'], code=task['code'], data_pack=dict(sha256=task['data_pack']['sha256']),
                          data_pack_meta=dict(market_data=anchor)),
                frozen={k: frozen[k] for k in ('decision_review', 'frameworks', 'research_validation',
                                                'research_baseline', 'targets', 'earnings_input',
                                                'd5_instances', 'ai_watchlist', 'delivery')},
                digest=digest)
    catalog = frozen.get('control_catalog')
    if catalog is not None:
        if not synthesis and catalog['peers']:
            raise ValueError('peer references are restricted to synthesis')
        data['frozen']['control_catalog'] = catalog
    return json.dumps(data, ensure_ascii=False, allow_nan=False, sort_keys=True).encode()


def observe(section, audit, values, quote):
    try:
        sheet = research_decision_review.extract(section)
        return research_discount_diagnostics.diagnose(audit, sheet, values, quotes=quote['p1'])
    except Exception as exc:
        return dict(status='unavailable', reason=type(exc).__name__, rows=[])


def check_pair(report, price, root, request, task, frozen, digest):
    """Check the rendered bytes too. The runner still verifies the actual published inputs."""
    doc = _strict_json(price, 'price map')
    if doc['meta']['schema_version'] != frozen['delivery']['price_schema']:
        raise ValueError('price schema mismatch')
    stock_price_map.validate_document(doc)
    stock_price_map.validate_price_references(doc)
    stock_price_map.validate_t1_delivery(doc)
    stock_price_map.validate_monitoring_delivery(doc, quality=True)
    zero = _report_sections(report)[0]
    stock_ai_watchlist.validate_decision(zero, frozen['ai_watchlist'], frozen['decision_review']['strategy'])
    bindings = (request['batch_id'], task['data_pack']['sha256'], digest, *frozen['frameworks'].values())
    if not all(key in zero for key in bindings):
        raise ValueError('missing visible section 0 bindings')
    body = report.decode('utf-8')
    if frozen['earnings_input'] is not None:
        earnings_scorecard.validate_report(body, frozen['earnings_input'], request['batch_id'], doc)
    return research_consistency.validate_report(
        body, doc, root=root, new_delivery=True, d5_instances=frozen['d5_instances'],
        decision_review=frozen['decision_review'], expected_baseline=frozen['research_baseline'],
        expected_schema=frozen['research_validation'], require_lifecycle=True, require_acceptance=True)


def preview(workspace, draft):
    if __package__:
        from . import research_grok_draft as grok
    else:
        import research_grok_draft as grok
    if draft not in (grok.DRAFT, 'retry-1/' + grok.DRAFT):
        raise ValueError('use agent/grok-draft.json or retry-1/agent/grok-draft.json')
    config = _strict_json(regular_bytes(workspace, CONTEXT), 'preflight inputs')
    raw = regular_bytes(workspace, draft)
    result = dict(draft_sha256=hashlib.sha256(raw).hexdigest(), status='failed', errors=[])
    try:
        # The workspace is also the evidence root. Do not resolve runner-relative
        # paths or publish a temporary report, receipt or route.
        report, _ = grok.assemble_bytes(raw, workspace, workspace, bundle_path=workspace/'evidence/bundle.json',
                                        **config, observations=result)
        if config.get('synthesis'):
            reports = final_reports(regular_bytes(workspace, 'case.txt').decode())
            validate_synthesis(_report_sections(report)[0], reports)
    except (ValueError, OSError) as exc:
        result['errors'] = str(exc).split(' | ')
    else:
        result['status'] = 'passed'
    return result


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: python3 -B research_grok_preflight.py [retry-1/]agent/grok-draft.json')
    try:
        summary = preview(Path(__file__).resolve().parent, sys.argv[1])
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
    print(json.dumps(summary, ensure_ascii=False, allow_nan=False, indent=2))
    sys.exit(0 if summary['status'] == 'passed' else 1)
