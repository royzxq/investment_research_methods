# 个股调研框架更新结果 · 共享 v15

2026 年 12 月 22 日（上海） · 本地正式采纳 · Codex

## 1　更新结论

经用户授权，本地在现有持仓版 v14 上启用共享 v15，包含前一轮数字核对和本轮 T1 文字核对。上次与周更档案绑定的版本为 v13。此次属于方法变更。沿用[上轮周更取证](../2026-12-20/investment-2026-12-20-market-research.md)及[变化判断](../2026-12-20/investment-2026-12-20-change-decision.md)，证据截止仍为 2026-12-20T02:00:00+08:00。未刷新行情或重做市场判断，未改写任何原报告。

## 2　受影响模块

- 普通及红利正文、两套精简版、共享 §6.1 与 §6.4、红利报告模板和两轨操作说明同步。HD3、HD4A 保留原有分配覆盖约束。AI 和创新药补充模板保持原样。
- 新准备的 Codex、Grok、DSH 任务和手工复核使用同一方法。Grok 以本端冻结输入在提交前做完整组装，重试核对原输入和校验文件。自动预检、正式交付与独立 T1 实质审核分别记录。单个阶段通过仅表明该阶段的检查通过。
- 已有持仓交付功能保留，来自独立提交 b88e69d。历史持仓版 v14 与数字复核版 v14 分别按冻结标记执行。旧 v15 试跑未冻结持仓证明，重放不补取。新 v15 的版本名称以 -holding-v1 标明已有持仓核对，只有数值自洽和 T1 校验属于本次新增规则。
- 周度元研究需要同步。已更新[元研究](../../../../projects/meta_investment_analysis/INSTRUCTIONS.md)及[变化分析](../../../../projects/investment_change_analysis/INSTRUCTIONS.md)，逐期取证分派股本和资金留存。新披露改变判断时按原条件复评，纯文字纠错不视为新增经营事件，也不解除控制。

## 3　修改说明

分红基数、金额单位或同一留存差额的符号错误，会改变现金可得性与需要新证据的最早复评价。连续边界变动和报价跨档应分别判断。

1. 对照明确的同一费率、基准每股金额和同币种换算。已实施分配按当期参与股数或公告总额核对，不以最新股本替代。R14 仅作提及与实际缺证分开判断。
2. 两轨依冻结标记核同一数值主张。只就可定位的同笔现金及唯一对应路径核对留存去向和取整结果。返回明确冲突，由本端修订、完整复检并接受独立用途审核。 纯现金挪移按原币税与权益归属复算，反证沿用本端期限、最小单位和等号约定。人民币精度 0.01 元，港元精度 0.001 港元。恰等时 at 取该格，cross 取下一格。
3. 审查发现“并未从 S 扣除少派现金”等明确否定句会被误判。本版排除这些表述，并验证同段真实反向扣减仍会报错。独立审核提示补充区分前瞻盈利年度、期末估值时点和折现期数，措辞问题不自动改变报价。

## 4　判断边界

新准备的普通和红利个股研究及无旧冻结输入的手工研究。各端独立选择模型、现金分配、估值、折扣、期限、回报要求与 T1。 同一折扣的数字自相矛盾由原端核正。风险折扣的大小及是否超出估算区间只作并行诊断，原有剩余损失证据和算术要求保留。第三模型仍按 P1 分歧严格大于 15% 或 T1 分歧严格大于 20% 触发相应数值项，等号不触发，其他原因及替补路径不变。

- 正例　有据少派且股东权益仍保留、未计入其他价值的差额计入期末一次。中国核电反证取整为 3.31 元，基准保持 3.30 元，修正稿通过。
- 反例　将同一留存差额一处加回、一处扣除，或已跨档仍称取整后不变，原端核正。真实 R14 缺证不得因文中出现否定句而放行。
- 边界　已含于经营价值的不另计，另有用途或归属不明须单列依据或保留缺口。多路径未能唯一定位不猜配。风险折扣幅度只作诊断。

## 5　现行方法及接续

[采纳记录](investment-2026-12-22-handoff.json)与[不可变方法副本](evidence/investment-2026-12-22-handoff-methods/)接续 12 月 20 日 r5。58 项待复评、7 份撤回来源、5 项表述纠错和原始限制均保留。本机档案仍按既有来源要求核对。隔离回放不登记公司复评完成。

## 6　版本变更

本地基线 b88e69d1086d498cac82e66d0d7ead7888486027。从 stock-strategy-split-v5-common-v14-dcf-v4-ai-v1-pipeline-v1 到 stock-strategy-split-v5-common-v15-dcf-v4-ai-v1-pipeline-v1-holding-v1。每格第一行为文件 SHA-256，第二行为按仓库规则计算的方法指纹。

