# 元框架变化检测结果

**建议小修普通股 R8 的适用范围，保留现行估值方法、门槛和六类机制权重。** 对兼有 AI 与传统需求的供应商，先回答原首笔或追加计划能否在没有待兑现 AI 增量的情况下成立。中芯国际的同批报告给出了互相冲突的答案。按经营依赖判断，可以减少因产品名称不同而漏检的情况。

**优先纠正四家公司报告中的证据。** 中芯国际的情景与单位、云顶新耀的贷款币种、小米的税前税后口径、招商银行的资本层级都能按现行规则处理。另有一个跨策略问题涉及 R6 从哪个事件起算，应单列专项。本报告只提出校准意见，未替换已采纳的 r2。

**证据强度。** 18 组可比普通股中，4 组对首笔能否列为候选有分歧，0 组对追加能否列为候选有分歧。全部出自 v4 冻结批次，现行 v5 尚无本窗正式样本。修订依据仅限能在 v5 条文中重现的适用性歧义。

2026-12-13 · 北京时间 · generator=codex · r3 · 单阶段变化检测

## 0. 上期观察与待办复核

|[12 月 6 日 §8](../2026-12-06/investment-2026-12-06-market-research.md) 的待验证判断|截至[本周 §3、§4、§8](investment-2026-12-13-market-research.md)的事实与反证|复核结论与下一证据|
|---|---|---|
|算力许可与资本开支能否转成现金|腾讯实际现金流与剔除预付款的方向相反。阿里季度现金缺口环比收窄、同比扩大。海外需求尚不能证明境内客户获许可并完成验收|季度问题 #7、#8 已回答。阿里 #11 与 #40 仍需按合同分别核存量授权、新服务、可交付容量和现金。上游查具名订单、取消权和收现。R7 两项同步转弱仍缺证|
|临床结果、许可及分配能否落到普通股|康方胆道癌信息重复，无法替代肺癌 OS、安全性及注册结论。恒瑞新增试验许可不证明诺和款项交割。招行有中期分配方案|#3–6、#10 继续。逐适应症、地区和收款主体核原协议、交割、到账与入账，A/H 分查。银行核资本、除息和支付。小米 #9 仅完成季度现金与稀释复核|
|利率与市场承接能否支持修复|议息结果已披露，十年期美债曾连续两窗触发，最后一窗未达。R21 和原重建均未达。医疗 ETF 份额和规模方向相反|#33–36 两个时点分别保留。修复逐原计划判断。R22 沿用原基准，补交易成本、可执行深度及前瞻收益。12 月 15 日数据未到期|

**接续校验。** [r2 原清单](evidence/investment-2026-12-13-review-inventory-r2.json)从 42 项中完成 3 项。[本次按剩余事项复核](evidence/investment-2026-12-13-calibration-r3.json)覆盖 21 只证券、39 项，5 项缺合格配对，3 项须审方法兼容及实质回答，31 项须补有日期的复核。合格交付由 85 对降到 76 对，按研报哈希查差集，恰为腾讯 5、阿里 2、小米 2 对退出本次查询范围，未撤销验收。另有 8 对未验证。31 项中 26 项能定位原控制，5 项要核映射。详见第 7 节，编号沿用 r2 的 reviews 顺序，从 1 起算。

## 1. 基本信息

- 研究日为 2026-12-13。沿用本周正式元研究，市场取证截止 02:00，行情锚为 12 月 11 日，对比 12 月 4 日。19:45 截止的补查仅用于正式交付、既有原件、隔离对照及事件时距，未重抓日内市场，也未将事后判断回填到凌晨。方法按本地工作区实读，含当天尚未提交的[元研究指引](../../../../projects/meta_investment_analysis/INSTRUCTIONS.md)及[变化检测指引](../../../../projects/investment_change_analysis/INSTRUCTIONS.md)。
- [已采纳交接 r2](investment-2026-12-13-handoff-r2.json)与本地 dev 双指纹匹配。适用 stock-strategy-split-v5-common-v8-dcf-v4-ai-v1-pipeline-v1，部署见[适配记录](investment-2026-12-13-adaption-report-r2.md)，不外推到 main。当前市场报告沿用首版，方法接续用同日 r2，周比较用上周证据。上期旧方法只作历史对照。
- 下表为文件 SHA-256。正文方法指纹为 `e42e0270f098c6ccb2884e917a668ce8039de551c4a26742a501a9faeef3c88c`，精简版为 `ec7b677209213bd4a8ef31c4da028d19080fe0d628530c4a8071e2e643d97c93`。指引、辅助脚本、反馈及交接的完整路径与摘要另见[复算底稿 inputs](evidence/investment-2026-12-13-calibration-r3.json)。

|文件|SHA-256|
|---|---|
|[普通股正文](../../../../framework/investment_framework.md)|`54b4f747ca89896b17afe7f9e9941bc9586c28a88f86c6fc54f6b5369eb274e2`|
|[普通股精简版](../../../../framework/investment_framework_compact.md)|`96222bf4b34b4be572c7e989c9b563f3ab70a14b3542557f52a17fdd00863ae8`|
|[共享规则](../../../../framework/stock_research_common.md)|`1685fe9ae47bfb1f3e20012a39c85dca694495b7c000b7f2a69592e7154a290d`|
|[12 月 6 日元研究](../2026-12-06/investment-2026-12-06-market-research.md)|`71107139f4c9bf927515dc4bce26c9174440e1de02dd44a7c04b813d29bc8382`|
|[12 月 6 日变化检测](../2026-12-06/investment-2026-12-06-change-decision.md)|`2253d576935d0cc5128581dcafbfe12b1026fd102fa70ce1f54ee6d26d074b4d`|
|[当期元研究](investment-2026-12-13-market-research.md)|`4f9871436d0ebc769e139e68edc14c0173cc1705a2ee2e53e99efc5992317d6c`|
|[当期变化检测 r2](investment-2026-12-13-change-decision-r2.md)|`b6987825aee06e15065b042d200302cbdebe4671e6209eeaf386714df81e050b`|
|[当期交接 r2](investment-2026-12-13-handoff-r2.json)|`4695bbbea53b74b70ac08a071a414a88c59ea837c19f737a2e95d9868a831a7b`|

## 2. 总结论

|分类|本次决策|对研究的影响|
|---|---|---|
|状态刷新|需要。延续利率、成本、承接和临床证据，增列 12 月 15 日数据的盘前时间核验|核有暴露公司的传导和预案。其余 r2 状态按各自日期沿用|
|证据纠错|需要。优先复核云顶的事件豁免、中芯的计划依据，其次复核小米反解、招行退出条件|逐项撤回有问题的推断，保留仍成立的控制、已知价格和独立结论|
|方法变化|建议轻量修订。普通股 R8 增加混合供应商的判断顺序。共享 R6 的事件识别另列专项|只提案。R8 三项合取、R6 的 48 小时、C0、R1、R3、R4、R14、D5、R21、R22 及估值公式均保留|

企业回报仍取决于付费、交付、投入回收及普通股可分得的现金。利率和成本改变的是兑现难度。新增风险须另核首笔和追加计划，持有则回到原收益路径、分配及剩余价值。没有充分样本把某个研究端或更严的冻结率指定为更优。

## 3. 新旧七变量比较表

新旧两列分别对应上周和本周元研究第 9 节。方向指研究关注点，未做市场因子收益归因。

|变量|12 月 6 日|12 月 13 日|变化方向与研究含义|
|---|---|---|---|
|主要矛盾|现金恢复、高投入、高资金成本与算力许可|扩内需预期、购销差扩大和外部融资成本|重要。先核提价、回款能否覆盖投入与债务|
|主导收益来源|选择性盈利兑现及政策、海外重估|政策重估、海外映射|轻微。分开核政策预算和海外客户履约，保留盈利反证|
|关键约束|需求与现金、算力许可、修复持续性|资本成本及事件、内需与转嫁、承接与成交|重要。查币种、期限、实际净敞口及合同调价|
|六种机制|正反馈、修复、周期均中，稳态现金、事件、供给均高|同上|不变。研究顺序不改 D4 的周期中高权重|
|脆弱叙事|把局部算力限制或临床结果外推|政策意图立即推高利润和估值|轻微。核公司可归属收益及新增证据|
|最易犯错|把新闻或触发当作价格、完成凭证|同一证据多次进入现金、估值和折扣|轻微。保留原始条件和已吸收位置，用同一利润口径反解|
|前置核验|许可与投入、临床、修复与基准|许可与回收、临床与权利、紧缩与修复和基准|轻微。优先核合同与回款、交割及分配、滚动时窗和可比基准|

## 4. 重要变化项

### 4.1 市场变化怎样传到公司

