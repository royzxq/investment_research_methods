# v13 首批个股投研复盘

**2026 年 12 月 21 日 · 北京时间 05:00:05–06:26:15 · 5 只定时投研 · Codex 核验**  
[逐股数据与哈希凭证](investment-2026-12-21-v13-review-codex.json) · [上批 v11 复盘](../2026-12-20/investment-2026-12-20-v11-review-codex.md) · [本批方法交接](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/framework-snapshot/maintenance/research/investment/weekly/2026-12-20/investment-2026-12-20-handoff-r5.json)

**Grok 在五只股票上均在首次提交前主动预检，首次交付与首次 T1 实质审核均为 5/5。** 真正出现首检报错的只有迈瑞医疗，修订一处措辞后通过。交付稿中仍见两处数字表述错误。当前能确认预检已落实，尚无法判断多项实质错误能否一次修完。

**第三模型由 5/5 降至 4/5。** 三只只因 P1，港股中国平安只因 T1，腾讯未触发。四份 DSH 均完成。T1 中位分歧大幅收窄，综合折扣中位差反而扩大。五只股票的 Grok 综合折扣均低于 Codex，P1 均高于 Codex。

## 1　从预检到首次交付

| 核验项 | 本批结果 | 分母与比较 |
|---|---:|---|
| 首次正式提交前主动运行完整预检 | 5/5（100%） | 实际派发给 Grok 的股票。仅统计本端执行命令并取得返回的记录 |
| 首检通过 | 4/5（80%） | 5 只有完整首检记录。含中国核电随后自行修文再检 |
| 首检报错后一轮修完 | 1/1 | 只有迈瑞医疗触发一项文本冲突。前后各有哈希，不把无错样本计为修复 |
| 末次通过稿与实际接收稿一致 | 5/5 | 预检返回、就绪回执、工作区成稿、运行器收稿、进程及 CLI 回执哈希一致 |
| 正式交付首次验收通过 | 5/5（100%） | 以首次正式提交为分母，v11 同为 5/5 |
| T1 首次实质审核通过 | 5/5（100%） | 以首次收到用途审核结论的股票为分母，v11 为 2/5（40%），提高 60 个百分点 |
| 首次提交两关均过 | 5/5（100%） | v11 为 2/5。本批最终交付和用途通过也均为 5/5 |

Grok 共执行 7 次完整预检，其中 6 次通过、1 次报错。没有多轮纠错、正式退回后才修、已派发无交付、未执行或执行证据缺失。没有 T1 无报价、未送审、未决、其他用途、审核失败或重试后才通过。每份首轮均只有一份独立用途回执，结论为 holding_return。预检通过本身不计作实质审核通过。

