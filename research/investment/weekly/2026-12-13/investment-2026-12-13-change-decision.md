# 元框架变化检测结果

## 0. 上期预备观察项复核

截止 2026-12-13 02:00（北京时间）。按上期正式研究、决定、#81 观测合并和本周 #82 后的方法逐条判断。以下均为已采纳规则。上期无待审阈值，未部署的本地反馈提案不代替任何一项。读数与原件见[本期元研究](investment-2026-12-13-market-research.md)和[来源台账](evidence/sources.md)。

|观察项|前期 → 当前|影响与交接|
|---|---|---|
|D1、R2、R3、R18、R6|会议待发 → 12/10 北京时间加息 25bp，SEP 2027 上修，11 月美国 CPI 3.7%。常态化出口及 CPI >4% 均 not_triggered。十年 CMT 截至 12/7、8 两组严格五连 triggered，至 11 日最新窗 not_triggered|高估值成长保留盈利对冲验证与原档位。对在册实质暴露按事件结果复评，列第 6 节。旧触发独立保留。|
|R20、R19|10 月同月仍未达。11 月购进减出厂 3.1 个百分点，11 月社零与贷款配对 unknown。政策第二环 unknown|无对冲内需仍从严。已发布会议不用未来日历继续封锁，另核原预案与实际影响。|
|D5、R21|12/4 两融由缺口补为 −150.7210 亿元。末三日第一天成交 1.421796 万亿元，科创50 三天均低于 1516.2。12/11 两融不完整|深化 triggered，退出和原重建分别 not_triggered。新承接冻结、追加暂停。|
|R14、R17、R7|油价现货与预测、台积电收入有增量。同主力油价、黄金及美元序列、同客户资本开支和本地订单联合信号 unknown|保留上游和成本端双向测试、实际合同与回款核验。|
|R22、资本与管线|净申赎近似和价格效应分离，港元价差有实测。医疗基金规模与份额反向。海外授权与肺癌 OS 未结清|前瞻 unknown。银行与注销事件分开核权利和分母。仅进入具名复核。|

## 1. 基本信息

generator=codex，股票 A/H，首版 revision=null。研究锚 12/11，方法为 stock-strategy-split-v4-common-v7-dcf-v4-ai-v1-pipeline-v1。已实际复核 main 870419d 的 #45（f145899）、#61（949d020，R22 及生产接续）、#81（c3da5b5）、#82（10770f6）和 #83（6311914）。维护入口与 R22 的 deployment_pending=false。12/12 本地拟议流程单独标记 deployment_pending=true，缺少 main 上入口变更、诊断/连续性扩展和正式反馈接线的合并凭证。其诊断仅作本地交叉检查，不写入正式方法。

|身份|路径|SHA256|
|---|---|---|
|market_research|research/investment/weekly/2026-12-06/investment-2026-12-06-market-research.md|71107139f4c9bf927515dc4bce26c9174440e1de02dd44a7c04b813d29bc8382|
|change_decision|research/investment/weekly/2026-12-06/investment-2026-12-06-change-decision.md|2253d576935d0cc5128581dcafbfe12b1026fd102fa70ce1f54ee6d26d074b4d|
|上期 adopted|research/investment/weekly/2026-12-06/investment-2026-12-06-handoff.json|0ba24441557627a8e797f54beb4cd77e44aebd8418502951647681f681747cfd|
|上期适配|research/investment/weekly/2026-12-06/investment-2026-12-06-adaption-report.md|223c82289f4e32ed77a6d9ef4de622ec8a4aa8a463490f85ef61d3575852a95f|
|本期研究|research/investment/weekly/2026-12-13/investment-2026-12-13-market-research.md|4f9871436d0ebc769e139e68edc14c0173cc1705a2ee2e53e99efc5992317d6c|
|canonical|research/investment/weekly/2026-12-13/evidence/investment-2026-12-13-handoff-methods/investment_framework.md|d3da65ff4a2b4a28e95b37d4fec49f3f3f7a59b115b48374ba2403a5a80532e6|
|compact|research/investment/weekly/2026-12-13/evidence/investment-2026-12-13-handoff-methods/investment_framework_compact.md|9abf93f2c117a9221d163d5ada2d69c11f8be2bfc41b04cf64643c144eff3d80|

