# 周度变化判定 · 2026 年 12 月 27 日

**刷新状态，纠正期限和比较口径，保留 v3.0 现行方法。** 采用 origin/main `0c12c158b24801a5ecfba7ac4e392dd59e985f6d`。对照[前期交接](../2026-12-20/2026-12-20-handoff.json)所采纳的 12/20 研究（行情 18 日）和[本期研究](2026-12-27-market-research.md)（行情 25 日）。[执行审计](2026-12-27-execution-audit.md)单独保留原登记，前次文稿不改写。

|比较项|前期 → 本期|对现行规则的影响|
|---|---|---|
|M05|2902→2911，压榨继续增，东北粕库与提货同降|21 日上破，22 日压力过线且越带，23 日过期。反向证据不改双向准入。|
|RB05|2947→2973，总库周减 1.94 转增 1.54 万吨|表需走弱，建材实际成交有反证。前期跌破不延续。|
|MA03|3226→3215，外轮计入 6.50→4.41 万吨|进口减量与局部复产并存。独立核同月基差。临时并列优先不改变压力线。|
|SR05|5196→5101，注册多 6022 张|跌破。霜冻为反证，28 日 G4 失败。29 日只有原窗，下一场重新取数。|
|CF05|15340→14555，注册多 375 张|跌破。夜盘越带且压力失败。不能把夜末回带当恢复。|
|月差|SR09 均量 9701.8→10449.45，MA09 仍低于 1 万|白糖流动性缺口部分解除，经济区间仍缺。无可用旧锚和撤回项。|
|原案及监测|上一周正式逐日记录 0/5，本周 5/5|调度首周。五个旧案原钟不变，M01 21 日起 7500 手。不能从数据连续推断成交。|

## 证据纠错与边界

1. [逐日原表](evidence/public-readings.md)显示郑州六个末日从 22 日起变更。21 日以前记录按当时公布值保留。撤回当前机器包中 01/14、05/14 的期限用途，按 01/15、05/19 重算 01、05 合约及月差两腿 G1。01 最新边界 12/17，仍不足期，05 有效窗口足够。重算 G3 不改变任何原时钟或 20 日上限。旧子行 SSE 来源仍不采信。RB、M 原 01 期限没有变化。
2. 隆众 12/23 所述 50.18 万吨和周减 5.76 反推前期为 55.94，与 12/16 公布的 54.89 不同。保留两期水平和本期内部变动，撤去直接串接及以该降幅解释需求加速的用途。MA 旧案产业通过不恢复，03 未触发，V 不设锚。
3. [共享审阅](evidence/continuity-review.json)中的 M01 初稿与补登冲突按同一原件链裁决。前期已撤回的 MA 产业通过、不可达报价、RB 旧窗口、错误交易日及豆粕日终限额均不恢复。没有证据表明已改成交、真实账户预算或实际退出。

期限问题源自数据版本，跳空和越带已有明确处置。SR 流动性改善不能代替经济锚。没有须调整模型、预算或执行门的缺陷，不做方法适配、不推断收益。保留试行段至 2027/01/17。

## 结构化交接

```yaml
CHANGE_CLASSIFICATION:
  state_refresh_needed: yes
  evidence_correction_needed: yes
  method_change_needed: no
FRAMEWORK_UPDATE_DECISION:
  update_needed: no
  update_level: none
  decision_reason: 现行期限、原时钟、压力与越带取消规则均能处理本期变化
STATE_REFRESH:
  affected_scope: [M, RB, MA, SR, CF, V, observations]
  completed_actions: [五案原月风险复核, 五日逐场核对, 两个新触发深入, 首周只读观察, 六对维护]
  current_report_refs: [2026-12-27-market-research.md, 2026-12-27-execution-audit.md]
KEY_VARIABLE_CHANGES:
  - {variable_name: 收盘突破, old_value: 上周一条, new_value: 本周五条含两张旧月, change_type: state_refresh, trading_meaning: 逐合约复核, downstream_impact: 两张05压力失败}
  - {variable_name: 郑州到期日, old_value: 01/14与05/14, new_value: 01/15与05/19, change_type: evidence_correction, trading_meaning: 01仍不合格, downstream_impact: 重算G1和G3}
EVIDENCE_CORRECTIONS:
  - {original_claim: 供应商旧末日可沿用, correction_basis: 郑州12月22至25日XML, affected_decisions: [G1, G3], reassessment_result: 01余14场且05余92场}
  - {original_claim: 港库可用周减5.76衔接前值54.89, correction_basis: 隆众两期公布水平, affected_decisions: [MA归因, V], reassessment_result: 水平差为负4.71且不同基准待核}
DATA_FEASIBILITY:
  - {scope: 五品种T价格, data_feasibility: available, missing_required_inputs: [], unavailable_enhancements: [全样本销货], scope_change: 五日覆盖, recovery_condition: null}
  - {scope: 执行, data_feasibility: temporary_gap, missing_required_inputs: [拟交易时盘口, 当场限额, 实收与账户], unavailable_enhancements: [], scope_change: 未获执行许可, recovery_condition: 当场重核}
  - {scope: 三品种V, data_feasibility: research_only, missing_required_inputs: [经济区间, 收敛机制], unavailable_enhancements: [], scope_change: 无锚, recovery_condition: 独立证据先冻结再筛选}
METHOD_CHANGE_EVIDENCE: []
UPDATE_FOCUS: []
DO_NOT_OVERREACT_ITEMS: [单周突破, 未成案, SR远腿均量恢复, 试期观察结果]
EXECUTION_AUDIT:
  path: research/futures/weekly/2026-12-27/2026-12-27-execution-audit.md
  framework_version: v3.0
  coverage: partial
  active_scope: [五个旧案, 五品种T]
  research_only_scope: [MA月差, RB月差, SR月差]
  summary: 28日两项压力失败，账户与市场机会总数未知
```
