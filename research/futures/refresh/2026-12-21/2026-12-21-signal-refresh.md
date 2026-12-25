# 期货轻量行情刷新 · 2026-12-21

刷新状态：**fresh**。
仅检查行情与原信号时钟；不更新产业观点、方法参数或账户风险，不授予交易许可。
实际评估：2026-12-21T19:32:28.750813+08:00；日历：Tushare Pro trade_cal + fut_mapping。
18:00 为完整日线保护，不能证明最终结算已发布。夜盘归属、当前报价和 G1–G6 另核。

| 合约 | 输入状态 | 价格信号 | 行情日 | 原信号截止 |
|---|---|---|---|---|
| CF2701 | valid | not_triggered / None | 20261221 | — |
| CF2705 | valid | not_triggered / None | 20261221 | — |
| M2701 | valid | not_triggered / None | 20261221 | — |
| M2705 | valid | triggered / long | 20261221 | 2026-12-23 |
| MA2701 | valid | not_triggered / None | 20261221 | — |
| MA2703 | valid | not_triggered / None | 20261221 | — |
| RB2701 | valid | not_triggered / None | 20261221 | — |
| RB2705 | valid | not_triggered / None | 20261221 | — |
| SR2701 | valid | not_triggered / None | 20261221 | — |
| SR2705 | valid | not_triggered / None | 20261221 | — |

V 仅使用显式提交且提前冻结的经济锚；未提供锚为 not_evaluated。
既有计划检查保留原 signal_date / registered_at / valid_until，不重置两交易日窗口。
本报告没有登记新交易计划；经济依据、执行规则及账户条件需单独复核。

详细结果及缺项：[JSON](2026-12-21-signal-refresh.json)。精确原料和 SHA-256 见 source_inputs。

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
| M2701.DCE | 20261221 | 20261221 | 20261218 | 7500 | 10.0% | 10.0% |
| M2705.DCE | 20261221 | 20261221 | 20261218 | 95610 | 7.0% | 7.0% |

以上限仓仅适用于所列交易日。盘后限仓另核，不能据此推断下一场或账户可用额度。

## 独立观察（不交易）

- 只读市场观察（按交易所最近完整交易日，同一合约比较）
- 观察期内甲醇与豆粕、螺纹并列优先。十年期国债期货和沪铝仅作池外观察。
- AU2702.SHF 20261221 收盘 790.66，结算 790.32，前结算 797.54，20 日涨跌 +1.26%，均量 347,580.40 手，位于前 20 日区间 [737.92, 826.0]
- SC2702.INE 20261221 收盘 576.7，结算 584.6，前结算 581.7，20 日涨跌 +0.12%，均量 52,820.50 手，位于前 20 日区间 [525.7, 621.9]
- T2703.CFX 20261221 收盘 110.485，结算 110.47，前结算 110.61，20 日涨跌 +0.48%，均量 116,050.50 手，位于前 20 日区间 [109.765, 110.835]
- AL2702.SHF 20261221 收盘 19190.0，结算 19165.0，前结算 19160.0，20 日涨跌 -8.60%，均量 232,639.70 手，位于前 20 日区间 [18605.0, 21535.0]
- 20261221 原油 SC2702.INE 减 SC2703.INE 结算差 7.6 元/桶