当前 framework/investment_framework.md 与 framework/investment_framework_compact.md 全文对应上表两份副本。双方法指纹、共享规则及其余依赖见 [method-audit](evidence/method-audit.json)。上期 9fb5608 的 adopted 在其原方法下可选，按本周新指纹初选为空。复核 #82 仅共享 C0 及所传递的依赖差异后，在本期记录明确接续新方法，并按原证据判断历史事项。不给旧方法全局兼容许可。公司、期货和 ETF 报告未充作市场基线。

## 2. 总结论

- **state_refresh=true**。宏观结果、行情、公司事实、R22 上下文和未完成事项按当前规则更新，直接交接。
- **evidence_correction=true**。#81 的两份观测有两条错误月份标签，[BLS 原文与撤回边界](evidence/employment-period.md)已核。12/4 两融从未知补齐、美国 CPI 新月份披露和 Q3 持仓补查均属增量。未发现前期错误完成声明或错日债息。
- **method_change=true，update_needed=true，light**。仅记录跨周已采纳的 #82。未形成新的方法提案。当前规则、参数、红利模型和共享正文无需再修订。两份框架仅观测块走本期一个 PR，独立状态不等该 PR。

## 3. 新旧七变量比较表

|变量|12/6 证据|12/13 截止证据|方向与框架核对|
|---|---|---|---|
|MAIN_CONTRADICTION|需求与现金不足以覆盖算力和融资|购销差扩大、海外再次加息与内需政策并存|重要，现金兑现压力扩大，D1/D8 保留|
|DOMINANT_RETURN_DRIVERS|选择性盈利兑现、事件重估|政策重估、海外映射|重要，事件已落地，盈利仍是检验条件|
|KEY_CONSTRAINTS|弱需求、许可、承接|资本成本、成本传导、承接|重要，许可转入具名核验，三个出口未放松|
|PRIORITY_MECHANISMS|现金、事件、供给优先|六机制次序保持|无变化，周期周内中、D4 中高，各保留原口径|
|FRAGILE_NARRATIVE|许可必然毁损、PFS 全面外推|政策足以同步修复利润与估值|重要，旧假设仍待验证|
|TOP_MISTAKE_TO_AVOID|身份定价和重复计价|政策、临床、交易额重复计入|轻微，既有 §4.1 与 R22 已约束|
|PRECHECK_ITEMS|许可回报、临床现金、修复基准|加查成本和除息、实测价差与利率路径|轻微，仍为三项|

## 4. 重要变化项

下表按 old_value → new_value 给出 change_direction，连同 change_type、importance_level、research_meaning、downstream_impact。沿用元研究及来源台账 ID。

