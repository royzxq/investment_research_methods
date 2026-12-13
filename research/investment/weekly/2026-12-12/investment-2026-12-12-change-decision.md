# 元框架变化检测结果 · 股票方法专项复核

2026-12-12 北京时间 · generator=codex · 本地方法提案 · 没有生成新市场周报

## 1. 比较对象和证据范围

本次按用户对上轮有效性审查的反馈，检验既有框架是否能把同样的事实转换成一致、可复核的判断。专项输入为本地 12 月 12 日[有效性审查](/Users/xinquanzhou/Workspace/investment_research_methods/research/investment/maintenance/2026-12-12/investment-2026-12-12-framework-effectiveness-codex.md)及[同股对照](/Users/xinquanzhou/Workspace/investment_research_methods/research/investment/maintenance/2026-12-12/investment-2026-12-12-paired-review-codex.md)，原报告最晚估值日 12 月 11 日。本次没有重新取数、逐股估值或推断当周宏观状态。

编辑基线是仓库 `631191405855738604d72882608f92e28848827b`，已包含 `10770f6` 合并的方法变化。[12 月 6 日明确采纳的交接](../2026-12-06/investment-2026-12-06-handoff.json)绑定当时的方法副本。它能证明当时采用了什么，不能证明其与本次编辑基线或修订稿兼容。三份输入的内容哈希如下。

| 文献 | SHA-256 |
| --- | --- |
| investment-2026-12-12-framework-effectiveness-codex.md | eb8df15d24d30e5287bed193f00dfd4985fa1a9801d235014eb264c44af58edf |
| investment-2026-12-12-paired-review-codex.md | 7b220593b3a946571656df5b1add084b315534bb2ad642aafdb04abfafa0ef0c |
| investment-2026-12-06-handoff.json | 0ba24441557627a8e797f54beb4cd77e44aebd8418502951647681f681747cfd |

## 2. 总结论

`method_change=true`，级别为 significant。主研究顺序、两价、阈值和分轨保留，局部裁决足以改变新增资格和退出要求，因此须审阅后才能采用。`state_refresh=false`，`evidence_correction=false`。本次修复潜在失误、补足方法说明，没有证据表明某条已采纳市场记录必须撤回。原撤回继续保留。

## 3. 原七项输入与方法影响

“未更新”只表示本次没有市场新输入，不能解读为市场没有变化。

| 输入 | 原基线 | 本次 | 改动的使用方式 |
|---|---|---|---|
| MAIN_CONTRADICTION | [上次研究](../2026-12-06/investment-2026-12-06-market-research.md) | 未更新 | 从日期、可见性和传导核对适用范围 |
| DOMINANT_RETURN_DRIVERS | 同上 | 未更新 | 区分可见订单与足额盈利 |
| KEY_CONSTRAINTS | 同上 | 未更新 | 分开判断政策、预期和持有理由 |
| PRIORITY_MECHANISMS | 六机制及既有权重 | 不改 | 权重用于研究覆盖 |
| FRAGILE_NARRATIVE | 上次研究 | 未更新 | 明确经营反证与市价要求 |
| TOP_MISTAKE_TO_AVOID | 同上 | 未更新 | 不从冻结率反推估值偏差 |
| PRECHECK_ITEMS | 十项前置检查 | 不增减 | 对齐数据来源、阶段和三值判定 |

## 4. 变化审议

全部为待审方法或其执行修复。正反情形、边界和例外见[适配报告第 3 节](investment-2026-12-12-adaption-report.md)。事实冲突、缺口与合理判断差异分别处理。

| 原问题 | 拟改方向与对象 | 重要性及代价 |
|---|---|---|
| C0 同日两份有效股息率冲突仍可选后值 | 新取数先待核，保留双来源 | 重要，短时修订也可能延后分类 |
| R1 数据与条件错位，温度缺少判档依据 | 普通股固定比较顺序，按完整条件裁决 | 重要，可比性弱时需补证 |
| R3 订单可见即认定对冲 | 对同期限经营补偿和压缩分别估计，核 R2/R4 | 重要，早期企业可能只能给边界 |
| 双轴冻结、解除与仓位叠加含混 | 依独立风险计数，逐项复核，重复影响只处理一次 | 重要，一轴不利加另一项独立风险可能冻结 |
| 事件、油价与修复计划适用性不清 | 按暴露补证，按完整计划 ID 留存责任 | 重要，不从缺口直接推断失败 |
| 终局不可达可被解释为一律退出 | 分开核现价要求与原持有理由 | 重要，需回查原经营假设 |
| 多地上市、T1 及模型反解可跨口径解释 | 补充同口径对照与重叠复核 | 局部，保留有据差异 |
| 方法切换时旧记录不再入选 | 只读盘点待复评及撤回，不改变选取结果 | 重要，仍需正式证据完成复评 |

## 5. 接续与不应过度反应

[接续清单](evidence/investment-2026-12-12-continuity-diagnostic.json)逐项列出原始时间及出处。11 项继续待核，4 个撤回来源继续隔离。本次无新增完成凭证，不以新报告存在、测试通过或本地改动结案。未新建或取代任何 adopted 交接。没有调整红利 HD1–HD8、股息利差、DCF 参数、ETF 机会成本参数或组合预算。新读数冲突仅阻止未裁决事实进入分流。

