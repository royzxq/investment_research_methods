# 期货变化判定 · 2026 年 12 月 20 日

**刷新状态并纠正限额与日历来源。v3.0 方法和参数保持不变。** 研究日采用北京时间。实际基线为 origin/main `ebeccb3a43a464b21cadadab10f8d499d1d4c268`，采集 v1.18.4，刷新 1.4，维护合同 v2。市场与审计按类型分别接续 [12/13 交接](../2026-12-13/2026-12-13-handoff.json)（SHA-256 `76ef0eb12b29947625edf4d80d60bc643faa43dbb0abff564ddb4a6f2ea8f872`）。比较 12/11 与 12/18 完整日线，未把盘前、盘后专项或 12/19 回放当作上期基线。实际规则和 strategy/risk 身份兼容。[接续来源和历史撤回](evidence/continuity-review.json)

|对象|上期|本期|处置|
|---|---|---|---|
|M|01 主力，减榨，东北粕库增 1.86 万吨|14 日转 05。全国实榨增 22.34 万吨，东北粕库降 1.71|只比同月收盘。核 01 盘中、日终、换档及原案取消。|
|RB|05 收 2969，表需 179.19 万吨，厂库增|05 收 2947，表需 175.12，厂库转降|14 日触发，压力超限且已过期。旧 01 两案继续查退出。|
|MA|01 主力，港库降 1.77 万吨|14 日转 03，港库降 6.11，完税注册减少，两次触板|按具体月份复核临时提保。05–09 价格历史补全，09 均量仍不足。|
|SR|5000 张注册，722 张预报|注册持平，预报增至 2022 张|新增 05–09 准备对，09 均量不足。新版贴水条款不跨月套用。|
|CF|121 张注册，824 张预报|220 张注册，1288 张预报|供应可见性提升，订单和实际套保量仍不明。|

### 证据纠错

1. 12/13 报告将 M2701 的 59647 手放在日终表列。按[四张原表及真实月历](../../maintenance/2026-12-19/evidence/2026-12-19-dce-parameters-codex.json)与[旧包重算](evidence/session-review.json)，12/09 两行同值，12/10、11 仅当日行匹配。撤回 9–11 日独立日终限额用途，后两日盘中补为 65325、59647 手。原件保留。另核本周 18 日是 27808 手，前日 35058 不适用。7500 手是换档规则和会员通知，未当作独立日终行或账户余量。
2. 本轮机械刷新旧案子行标注 SSE。实际已将三所逐日日期传入，逐合约核验四个导出案，并另按 DCE 重算冲突隔离的 M。[五案时钟](evidence/existing-review.json)和[期限](evidence/terms.json)均已复算。仅撤回来源标签的采信用途，保留机器原件。旧快照左闭右开预警与周五收盘后计数分列。
3. 原 10/15 M 初稿无登记，当日 r2 补登记 19:30:56，原 10/19 截止和 10/16 越带取消不动。MA 备选越带、RB 空备选仅部分可达、旧案已过期、郑州末日和此前复核日期纠错继续。12/01 的 RB 多头参考价 3083 高于当日高 3082，原带仅部分可达。只核可达性和条件止损，不反推持仓或损益。

### 方法与接续

换月扩大取样属于已经部署的数据覆盖改进。现行两日时钟、压力淘汰、期限、成交量与经济锚规则可直接处理本周情况。没有需要改变定义的反例，未进行拟议方法适配或收益推断。状态分区只指向本期冻结研究，原时钟、历史纠错和未决实仓继续独立接续。

```yaml
CHANGE_CLASSIFICATION:
  state_refresh_needed: yes
  evidence_correction_needed: yes
  method_change_needed: no
FRAMEWORK_UPDATE_DECISION:
  update_needed: no
  update_level: none
  decision_reason: "纠正参数适用场次和日历来源，原风险与策略规则足以处置。"
STATE_REFRESH:
  affected_scope: ["五个原登记", "五品种主力及配置", "六组月差", "RB05原触发"]
  completed_actions: ["三所逐日补查", "70个合约日核表", "五案期限与条件退出重算", "六对建锚复核"]
  current_report_refs: ["2026-12-20-market-research.md", "2026-12-20-execution-audit.md"]
KEY_VARIABLE_CHANGES:
  - {variable_name: "M和MA映射", old_value: "01和01", new_value: "05和03", change_type: state_refresh, trading_meaning: "同月独立计算", downstream_impact: "原案不移仓"}
  - {variable_name: "RB05", old_value: "12/11未触发", new_value: "14日向下，16日到期", change_type: state_refresh, trading_meaning: "压力未过", downstream_impact: "无新登记"}
  - {variable_name: "M01 12/11限额", old_value: "盘中缺，日终59647", new_value: "盘中59647，日终空", change_type: evidence_correction, trading_meaning: "场次隔离", downstream_impact: "账户容量未知"}
EVIDENCE_CORRECTIONS:
  - {original_claim: "12/09–11 M01当日行可作独立日终限额", correction_basis: "前结算、双板、投机保证金、前日单边持仓与档位", affected_decisions: ["G4", "G6"], reassessment_result: "撤回日终，10、11日补盘中。容量不推算。"}
  - {original_claim: "本轮原计划日历子行的SSE来源", correction_basis: "各交易所trade_cal和同月日线", affected_decisions: ["G1", "G3"], reassessment_result: "五个原截止均不变。"}
DATA_FEASIBILITY:
  - {scope: "T价格", data_feasibility: available, missing_required_inputs: [], unavailable_enhancements: ["同刻交割地基差"], scope_change: "逐日配置和映射并集", recovery_condition: null}
  - {scope: "执行及账户", data_feasibility: temporary_gap, missing_required_inputs: ["实际报价", "当场生效条件", "权益持仓挂单和实收"], unavailable_enhancements: ["DCE独立日终行"], scope_change: "公开与账户限额分列", recovery_condition: "核实下一场和真实账户"}
  - {scope: "V", data_feasibility: research_only, missing_required_inputs: ["可实现区间及5–20日收敛机制"], unavailable_enhancements: [], scope_change: "六对含SR05–09", recovery_condition: "合格月份与均量，未来信号前冻结"}
METHOD_CHANGE_EVIDENCE: []
UPDATE_FOCUS: []
DO_NOT_OVERREACT_ITEMS: ["单次压力排除", "本周末未触发", "回放晚于原日", "未核实际收益"]
EXECUTION_AUDIT:
  path: "research/futures/weekly/2026-12-20/2026-12-20-execution-audit.md"
  framework_version: "v3.0"
  coverage: partial
  active_scope: ["M", "RB", "MA", "SR", "CF"]
  research_only_scope: ["MA/RB/SR有序月差"]
  summary: "五案入场均过期，周内一次未登记突破，未核账户与收益。"
```

[本期研究](2026-12-20-market-research.md) · [执行审计](2026-12-20-execution-audit.md) · [观察锚](../../anchors/2026-12-20/2026-12-20-anchors.json)