| 股票 | 命令及返回行 | 预检过程 | 就绪行 | 末稿哈希前缀 | 正式验收 | T1 实审 |
|---|---|---|---|---|---|---|
| 迈瑞医疗 | [110–111](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SZ-300760/grok/events.jsonl#L110)、[120–121](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SZ-300760/grok/events.jsonl#L120) | 报错 → 一轮修正后通过 | [125](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SZ-300760/grok/events.jsonl#L125) | [0e56ed528a](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SZ-300760/grok/runner/grok-draft.json) | [首次通过](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SZ-300760/grok/accepted.json) | [通过](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SZ-300760/grok/runner/t1-review.json) |
| 招商银行 | [120–121](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-600036/grok/events.jsonl#L120) | 首检通过 | [125](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-600036/grok/events.jsonl#L125) | [46aa6b9ba9](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-600036/grok/runner/grok-draft.json) | [首次通过](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-600036/grok/accepted.json) | [通过](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-600036/grok/runner/t1-review.json) |
| 腾讯控股 | [146–147](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-00700/grok/events.jsonl#L146) | 首检通过 | [151](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-00700/grok/events.jsonl#L151) | [fa48c7053a](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-00700/grok/runner/grok-draft.json) | [首次通过](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-00700/grok/accepted.json) | [通过](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-00700/grok/runner/t1-review.json) |
| 中国核电 | [96–97](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/grok/events.jsonl#L96)、[102–103](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/grok/events.jsonl#L102) | 通过 → 主动改单位后再通过 | [107](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/grok/events.jsonl#L107) | [122581bc8b](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/grok/runner/grok-draft.json) | [首次通过](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/grok/accepted.json) | [通过](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/grok/runner/t1-review.json) |
| 中国平安 H | [191–192](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-02318/grok/events.jsonl#L191) | 首检通过 | [196](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-02318/grok/events.jsonl#L196) | [440caf9e5f](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-02318/grok/runner/grok-draft.json) | [首次通过](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-02318/grok/accepted.json) | [通过](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-02318/grok/runner/t1-review.json) |

**迈瑞医疗的一次修正。** 首检报出 R14 不适用与追加限制存在矛盾。旧句带有“也不使用油价或R14字样”，[校验代码](../../../../scripts/research_acceptance.py#L156)会在追加限制的原因中按字面匹配 R14。Grok 在[第 118 行](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SZ-300760/grok/events.jsonl#L118)改为“也不把油价压力写成追加阻断”，重新运行控制、分配、选价和完整预检。把末稿这一处文字还原，哈希精确回到首检失败稿。追加限制仍在，估值、现金流和报价均未动。按实际报错计一次修复。按经济或算式错误计，没有可验证样本。

**中国核电的主动补改。** 首检已通过，Grok 又把收入和成本的元、亿元混写改成两套金额并列，再次通过。反向替换该句同样能复原首检哈希。该项属于自查补改，不能归为预检检出了错误。两例均依据执行日志核对，未把提示、读脚本、自述或事后复算计作原端调用。

## 2　与 12 月 20 日同口径比较

价格分歧为每股同币种高值除以低值减一。折扣比较绝对百分点差。先逐股计算，再取中位数，括号内为有效配对数。变化按未取整数计算。最后一列表示 Grok 的指标值相对 Codex 的方向。

| 指标 | v11 | v13 | 变化（百分点） | 本批 Grok 高 / 低 |
|---|---|---|---|---|
| V50 中值 | 9.31%（5） | 8.86%（5） | -0.45 | 3 / 2 |
| V50 未舍入中值 | 9.31%（5） | 8.86%（5） | -0.45 | 3 / 2 |
| 基础折扣 | 3.73 个百分点（5） | 7.15 个百分点（5） | +3.42 | 1 / 4 |
| 综合显式折扣 | 8.36 个百分点（5） | 9.80 个百分点（5） | +1.44 | 0 / 5 |
| P1 中值 | 22.03%（5） | 16.00%（5） | -6.03 | 5 / 0 |
| 原始 T1 | 27.14%（5） | 11.64%（5） | -15.50 | 1 / 4 |
| 双端用途通过的 T1 | 43.72%（2） | 11.64%（5） | -32.08 | 1 / 4 |

两批股票没有重合。普通策略和红利策略的样本数从 4 只、1 只变成 3 只、2 只。上批双端用途均通过的只有联想和赛轮，不能用这两只的中位数代表全批。原始 T1 分歧均值也由 59.61% 降到 12.82%。更值得注意的是方向反转。上批 Grok 的综合折扣有 4 只较高，P1 有 5 只较低。本批综合折扣 5 只都较低，P1 则 5 只都较高。样本和业务结构变化会影响差距，不能把改善全归于 v13。

### 两端实际报价

每格按 Codex / Grok 排列。沪深为人民币，港股为港元。均列各端实际报出的观察价格，冻结或受限状态继续有效，不代表可交易。

| 股票 | V50 | 基础折扣 | 综合折扣 | P1 | T1 |
|---|---|---|---|---|---|
| 迈瑞医疗 | 154.73 / 171.12 | 7.50% / 0.35% | 7.50% / 0.35% | 143.13 / 170.52 | 153.44 / 171.30 |
| 招商银行 | 51.06 / 53.05 | 5.65% / 6.00% | 15.80% / 6.00% | 42.99 / 49.87 | 51.06 / 51.04 |
| 腾讯控股 | 469.657 / 511.277 | 5.39% / 2.40% | 5.39% / 2.40% | 444.359 / 499.007 | 459.010 / 434.247 |
| 中国核电 | 7.36 / 6.80 | 16.97% / 0.00% | 21.12% / 0.00% | 5.81 / 6.80 | 6.15 / 5.35 |
| 中国平安 H | 42.563 / 38.641 | 20.00% / 5.00% | 20.00% / 7.85% | 34.051 / 35.608 | 47.089 / 35.736 |

### 逐股分歧与原始触发

下表只有折扣两列带方向，以 Grok 减 Codex 表示，负值为 Grok 较低。其余列均为相对分歧。

| 股票 | V50 | 基础差（百分点） | 综合差（百分点） | P1 | T1 | 第三模型 |
|---|---|---|---|---|---|---|
| 迈瑞医疗 | 10.59% | -7.15 | -7.15 | 19.14% | 11.64% | 仅 P1 |
| 招商银行 | 3.90% | 0.35 | -9.80 | 16.00% | 0.04% | 仅 P1 |
| 腾讯控股 | 8.86% | -2.99 | -2.99 | 12.30% | 5.70% | 未触发 |
| 中国核电 | 8.24% | -16.97 | -21.12 | 17.04% | 14.95% | 仅 P1 |
| 中国平安 H | 10.15% | -15.00 | -12.15 | 4.57% | 31.77% | 仅 T1 |

冻结路由 base-divergence/v3 逐股复算与原路由一致。P1 严格大于 15% 或 T1 严格大于 20% 命中对应条件。迈瑞、招行、中国核电仅 P1，平安 H 仅 T1。五只双端 T1 均通过，限合格用途再计仍为 4/5。

| 第三模型 | v11 | v13 |
|---|---:|---:|
| 可判定 / 正式样本 | 5/5 | 5/5 |
| 触发 | 5/5（100%） | 4/5（80%） |
| 仅 P1 / 仅 T1 / 同时 | 1 / 1 / 3 | 3 / 1 / 0 |
| 其他触发 / 未触发 | 0 / 0 | 0 / 1 |
| 实际派发股票 / 完成 / 失败 | 5 / 4 / 1 | 4 / 4 / 0 |
| 故障替补 / 主模型未配对 | 0 / 0 | 0 / 0 |

触发少一只，但完成份数仍为四份。上批赛轮的 DSH 补研失败，本批没有补研失败或重试。

## 3　为什么三只由 P1 触发

十份主报告的 P1 中值都选用本端基准 V50，中值的情景降幅为零。综合折扣按各项保留率相乘后用 1 减去乘积。**五只未舍入 V50 分歧都低于 11%。** 仅作算术归因，若两端采用相同的折扣保留率，未舍入 P1 的比值就等于 V50 的比值，三只都不会越过 15%。这项计算不要求统一折扣。

金额为每股本币，按 Grok 减 Codex。将未舍入 P1 的差额按先换估值和先换折扣两种顺序取平均，避免把交互项都归给一方。尾差来自显示精度。

| 股票 | V50 贡献 | 折扣贡献 | P1 净差 |
|---|---|---|---|
| 迈瑞医疗 | +15.745 | +11.649 | +27.394 |
| 招商银行 | +1.779 | +5.104 | +6.882 |
| 腾讯控股 | +40.000 | +14.648 | +54.648 |
| 中国核电 | -0.503 | +1.496 | +0.993 |
| 中国平安 H | -3.376 | +4.933 | +1.557 |

- **迈瑞医疗**　Codex 从六期企业自由现金流出发，Grok 用收入增长 5%、净利率 25% 及利润倍数。估值和折扣同向拉开价格。两端基础折扣分别覆盖长期归类误差和短期费用噪声，损失持续时间有实质分歧。Grok 的百分比文字另有错误，详见第 5 节。
- **招商银行**　两端基础折扣只差 0.35 个百分点。Codex 另列 3% 的受迫退出折让和 8% 的母行直贷尾部风险，Grok 只收 6% 估计误差。需要比较尾部风险是否已在信用损失或估值情景中吸收。两端 T1 只差 0.02 元，但一个按一年、另一个按三年验证。
- **腾讯控股**　Codex 的现金流模型反映前期扩产，Grok 按经营利润及权益调整估值。两端对未计入的费用、税款和汇率误差取值不同，均未越过触发线。Grok 的 T1 低于 V50 有经营依据，中央利润增长不能直接用来推迟复评。
- **中国核电**　Grok 的 V50 较低，因未识别出情景外可单列的损失而不另收费。Codex 以 9% 相对 8% 的入场回报要求折出 16.966% 基础折扣，再列 5% 项目延后风险。综合折扣差 21.12 个百分点，反转了 P1 的高低。值得核对额外回报要求与原估值是否重复，以及延后风险的时间范围，现有证据不足以判任一端必须改价。
- **中国平安 H**　Codex 用一年持有期、10% 回报和期后股息增速 3% 的支持界限。Grok 用四年、9% 和期后年股息 2.70 元人民币持平的界限。港币 T1 的差异来自可持续分配判断。折扣抵消部分估值差，P1 只差 4.57%。

## 4　T1 实质核查

对 10 份主报告按冻结输入重新检查，均通过。复算各期分配现值及独立支持的除息末值现值，核对较低价、前一格、起点和已舍入 V50 上沿。下表列 Grok 在前一格和复评起点所需的除息末值及支持上限。前一格所需末值均未超过可支持值，起点均首次超过。额外小数只用于复算。

| 股票 | 年数 / 年回报 | 首年 / 全期笔数 | 前格所需 | 可支持值 | 起点所需 | 连续边界 → 报价 |
|---|---|---|---|---|---|---|
| 迈瑞医疗 | 4 / 7.8% | 1 / 4 | 204.062852 | 204.064416 | 204.076356 | 171.291159 → 171.30 |
| 招商银行 | 3 / 10% | 2 / 6 | 60.293328 | 60.303233 | 60.306638 | 51.037441 → 51.04 |
| 腾讯控股 | 1.25 / 8% | 0 / 0 | 478.096452 | 478.096868 | 478.097553 | 434.246378 → 434.247 |
| 中国核电 | 3 / 6.4554% | 1 / 3 | 5.997705 | 6.008531 | 6.009770 | 5.348973 → 5.35 |
| 中国平安 H | 4 / 9% | 2 / 8 | 35.732970 | 35.733489 | 35.734381 | 35.735368 → 35.736 |

Grok 的 21 笔增量分配中，6 笔在首年。14 组反证中，5 组向上、5 组向下、1 组持平，另有 3 组明确缺少输入或可行方向。可计算的 11 组与现金路径和报价方向相符。没有复现上批已付金额混入预测、首年笔数冲突或给定完整联动条件却不复算的情况。

- 迈瑞净利率降至 23% 会使连续边界下移 12.0888 元。第一年提前分配 1 元并等额扣减第四年末值时，边界上移约 0.1871 元。首年可派金额仍依赖经营现金代理，母公司法定可派余额有待披露。
- 招行 A 股中期金额 1.043 元已议定，登记和除息仍待定，按需继续持有的预测权利处理。每股收益降至 5.50 元的联动下移 1.5164 元。只说派息率偏离 35% 未指定方向，保留未知有据。
- 腾讯历史 5.30 港元不再计入续持现金。若第一年另付 5.30 港元、1.25 年末等额扣除，边界净升约 0.0935 港元。
- 核电首年从预测中扣除已派 0.02 元，末期同日分派与等额扣减末值相抵。电价变化缺少归母分摊路径，可保留未知。
- 平安 H 首年两笔、四年八笔，排除了已除息权益。期后年股息降至 2.38 元人民币时边界下降约 3 港元。提前多派并等额扣末值时净增 0.0282 港元。未披露的子公司上收金额不能按零处理。

## 5　仍需关注的数字与折扣问题

**正式通过仍有两处可验证的金额或比例错误。** 两处均保留原报告和回执。这里记录复核发现，不更改已冻结结论。

1. **迈瑞医疗，Grok 的折扣文字大了十倍。** 复算表[第 238 行](../../companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-grok.md#L238)和风险说明[第 438 行](../../companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-grok.md#L438)写 3.5%，[审计数值](../../companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-grok.md#L778)及报价实际用 0.35%。171.120531 × 0.35% 约等于 0.598922 元，正好得到 P1 170.52 元。文字若按 3.5% 理解则不成立。该问题没有出现在首检错误清单。
2. **中国核电，Grok 的历史分红总额少了一位。** [第 71 行](../../companies/2026-12-21/SH-601985/investment-601985-2026-12-21-research-grok.md#L71)把三笔合计写成约 4.10 亿元。逐项核对批内归档的分派实施公告，金额分别为 [4.10530938](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/codex/runner/shared-evidence/sources/DIV_S2025H1.txt#L36)、[32.82238371](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/codex/runner/shared-evidence/sources/DIV_S2025FY.txt#L36)、[4.10279796](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/codex/runner/shared-evidence/sources/DIV_S2026H1.txt#L49) 亿元，合计 **41.030491054 亿元**，每股合计 0.20 元。[原 T1 审核](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/grok/runner/t1-review.json)已指出合计有误。预测采用年报普通股股利比例，未把该合计加入续持现金，审核仍通过。

**风险折扣保持并行诊断。** 12 个实报 P1 对应 15 项非零费用，按报价档位计数。11 项位于声明区间，1 项明确超出，3 项未声明诊断基数。没有因此退回交付。另有中国核电 Grok 中值零费用，仍核对了情景和报价。

- 平安 H 的 Grok 基础折扣 5% 对应每股 1.9320 港元，高于[第 219 行](../../companies/2026-12-21/HK-02318/investment-02318-2026-12-21-research-grok.md#L219)列示的 0.2439–1.0675 港元损失区间。原端说明估值日即期汇率缺失，但尚未解释超出上限约 0.865 港元的量级。
- 迈瑞 Codex 低、中、高三档未单列诊断基数。按 V50 参考基数，高档折扣对应 13.9857 元，超过表内 12.6013 元上限，需核高档是否应有独立区间。低档情景较基准下调 17.26%，再扣 7.5%，总降幅 23.47%。高档情景较基准抬升 20.52%，扣费后仍高出 11.48%。价差不能全算作风险折扣。

**建议下一步优先验证数值一致性。** 把同一损失的比例、每股金额及计价基数放在一起核对，历史分红按各期实际参与股本加总。对 R14 使用约束的实际含义辨别否定句。持续观察折扣超额和未声明基数，保留各端独立假设。本次未改变任何验收规则或第三模型阈值。

## 6　证据索引和样本边界

本次调度编号为 research-030b57fd995445c4bd1293fbe2c3683b，批次为 be4eb09735954569babef14e91349fc3。[冻结请求](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/request.json)有 9 只，宁德时代、平安 A、中创智领、紫金矿业在冷却期，只有预备输入。正式派发 5 只合计 14 次，Codex 和 Grok 各 5 次，DSH 4 次。队列另报 9 项延后，不能作为本批交付分母。核对调度起止、5 个封口、14 个终态，均无失败。未混入手动实验、仅有输入的模型席位、历史恢复或隔离实跑。

[八份冻结方法](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/framework-snapshot/manifest.json)与合并后的 v13 逐份匹配。三只普通策略股票、两只红利策略股票均启用现金流、选价、方向与完整预检，行情锚为 12 月 18 日。对照来自[上批五股凭证](../2026-12-20/investment-2026-12-20-v11-review-codex.json)，复核原始报告、报价和 T1 回执。仅复核已有文件，未重新调用模型或更新市场数据。

| 证券 | Codex | Grok | 调度与补研 |
|---|---|---|---|
| SZ-300760 | [报告](../../companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-codex.md) · [报价](../../companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-price-map-codex.json) · [复算](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SZ-300760/codex/runner/research-validation.json) · [用途](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SZ-300760/codex/runner/t1-review.json) | [报告](../../companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-grok.md) · [报价](../../companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-price-map-grok.json) · [复算](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SZ-300760/grok/runner/research-validation.json) · [用途](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SZ-300760/grok/runner/t1-review.json) | [封口](../../../../output/research_queue/sealed/be4eb09735954569babef14e91349fc3-SZ-300760.json) · [路由](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SZ-300760/dsh-review-route.json) · [补研](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SZ-300760/dsh/queue-result.json) |
| SH-600036 | [报告](../../companies/2026-12-21/SH-600036/investment-600036-2026-12-21-research-codex.md) · [报价](../../companies/2026-12-21/SH-600036/investment-600036-2026-12-21-price-map-codex.json) · [复算](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-600036/codex/runner/research-validation.json) · [用途](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-600036/codex/runner/t1-review.json) | [报告](../../companies/2026-12-21/SH-600036/investment-600036-2026-12-21-research-grok.md) · [报价](../../companies/2026-12-21/SH-600036/investment-600036-2026-12-21-price-map-grok.json) · [复算](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-600036/grok/runner/research-validation.json) · [用途](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-600036/grok/runner/t1-review.json) | [封口](../../../../output/research_queue/sealed/be4eb09735954569babef14e91349fc3-SH-600036.json) · [路由](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-600036/dsh-review-route.json) · [补研](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-600036/dsh/queue-result.json) |
| HK-00700 | [报告](../../companies/2026-12-21/HK-00700/investment-00700-2026-12-21-research-codex.md) · [报价](../../companies/2026-12-21/HK-00700/investment-00700-2026-12-21-price-map-codex.json) · [复算](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-00700/codex/runner/research-validation.json) · [用途](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-00700/codex/runner/t1-review.json) | [报告](../../companies/2026-12-21/HK-00700/investment-00700-2026-12-21-research-grok.md) · [报价](../../companies/2026-12-21/HK-00700/investment-00700-2026-12-21-price-map-grok.json) · [复算](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-00700/grok/runner/research-validation.json) · [用途](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-00700/grok/runner/t1-review.json) | [封口](../../../../output/research_queue/sealed/be4eb09735954569babef14e91349fc3-HK-00700.json) · [路由](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-00700/dsh-review-route.json) · 跳过 |
| SH-601985 | [报告](../../companies/2026-12-21/SH-601985/investment-601985-2026-12-21-research-codex.md) · [报价](../../companies/2026-12-21/SH-601985/investment-601985-2026-12-21-price-map-codex.json) · [复算](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/codex/runner/research-validation.json) · [用途](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/codex/runner/t1-review.json) | [报告](../../companies/2026-12-21/SH-601985/investment-601985-2026-12-21-research-grok.md) · [报价](../../companies/2026-12-21/SH-601985/investment-601985-2026-12-21-price-map-grok.json) · [复算](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/grok/runner/research-validation.json) · [用途](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/grok/runner/t1-review.json) | [封口](../../../../output/research_queue/sealed/be4eb09735954569babef14e91349fc3-SH-601985.json) · [路由](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/dsh-review-route.json) · [补研](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/dsh/queue-result.json) |
| HK-02318 | [报告](../../companies/2026-12-21/HK-02318/investment-02318-2026-12-21-research-codex.md) · [报价](../../companies/2026-12-21/HK-02318/investment-02318-2026-12-21-price-map-codex.json) · [复算](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-02318/codex/runner/research-validation.json) · [用途](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-02318/codex/runner/t1-review.json) | [报告](../../companies/2026-12-21/HK-02318/investment-02318-2026-12-21-research-grok.md) · [报价](../../companies/2026-12-21/HK-02318/investment-02318-2026-12-21-price-map-grok.json) · [复算](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-02318/grok/runner/research-validation.json) · [用途](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-02318/grok/runner/t1-review.json) | [封口](../../../../output/research_queue/sealed/be4eb09735954569babef14e91349fc3-HK-02318.json) · [路由](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-02318/dsh-review-route.json) · [补研](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/HK-02318/dsh/queue-result.json) |
