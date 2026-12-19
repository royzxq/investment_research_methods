# 期货轻量行情刷新 · 2026-12-20

刷新状态：**fresh**。
仅检查行情与原信号时钟；不更新产业观点、方法参数或账户风险，不授予交易许可。
实际评估：2026-12-20T01:02:20.250496+08:00；日历：Tushare Pro trade_cal + fut_mapping。
18:00 为完整日线保护，不能证明最终结算已发布。夜盘归属、当前报价和 G1–G6 另核。

| 合约 | 输入状态 | 价格信号 | 行情日 | 原信号截止 |
|---|---|---|---|---|
| CF2701 | valid | not_triggered / None | 20261218 | — |
| CF2705 | valid | not_triggered / None | 20261218 | — |
| M2701 | valid | not_triggered / None | 20261218 | — |
| M2705 | valid | not_triggered / None | 20261218 | — |
| MA2701 | valid | not_triggered / None | 20261218 | — |
| MA2703 | valid | not_triggered / None | 20261218 | — |
| RB2701 | valid | not_triggered / None | 20261218 | — |
| RB2705 | valid | not_triggered / None | 20261218 | — |
| SR2701 | valid | not_triggered / None | 20261218 | — |
| SR2705 | valid | not_triggered / None | 20261218 | — |

V 仅使用显式提交且提前冻结的经济锚；未提供锚为 not_evaluated。
既有计划检查保留原 signal_date / registered_at / valid_until，不重置两交易日窗口。
本报告没有登记新交易计划；经济依据、执行规则及账户条件需单独复核。

详细结果及缺项：[JSON](2026-12-20-signal-refresh-r2.json)。精确原料和 SHA-256 见 source_inputs。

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
| M2701.DCE | 20261218 | 20261218 | 20261217 | 27808 | 7.0% | 10.0% |
| M2705.DCE | 20261218 | 20261218 | 20261217 | 97405 | 7.0% | 7.0% |

以上限仓仅适用于所列交易日。盘后限仓另核，不能据此推断下一场或账户可用额度。

所用输入：`research/futures/refresh/2026-12-20/evidence/2026-12-20-signal-refresh/market-inputs.json`。来源选择与跳过记录见 input_selection。
