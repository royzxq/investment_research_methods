"""Point-in-time earnings forecasts embedded in each producer's published research."""
from __future__ import annotations

import argparse
from datetime import date
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

try:
    from .research_exchange import _strict_json, _timestamp, load_results, require
    from .stock_ai_watchlist import cutoff
except ImportError:
    from research_exchange import _strict_json, _timestamp, load_results, require
    from stock_ai_watchlist import cutoff

SCHEMA = 'earnings-scorecard/v1'
PRODUCERS = ('codex', 'dsh', 'grok')
START = '<!-- earnings-scorecard:start -->'
END = '<!-- earnings-scorecard:end -->'
BLOCK = re.compile(re.escape(START) + r'\s*```json\s*\n(.*?)\n```\s*' + re.escape(END), re.S)
ID = re.compile(r'[A-Za-z0-9_-]{1,64}')
BASIS_FIELDS = ('metric', 'basis', 'unit', 'period_start', 'period_end')
TIMING_POLICY = 'verified-publication/v2'


def text(value, name):
    require(isinstance(value, str) and value.strip(), 'earnings scorecard: missing ' + name)
    return value


def day(value):
    require(isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', value), 'invalid earnings date')
    return date.fromisoformat(value).isoformat()


def number(value):
    require(type(value) in (int, float) and Decimal(str(value)).is_finite(), 'earnings scorecard needs a finite number')
    return Decimal(str(value))


def extract(report, *, required=True):
    if not required and START not in report and END not in report:
        return None
    match = BLOCK.search(report)
    require(report.count(START) == report.count(END) == 1 and match, 'missing or ambiguous earnings scorecard block')
    card = _strict_json(match[1].encode(), 'earnings scorecard')
    require(isinstance(card, dict) and card.get('schema') == SCHEMA, 'invalid earnings scorecard schema')
    return card


def completion(root, report_path, report_hash, card):
    """Only a completed producer receipt can establish when the forecast was available."""
    batch = card['batch_id']
    require(isinstance(batch, str) and re.fullmatch('[a-f0-9]{32}', batch), 'invalid earnings batch ID')
    run = root/'output/runs/investment'/card['valuation_date']/batch
    task = report_path.parent.name
    folder = run/'execution'/task/card['generator']
    report = {'path': report_path.relative_to(root).as_posix(), 'sha256': report_hash}

    def matches(entry):
        return (entry.get('status') == 'completed' and entry.get('task_id') == task
                and entry.get('generator') == card['generator'] and entry.get('report') == report)

    for attempt in (folder, folder/'retry-1'):
        path = attempt/'entry.json'
        if path.is_file():
            entry = _strict_json(path.read_bytes(), 'earnings publication receipt')
            if matches(entry):
                return _timestamp(entry['completed_at'], 'forecast completion').isoformat()
        elif (attempt/'accepted.json').is_file() and (run/'request.json').is_file():
            try:
                accepted = load_results(attempt/'accepted.json', run/'request.json', root,
                                        grok_supplement=card['generator'] == 'grok')
            except FileNotFoundError:
                continue
            for entry in accepted['results']:
                if matches(entry):
                    return _timestamp(entry['completed_at'], 'forecast completion').isoformat()
    wrapper = root/'output/research_queue/sealed'/f'{batch}-{task}-publication-restore.json'
    if card['generator'] == 'codex' and wrapper.is_file():
        # The candidate's completion predates publication. Only the sealed result
        # created after publish_pair can date a restored report.
        try:
            from .research_recovery import publication_seals
        except ImportError:
            from research_recovery import publication_seals
        try:
            _, _, seal, result = publication_seals(wrapper, root)
            restored = load_results(result, run/'request.json', root)
        except FileNotFoundError:
            return None
        require((seal['batch_id'], seal['task_id'], seal['request_sha256']) ==
                (batch, task, restored['request_sha256']), 'earnings publication restore identity mismatch')
        if len(restored['results']) == 1 and matches(restored['results'][0]):
            return _timestamp(restored['created_at'], 'restored forecast publication').isoformat()
    return None


def freeze(request, task, producer, history, root):
    """Read only the producer's formal history; ignore pre-contract reports and isolated revisions."""
    meta = task['data_pack_meta']
    limits = [request['valuation_date'], request['created_at']]
    for data in (meta, meta.get('historical_valuation_revision') or {}):
        if data.get('evidence_cutoff'):
            limits.append(data['evidence_cutoff'])
    until = min(map(cutoff, limits))
    earnings = 'earnings_disclosure' in task['sources']
    pending, closures, gaps = {}, [], []
    for price_path in history:
        # company_runs verified the exact formal report/price pair.
        report_path = price_path.with_name(price_path.name.replace('-price-map-', '-research-')).with_suffix('.md')
        valuation = report_path.parent.parent.name
        if valuation > until.date().isoformat():
            continue
        raw = report_path.read_bytes()
        card = extract(raw.decode(), required=False)
        if card is None:
            continue
        require((card['code'], card['generator'], card['valuation_date']) == (task['code'], producer, valuation),
                'historical earnings scorecard identity mismatch')
        digest = hashlib.sha256(raw).hexdigest()
        available = completion(Path(root), report_path, digest, card)
        report = report_path.relative_to(root).as_posix()
        if available is None:
            gaps.append(report)
            continue
        if cutoff(available) > until:
            continue
        for forecast in card['forecasts']:
            ref = digest + '/' + forecast['id']
            pending[ref] = dict(forecast=forecast, report=report, available_at=available)
        closures.extend(row for row in card['reviews'] if row['status'] in ('scored', 'not_ex_ante'))
    for row in closures:
        original = pending.get(row['ref'])
        if original is None:
            continue
        # Reopen legacy exclusions when the filing did not establish the same
        # measure or the order of two events on the same day.
        available = cutoff(original['available_at'])
        if (row['actual_basis'] == {k: original['forecast'][k] for k in BASIS_FIELDS}
                and ((row['status'] == 'scored' and available < earliest_publication(row['published_at']))
                     or (row['status'] == 'not_ex_ante' and available >= cutoff(row['published_at'])))):
            del pending[row['ref']]
    eligible = {key: item for key, item in pending.items()
                if item['forecast']['period_end'] <= until.date().isoformat()}
    return dict(schema=SCHEMA, code=task['code'], generator=producer, valuation_date=request['valuation_date'],
                cutoff=until.isoformat(), earnings_trigger=earnings, timing_policy=TIMING_POLICY,
                unverified_reports=gaps, due=eligible)


def validate_forecasts(forecasts, until, gap, *, unavailable):
    require(isinstance(forecasts, list) and len(forecasts) <= 3, 'earnings forecasts: expected two or three')
    if len(forecasts) < 2:
        require(unavailable, 'earnings forecasts: expected two or three')
        text(gap, 'forecast_gap for unavailable valuation')
    else:
        require(gap is None, 'unexpected forecast_gap')
    ids, definitions = set(), set()
    for row in forecasts:
        require(isinstance(row, dict) and set(row) == {
            'id', 'metric', 'basis', 'unit', 'period_start', 'period_end', 'value', 'benchmark', 'benchmark_source',
            'benchmark_as_of', 'valuation_driver'}, 'invalid earnings forecast fields')
        ident = row['id']
        require(isinstance(ident, str) and ID.fullmatch(ident) and ident not in ids, 'invalid or duplicate forecast ID')
        ids.add(ident)
        for name in ('metric', 'basis', 'unit', 'valuation_driver', 'benchmark_source'):
            text(row[name], name)
        start, end = day(row['period_start']), day(row['period_end'])
        require(start <= end, 'reversed earnings forecast period')
        definition = (row['metric'].strip(), row['basis'].strip(), start, end)
        require(definition not in definitions, 'duplicate earnings forecast')
        definitions.add(definition)
        number(row['value'])
        number(row['benchmark'])
        require(day(row['benchmark_as_of']) <= until.date().isoformat(), 'future earnings benchmark')


def errors(forecast, actual):
    actual = number(actual)
    delta = number(forecast['value']) - actual
    base_error = abs(number(forecast['benchmark']) - actual)
    return dict(signed=float(delta), absolute=float(abs(delta)), benchmark_absolute=float(base_error),
                improvement=float(base_error - abs(delta)))


def complete(card, context, batch, *, unavailable=False):
    """Validate authored observations, then derive attribution from the frozen original."""
    header = {k: context[k] for k in ('schema', 'code', 'generator', 'valuation_date')}
    header['batch_id'] = batch
    require(isinstance(card, dict) and all(card.get(k) == v for k, v in header.items()), 'earnings scorecard identity mismatch')
    require(set(card) == set(header) | {'forecasts', 'forecast_gap', 'reviews'}, 'invalid earnings scorecard fields')
    until = cutoff(context['cutoff'])
    validate_forecasts(card['forecasts'], until, card['forecast_gap'], unavailable=unavailable)
    due = context['due']
    verified = context.get('timing_policy') == TIMING_POLICY
    seen, reviews, observations = set(), [], {}
    disclosed = set()
    require(isinstance(card['reviews'], list), 'invalid earnings reviews')
    for row in card['reviews']:
        required = {'ref', 'status', 'filing_kind', 'actual', 'actual_basis', 'published_at', 'source', 'locator', 'reason',
                    'valuation_changed', 'valuation_effect', 'holding_changed', 'holding_effect'}
        require(isinstance(row, dict) and required <= set(row) <= required | {'original', 'errors'},
                'invalid earnings review fields')
        ref, status = row['ref'], row['status']
        require(isinstance(ref, str) and ref in due and ref not in seen, 'unknown or duplicate earnings forecast reference')
        seen.add(ref)
        original = due[ref]
        text(row['reason'], 'comparison basis or evidence gap')
        require(status in ('scored', 'unavailable', 'incomparable', 'not_ex_ante')
                or (verified and status == 'timing_unknown'), 'invalid earnings review status')
        measures = None
        if status != 'unavailable':
            require(row['filing_kind'] in ('periodic_report', 'results_announcement', 'distribution_proposal', 'distribution_resolution'),
                    'earnings observation requires a formal disclosure')
            source = urlsplit(text(row['source'], 'issuer filing URL'))
            require(source.scheme in ('http', 'https') and source.hostname, 'earnings review requires a filing URL')
            text(row['locator'], 'filing table or page')
            published = cutoff(text(row['published_at'], 'filing publication date'))
            require(original['forecast']['period_end'] <= published.date().isoformat() and published <= until,
                    'earnings disclosure outside forecast period or evidence cutoff')
        comparable = status == 'scored' or (verified and status in ('not_ex_ante', 'timing_unknown'))
        if comparable:
            expected_basis = {key: original['forecast'][key] for key in BASIS_FIELDS}
            require(row['actual_basis'] == expected_basis, 'earnings actual basis, unit or period differs from forecast')
            disclosed.add(tuple(expected_basis.values()))
        else:
            require(row['actual_basis'] is None, 'unscored earnings review claims a comparable basis')
        if status == 'scored':
            require(original['available_at'] and cutoff(original['available_at']) < earliest_publication(row['published_at']),
                    'earnings forecast must precede public disclosure')
            require(type(row['valuation_changed']) is bool and type(row['holding_changed']) is bool,
                    'scored earnings review requires both impact decisions')
            text(row['valuation_effect'], 'valuation change or retention rationale')
            text(row['holding_effect'], 'holding change or retention rationale')
            measures = errors(original['forecast'], row['actual'])
            observed_key = tuple(expected_basis.values())
            observed = observations.setdefault(observed_key, row['actual'])
            require(observed == row['actual'], 'different actuals for the same earnings metric and period')
        else:
            require(all(row[name] is None for name in ('actual', 'valuation_changed', 'holding_changed',
                                                        'valuation_effect', 'holding_effect')), 'unscored earnings review claims results')
            if status == 'not_ex_ante':
                latest = published if verified else earliest_publication(row['published_at'])
                require(original['available_at'] and cutoff(original['available_at']) >= latest,
                        'disclosure is not proven to precede forecast')
            if status == 'timing_unknown':
                require(earliest_publication(row['published_at']) <= cutoff(original['available_at']) < published,
                        'earnings publication order is already known')
            if status == 'unavailable':
                require(all(row[k] is None for k in ('published_at', 'source', 'locator', 'filing_kind')),
                        'unavailable earnings observation requires a gap reason only')
        reviews.append({**row, 'original': original, 'errors': measures})
    for forecast in card['forecasts']:
        require(tuple(forecast[key] for key in BASIS_FIELDS) not in disclosed,
                'already disclosed result registered as a new forecast')
    if context['earnings_trigger']:
        require(seen == set(due), 'earnings disclosure review omitted outstanding forecasts')
    return {**card, 'reviews': reviews}


def instructions(input_path):
    raw = input_path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    prompt = (f'本批财报对账 two-price-controls/v11。仅使用本生成端的冻结预测输入：{input_path}（SHA256 {digest}）。\n'
            '报告§5按重要性选2–3个最影响估值或持有假设、能由后续正式财报核验的独立预测；写清目标期、'
            '合并/分部、单季/累计、币种及单位、点预测、事前可得的同口径简单基准数值/来源/日期及估值传导。'
            '普通及红利均适用。风险条件不是预测；股价涨跌不能作经营实绩。已披露的实绩不能登记为新预测。'
            '无法估值且不足两项须交代forecast_gap，勿为验收捏造。\n'
            '逐项读取due；earnings_trigger=true时每个ref必须有一条本期对账；其他复评如已见正式披露也可结算。'
            '只按发行人可比口径的正式财报、实际业绩公告或正式分配方案，核原文表名/页码及披露时间；'
            '预告、期间未到、未单列、重分类、利润口径不一不得猜数。发布时点不明时保留缺口。'
            '说明偏差是否独立改变V50/P1/T1和持有逻辑/控制，各写旧值→新值或维持原因，剔除其他新事实的影响。'
            '§5同时用人能读的文字列出预测、基准、实绩、误差及两类影响；§8记录下一次核验披露。\n'
            '在本端scratch写draft JSON。顶层schema="earnings-scorecard/v1", batch_id, code, generator, valuation_date, '
            'forecasts, forecast_gap(常态null), reviews。forecast每项字段id(英文数字_-),metric,basis,unit,period_start,period_end'
            '(YYYY-MM-DD),value,benchmark,benchmark_source,benchmark_as_of(YYYY-MM-DD),valuation_driver。'
            '百分率数值以百分点表示，金额标币种/单位。review每项字段ref,status,filing_kind,actual,actual_basis,published_at,source,locator,reason,'
            'valuation_changed,valuation_effect,holding_changed,holding_effect。scored填数值、可定位的正式披露、'
            'source填原文URL，filing_kind为periodic_report/results_announcement/distribution_proposal/distribution_resolution之一；'
            '预案只验证预案每股股息，实际支付须核实施。actual_basis按实际原文填metric/basis/unit/period_start/period_end，比对原预测一致才可评分。用首次公开该实绩的披露时间；'
            '两项布尔+理由；unavailable仅填ref/status/reason，其余字段显式null；'
            'incomparable或not_ex_ante还须填published_at/source/locator。无历史时reviews=[]。'
            '运行 python3 scripts/earnings_scorecard.py --input <上述文件> --batch <本批ID> --draft <草稿>'
            '（仅price_map.mode=unavailable可加 --unavailable）；把stdout完整追加至正式研究报告。'
            '工具从冻结原预测复算有符号误差(预测减实绩)、绝对误差、基准绝对误差、相对基准改善，'
            '嵌入原假设与出处；轻量价格JSON保持原格式。\n\n')
    if _strict_json(raw, 'earnings forecast input').get('timing_policy') == TIMING_POLICY:
        prompt += ('unverified_reports所列历史报告缺少可验证的发布凭证，仅提示覆盖缺口。'
                   'not_ex_ante须有同口径实绩已先公开的证据；公告只知日期且同日先后难定时用timing_unknown，留至下次核验。'
                   '这两种状态均填filing_kind、published_at、source、locator及实际披露的actual_basis；'
                   'actual及两类影响字段填null。\n\n')
    return prompt


def earliest_publication(value):
    # A date-only announcement cannot establish that a same-day forecast came first.
    if len(value) == 10:
        return cutoff(value).replace(hour=0, minute=0, second=0, microsecond=0)
    return cutoff(value)


def validate_report(report, context, batch, price):
    card = extract(report)
    result = complete(card, context, batch, unavailable=price['price_map']['mode'] == 'unavailable')
    require(json.dumps(result, sort_keys=True, allow_nan=False) == json.dumps(card, sort_keys=True, allow_nan=False),
            'earnings scorecard original or calculated errors differ from frozen inputs')
    require(display(result, context) in report, 'earnings scorecard table missing or differs from evidence block')
    return result


def cell(value):
    return str(value).replace('|', r'\|').replace('\r', ' ').replace('\n', ' ')


def display(card, context):
    lines = ['**下次财报核验的预测**', '',
             '| 指标与口径 | 目标期 | 预测 | 对照基准及出处 | 影响哪项估值假设 |',
             '|---|---|---:|---|---|']
    for item in card['forecasts']:
        lines.append('| ' + ' | '.join(map(cell, (
            f"{item['metric']}（{item['basis']}，{item['unit']}）", f"{item['period_start']} 至 {item['period_end']}",
            item['value'], f"{item['benchmark']}（{item['benchmark_as_of']}，{item['benchmark_source']}）",
            item['valuation_driver']))) + ' |')
    if card['forecast_gap']:
        lines.extend(['', cell(card['forecast_gap'])])
    if context.get('unverified_reports'):
        lines.extend(['', '以下历史报告缺少可验证的发布时间，暂缓对账。'])
        lines.extend('- ' + cell(report) for report in context['unverified_reports'])
    if card['reviews']:
        lines.extend(['', '**本期财报对账**', '',
                      '| 原研报与指标 | 实绩与依据 | 预测偏差 / 绝对误差 | 基准绝对误差 / 改善 | 估值影响 | 持有判断影响 |',
                      '|---|---|---|---|---|---|'])
    for row in card['reviews']:
        original = row['original']
        name = Path(original['report']).name + ' · ' + original['forecast']['metric'] + '（' + original['forecast']['unit'] + '）'
        if row['status'] == 'scored':
            err = row['errors']
            impact = [('改变：' if row[key+'_changed'] else '维持：') + row[key+'_effect'] for key in ('valuation', 'holding')]
            values = (name, f"{row['actual']}（{row['source']}，{row['locator']}）", f"{err['signed']} / {err['absolute']}",
                      f"{err['benchmark_absolute']} / {err['improvement']}", *impact)
        else:
            label = '待核'
            if context.get('timing_policy') == TIMING_POLICY and row['status'] == 'not_ex_ante':
                label = '非事前预测，免评'
            values = (name, row['reason'], label, '—', '—', '—')
        lines.append('| ' + ' | '.join(map(cell, values)) + ' |')
    return '\n'.join(lines)


def render(draft, context, batch, *, unavailable=False):
    card = complete(draft, context, batch, unavailable=unavailable)
    return display(card, context) + '\n\n' + START + '\n```json\n' + json.dumps(card, ensure_ascii=False, indent=2, allow_nan=False) + '\n```\n' + END


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Render a validated earnings scorecard from this seat’s frozen input and draft.')
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--draft', type=Path, required=True)
    parser.add_argument('--batch', required=True)
    parser.add_argument('--unavailable', action='store_true')
    args = parser.parse_args()
    print(render(_strict_json(args.draft.read_bytes(), 'earnings draft'), _strict_json(args.input.read_bytes(), 'earnings input'),
                 args.batch, unavailable=args.unavailable))