| 文件 | 原版 | 本版 |
|---|---|---|
| [investment_framework.md](../../../../framework/investment_framework.md) | ce2d6fc13ee14a13aeb11da6d90563caa7d6ddb5da3b4cbad5d639538c781e75<br>e1165badcdac232c9a25f62ae539d8313c476ef1a0f18da4f8dc2dd76fef7b62 | 7e1bc3f30591d8839beb6d9600360325a63d2551184fb4de8d5d2e6b1ab409d6<br>e4ad7e2771f60cc031d2b7d28ddf809caa9c09eb1adf1a4d19b6b4394b4b3910 |
| [investment_framework_compact.md](../../../../framework/investment_framework_compact.md) | 51290016a5e922c9b7f218276d0803a407910bfb0874b8360e2c99082fb34952<br>d5e9c13aba8af7617fc28faf59c03269a1229ffa5453b7ea98caa793c4e4108f | a5a4fe664b6683cca570d1149d2c9ffdbccee05ce2cb5a29b44b493c3bb8d65f<br>8ffa64e1ecbf18c60a84acd24f57dc66f3c6b69d55a59698231ba5bc245b8fa7 |
| [stock_research_common.md](../../../../framework/stock_research_common.md) | 394b6b778e60551aff3e586f3786fdee3284dc8632a024a96cd8dd94e9f53d4d<br>394b6b778e60551aff3e586f3786fdee3284dc8632a024a96cd8dd94e9f53d4d | 7b5f081c13da65a5aeb1048a0f75f899232e2605ec106f823b7b6c07dd13225c<br>7b5f081c13da65a5aeb1048a0f75f899232e2605ec106f823b7b6c07dd13225c |
| [dividend_framework.md](../../../../framework/dividend_framework.md) | f1d06c03cfca8d46a92f4302ef7bd97507ca7b677f5df9012f722eca8c95bc64<br>f1d06c03cfca8d46a92f4302ef7bd97507ca7b677f5df9012f722eca8c95bc64 | 17efccbf4d7573d2e3e222222be740a876abf5e260df5964a5dfa54473950daf<br>17efccbf4d7573d2e3e222222be740a876abf5e260df5964a5dfa54473950daf |
| [dividend_framework_compact.md](../../../../framework/dividend_framework_compact.md) | 6e436fc62663d9e9f8a2a7ec0640e0d44c555dfe3904129261284726ff9c34ad<br>6e436fc62663d9e9f8a2a7ec0640e0d44c555dfe3904129261284726ff9c34ad | 0900807e4860f2ce347d740422c4106c6ac9f7e4e119897e9fa9a104de697319<br>0900807e4860f2ce347d740422c4106c6ac9f7e4e119897e9fa9a104de697319 |
| [dividend_report_template.md](../../../../framework/dividend_report_template.md) | 0b2bfd3baad6c20fb97ae24153e9629ab5c2558ed08cb3ac468d98618e1ae4c5<br>0b2bfd3baad6c20fb97ae24153e9629ab5c2558ed08cb3ac468d98618e1ae4c5 | 1e07244db997e2f24f026af9526cb79b278311cd17139660f8ddd14856ac54e4<br>1e07244db997e2f24f026af9526cb79b278311cd17139660f8ddd14856ac54e4 |
| [ai_business_supplement.md](../../../../framework/ai_business_supplement.md) | 7506667cf95dbd0a0d7d1dbd88761cd13eee9293d7ce3d4aa7805441dfedcbe0<br>7506667cf95dbd0a0d7d1dbd88761cd13eee9293d7ce3d4aa7805441dfedcbe0 | 7506667cf95dbd0a0d7d1dbd88761cd13eee9293d7ce3d4aa7805441dfedcbe0<br>7506667cf95dbd0a0d7d1dbd88761cd13eee9293d7ce3d4aa7805441dfedcbe0 |
| [drug_pipeline_supplement.md](../../../../framework/drug_pipeline_supplement.md) | e98bcae26d48a6baf2871d574bd2273b95cc57201b54240235f4cd46f44849ca<br>e98bcae26d48a6baf2871d574bd2273b95cc57201b54240235f4cd46f44849ca | e98bcae26d48a6baf2871d574bd2273b95cc57201b54240235f4cd46f44849ca<br>e98bcae26d48a6baf2871d574bd2273b95cc57201b54240235f4cd46f44849ca |

## 7　核验和限制

按冻结输入离线重放迈瑞医疗和中国核电的四份报告及三份原草稿，识别迈瑞旧稿正文与路径两处冲突、中国核电首稿一处取整冲突，核电修正稿和两份 Codex 报告通过。上轮迈瑞 v15 实跑的四版草稿与正式报告另行复核，最终稿可逐字节重建。最早可见稿已写对留存方向，不能据此计算方向错误的一轮修正率。

以 12 月 21 日的九股请求验证新冻结和重试，覆盖四只普通股、五只红利股及三个研究端。复验 12 月 19 至 21 日三个旧批次共 75 个研究端输入。另核 12 月 22 日的持仓版 v14 已冻结批次共 27 个研究端输入和两次数字版 v14 隔离批次。未重新调用研究模型。程序无法识别所有自然语言表述，资金归属、独立损失与不明确的情景仍需实质审核。下次按真实交付核对分配实施、资金去向与选价证据，分别统计预检、首次提交及用途审核。

## 8　精简版同步

比对两轨正文、精简版和共享条款。金额换算、留存归属、已跨档反证三类场景均能按导航定位原规则，原编号、决策顺序、分流阈值、例外与解除条件保持不变。修订日期与 12 月 21 日候选方法对齐，市场观察区逐字节未改。结构检查通过，不代表全部语义等价或投资效果得到验证。

| 文件 | UTF-8 字节 | 行数 |
|---|---:|---:|
| investment_framework.md | 115131 → 115609 | 1061 → 1063 |
| investment_framework_compact.md | 102664 → 103142 | 836 → 838 |
| stock_research_common.md | 60881 → 64547 | 243 → 255 |
| dividend_framework.md | 21034 → 21438 | 120 → 120 |
| dividend_framework_compact.md | 11482 → 11886 | 37 → 37 |
| dividend_report_template.md | 4838 → 5150 | 35 → 35 |
| ai_business_supplement.md | 6099 → 6099 | 31 → 31 |
| drug_pipeline_supplement.md | 6360 → 6360 | 34 → 34 |