## 6. 结构化输出

```yaml
MAINTENANCE_CLASSIFICATION:
  state_refresh: false
  evidence_correction: false
  method_change: true
FRAMEWORK_UPDATE_DECISION:
  update_needed: "yes"
  update_level: significant
  decision_reason: "专项修订执行歧义，保持六种机制与研究顺序。"
KEY_VARIABLE_CHANGES: []
UPDATE_FOCUS: ["C0 输入一致性", "R1/R2/R3/R4", "温度及 R5", "R6/R14", "D5/R21", "终局及持有回报", "周度接续"]
DO_NOT_OVERREACT_ITEMS: ["不按冻结率调整估值", "不把旧观察延用为当期事实", "不以模型多数票消除分歧", "不回写旧快照"]
RULE_EVALUATIONS: []
PENDING_COMPANY_REVIEWS:
  - {"company": "SZ-300308", "trigger_id": "R6/S5548-named-exposure", "trigger_date": "2026-09-24", "identified_at": "2026-10-18", "evidence_cutoff": "2026-10-25", "last_pending_id": "investment-2026-12-06-handoff", "status": "pending"}
  - {"company": "SZ-300502", "trigger_id": "R6/S5548-named-exposure", "trigger_date": "2026-09-24", "identified_at": "2026-10-18", "evidence_cutoff": "2026-10-25", "last_pending_id": "investment-2026-12-06-handoff", "status": "pending"}
  - {"company": "SH-600276", "trigger_id": "Precheck2/Hengrui-settlement", "trigger_date": "2026-09-29", "identified_at": "2026-10-18", "evidence_cutoff": "2026-10-25", "last_pending_id": "investment-2026-12-06-handoff", "status": "pending"}
  - {"company": "HK-01276", "trigger_id": "Precheck2/Hengrui-settlement", "trigger_date": "2026-09-29", "identified_at": "2026-10-18", "evidence_cutoff": "2026-10-25", "last_pending_id": "investment-2026-12-06-handoff", "status": "pending"}
  - {"company": "HK-09926", "trigger_id": "Precheck2/Akeso-income-attribution", "trigger_date": "2026-10-05", "identified_at": "2026-10-18", "evidence_cutoff": "2026-10-25", "last_pending_id": "investment-2026-12-06-handoff", "status": "pending"}
  - {"company": "HK-09926", "trigger_id": "R6/Akeso-ivonescimab-US-CRL", "trigger_date": "2026-11-16", "identified_at": "2026-11-22", "evidence_cutoff": "2026-11-22", "last_pending_id": "investment-2026-12-06-handoff", "status": "pending"}
  - {"company": "HK-00700", "trigger_id": "R6/Tencent-Q3-cash", "trigger_date": "2026-11-18", "identified_at": "2026-11-22", "evidence_cutoff": "2026-11-22", "last_pending_id": "investment-2026-12-06-handoff", "status": "pending"}
  - {"company": "HK-09988", "trigger_id": "R6/Alibaba-SepQ-cash", "trigger_date": "2026-11-19", "identified_at": "2026-11-22", "evidence_cutoff": "2026-11-22", "last_pending_id": "investment-2026-12-06-handoff", "status": "pending"}
  - {"company": "HK-01810", "trigger_id": "R6/Xiaomi-Q3-post-event", "trigger_date": "2026-11-24", "identified_at": "2026-11-29", "evidence_cutoff": "2026-11-29", "last_pending_id": "investment-2026-12-06-handoff", "status": "pending"}
  - {"company": "HK-09926", "trigger_id": "R6/Akeso-HARMONi3-squamous", "trigger_date": "2026-11-30", "identified_at": "2026-12-06", "evidence_cutoff": "2026-12-06", "last_pending_id": "investment-2026-12-06-handoff", "status": "pending"}
  - {"company": "HK-09988", "trigger_id": "R6/Alibaba-BIS-remote-access-FAQ", "trigger_date": "2026-12-01", "identified_at": "2026-12-06", "evidence_cutoff": "2026-12-06", "last_pending_id": "investment-2026-12-06-handoff", "status": "pending"}
COMPLETION_EVIDENCE: []
WITHDRAWN_SOURCES:
  - {"path": "research/investment/weekly/2026-10-11/investment-2026-10-11-change-decision.md", "sha256": "06b59f529cf18cbfe55c08dffe10ca99ecb8c75ed5fbba6678e43fe681b2187a"}
  - {"path": "research/investment/weekly/2026-11-01/investment-2026-11-01-handoff.json", "sha256": "fda43aaf255b7923a81eac8be8f70579b8011b09ab0c9c091de07d283b7fe08b"}
  - {"path": "research/investment/weekly/2026-11-06/investment-2026-11-06-handoff-r2.json", "sha256": "55cb5e344a07d90e3582a607e1e1d204570f1760e46ea3b7fcbae54b2cb489b4"}
  - {"path": "research/investment/weekly/2026-11-06/investment-2026-11-06-handoff-r3.json", "sha256": "1bcfb1598deadff205fbf0ba42b6b0c494339690b9d89a0e3b33ddc4ddc01d6c"}
```
