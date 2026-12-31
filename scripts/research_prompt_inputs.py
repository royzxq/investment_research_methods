"""Frozen review guidance and lossless display of repeated holding controls."""
import json


# An authoring aid, not a new valuation method or acceptance schema. Older
# v11 batches (including retries) must reconstruct their original prompt bytes.
REVIEW_GUIDANCE = 'stock-review-guidance/v2'
SUPPORTED_GUIDANCE = ('stock-review-guidance/v1', REVIEW_GUIDANCE)


def review_instructions(version, *, scoped=False):
    if version is None:
        return ''
    if version not in SUPPORTED_GUIDANCE:
        raise ValueError('unsupported stock review guidance')
    intro = ('按本股冻结方法定稿复核。' if scoped else
             '定稿复核（按冻结方法，见 stock-research/references/valuation-and-output.md 的定稿复算）。')
    tooling = ('仅在本股工作目录按原式复算。' if scoped else
               'profit_pe将报告审计块交 python3 scripts/investment_valuation_reconcile.py --report 报告路径，'
               '核正文所引倍数与基准利润。事件时距可用 scripts/investment_event_window.py 只读核算，'
               '其他模型按原式核算。')
    if version == REVIEW_GUIDANCE and not scoped:
        intro += '原始 request.json 仅供本地验收命令使用。独立取证时只用提示中给出的触发资料，不读取上游交易判断。'
    return (intro +
            '按主模型原式回代现价反解，比较前对齐利润税前税后、期间、权益归属、汇率、股本与单位。'
            '倍数法以基准情景实际乘倍数的利润作比较分母，以扣除同一组有符号权益调整后的市值反解。'
            'T1另从持有起点按期内分配及除息后剩余价值核对所需回报，标明两种反解各固定什么。'
            '资产总项对照附注明细与共同成分，回购现金、待注销股和行权分开滚动。重合金额不明用有据情景或保留缺口。'
            'R6按本次研究证据截止与实际披露时间逐公司重核48小时，不能沿用周报时距或以过窗解除限制。'
            '用集团净敏感性约束单一币种或业务前，先证冲击同口径、分项方向及套保抵消。缺证只列集团情景，不能据此解除分项风险。'
            '核对影响资格、仓位或退出的数字。监管下限、公司目标和研究预警线须对应同一指标并区分来源。'
            '判断成本传导时分别核对每件价差与成本差、增速和毛利率，分母不明或产品组合变化时说明局限。'
            + tooling + '回查冲突并在原报告对应段落交代，工具不改价、不授予资格、不增加交付字段。\n\n')


def trigger_metadata(meta):
    """Keep source-specific evidence and link only identical control objects."""
    trigger = meta.get('research_trigger')
    evidence = trigger.get('evidence') if isinstance(trigger, dict) else None
    if not isinstance(evidence, dict):
        return {'data_pack_meta': meta}
    first_source = {}
    shared = {}
    for source, record in evidence.items():
        controls = record.get('holding_controls') if isinstance(record, dict) else None
        if not isinstance(controls, (dict, list)) or not controls:
            continue
        key = json.dumps(controls, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
        if key in first_source:
            shared[source] = first_source[key]
        else:
            first_source[key] = source
    if not shared:
        return {'data_pack_meta': meta}
    projected = evidence.copy()
    for source in shared:
        projected[source] = evidence[source].copy()
        del projected[source]['holding_controls']
    return dict(data_pack_meta=dict(meta, research_trigger=dict(trigger, evidence=projected)),
                holding_controls_from=shared)