|原判断 → 新证据及方向|分类及重要性|研究含义、受影响对象与下一验证|
|---|---|---|
|预计议息 → [加息 25bp 至 4%–4.25%](https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm)，[SEP](https://www.federalreserve.gov/monetarypolicy/fomcprojtabl20261209.htm) 2027 年底中位 4.1% → 4.6%。[美国 11 月 CPI](https://www.bls.gov/news.release/archives/cpi_12102026.htm) 同比 3.7%|状态，重要|CPI 严格大于 4% 未命中，紧缩回撤条件也未达。适用高估值成长沿用 D1/R18。R3 仍须同时核估值依赖降息、预期归零或转加息、盈利不足以对冲。比较原预测之外的新增兑现和压缩量，R4 独立核。已落地加息不再充当下一次加息|
|购进与出厂同比差 2.2 → 3.1 个百分点。[11 月购进 8.4%、出厂 5.3%](https://www.stats.gov.cn/zwfwck/sjfb/202612/t20261209_1966049.html)|状态，重要|上游核实现价和成本，下游核合同、存货、运费、套保和回款时滞。政策获益按 R19 追预算至收入。R20 最近可核同月仍为 10 月社零 +0.4%、贷款同比少增 3,200 亿元。11 月同月组合未知，严格 >2% 且贷款同比不少增才进入复核|
|[原连续数据](investment-2026-12-13-market-research.md) 12 月 7、8 日各有五个交易日美债十年期均 >5%，至 11 日末窗不成立。科创 50 末三日 1381.00、1387.14、1347.97|状态，重要|保留两个历史窗口。R21 要求三日每日成交 >1.6 万亿、两融日差 >−150 亿、指数 ≥1516.2。首日成交 1.421796，三日指数均失败，末日两融缺值也能判未达。R21 即使达成也只回等待复核。原三日成交 >2 万亿、两融连续净流入、收复 1577.36 的重建路径另核，亦未达。D5 只接续适用实例|
|规模上升与净份额分离。12 月 4–11 日 [512170](evidence/investment-2026-12-13-etf-shares.json) 份额 −5.27 亿份，估算份额影响 −1.78 亿元、净值影响 +6.08 亿元，规模 +4.30 亿元|状态，轻微|四基金观察不能外推全市场，未知真实申赎现金。R22 价格、净值、含分配收益与币种分列，个股仍需可实现价差、权重、成本和前瞻对照。无新增价格奖罚|
|02:00 尚未入窗 → 19:45 已进入 [12 月 15 日统计局日程](https://www.stats.gov.cn/sj/fbrc/bnxxfb/)前 48 小时|状态，重要|房价 09:30、国民经济 10:00，剩余时间由 55 小时 30 分、56 小时变为 37 小时 45 分、38 小时 15 分。招行查按揭及抵押品，小米查终端销量和渠道。只有时钟已确认，实质暴露和预案仍需逐股核。实际公布后按结果复评|

R1 仍查板块、公募及可比窗口。温度、负预期差、R5 独立减持证据分列，缺失不视作解除。R14 同一合约结算序列、R17 金价与美元组合仍缺证。R7 维持公司订单与海外指引联查。沿用本周研究的 11 月 29 日 AI 名单版本及覆盖缺口，本次没有新增全池公告扫描。

### 4.2 同一批证据会不会改变决定

以 [r2 正式反馈](evidence/investment-2026-12-13-weekly-feedback-r2.json) 为准，从 12 月 6 日日终之后至 12 月 13 日 02:00，共 77 份，普通 48、红利 29，至 19:45 无新增正式报告。本周元研究 §3 的较宽窗口有 79 份交付、30 组、220 条预测，包含 12 月 6 日日终前的记录，本次与 r2 的窗口对齐，不混用分母。按证券、批次、输入包指纹及冻结方法文件指纹配出 29 组，另有 HK-02158 单端未比较。全量重读的组与交付记录和 r2 一致。15 个批次均为 **v4 / 共享 v7**，不能用来估计 v5 投产后的差错率。

|比较范围|组数|任一状态不同|首笔状态不同|追加状态不同|持有状态不同|首笔有一端可候选而另一端不可确认|追加同类分歧|
|---|---:|---:|---:|---:|---:|---:|---:|
|全部|29|21|14|6|18|12|3|
|普通|18|12|6|2|10|4|0|
|红利|11|9|8|4|8|8|3|
|普通，仅 Codex 与 DSH 均有本端基线|18|8|5|2|6|3|0|
|红利，同一限制|10|5|3|1|4|3|0|

状态分歧包括“未知”和“受限”的差异。资格分歧须有一端明确 eligible。列间可重叠。同组不保证两端自有的旧限制、取证深度及计划相同。Grok 18 份和 DSH 宇通客车 1 份缺本端基线。限制比较同时改变了生成端和部分样本，不能由差额推断一种原因或排名。

|普通股首笔资格分歧及原文|同批证据和独立控制|裁决及下次复核|
|---|---|---|
|中芯国际 688981，12 月 11 日 23:42，f5db3513…。[Codex](../../companies/2026-12-11/SH-688981/investment-688981-2026-12-11-research-codex.md) 83–89、[DSH](../../companies/2026-12-11/SH-688981/investment-688981-2026-12-11-research-dsh.md) 55、76–85、125–128、213、229、[Grok](../../companies/2026-12-11/SH-688981/investment-688981-2026-12-11-research-grok.md) 17、36、46、60 行|Codex 要求补合约，首笔未知对应旧 R3，追加还缺 R14，现金须复评。DSH 把 AI 配套写入产品组合，却因非直接光模块、CPO 或存储合约标的排除 R8，首笔可候选，追加受 R14 限制。Grok 无旧基线，以 R8 限制两项，持有正常|情景错配须纠正。即使修好算式，什么情况下可排除 R8 仍缺一致判据，见第 5 节。按同一计划和原合同对照|
|云顶新耀 01952，12 月 8 日盘前 04:36，e1f23971…。[Codex](../../companies/2026-12-08/HK-01952/investment-01952-2026-12-08-research-codex.md) 86、474、[DSH](../../companies/2026-12-08/HK-01952/investment-01952-2026-12-08-research-dsh.md) 119、190、628 行|两端均在决议前约 46 小时 24 分。Codex 保留 R6、R4，追加另有成本和旧计划限制，持有复评。DSH 首笔可候选，追加未知，持有正常|错引币种。原法已要求融资传导审查。补 #14，不能据纠错自动决定现在的资格|
|比亚迪 H 01211，12 月 11 日晚，b1ba3b80…。[Codex](../../companies/2026-12-11/HK-01211/investment-01211-2026-12-11-research-codex.md) 59、80、255、[DSH](../../companies/2026-12-11/HK-01211/investment-01211-2026-12-11-research-dsh.md) 73、125、487 行|Codex 继承 D5、原修复质量、R4、温度和欧盟事件限制。DSH 按 H 股独立财报复评，认为不属低位轮动。双方追加都受限|保留分歧。先查原计划身份、市场范围和旧条件是否真正解除。v5 已要求按实例追踪，不能按报告标题重置或把 A 股限制推给所有 H 股|
|键凯科技 688356，12 月 7 日盘前 04:35，62e3f4d1…。[Codex](../../companies/2026-12-07/SH-688356/investment-688356-2026-12-07-research-codex.md) 104、253、[DSH](../../companies/2026-12-07/SH-688356/investment-688356-2026-12-07-research-dsh.md) 132、147、169、209、[Grok](../../companies/2026-12-07/SH-688356/investment-688356-2026-12-07-research-grok.md) 62 行|Codex 按闭门讨论入窗，另有 D5、R4。DSH 文字写会前冻结，首笔记录只列 D5。Grok 无旧基线，按无银行借款等理由放行首笔，追加仍受限|核 #22 的时点与暴露。即使调整起算点，D5 仍在。不能将首笔分歧全部归因于日历|

时刻为同批请求的北京时点，取证日以各端正文为准。中芯 DSH 只精确声明截止日和抓取分钟，三份报告次日 01:18 至 01:55 才验收。不能用验收时刻替代取证。逐端回执、原报告、基线、三类状态和控制 ID 均由上引反馈的 deliveries 按证券和生成端定位。

其余 **17 组** 分歧逐类处理。下列日期均为冻结研究日，未逐份独立重建所有原始公告时刻。

- 12 月 11 日海光信息和中国银行的首笔状态有别，均无一端明确放行。海光核 AI 合同与现金，中国银行查旧分配控制的兼容，普通股历史 R9 不再充当现行方法。
- 红利 8 组首笔资格不同。中国移动（9 日）、美的（7 日）、中创智领（8 日）逐项查利率、汇兑及旧限制。中远海控（11 日）核母公司分配能力，招行（11 日）核资本和旧温度。东鹏饮料（9 日）、中国平安 H（12 日）、宇通客车（11 日）还存在追加资格分歧，分别回查 PET 及承接、R5 及温度、旧追加方案及油价传导。仅就现行红利方法补事实。
- 其余 7 组只有持有状态不同。12 月 11 日紫金矿业查卡莫阿，寒武纪查经营现金，阿里查许可与诉讼，东方电气查现金转化，启明星辰查治理和盈利。12 月 8 日华泰证券 H 查三季度兑现，中国海油查减值。回到原持有期分配、剩余价值和证伪条件，未把缺证改写为经营证伪。

### 4.3 按现有规则即可纠正的证据

**云顶新耀，重要，融资豁免依据不足。** DSH 将借款概括为人民币固定及浮动组合。[中报附注 18(b)，第 72–73 页](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0819/2026081900013.pdf#page=72)列有收购 Hasten 的美元借款，6 月 30 日人民币列报数 102,164 + 510,818 千元，合计 6.12982 亿元等值。集团浮息贷款 18.64040 亿元与这笔美元借款是两个统计维度。撤回“全为人民币、无融资传导”的推论。查 12 月余额、基准、重定价、偿还及净对冲，未齐前不能确认豁免，也不能给全部借款机械加 25bp。保留 R4 和追加旧限制。持有另查偿付与药品现金流。

**小米，重要，反解低估盈利要求。** [12 月 9 日 DSH 第 483–484、1403 行](../../companies/2026-12-09/HK-01810/investment-01810-2026-12-09-research-dsh.md)把要求的税后利润除以税前基数。12 月 8 日 24.96 港元，原模型固定汇率、股数、权益桥和 15 倍，2027E 基准为 187 × 75% = 140.25 亿元人民币，反求 294.57321 亿元，**2.10034 倍**。固定利润求倍数为 **31.505 倍**，原文 1.58 和 23.6 不具同口径可比性。回代为 24.96。修正解释，不能自动调价或撤销现金限制。三端均限制首笔和追加、要求持有复评。另见[同日隔离对照](../../maintenance/2026-12-13/investment-2026-12-13-model-comparison-codex.md)，其 24.10 港元情景约 2.012 倍，不能混入正式样本。资产重叠待分项对平，持有另核原分配与期末价值。

**招商银行，重要，资本要求错层。** [12 月 11 日 DSH 第 102、124、1281、1335、1369 行](../../companies/2026-12-11/SH-600036/investment-600036-2026-12-11-research-dsh.md)前文正确，后文把 11.25% 称为核心一级资本监管要求。[三季报第 10 页](https://static.cninfo.com.cn/finalpage/2026-10-31/1225649239.PDF#page=10)三层要求依次为核心一级 8.25%、一级 9.25%、总资本 11.25%，实际核心一级 14.39%。当前两种读法均未触线。撤回错误标签，核 EXIT_THESIS 原意。若 11.25% 是内部安全线，须单独论证，不能自动把退出线降到 8.25%。与 #41 就业、信用和境外净融资分查。

**中芯国际，重要，先核分母和情景。** [DSH 第 192、195、198、213、229、312 行](../../companies/2026-12-11/SH-688981/investment-688981-2026-12-11-research-dsh.md)的 8.58022592 亿股少一位。按[11 月股份月报本地原件](../../../../output/runs/investment/2026-12-11/f5db3513d9024bae99978e1022bdacd6/execution/SH-688981/codex/agent/shared-evidence/sources/HM.pdf)，已发行 8,562,476,876 股加原模型计入的潜在 17,749,044 股为 **85.8022592 亿股**。潜在股属假设。审计块用对了股数，1,616.41 亿元可回代 18.84 元，无需十倍改价。[三季报第 12 页](https://static.cninfo.com.cn/finalpage/2026-11-13/1225669092.PDF#page=12)资本公积由 1,026.39 到 1,236.57 亿元，原文 102.64 到 123.66 的量级错误，未取整差额仍约 210.19 亿元。第二个错误影响 R8 依据，见下一节。

## 5. 方法变化审议

### 5.1 普通股 R8 的适用对象，建议轻修，尚未采纳

**现有约束。** [普通股正文开头、§1.1、§2 和 §6.3](../../../../framework/investment_framework.md)规定 AI 算力链默认按正反馈处理，须有反证才能改类。鉴别清单任意五中三指向正反馈即强制归类。[精简版 R8](../../../../framework/investment_framework_compact.md#L597)要求逐季兑现、订单可见度、2027 年估值合理同时成立。[AI 补充模板 §1–3](../../../../framework/ai_business_supplement.md)已经要求扣除尚待兑现的 AI 收益，保留不可避免的投入，并把结果放回公司模型。名单解决跟踪谁，模板解决计算什么。对于多用途代工厂，模板把资格判断交回主框架，主框架没有直接说明间接供应商何时必须纳入 R8。

**同事实检验。** 中芯[三季报第 5 页](https://static.cninfo.com.cn/finalpage/2026-11-13/1225669092.PDF#page=5)利用率 97.3%，[业绩说明会](https://sns.sseinfo.com/resources/images/upload/202611/202611171710017158518233.pdf#page=4)可支持组合改善的方向。两者均不足以量化 AI 订单、区分提前备货或保证 2027 年售价。冻结三端共享同一输入包 `f80cb71cfa0572c8f64e10f1c3e0d6a3fd24eed3f4824afe383abcf89987f4db`。固定 DSH 自己的事实、价格和计划，第 113 行把结构性需求列为持有假设，第 123 行只有两项指向正反馈，未达五中三。这个结果本身不能反证算力链默认归型。第 125 行按非直接产品排除 R8，第 213 行用全期增速敏感性替代 2027 年由 12% 降到 8% 的情景。**模型不单列 AI 溢价，仍可能在主营实收价格和销量中计入这部分收益。**

[复算代码](evidence/investment-2026-12-13-calibration-r3.py)从原审计块读七年 FCFF，先用仓库估值函数交叉核基准，再做两种明确的收入扰动。以 2026E 收入 837 亿元起算，按原表逐年收入比推导增速。保持各年 EBIT 率、现金税占 EBIT 比例、折旧、资本支出、折现时点、9% WACC、2% 永续增长及权益桥。增量营运资本按收入增量的 25% 联动，末期生产性资本同步调整。取原报告报价系数 0.706906，仅测试原计划的安全边际。

|诊断情景|2027 年收入，亿元|2027 年 FCFF，亿元|归母权益，亿元|折现值，元/股|按原系数折算，元/股|
|---|---:|---:|---:|---:|---:|
|原模型|937.44|95.13|1,616.41|18.84|13.32|
|仅 2027 年增速减 4 个百分点，后续用较低基数延续原增速|903.96|97.95|1,527.98|17.81|12.59|
|2027–2033 年每年增速各减 2 个百分点|920.70|96.54|1,355.46|15.80|11.17|

首年收入少、FCFF 反升，源于少占用营运资本，七年和终值合计仍下降。原文全期 15.97 元按上述联动未复现，差约 0.17 元，待补其具体计算表。**可确定的错误是混用两个冲击。** 未证明 AI 贡献恰为 4 个百分点，亦未重建去掉订单后良率、毛利与费用的共同变化。两个示例下原 13.32 元都超过同系数结果，单凭“仍高于低情景”不能证明原计划可独立成立。原现价 119.34 元在各示例中均不满足原价格条件。表中数值仅为反事实诊断，不生成新报价。

**建议写入普通股正文的判断顺序**

> 先执行既有算力链默认归类、反证要求、五项鉴别和旧控制。对尚未定性、同时供给 AI 算力与传统用途的普通股供应商，按首笔和追加计划分别核验。若该计划明确依赖尚待兑现的 AI 算力量、价或产品组合，或在扣除该增量、保留不可避免的承诺并联动相关变动成本和投入后，原计划不再成立，适用 R8。只有在两项均为否且证据可核时，才可排除这条间接传导。仅凭未单列 AI 收入、未给额外溢价或产品未列作示例，不能排除。无法判断时按共享 C1 处理该计划。

- **如何判定。** 以该股取证截止当时可得的公司资料、原计划价格和原持有期为准，保留原收益标准、不可取消采购、研发、产能承诺、共用费用与普通股归属。不得换一个更低报价证明原计划成立。可核区间跨过原界线记未知，恰等按该计划原有严格或含等号比较。没有可识别计划时不能代造一个。AI 暴露若仅解释市场叙事，仍要做必要估值对照。
- **动作与解除。** 两项 OR 有一真即适用，均假才排除，其余未知。适用后仍是原三项 AND，有一假不通过，全真才通过，缺证沿用未知。存储引用仍要最新合约价与当期正式报表现验。未知仅保留受影响新增限制，价值可估时保留观察价。新增合同、分用途出货、回款或独立主营对照能排除依赖，或 R8 三项全部通过时，才复核相应限制。原 R1、R3、R7、R14、计划取消和持有证伪分别核验。
- **正例。** 若 2027 年量价需要 AI 订单才能支撑原计划，进入 R8。以中芯 DSH 的实际证据，只能判定豁免未证实，原首笔不能仅靠产品分类确认为可候选。追加本已有 R14。持有复核结构性需求与现金回收，不由新增限制推出退出。
- **反例。** 已签的非 AI 客户合同、交付和毛利独立支撑原计划，AI 仅作未计入的上行情景，且已按原条款排除强制归型，可以排除这项间接暴露。日常客服使用 AI 也不因此纳入。海光等已属于原约束的公司不能借此降级。
- **误伤与证伪。** 混合产品披露少可能使本可独立成立的计划暂缓。也可能把 AI 需求藏在全公司利用率中而漏检。下次用相同历史控制、相同原价和同一客户证据，分别复核混合代工、直接算力、纯传统客户三类。若补齐原模板后，按 v5 已能稳定区分三类，或新句使原本受限的直接链豁免，应撤回新增条文，保留执行示例。现有样本足以提案，尚不足以证明收益改善。

### 5.2 共享 R6 事件身份，待单独授权的专项复评

**问题在起算事件。** [12 月 6 日周报](../2026-12-06/investment-2026-12-06-market-research.md)按决议发布倒推。[理事会闭门会议预告](https://www.federalreserve.gov/aboutthefed/boardmeetings/20261208closed.htm)计划美东 12 月 8 日 10:30 讨论货币政策，[联储日历](https://www.federalreserve.gov/newsevents/2026-december.htm)列 12 月 9 日 14:00 发布决议。北京时间分别为 12 月 8 日 23:30、10 日 03:00。固定 12 月 7 日 04:35:31、同一利率暴露且有预案，前者尚余约 42 小时 54 分，后者约 70 小时 24 分。两者差 **27 小时 30 分**，足以让 R6 单项结论相反。键凯和[美的 Codex 第 70 行](../../companies/2026-12-07/SZ-000333/investment-000333-2026-12-07-research-codex.md)使用前一时点。两股均另有独立限制。

**专项候选定义。** 对同一政策损益，使用有正式安排、能首先公开改变该假设的决定或能独立改变权利义务的生效事件。单纯讨论且没有独立传导证据的列观察。若更早有独立的紧急工具、法律生效、公开决定或已证明的公司合同触发点，单独起窗。SEP 和发布会的新增信息分别复核。保留预定、首次实际披露和时区，按当时已知信息处理改期。

- 有实质暴露且 0 < 剩余时间 ≤ 48 小时，或相关窗口缺预案，沿用原新增限制。无实质暴露须有依据。跨界不确、暴露未知仅保留相关限制。到零尚未公布不能自动解除。公布后按实际结果、残余及其他独立控制逐项复核。
- 以决议为唯一风险的公司，候选定义下 12 月 7 日该时点尚未入窗。若公司合同明确随更早事件生效，则应在更早时点计算。12 月 8 日 04:36 的云顶已在决议窗口内，改起算点不能替代核贷款。恰好 48 小时的回放已命中。
- 过早起算会额外限制无独立冲击的讨论期，过晚起算会漏掉有实质作用的先行事件。下次对有公开时刻、独立提前生效及延期未发三种日程分别对照。若查到旧登记已经逐项明确绑定独立风险时点，则按执行错配处理，撤回对应方法提案。此项会改变红利风险判断，不纳入本轮普通股正文修改范围。

### 5.3 是否要同步周度元研究

按[框架适配流程](../../../../projects/investment_adaption/INSTRUCTIONS.md)，**若 R8 获采纳，需要小幅同步**。元研究第 3、8 节沿用现有 AI 名单与原披露，补记混合产品中能区分客户验收、提价、备货及传统替代的事实，以及原计划依赖的未证实增量。缺资料明确留空，计算仍由个股完成。变化阶段核相同原计划。普通股正文与精简版同改，模板只交叉引用。共享 R6 待专项决定后再评估事件记录。当天[执行更新](../../maintenance/2026-12-13/investment-2026-12-13-execution-update-codex.md)已有反解、资产重叠、持有回报与事件时间复核，证据纠错无需再设同功能规则。

## 6. 不应过度反应、待复评、撤回与兼容影响

**保持不动的项目。** 现有估值与分流方法继续有效。77 份里，36 份可以按利润与倍数复算，41 份不适用该工具，不能由此估计总体准确率。同期新增 215 条预测。仅 1 条既往预测完成对账，[招行 DSH 第 308 行](../../companies/2026-12-11/SH-600036/investment-600036-2026-12-11-research-dsh.md)每股 1.0428 元、事前比较值 1.0434 元、[分配方案](https://static.cninfo.com.cn/finalpage/2026-12-05/1225709900.PDF) 1.0430 元。方案、实收及长期回报分别核。尚无可据以调参的成熟收益、回撤或机会成本样本。

**已完成的三项。** 依照[原季度复核](evidence/investment-2026-12-13-quarterly-review-r2.md)，仅保留以下问题已回答的结论。配对哈希见第 7 节。

|原编号|完成凭证|保留的独立问题|
|---|---|---|
|#7 腾讯|11 月 22 日 [研报](../../companies/2026-11-22/HK-00700/investment-00700-2026-11-22-research-codex.md)及[价格文件](../../companies/2026-11-22/HK-00700/investment-00700-2026-11-22-price-map-codex.json)|预付、现金和分配已拆分，后续现金及追加另核|
|#8 阿里|12 月 11 日 [研报](../../companies/2026-12-11/HK-09988/investment-09988-2026-12-11-research-codex.md)及[价格文件](../../companies/2026-12-11/HK-09988/investment-09988-2026-12-11-price-map-codex.json)|季度及半年现金、预收和投入已拆分，#11、#40 未完成|
|#9 小米|12 月 9 日 [研报](../../companies/2026-12-09/HK-01810/investment-01810-2026-12-09-research-codex.md)及[价格文件](../../companies/2026-12-09/HK-01810/investment-01810-2026-12-09-price-map-codex.json)|公告后现金、稀释、持有已查。#13、#25、#30、#33、#35 继续。另一生成端反解另核|

**继续与新增建议。** 原 39 项逐条保留，未取消、未新增完成。云顶币种并入 #14，键凯和美的时间映射分别补 #22、#23。新增建议仅含中芯 DSH 的模型和适用性、小米 DSH 的反解、招行 DSH 的监管口径三项。另给招行和小米各一项事件前筛查，尚未认定实质暴露。比亚迪先核旧计划再判是否存在新触发。以上均未写入调度。其他分歧按第 4 节回查，不能仅凭跨端不一致新增强制任务。

**撤回边界。** 继承 r2 的六项历史撤回，含非农与失业率的旧 October 期间标签，范围按原记录。本轮仅建议撤回第 4.3、5.1 节所指的错误语句及其直接推断，保留公告原件、正式报告和独立证据。原 44 项判断按各自时点留档。规则表第 22 项日历随时间变化，凌晨记录仍有效。r3 不替换任何已采纳交接，不改冻结批次、不重置冷却、不写价格或账户。

**复现与限制。** 从仓库根运行 `python3 research/investment/weekly/2026-12-13/evidence/investment-2026-12-13-calibration-r3.py`，需要本地公司档案、冻结包、回执及当前工作区复核脚本。两次输出逐字节相同。[结果](evidence/investment-2026-12-13-calibration-r3.json)含批次、分组、时钟、原模型和各年现金流。框架结构检查通过。默认 Python 环境中第三方同名 tests 包导致三个模块导入失败，隔离站点包后运行 `python3 -S -m unittest discover -s tests -p 'test_investment_*.py' -v`，97 项通过。未跑全仓测试、实时行情 API 或全池重估，结果只支持本次复核范围。

## 7. 结构化输出

原记录保留 r2 序号、日期和来源，新增建议单列，避免混入已采纳待办。建议纠错的触发日为原报告正式回执的北京日期，事件前筛查以入窗日计。下方每行均可按 YAML 读取。

<details>
<summary>展开七变量、规则状态、逐项待办与完成凭证</summary>

```yaml
MAINTENANCE_CLASSIFICATION: {"state_refresh": true, "evidence_correction": true, "method_change": true}
FRAMEWORK_UPDATE_DECISION: {"update_needed": "yes", "update_level": "light", "decision_reason": "仅建议明确普通股混合供应商对未兑现 AI 算力收益的依赖判据。R6 另列专项。", "status": "proposed"}
SOURCE_HANDOFF: {"path": "research/investment/weekly/2026-12-13/investment-2026-12-13-handoff-r2.json", "sha256": "4695bbbea53b74b70ac08a071a414a88c59ea837c19f737a2e95d9868a831a7b", "index_base": 1, "supersedes": null}
KEY_VARIABLE_CHANGES:
  - {"variable": "MAIN_CONTRADICTION", "kind": "state_refresh", "importance_level": "重要", "research_meaning": "提价与回款能否覆盖成本和偿债"}
  - {"variable": "DOMINANT_RETURN_DRIVERS", "kind": "state_refresh", "importance_level": "轻微", "research_meaning": "按预算与履约核实政策和海外重估"}
  - {"variable": "KEY_CONSTRAINTS", "kind": "state_refresh", "importance_level": "重要", "research_meaning": "按币种、期限、净敞口和合同调价复核"}
  - {"variable": "PRIORITY_MECHANISMS", "kind": "state_refresh", "importance_level": "无变化", "research_meaning": "六类研究优先级及原有权重不变"}
  - {"variable": "FRAGILE_NARRATIVE", "kind": "state_refresh", "importance_level": "轻微", "research_meaning": "政策意图不能直接兑现利润及倍数"}
  - {"variable": "TOP_MISTAKE_TO_AVOID", "kind": "state_refresh", "importance_level": "轻微", "research_meaning": "统一税、分母和权益口径，同一损失只计一次"}
  - {"variable": "PRECHECK_ITEMS", "kind": "state_refresh", "importance_level": "轻微", "research_meaning": "许可与回收、临床与分配、紧缩与修复及基准"}
UPDATE_FOCUS:
  - {"rule_id": "R8", "kind": "method_change", "scope": "non_dividend", "status": "proposed", "definition": "见 §5.1。明确依赖或去增量后原计划失效则适用，其余按 C1，保留先行归类与原三项合取。"}
SEPARATE_REVIEW:
  - {"rule_id": "R6", "kind": "method_change", "status": "proposed", "scope": "待单独授权的专项复评", "definition": "见 §5.2。按首个独立传导的决定或生效事件识别，48 小时不改。"}
DO_NOT_OVERREACT_ITEMS:
  - "缺口不判通过或解除"
  - "不以跨端分歧率、单次预测或短期市场表现拟合参数"
  - "不改红利方法和 C0"
  - "持有复评不等于退出"
  - "隔离结果不计正式完成"
RULE_EVALUATIONS:
  - {"source_position": 1, "rule_id": "UST10Y/historical-review-open", "rule_status": "adopted", "as_of": "2026-10-25", "trigger_date": "2026-10-09", "result": "triggered", "affected_objects": ["all"]}
  - {"source_position": 2, "rule_id": "R6/S5548-named-exposure", "rule_status": "adopted", "as_of": "2026-10-25", "trigger_date": "2026-09-24", "result": "triggered", "affected_objects": ["SZ-300308", "SZ-300502"]}
  - {"source_position": 3, "rule_id": "Precheck2/Hengrui-settlement", "rule_status": "adopted", "as_of": "2026-10-25", "trigger_date": "2026-09-29", "result": "triggered", "affected_objects": ["SH-600276", "HK-01276"]}
  - {"source_position": 4, "rule_id": "Precheck2/Akeso-income-attribution", "rule_status": "adopted", "as_of": "2026-10-25", "trigger_date": "2026-10-05", "result": "triggered", "affected_objects": ["HK-09926"]}
  - {"source_position": 5, "rule_id": "UST10Y/rolling-five-gt5-in-week", "rule_status": "adopted", "as_of": "2026-11-22", "result": "triggered", "affected_objects": ["all"]}
  - {"source_position": 6, "rule_id": "R6/Akeso-ivonescimab-US-CRL", "rule_status": "adopted", "as_of": "2026-11-22", "result": "triggered", "affected_objects": ["HK-09926"]}
  - {"source_position": 7, "rule_id": "R6/Tencent-Q3-cash", "rule_status": "adopted", "as_of": "2026-11-22", "result": "triggered", "affected_objects": ["HK-00700"]}
  - {"source_position": 8, "rule_id": "R6/Alibaba-SepQ-cash", "rule_status": "adopted", "as_of": "2026-11-22", "result": "triggered", "affected_objects": ["HK-09988"]}
  - {"source_position": 9, "rule_id": "R6/Xiaomi-Q3-post-event", "rule_status": "adopted", "as_of": "2026-11-29", "result": "triggered", "affected_objects": ["HK-01810"]}
  - {"source_position": 10, "rule_id": "R6/Akeso-HARMONi3-squamous", "rule_status": "adopted", "as_of": "2026-12-06", "trigger_date": "2026-11-30", "result": "triggered", "affected_objects": ["HK-09926"]}
  - {"source_position": 11, "rule_id": "R6/Alibaba-BIS-remote-access-FAQ", "rule_status": "adopted", "as_of": "2026-12-06", "trigger_date": "2026-12-01", "result": "triggered", "affected_objects": ["HK-09988"]}
  - {"source_position": 12, "rule_id": "D5/deepening", "rule_status": "adopted", "as_of": "2026-12-13", "trigger_date": "2026-12-11", "result": "triggered", "affected_objects": ["A"]}
  - {"source_position": 13, "rule_id": "R21/repair-exit", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A"]}
  - {"source_position": 14, "rule_id": "D5/original-rebuild", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A"]}
  - {"source_position": 15, "rule_id": "UST10Y/latest-five-gt5", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A", "HK"]}
  - {"source_position": 16, "rule_id": "UST30Y/new-high", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A", "HK"]}
  - {"source_position": 17, "rule_id": "R2/FOMC-release", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A", "HK"]}
  - {"source_position": 18, "rule_id": "R2/CPI-gt4", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A", "HK"]}
  - {"source_position": 19, "rule_id": "R3/R18-earnings-offset", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"source_position": 20, "rule_id": "R20/domestic-release", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A", "HK"]}
  - {"source_position": 21, "rule_id": "R20/November-pair", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"source_position": 22, "rule_id": "R6/Dec15-NBS-prewindow", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A", "HK"]}
  - {"source_position": 23, "rule_id": "R14/new-threshold", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"source_position": 24, "rule_id": "R17/gold-dollar", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"source_position": 25, "rule_id": "R19/policy-second-link", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"source_position": 26, "rule_id": "R7/capex-and-orders", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"source_position": 27, "rule_id": "R6/S5548-new-action", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"source_position": 28, "rule_id": "R6/CMB-residual-controls", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["SH-600036"]}
  - {"source_position": 29, "rule_id": "R22", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"source_position": 30, "rule_id": "C0/route-invalidated", "rule_status": "adopted", "as_of": "2026-12-13", "result": "not_triggered", "affected_objects": ["A", "HK"]}
  - {"source_position": 31, "rule_id": "VALUATION/4.1A-dividend", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"source_position": 32, "rule_id": "VALUATION/4.1BCD-capital-dcf", "rule_status": "adopted", "as_of": "2026-12-13", "result": "unknown", "affected_objects": ["A", "HK"]}
  - {"source_position": 33, "rule_id": "EMPLOYMENT/October-period-labels", "rule_status": "adopted", "as_of": "2026-12-13", "result": "invalidated", "affected_objects": ["A", "HK"]}
  - {"source_position": 34, "rule_id": "R6/FOMC-SEP-outcome", "rule_status": "adopted", "as_of": "2026-12-13", "trigger_date": "2026-12-10", "result": "triggered", "affected_objects": ["HK-00941", "HK-01810", "HK-01952", "HK-02513", "HK-06886", "SH-600900", "SH-600938", "SH-601717", "SH-601877", "SH-605499", "SH-688356", "SZ-000333", "SZ-300750"]}
  - {"source_position": 35, "rule_id": "R6/CN-Nov-price-release", "rule_status": "adopted", "as_of": "2026-12-13", "trigger_date": "2026-12-09", "result": "triggered", "affected_objects": ["HK-01810", "HK-02513", "HK-06886", "SH-600938", "SH-601877"]}
  - {"source_position": 36, "rule_id": "R6/US-Nov-CPI-release", "rule_status": "adopted", "as_of": "2026-12-13", "trigger_date": "2026-12-10", "result": "triggered", "affected_objects": ["HK-01810", "HK-02513", "SH-601877"]}
  - {"source_position": 37, "rule_id": "UST10Y/rolling-five-gt5", "rule_status": "adopted", "as_of": "2026-12-13", "trigger_date": "2026-12-07", "result": "triggered", "affected_objects": ["HK-01810", "HK-02513"]}
  - {"source_position": 38, "rule_id": "UST10Y/rolling-five-gt5", "rule_status": "adopted", "as_of": "2026-12-13", "trigger_date": "2026-12-08", "result": "triggered", "affected_objects": ["HK-01810", "HK-02513"]}
  - {"source_position": 39, "rule_id": "R6/SCP001-maturity", "rule_status": "adopted", "as_of": "2026-12-13", "trigger_date": "2026-12-07", "result": "triggered", "affected_objects": ["SH-600900"]}
  - {"source_position": 40, "rule_id": "R6/Dongpeng-Q3-briefing", "rule_status": "adopted", "as_of": "2026-12-13", "trigger_date": "2026-12-09", "result": "triggered", "affected_objects": ["SH-605499"]}
  - {"source_position": 41, "rule_id": "R6/Unicom-Q3-briefing", "rule_status": "adopted", "as_of": "2026-12-13", "trigger_date": "2026-12-11", "result": "triggered", "affected_objects": ["SH-600050"]}
  - {"source_position": 42, "rule_id": "R6/NVIDIA-hearings", "rule_status": "adopted", "as_of": "2026-12-13", "trigger_date": "2026-12-01", "result": "triggered", "affected_objects": ["HK-09988"]}
  - {"source_position": 43, "rule_id": "R6/US-employment", "rule_status": "adopted", "as_of": "2026-12-13", "trigger_date": "2026-12-04", "result": "triggered", "affected_objects": ["SH-600036"]}
  - {"source_position": 44, "rule_id": "BUYBACK_CAPITAL", "rule_status": "adopted", "as_of": "2026-12-13", "trigger_date": "2026-12-12", "result": "triggered", "affected_objects": ["SZ-000333"]}
  - {"rule_id": "R6/Dec15-NBS-housing", "rule_status": "adopted", "kind": "state_refresh", "as_of": "2026-12-13T19:45:00+08:00", "scheduled_at": "2026-12-15T09:30:00+08:00", "phase": "in_window", "result": "unknown", "affected_objects": ["SH-600036"], "summary": "只确认时间，实质暴露与预案尚待核验。"}
  - {"rule_id": "R6/Dec15-NBS-retail", "rule_status": "adopted", "kind": "state_refresh", "as_of": "2026-12-13T19:45:00+08:00", "scheduled_at": "2026-12-15T10:00:00+08:00", "phase": "in_window", "result": "unknown", "affected_objects": ["HK-01810"], "summary": "只确认时间，实质暴露与预案尚待核验。"}
PENDING_COMPANY_REVIEWS:
  - {"source_position": 1, "company": "SZ-300308", "trigger_id": "R6/S5548-named-exposure", "trigger_date": "2026-09-24", "identified_at": "2026-10-18", "evidence_cutoff": "2026-10-25", "status": "pending", "finding": "no_verified_pair", "hypothesis_and_next_check": "未找到本证券可核验的正式研究配对，无法判断美国提案对具名客户的适用性。核立法记录、客户范围、订单交付与可替代供货，再核可归属收入。"}
  - {"source_position": 2, "company": "SZ-300502", "trigger_id": "R6/S5548-named-exposure", "trigger_date": "2026-09-24", "identified_at": "2026-10-18", "evidence_cutoff": "2026-10-25", "status": "pending", "finding": "no_verified_pair", "hypothesis_and_next_check": "本证券缺独立配对，不能由同业报告代替具名客户和产品的核实。核立法进度、客户合同、出货和订单替代，按该证券重估暴露。"}
  - {"source_position": 3, "company": "SH-600276", "trigger_id": "Precheck2/Hengrui-settlement", "trigger_date": "2026-09-29", "identified_at": "2026-10-18", "evidence_cutoff": "2026-10-25", "status": "pending", "finding": "method_review_required", "hypothesis_and_next_check": "恒瑞 A 股 11/19 复核区分诺和 HRS-1596 与 BMS，仍无诺和交割、实际收款及收入确认凭证。查后续 HSR、交割或结算公告及财报附注，逐笔核对三项，另审方法兼容。"}
  - {"source_position": 4, "company": "HK-01276", "trigger_id": "Precheck2/Hengrui-settlement", "trigger_date": "2026-09-29", "identified_at": "2026-10-18", "evidence_cutoff": "2026-10-25", "status": "pending", "finding": "method_review_required", "hypothesis_and_next_check": "H 股 11/24 报告仍将诺和首付置于条件情景，不能把既有 BMS 款项视为诺和结算。按 H 股报告口径复核监管条件、交割、收款及收入确认，另审方法兼容。"}
  - {"source_position": 5, "company": "HK-09926", "trigger_id": "Precheck2/Akeso-income-attribution", "trigger_date": "2026-10-05", "identified_at": "2026-10-18", "evidence_cutoff": "2026-10-25", "status": "pending", "finding": "no_verified_pair", "hypothesis_and_next_check": "原交接区分 Summit 收款和康方自身权益，本地缺本证券具名正式配对。核实际收款主体、协议分成、里程碑条件和康方入账。"}
  - {"source_position": 6, "company": "HK-09926", "trigger_id": "R6/Akeso-ivonescimab-US-CRL", "trigger_date": "2026-11-16", "identified_at": "2026-11-22", "evidence_cutoff": "2026-11-22", "status": "pending", "finding": "no_verified_pair", "hypothesis_and_next_check": "未检出公司配对覆盖美国限定适应症监管回复，不能由其他适应症结果代替。核新试验要求、注册时点、合作权益及现金流影响。"}
  - {"source_position": 10, "company": "HK-09926", "trigger_id": "R6/Akeso-HARMONi3-squamous", "trigger_date": "2026-11-30", "identified_at": "2026-12-06", "evidence_cutoff": "2026-12-06", "status": "pending", "finding": "no_verified_pair", "hypothesis_and_next_check": "没有具名公司配对核实肺鳞癌试验。原记录所述 PFS 积极不能替代 OS、安全性和注册判断。检查 OS 更新、安全性、注册路径与商业化权益，独立于此前美国回复。"}
  - {"source_position": 11, "company": "HK-09988", "trigger_id": "R6/Alibaba-BIS-remote-access-FAQ", "trigger_date": "2026-12-01", "identified_at": "2026-12-06", "evidence_cutoff": "2026-12-06", "status": "pending", "finding": "method_review_required", "hypothesis_and_next_check": "阿里报告列远程算力限制、Apex 和在途出货，尚不足以逐合同区分 FAQ 的既有与新增远程服务授权，交付能力与回款仍缺证。核 12/1 FAQ 适用对象、存量合同期限、新服务许可、替代成本和履约现金。与季度现金、国会询问独立。"}
  - {"source_position": 12, "company": "HK-00941", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。会议声明和经济预测需与本证券的“港元必要回报、人民币派息换汇与现金覆盖”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。取得会议声明、SEP、发布会和港元利率/汇率的实际变化，核必要回报、相对分配及无降息现金支撑，逐股完成事后复评。按冻结原条款核未加息且官方证据支持紧缩路径回撤的解除路径，残余另留。"}
  - {"source_position": 13, "company": "HK-01810", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。会议声明和经济预测需与本证券的“港元折现、美元融资及远期研发回收”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。读取正式声明、SEP与发布会，核路径、长端利率和无降息/加息情景下的倍数与回收期，依R2/R3/R18保留盈利对冲例外，完成小米影响判断。"}
  - {"source_position": 14, "company": "HK-01952", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。会议声明和经济预测需与本证券的“并购贷款重定价、偿付和药品现金流久期”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。先核美联储正式利率决议及SEP/点阵图，再据正式路径重算融资成本、现金生存性、估值和持有回报，并完成公司事件后复评。", "proposed_supplement": "查美元并购借款余额、重定价及净对冲，撤回人民币单币种断言。"}
  - {"source_position": 15, "company": "HK-02513", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。会议声明和经济预测需与本证券的“美元到期融资、算力投入和经营回款”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。核对决议、预测路径与长端变动，结合实际本金和资金用途重估偿付与现金流现值，完成本实例事后复评。"}
  - {"source_position": 16, "company": "HK-06886", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。会议声明和经济预测需与本证券的“境外票据滚续及跨境资产重定价”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。核实际利率、SEP、发布会和市场曲线，并结合境外滚续及金融资产重估完成公司复评。"}
  - {"source_position": 17, "company": "SH-600900", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。会议声明和经济预测需与本证券的“水电长现金流、浮息债务与偿债压力”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。取得12月决议、正式SEP及发布会的实际利率路径，按再紧缩、维持鹰派、路径回撤分别复核公司折现/倍数、浮息/再融资与偿债现金影响，记录明确的会后判断。未召开、结果发布时间已过或单独维持利率均不构成解除。"}
  - {"source_position": 18, "company": "SH-600938", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。会议声明和经济预测需与本证券的“美元油价、上游现金和股息必要回报”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。读取实际声明、SEP及发布会，按§4两种路径完成公司与现金复评，再核其余独立约束。"}
  - {"source_position": 19, "company": "SH-601717", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。会议声明和经济预测需与本证券的“设备业务汇兑、资本成本及普通股可得现金”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。发布后读声明、SEP及沟通，按利率及汇率实际变化、外币和浮息敞口复算公司融资成本、分配覆盖及原价值假设。紧缩或汇兑风险仍在则维持限制。公司复核支持解除后仅解除本条；其他独立约束继续逐项复核。"}
  - {"source_position": 20, "company": "SH-601877", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。会议声明和经济预测需与本证券的“项目融资、租赁滚续及授信到期”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。取得正式决定和路径，对照前次并核公司借款币种、重定价与资金覆盖，完成该事件影响及压力复评。"}
  - {"source_position": 21, "company": "SH-605499", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。会议声明和经济预测需与本证券的“长久期股利折现及必要回报”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。取得正式声明、SEP与发布会，核政策路径、国债和人民币股权必要回报的具体传导，更新股利折现敏感性并完成逐股复评。市场预期不能替代实际结果。"}
  - {"source_position": 22, "company": "SH-688356", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。会议声明和经济预测需与本证券的“长期经营现金流折现与汇率”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。在本次货币政策窗口落地后读Fed正式决议、发布会与SEP，按无降息或更紧及路径回撤两种情景核本股现金流、折现率和可达性，完成实际影响复评；若证伪按原规则收紧。通过仅解除本事件。", "proposed_supplement": "区分闭门讨论与决议，核文字限制与记录差异。"}
  - {"source_position": 23, "company": "SZ-000333", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。会议声明和经济预测需与本证券的“境外收入、汇兑、可转债再融资”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。货币政策声明、SEP及发布会实际落地，复核美元/利率、对冲净敞口及融资成本对本股两价、持有与cap影响，形成公司层事后判断。仅过窗不可解除。", "proposed_supplement": "核独立事件时点及海外传导，不合并温度和 R4。"}
  - {"source_position": 24, "company": "SZ-300750", "trigger_id": "R6/FOMC-SEP-outcome", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。会议声明和经济预测需与本证券的“海外项目融资、订单久期与投入回收”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。取得12/8–9决议、点阵图和发布会，核正式利率及路径、美国长债CMT和公司海外客户投产/交付/收款与估值敏感性，按该结果完成逐股事后复评。后续美国CPI窗口和其他Gate独立满足。"}
  - {"source_position": 25, "company": "HK-01810", "trigger_id": "R6/CN-Nov-price-release", "trigger_date": "2026-12-09", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。国内物价披露需与本证券的“耐用品售价、库存与零部件成本”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。读取11月出厂、购进及材料分项与消费品终端价格，核剪刀差、产品结构、付款/库存对小米的传导，更新毛利、现金或说明既有情景已覆盖，再解除本事件。"}
  - {"source_position": 26, "company": "HK-02513", "trigger_id": "R6/CN-Nov-price-release", "trigger_date": "2026-12-09", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。国内物价披露需与本证券的“算力合同成本与客户预算”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。对照CPI/PPI正式结构、算力合同及客户预算/收款，完成逐股事后评估；或以可核实公司证据证明无实质暴露。"}
  - {"source_position": 27, "company": "HK-06886", "trigger_id": "R6/CN-Nov-price-release", "trigger_date": "2026-12-09", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。国内物价披露需与本证券的“信用对手、金融投资与资金成本”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。取得当期CPI、出厂/购进价格，按公司投资组合、信用与融资路径完成事后复评。"}
  - {"source_position": 28, "company": "SH-600938", "trigger_id": "R6/CN-Nov-price-release", "trigger_date": "2026-12-09", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。国内物价披露需与本证券的“油价与购进成本的分子、分母传递”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。核实际购进与出厂价差以及气量价和实际成本传导，按两种情景完成逐股事后复评。"}
  - {"source_position": 29, "company": "SH-601877", "trigger_id": "R6/CN-Nov-price-release", "trigger_date": "2026-12-09", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。国内物价披露需与本证券的“材料采购、售价结算和收付时点”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。查国家统计局出厂/购进同月读数及公司采购、售价与收付时点，完成对归母率与现金缺口的本次复评。"}
  - {"source_position": 30, "company": "HK-01810", "trigger_id": "R6/US-Nov-CPI-release", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。美国通胀披露需与本证券的“利率压缩与盈利对冲”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。读取BLS实际总体、核心同比环比及持续性，核同期利率、港股估值与小米盈利对冲，完成与FOMC独立的本事件裁决。"}
  - {"source_position": 31, "company": "HK-02513", "trigger_id": "R6/US-Nov-CPI-release", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。美国通胀披露需与本证券的“2027到期融资、利率路径与偿付”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。取得11月CPI正式总/核心及同比基数、对照利率与再融资影响后完成逐股事后复评；不得与议息互相代替。"}
  - {"source_position": 32, "company": "SH-601877", "trigger_id": "R6/US-Nov-CPI-release", "trigger_date": "2026-12-10", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "已核原报告的事件前限制。美国通胀披露需与本证券的“项目融资与无降息倍数压力”逐项对应，尚无估值日期覆盖 12/13 的正式后续配对。补有日期的事后复核或新配对。核本期实际总CPI与核心读数，结合FOMC结果检验股票估值对降息依赖和公司融资影响；独立FOMC限制另核。"}
  - {"source_position": 33, "company": "HK-01810", "trigger_id": "UST10Y/rolling-five-gt5", "trigger_date": "2026-12-07", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "小米原报告逐日列出截至 12/7 的五日窗口，十年债读数进入再紧缩判断，未覆盖交接所需的全部后续证据。保留本窗原文定位，补核再投资回报、无降息和进一步紧缩下的资本化倍数。"}
  - {"source_position": 34, "company": "HK-02513", "trigger_id": "UST10Y/rolling-five-gt5", "trigger_date": "2026-12-07", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "智谱原报告列截至 12/7 的五日读数与长期现值压力。该窗口有研究线索，仍缺截至交接证据日的定向复核。按该窗口核查美元负债偿付及权益久期，另查下一窗口。"}
  - {"source_position": 35, "company": "HK-01810", "trigger_id": "UST10Y/rolling-five-gt5", "trigger_date": "2026-12-08", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "小米原报告列举的是截至 12/7 的五个交易日。原报告使用 12/9 日期不足以证明核完 12/8 新窗口。独立核截至 12/8 的五日序列与小米对应现金回收和资本化假设。"}
  - {"source_position": 36, "company": "HK-02513", "trigger_id": "UST10Y/rolling-five-gt5", "trigger_date": "2026-12-08", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "智谱原文提到 12/8 行更新时间，列出的五日序列截止 12/7。两窗不能合并计为完成。独立核至 12/8 的五日序列、算力投入回收及到期美元偿付影响。"}
  - {"source_position": 37, "company": "SH-600900", "trigger_id": "R6/SCP001-maturity", "trigger_date": "2026-12-07", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "长江电力已列到期安排，原控制仍要求实际划付或注销凭证。核清算所或发行人实际本息支付、期后资金及滚续，不以到期公告替代。"}
  - {"source_position": 38, "company": "SH-605499", "trigger_id": "R6/Dongpeng-Q3-briefing", "trigger_date": "2026-12-09", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "东鹏原报告在说明会之前，原交接虽提及会后回复，未见达到截止日的逐股复核凭证。用会后问答核 PET 锁价比例和期限、费用、应收及分配覆盖。"}
  - {"source_position": 39, "company": "SH-600050", "trigger_id": "R6/Unicom-Q3-briefing", "trigger_date": "2026-12-11", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "联通原报告处于说明会前窗口，同日估值未回答会后实际问答问题。查实际召开及披露记录，核人员费用、应收回款和算力资本投入。"}
  - {"source_position": 40, "company": "HK-09988", "trigger_id": "R6/NVIDIA-hearings", "trigger_date": "2026-12-01", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "阿里已回读公开询问与证词。原命名控制仍缺发行人可交付容量、履约和本地替换路径。核客户审查及实际交付和回款影响，与 BIS 许可及季度现金分开。"}
  - {"source_position": 41, "company": "SH-600036", "trigger_id": "R6/US-employment", "trigger_date": "2026-12-04", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "招行原报告已核就业披露和政策方向，海外净融资、信用与套保影响仍缺公司证据。以实际曲线和外币敞口核损益、其他综合收益与资本影响，缺实数时查有依据的上界。"}
  - {"source_position": 42, "company": "SZ-000333", "trigger_id": "BUYBACK_CAPITAL", "trigger_date": "2026-12-12", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13", "status": "pending", "finding": "dated_reassessment_required", "hypothesis_and_next_check": "美的原报告在注销披露前已扣库存，BUYBACK_CAPITAL 见监控文字，未识别同名约束。按注销登记、月报和现金核股本差额、转换、激励及分配权利，避免库存和注销重复扣减。"}
PROPOSED_COMPANY_REVIEWS:
  - {"company": "SH-688981", "trigger_id": "evidence_correction/DCF-AI", "trigger_date": "2026-12-12", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13T19:45:00+08:00", "status": "proposed", "source": {"path": "research/investment/companies/2026-12-11/SH-688981/investment-688981-2026-12-11-research-dsh.md", "sha256": "9da73d59504575a0536029439ff08003a263b803b2b52bac9e517f3864c0b3af"}, "source_lines": "192、195、213、229、312", "hypothesis_and_next_check": "复核股份、资本公积及分年增速，查分用途合同与回款后检验原计划。"}
  - {"company": "HK-01810", "trigger_id": "evidence_correction/PE-tax", "trigger_date": "2026-12-09", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13T19:45:00+08:00", "status": "proposed", "source": {"path": "research/investment/companies/2026-12-09/HK-01810/investment-01810-2026-12-09-research-dsh.md", "sha256": "3a4eaf005654d3227cfb8ee6aba4f22082a9ca8805eb0ad4331ca90d8954d2b4"}, "source_lines": "483–484、1403", "hypothesis_and_next_check": "用税后利润回代 24.96 港元，核终端经营兑现与持有路径。"}
  - {"company": "SH-600036", "trigger_id": "evidence_correction/CET1", "trigger_date": "2026-12-11", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13T19:45:00+08:00", "status": "proposed", "source": {"path": "research/investment/companies/2026-12-11/SH-600036/investment-600036-2026-12-11-research-dsh.md", "sha256": "35cea64024b5f75c8dcff1f8c64234b527ad01eb58fb0b98679309662455e025"}, "source_lines": "124、1281、1335、1369", "hypothesis_and_next_check": "按三季报资本层级与原退出预案区分监管和内部安全线。"}
PREWINDOW_SCREEN_ONLY:
  - {"company": "SH-600036", "trigger_id": "R6/Dec15-NBS-housing", "trigger_date": "2026-12-13", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13T19:45:00+08:00", "status": "proposed", "hypothesis_and_next_check": "核按揭与抵押品，12 月 15 日披露后对比预案。"}
  - {"company": "HK-01810", "trigger_id": "R6/Dec15-NBS-retail", "trigger_date": "2026-12-13", "identified_at": "2026-12-13", "evidence_cutoff": "2026-12-13T19:45:00+08:00", "status": "proposed", "hypothesis_and_next_check": "核手机汽车销量和渠道暴露，12 月 15 日披露后对比预案。"}
COMPLETION_EVIDENCE:
  - {"source_position": 7, "company": "HK-00700", "trigger_id": "R6/Tencent-Q3-cash", "trigger_date": "2026-11-18", "identified_at": "2026-11-22", "evidence_cutoff": "2026-11-22", "status": "completed", "completed_on": "2026-12-13", "batch_id": "0ee6d5352bd94962ae358d7acad86c2f", "completion": {"report": {"path": "research/investment/companies/2026-11-22/HK-00700/investment-00700-2026-11-22-research-codex.md", "sha256": "854e38cc762b8453f19e9e69c5679872c54ca09cc460f3086ac55694c22c95c0", "as_of": "2026-11-22"}, "price_map": {"path": "research/investment/companies/2026-11-22/HK-00700/investment-00700-2026-11-22-price-map-codex.json", "sha256": "9c9e4b4840c5fde387a9e98765e56e8a438699e0cca58272626da9601f8a07c3", "as_of": "2026-11-22"}}, "current_followup": "腾讯预付、实际现金及分配缺口已拆分，后续现金恢复和追加约束保留。"}
  - {"source_position": 8, "company": "HK-09988", "trigger_id": "R6/Alibaba-SepQ-cash", "trigger_date": "2026-11-19", "identified_at": "2026-11-22", "evidence_cutoff": "2026-11-22", "status": "completed", "completed_on": "2026-12-13", "batch_id": "a685fdd928ed4dceb3f237dd438197b7", "completion": {"report": {"path": "research/investment/companies/2026-12-11/HK-09988/investment-09988-2026-12-11-research-codex.md", "sha256": "125247f518baf15ad7e0bf1782c22a6b482a941c57e3e313c38dee7d52120da5", "as_of": "2026-12-11"}, "price_map": {"path": "research/investment/companies/2026-12-11/HK-09988/investment-09988-2026-12-11-price-map-codex.json", "sha256": "46939710131adcba10055ce2b4f2d41118f59f9a68555f9aa07cb4f28553c2c3", "as_of": "2026-12-11"}}, "current_followup": "阿里当季与半年现金、云预收及投入已拆分，长期回款与许可仍需跟踪。"}
  - {"source_position": 9, "company": "HK-01810", "trigger_id": "R6/Xiaomi-Q3-post-event", "trigger_date": "2026-11-24", "identified_at": "2026-11-29", "evidence_cutoff": "2026-11-29", "status": "completed", "completed_on": "2026-12-13", "batch_id": "048b6da020204b398c53291ba9c14880", "completion": {"report": {"path": "research/investment/companies/2026-12-09/HK-01810/investment-01810-2026-12-09-research-codex.md", "sha256": "e054dc385723ec8872916e25d7003764dea733e3f36d7f4f9bf9ca199302c8a5", "as_of": "2026-12-09"}, "price_map": {"path": "research/investment/companies/2026-12-09/HK-01810/investment-01810-2026-12-09-price-map-codex.json", "sha256": "94729e4f6f3c7e6fb0fcbaa848c1a4a9beac7c67f17c0b786d63451448d676c0", "as_of": "2026-12-09"}}, "current_followup": "小米公告后现金、稀释及持有回报已重核，现金修复与五项宏观复评独立保留。"}
WITHDRAWN_SOURCES:
  - {"path": "research/investment/weekly/2026-10-11/investment-2026-10-11-change-decision.md", "sha256": "06b59f529cf18cbfe55c08dffe10ca99ecb8c75ed5fbba6678e43fe681b2187a"}
  - {"path": "research/investment/weekly/2026-11-01/investment-2026-11-01-handoff.json", "sha256": "fda43aaf255b7923a81eac8be8f70579b8011b09ab0c9c091de07d283b7fe08b"}
  - {"path": "research/investment/weekly/2026-11-06/investment-2026-11-06-handoff-r2.json", "sha256": "55cb5e344a07d90e3582a607e1e1d204570f1760e46ea3b7fcbae54b2cb489b4"}
  - {"path": "research/investment/weekly/2026-11-06/investment-2026-11-06-handoff-r3.json", "sha256": "1bcfb1598deadff205fbf0ba42b6b0c494339690b9d89a0e3b33ddc4ddc01d6c"}
  - {"path": "research/investment/weekly/2026-12-13/evidence/withdrawn/us_nonfarm_payroll_change-old-period.json", "sha256": "fb194d79e249eb3c7b6148585ac00eeb3dee40a449cf9e314a454406522a549e", "as_of": "2026-12-06", "scope": "仅撤回 #81 合入后两份观测中 us_nonfarm_payroll_change 的 October period 标签，目标是两个相同的原对象字节片段。不得用作10月证据。", "origin_commit": "c3da5b5fdcbe3d579fdffebaaac8061c7296498a", "observation_id": "us_nonfarm_payroll_change"}
  - {"path": "research/investment/weekly/2026-12-13/evidence/withdrawn/us_unemployment_rate-old-period.json", "sha256": "496a04be1e2eac0589c2f37dc8d30f1e7601c18e1cb4b4338c38f2edef0cd034", "as_of": "2026-12-06", "scope": "仅撤回 #81 合入后两份观测中 us_unemployment_rate 的 October period 标签，目标是两个相同的原对象字节片段。不得用作10月证据。", "origin_commit": "c3da5b5fdcbe3d579fdffebaaac8061c7296498a", "observation_id": "us_unemployment_rate"}
PROPOSED_STATEMENT_WITHDRAWALS:
  - {"company": "HK-01952", "report": "research/investment/companies/2026-12-08/HK-01952/investment-01952-2026-12-08-research-dsh.md", "scope": "119、190、628 行的人民币单币种及无融资传导依据，接续 #14", "kind": "evidence_correction"}
  - {"company": "SH-688981", "report": "research/investment/companies/2026-12-11/SH-688981/investment-688981-2026-12-11-research-dsh.md", "scope": "错误股份和资本公积单位，单年与全期冲击等同及由此证明原计划独立的推论", "kind": "evidence_correction"}
  - {"company": "HK-01810", "report": "research/investment/companies/2026-12-09/HK-01810/investment-01810-2026-12-09-research-dsh.md", "scope": "税前分母推导的 1.58 与 23.6 倍", "kind": "evidence_correction"}
  - {"company": "SH-600036", "report": "research/investment/companies/2026-12-11/SH-600036/investment-600036-2026-12-11-research-dsh.md", "scope": "11.25% 属于核心一级资本监管最低要求的标签", "kind": "evidence_correction"}
```

</details>
