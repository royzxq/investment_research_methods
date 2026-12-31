"""Resolve explicit control decisions without adding review prose to claim identity."""
from copy import deepcopy
import json
import re

if __package__:
    from .research_exchange import _strict_json
    from .stock_price_map import fields, require, string
else:
    from research_exchange import _strict_json
    from stock_price_map import fields, require, string

VERSION = 'control-review/v1'
_ACTIVE = ('blocking', 'unknown')


def instructions(catalog=None):
    text = (
        '在 audit.control_review 按每个约束 ID 填一项，含 mode 和非空 observation，记录本轮事实、证据及判断。'
        'obligations、coverage 只核对已有范围和解除进度。covered 中的旧主张重新成立须明确 reassert。'
        '每个 prior_ids 都须复核。仅复述、日期更新或原缺口仍在时用 continue，另填 ref 为 baseline，'
        'constraints 仅交 {"id":"原ID"}，程序沿用定义。原规则有阶段或属于 D5 重建时另交本轮 '
        'clearance，含原阶段 stage 和本轮 evidence，不带 covers。终审采纳本轮匿名完整稿可用目录中的 '
        'peer-编号，仅交 id。不得自填 claims。其余方式不填 ref，提交完整规则。'
        '新风险用 new。实质依据、阈值、范围、阶段或解除要求变动用 changed，在 observation 说明具体变化，'
        '将新增风险写入规则。无可靠引用时完整复核并写明缺口。明确恢复已部分解除的主张用 reassert。'
        'clear 和 not_applicable 解除旧限制须给出本轮证据及覆盖指纹，不能凭遗漏、等待或换日解除。'
        '若没有约束，control_review 填空对象。\n'
    )
    if catalog and any('review_groups' in r for r in catalog.get('obligations', [])):
        text += (
            'review_groups.positions 按当前行 claims 从 1 编号，同组可共查解除条件，逐项判断。'
            'conflict 表示历史意见有分歧，不能当作已解除。不能从组内其他成员推定事实。\n'
        )
    if catalog and catalog.get('require_r6_evidence'):
        text += (
            '对 obligations 或 coverage 已列出的 R6_ 实例，只有 clear 或 not_applicable 时必须在 control_review 对应项增加 '
            'evidence_by_scope，如 {"entry":{"完整指纹":[1]},"add":{"完整指纹":[1,2]}}。'
            '每个本次申请解除的范围都要逐一列出 covers 在该范围命中的全部指纹，'
            '值是本条 clearance.evidence 从 1 起的非空序号列表。证据可共用，不能整组代填。'
            '证据不足的主张不得列入 covers，无法核实则保留限制。\n'
        )
    return text


def _restore(row, template, ref, checks):
    """Only the current reviewer supplies a historical rule's stage evidence."""
    ident = row['id']
    require(template and template['id'] == ident and template['status'] in _ACTIVE,
            'control review reference unavailable or mismatched: ' + ident)
    result = deepcopy(template)
    if ref == 'baseline':
        stage = (result.pop('clearance', None) or {}).get('stage')
        if stage or checks._requires_d5_stage(ident, True):
            proof = row.get('clearance')
            fields(proof, {'stage', 'evidence'}, ident + '.clearance')
            require(stage and proof['stage'] == stage, 'control review stage changed: ' + ident)
            checks.text_list(proof['evidence'], ident + '.evidence')
            result['clearance'] = proof
    return result


def _check_evidence(mapping, scopes, targets, covers, evidence, ident):
    require(isinstance(mapping, dict) and set(mapping) == scopes == {r['scope'] for r in targets},
            'wrong evidence scopes: ' + ident)
    require(covers <= {c for r in targets for c in r['claims']}, 'unknown claim in release: ' + ident)
    for row in targets:
        members = mapping[row['scope']]
        require(isinstance(members, dict) and set(members) == covers.intersection(row['claims']),
                'wrong scope evidence coverage: ' + ident)
        for refs in members.values():
            require(isinstance(refs, list) and refs
                    and all(type(n) is int and 1 <= n <= len(evidence) for n in refs)
                    and len(set(refs)) == len(refs), 'invalid evidence reference: ' + ident)


