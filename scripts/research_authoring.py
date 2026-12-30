"""Derived reading aids and blank authoring forms for the two base research seats."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shlex

try:
    from . import earnings_scorecard, research_acceptance, research_consistency, research_neutral, stock_price_map
    from .research_exchange import _artifact
except ImportError:
    import earnings_scorecard, research_acceptance, research_consistency, research_neutral, stock_price_map
    from research_exchange import _artifact

VERSION = 'stock-research-authoring/v1'
BLOCKS = (
    (research_consistency.START, research_consistency.END, '原始审计：估值假设、风险、全部控制与解除证据'),
    (research_consistency.VIEW_START, research_consistency.VIEW_END, '核算表：估值计算与价格'),
    (research_acceptance.START, research_acceptance.END, '原始验收：R14 来源、压力测算与恢复条件'),
    (research_acceptance.VIEW_START, research_acceptance.VIEW_END, '验收展示表'),
    (earnings_scorecard.START, earnings_scorecard.END, '财报预测与对账记录'),
)


def blank(names):
    """None means the author still needs to supply a value or decide applicability."""
    return dict.fromkeys(names.split())


def valuation_models():
    amounts = blank('id amount reason source')
    pe = dict(**blank('revenue net_margin profit pe equity_value'),
              adjustments=[amounts], equity_adjustments=[amounts])
    segment = dict(**blank('id source assumptions discount_rate'),
                   years=[blank('year revenue ebit_margin da capex delta_nwc cash_tax')],
                   terminal=blank('growth margin tax_rate invested_capital'))
    dcf = dict(segments=[segment], equity_adjustments=[amounts], equity_value=None)
    common = dict(amount_unit='100_million', **blank('currency shares fx_to_quote'))
    return dict(
        profit_pe=dict(kind='profit_pe', **common, **blank('horizon profit_basis'),
                       scenarios=dict.fromkeys(research_consistency.SCENARIOS, pe)),
        dcf_fcff=dict(kind='dcf_fcff', **common, year_end_offset=None,
                      scenarios=dict.fromkeys(research_consistency.SCENARIOS, dcf)),
        other=dict(kind='other', reason=None, unrounded_v50=dict.fromkeys(research_consistency.SCENARIOS)),
        unavailable=dict(kind='unavailable', reason=None))


def forms(identity, name, report_path, baseline):
    scopes = research_acceptance.SCOPES
    discount_names = research_consistency.DISCOUNTS
    scoped_ids = {key: [] for key in scopes}
    monitor = dict.fromkeys(sorted(stock_price_map.MONITOR_KEYS | {'id', 'kind', 'state', 'public_search'}))
    price = dict(meta=dict(identity, name=name, report_path=report_path), mode=None, reason=None,
                 valuation=dict(**blank('kind unit currency fx_to_quote'), values=dict.fromkeys(research_consistency.SCENARIOS)),
                 p1=dict(base=None), t1=dict(price_condition=None),
                 research_controls={key: dict(status=None, refs=[]) for key in scopes}, monitoring=[monitor])
    evidence = [blank('source as_of')]
    basis = dict(**blank('status affects explanation'), evidence=evidence, gaps=[])
    assumptions = [dict(topic=topic, **blank('adopted support counterevidence alternative decision'), evidence=evidence)
                   for topic in sorted(research_neutral.TOPICS)]
    neutral = dict(assumptions=assumptions,
                   capital_bridge=dict(**blank('status scope explanation terminal_reconciliation'),
                                       rows=[blank('scope period opening capex da other closing other_reason')]),
                   risk_pricing=[blank('risk_id cashflow capital_bridge capital_cost p1 residual_reason')],
                   joint_case=blank('support countercase decision'),
                   sensitivities=[blank('topic change base_v50 alternative_v50 delta calculation limitation')])
    review = dict(**blank('base_case method_choice pe_crosscheck'), market_check=blank('price as_of source explanation'),
                  reverse_dcf=dict(status=None, reason=None, cases=[]),
                  input_basis=dict.fromkeys(('profit', 'investment', 'tax', 'capital', 'residual_discount'), basis),
                  availability_review=None, neutral_review=neutral)
    discount = dict(value=None, range=[None, None], risk_ids=[], reason=None,
                    change=dict(kind=None, reason=None, evidence=[]))
    audit = dict(schema_version=research_consistency.SCHEMA, identity=identity, valuation=None,
                 valuation_review=review, discounts=dict.fromkeys(discount_names, discount),
                 baseline=None if baseline is None else dict(baseline,
                     discounts={key: blank('value range quote') for key in discount_names}),
                 risks=[blank('id economic_key description owner scope source')],
                 constraints=[dict(**blank('id lifecycle status action reason'), scope=[], release_conditions=[])],
                 p1_basis={}, release_all_of=scoped_ids)
    r14_input = dict(status=None, derivation=None, sources=[blank('path sha256 quote as_of')])
    acceptance = dict(schema_version=research_acceptance.SCHEMA,
                      r14=dict(**blank('applicability stress_test reason'), constraint_ids=[],
                               inputs=dict.fromkeys(research_acceptance.INPUTS, r14_input), calculation=None),
                      recovery=dict(operator='all_of', scopes=scoped_ids))
    return {'price-input.json': price, 'audit.json': audit, 'acceptance.json': acceptance,
            'valuation-models.json': valuation_models()}


def section_index(body, *, history=False):
    """Partition the original LF-numbered lines. Each sed address opens one exact range."""
    lines = body.removesuffix('\n').split('\n')
    headings = {1: '起始段'}
    markers = {}
    fence = None
    for n, line in enumerate(lines, 1):
        delimiter = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$', line)
        if delimiter:
            mark, rest = delimiter.groups()
            if fence is None:
                fence = mark
            elif mark.startswith(fence) and not rest.strip():
                fence = None
            continue
        if fence is not None:
            continue
        if re.match(r'^ {0,3}#{1,4}\s+\S', line):
            headings[n] = line.strip()
        if history and line.lstrip().startswith('<!--'):
            markers.setdefault(line.strip(), []).append(n)

    # Only paired, unambiguous generated blocks get separate rows. Unexpected old
    # formatting falls back to the complete outline. The source is never rewritten.
    hidden = []
    for opener, closer, label in BLOCKS:
        starts, ends = markers.get(opener, []), markers.get(closer, [])
        if not starts and not ends:
            continue
        if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
            hidden = []
            break
        hidden.append((starts[0], ends[0], label))
    hidden.sort()
    if any(left[1] >= right[0] for left, right in zip(hidden, hidden[1:])):
        hidden = []
    positions = {n: title for n, title in headings.items()
                 if not any(first <= n <= last for first, last, _ in hidden)}
    prose_headings = sorted(positions)
    for first, last, kind in hidden:
        positions[first] = kind
        if last < len(lines) and last + 1 not in headings:
            owner = max((n for n in prose_headings if n < first), default=1)
            positions[last + 1] = headings[owner] + '（续）'
    starts = sorted(positions)
    rows = [f'- `{lo},{end - 1}p` {positions[lo]}'
            for lo, end in zip(starts, starts[1:] + [len(lines) + 1])]
    return '\n'.join(rows)


def prepare(folder, root, run, staged, request, task, generator, frozen, write_new):
    """Only the verified same-seat baseline and the current batch's method files are inputs."""
    dest = folder / 'runner/authoring'
    identity = dict(code=task['code'], generator=generator, valuation_date=request['valuation_date'],
                    currency='HKD' if task['code'].endswith('.HK') else 'CNY')
    baseline = frozen['research_baseline']
    files = forms(identity, task['name'], frozen['targets']['report_path'], baseline)
    reading = ['# 本批阅读索引', '', '用 `sed -n \'地址\' 文件` 读取冻结原文。每行定位到下一标题前；'
               '阅读整节时连同其下级标题。审计、验收、核算表和财报对账分别列出原文位置。']
    if baseline:
        path, raw = _artifact(dict(path=baseline['report_path'], sha256=baseline['sha256']), root, 'authoring baseline')
        report = raw.decode('utf-8')
        reading.extend(['', f'## 本端上期报告 {path}', '', f'SHA-256 {baseline["sha256"]}',
                        '通读本端上期研究正文，接续实际证据截止、假设、反证、监控和缺口。'
                        '原始审计、验收和财报记录保留完整控制及解除依据、R14 来源与到期预测；按其原文核对。'
                        '展示表里的独有测算也须读取。旧版缺少结构时从正文逐项提取。定位单个审计字段可从仓库根运行',
                        f'`python3 scripts/research_authoring.py {shlex.quote(str(path))} valuation_review.base_case`。',
                        '其他审计字段可按同样方式查询；逐字引句按下列行号回原件。', section_index(report, history=True)])
    else:
        reading.extend(['', '本批没有冻结的本端研报基线。按技能核查适用历史，首次研究完成全量取证。'])
    method = run / 'framework-snapshot'
    strategy = task['data_pack_meta'].get('research_route', {}).get('strategy')
    methods = [('stock_research_common.md', '共享规则')]
    if strategy != 'dividend':
        methods.append(('investment_framework_compact.md', '普通策略执行导航'))
        methods.extend([('ai_business_supplement.md', '普通策略按适用条件查阅 AI 业务模板'),
                        ('drug_pipeline_supplement.md', '普通策略按适用条件查阅创新药管线模板')])
    if strategy != 'non_dividend':
        methods.extend([('dividend_framework_compact.md', '红利策略执行导航'),
                        ('dividend_report_template.md', '红利交付模板'),
                        ('dividend_framework.md', '红利策略须读的完整正文')])
    methods.append(('investment_framework.md', '按适用条文核对原文'))
    if strategy is None:
        reading.append('本批未冻结自动分流。按原合同确定主策略，再读相应栏目。')
    for name, role in methods:
        if name in frozen['frameworks']:
            path, raw = _artifact(dict(path=name, sha256=frozen['frameworks'][name]), method, 'authoring method')
            reading.extend(['', f'## {role} · {path}', '', section_index(raw.decode('utf-8'))])
    catalog = frozen.get('control_catalog')
    if catalog is not None:
        files['control-catalog.json'] = catalog
        files['audit.json']['control_review'] = {}
    for name, value in files.items():
        write_new(dest/name, (json.dumps(value, ensure_ascii=False, indent=2, default=str) + '\n').encode())
    write_new(dest/'reading.md', ('\n'.join(reading) + '\n').encode())
    guide = Path(__file__).with_name('templates').joinpath('research-authoring-v1.md').read_text(encoding='utf-8')
    d5_option = ' --d5-instances' if frozen.get('d5_instances') else ''
    if d5_option:
        for command in ('render', 'check'):
            invocation = 'python3 scripts/research_consistency.py ' + command
            guide = guide.replace(invocation + ' ', invocation + d5_option + ' ')
    review_option = ''
    render_option = ''
    if frozen.get('decision_review') is not None:
        review_option = ' --decision-review' + (' --dividend' if strategy == 'dividend' else '')
        if frozen['decision_review'].get('t1_selection'):
            review_option += ' --t1-selection'
            if frozen['decision_review'].get('t1_direction'):
                review_option += ' --t1-direction'
                if frozen['decision_review'].get('t1_cash'):
                    review_option += ' --t1-cash'
                    if frozen['decision_review'].get('delivery_preflight'):
                        render_option = ' --delivery-preflight'
                        if frozen['decision_review'].get('numeric_review'):
                            render_option += ' --numeric-review'
                        review_option += render_option
                        if frozen['decision_review'].get('t1_claims'):
                            review_option += ' --t1-claims'
                        render = 'python3 scripts/research_consistency.py render' + d5_option
                        guide = guide.replace(render + ' ', render + render_option + ' ')
        if 'holding_proof' in frozen['decision_review']:
            review_option += ' --holding-check --decision-request ' + shlex.quote(str(run/'request.json'))
        invocation = 'python3 scripts/research_consistency.py check' + d5_option
        guide = guide.replace(invocation + ' ', invocation + review_option + ' ')
        guide += ('\n本次按提示在价格节附 stock-review-v1 复算表。render 不替你填写。'
                  'check 核本端表，另按共同清单逐项检查，发布前会用冻结输入复核全部旧限制。\n')
    if catalog is not None:
        if __package__:
            from . import research_control_review as review
        else:
            import research_control_review as review
        option = ' --control-catalog ' + shlex.quote(str(dest/'control-catalog.json'))
        guide = guide.replace(' --audit ', option + ' --audit ').replace(' check' + d5_option +
            review_option + ' --report ', ' check' + d5_option + review_option + option + ' --report ')
        guide += '\n' + review.instructions(catalog)
        render_option += option
        review_option += option
    bindings = dict(attempt=folder, scratch=folder/'agent', forms=dest, generator=generator,
                    report=staged/frozen['targets']['report_path'], price=staged/frozen['targets']['price_map_path'])
    assignments = '\n'.join(f'{key}={shlex.quote(str(value))}' for key, value in bindings.items())
    write_new(dest/'format.md', guide.replace('<!-- task-paths -->', assignments).encode())
    research_note = ('有本端基线时通读其研究正文，核对原始审计、验收、预测与展示表中的独有信息，'
                     '包括已解除条件的证据和可能再触发的条件。按原件及原哈希绑定；基线失效时回到全量研究。'
                     '按冻结路由执行技能的阅读要求。完整阅读适用 compact、共享规则及须读的 canonical 条文；'
                     '红利策略按适用快照完整读取红利正文、compact 及报告模板。命中普通策略专题时读冻结的对应模板。')
    if folder.name == 'retry-1':
        research_note = ('按首次失败反馈接续本轮同端草稿和核验记录，在本次尝试的路径提交修订。'
                         '格式修正沿用已核实的研究依据；草稿缺失或研究本身有缺口时，按冻结原件和原技能补齐。')
    if catalog is not None:
        research_note += '请读取本端 control-catalog.json。' + review.instructions(catalog)
    return (f'\n本轮底稿目录 {dest}。reading.md 可定位冻结原文。{research_note}\n'
            '新建底稿时将 price-input.json、audit.json、acceptance.json 复制到本次 agent/ 再填。'
            'null 是待填项，按实际证据决定合法空值。数组中的样板行按事实增删。选择适用模型，从 valuation-models.json '
            '取同名对象填入 audit.valuation。P1/T1 从报告明确结论提取。price-input 是 stock_price_map.py build 的输入。'
            f'用 research_consistency.py render{d5_option}{render_option} --audit ... --acceptance ... --price-map ... 生成报告块，然后运行原 check{d5_option}{review_option}。'
            '字段枚举、条件变体及可直接运行的本股命令见同目录 format.md；按报错字段修正底稿。'
            '字段和报错可查对应契约与校验器源码。\n')


def main():
    parser = argparse.ArgumentParser(description='读取冻结上期报告中指定的审计字段。小数用字符串保留精度。')
    parser.add_argument('report', type=Path)
    parser.add_argument('field', help='点分字段路径，如 valuation.scenarios.base 或 constraints.0')
    args = parser.parse_args()
    try:
        value = research_consistency.extract_audit(args.report.read_text(encoding='utf-8'))
        for key in args.field.split('.'):
            if isinstance(value, list) and key.isdecimal():
                value = value[int(key)]
            elif isinstance(value, dict):
                value = value[key]
            else:
                raise ValueError('无此字段路径')
        print(json.dumps(value, ensure_ascii=False, default=str))
    except (OSError, KeyError, IndexError, ValueError) as exc:
        parser.exit(2, f'无法读取历史字段 {args.field}：{exc}\n')


if __name__ == '__main__':
    main()
