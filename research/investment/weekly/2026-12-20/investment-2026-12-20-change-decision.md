# 元框架变化检测结果

## 0. 上期观察与待办复核

[上期研究 §8](../2026-12-13/investment-2026-12-13-market-research.md)和[变化报告 r3](../2026-12-13/investment-2026-12-13-change-decision-r3.md)连同本期研究 §3、4、8 逐项核对。下列均按已采纳条款。历史提案另列 §5。来源编号同[本期报告](investment-2026-12-20-market-research.md)。

|上期问题与窗口|到期事实与反证|结论|
|---|---|---|
|算力合同和回款|B1 美光超上沿 6.13 亿美元，B2 无逐合同许可，C2 送样不等于量产|阿里旧两案不合并，智谱听证另列。R7 未知。|
|临床及现金|C3 美国 IND 和国内试验许可各有边界，未证结算。腾讯只排董事会|恒瑞两市场、康方三案续查，云顶另立，红利无统一提价。|
|紧缩及承接条件|12/15 社零、贷款同月可核，R20 两项均假。最新十年窗未达，科创与成交持续弱|D1、D5、D8 保留。长端历史两窗仍分开，R21 及原重建分别未达。|
|上次明确的错误|云顶美元并购借款、中芯股本单位与情景、小米税前分母、招行资本层级仍禁用|原四处纠错继续。新查出安踏 R6 回看方向，属独立执行错误。|

## 1. 基本信息

上海时间 2026-12-20 02:00，行情 12/18。主线 a2817fdb3397d7b27ac8db3be061a67c346f0685。#45 入口、#61 [R22 生产接续](../../maintenance/2026-11-06/investment-2026-11-06-etf-relative-production-codex.md)、#85 观测、#88 共享 v11 和 #89 跨区核验均已合并。29bb727 登记方法，实际采用的两正文与 3873e33 及 12/19 r2 字节相同。部署核对通过。

|来源|文件 SHA256|方法指纹|
|---|---|---|
|[canonical](evidence/investment-2026-12-20-handoff-methods/investment_framework.md)|8168bce3bed8f3f1e5fe7149b822ab088823953b7f060a8a246a57fc9e10b864|dad3574096309620bf525320e9b0dc07e99a81601f09d85a8c7196c5fd792b4c|
|[compact](evidence/investment-2026-12-20-handoff-methods/investment_framework_compact.md)|6f452e70ce93e710f9850646e5143499126a889f7be77f4d508538106bfdff5e|f1f2f388e199a6a70ae7e1e4a8e13e7b6bd97ee5eba18a5f772f12620356340d|
|[market_research](../2026-12-13/investment-2026-12-13-market-research.md)|4f9871436d0ebc769e139e68edc14c0173cc1705a2ee2e53e99efc5992317d6c|历史|
|[change_decision](../2026-12-13/investment-2026-12-13-change-decision-r3.md)|80bd436c98aa0b4db29a9c7ee3178d3331f943de36c6fbda7041ddf7be07f8d8|历史|
|[adaption](../2026-12-19/investment-2026-12-19-adaption-report.md)|e69a19f322225660f7e4337b7d4fd6c9b2938aa513a6744e18754b86f261eb20|历史|
|[本期元研究](investment-2026-12-20-market-research.md)|26a8461ca7c5317c74974dd3ba8ac1c3601cd63c6f37972a61d8b6ae86d223e5|当前|

本机匹配的 12/19 r2 为 a4184a8e6f73f701eb004143ba4702ec52b70f4ddf1548f262937a4c81a04e5e。[归档索引](../2026-12-19/evidence/investment-2026-12-19-archive.json)与 12/13 两个本机修订匹配。主线单看 45 项，剔除仅主档可验的腾讯 11/18、阿里 11/19、小米 11/24 季度问题后为 42 项。反向差集为空。缺档时选择必须返回 archive_required，不能用这三个本机结论推断外部完成。上期市场、变化、方法采用分别取表内的来源。

## 2. 总结论

**刷新状态并纠正一项证据。本周无新增方法变化，update_needed=false。** 独立采用状态及纠错，观测同步待人工审核。沿用 stock-strategy-split-v5-common-v11-dcf-v4-ai-v1-pipeline-v1。上一期市场报告的旧身份只供历史比较。三市 12/11 两融迟到补值与美国 10 月 PPI 新版属于状态更新，未撤回当时可见信息。

## 3. 新旧七变量比较表

12/13 02:00 对 12/20 02:00。完整值见 §7。

|变量|上期|本期与程度|研究含义|
|---|---|---|---|
|主矛盾|政策与购销差|供给与现金 · 重要|重心转到终端收现，核单位金额及合同。|
|回报来源|政策和海外|海外与兑现 · 重要|B1 强于公司原指引，政策仍需第二环。|
|关键约束|利率、内需、承接|融资及重定价、成本、承接 · 轻微|M1–7 约束延续，复评从会前日历转会后传导。|
|优先机制|正反馈中、修复中|正反馈高、修复低 · 重要|正反馈优先，修复降序，D4 不变。|
|脆弱叙事|政策即利润|海外即本地 · 重要|从普遍修复转到海外到本地的传导断点。|
|避免的错误|重复计价|错用时点或重复计价 · 轻微|继续防重复计价，R6另纠方向。|
|优先核验|许可、临床、修复|到期传导和权利 · 轻微|更新到期问题，不重置存量计划。|

## 4. 重要变化项

|旧值 → 新值|方向、类别、重要性|经济含义及下游处理|下一验证|
|---|---|---|---|
|10月社零 0.4%、少增约3200亿 → 11月 0.5%、少增约1700亿|改善有限，state_refresh，重要|M1–3 无对冲内需仍从严。平安信用、保利结转、宁德排产受影响|同一最新月双条件合取，核分城市抵押与实际收现。|
|十年末 4.88% → 4.98%，ECB、日银收紧|资本成本升，state_refresh，重要|M4–7 保留无降息压测，人民币合同不平移。中创授信不等同已借|利率重定价日、套保、提款、资本上划。|
|科创50 1347.97 → 1343.90，末三日成交全低于 1.6 万亿|承接偏弱，state_refresh，重要|I2–3 回退深化，不扩大到独立计划|完整滚动三日、逐股原计划，单一过线不解冻。|
|510300 折算 74.90 → 151.14 亿，信息相对医卫由弱转强|资金与轮动，state_refresh，轻微|R22 先查容量，成分调整与净值费用已在对应序列内，不能由短期相对收益改两价|同业匹配、压力深度、总回报及前瞻成本。|
|产品进度未明 → 送样，临床申请 → IND 放行，融资计划 → 明确发行日|节点推进，state_refresh，重要|C2–4 查量价、分期资金和普通股权利。未计量产、疗效和融资到账|合同验收、试验入组、实际募集与转股。|
|安踏 12/18 Grok 第44行回看 → 事前向未来核验|evidence_correction，重要|16:10 的原截止须查至 20 日 16:10，不是从 16 日起回看。仅撤回该项证明力，PUMA 及 D5/R14 不变|[定位与更正](evidence/investment-2026-12-20-window-audit.json)。按原时点公布的日程复查，尚未证实漏掉具体事件。|

**同输入对照。** [端别、原控行号、反解及分流](evidence/feedback.json)按同批次、同证券、同包和冻结文件分组。行情取当批锚，核验时点按各端实际交付，不混入后来的披露。09:30、10:00 和 21:30 为三次独立发布。原来未入窗、后来入窗是状态变化。首笔、追加和持有分开，首笔资格差 4 组、追加 2 组，9 组涉及至少一类差异。

