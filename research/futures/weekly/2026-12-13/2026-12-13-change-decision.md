# 期货周更变化判定 · 2026-12-13

**更新市场状态，纠正上期旧案复核日期的引用，保留 v3.0 方法。** 本期沿用已部署的 T/V 和核心风险参数。11 月 27 日的 RB 多头原案仍因单位压力超过淘汰线而排除。若另有相同管理路径的实仓，须优先查 12 月 10 日的条件退出。

## 输入及变动

以 origin/main `631191405855738604d72882608f92e28848827b`、维护合同 v2、v1.18.2 行情包为基线。按类型读取的[前期研究](../2026-12-06/2026-12-06-market-research.md)和[采纳审计](../2026-12-06/2026-12-06-execution-audit.md)均由 12/06 handoff 指定，散列 `8e23d895ac405756940d2022e5a7a58ff51979ece6fce483e6a94684b31a648f`。市场基线严格早于本期。规则及计算依赖兼容。共享收录与原记录只有 canonical 完整字节不同，未重置计划。25 份审阅范围、32 组历史纠错、一个 M 登记冲突，两项重评队列均空。[原件、时钟与选择依据](evidence/continuity-review.json)

|对象|12/04 或前周|12/11 或本周|现行规则处置|
|---|---|---|---|
|M|周榨 195.04 万吨，东北粕库 7.42 万吨|周榨 191.15，东北粕库 9.28。四地现货回落。|两端分化，原空观察已取消；核供应事件窗和客户限额。|
|RB|厂社库同降，表需 195.80 万吨；05 收 3043|厂库转增、表需 179.19，05 收 2969|未收破 2954。旧 01 多头在 12/10 穿收紧后的参考止损；原空头时间界已过。|
|MA|港库一周增 10.17 万吨|降 1.77，完税仓单增 1555 张|旧多头不恢复。05–09 有 58/61 个同对结算日，远腿均量未达标。|
|SR|注册和预报为零|注册 5000，预报 722 张；12/11 映射 05|开榨尚慢于上年。新月独立计算，旧案原截止不变。|
|CF|注册 78 张，01 为主力|注册 121 张，12/10 映射 05；外部棉花库存预测下调|重取 05 风控和 61 根日线，供需事件按相关性处理。|

## 纠错范围和方法判断

上期审计旧案五行 trade_date 均为 11/27，快照和价格表为 12/04。撤回将该字段解释为上期行情日的用途。以同合约分别重取上期及本期价格，按各所日历复算五个原截止和 G1、G3 相关边界。11/27 依旧是 RB 多头的原信号日。原登记、原数值、状态和历史文件不变。[逐案对照](evidence/review-dates.json)

M 原始日频稿登记为 null，当日补登记原件给出 19:30:56，沿用原截止 10/19 及越带取消。旧 MA 备选不可达、RB 空备选范围及已到期标签、郑州 701 末日 01/14 继续按已核纠错处理。新到的 M 盘中参数两日冲突已在取数阶段留空，未采纳未经核实的限额。未按缺失数据恢复许可。期限、换月、止损和压力均可用现行规则处理。没有支持调整参数的缺陷或同输入行为差异，无方法适配或拟议版重评。

## 结构化结论

```yaml
CHANGE_CLASSIFICATION:
  state_refresh_needed: yes
  evidence_correction_needed: yes
  method_change_needed: no
FRAMEWORK_UPDATE_DECISION:
  update_needed: no
  update_level: none
  decision_reason: "收紧止损、合约换月和风险排期均按现行规则处理。旧案复核日期另行纠正。"
STATE_REFRESH:
  affected_scope: ["五个原登记", "五个品种及换月", "五个有序对"]
  completed_actions: ["核验三所日历和55个合约日", "按同合约复算价格", "复核原止损、期限及事件", "冻结V研究及逐项缺口"]
  current_report_refs: ["2026-12-13-market-research.md", "2026-12-13-execution-audit.md"]
KEY_VARIABLE_CHANGES:
  - {variable_name: "RB01参考止损", old_value: 3020, new_value: 3051, change_type: state_refresh, trading_meaning: "12/10首次穿线", downstream_impact: "仅复核真实敞口，不推定成交"}
  - {variable_name: "SR与CF主力", old_value: "01", new_value: "05", change_type: state_refresh, trading_meaning: "换月", downstream_impact: "重算各自通道和期限"}
  - {variable_name: "上期旧案复核行情日", old_value: "2026-11-27", new_value: "2026-12-04", change_type: evidence_correction, trading_meaning: "纠正旧标签用途", downstream_impact: "原信号日、登记与截止不改"}
EVIDENCE_CORRECTIONS:
  - original_claim: "将12/06审计旧案行11/27当作该期复核行情日"
    correction_basis: "12/06审计快照和逐合约价格为12/04；本次用12/11独立重核。"
    affected_decisions: ["五案G1", "五案G3", "RB原参考退出"]
    reassessment_result: "五个原入场均过期，压力排除不变。参考SL条件触及单列，实际风险和额度未知。"
DATA_FEASIBILITY:
  - {scope: "T价格", data_feasibility: available, missing_required_inputs: [], unavailable_enhancements: ["同厂同刻基差"], scope_change: "逐日主力与配置独立", recovery_condition: null}
  - {scope: "执行和账户", data_feasibility: temporary_gap, missing_required_inputs: ["M盘中限仓", "实时报价", "实仓挂单及经纪商条件"], unavailable_enhancements: [], scope_change: "不确定容量", recovery_condition: "核对当场表、实时报价和当日真实账户"}
  - {scope: "V", data_feasibility: research_only, missing_required_inputs: ["逐对可实现的经济区间", "5–20日修复机制", "MA09完整历史与流动性"], unavailable_enhancements: [], scope_change: "无有效锚，无撤回", recovery_condition: "按适用合约补证并在未来信号前冻结"}
METHOD_CHANGE_EVIDENCE: []
UPDATE_FOCUS: []
DO_NOT_OVERREACT_ITEMS: ["条件触及无实盘回单", "收盘接近通道下沿", "短期未触发", "数据商盘中参数缺口"]
EXECUTION_AUDIT:
  path: "research/futures/weekly/2026-12-13/2026-12-13-execution-audit.md"
  framework_version: "v3.0"
  coverage: partial
  active_scope: ["M", "RB", "MA", "SR", "CF"]
  research_only_scope: ["MA/RB/SR同品种月差"]
  summary: "八张末根未触发，五案保留时钟，五对缺锚。实际账户、成交、盈利和可执行机会总数未知。"
```

本期交接采用[市场研究](2026-12-13-market-research.md)、本判定和[执行审计](2026-12-13-execution-audit.md)。到期、纠错与未核实盘分别延续。未合并的状态更新不改变采纳范围。
