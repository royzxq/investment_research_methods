# 股票元框架调研（阶段①）

单独执行 `research` 时只保存市场研究。环境、检索、日期与同日写入按入口及根 `AGENTS.md`，不自动比较、采纳状态、开个股批次、修改框架或发布。

## 输入与执行

- 以入口的北京时间 `AS_OF_DATE` 绑定[元研究指引](../../../../projects/meta_investment_analysis/INSTRUCTIONS.md)的 `{{AS_OF_DATE}}`，不改模板。按[维护接续](maintenance-handoff.md)核可用基线、待复评与撤回范围。使用当时可见的已读原件，旧报告缺项记当期未研究，冻结批次不追补。
- 完整执行六步和适用专项，覆盖中国 A 股与港股的宏观流动性、政策监管、产业、资金风格、估值风险偏好及海外映射。对照事前预期与实绩，核主线、竞争解释与反证。按已采纳方法评六种机制的研究优先级，保留供给冲击重估型。
- 市场事实传至公司时，写明原假设、受影响环节、已吸收和未决影响。按 C1 核组合条件，区分市场触发、待逐股复评和有据解除。遇同股正式报告分歧先核可比性、同端旧限制与假设。个股定价及方法裁决留给相应阶段。

## 输出

- 按指引九节写 `research/investment/weekly/<AS_OF_DATE>/investment-<AS_OF_DATE>-market-research[-rN].md`，整包共用一个 revision。第 8 节按模板用一张表追溯至多 3 项重点，未完事项完整保留在第 3、4 节，无变化不凑数。
- 第 9 节保留 `MAIN_CONTRADICTION`、`DOMINANT_RETURN_DRIVERS`、`KEY_CONSTRAINTS`、`PRIORITY_MECHANISMS`、`FRAGILE_NARRATIVE`、`TOP_MISTAKE_TO_AVOID`、`PRECHECK_ITEMS`。沿用 ETF 与基准证据，不加必填顶层字段。返回报告全文与路径作为 `CURRENT_META_RESULT`，供阶段②核原文后分类。