|估值日与公司|本端差异及复核结论|
|---|---|
|12/14 平安|Codex 04:33 在三次披露前 L289–291 全有冻结。DSH 的盈利、信用和温度限制与 Grok 的会后判断不能互相替代。复核原计划与按揭资产交叉，Grok 的 FOMC 解除不覆盖国内披露和美国 PPI。|
|12/14 保利|三端均限制新增。Codex 持有须复核盈利，另两端正常。按项目回款和减值核持有，DSH 合并日程不得吞掉 Codex 两份独立控制。|
|12/16 中创|Codex L203–204、211–212 追加与持有另有业绩限制，Grok 仍列 SEP，持有正常。补欧元提款，12/17 后可转债按实收和分母重算。|
|12/18 安踏|DSH 首笔有资格、追加未知、持有正常。另两端均限新增并要求持有复核。核成熟品牌零售、PUMA 减值与折扣交叉，未证明重计。Grok 按 12/17 收盘 78.45 港元、原汇率和股本、零权益调整、FY27 经常性归母人民币 159.6152 亿元和 12 倍反推约 156.5675 亿元，所需为基准 0.9809 倍，隐含 PE 11.7709 倍。两者可闭合，和 L44 方向错误分开。|
|12/18 携程|Codex 依赖 D5、治理与现金待核。DSH、Grok 首笔有资格且持有正常，三端追加受限。旧追加取消与国际利润计划分开查。|
|12/18 阿里|新增均受限。Grok 持有正常，另两端待复核。核存量和新增远程服务、Apex 实体与现金回收，不把问询视为禁运。|
|12/19 恒瑞 A|Grok 持有正常，另两端有旧控制。交割、集采地区和现金需分查，不能用 H 股同一公告重复计款。|
|12/19 金山办公|Codex 和 DSH 限新增，Grok 有资格但报价条件仍独立。Codex 有原低位计划和现金增长持有复核，另两端持有正常。回查订阅、付费及现金。Codex L180 期间分配与剩余价值分列，越 T1 应复评，不自动退出。|
|12/19 道通科技|首笔 Codex、Grok 受限，DSH 未知，均无资格。追加和持有仍有约束，按 HD2 核母公司余额、客户融资和海外事件。|

其余五组宁德、长电、紫金、比亚迪 A、智谱没有这三列的状态差异，仍查约束范围。仅程序反解通过不证明同端持有界限成立。无新增评分，不比较预测胜率。新方法要求检验资本成本、折扣残余、较低价、同一经营量、相邻格及单变 S 的方向，旧合同不追补。

**名单交接。** C7 更新 688041（12/15 深算四号），移出 02158（12/20 池外）。保留 02513、688825、002475、688981、002371、000988，相关激励、回购、股权、审计或担保未改变核心产品依据。688256、688099、688018 无新增足够原件，保留原披露。逐证券原始日期、链接、产品与核验问题见[完整新版本](../../tracking/ai-business/investment-2026-12-20-ai-watchlist.json)，生效前仍用原版。C0 两例核零不换轨。

## 5. 方法变化审议

基准为 12/19 已采用 v11。#88 已有正式采纳记录，故本周不重复记成新提案。固定同一组事实，安踏事前方向按现行 R6 即可纠正，平安和保利按原控制分别补证，缺证不产生新阈值。对临床与融资仍沿用原管线模板及 §4.1C。下次在同期限、同分配的条件下核对 T1 反证，现金路径联动时再分解。

12/13 r3 的混合供应商 R8 修改不在本次 main 正文，保留为历史待审事项。仍需固定相同客户、订单和承接用途比较，不凭版本号让其生效。共享 R6 的事件身份议题涉及红利，仍待单独授权专项复评。本次不改任何方法、阈值、控制或评分。只提请同步原位观测。

## 6. 不应过度反应、待复评、撤回与兼容

本期按公司、规则和触发日期保留 42 项，新增 16 项，合计 58 项、25 只证券。旧记录补查时保留其原截止。本期证据另记 12/20。无新增 completed 或 cancelled。旧 42 项中 5 项无合格配对，24 项需补有日期的复核，1 项须审方法，12 项须审实质回答。后者均无同时匹配当前双指纹的覆盖候选。智谱 L86–90、长电 L85–96 等有实质答复，逐股窗口结论仍按原合同看，不拿单端答案当当前方法完成凭证。原 93 份可验交付和 9 个缺口仅为候选盘点。对账时旧报告表头未被脚本逐行识别，按原键、行号和原文补查。

原截止、候选日期、旧双指纹及实际覆盖见[逐项核验](evidence/reconciliation.json)。原验收指纹精确取已合并的 342db21 八份公开正文。中芯、小米和招行三项纠错的原公司冻结字节仅存档案，保存摘要，公开方法参照为相同双方法指纹的 12/13 首版方法，不移用其状态。与本次 v11 不同的原基线仍要核兼容。保留[12/19 索引](../2026-12-19/evidence/investment-2026-12-19-archive.json)四条局部禁用，新增安踏回看禁用。承接六项旧撤回及一项安踏摘句，均不作正向证据。接替 12/19 首版和 r2，不改写原记录。不改七天冷却，不发起批次，不交易。