|证据与旧值 → 新值|变化类型 / 重要性|研究含义|下游影响|
|---|---|---|---|
|M3–4 3.75–4.00 → 4.00–4.25，2027 中位上修 50bp，长端回落|state_refresh / 重要|路径变化与当日长端方向不同，借款重定价及汇兑逐笔判|核美元融资、港元折现与盈利对冲，已入资本成本的压力不重复折价|
|M1–2 购销差 2.2 → 3.1，需求出口不变|state_refresh / 重要|有锁价的饮料和可提价企业相对缓冲，项目制造负担上升|核东鹏锁价比例、正泰合同和收付日，费用与售价不共同套最差值|
|I2 上周末三日成交均越 1.6 → 本窗一天未越，指数 1361.08 → 1347.97|state_refresh / 重要|成交改善尚未形成连续承接|两个出口独立滚动，缺一日两融不补值|
|L1–3、B-A 至 B-H，510300 折算约 +10 → +74.90 亿元，半导体由负转正，信息价格 +1.26% → −2.65%|state_refresh / 重要|资金、成交、净值方向可分离。补全收益与价差，不更换原参照|保留实际交易成本与机会成本界限，前瞻无值，未改 P1/T1|
|C1–2 美的预计分母 → 注销后多 235,423 股，银行从方案至权利时点|state_refresh / 重要|库存股已扣、已除息分配不再计未来现金。资本债看普通股归属|按第 6 节核美的分母及现金流。中行登记日、招行方案与资本要求按各自时点|
|B1–3、C3 海外收入增长、国内试验许可、奖励改取存量|state_refresh / 轻微|未直接填补订单利润、转让对价或 OS|[名单逐项](evidence/sources.md#ai-业务逐只复核)均保留，沿用 11/29。历史激励和现金不重扣。药品与 BIS 原事项续列|
|#81 非农及失业率标签 10 月 → 11 月|evidence_correction / 重要|12/4 披露的 −6,000 人及 4.0% 属 11 月，撤回错误数据期。上期市场研究、BLS 原文和数值有效|复核就业序列及招行事件，无证据表明曾因此错误解冻或改价|
|共享 C0 缺字段待分流 → 有完整派息证据可核零|method_change / 重要，已采纳|修复无现金公司的可分类性|新任务按 #82，旧冻结和 168 小时控制不变|

## 5. 方法变化审议

- **操作定义**　最近不晚于估值日且不超过7个自然日的有效未复权正收盘。TTM税前率缺失且核实过去一年左开右闭现金总额零时实算0%。A股须明确零分配、旧正额预案实施和除息可核，港股须完整现金事件和因子，短上市从已核首日算。减同日人民币十年国债，默认A严格>2、港严格>3.5个百分点走红利，否则普通。缺证pending，补齐重算，已冻不重路由。
- **经济理由**　可验证的零现金可以计算筛选利差。信息缺失并不意味着无分配，错路由会选错估值模型。
- **对象**　A/H自动分流与后续新任务，HKD与CNY仅跨币种筛选。红利HD6不沿用这一跨币种利差。
- **正例**　688981.SH 12/11收119.34元，现金0笔，0%减1.5173%为−1.5173个百分点，普通。
- **反例**　空查询、正额预案未核实际除息、港股因子断档均不能核零。缺同日债息时可留已核0%，利差仍空。
- **边界**　利差恰2或3.5不进红利。7日可用、8日超龄，短上市须含首日。窗口内发生正额派息即退出核零分支。
- **兼容影响**　共享依赖改变双方法指纹。旧冻结按原输入，保留全部独立控制和复评时钟。无全局兼容声明。旧报告按事项核兼容，不回填新版审计。

六只原任务的观察日、价格、币种与国债见研究 §4.2。没有新发现的错分流或待转批实例。#82 已单独合并，本次不再编辑红利、共享规则或依赖。若以后修改分流、红利估值或风险边界，留专项授权。当前周更覆盖 C0 与 R22 的要求已在两个阶段入口，不再新增字段或固定参数。

## 6. 不应过度反应、待复评、撤回与兼容影响

- 42 个 pending 涉及 22 只证券，11 个继承、31 个新识别。新识别含 13 个 FOMC 结果、5 个国内价格、3 个美国 CPI、4 个十年债滚动窗口实例和 6 个独立事项。触发日按原事件或当地交易日，跨日 FOMC 按北京结果日。前置预案日期和结果日分别保留。旧事项的截止列为触发留底时的证据日，本次核对截至 12/13。实际受影响范围以具名原控制为界。
- [配对索引](evidence/inventory.json)记录同证券报告原件哈希与生成端。12/9 的两份公司研究已涉及 12/7 美债读数，中国联通已讨论利率与价格，仍须分别核下一窗和说明会。招行 12/11 报告残留的会议及价格控制继续逐项核，未从日期推断风险已解除或所有事件均实质触发。企业公告和经营结果未知分列，长江电力到期安排不证明实际兑付。
- 表内 status 均为 pending，completion=null。须对应公司、触发日、真实生成端、完整报告/价格 JSON、证据截止和原方法哈希，按原生命周期与验收条件复核。旧报告必要时补定向复核和版本兼容证据。未启动公司批次，不重置七天冷却，不产生交易或账户结论。观察价和执行资格分开，不以触价或多端意见推定有效性。
- 本期 supersedes 上期 investment-2026-12-06-handoff，沿用四个来源撤回哈希（末节列），新增两条误标月份的原对象片段，合计六个撤回目标，不撤回整份方法或正确的原始披露。历史只追溯证据，不恢复撤回来源。后续若方法 PR 合并再绑定实际正文，不改旧记录。

|公司|触发身份|触发日|识别日 / 证据截止|触发方法指纹前缀|待核事项|
|---|---|---|---|---|---|
|SZ-300308|R6/S5548-named-exposure|2026-09-24|2026-10-18 / 2026-10-25|1ba69fd41b54|光模块客户与法案进度|
|SZ-300502|R6/S5548-named-exposure|2026-09-24|2026-10-18 / 2026-10-25|1ba69fd41b54|光模块客户与法案进度|
|SH-600276|Precheck2/Hengrui-settlement|2026-09-29|2026-10-18 / 2026-10-25|1ba69fd41b54|交割、到账与收入确认|
|HK-01276|Precheck2/Hengrui-settlement|2026-09-29|2026-10-18 / 2026-10-25|1ba69fd41b54|交割、到账与收入确认|
|HK-09926|Precheck2/Akeso-income-attribution|2026-10-05|2026-10-18 / 2026-10-25|1ba69fd41b54|权益及实际收款方|
|HK-09926|R6/Akeso-ivonescimab-US-CRL|2026-11-16|2026-11-22 / 2026-11-22|bc7388d3e58e|美国监管回复与补证|
|HK-00700|R6/Tencent-Q3-cash|2026-11-18|2026-11-22 / 2026-11-22|bc7388d3e58e|经营现金与投入|
|HK-09988|R6/Alibaba-SepQ-cash|2026-11-19|2026-11-22 / 2026-11-22|bc7388d3e58e|9月止现金及投入|
|HK-01810|R6/Xiaomi-Q3-post-event|2026-11-24|2026-11-29 / 2026-11-29|5d99ce758ea4|业绩后现金缺口|
|HK-09926|R6/Akeso-HARMONi3-squamous|2026-11-30|2026-12-06 / 2026-12-06|5d99ce758ea4|肺鳞癌 OS 和安全性|
|HK-09988|R6/Alibaba-BIS-remote-access-FAQ|2026-12-01|2026-12-06 / 2026-12-06|5d99ce758ea4|既有与新增远程服务资格|
|HK-00941|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|港元必要回报、人民币派息换汇与现金覆盖|
|HK-01810|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|港元折现、美元融资及远期研发回收|
|HK-01952|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|并购贷款重定价、偿付和药品现金流久期|
|HK-02513|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|美元到期融资、算力投入和经营回款|
|HK-06886|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|境外票据滚续及跨境资产重定价|
|SH-600900|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|水电长现金流、浮息债务与偿债压力|
|SH-600938|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|美元油价、上游现金和股息必要回报|
|SH-601717|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|设备业务汇兑、资本成本及普通股可得现金|
|SH-601877|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|项目融资、租赁滚续及授信到期|
|SH-605499|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|长久期股利折现及必要回报|
|SH-688356|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|长期经营现金流折现与汇率|
|SZ-000333|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|境外收入、汇兑、可转债再融资|
|SZ-300750|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|海外项目融资、订单久期与投入回收|
|HK-01810|R6/CN-Nov-price-release|2026-12-09|2026-12-13 / 2026-12-13|4fd7693fdbb0|耐用品售价、库存与零部件成本|
|HK-02513|R6/CN-Nov-price-release|2026-12-09|2026-12-13 / 2026-12-13|4fd7693fdbb0|算力合同成本与客户预算|
|HK-06886|R6/CN-Nov-price-release|2026-12-09|2026-12-13 / 2026-12-13|4fd7693fdbb0|信用对手、金融投资与资金成本|
|SH-600938|R6/CN-Nov-price-release|2026-12-09|2026-12-13 / 2026-12-13|4fd7693fdbb0|油价与购进成本的分子、分母传递|
|SH-601877|R6/CN-Nov-price-release|2026-12-09|2026-12-13 / 2026-12-13|4fd7693fdbb0|材料采购、售价结算和收付时点|
|HK-01810|R6/US-Nov-CPI-release|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|利率压缩与盈利对冲|
|HK-02513|R6/US-Nov-CPI-release|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|2027到期融资、利率路径与偿付|
|SH-601877|R6/US-Nov-CPI-release|2026-12-10|2026-12-13 / 2026-12-13|4fd7693fdbb0|项目融资与无降息倍数压力|
|HK-01810|UST10Y/rolling-five-gt5|2026-12-07|2026-12-13 / 2026-12-13|4fd7693fdbb0|美国观察日五连，核再投资回报与远期资本化倍数。12/9报告含12/7窗口，分窗核补证和适用验收。|
|HK-02513|UST10Y/rolling-five-gt5|2026-12-07|2026-12-13 / 2026-12-13|4fd7693fdbb0|美国观察日五连，核长久期权益与美元偿付。12/9报告含12/7窗口，分窗核补证和适用验收。|
|HK-01810|UST10Y/rolling-five-gt5|2026-12-08|2026-12-13 / 2026-12-13|4fd7693fdbb0|美国观察日五连，核再投资回报与远期资本化倍数。12/9报告含12/7窗口，分窗核补证和适用验收。|
|HK-02513|UST10Y/rolling-five-gt5|2026-12-08|2026-12-13 / 2026-12-13|4fd7693fdbb0|美国观察日五连，核长久期权益与美元偿付。12/9报告含12/7窗口，分窗核补证和适用验收。|
|SH-600900|R6/SCP001-maturity|2026-12-07|2026-12-13 / 2026-12-13|4fd7693fdbb0|25亿元到期安排与实际偿付、滚续、现金占用分核|
|SH-605499|R6/Dongpeng-Q3-briefing|2026-12-09|2026-12-13 / 2026-12-13|4fd7693fdbb0|已读会后答复，核PET锁价比例与期限、费用和分配覆盖|
|SH-600050|R6/Unicom-Q3-briefing|2026-12-11|2026-12-13 / 2026-12-13|4fd7693fdbb0|原定互动时刻已过，核实实际问答、薪酬、回款和算力投入|
|HK-09988|R6/NVIDIA-hearings|2026-12-01|2026-12-13 / 2026-12-13|4fd7693fdbb0|原实例从12/1开始，核客户审查、交付容量与替代，区别于BIS行政授权|
|SH-600036|R6/US-employment|2026-12-04|2026-12-13 / 2026-12-13|4fd7693fdbb0|12/11报告仍明列阻断，核海外净融资、信用迁徙及对冲影响|
|SZ-000333|BUYBACK_CAPITAL|2026-12-12|2026-12-13 / 2026-12-13|4fd7693fdbb0|12/7库存已扣，12/10注销完成，按12/12披露日期定位。对账股本差额及现金、分配权利，不重扣。|

## 7. 结构化输出

```yaml
MAINTENANCE_CLASSIFICATION: {"evidence_correction": true, "method_change": true, "state_refresh": true}
FRAMEWORK_UPDATE_DECISION: {"update_needed": true, "update_level": "light", "decision_reason": "跨周仅 #82 已采纳。本期正文仅观测同步。"}
KEY_VARIABLE_CHANGES:
  - {"kind": "state_refresh", "research_meaning": "M3–4 加息25bp且2027路径上修，12/7和8十年CMT两窗触发，最新五日未达。R2出口未达，实质暴露逐项交接。"}
  - {"kind": "state_refresh", "research_meaning": "M1–2 购进和出厂价差扩大至3.1个百分点，R20最新同月10月仍未达。D5深化，R21和原重建分别未达。"}
  - {"kind": "state_refresh", "research_meaning": "C1–3 银行分配、资本债与公司股本，复核派息权、分母、AI及药品节点。C0核零留底六只，未发现换轨。"}
  - {"kind": "state_refresh", "research_meaning": "L1–3 与 B-A 至 B-H 实测份额、成交、价差和共同窗收益。前瞻未量化，不改价格。"}
  - {"kind": "state_refresh", "research_meaning": "接续11项与新增31项共42项pending。配对索引仅供定位，完成0。"}
  - {"kind": "evidence_correction", "research_meaning": "撤回#81两份正文中两项美国就业归期为10月的标签。BLS 12/4披露的是11月非农−6000人及失业率4.0%。原数、事件日、方法和待复评不变。"}
  - {"kind": "method_change", "research_meaning": "12/8 已合并 #82，共享 C0 的缺字段核零。仅接续跨周已采纳变化，本周无新增规则提案。"}
UPDATE_FOCUS:
  - "接续实际采用的C0和八份正文"
  - "观测块按当前事实同步"
DO_NOT_OVERREACT_ITEMS:
  - "短窗ETF表现"
  - "加息或日历自动全市场冻结"
  - "未获权利的分配"
  - "配对即完成"
RULE_EVALUATIONS:
  - {"rule_id": "UST10Y/historical-review-open", "rule_status": "adopted", "as_of": "2026-10-25", "result": "triggered", "affected_objects": ["all"], "trigger_date": "2026-10-09"}
  - {"rule_id": "R6/S5548-named-exposure", "rule_status": "adopted", "as_of": "2026-10-25", "result": "triggered", "affected_objects": ["SZ-300308", "SZ-300502"], "trigger_date": "2026-09-24"}
  - {"rule_id": "Precheck2/Hengrui-settlement", "rule_status": "adopted", "as_of": "2026-10-25", "result": "triggered", "affected_objects": ["SH-600276", "HK-01276"], "trigger_date": "2026-09-29"}
  - {"rule_id": "Precheck2/Akeso-income-attribution", "rule_status": "adopted", "as_of": "2026-10-25", "result": "triggered", "affected_objects": ["HK-09926"], "trigger_date": "2026-10-05"}
  - {"rule_id": "UST10Y/rolling-five-gt5-in-week", "rule_status": "adopted", "as_of": "2026-11-22", "result": "triggered", "affected_objects": ["all"]}
  - {"rule_id": "R6/Akeso-ivonescimab-US-CRL", "rule_status": "adopted", "as_of": "2026-11-22", "result": "triggered", "affected_objects": ["HK-09926"]}
  - {"rule_id": "R6/Tencent-Q3-cash", "rule_status": "adopted", "as_of": "2026-11-22", "result": "triggered", "affected_objects": ["HK-00700"]}
  - {"rule_id": "R6/Alibaba-SepQ-cash", "rule_status": "adopted", "as_of": "2026-11-22", "result": "triggered", "affected_objects": ["HK-09988"]}
  - {"rule_id": "R6/Xiaomi-Q3-post-event", "rule_status": "adopted", "as_of": "2026-11-29", "result": "triggered", "affected_objects": ["HK-01810"]}
  - {"rule_id": "R6/Akeso-HARMONi3-squamous", "rule_status": "adopted", "as_of": "2026-12-06", "result": "triggered", "affected_objects": ["HK-09926"], "trigger_date": "2026-11-30"}
  - {"rule_id": "R6/Alibaba-BIS-remote-access-FAQ", "rule_status": "adopted", "as_of": "2026-12-06", "result": "triggered", "affected_objects": ["HK-09988"], "trigger_date": "2026-12-01"}
  - {"rule_id": "D5/deepening", "rule_status": "adopted", "as_of": "2026-12-13", "result": "triggered", "affected_objects": ["A"], "trigger_date": "2026-12-11"}
  - {"rule_id": "R21/repair-exit", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A"]}
  - {"rule_id": "D5/original-rebuild", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A"]}
  - {"rule_id": "UST10Y/latest-five-gt5", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A", "HK"]}
  - {"rule_id": "UST30Y/new-high", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A", "HK"]}
  - {"rule_id": "R2/FOMC-release", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A", "HK"]}
  - {"rule_id": "R2/CPI-gt4", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A", "HK"]}
  - {"rule_id": "R3/R18-earnings-offset", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"rule_id": "R20/domestic-release", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A", "HK"]}
  - {"rule_id": "R20/November-pair", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"rule_id": "R6/Dec15-NBS-prewindow", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A", "HK"]}
  - {"rule_id": "R14/new-threshold", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"rule_id": "R17/gold-dollar", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"rule_id": "R19/policy-second-link", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"rule_id": "R7/capex-and-orders", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"rule_id": "R6/S5548-new-action", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"rule_id": "R6/CMB-residual-controls", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["SH-600036"]}
  - {"rule_id": "R22", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"rule_id": "C0/route-invalidated", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A", "HK"]}
  - {"rule_id": "VALUATION/4.1A-dividend", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"rule_id": "VALUATION/4.1BCD-capital-dcf", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"rule_id": "EMPLOYMENT/October-period-labels", "rule_status": "adopted", "as_of": "2026-12-13", "result": "invalidated", "affected_objects": ["A", "HK"]}
  - {"rule_id": "R6/FOMC-SEP-outcome", "rule_status": "adopted", "as_of": "2026-12-13", "result": "triggered", "affected_objects": ["HK-00941", "HK-01810", "HK-01952", "HK-02513", "HK-06886", "SH-600900", "SH-600938", "SH-601717", "SH-601877", "SH-605499", "SH-688356", "SZ-000333", "SZ-300750"], "trigger_date": "2026-12-10"}
  - {"rule_id": "R6/CN-Nov-price-release", "rule_status": "adopted", "as_of": "2026-12-13", "result": "triggered", "affected_objects": ["HK-01810", "HK-02513", "HK-06886", "SH-600938", "SH-601877"], "trigger_date": "2026-12-09"}
  - {"rule_id": "R6/US-Nov-CPI-release", "rule_status": "adopted", "as_of": "2026-12-13", "result": "triggered", "affected_objects": ["HK-01810", "HK-02513", "SH-601877"], "trigger_date": "2026-12-10"}
  - {"rule_id": "UST10Y/rolling-five-gt5", "rule_status": "adopted", "as_of": "2026-12-13", "result": "triggered", "affected_objects": ["HK-01810", "HK-02513"], "trigger_date": "2026-12-07"}
  - {"rule_id": "UST10Y/rolling-five-gt5", "rule_status": "adopted", "as_of": "2026-12-13", "result": "triggered", "affected_objects": ["HK-01810", "HK-02513"], "trigger_date": "2026-12-08"}
  - {"rule_id": "R6/SCP001-maturity", "rule_status": "adopted", "as_of": "2026-12-13", "result": "triggered", "affected_objects": ["SH-600900"], "trigger_date": "2026-12-07"}
  - {"rule_id": "R6/Dongpeng-Q3-briefing", "rule_status": "adopted", "as_of": "2026-12-13", "result": "triggered", "affected_objects": ["SH-605499"], "trigger_date": "2026-12-09"}
  - {"rule_id": "R6/Unicom-Q3-briefing", "rule_status": "adopted", "as_of": "2026-12-13", "result": "triggered", "affected_objects": ["SH-600050"], "trigger_date": "2026-12-11"}
  - {"rule_id": "R6/NVIDIA-hearings", "rule_status": "adopted", "as_of": "2026-12-13", "result": "triggered", "affected_objects": ["HK-09988"], "trigger_date": "2026-12-01"}
  - {"rule_id": "R6/US-employment", "rule_status": "adopted", "as_of": "2026-12-13", "result": "triggered", "affected_objects": ["SH-600036"], "trigger_date": "2026-12-04"}
  - {"rule_id": "BUYBACK_CAPITAL", "rule_status": "adopted", "as_of": "2026-12-13", "result": "triggered", "affected_objects": ["SZ-000333"], "trigger_date": "2026-12-12"}
PENDING_COMPANY_REVIEWS:
  - {"company": "SZ-300308", "trigger_id": "R6/S5548-named-exposure", "trigger_date": "2026-09-24", "status": "pending"}
  - {"company": "SZ-300502", "trigger_id": "R6/S5548-named-exposure", "trigger_date": "2026-09-24", "status": "pending"}
  - {"company": "SH-600276", "trigger_id": "Precheck2/Hengrui-settlement", "trigger_date": "2026-09-29", "status": "pending"}
  - {"company": "HK-01276", "trigger_id": "Precheck2/Hengrui-settlement", "trigger_date": "2026-09-29", "status": "pending"}
  - {"company": "HK-09926", "trigger_id": "Precheck2/Akeso-income-attribution", "trigger_date": "2026-10-05", "status": "pending"}
  - {"company": "HK-09926", "trigger_id": "R6/Akeso-ivonescimab-US-CRL", "trigger_date": "2026-11-16", "status": "pending"}
  - {"company": "HK-00700", "trigger_id": "R6/Tencent-Q3-cash", "trigger_date": "2026-11-18", "status": "pending"}
  - {"company": "HK-09988", "trigger_id": "R6/Alibaba-SepQ-cash", "trigger_date": "2026-11-19", "status": "pending"}
  - {"company": "HK-01810", "trigger_id": "R6/Xiaomi-Q3-post-event", "trigger_date": "2026-11-24", "status": "pending"}
  - {"company": "HK-09926", "trigger_id": "R6/Akeso-HARMONi3-squamous", "trigger_date": "2026-11-30", "status": "pending"}
  - {"company": "HK-09988", "trigger_id": "R6/Alibaba-BIS-remote-access-FAQ", "trigger_date": "2026-12-01", "status": "pending"}
  - {"company": "HK-00941", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "HK-01810", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "HK-01952", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "HK-02513", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "HK-06886", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "SH-600900", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "SH-600938", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "SH-601717", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "SH-601877", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "SH-605499", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "SH-688356", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "SZ-000333", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "SZ-300750", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "HK-01810", "trigger_id": "R6/CN-Nov-price-release", "trigger_date": "2026-12-09", "status": "pending"}
  - {"company": "HK-02513", "trigger_id": "R6/CN-Nov-price-release", "trigger_date": "2026-12-09", "status": "pending"}
  - {"company": "HK-06886", "trigger_id": "R6/CN-Nov-price-release", "trigger_date": "2026-12-09", "status": "pending"}
  - {"company": "SH-600938", "trigger_id": "R6/CN-Nov-price-release", "trigger_date": "2026-12-09", "status": "pending"}
  - {"company": "SH-601877", "trigger_id": "R6/CN-Nov-price-release", "trigger_date": "2026-12-09", "status": "pending"}
  - {"company": "HK-01810", "trigger_id": "R6/US-Nov-CPI-release", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "HK-02513", "trigger_id": "R6/US-Nov-CPI-release", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "SH-601877", "trigger_id": "R6/US-Nov-CPI-release", "trigger_date": "2026-12-10", "status": "pending"}
  - {"company": "HK-01810", "trigger_id": "UST10Y/rolling-five-gt5", "trigger_date": "2026-12-07", "status": "pending"}
  - {"company": "HK-02513", "trigger_id": "UST10Y/rolling-five-gt5", "trigger_date": "2026-12-07", "status": "pending"}
  - {"company": "HK-01810", "trigger_id": "UST10Y/rolling-five-gt5", "trigger_date": "2026-12-08", "status": "pending"}
  - {"company": "HK-02513", "trigger_id": "UST10Y/rolling-five-gt5", "trigger_date": "2026-12-08", "status": "pending"}
  - {"company": "SH-600900", "trigger_id": "R6/SCP001-maturity", "trigger_date": "2026-12-07", "status": "pending"}
  - {"company": "SH-605499", "trigger_id": "R6/Dongpeng-Q3-briefing", "trigger_date": "2026-12-09", "status": "pending"}
  - {"company": "SH-600050", "trigger_id": "R6/Unicom-Q3-briefing", "trigger_date": "2026-12-11", "status": "pending"}
  - {"company": "HK-09988", "trigger_id": "R6/NVIDIA-hearings", "trigger_date": "2026-12-01", "status": "pending"}
  - {"company": "SH-600036", "trigger_id": "R6/US-employment", "trigger_date": "2026-12-04", "status": "pending"}
  - {"company": "SZ-000333", "trigger_id": "BUYBACK_CAPITAL", "trigger_date": "2026-12-12", "status": "pending"}
COMPLETION_EVIDENCE: []
WITHDRAWN_SOURCES:
  - {"path": "research/investment/weekly/2026-10-11/investment-2026-10-11-change-decision.md", "sha256": "06b59f529cf18cbfe55c08dffe10ca99ecb8c75ed5fbba6678e43fe681b2187a"}
  - {"path": "research/investment/weekly/2026-11-01/investment-2026-11-01-handoff.json", "sha256": "fda43aaf255b7923a81eac8be8f70579b8011b09ab0c9c091de07d283b7fe08b"}
  - {"path": "research/investment/weekly/2026-11-06/investment-2026-11-06-handoff-r2.json", "sha256": "55cb5e344a07d90e3582a607e1e1d204570f1760e46ea3b7fcbae54b2cb489b4"}
  - {"path": "research/investment/weekly/2026-11-06/investment-2026-11-06-handoff-r3.json", "sha256": "1bcfb1598deadff205fbf0ba42b6b0c494339690b9d89a0e3b33ddc4ddc01d6c"}
  - {"path": "research/investment/weekly/2026-12-13/evidence/withdrawn/us_nonfarm_payroll_change-old-period.json", "sha256": "fb194d79e249eb3c7b6148585ac00eeb3dee40a449cf9e314a454406522a549e", "as_of": "2026-12-06", "scope": "仅撤回 #81 合入后两份观测中 us_nonfarm_payroll_change 的 October period 标签，目标是两个相同的原对象字节片段。不得用作10月证据。", "origin_commit": "c3da5b5fdcbe3d579fdffebaaac8061c7296498a", "observation_id": "us_nonfarm_payroll_change"}
  - {"path": "research/investment/weekly/2026-12-13/evidence/withdrawn/us_unemployment_rate-old-period.json", "sha256": "496a04be1e2eac0589c2f37dc8d30f1e7601c18e1cb4b4338c38f2edef0cd034", "as_of": "2026-12-06", "scope": "仅撤回 #81 合入后两份观测中 us_unemployment_rate 的 October period 标签，目标是两个相同的原对象字节片段。不得用作10月证据。", "origin_commit": "c3da5b5fdcbe3d579fdffebaaac8061c7296498a", "observation_id": "us_unemployment_rate"}

```