def _disposition(row, item, old, prior, catalog, checks):
    ident, mode = row['id'], item['mode']
    fields(row, {'id', 'scope', 'action', 'status', 'reason', 'release_conditions'}, ident,
           optional={'clearance', 'lifecycle'})
    scopes = set(checks.text_list(row['scope'], ident + '.scope'))
    proof = row.get('clearance', {})
    require(isinstance(proof, dict), 'invalid clearance: ' + ident)
    targets = [r for r in catalog.get('obligations', []) if r['id'] == ident]
    require((not old or set(old['scope']) <= scopes) and all(r['scope'] in scopes for r in targets),
            'prior control scope narrowed: ' + ident)
    targets.extend(r for r in catalog.get('coverage', []) if r['id'] == ident and r['scope'] in scopes)
    if row['status'] not in _ACTIVE:
        require(mode == row['status'] and mode in ('clear', 'not_applicable'), 'wrong release mode: ' + ident)
        if ident in prior or targets or 'evidence_by_scope' in item:
            evidence = checks.text_list(proof.get('evidence'), ident + '.evidence')
            covers = set(checks.text_list(proof.get('covers'), ident + '.covers'))
            require((not old or checks.constraint_claim_sha256(old) in covers)
                    and all(not covers.isdisjoint(r['claims']) for r in targets),
                    'incomplete control coverage: ' + ident)
            if 'evidence_by_scope' in item:
                _check_evidence(item['evidence_by_scope'], scopes, targets, covers, evidence, ident)
            if checks._requires_d5_stage(ident, True):
                require(proof.get('stage') == 'rebuild_review_complete', 'D5 rebuild incomplete: ' + ident)
        return
    require(mode in ('continue', 'new', 'changed', 'reassert') and not (mode == 'new' and ident in prior),
            'invalid mode for active control: ' + ident)
    # A stronger action from another author remains the publisher's obligation.
    require(not old or checks.preserves_active_action(old, row), 'prior control weakened: ' + ident)
    claim = checks.constraint_claim_sha256(row)
    if mode == 'changed' and old:
        require(checks.constraint_claim_sha256(old) != claim or old['status'] != row['status']
                or set(old['scope']) != scopes or (old.get('clearance') or {}).get('stage') != proof.get('stage'),
                'unchanged control requires continue: ' + ident)
    if mode != 'reassert':
        require(all(claim not in r['covered'] for r in targets), 'covered claim needs reassert: ' + ident)
    if item.get('ref') == 'baseline' and targets:
        require(scopes == {r['scope'] for r in targets} and all(
            claim in r['claims'] and row['action'] == r['action'] and row['status'] == r['status']
            and proof.get('stage') == r['stage'] for r in targets), 'stale control reference: ' + ident)


def _check(audit, items, catalog, *, assembling=False, verified_peers=False):
    if __package__:
        from . import research_consistency as checks
    else:
        import research_consistency as checks

    require(isinstance(items, dict) and isinstance(audit.get('constraints'), list), 'missing control review')
    obligations = catalog.get('obligations', [])
    published = {r['id'] for r in obligations + catalog.get('coverage', [])}
    prior = set(catalog['prior_ids']) | set(catalog['baseline']) | {r['id'] for r in obligations}
    seen, resolved = set(), []
    for row in audit['constraints']:
        require(isinstance(row, dict), 'control review requires a constraint object')
        ident = string(row.get('id'), 'constraint.id')
        require(ident not in seen and ident != checks.PUBLICATION_PRICE_ID, 'duplicate or reserved ID: ' + ident)
        seen.add(ident)
        item = items.get(ident)
        required = {'mode', 'observation'}
        if (catalog.get('require_r6_evidence') and ident in published and ident.startswith('R6_')
                and row.get('status') in ('clear', 'not_applicable')):
            required.add('evidence_by_scope')
        fields(item, required, ident + ' review', optional={'ref'})
        string(item['observation'], ident + '.observation')
        mode = item['mode']
        old = catalog['baseline'].get(ident)
        if mode == 'continue':
            ref = string(item.get('ref'), ident + '.ref')
            require(ref == 'baseline' or re.fullmatch(r'peer-[1-9][0-9]*', ref), 'invalid review ref: ' + ident)
            # The publication hook follows full synthesis replay. It sees only the old baseline.
            if ref == 'baseline' or not verified_peers:
                template = old if ref == 'baseline' else catalog['peers'].get(ref)
                expected = _restore(row, template, ref, checks)
                if assembling:
                    optional = {'clearance'} if ref == 'baseline' and 'clearance' in expected else set()
                    fields(row, {'id'}, ident + ' continue', optional=optional)
                    row = expected
                else:
                    require(row == expected, 'control review definition changed: ' + ident)
        else:
            require('ref' not in item, 'only continue can reference a control: ' + ident)
        _disposition(row, item, old, prior, catalog, checks)
        resolved.append(row)
    require(prior <= seen == set(items), 'missing or extra control review ID')
    return resolved


def assemble(audit, catalog):
    """Compile short references before the normal audit and monitoring checks."""
    if catalog is None:
        require('control_review' not in audit, 'unexpected control review on legacy input')
        return ''
    items = audit.get('control_review')
    rows = _check(audit, items, catalog, assembling=True)
    audit['constraints'] = rows
    del audit['control_review']
    return _block(items)


def _block(items):
    raw = json.dumps(items, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    require(VERSION not in raw, 'reserved control review marker')
    raw = raw.replace('--', '\\u002d\\u002d').replace('<', '\\u003c').replace('>', '\\u003e')
    return '<!-- ' + VERSION + '\n```json\n' + raw + '\n```\n-->'


def _extract(report):
    match = re.search(r'^<!-- ' + re.escape(VERSION) + r'\n```json\n([^\n]+)\n```\n-->$', report, re.M)
    require(match and report.count(VERSION) == 1 and '--' not in match[1], 'need one control review block')
    items = _strict_json(match[1].encode(), 'control review')
    return match, items


def add_isolation(report, rule):
    """Record the publisher's extra restriction only on the derived report."""
    match, items = _extract(report)
    require(rule['id'] not in items, 'duplicate review for isolated control')
    items[rule['id']] = dict(mode='new', observation=rule['reason'])
    return report[:match.start()] + _block(items) + report[match.end():]


def validate(report, audit, catalog, *, verified_peers=False):
    """Verify the actual sealed definitions and return the source's decisions for publication."""
    if catalog is None:
        require(VERSION not in report, 'unexpected control review on legacy report')
        return None
    _, items = _extract(report)
    _check(audit, items, catalog, verified_peers=verified_peers)
    return items
