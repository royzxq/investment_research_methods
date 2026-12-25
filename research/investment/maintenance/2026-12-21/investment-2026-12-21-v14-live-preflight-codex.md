# v14 数字校验版实跑复盘

2026 年 12 月 21 日，上海时间 08:48–09:41 · 迈瑞医疗与中国核电 · 隔离研究

**Grok 两股均在首次提交前主动执行了完整预检，首次正式交付 2/2，独立 T1 实质审核 1/2。** 迈瑞医疗的留存现金方向冲突使 T1 未决。中国核电首检通过后主动改正了一个反证情景的取整结果，复检和审核通过。两股都没有首检报错，无法估算报错后一次修正率。

[逐稿证据与复算](investment-2026-12-21-v14-live-preflight-codex.json) · [v13 原批复盘](investment-2026-12-21-v13-review-codex.md) · [原问题离线回放](investment-2026-12-21-numeric-replay-codex.md)

## 一、实际交付

| Grok 指标 | 迈瑞医疗 | 中国核电 | 合计 |
|---|---|---|---|
| 首次提交前实际执行完整预检 | 是，1 次 | 是，2 次 | 2/2 |
| 首检结果 | 通过 | 通过 | 2/2 |
| 首检报错后一次修正 | 无报错样本 | 无报错样本 | 无分母 |
| 通过后主动修订并复检 | 未观察到 | 1 次，复检通过 | 1/2 |
| 首次正式交付 | 通过 | 通过 | 2/2 |
| 首次独立 T1 实质审核 | 未决 | 通过 | 1/2 |
| 首次交付且 T1 审核均过 | 否 | 是 | 1/2 |

三次预检均由 Grok 进程调用，命令、返回、退出码、草稿摘要与提交顺序均经核对。三份草稿留存后重新组装也通过。两股末次通过稿、就绪回执、运行器收稿和 CLI 回执的 SHA-256 相符。最终报告和价格文件可逐字节重建。两股均只有一次正式提交和一次独立 T1 回执，无重试。表中“正式交付”指隔离任务通过正式交付验收，未替换生产文件。

