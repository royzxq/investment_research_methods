# 期货轻量行情刷新 · 2026-12-27

刷新状态：**fresh**。
仅检查行情与原信号时钟；不更新产业观点、方法参数或账户风险，不授予交易许可。
实际评估：2026-12-27T01:09:48.061843+08:00；日历：Tushare Pro trade_cal + fut_mapping。
18:00 为完整日线保护，不能证明最终结算已发布。夜盘归属、当前报价和 G1–G6 另核。

| 合约 | 输入状态 | 价格信号 | 行情日 | 原信号截止 |
|---|---|---|---|---|
| CF2701 | valid | triggered / short | 20261225 | 2026-12-29 |
| CF2705 | valid | triggered / short | 20261225 | 2026-12-29 |
| M2701 | valid | not_triggered / None | 20261225 | — |
| M2705 | valid | not_triggered / None | 20261225 | — |
| MA2701 | valid | not_triggered / None | 20261225 | — |
| MA2703 | valid | not_triggered / None | 20261225 | — |
| RB2701 | valid | not_triggered / None | 20261225 | — |
| RB2705 | valid | not_triggered / None | 20261225 | — |
| SR2701 | valid | triggered / short | 20261225 | 2026-12-29 |
| SR2705 | valid | triggered / short | 20261225 | 2026-12-29 |

V 仅使用显式提交且提前冻结的经济锚；未提供锚为 not_evaluated。
既有计划检查保留原 signal_date / registered_at / valid_until，不重置两交易日窗口。
本报告没有登记新交易计划；经济依据、执行规则及账户条件需单独复核。

详细结果及缺项：[JSON](2026-12-27-signal-refresh-r2.json)。精确原料和 SHA-256 见 source_inputs。

## 换月与存量覆盖

映射只用于研究取样。原案维持原合约、登记和有效期。

| 品种 | 配置 | 当日映射 |
|---|---|---|
| MA | MA2701 | MA2703 |
| RB | RB2701 | RB2705 |
| M | M2701 | M2705 |
| SR | SR2701 | SR2705 |
| CF | CF2701 | CF2705 |

合约行情覆盖 complete。

- CF2701　configured
- CF2705　mapped
- M2701　configured, review_only
- M2705　mapped
- MA2701　V_current, configured, registered
- MA2703　mapped
- MA2705　V_current, V_roll_preparation
- MA2709　V_roll_preparation
- RB2701　V_current, configured, registered
- RB2703　V_current, V_roll_preparation
- RB2705　V_roll_preparation, mapped
- SR2701　V_current, configured, registered
- SR2705　V_current, V_roll_preparation, mapped
- SR2709　V_roll_preparation

### 豆粕公开参数

| 合约 | 行情日 | 参数行日期 | 持仓量基准日 | 盘中限仓（手） | 板价表保证金 | 结算投机买保证金 |
|---|---|---|---|---|---|---|
| M2701.DCE | 20261225 | 20261225 | 20261224 | 7500 | 10.0% | 10.0% |
| M2705.DCE | 20261225 | 20261225 | 20261224 | 102704 | 7.0% | 7.0% |

以上限仓仅适用于所列交易日。盘后限仓另核，不能据此推断下一场或账户可用额度。

## 独立观察（不交易）

- 只读市场观察（按交易所最近完整交易日，同一合约比较）
- 观察期内甲醇与豆粕、螺纹并列优先。十年期国债期货和沪铝仅作池外观察。
- AU2702.SHF 20261225 收盘 781.72，结算 783.96，前结算 780.5，20 日涨跌 -0.52%，均量 315,970.90 手，位于前 20 日区间 [764.1, 826.0]
- SC2702.INE 20261225 收盘 568.0，结算 567.1，前结算 572.7，20 日涨跌 -4.36%，均量 63,362.90 手，位于前 20 日区间 [525.7, 621.9]
- T2703.CFX 20261225 收盘 110.45，结算 110.44，前结算 110.515，20 日涨跌 +0.49%，均量 104,820.45 手，位于前 20 日区间 [109.765, 110.835]
- AL2702.SHF 20261225 收盘 18200.0，结算 18330.0，前结算 18670.0，20 日涨跌 -13.37%，均量 250,427.20 手，低于前 20 日区间 [18530.0, 21220.0]
- 20261225 原油 SC2702.INE 减 SC2703.INE 结算差 4.2 元/桶

所用输入：`research/futures/refresh/2026-12-27/evidence/2026-12-27-signal-refresh/market-inputs.json`。来源选择与跳过记录见 input_selection。
