"""Freeze publication eligibility once. Expose only the current author's own templates."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

if __package__:
    from . import research_consistency as audit, research_control_review as review
    from .research_exchange import _artifact, _strict_json, _timestamp, require
    from .stock_ai_watchlist import cutoff
else:
    import research_consistency as audit, research_control_review as review
    from research_exchange import _artifact, _strict_json, _timestamp, require
    from stock_ai_watchlist import cutoff


def _rules(raw, task, role, until):
    text = raw.decode('utf-8')
    if audit.START not in text:
        return {}
    data = audit.extract_audit(text)
    identity = data['identity']
    require(identity['code'] == task['code'] and identity['generator'] == role
            and identity['valuation_date'] <= until[:10], 'control baseline identity mismatch')
    rules = {}
    for rule in data.get('constraints', []):
        ident = rule['id']
        if rule['status'] in ('blocking', 'unknown') and ident != audit.PUBLICATION_PRICE_ID:
            require(ident not in rules, 'duplicate baseline control')
            rules[ident] = rule
    return rules


def _review_groups(data):
    """Only project a complete partition of an existing row. Never infer membership."""
    hints = data.get('review_groups', [])
    if not isinstance(hints, list):
        return {}
    rows = {(r['id'], r['scope']): r for r in data['constraints']}
    result = {}
    for hint in hints:
        if (not isinstance(hint, dict) or set(hint) != {'id', 'scope', 'groups', 'conflict'}
                or not isinstance(hint['id'], str) or not hint['id'].startswith('R6_')
                or hint['scope'] not in ('entry', 'add') or type(hint['conflict']) is not bool):
            return {}
        key = hint['id'], hint['scope']
        row = rows.get(key)
        groups = hint['groups']
        if (not row or key in result or row['covered'] or row.get('stage', '') is not None
                or not isinstance(groups, list) or not groups
                or not all(isinstance(g, list) and g and all(isinstance(c, str) for c in g) for g in groups)
                or not any(len(g) > 1 for g in groups)):
            return {}
        indices = {c:i for i,c in enumerate(row['claims'], 1)}
        if (len(indices) != len(row['claims'])
                or sorted(c for g in groups for c in g) != sorted(indices)):
            return {}
        result[key] = dict(conflict=hint['conflict'], positions=[[indices[c] for c in g] for g in groups])
    return result


def _query(ai, root, task, until):
    code = task['code']
    command = [str(ai/'myenv/bin/python'), '-B', 'scripts/research_control_prior.py',
               '--code', code, '--cutoff', until]
    try:
        result = subprocess.run(command + ['--review-groups'], cwd=ai, check=True, timeout=30, capture_output=True)
    except subprocess.CalledProcessError as exc:
        if exc.returncode != 2 or not (exc.stderr or b'').rstrip().endswith(b'unrecognized arguments: --review-groups'):
            raise
        result = subprocess.run(command, cwd=ai, check=True, timeout=30, capture_output=True)
    data = _strict_json(result.stdout, 'control prior')
    require(data['schema'] == 'research-control-prior/v1' and data['code'] == code
            and data['cutoff'] == until and isinstance(data['constraints'], list), 'wrong control prior')
    publication = data['publication']
    if not publication:
        require(not data['constraints'] and data['synthesis'] is None, 'unpublished prior controls')
    else:
        require(_timestamp(publication['available_at'], 'publication') <= cutoff(until)
                and re.fullmatch('[a-f0-9]{64}', publication['seal_sha256'])
                and re.fullmatch('[a-f0-9]{64}', publication['evidence_ref']['sha256']),
                'invalid control publication')
    seen = set()
    for row in data['constraints']:
        key = row['id'], row['scope']
        require(key not in seen and row['scope'] in ('entry', 'add', 'holding')
                and row['status'] in ('blocking', 'unknown') and row['claims']
                and all(re.fullmatch('[a-f0-9]{64}', c) for c in row['claims'])
                and set(row['covered']) <= set(row['claims']), 'invalid control obligation')
        seen.add(key)
        row.pop('review_groups', None)
    # The presence of the option marks the new verifier, independently of
    # whether any private hint can be shown to a particular author.
    if 'review_groups' in data and not _review_groups(data):
        data['review_groups'] = []
    data['final_rules'] = {}
    if data['synthesis']:
        ref = data['synthesis']
        path, raw = _artifact(ref, root, 'prior synthesis')
        match = re.fullmatch(r'research/investment/companies/(\d{4}-\d\d-\d\d)/' + task['task_id']
            + '/synthesis/[a-f0-9]{32}/investment-' + code.split('.')[0] + r'-\1-research-codex\.md', ref['path'])
        require(match and path == root/ref['path'] and match[1] <= until[:10], 'wrong synthesis prior')
        data['final_rules'] = _rules(raw, task, 'codex', until)
    return data


def freeze(folder, root, request, write_new):
    root = Path(root).resolve()
    ai = root.parent/'ai_investment'
    if not (ai/'scripts/research_control_prior.py').is_file():
        return None
    entries = {}
    for task in request['tasks']:
        meta = task['data_pack_meta']
        times = [request['created_at'], request['valuation_date']]
        for part in (meta, meta.get('historical_valuation_revision') or {}):
            if part.get('evidence_cutoff'):
                times.append(part['evidence_cutoff'])
        until = min(map(cutoff, times)).isoformat()
        try:
            data = _query(ai, root, task, until)
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, AttributeError) as exc:
            # No fallback to an older convenient publication. Full research is still required.
            data = dict(code=task['code'], cutoff=until, constraints=[], final_rules={}, review_groups=[],
                        gap=type(exc).__name__)
        relative = 'control-priors/' + task['task_id'] + '.json'
        raw = json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()
        write_new(folder/relative, raw)
        (folder/relative).chmod(0o444)
        entries[task['task_id']] = dict(path=relative, sha256=hashlib.sha256(raw).hexdigest())
    return dict(version=review.VERSION, entries=entries)


def bind(prompt, snapshot, task):
    if 'control_reviews' not in snapshot:
        return prompt
    marker = snapshot['control_reviews']
    require(marker['version'] == review.VERSION, 'unsupported control review')
    digest = marker['entries'][task['task_id']]['sha256']
    return ('复核输入 ' + review.VERSION + ' ' + digest + '。完整稿按本端目录复核，禁止读取其他角色的材料。\n').encode() + prompt


def control_catalog(run, snapshot, task, role):
    if 'control_reviews' not in snapshot:
        return None
    marker = snapshot['control_reviews']
    task_id = task['task_id']
    entry = marker['entries'][task_id]
    require(marker['version'] == review.VERSION and entry['path'] == 'control-priors/'+task_id+'.json',
            'wrong control review input')
    folder = run/'framework-snapshot'
    _, raw = _artifact(entry, folder, 'control prior')
    data = _strict_json(raw, 'control prior')
    require(data['code'] == task['code'], 'wrong control listing')
    if role == 'synthesis':
        old = data['final_rules']
    else:
        old = {}
        ref = snapshot['research_baselines'][task_id+'/'+role]
        if ref:
            require(ref['path'] == 'research-baselines/'+task_id+'-'+role+'.md', 'wrong control baseline role')
            _, raw = _artifact(dict(path=ref['path'], sha256=ref['sha256']), folder, 'control baseline')
            old = _rules(raw, task, role, data['cutoff'])
    # Legacy effect-only definitions still require review, never treat them as templates.
    prior_ids = sorted(old)
    old = {k:r for k,r in old.items() if r.get('scope') and r.get('action') and 'effect' not in r}
    rows = [r for r in data['constraints'] if r['id'] in old and r['scope'] in old[r['id']]['scope']]
    current = {(r['id'],r['scope']):r for r in rows}
    allowed = {}
    for ident, rule in old.items():
        digest = audit.constraint_claim_sha256(rule)
        targets = [current.get((ident, s)) for s in rule['scope']]
        if targets and all(r and r['action'] == rule['action'] and r['status'] == rule['status']
                           and r['stage'] == (rule.get('clearance') or {}).get('stage')
                           and digest in r['claims'] and digest not in r['covered'] for r in targets):
            # Persistent is the v4 default. Both identity functions omit it.
            allowed[ident] = {'lifecycle':'persistent', **rule}
    # Grouping is a private reading aid, never a source of template permissions.
    hints = _review_groups(data)
    for row in rows:
        key = row['id'], row['scope']
        if row['id'] in allowed and key in hints:
            row['review_groups'] = hints[key]
    # Other published scopes supply only coverage checks. They do not
    # authorize a template, reveal an author, or impose another seat's vote.
    coverage = [{k:r[k] for k in ('id', 'scope', 'claims', 'covered')}
                for r in data['constraints'] if (r['id'], r['scope']) not in current]
    return dict(baseline=allowed, prior_ids=prior_ids, peers={}, obligations=rows, coverage=coverage,
                **({'require_r6_evidence':True} if 'review_groups' in data else {}),
                **({'gap':data['gap']} if 'gap' in data else {}))