| 股票 | 预检调用与返回 | 提交就绪 | 最终草稿 | 正式交付 | 独立 T1 |
|---|---|---|---|---|---|
| 迈瑞医疗 | [第 108–109 行](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/4ca1602c14fe42fba5b195e72d5d936b/execution/SZ-300760/grok/events.jsonl#L108) | [第 113 行](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/4ca1602c14fe42fba5b195e72d5d936b/execution/SZ-300760/grok/events.jsonl#L113) | [提交稿](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/4ca1602c14fe42fba5b195e72d5d936b/execution/SZ-300760/grok/runner/grok-draft.json) | [首次验收](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/4ca1602c14fe42fba5b195e72d5d936b/execution/SZ-300760/grok/accepted.json) | [用途回执](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/4ca1602c14fe42fba5b195e72d5d936b/execution/SZ-300760/grok/runner/t1-review.json) |
| 中国核电 | [第 120–121 行](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/95ea733247cf4d7e8de6fbba43c99332/execution/SH-601985/grok/events.jsonl#L120)、[第 128–129 行](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/95ea733247cf4d7e8de6fbba43c99332/execution/SH-601985/grok/events.jsonl#L128) | [第 131 行](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/95ea733247cf4d7e8de6fbba43c99332/execution/SH-601985/grok/events.jsonl#L131) | [提交稿](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/95ea733247cf4d7e8de6fbba43c99332/execution/SH-601985/grok/runner/grok-draft.json) | [首次验收](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/95ea733247cf4d7e8de6fbba43c99332/execution/SH-601985/grok/accepted.json) | [用途回执](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/95ea733247cf4d7e8de6fbba43c99332/execution/SH-601985/grok/runner/t1-review.json) |

## 二、迈瑞医疗

**原比例冲突没有重现。** 新稿审计值为 0.04，[正文](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-grok.md#L98)、[费用说明](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-grok.md#L247)与[风险定价](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-grok.md#L720)都采用 4%。未舍入 V50 约 136.725872 元，乘以 4% 约为 5.469035 元，扣减后为 131.26 元。报告中的 3.5% 属于永续增长假设。R14 声明不适用，未再出现上次的否定性引述。本次没有实测同一否定句的修复能力，原句的验证见离线回放。

**T1 未决有明确依据。** 从每股 136.39 元出发，按三年、每年 4.50 元、8% 回报要求，136.38 元和 136.39 元分别要求期末除息价值 157.190723 元、157.203320 元。模型支持的 157.201978 元介于两者之间，按这条路径，选点算术成立。

- [复算表](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-grok.md#L295)将三年模型股利与实际预测分配的差额 5.611559 元加回期末权益价值 151.590418 元，得到 157.201978 元。折现后的连续边界为 136.388935 元。
- [正文反证](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-grok.md#L187)却说少派的现金要从期末价值扣除。与[留存现金说明](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-grok.md#L296)合读，未说明如何区分留在公司的现金与永久损失。若按相反方向处理同一差额，末值为 145.978859 元，连续边界约 127.48 元。后者仅用于展示矛盾的影响。
- 另行核算利润下降 5% 的分支，期末价值 148.666879 元可按经营假设变化、实付仍为每年 4.50 元复现。疑点集中在少派现金的去向。保留[独立审核的未决结论](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/4ca1602c14fe42fba5b195e72d5d936b/execution/SZ-300760/grok/runner/t1-review.json)，136.39 元不可作为已通过的持有复评价。

## 三、中国核电

**未重现“元亿元”和错误的 4.10 亿元合计。** 本轮没有重复旧稿的半年核电收入换算式。[终稿](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SH-601985/investment-601985-2026-12-21-research-grok.md#L76)逐笔列示已付的每股 0.02、0.16、0.02 元和支付日，三笔均与未来持有现金分开，未报公司跨期合计。没有证据说明模型自行算出了旧稿应有的 41.03 亿元。R14 保留两条未解限制，追加仍受阻。

仍有一处[表述需要改进](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SH-601985/investment-601985-2026-12-21-research-grok.md#L335)。报告以公司分红总额 3,282,238,370.72 元直接对比未来每股 0.09 元。按[原批分派公告](../../../../output/runs/investment/2026-12-21/be4eb09735954569babef14e91349fc3/execution/SH-601985/codex/runner/shared-evidence/sources/DIV_S2025FY.txt)的 20,513,989,817 股换算，历史每股为 0.16 元，方向成立。应先统一分母再比较。此处未被程序拦截，未据此改写本轮回执。

**首检通过后，Grok 主动改正了一处取整结论。** [首检稿](../../../../output/stock-numeric-live-20261221/observed/601985-1-97f5076afc7c5629814954a730dca34e310a4b922a23d8d5147cb1193be6b6f9.json)和[复检稿](../../../../output/stock-numeric-live-20261221/observed/601985-1-7afbc32c3422d2547234adae44bda9bca2d1a62be7ba6dc0255120e45447da57.json)仅第 7 节一处文字有变化，复算表与实际报价均相同。首稿说第一笔多派 0.05 元、同时期末价值减少 0.05 元时，取整后可以保持 3.30 元。按持有两年、要求回报 8.5% 复算，提前收到现金使现值净增约 0.005257 元。连续边界从 3.299603 元移至 3.304860 元，向上取整后应为 3.31 元。[终稿已改正](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SH-601985/investment-601985-2026-12-21-research-grok.md#L199)，原条件下 T1 仍为 3.30 元。[独立审核通过](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/95ea733247cf4d7e8de6fbba43c99332/execution/SH-601985/grok/runner/t1-review.json)。

## 四、独立判断与第三模型

价格为本次隔离研究的模型输出，单位为人民币元/股。表中 T1 列保留原始提交值，与通过审核的资格分列。

| 股票 | 模型 | V50 | 基础折扣 | 综合折扣 | P1 | 原始 T1 | T1 审核 | 本次产物 |
|---|---|---:|---:|---:|---:|---:|---|---|
| 迈瑞医疗 | Codex | 105.00 | 2.75% | 5.84% | 98.87 | 103.65 | 通过 | [报告](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-codex.md) · [价格地图](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-price-map-codex.json) |
| 迈瑞医疗 | Grok | 136.73 | 4.00% | 4.00% | 131.26 | 136.39 | 未决 | [报告](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-grok.md) · [价格地图](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-price-map-grok.json) |
| 中国核电 | Codex | 7.36 | 20.00% | 28.49% | 5.27 | 8.09 | 通过 | [报告](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SH-601985/investment-601985-2026-12-21-research-codex.md) · [价格地图](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SH-601985/investment-601985-2026-12-21-price-map-codex.json) |
| 中国核电 | Grok | 3.65 | 4.00% | 4.00% | 3.50 | 3.30 | 通过 | [报告](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SH-601985/investment-601985-2026-12-21-research-grok.md) · [价格地图](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SH-601985/investment-601985-2026-12-21-price-map-grok.json) |

下表按 v13 → v14 对照。价格分歧为较高值除以较低值减一，V50 使用报告展示值。折扣为两端综合折扣绝对差，单位是百分点。

| 股票 | V50 分歧 | 综合折扣差 | P1 分歧 | 原始 T1 分歧 | v14 触发项 |
|---|---:|---:|---:|---:|---|
| 迈瑞医疗 | 10.59% → 30.22% | 7.15 → 1.84 | 19.14% → 32.76% | 11.64% → 31.59% | [P1 与 T1](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/4ca1602c14fe42fba5b195e72d5d936b/execution/SZ-300760/dsh-review-route.json) |
| 中国核电 | 8.24% → 101.64% | 21.12 → 24.49 | 17.04% → 50.57% | 14.95% → 145.15% | [P1 与 T1](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/95ea733247cf4d7e8de6fbba43c99332/execution/SH-601985/dsh-review-route.json) |

两股在 v13 均仅因 P1 触发，本次均同时超过 P1 的 15% 与 T1 的 20% 阈值。触发数仍为 2/2。依冻结规则，计算触发使用原始报价，实质审核决定 T1 采信资格。迈瑞 31.59% 仅为原始报价差。本次只核验双端交付、独立审核及隔离触发记录，未派发 DSH。风险折扣幅度保留并行诊断。

## 五、可比范围与后续建议

- 使用 2026-12-21 04:32:31（北京时间）原任务截止、同一份原始数据包、各端历史基线、研究控制及模型配置。迈瑞 9 份、核电 27 份公告目录与原批相同。Codex 重新取证并生成共享事实包，Grok 4.7 独立定价。两轮共有的原件分别为 24、31 份。两次判断有变化，不能以两只样本归因于单一方法修订。
- 两批市场观察块一致。v13 有已采纳交接，候选版没有兼容采纳交接。两股冻结普通正文 SHA-256 均为 f4c907775fa412b7a06c40645f88c950304fc90783afb65903fe8e2c63c07fe4，含 stock-numeric-review: v1。核验时主工作区另一份未提交版本使用相同 v14 编号、不同的 stock-holding-disposition: v1 标记和正文哈希。本次以冻结文件辨认，未合并、启用或改写另一版本。发布前应区分版本编号并重新核对依赖。
- 建议把“少派的现金去了哪里”和“取整后是否实际跨档”纳入本端提交前的 T1 反证核对。区分可留存现金、经营损失和用途未明三种情况，只有同一情景、同一差额前后方向冲突才要求核正。保留独立选价和原触发阈值。此次未修改规则。
