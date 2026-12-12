# 期货周更变化判定 · 2026-12-06

**刷新状态，纠正合约末日依据，保留 v3.0 现行方法。** 本周有过价格突破，截止本次评估均已结束。旧 RB 多头观察的压力淘汰与到期各自成立，当前缺成交依据。状态引用提交人工审阅。

|判定|相对 11/29 已采纳报告的变化|落实位置|
|---|---|---|
|状态刷新：是|五品种当前主力均未触发；周内 M/CF 各两次上破；RB 主力映射 12/02 转到 05，旧月压力与入场钟保留。螺纹厂库转降、豆粕减榨、甲醇继续累库、新糖工业库存增加。|[五品种研究](2026-12-06-market-research.md) · [执行审计](2026-12-06-execution-audit.md)|
|证据纠错：是|前期把 MA/SR 2701 的 1/15 规则推算与数据商 1/14 并列为未决。12/04 郑商所逐合约原表核定 1/14，CF 2701 同表同日。12/16 尚距末日 20 个交易日，12/17 只余 19 日。撤回旧推算的适用性，重算 G1；各原信号日、原入场窗口和更早退出界限原样保留。|[逐合约原字段与日期](evidence/delivery-dates.json) · [完整日历](evidence/contract-mapping.json)|
|方法变更：否|现行规则已能处理换月、超压、提前退出和证据纠正。此次影响来自具体月份、实际行情和原始来源。同输入无需引入第二个方法版本。|[原框架执行审计](2026-12-06-execution-audit.md)|

## 基线与接续

采用 origin/main `64059fffaa8d3822b3346f963051d4d50e423e2c` 的 v3.0、维护合同 v2、采集 v1.18.2。按类型 resolve 命中同一 11/29 handoff，SHA-256 为 `404cb94bf78cac1cd06d392c76a181f46dfc84f88abdacbb28991cea29fb8003`；market-research 用严格早于本期的 r2，execution-audit 用当前采纳 r2。两类均在实际基线上通过 published 字节核验。共享 collect 含 23 条来源、28 组纠错及一项 M 原钟冲突，两项 requires 队列均空。M 首稿空登记和次稿 10/15 19:30:56 的原件均保留，10/16 越带取消、10/19 原截止。相同报告在共享存储中的多份来源只计一项机会。[原件及裁决](evidence/continuity-review.json)

价格或期限变更不产生收益样本。此前撤回的 MA 备选入场、RB 空备选价格和 remaining_window 标签继续以历史证据保存。新到期信息只代替精确月份的旧推算，未把事后补证写回既往研判。

## 结构化判定

```yaml
CHANGE_CLASSIFICATION:
  state_refresh_needed: yes
  evidence_correction_needed: yes
  method_change_needed: no
FRAMEWORK_UPDATE_DECISION:
  update_needed: no
  update_level: none
  decision_reason: "已部署的同合约信号、原有效期、交割边界和压力规则足以处理本周变化。"
KEY_VARIABLE_CHANGES:
  - {variable_name: "RB主力", old_value: "RB2701", new_value: "RB2705；12/02起映射", change_type: state_refresh, downstream_impact: "用05自身日线，独立保留01原案"}
  - {variable_name: "RB2701多头观察", old_value: "压力失败、原窗未过", new_value: "压力失败且12/01已到期", change_type: state_refresh, downstream_impact: "不新开；如果实际持有则检查更早退出"}
  - {variable_name: "MA/SR2701最后交易日", old_value: "01/14与推算01/15并列", new_value: "交易所01/14，20日界12/16", change_type: evidence_correction, downstream_impact: "撤回01/15依据并重评G1"}
  - {variable_name: "M、CF价格", old_value: "前周未触发", new_value: "本周两次上破、末根未触发", change_type: state_refresh, downstream_impact: "无事前登记材料，12/03与12/04原有效期已过"}
STATE_REFRESH:
  affected_scope: ["五个品种", "全部五个原登记", "三组当期月差与两组准备对"]
  completed_actions: ["补主力映射、独立日历和61根日线", "冻结50个合约日风控", "逐一核验存量及相关事件", "维护逐对经济锚研究"]
  current_report_refs: ["2026-12-06-market-research.md", "2026-12-06-execution-audit.md"]
EVIDENCE_CORRECTIONS:
  - original_claim: "MA/SR 2701的元月15日仍可作备选末日"
    correction_basis: "郑商所12/04逐合约参考数据与fut_basic同为2027-01-14，CF701另由同表核定"
    affected_decisions: ["MA/SR原机会G1", "MA与SR近月V期限", "CF未来合约筛选"]
    reassessment_result: "12/16尚余20日；原时钟、压力和已触发的更早退出不重置"
DATA_FEASIBILITY:
  - {scope: "五品种价格与映射、交易所日期", data_feasibility: available}
  - {scope: "大商所逐日原表、全国豆粕同口径库存提货、临时场次和实仓", data_feasibility: temporary_gap, recovery_condition: "取得对应来源、时间及账户实据"}
  - {scope: "MA/RB/SR经济回归", data_feasibility: research_only, recovery_condition: "分月可实现货权与成本支持5–20日机制，信号前独立冻结"}
METHOD_CHANGE_EVIDENCE: []
UPDATE_FOCUS: []
DO_NOT_OVERREACT_ITEMS: ["不因本周突破随后失效调阈值", "不把换月价差当成跌幅或新机会", "不以无事前成交轨迹推断盈亏"]
EXECUTION_AUDIT:
  path: "research/futures/weekly/2026-12-06/2026-12-06-execution-audit.md"
  framework_version: v3.0
  coverage: partial
  active_scope: ["五个主力与原RB01", "五个旧登记的条件风险管理"]
  research_only_scope: ["三品种未冻结的经济锚"]
  summary: "当前手数、总体可执行机会及实际收益均未核。"
```