|证券|原规则 ID|触发日|首次识别|证据截止|实际回答、未决问题与下一条件|
|---|---|---|---|---|---|
|SZ-300308|R6/S5548-named-exposure|2026-09-24|2026-10-18|2026-10-25|12/15 公司否认管理层传闻，不回答法案范围或订单。未找到本证券可核验的正式研究配对，无法判断美国提案对具名客户的适用性。核立法记录、客户范围、订单交付与可替代供货，再核可归属收入。|
|SZ-300502|R6/S5548-named-exposure|2026-09-24|2026-10-18|2026-10-25|相对信息行业上涨不能证实客户豁免。本证券缺独立配对，不能由同业报告代替具名客户和产品的核实。核立法进度、客户合同、出货和订单替代，按该证券重估暴露。|
|SH-600276|Precheck2/Hengrui-settlement|2026-09-29|2026-10-18|2026-10-25|12/19 Codex §4【复评#3】仍未取得 HRS-1596 交割、实收与收入确认，RSS0343、SHR-4461 另案。|
|HK-01276|Precheck2/Hengrui-settlement|2026-09-29|2026-10-18|2026-10-25|12/16、17 海外监管公告仅涉及临床许可，补同一合同 H 股正式核验及方法兼容。|
|HK-09926|Precheck2/Akeso-income-attribution|2026-10-05|2026-10-18|2026-10-25|本周中英目录无新增命中，查实际收款主体。原交接区分 Summit 收款和康方自身权益，本地缺本证券具名正式配对。核实际收款主体、协议分成、里程碑条件和康方入账。|
|HK-09926|R6/Akeso-ivonescimab-US-CRL|2026-11-16|2026-11-22|2026-11-22|补 FDA 原件和同一适应症后续。未检出公司配对覆盖美国限定适应症监管回复，不能由其他适应症结果代替。核新试验要求、注册时点、合作权益及现金流影响。|
|HK-09926|R6/Akeso-HARMONi3-squamous|2026-11-30|2026-12-06|2026-12-06|鳞癌 PFS 不能代替 OS、注册或获批。没有具名公司配对核实肺鳞癌试验。原记录所述 PFS 积极不能替代 OS、安全性和注册判断。检查 OS 更新、安全性、注册路径与商业化权益，独立于此前美国回复。|
|HK-09988|R6/Alibaba-BIS-remote-access-FAQ|2026-12-01|2026-12-06|2026-12-06|12/18 Codex L72 区分存量服务与新交付。按服务主体、客户、许可期限和实际可交付容量复核，旧报告仍未闭合。|
|HK-00941|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13|2026-12-13|已核原报告的事件前限制。会议声明和经济预测需与本证券的“港元必要回报、人民币派息换汇与现金覆盖”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。取得会议声明、SEP、发布会和港元利率/汇率的实际变化，核必要回报、相对分配及无降息现金支撑，逐股完成事后复评。按冻结原条款核未加息且官方证据支持紧缩路径回撤的解除路径，残余另留。|
|HK-01810|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13|2026-12-13|已核原报告的事件前限制。会议声明和经济预测需与本证券的“港元折现、美元融资及远期研发回收”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。读取正式声明、SEP与发布会，核路径、长端利率和无降息/加息情景下的倍数与回收期，依R2/R3/R18保留盈利对冲例外，完成小米影响判断。|
|HK-01952|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13|2026-12-13|已核原报告的事件前限制。会议声明和经济预测需与本证券的“并购贷款重定价、偿付和药品现金流久期”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。先核美联储正式利率决议及SEP/点阵图，再据正式路径重算融资成本、现金生存性、估值和持有回报，并完成公司事件后复评。 查美元并购借款余额、重定价及净对冲，撤回人民币单币种断言。|
|HK-02513|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13|2026-12-13|12/17 Codex L86 已拆时点与融资，本端解除事件等待，R3及资金约束独立。待核新债、转股与现金及方法兼容。|
|HK-06886|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13|2026-12-13|已核原报告的事件前限制。会议声明和经济预测需与本证券的“境外票据滚续及跨境资产重定价”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。核实际利率、SEP、发布会和市场曲线，并结合境外滚续及金融资产重估完成公司复评。|
|SH-600900|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13|2026-12-13|12/16 Codex L85–96 已测境内浮息、美元融资和久期。重定价、套保后成本和实际偿付仍需分查，核跨方法验收。|
|SH-600938|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13|2026-12-13|已核原报告的事件前限制。会议声明和经济预测需与本证券的“美元油价、上游现金和股息必要回报”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。读取实际声明、SEP及发布会，按§4两种路径完成公司与现金复评，再核其余独立约束。|
|SH-601717|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13|2026-12-13|12/16 Codex L74–80、203 仍要求路径回撤及欧元融资传导。ECB 另列。|
|SH-601877|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13|2026-12-13|已核原报告的事件前限制。会议声明和经济预测需与本证券的“项目融资、租赁滚续及授信到期”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。取得正式决定和路径，对照前次并核公司借款币种、重定价与资金覆盖，完成该事件影响及压力复评。|
|SH-605499|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13|2026-12-13|已核原报告的事件前限制。会议声明和经济预测需与本证券的“长久期股利折现及必要回报”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。取得正式声明、SEP与发布会，核政策路径、国债和人民币股权必要回报的具体传导，更新股利折现敏感性并完成逐股复评。市场预期不能替代实际结果。|
|SH-688356|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13|2026-12-13|已核原报告的事件前限制。会议声明和经济预测需与本证券的“长期经营现金流折现与汇率”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。在本次货币政策窗口落地后读Fed正式决议、发布会与SEP，按无降息或更紧及路径回撤两种情景核本股现金流、折现率和可达性，完成实际影响复评；若证伪按原规则收紧。通过仅解除本事件。 区分闭门讨论与决议，核文字限制与记录差异。|
|SZ-000333|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13|2026-12-13|已核原报告的事件前限制。会议声明和经济预测需与本证券的“境外收入、汇兑、可转债再融资”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。货币政策声明、SEP及发布会实际落地，复核美元/利率、对冲净敞口及融资成本对本股两价、持有与cap影响，形成公司层事后判断。仅过窗不可解除。 核独立事件时点及海外传导，不合并温度和 R4。|
|SZ-300750|R6/FOMC-SEP-outcome|2026-12-10|2026-12-13|2026-12-13|12/15 Codex L83–92 已核决议及境外项目，另查本端对冲、海外现金和控制验收。社零发布另列。|
|HK-01810|R6/CN-Nov-price-release|2026-12-09|2026-12-13|2026-12-13|已核原报告的事件前限制。国内物价披露需与本证券的“耐用品售价、库存与零部件成本”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。读取11月出厂、购进及材料分项与消费品终端价格，核剪刀差、产品结构、付款/库存对小米的传导，更新毛利、现金或说明既有情景已覆盖，再解除本事件。|
|HK-02513|R6/CN-Nov-price-release|2026-12-09|2026-12-13|2026-12-13|12/17 Codex L87 未得供应商结算及客户预算，核合同净价与回款。|
|HK-06886|R6/CN-Nov-price-release|2026-12-09|2026-12-13|2026-12-13|已核原报告的事件前限制。国内物价披露需与本证券的“信用对手、金融投资与资金成本”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。取得当期CPI、出厂/购进价格，按公司投资组合、信用与融资路径完成事后复评。|
|SH-600938|R6/CN-Nov-price-release|2026-12-09|2026-12-13|2026-12-13|已核原报告的事件前限制。国内物价披露需与本证券的“油价与购进成本的分子、分母传递”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。核实际购进与出厂价差以及气量价和实际成本传导，按两种情景完成逐股事后复评。|
|SH-601877|R6/CN-Nov-price-release|2026-12-09|2026-12-13|2026-12-13|已核原报告的事件前限制。国内物价披露需与本证券的“材料采购、售价结算和收付时点”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。查国家统计局出厂/购进同月读数及公司采购、售价与收付时点，完成对归母率与现金缺口的本次复评。|
|HK-01810|R6/US-Nov-CPI-release|2026-12-10|2026-12-13|2026-12-13|已核原报告的事件前限制。美国通胀披露需与本证券的“利率压缩与盈利对冲”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。读取BLS实际总体、核心同比环比及持续性，核同期利率、港股估值与小米盈利对冲，完成与FOMC独立的本事件裁决。|
|HK-02513|R6/US-Nov-CPI-release|2026-12-10|2026-12-13|2026-12-13|12/17 Codex L88 已处理 CPI 后融资和久期。该端窗口解除与全包验收分开，补续债、现金及方法核验。|
|SH-601877|R6/US-Nov-CPI-release|2026-12-10|2026-12-13|2026-12-13|已核原报告的事件前限制。美国通胀披露需与本证券的“项目融资与无降息倍数压力”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。核本期实际总CPI与核心读数，结合FOMC结果检验股票估值对降息依赖和公司融资影响；独立FOMC限制另核。|
|HK-01810|UST10Y/rolling-five-gt5|2026-12-07|2026-12-13|2026-12-13|小米原报告逐日列出截至 12/7 的五日窗口，十年债读数进入再紧缩判断，未覆盖交接所需的全部后续证据。保留本窗原文定位，补核再投资回报、无降息和进一步紧缩下的资本化倍数。|
|HK-02513|UST10Y/rolling-five-gt5|2026-12-07|2026-12-13|2026-12-13|12/17 Codex L89 已按12/1–7五个美债交易日复算并作融资压力测试，补定向验收。|
|HK-01810|UST10Y/rolling-five-gt5|2026-12-08|2026-12-13|2026-12-13|小米原报告列举的是截至 12/7 的五个交易日。原报告使用 12/9 日期不足以证明核完 12/8 新窗口。独立核截至 12/8 的五日序列与小米对应现金回收和资本化假设。|
|HK-02513|UST10Y/rolling-five-gt5|2026-12-08|2026-12-13|2026-12-13|12/17 Codex L90 单验12/2–8窗口，不与12/7合并，补融资和跨方法验收。|
|SH-600900|R6/SCP001-maturity|2026-12-07|2026-12-13|2026-12-13|12/16 Codex L81 仍缺 012681737 实付或注销凭据。核本息25.1356亿元与期后滚续。|
|SH-605499|R6/Dongpeng-Q3-briefing|2026-12-09|2026-12-13|2026-12-13|东鹏原报告在说明会之前，原交接虽提及会后回复，未见达到截止日的逐股复核凭证。用会后问答核 PET 锁价比例和期限、费用、应收及分配覆盖。|
|SH-600050|R6/Unicom-Q3-briefing|2026-12-11|2026-12-13|2026-12-13|联通原报告处于说明会前窗口，同日估值未回答会后实际问答问题。查实际召开及披露记录，核人员费用、应收回款和算力资本投入。|
|HK-09988|R6/NVIDIA-hearings|2026-12-01|2026-12-13|2026-12-13|12/18 Codex L76 已查参院后续。12/17 书面证词不证明交付、替代容量或定金损失，按公司逐合同核。|
|SH-600036|R6/US-employment|2026-12-04|2026-12-13|2026-12-13|招行原报告已核就业披露和政策方向，海外净融资、信用与套保影响仍缺公司证据。以实际曲线和外币敞口核损益、其他综合收益与资本影响，缺实数时查有依据的上界。|
|SZ-000333|BUYBACK_CAPITAL|2026-12-12|2026-12-13|2026-12-13|美的原报告在注销披露前已扣库存，BUYBACK_CAPITAL 见监控文字，未识别同名约束。按注销登记、月报和现金核股本差额、转换、激励及分配权利，避免库存和注销重复扣减。|
|SH-688981|evidence_correction/DCF-AI|2026-12-12|2026-12-13|2026-12-13|12/14 港股新增26,820股，复评原股份单位和资本公积，不重复扣摊薄。复核股份、资本公积及分年增速，查分用途合同与回款后检验原计划。|
|HK-01810|evidence_correction/PE-tax|2026-12-09|2026-12-13|2026-12-13|用税后利润回代 24.96 港元，核终端经营兑现与持有路径。|
|SH-600036|evidence_correction/CET1|2026-12-11|2026-12-13|2026-12-13|按三季报资本层级与原退出预案区分监管和内部安全线。|
|SH-600048|R6_NBS_HOUSE_PRICES_20261215|2026-12-15|2026-12-20|2026-12-20|M2 保利 Codex L102/216。广州新房与二手分化，查项目售价、库存和减值，首笔与追加复核。|
|SH-600048|R6_NBS_DEV_SALES_20261215|2026-12-15|2026-12-20|2026-12-20|M1 保利 Codex L217。查签约、回款、到位资金与结转毛利，D5独立。|
|SH-600048|R6_NBS_20261215|2026-12-15|2026-12-20|2026-12-20|M1 保利 DSH L504 另有合并口径的事前控制。按本端原计划补会后核验，和前两项同一损失只计一次。|
|SH-601318|R6_NBS_HOUSING_20261215|2026-12-15|2026-12-20|2026-12-20|平安 Codex L289。M2 抵押品城市分布、迁徙和回收，核地产投资交叉。原首笔和追加分别核。|
|SH-601318|R6_NBS_ACTIVITY_20261215|2026-12-15|2026-12-20|2026-12-20|平安 Codex L290。M1/M3 开发贷、消费贷与寿险新单，核上划及普通分配。原首笔和追加分别核。|
|SH-601318|R6_USPPI_20261215|2026-12-15|2026-12-20|2026-12-20|平安 Codex L291。M4 PPI总项回落，核心仍上行。核美元回售和实际再融资额、重定价及套保。原首笔和追加分别核。|
|SZ-300750|R6_CN_RETAIL_20261215|2026-12-15|2026-12-20|2026-12-20|M1 宁德 Codex L92。国内 OEM 排产与出口分开核，查电池单价、收现及关联交易，D5 仍独立。|
|SH-601717|R6_ECB_20261217|2026-12-17|2026-12-20|2026-12-20|M5 中创 Codex L80/204。区分欧元授信与实借，核重定价、套保、子公司可上划现金。|
|HK-02513|R6_US_EXPORT_HEARING_20261217|2026-12-17|2026-12-20|2026-12-20|B2 智谱 Codex L104/225。核列名实体、租用算力可用性及采购单价，凭许可与合同重审首笔、追加。|
|SH-601717|R6/convertible-subscription|2026-12-19|2026-12-20|2026-12-20|C4 中创 12/19 发行提示，12/21 09:30 开始网上申购。查实际缴款、净募资、用途、潜在稀释及分配覆盖，完成前分开核融资与转股。|
|HK-02513|capital/award-20261218|2026-12-18|2026-12-20|2026-12-20|C2 智谱在报告后授予 840,964 股相关奖励。核接受、归属、新发或库存来源及股份支付是否已吸收。|
|HK-01952|pipeline/EVM16C101-US-IND|2026-12-18|2026-12-20|2026-12-20|C3 云顶 EVM16 美国术后辅助 IND 获准。先核管线对全公司重要性、地区权益、一期入组和资金，不能替代原 FOMC 复评。|
|HK-02020|evidence_correction/R6-forward|2026-12-18|2026-12-20|2026-12-20|C5 安踏 Grok L44。撤回历史回看证明未来48小时已查的依据，按原截止重新检查，不预判有漏项，其他限制保留。|
|SH-600900|R6/LPR-Dec21-prewindow|2026-12-20|2026-12-20|2026-12-20|M7 12/20 02:00 已入预定发布前31小时。长电半年报人民币为主的浮息借款，逐笔核挂钩、重定价和滚续，集团净敏感性不再加税前毛额。先核实质暴露及预案，公告后核实际读数，不作持仓指令。|
|SH-601318|R6/LPR-Dec21-prewindow|2026-12-20|2026-12-20|2026-12-20|M7 12/20 02:00 已入预定发布前31小时。平安银行按揭与开发贷利差、寿险再投资和可分配资本。分开资产负债重定价。先核实质暴露及预案，公告后核实际读数，不作持仓指令。|
|SH-600048|R6/LPR-Dec21-prewindow|2026-12-20|2026-12-20|2026-12-20|M7 12/20 02:00 已入预定发布前31小时。保利按揭需求及开发融资影响签约、回款。按揭变动与存量项目减值分开。先核实质暴露及预案，公告后核实际读数，不作持仓指令。|

