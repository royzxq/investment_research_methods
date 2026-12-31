# 项目状态与迁移边界

**2026-12-31 研究控制去重进入运行观察**

研究仓 [#96](https://github.com/royzxq/investment_research_methods/pull/96) 和 [#98](https://github.com/royzxq/investment_research_methods/pull/98) 已合入 `dev`，配套的[投资仓发布校验](https://github.com/royzxq/ai_investment/pull/288)已部署。12 月 30 日和 31 日共 33 份旧输入按原协议重放通过。新批次按[冻结与沿用约定](../adr/ADR-20261229-control-review.md)区分原定义和本轮观察，按[分范围举证约定](../adr/ADR-20261230-r6-review-groups.md)复核共同条件。

接下来观察 2～3 轮自然复研。按批次、证券和角色对照 `framework-snapshot/control-priors/`、本端目录、封口报告和正式写回结果。重试与 DSH 续交沿用原快照。优先查三件事。

- 仅更新日期或措辞是否又产生新指纹。对照上轮原定义，区分真实新增风险、无可用基线和重复改写。
- 角色能否只看到自己可用的分组。招商银行离线样本中，DSH 无分组提示，仍须对已发布 R6 的解除意见分范围举证。一个指纹的证据不能扩展到全组。
- 若有误放、漏项或完整证据被拒，按范围保留原始指纹、`covers`、`evidence_by_scope` 和冻结时点，核对发布前有无新限制。疑似误解冻立即排查。未遇到真实解除时，明确标记该场景尚未观察到。

投资仓的 `docs/playbooks/observe_research_controls.md` 提供只读核对命令。招商银行 184 项 R6 范围主张可以归为 100 个问题，原始义务不变。本轮不做模糊匹配或自动扩大覆盖。

2026-12-27 [期货周更发布流程](../../.agents/skills/futures-weekly-review/references/refresh-and-handoff.md#统一周更发布)改为研究日志、原料、交接与框架更新统一提交一个 PR，等待人工合并。此项取代 10 月 11 日关于期货日志直推主线的授权。日频仍只在本地接续，股票周更不变。

2026-12-24 本机自动个股研究已启用 [GPT 综合裁决](../adr/ADR-20261223-gpt-research-synthesis.md)的 v5 执行计划。新批次由 Codex 完整主研，Grok 默认独立估值和核证，GPT 初审按需请 DSH 独立补证或反方检验，最终由新 GPT 会话综合。需逐项复核存量限制、财报预测或新增硬限制时保留完整研究。配套写回已重载，只有 P1 时只作观察。已冻结批次沿用原协议。见[启用和回退](../../deploy/README.md#启用-gpt-综合裁决)、[分阶段用量](../../deploy/README.md#分阶段-token-用量)及[综合稿查询](../../research/README.md#gpt-综合裁决)。

首批 05:00 调度的 HK-01276、SH-600988、SH-603129 均走独立补证，06:36 完成综合交付，07:37 写回任务成功。三份封口可逐股重验，原两端报价留档，发布价格与综合稿按分舍入后的 P1 和通过持有回报复核的 T1 一致。直接终审、反方检验及 Grok 替补已有离线覆盖，本批未触发。此记录只验证交付链路，后续仍需用实际披露检验判断质量。

2026-12-21 本地期货取数更新至 v1.18.5，黄金与原油按真实主力月份更新。四周内十年国债和沪铝仅观察、甲醇并列优先，按[当期状态](../../framework/futures_framework.md#r-v3-state)到期恢复常规。盘前、盘后、周更任务均已同步。发布基线缺新版观察区时由盘前和周更另行补核，见[维护与实取验证](../../research/futures/maintenance/2026-12-21/2026-12-21-observation-update-codex.md)。

2026-12-20 期货日常深研统一在北京时间周一至周五 08:00 进行。19:30 [盘后任务](../../.agents/skills/futures-weekly-review/references/refresh-and-handoff.md#交易日盘后任务)只刷新数据、检查风险，将触发信号和待核项交给下一次盘前。周日周更仍读同一台账。仅盘前任务获授权通过现有飞书投资决策机器人私聊发送机会及重要变化。条件单建议列明触发价、止盈价、止损价及有效期，趋势策略注明无固定止盈和跟踪退出规则。通知回执保存在主项目 `research/futures/local-continuity/preopen/`，不触发交易。

2026-12-19 本机已接通股票关联工作区的只读采纳与[逐项对账](../../.agents/skills/investment-weekly-review/references/maintenance-handoff.md#跨工作区接续)，当前接续 12 月 19 日 r2 的 42 项待办，12 月 13 日 r2、r3 和 12 月 19 日 r2 及原始配对继续留本机。期货 v1.18.4 按实际月份取样并[逐场核对豆粕限仓与保证金](../../research/futures/maintenance/2026-12-19/2026-12-19-dce-parameters-codex.md)，12 月 17、18 日重放通过。工作日 19:30 运行[盘后核验](../../.agents/skills/futures-weekly-review/references/refresh-and-handoff.md#交易日盘后任务)，从 12 月 21 日起检查漏跑。调度已回读，首次跨日运行待核。方法与风险参数未改，本机实现不代表 main 已部署。

2026-12-13 股票 v5 执行复核已在本地接入。新准备的八文件 v11 批次冻结 `stock-review-guidance/v1` 提示，逐项核反解、持有回报、资产交叉、事件时点和触发依据。旧批次不追补。周更反馈的 `control_reviews` 按不同研究端的首笔、追加和持有差异定位原文，`reverse_check` 用原估值模型复算可比的利润倍数。见[执行更新与验证](../../research/investment/maintenance/2026-12-13/investment-2026-12-13-execution-update-codex.md)及[招行、小米隔离对照](../../research/investment/maintenance/2026-12-13/investment-2026-12-13-model-comparison-codex.md)。方法、阈值及 r2 交接保持原样，隔离交付不清除待复评。

2026-12-13 本地 `dev` 已采用股票 v5 和配套周度 Meta，见[本地采纳验证](../../research/investment/weekly/2026-12-13/investment-2026-12-13-validation-r2.md)。r2 核验时，原 42 项中，腾讯、阿里、小米各完成一项季度复核，21 只证券仍有 39 项待查。后续以实际选中的交接为准。可用[逐项对账](../../.agents/skills/investment-weekly-review/references/maintenance-handoff.md#逐项对账)复核，不能由日期、文件配对或模型多数自动销项。r2、r3 交接和对应凭证原位留在本机，跨机器使用需同时带齐公司档案和原批次来源。已共享的周更交接见[12 月 13 日首版](../../research/investment/weekly/2026-12-13/investment-2026-12-13-handoff.json)。

2026-12-12 自动个股调研新批次采用 `grok_first`，先 Codex 再 Grok，分歧时 DSH 复核。确认 Grok 额度耗尽时 DSH 替补，同股只计一次。2026-12-15 起，第二端 Grok 首次及重试均执行失败也按单股切换 DSH，其他股票照常派发。将 [生产配置](../../config/research_runtime.production.json) 的 `research_order` 设为 `dsh_first` 可恢复原顺序。冻结批次、分歧阈值、汇总方法和冷却不变。见[切换说明](../../deploy/README.md#切换个股研究顺序)。

2026-12-08 股票自动研究先发布 Codex＋DSH 基础共识。新冻结计划在第三份研究通过验收后逐项汇总 P1、T1。三价取中位数；拒报时核验三份报告中的依据，保留两价取均值，仅一价有据标单家，共同基础存疑则暂缓。新批次双端封口后，P1 价差严格超过 15%、T1 价差严格超过 20%，或同一指标仅一端报价且另一端明确不给价，任一项命中才调用 Grok，Coze 调用已退役。见[调度规则](../../deploy/README.md#自动生成-grok-build-补充报告)及[历史封口阈值回放](../../research/investment/maintenance/2026-12-06/investment-2026-12-06-grok-price-threshold-grid.md)。

2026-11-22 本地 dev 已采纳按主策略与实际业务补充的个股数据包。普通与红利研究按冻结版本核验经营假设，本地周更接续原报告和披露。见[采纳决定](../../research/investment/weekly/2026-11-22/investment-2026-11-22-change-decision-r5.md)及[当前方法与待复评清单](../../research/investment/weekly/2026-11-22/investment-2026-11-22-handoff-r5.json)。

2026-11-21 本地采纳的[创新药核心管线模板](../../framework/drug_pipeline_supplement.md)仅在少数核心管线的成败会明显改变公司整体估值时启用。新准备批次按 v4 冻结八份方法文件，既有批次按原快照恢复。当天第二次修订增加研究当天留底及关键结果披露后复核。见[初次接入](../../research/investment/weekly/2026-11-21/investment-2026-11-21-adaption-report.md)、[本次修订](../../research/investment/weekly/2026-11-21/investment-2026-11-21-adaption-report-r2.md)和[本地接续](../../research/investment/weekly/2026-11-21/investment-2026-11-21-handoff-r2.json)。

2026-11-20 本地采纳：普通股票仅在 AI 业务成败足以改变利润、现金流或现价解释时选读[业务补充模板](../../framework/ai_business_supplement.md)，结果并回公司原估值。新批次按 v3 冻结七份方法文件，已准备的 v1/v2 继续使用原文件。市场观测、5 项待复评与 4 个撤回来源按原日期接续。见[适配记录](../../research/investment/weekly/2026-11-20/investment-2026-11-20-adaption-report.md)及[本地接续](../../research/investment/weekly/2026-11-20/investment-2026-11-20-handoff.json)。

2026-11-18 当前采纳：A股与港股统一以同日中国十年国债作筛选，默认利差分别严格大于2及3.5个百分点。中债官网可替代TuShare国债权限；指定候选和每日抓包共用入口，旧冻结任务不改。港股的跨币种筛选差不写入同币种估值利差。5项待复评、4项撤回、25项历史评估接续。见[本轮适配验证](../../research/investment/weekly/2026-11-18/investment-2026-11-18-adaption-report.md)、[当前采纳](../../research/investment/weekly/2026-11-18/investment-2026-11-18-handoff.json)及[11月17日旧路由记录](../../research/investment/weekly/2026-11-17/investment-2026-11-17-handoff-r5.json)。


核对日期：2026-10-11（本次接续股票与期货；ETF沿用原核对日期）。这里记录接续线索，不替代 canonical，也不把历史行情、账户或拟议更新当作当前事实。

## 已给价中性校准本地采纳（2026-11-17）

用户授权先做最小修订，再按三股原包、估值日和证据截止固定配置复跑。新准备合同为 `two-price-controls/v10` / `stock-research-audit/v7`，价格schema仍v4；方法标识结尾为 `capital-v1-dcf-v4`。本次只新增已给价V50的五类假设、资本滚动、风险计价位置及联合敏感性审查，未修改R/D阈值、市场状态或原5项pending。旧冻结v1–v9按原合同恢复。合并前的中性校准方法见[11/17 原采纳记录](../../research/investment/weekly/2026-11-17/investment-2026-11-17-handoff.json)；[修改与验证](../../research/investment/weekly/2026-11-17/investment-2026-11-17-adaption-report.md)。未推送或重载调度。

立讯、中芯、海光分别完成固定Astra/xhigh的旧v9与新v10隔离试跑，估值日均11/16，精确证据截止及原包哈希不变。审查后V50中值31.15／11.71／45.11；立讯原始v10的31.31因重复/未证独立的FV资产加回被撤回，原始试跑保留、主审机械校正另存。观察P1为23.67／null／38.83，均未解除原限制。详见[独立对照与校正](../../research/investment/studies/neutral-calibration/2026-11-16/investment-2026-11-16-neutral-calibration-comparison-codex.md)。本实验没有证明拒绝率下降或保守倾向消除；原正式报告、latest及生产完成登记保持。

## 估值审计与本地dev接续（2026-11-14）

用户授权评审修复后合并本地dev，不更新正式报价。新准备合同为`two-price-controls/v7` / `stock-research-audit/v4`，增加中性基准、分部FCFF与同模型反解，保留资本/风险去重；旧冻结v1–v6按原提示和验收恢复。周更完成登记对audit-v3/v4强制其原合同的lifecycle和acceptance，算术实验不能登记正式完成。实际合并后按两份正文哈希建立[本地方法handoff](../../research/investment/weekly/2026-11-14/investment-2026-11-14-handoff.json)，保留原5项pending及证据日期；无全局新旧估值等价声明。审查及验证见[评审记录](../../research/investment/weekly/2026-11-14/investment-2026-11-14-change-decision.md)。未推送远端、未重启调度、未把隔离阿里/小米结果提升正式报价。

## 可持续分红基础估值采纳（2026-11-12）

用户明确采纳 canonical §4.1A 并授权兼容检查后同步生产。新方法 `stock-two-price-controls-v2-etf-relative-v1-dividend-v1` 在 V50 内明确计入可持续分红，与 R22 复用一致预测并去重。新准备的自动研究按本版及新的 adopted handoff 接续，旧冻结产物发布前按实际方法差异复核。市场证据沿用原披露截止，原 pending 逐项接续。版本、接口与生产验收见[接续记录](../../research/investment/maintenance/2026-11-12/investment-2026-11-12-dividend-production-codex.md)。

## Codex 先行与共享事实（2026-10-29）

用户采纳“先 Codex 完成，再 DSH 基于事实增量研究”。新准备的 Codex + DSH 批次顺序衔接，同股禁止同时启动，其他股票仍可并发；当时默认与上限均为4个根研究进程，现已调至5个（见[调度说明](../../deploy/README.md)）。Codex 额外交付带原始来源、摘录与哈希的事实包，DSH 在可追溯复用的基础上独立补证和估值，不接收 Codex 报告及估值结论。旧冻结批次不迁移；失败、重试及 DSH 恢复保持原轮证据绑定。详见[实施与边界](../adr/ADR-20261029-sequential-stock-evidence.md)。本机日频 Codex 及股票周更均已按用户要求配置 Astra / Extra High；DSH 继续原配置。此项改造不更新投资方法或共识计算。

## DSH 接替 CC（2026-10-23）

用户在完成隔离配对后授权正式替换。新批次 Codex + DSH，DSH 真实身份接替既有 Claude 业务席位，同批两者互斥；旧 frozen CC 计划不改。方法、共识、Coze、额度、168小时冷却及历史不变。执行/交接 v2 与旧 v1 并读；本机已于22:34空闲重载生效，原05:00排期与台账保留。结果见[迁移 ADR](../adr/ADR-20261023-dsh-research-seat-migration.md)及[实施记录](../../research/investment/maintenance/2026-10-23/investment-2026-10-23-dsh-production-rollout-codex.md)，不将隔离报告提升为生产研究。

## 执行架构解耦（2026-10-21）

按用户授权完成模型 profile 与本地 CLI harness adapter 的等价抽取，现有Codex/Claude默认、投研方法、参与/共识与Coze规则及历史合同保留；新增显式配置和新批次执行快照，恢复/重试不换读当前配置。定时入口可透传配置但本次未重装服务、未启用新profile、未切换dsh。接口、兼容与后续新增生产身份边界见[ADR](../adr/ADR-20261021-research-runtime-profiles.md)，实际测试/审查见[实施记录](../../research/investment/maintenance/2026-10-21/investment-2026-10-21-research-runtime-decoupling-codex.md)。

## 两价本地采纳（2026-10-18）

用户明确不要求前瞻影子测试，授权根据既有回测判断并完整本地落地。方法标识 `stock-two-price-v1`，新交付 v4/audit-v2，核心 P1/T1 与独立 entry/add/holding 条件；既有60/40预算、阈值及观测块保留。回测中取消区间减仓的效果两市不一致，不宣称收益优势。新正式批次走两价，旧历史与冻结批次保留版本，缺历史条件不补造 eligible；一只股票已发布 v4 后不能由旧共识降级。生产数据不批量重写，下一次研究按新协议自然接续。方法已由用户明确本地采纳；市场证据仍截止原记录，没有伪造新的周度市场研究或状态 handoff。部署与验证见本日 maintenance 的 two-price-production-rollout-codex 报告；后续 review-and-commit 报告记录提交前审查与修复，仍不推送。

## 当前方法与原状态背景

| 轨道 | 方法与状态 | 当前配套 |
|---|---|---|
| 期货 | [canonical](../../framework/futures_framework.md) v3.0；已有T信号可当前重评、在原有效期内向未来登记，不追认旧建议/成交。10/09行情已用v1.18输入重算，MA当前计划见[10/11重评](../../research/futures/weekly/2026-10-11/2026-10-11-execution-audit-r3.md)，实际执行条件与账户未齐 | [compact](../../framework/futures_framework_compact.md) / [数据协议](../../framework/FUTURES_DATA_PROTOCOL.md) v3.0，[future_data.py](../../scripts/future_data.py) v1.18.1及策略helper；新增handoff/refresh/continuity工具，10/11原v1.18真实API刷新通过、行情仍10/09；v1.18.1另修来源身份、未作新API验证；无收益验证 |
| 股票 | [canonical](../../framework/investment_framework.md) 与 [compact](../../framework/investment_framework_compact.md) 当前本地方法 `stock-two-price-controls-v2-etf-relative-v1-dividend-v1-capital-v1-dcf-v4`，按11/17匹配handoff接续；市场证据日期与pending沿原记录，本次未刷新行情 | 新准备controls-v10 / audit-v7，旧冻结合同兼容；三股历史同包实验单独保存，不提升正式报价或latest。11/17记录为当前本地方法入口；此前发布记录仍为历史 |
| ETF | [canonical](../../framework/etf_framework.md) v2.1，八主题、双月评审 | v2.0 格式快照兼容；最近评审为 [10/01 review](../../research/etf/reviews/2026-10-01/etf-2026-10-01-review.md)，正文已于 10/02 修订；旧 monthly-review 不作为现行一期 |

## 待接续事项

- 2026-10-15按用户要求修复自动个股一致性：新准备批次冻结本端报告作折扣基线，发布前核收入/利润率/调整/PE/股本链、风险唯一归属、折扣值/区间变化依据、冻结模式及全部阻断合取解除；D5分等待与重建复评完成，R21退出不直接解冻。新审计嵌在报告，轻量v3及旧prepared/封口兼容，canonical/compact未改；只做本地代码/技能更新，未推送或部署远端。宇通同原包/证据完成Codex隔离r2：V50基准25.64不变，P1 17.78→18.33，仅terminal3%归零；用途由frozen改observation是财报触发不等于轮动承接的纠错，R9/R4仍限制买入，P2取消。原正式结果/latest不覆盖。实现、生效范围、实际验证及限制见[修复与复评记录](../../research/investment/maintenance/2026-10-15/investment-2026-10-15-research-consistency-repair.md)。

- 2026-10-14 Coze 条件第三模型已本机接入：仅沪深A股本轮 Claude/Codex P1.base 按 max/min−1 严格超过10%触发；Coze必须明确P1/T1，原两模型先完成回写。成功补充保留原seal/回执，按原共识及写回消费；报告/JSON以coze独立保存，邮件证据冻结。2026-10-15按用户追加要求，发送15分钟无可归属回复即failed终止，不重试、不发布迟到结果；同批intent/失败历史防重入。招商银行、中国海油、中国神华、宇通客车、金力永磁五个请求已关闭失败，原未匹配报告证据保留，无Coze成功交付。持续heartbeat `coze` ACTIVE，每15分钟仅扫描未来合格新批次。投资调度器已重载。规则见 [Coze契约](coze-research-automation.md)，部署/验证及真实回执见 [接入报告](../../research/investment/maintenance/2026-10-14/investment-2026-10-14-coze-integration-report.md)。

- 2026-10-14 个股报价导出定向修订：新交付采用 `stock-research/v3`，P1/P2 显式提取报告最终报价，不再由导出器从 V50/折扣重新计算；P1 单价仅 base，原报告有区间才保留 low/high，仅区间无基准时 base=null。研究公式与固定参数不变，V50 仍支持原单位换算；latest 与接续兼容 v3/v2 并按估值日期选择。随后按用户明确授权，将本地既有 65 份价格地图逐份对照原报告原位重提取为 v3，不保留旧版 JSON；原报告字节、P1/P2 报价与生成端归属不变。同步重建 latest、重绑 19 份自动研究封口及回执，并通过相邻 ai_investment 仓库既有属主接口校正本地报价和 CSV（中远海控、正泰电器价格行更新，恒瑞医药补入 10/09 行）。65 份结构/价格引用、原文哈希、19 份回执及重复执行校验通过；这次历史重提取不代表重新研究或行情刷新。审计位于 `output/price-map-v3-reextract-2026-10-14/`。

- 2026-10-05 个股入口：`stock-research` 与 `deep-research-auto` 现维护于 `.agents/skills/`，`.claude/skills/` 同名文件为兼容入口。个股最终 JSON 使用 `stock-research/v2`，仅 `meta/price_map/monitoring`；计算工具为 `scripts/stock_price_map.py`，旧 v1 只作复评历史输入，不能直接迁移单位混杂的 V50 或示例价格。10/05 的 600066、01952 报告与 JSON 保留原研究内容（目录迁移仅修正引用），尚未按修复版重新研究；原参数空值、P2/换汇及事实冲突须在后续复评中解决，不能视为已修正价格。
- 期货10/11定向重构已替代此前期货框架适配待办，见[实施报告](../../research/futures/maintenance/2026-10-11/2026-10-11-v3-refactor-report.md)。两策略/G1–G6、30个当前锚与277旧ID迁移保留；[当期研究r2](../../research/futures/weekly/2026-10-11/2026-10-11-market-research-r2.md)已完成，MA的版本时间障碍由[当前重评r3](../../research/futures/weekly/2026-10-11/2026-10-11-execution-audit-r3.md)纠正，旧r2留作历史。后续[更新机制改造](../../research/futures/maintenance/2026-10-11/2026-10-11-weekly-update-mechanism-implementation.md)已完成三类分流、精确[采纳交接](../../research/futures/weekly/2026-10-11/2026-10-11-handoff.json)与真实API[轻量刷新](../../research/futures/refresh/2026-10-11/2026-10-11-signal-refresh.md)。旧影子引擎仅历史，v3轨迹暂人工核验；未核真实账户。随后[复审修复](../../research/futures/maintenance/2026-10-11/2026-10-11-weekly-update-mechanism-fixes.md)补齐跨 worktree 共享、v2 兼容迁移、V/原计划刷新及存量研究；维护合同 v2，原候选 ID/时钟不变。用户已授权将本批期货改动提交、推送并创建 PR，不自动合并；发布分支包含尚未进入远端 main 的期货 v3 前置，排除无关股票提交。PR 合并前不视为 main 已部署；本轮保持 T/V 参数和核心风控。
- 股票 [9/26 change-decision](../../research/investment/weekly/2026-09-26/investment-2026-09-26-change-decision.md) 是历史提案，不能整包视为待执行方法；10/11已合并的股票PR #43完成当期适配及R21保护。本地本次维护进一步修复接续、临时冻结估值及未定义出口，见[审阅报告](../../research/investment/maintenance/2026-10-11/investment-2026-10-11-weekly-update-mechanism-review.md)与[改造及验证](../../research/investment/maintenance/2026-10-11/investment-2026-10-11-weekly-update-mechanism-implementation.md)。
- 期货 9/26 报告称最新快照为 9/19；本工作区另有在迁移前 HEAD 已提交的完整 `research/futures/snapshots/2026-09-21-data-snapshot.txt`（v2.27/v1.16）。本地接续按真实文件、完整标记和各行情日期选择，不继承该旧断言；发布历史接续使用精确已提交采纳；10/11起已授权任务可隔离取得本期新数据，完整核验并提交原料后再用于published交接。9/21也不能代表10/04行情。
- 工作区的完整 `research/etf/snapshots/etf-2026-10-02-data-snapshot.txt` 在目录迁移前 HEAD 已提交；当前新路径仍属本地待提交迁移。按 10/04 评审日距今两天，格式可通过前置；各指数实际行情锚与公开估值、成分、全收益缺口仍须按正文核对。迁移未运行新的行情脚本或研究。
- [ETF 比较偏差与置换诊断](etf-timing-validation.md)、[恒指全收益代理](hsi-total-return-proxy.md) 保存独有历史发现，均待复现。旧收益、显著性、接口成功率不升级为已核实结论。
- 2026-10-05 核对本机 Codex 自动化：期货与股票周更均 ACTIVE，分别调用本仓对应 skill，并在独立 worktree 按既有授权发布；PR #28 监控 PAUSED。未发现本机 ETF 定时定义，远端 Claude Routine 未核验。本次只改输出契约，未更改调度或发布授权。自动化提示词未硬编码旧报告路径，无需修改；远端运行基线需包含完整迁移后才使用新版契约，不夹带本地迁移发布。

- 2026-10-11 本机期货自动化已通过工具更新：周更仍为周日01:00、full+publish；新增工作日19:30收盘刷新，仅本地保存。两者ACTIVE、GPT-6 Sol/High，基于Asia/Shanghai。任务先核 origin/main 的实际方法/维护合同与工具；缺部署则deployment_missing，不回退旧流程、不夹带本地改动。当前本地机制已验证，尚无新配置定时运行结果；初次发布阶段已 fetch，当时 origin/main 为 44f3741（尚无期货 v3 与维护 v2），不能把本地验证或 PR 分支视为 main 已部署。此前632项离线测试及真实行情刷新记录见原实施报告。日频与周更现均已更新为 v2 配置；周更初次审批拒绝后，用户已明确授权自动推送研究日志、为框架修改创建 PR 且不自动合并，现有任务已更新并回读确认，任务/项目/调度/模型保持不变。授权后证据及本次验证见复审修复报告。本次最终700项离线回归及治理/审计/skill检查通过，真实材料已离线接续复跑；尚无新版定时跨日运行结果。此条替代10/05关于期货自动化无需修改的当时结论；股票与ETF未改。

2026-10-11股票自动化后续核对：`automation-2` 已通过工具更新并回读，保留周日02:00、ACTIVE、GPT-6 Sol/High及原项目，继续自动推送研究日志、方法修改创建PR、不自动合并。周更区分三类变化，部署未齐时报告 deployment_pending；本次改造按用户授权提交、推送并创建PR；合并前不声称已在main部署，尚无新版定时实跑。此条替代此前“股票未改/无需修改”的当时结论，完整验证记录见股票改造报告。

## 历史资产的处理

- `.claude/skills/` 和专属项目会话、七份记忆有备份；Codex 使用 `.agents/skills/` 的四个新入口及阶段 references。通用投研、飞书技能与新版吸引子已在 Codex 存在，未再复制。
- Claude 旧“尚未推送”等记忆已落后于当前 Git 历史，不导入为永久规则。`framework/reference.md` 依赖缺失文件，`research/futures/archive/2026-09-13-legacy-output.txt` 为旧期货输出；不替代现行方法。
- 迁移前 HEAD 已提交的五张 9/25 core 卡片属于旧 ETF 方案；现行 v2.1 的八主题边界优先。`research/etf/archive/legacy-cards/v1-archive/` 为首期承接历史，不能从旧卡片推定当前账户。
- `.claude/worktrees/etf-track+day0` 无独有提交且为 main 祖先；原目录仍保留，未删除、合并或当作新入口。`.venv/` 与 `output/` 保留本地环境和缓存，不把它们当作方法权威。

## 私有备份与恢复

仓库根 `.migration-backups/2026-10-04-claude-to-codex/manifest.json` 记录 SHA-256、大小、文件数和原始未提交研究校验值。目录权限为 700，归档/配置备份为 600；整个目录被 Git 忽略。

| 归档 | 内容 |
|---|---|
| `working-assets.tar.gz` | 原 11 个 Claude skill 与迁移前未提交的 11 个研究/草稿文件 |
| `claude-project-history.tar.gz` | 本项目 Claude 会话与七份记忆 |
| `etf-study-2026-09-30.tar.gz` | 原临时 scratchpad 的 38 个回测、预注册、结果和数据文件 |
| `market-data-cache.tar.gz` | `output/` 的行情及原始缓存 |

另保留 `codex-config.before.toml`、`README.before.md`、`gitignore.before`。备份可能含私人会话或账户资料，不作为可共享研究附件。

恢复时先与 manifest 核对归档 SHA-256，用 `tar -tzf` 查看成员，再解压到独立临时目录后选取所需文件；不要直接覆盖当前工作区。Gemini 的注册在本机全局 Codex 配置，回滚该注册时只移除对应 `mcp_servers.gemini-search` 段并保留之后其他配置；完整旧配置仅用于对照，不能覆盖新工作。

## 本次迁移验收

- Codex 本地 app-server `skills/list` 实际发现四个入口，均为 `scope=repo`、`enabled=true`，仓库技能解析错误为零；四项 `quick_validate.py` 通过。
- 离线全量回归 231 项通过，框架结构检查通过。回归曾复现 HEAD 基线的一个 error 和两个子测试失败；仅为两个隔离测试夹具补注入 `daily_settlement_changes` 与 `math` 后通过，未改生产脚本、策略或参数。
- 独立只读场景验收检查单阶段 compare、无更新仍出期货审计、账户/专业资料缺口、ETF 10/04 合格与 10/20 过期前置、缺适配报告时 data-sync 停止，以及精简保真约束。验收为前置检查和任务推演，未执行新的完整投研。
- 四个归档 SHA-256、全部成员可读性、11 个迁移前工作文件原样与私有权限已核验。原 MCP 定义保留；新增配置与文件未出现现有 Gemini/Tushare 凭据字面值。
- Gemini 注册、stdio 握手、工具发现及六项离线回归通过；Codex 本地 `mcpServerStatus/list` 实际加载 `gemini-search` 并发现 `gemini_web_search`。允许联网的真实 API 查询返回 HTTP 400 地区不支持，成功搜索尚未通过；[上期所官网](https://www.shfe.com.cn/) 的内置搜索及正文读取兜底已完成。2026-10-05 按用户要求回退为内置搜索：全局/项目规则、深度研究技能和本机股票/期货周更任务统一使用默认搜索，Codex Gemini MCP 暂停启用，保留服务与凭据配置供以后恢复。

## 研究目录迁移（2026-10-05）

输出契约见 [research 导航](../../research/README.md)，逐文件旧新路径与校验值见 [迁移清单](../research-layout-migration.json)。本轮仅改目录、引用和读写接口，不更新市场判断；历史审计 JSON 与 ETF 冻结预注册字节保留。工作区既有未提交技能与个股研究内容继续保留。自动化读取已提交快照的要求不变，新路径未提交时不能冒充已提交输入。