## 7. 结构化输出

```yaml
MAINTENANCE_CLASSIFICATION:
  evidence_correction: true
  method_change: false
  state_refresh: true
FRAMEWORK_UPDATE_DECISION:
  update_needed: false
  update_level: none
  decision_reason: 现行定义足以裁决，独立采用状态与纠错。
KEY_VARIABLE_CHANGES:
- variable: MAIN_CONTRADICTION
  kind: state_refresh
  old_value: 扩内需预期与购销价差、外部融资成本共同影响普通股现金兑现
  new_value: 技术供给扩张与终端回款及融资成本分化
  importance_level: 重要
  research_meaning: 重心转到终端收现，核单位金额及合同。
- variable: DOMINANT_RETURN_DRIVERS
  kind: state_refresh
  old_value:
  - 政策重估
  - 海外映射
  new_value:
  - 海外映射
  - 盈利兑现
  importance_level: 重要
  research_meaning: B1 强于公司原指引，政策仍需第二环。
- variable: KEY_CONSTRAINTS
  kind: state_refresh
  old_value:
  - 海外资本成本与实质事件暴露
  - 内需与成本传导
  - 承接和真实成交条件
  new_value:
  - 融资及实质事件
  - 内需与单位成本
  - 承接与真实流动性
  importance_level: 轻微
  research_meaning: M1–7 约束延续，复评从会前日历转会后传导。
- variable: PRIORITY_MECHANISMS
  kind: state_refresh
  old_value:
    正反馈强化: 中
    负反馈修复: 中
    周期反转: 中
    稳态现金流: 高
    事件驱动重估: 高
    供给冲击重估: 高
  new_value:
    正反馈强化: 高
    负反馈修复: 低
    周期反转: 中
    稳态现金流: 高
    事件驱动重估: 高
    供给冲击重估: 高
  importance_level: 重要
  research_meaning: 正反馈优先，修复降序，D4 不变。
- variable: FRAGILE_NARRATIVE
  kind: state_refresh
  old_value: 政策意图足以同时推高利润与估值
  new_value: 海外存储盈利足以证明本地算力回款
  importance_level: 重要
  research_meaning: 从普遍修复转到海外到本地的传导断点。
- variable: TOP_MISTAKE_TO_AVOID
  kind: state_refresh
  old_value: 将同一证据重复计入现金、估值和风险折扣
  new_value: 用非现金节点推定股东回报并重复计价
  importance_level: 轻微
  research_meaning: 继续防重复计价，R6另纠方向。
- variable: PRECHECK_ITEMS
  kind: state_refresh
  old_value:
  - 许可及投入回收
  - 临床兑现及资本权利
  - 紧缩与滚动出口及基准核验
  new_value:
  - 滚动内需与修复条件
  - 许可和商业交付
  - 临床及普通股现金
  importance_level: 轻微
  research_meaning: 更新到期问题，不重置存量计划。
UPDATE_FOCUS:
- 两份受限观测同步，待人工审核
DO_NOT_OVERREACT_ITEMS:
- 送样和IND不记销售
- ETF身份不调价
- 阈值命中不完成复评
RULE_EVALUATIONS:
- rule_id: R6/S5548-named-exposure
  rule_status: adopted
  trigger_date: '2026-09-24'
  as_of: '2026-10-25'
  result: triggered
  affected_objects:
  - SZ-300308
  - SZ-300502
- rule_id: Precheck2/Hengrui-settlement
  rule_status: adopted
  trigger_date: '2026-09-29'
  as_of: '2026-10-25'
  result: triggered
  affected_objects:
  - SH-600276
  - HK-01276
- rule_id: Precheck2/Akeso-income-attribution
  rule_status: adopted
  trigger_date: '2026-10-05'
  as_of: '2026-10-25'
  result: triggered
  affected_objects:
  - HK-09926
- rule_id: R6/Akeso-ivonescimab-US-CRL
  rule_status: adopted
  as_of: '2026-11-22'
  result: triggered
  affected_objects:
  - HK-09926
- rule_id: R6/Akeso-HARMONi3-squamous
  rule_status: adopted
  trigger_date: '2026-11-30'
  as_of: '2026-12-06'
  result: triggered
  affected_objects:
  - HK-09926
- rule_id: R6/Alibaba-BIS-remote-access-FAQ
  rule_status: adopted
  trigger_date: '2026-12-01'
  as_of: '2026-12-06'
  result: triggered
  affected_objects:
  - HK-09988
- rule_id: R6/FOMC-SEP-outcome
  rule_status: adopted
  trigger_date: '2026-12-10'
  as_of: '2026-12-13'
  result: triggered
  affected_objects:
  - HK-00941
  - HK-01810
  - HK-01952
  - HK-02513
  - HK-06886
  - SH-600900
  - SH-600938
  - SH-601717
  - SH-601877
  - SH-605499
  - SH-688356
  - SZ-000333
  - SZ-300750
- rule_id: R6/CN-Nov-price-release
  rule_status: adopted
  trigger_date: '2026-12-09'
  as_of: '2026-12-13'
  result: triggered
  affected_objects:
  - HK-01810
  - HK-02513
  - HK-06886
  - SH-600938
  - SH-601877
- rule_id: R6/US-Nov-CPI-release
  rule_status: adopted
  trigger_date: '2026-12-10'
  as_of: '2026-12-13'
  result: triggered
  affected_objects:
  - HK-01810
  - HK-02513
  - SH-601877
- rule_id: UST10Y/rolling-five-gt5
  rule_status: adopted
  trigger_date: '2026-12-07'
  as_of: '2026-12-13'
  result: triggered
  affected_objects:
  - HK-01810
  - HK-02513
- rule_id: UST10Y/rolling-five-gt5
  rule_status: adopted
  trigger_date: '2026-12-08'
  as_of: '2026-12-13'
  result: triggered
  affected_objects:
  - HK-01810
  - HK-02513
- rule_id: R6/SCP001-maturity
  rule_status: adopted
  trigger_date: '2026-12-07'
  as_of: '2026-12-13'
  result: triggered
  affected_objects:
  - SH-600900
- rule_id: R6/Dongpeng-Q3-briefing
  rule_status: adopted
  trigger_date: '2026-12-09'
  as_of: '2026-12-13'
  result: triggered
  affected_objects:
  - SH-605499
- rule_id: R6/Unicom-Q3-briefing
  rule_status: adopted
  trigger_date: '2026-12-11'
  as_of: '2026-12-13'
  result: triggered
  affected_objects:
  - SH-600050
- rule_id: R6/NVIDIA-hearings
  rule_status: adopted
  trigger_date: '2026-12-01'
  as_of: '2026-12-13'
  result: triggered
  affected_objects:
  - HK-09988
- rule_id: R6/US-employment
  rule_status: adopted
  trigger_date: '2026-12-04'
  as_of: '2026-12-13'
  result: triggered
  affected_objects:
  - SH-600036
- rule_id: BUYBACK_CAPITAL
  rule_status: adopted
  trigger_date: '2026-12-12'
  as_of: '2026-12-13'
  result: triggered
  affected_objects:
  - SZ-000333
- rule_id: evidence_correction/DCF-AI
  rule_status: adopted
  trigger_date: '2026-12-12'
  as_of: '2026-12-13'
  result: triggered
  affected_objects:
  - SH-688981
- rule_id: evidence_correction/PE-tax
  rule_status: adopted
  trigger_date: '2026-12-09'
  as_of: '2026-12-13'
  result: triggered
  affected_objects:
  - HK-01810
- rule_id: evidence_correction/CET1
  rule_status: adopted
  trigger_date: '2026-12-11'
  as_of: '2026-12-13'
  result: triggered
  affected_objects:
  - SH-600036
- rule_id: D5/deepening
  rule_status: adopted
  as_of: '2026-12-20'
  result: triggered
  affected_objects:
  - A
- rule_id: R21/repair-exit
  rule_status: adopted
  as_of: '2026-12-20'
  result: not_triggered
  affected_objects:
  - A
- rule_id: D5/original-rebuild
  rule_status: adopted
  as_of: '2026-12-20'
  result: not_triggered
  affected_objects:
  - A
- rule_id: UST10Y/latest-five-gt5
  rule_status: adopted
  as_of: '2026-12-20'
  result: not_triggered
  affected_objects:
  - A
  - HK
- rule_id: UST30Y/new-high
  rule_status: adopted
  as_of: '2026-12-20'
  result: not_triggered
  affected_objects:
  - A
  - HK
- rule_id: R2/FOMC-release
  rule_status: adopted
  as_of: '2026-12-20'
  result: not_triggered
  affected_objects:
  - A
  - HK
- rule_id: R2/CPI-gt4
  rule_status: adopted
  as_of: '2026-12-20'
  result: not_triggered
  affected_objects:
  - A
  - HK
- rule_id: R20/domestic-release
  rule_status: adopted
  as_of: '2026-12-20'
  result: not_triggered
  affected_objects:
  - A
  - HK
- rule_id: R6/Dec15-NBS-prewindow
  rule_status: adopted
  as_of: '2026-12-20'
  result: not_triggered
  affected_objects:
  - A
  - HK
- rule_id: C0/route-invalidated
  rule_status: adopted
  as_of: '2026-12-20'
  result: not_triggered
  affected_objects:
  - A
  - HK
- rule_id: R22
  rule_status: adopted
  as_of: '2026-12-20'
  result: unknown
  affected_objects:
  - A
  - HK
- rule_id: R3/R18-earnings-offset
  rule_status: adopted
  as_of: '2026-12-20'
  result: unknown
  affected_objects:
  - A
  - HK
- rule_id: R4/independent
  rule_status: adopted
  as_of: '2026-12-20'
  result: unknown
  affected_objects:
  - A
  - HK
- rule_id: R1/temperature/R5
  rule_status: adopted
  as_of: '2026-12-20'
  result: unknown
  affected_objects:
  - A
  - HK
- rule_id: R7/capex-and-orders
  rule_status: adopted
  as_of: '2026-12-20'
  result: unknown
  affected_objects:
  - A
  - HK
- rule_id: R8/AI
  rule_status: adopted
  as_of: '2026-12-20'
  result: unknown
  affected_objects:
  - A
  - HK
- rule_id: R14/new-threshold
  rule_status: adopted
  as_of: '2026-12-20'
  result: unknown
  affected_objects:
  - A
  - HK
- rule_id: R17/gold-dollar
  rule_status: adopted
  as_of: '2026-12-20'
  result: unknown
  affected_objects:
  - A
  - HK
- rule_id: R19/policy-second-link
  rule_status: adopted
  as_of: '2026-12-20'
  result: unknown
  affected_objects:
  - A
  - HK
- rule_id: R6/S5548-new-action
  rule_status: adopted
  as_of: '2026-12-20'
  result: unknown
  affected_objects:
  - A
  - HK
- rule_id: VALUATION/4.1A-dividend
  rule_status: adopted
  as_of: '2026-12-20'
  result: unknown
  affected_objects:
  - A
  - HK
- rule_id: VALUATION/4.1BCD-capital-dcf
  rule_status: adopted
  as_of: '2026-12-20'
  result: unknown
  affected_objects:
  - A
  - HK
- rule_id: R6/ANTA-backward-coverage
  rule_status: adopted
  as_of: '2026-12-20'
  result: invalidated
  affected_objects:
  - HK-02020
- rule_id: R6_NBS_HOUSE_PRICES_20261215
  rule_status: adopted
  trigger_date: '2026-12-15'
  as_of: '2026-12-20'
  result: triggered
  affected_objects:
  - SH-600048
- rule_id: R6_NBS_DEV_SALES_20261215
  rule_status: adopted
  trigger_date: '2026-12-15'
  as_of: '2026-12-20'
  result: triggered
  affected_objects:
  - SH-600048
- rule_id: R6_NBS_20261215
  rule_status: adopted
  trigger_date: '2026-12-15'
  as_of: '2026-12-20'
  result: triggered
  affected_objects:
  - SH-600048
- rule_id: R6_NBS_HOUSING_20261215
  rule_status: adopted
  trigger_date: '2026-12-15'
  as_of: '2026-12-20'
  result: triggered
  affected_objects:
  - SH-601318
- rule_id: R6_NBS_ACTIVITY_20261215
  rule_status: adopted
  trigger_date: '2026-12-15'
  as_of: '2026-12-20'
  result: triggered
  affected_objects:
  - SH-601318
- rule_id: R6_USPPI_20261215
  rule_status: adopted
  trigger_date: '2026-12-15'
  as_of: '2026-12-20'
  result: triggered
  affected_objects:
  - SH-601318
- rule_id: R6_CN_RETAIL_20261215
  rule_status: adopted
  trigger_date: '2026-12-15'
  as_of: '2026-12-20'
  result: triggered
  affected_objects:
  - SZ-300750
- rule_id: R6_ECB_20261217
  rule_status: adopted
  trigger_date: '2026-12-17'
  as_of: '2026-12-20'
  result: triggered
  affected_objects:
  - SH-601717
- rule_id: R6_US_EXPORT_HEARING_20261217
  rule_status: adopted
  trigger_date: '2026-12-17'
  as_of: '2026-12-20'
  result: triggered
  affected_objects:
  - HK-02513
- rule_id: R6/convertible-subscription
  rule_status: adopted
  trigger_date: '2026-12-19'
  as_of: '2026-12-20'
  result: triggered
  affected_objects:
  - SH-601717
- rule_id: capital/award-20261218
  rule_status: adopted
  trigger_date: '2026-12-18'
  as_of: '2026-12-20'
  result: triggered
  affected_objects:
  - HK-02513
- rule_id: pipeline/EVM16C101-US-IND
  rule_status: adopted
  trigger_date: '2026-12-18'
  as_of: '2026-12-20'
  result: triggered
  affected_objects:
  - HK-01952
- rule_id: evidence_correction/R6-forward
  rule_status: adopted
  trigger_date: '2026-12-18'
  as_of: '2026-12-20'
  result: triggered
  affected_objects:
  - HK-02020
- rule_id: R6/LPR-Dec21-prewindow
  rule_status: adopted
  trigger_date: '2026-12-20'
  as_of: '2026-12-20'
  result: triggered
  affected_objects:
  - SH-600900
  - SH-601318
  - SH-600048
PENDING_COMPANY_REVIEWS:
- company: SZ-300308
  trigger_id: R6/S5548-named-exposure
  trigger_date: '2026-09-24'
  identified_at: '2026-10-18'
  evidence_cutoff: '2026-10-25'
  current_followup: 12/15 公司否认管理层传闻，不回答法案范围或订单。未找到本证券可核验的正式研究配对，无法判断美国提案对具名客户的适用性。核立法记录、客户范围、订单交付与可替代供货，再核可归属收入。
- company: SZ-300502
  trigger_id: R6/S5548-named-exposure
  trigger_date: '2026-09-24'
  identified_at: '2026-10-18'
  evidence_cutoff: '2026-10-25'
  current_followup: 相对信息行业上涨不能证实客户豁免。本证券缺独立配对，不能由同业报告代替具名客户和产品的核实。核立法进度、客户合同、出货和订单替代，按该证券重估暴露。
- company: SH-600276
  trigger_id: Precheck2/Hengrui-settlement
  trigger_date: '2026-09-29'
  identified_at: '2026-10-18'
  evidence_cutoff: '2026-10-25'
  current_followup: 12/19 Codex §4【复评#3】仍未取得 HRS-1596 交割、实收与收入确认，RSS0343、SHR-4461 另案。
- company: HK-01276
  trigger_id: Precheck2/Hengrui-settlement
  trigger_date: '2026-09-29'
  identified_at: '2026-10-18'
  evidence_cutoff: '2026-10-25'
  current_followup: 12/16、17 海外监管公告仅涉及临床许可，补同一合同 H 股正式核验及方法兼容。
- company: HK-09926
  trigger_id: Precheck2/Akeso-income-attribution
  trigger_date: '2026-10-05'
  identified_at: '2026-10-18'
  evidence_cutoff: '2026-10-25'
  current_followup: 本周中英目录无新增命中，查实际收款主体。原交接区分 Summit 收款和康方自身权益，本地缺本证券具名正式配对。核实际收款主体、协议分成、里程碑条件和康方入账。
- company: HK-09926
  trigger_id: R6/Akeso-ivonescimab-US-CRL
  trigger_date: '2026-11-16'
  identified_at: '2026-11-22'
  evidence_cutoff: '2026-11-22'
  current_followup: 补 FDA 原件和同一适应症后续。未检出公司配对覆盖美国限定适应症监管回复，不能由其他适应症结果代替。核新试验要求、注册时点、合作权益及现金流影响。
- company: HK-09926
  trigger_id: R6/Akeso-HARMONi3-squamous
  trigger_date: '2026-11-30'
  identified_at: '2026-12-06'
  evidence_cutoff: '2026-12-06'
  current_followup: 鳞癌 PFS 不能代替 OS、注册或获批。没有具名公司配对核实肺鳞癌试验。原记录所述 PFS 积极不能替代 OS、安全性和注册判断。检查 OS 更新、安全性、注册路径与商业化权益，独立于此前美国回复。
- company: HK-09988
  trigger_id: R6/Alibaba-BIS-remote-access-FAQ
  trigger_date: '2026-12-01'
  identified_at: '2026-12-06'
  evidence_cutoff: '2026-12-06'
  current_followup: 12/18 Codex L72 区分存量服务与新交付。按服务主体、客户、许可期限和实际可交付容量复核，旧报告仍未闭合。
- company: HK-00941
  trigger_id: R6/FOMC-SEP-outcome
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 已核原报告的事件前限制。会议声明和经济预测需与本证券的“港元必要回报、人民币派息换汇与现金覆盖”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。取得会议声明、SEP、发布会和港元利率/汇率的实际变化，核必要回报、相对分配及无降息现金支撑，逐股完成事后复评。按冻结原条款核未加息且官方证据支持紧缩路径回撤的解除路径，残余另留。
- company: HK-01810
  trigger_id: R6/FOMC-SEP-outcome
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 已核原报告的事件前限制。会议声明和经济预测需与本证券的“港元折现、美元融资及远期研发回收”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。读取正式声明、SEP与发布会，核路径、长端利率和无降息/加息情景下的倍数与回收期，依R2/R3/R18保留盈利对冲例外，完成小米影响判断。
- company: HK-01952
  trigger_id: R6/FOMC-SEP-outcome
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 已核原报告的事件前限制。会议声明和经济预测需与本证券的“并购贷款重定价、偿付和药品现金流久期”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。先核美联储正式利率决议及SEP/点阵图，再据正式路径重算融资成本、现金生存性、估值和持有回报，并完成公司事件后复评。 查美元并购借款余额、重定价及净对冲，撤回人民币单币种断言。
- company: HK-02513
  trigger_id: R6/FOMC-SEP-outcome
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 12/17 Codex L86 已拆时点与融资，本端解除事件等待，R3及资金约束独立。待核新债、转股与现金及方法兼容。
- company: HK-06886
  trigger_id: R6/FOMC-SEP-outcome
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 已核原报告的事件前限制。会议声明和经济预测需与本证券的“境外票据滚续及跨境资产重定价”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。核实际利率、SEP、发布会和市场曲线，并结合境外滚续及金融资产重估完成公司复评。
- company: SH-600900
  trigger_id: R6/FOMC-SEP-outcome
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 12/16 Codex L85–96 已测境内浮息、美元融资和久期。重定价、套保后成本和实际偿付仍需分查，核跨方法验收。
- company: SH-600938
  trigger_id: R6/FOMC-SEP-outcome
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 已核原报告的事件前限制。会议声明和经济预测需与本证券的“美元油价、上游现金和股息必要回报”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。读取实际声明、SEP及发布会，按§4两种路径完成公司与现金复评，再核其余独立约束。
- company: SH-601717
  trigger_id: R6/FOMC-SEP-outcome
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 12/16 Codex L74–80、203 仍要求路径回撤及欧元融资传导。ECB 另列。
- company: SH-601877
  trigger_id: R6/FOMC-SEP-outcome
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 已核原报告的事件前限制。会议声明和经济预测需与本证券的“项目融资、租赁滚续及授信到期”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。取得正式决定和路径，对照前次并核公司借款币种、重定价与资金覆盖，完成该事件影响及压力复评。
- company: SH-605499
  trigger_id: R6/FOMC-SEP-outcome
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 已核原报告的事件前限制。会议声明和经济预测需与本证券的“长久期股利折现及必要回报”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。取得正式声明、SEP与发布会，核政策路径、国债和人民币股权必要回报的具体传导，更新股利折现敏感性并完成逐股复评。市场预期不能替代实际结果。
- company: SH-688356
  trigger_id: R6/FOMC-SEP-outcome
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 已核原报告的事件前限制。会议声明和经济预测需与本证券的“长期经营现金流折现与汇率”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。在本次货币政策窗口落地后读Fed正式决议、发布会与SEP，按无降息或更紧及路径回撤两种情景核本股现金流、折现率和可达性，完成实际影响复评；若证伪按原规则收紧。通过仅解除本事件。 区分闭门讨论与决议，核文字限制与记录差异。
- company: SZ-000333
  trigger_id: R6/FOMC-SEP-outcome
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 已核原报告的事件前限制。会议声明和经济预测需与本证券的“境外收入、汇兑、可转债再融资”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。货币政策声明、SEP及发布会实际落地，复核美元/利率、对冲净敞口及融资成本对本股两价、持有与cap影响，形成公司层事后判断。仅过窗不可解除。 核独立事件时点及海外传导，不合并温度和 R4。
- company: SZ-300750
  trigger_id: R6/FOMC-SEP-outcome
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 12/15 Codex L83–92 已核决议及境外项目，另查本端对冲、海外现金和控制验收。社零发布另列。
- company: HK-01810
  trigger_id: R6/CN-Nov-price-release
  trigger_date: '2026-12-09'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 已核原报告的事件前限制。国内物价披露需与本证券的“耐用品售价、库存与零部件成本”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。读取11月出厂、购进及材料分项与消费品终端价格，核剪刀差、产品结构、付款/库存对小米的传导，更新毛利、现金或说明既有情景已覆盖，再解除本事件。
- company: HK-02513
  trigger_id: R6/CN-Nov-price-release
  trigger_date: '2026-12-09'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 12/17 Codex L87 未得供应商结算及客户预算，核合同净价与回款。
- company: HK-06886
  trigger_id: R6/CN-Nov-price-release
  trigger_date: '2026-12-09'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 已核原报告的事件前限制。国内物价披露需与本证券的“信用对手、金融投资与资金成本”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。取得当期CPI、出厂/购进价格，按公司投资组合、信用与融资路径完成事后复评。
- company: SH-600938
  trigger_id: R6/CN-Nov-price-release
  trigger_date: '2026-12-09'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 已核原报告的事件前限制。国内物价披露需与本证券的“油价与购进成本的分子、分母传递”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。核实际购进与出厂价差以及气量价和实际成本传导，按两种情景完成逐股事后复评。
- company: SH-601877
  trigger_id: R6/CN-Nov-price-release
  trigger_date: '2026-12-09'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 已核原报告的事件前限制。国内物价披露需与本证券的“材料采购、售价结算和收付时点”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。查国家统计局出厂/购进同月读数及公司采购、售价与收付时点，完成对归母率与现金缺口的本次复评。
- company: HK-01810
  trigger_id: R6/US-Nov-CPI-release
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 已核原报告的事件前限制。美国通胀披露需与本证券的“利率压缩与盈利对冲”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。读取BLS实际总体、核心同比环比及持续性，核同期利率、港股估值与小米盈利对冲，完成与FOMC独立的本事件裁决。
- company: HK-02513
  trigger_id: R6/US-Nov-CPI-release
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 12/17 Codex L88 已处理 CPI 后融资和久期。该端窗口解除与全包验收分开，补续债、现金及方法核验。
- company: SH-601877
  trigger_id: R6/US-Nov-CPI-release
  trigger_date: '2026-12-10'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 已核原报告的事件前限制。美国通胀披露需与本证券的“项目融资与无降息倍数压力”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。核本期实际总CPI与核心读数，结合FOMC结果检验股票估值对降息依赖和公司融资影响；独立FOMC限制另核。
- company: HK-01810
  trigger_id: UST10Y/rolling-five-gt5
  trigger_date: '2026-12-07'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 小米原报告逐日列出截至 12/7 的五日窗口，十年债读数进入再紧缩判断，未覆盖交接所需的全部后续证据。保留本窗原文定位，补核再投资回报、无降息和进一步紧缩下的资本化倍数。
- company: HK-02513
  trigger_id: UST10Y/rolling-five-gt5
  trigger_date: '2026-12-07'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 12/17 Codex L89 已按12/1–7五个美债交易日复算并作融资压力测试，补定向验收。
- company: HK-01810
  trigger_id: UST10Y/rolling-five-gt5
  trigger_date: '2026-12-08'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 小米原报告列举的是截至 12/7 的五个交易日。原报告使用 12/9 日期不足以证明核完 12/8 新窗口。独立核截至 12/8 的五日序列与小米对应现金回收和资本化假设。
- company: HK-02513
  trigger_id: UST10Y/rolling-five-gt5
  trigger_date: '2026-12-08'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 12/17 Codex L90 单验12/2–8窗口，不与12/7合并，补融资和跨方法验收。
- company: SH-600900
  trigger_id: R6/SCP001-maturity
  trigger_date: '2026-12-07'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 12/16 Codex L81 仍缺 012681737 实付或注销凭据。核本息25.1356亿元与期后滚续。
- company: SH-605499
  trigger_id: R6/Dongpeng-Q3-briefing
  trigger_date: '2026-12-09'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 东鹏原报告在说明会之前，原交接虽提及会后回复，未见达到截止日的逐股复核凭证。用会后问答核 PET 锁价比例和期限、费用、应收及分配覆盖。
- company: SH-600050
  trigger_id: R6/Unicom-Q3-briefing
  trigger_date: '2026-12-11'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 联通原报告处于说明会前窗口，同日估值未回答会后实际问答问题。查实际召开及披露记录，核人员费用、应收回款和算力资本投入。
- company: HK-09988
  trigger_id: R6/NVIDIA-hearings
  trigger_date: '2026-12-01'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 12/18 Codex L76 已查参院后续。12/17 书面证词不证明交付、替代容量或定金损失，按公司逐合同核。
- company: SH-600036
  trigger_id: R6/US-employment
  trigger_date: '2026-12-04'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 招行原报告已核就业披露和政策方向，海外净融资、信用与套保影响仍缺公司证据。以实际曲线和外币敞口核损益、其他综合收益与资本影响，缺实数时查有依据的上界。
- company: SZ-000333
  trigger_id: BUYBACK_CAPITAL
  trigger_date: '2026-12-12'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 美的原报告在注销披露前已扣库存，BUYBACK_CAPITAL 见监控文字，未识别同名约束。按注销登记、月报和现金核股本差额、转换、激励及分配权利，避免库存和注销重复扣减。
- company: SH-688981
  trigger_id: evidence_correction/DCF-AI
  trigger_date: '2026-12-12'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 12/14 港股新增26,820股，复评原股份单位和资本公积，不重复扣摊薄。复核股份、资本公积及分年增速，查分用途合同与回款后检验原计划。
- company: HK-01810
  trigger_id: evidence_correction/PE-tax
  trigger_date: '2026-12-09'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 用税后利润回代 24.96 港元，核终端经营兑现与持有路径。
- company: SH-600036
  trigger_id: evidence_correction/CET1
  trigger_date: '2026-12-11'
  identified_at: '2026-12-13'
  evidence_cutoff: '2026-12-13'
  current_followup: 按三季报资本层级与原退出预案区分监管和内部安全线。
- company: SH-600048
  trigger_id: R6_NBS_HOUSE_PRICES_20261215
  trigger_date: '2026-12-15'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: M2 保利 Codex L102/216。广州新房与二手分化，查项目售价、库存和减值，首笔与追加复核。
- company: SH-600048
  trigger_id: R6_NBS_DEV_SALES_20261215
  trigger_date: '2026-12-15'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: M1 保利 Codex L217。查签约、回款、到位资金与结转毛利，D5独立。
- company: SH-600048
  trigger_id: R6_NBS_20261215
  trigger_date: '2026-12-15'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: M1 保利 DSH L504 另有合并口径的事前控制。按本端原计划补会后核验，和前两项同一损失只计一次。
- company: SH-601318
  trigger_id: R6_NBS_HOUSING_20261215
  trigger_date: '2026-12-15'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: 平安 Codex L289。M2 抵押品城市分布、迁徙和回收，核地产投资交叉。原首笔和追加分别核。
- company: SH-601318
  trigger_id: R6_NBS_ACTIVITY_20261215
  trigger_date: '2026-12-15'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: 平安 Codex L290。M1/M3 开发贷、消费贷与寿险新单，核上划及普通分配。原首笔和追加分别核。
- company: SH-601318
  trigger_id: R6_USPPI_20261215
  trigger_date: '2026-12-15'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: 平安 Codex L291。M4 PPI总项回落，核心仍上行。核美元回售和实际再融资额、重定价及套保。原首笔和追加分别核。
- company: SZ-300750
  trigger_id: R6_CN_RETAIL_20261215
  trigger_date: '2026-12-15'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: M1 宁德 Codex L92。国内 OEM 排产与出口分开核，查电池单价、收现及关联交易，D5 仍独立。
- company: SH-601717
  trigger_id: R6_ECB_20261217
  trigger_date: '2026-12-17'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: M5 中创 Codex L80/204。区分欧元授信与实借，核重定价、套保、子公司可上划现金。
- company: HK-02513
  trigger_id: R6_US_EXPORT_HEARING_20261217
  trigger_date: '2026-12-17'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: B2 智谱 Codex L104/225。核列名实体、租用算力可用性及采购单价，凭许可与合同重审首笔、追加。
- company: SH-601717
  trigger_id: R6/convertible-subscription
  trigger_date: '2026-12-19'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: C4 中创 12/19 发行提示，12/21 09:30 开始网上申购。查实际缴款、净募资、用途、潜在稀释及分配覆盖，完成前分开核融资与转股。
- company: HK-02513
  trigger_id: capital/award-20261218
  trigger_date: '2026-12-18'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: C2 智谱在报告后授予 840,964 股相关奖励。核接受、归属、新发或库存来源及股份支付是否已吸收。
- company: HK-01952
  trigger_id: pipeline/EVM16C101-US-IND
  trigger_date: '2026-12-18'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: C3 云顶 EVM16 美国术后辅助 IND 获准。先核管线对全公司重要性、地区权益、一期入组和资金，不能替代原 FOMC 复评。
- company: HK-02020
  trigger_id: evidence_correction/R6-forward
  trigger_date: '2026-12-18'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: C5 安踏 Grok L44。撤回历史回看证明未来48小时已查的依据，按原截止重新检查，不预判有漏项，其他限制保留。
- company: SH-600900
  trigger_id: R6/LPR-Dec21-prewindow
  trigger_date: '2026-12-20'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: M7 12/20 02:00 已入预定发布前31小时。长电半年报人民币为主的浮息借款，逐笔核挂钩、重定价和滚续，集团净敏感性不再加税前毛额。先核实质暴露及预案，公告后核实际读数，不作持仓指令。
- company: SH-601318
  trigger_id: R6/LPR-Dec21-prewindow
  trigger_date: '2026-12-20'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: M7 12/20 02:00 已入预定发布前31小时。平安银行按揭与开发贷利差、寿险再投资和可分配资本。分开资产负债重定价。先核实质暴露及预案，公告后核实际读数，不作持仓指令。
- company: SH-600048
  trigger_id: R6/LPR-Dec21-prewindow
  trigger_date: '2026-12-20'
  identified_at: '2026-12-20'
  evidence_cutoff: '2026-12-20'
  current_followup: M7 12/20 02:00 已入预定发布前31小时。保利按揭需求及开发融资影响签约、回款。按揭变动与存量项目减值分开。先核实质暴露及预案，公告后核实际读数，不作持仓指令。
COMPLETION_EVIDENCE: []
WITHDRAWN_SOURCES:
- path: research/investment/weekly/2026-10-11/investment-2026-10-11-change-decision.md
  sha256: 06b59f529cf18cbfe55c08dffe10ca99ecb8c75ed5fbba6678e43fe681b2187a
- path: research/investment/weekly/2026-11-01/investment-2026-11-01-handoff.json
  sha256: fda43aaf255b7923a81eac8be8f70579b8011b09ab0c9c091de07d283b7fe08b
- path: research/investment/weekly/2026-11-06/investment-2026-11-06-handoff-r2.json
  sha256: 55cb5e344a07d90e3582a607e1e1d204570f1760e46ea3b7fcbae54b2cb489b4
- path: research/investment/weekly/2026-11-06/investment-2026-11-06-handoff-r3.json
  sha256: 1bcfb1598deadff205fbf0ba42b6b0c494339690b9d89a0e3b33ddc4ddc01d6c
- path: research/investment/weekly/2026-12-13/evidence/withdrawn/us_nonfarm_payroll_change-old-period.json
  sha256: fb194d79e249eb3c7b6148585ac00eeb3dee40a449cf9e314a454406522a549e
  as_of: '2026-12-06'
  scope: '仅撤回 #81 合入后两份观测中 us_nonfarm_payroll_change 的 October period 标签，目标是两个相同的原对象字节片段。不得用作10月证据。'
  origin_commit: c3da5b5fdcbe3d579fdffebaaac8061c7296498a
  observation_id: us_nonfarm_payroll_change
- path: research/investment/weekly/2026-12-13/evidence/withdrawn/us_unemployment_rate-old-period.json
  sha256: 496a04be1e2eac0589c2f37dc8d30f1e7601c18e1cb4b4338c38f2edef0cd034
  as_of: '2026-12-06'
  scope: '仅撤回 #81 合入后两份观测中 us_unemployment_rate 的 October period 标签，目标是两个相同的原对象字节片段。不得用作10月证据。'
  origin_commit: c3da5b5fdcbe3d579fdffebaaac8061c7296498a
  observation_id: us_unemployment_rate
- path: research/investment/weekly/2026-12-20/evidence/withdrawn/investment-2026-12-20-anta-window.txt
  sha256: 0b06dbcb5d32d0c6a5c53d7386837f3fc6cf74b0eb5ff66398c286c2fbf078bd
  as_of: '2026-12-18'
  scope: 仅撤回安踏 12/18 Grok 第44行将过去48小时用作事前检查的方向，摘句按 UTF-8 加 LF 固定。
  origin_report_sha256: 27756fe8ff6dc8aa3140ccd4929aa290c13f255895453acf389126df8454753f
```
