# T1 留存现金与反证取整回归

2026 年 12 月 21 日（上海） · Codex · v15 候选版 · 离线复核

**两份有问题的 Grok 首检稿均被识别，中国核电的真实修正稿通过。** 迈瑞医疗的同一差额在正文和情景说明里各有一处方向矛盾，本次一次列出两处。核电先后两稿仅第 7 节的一处说明不同，候选版正确区分了两稿。

[原 v14 实跑记录](investment-2026-12-21-v14-live-preflight-codex.md) · [逐项回放与哈希](investment-2026-12-21-v15-t1-replay-codex.json)

## 1　原始草稿

| Grok 留存稿 | v14 当时的预检 | v15 单股预检及组装 | 判断 |
|---|---|---|---|
| [迈瑞医疗首稿](../../../../output/stock-numeric-live-20261221/observed/300760-1-2f7877e6282b45e91b42585d5e7058b5311a186910aa81fc9f8d3482fdfb71d6.json) | 通过 | 退回，2 处 | 正文和首条情景说明均与留存处理相反，原样提交后独立审核判未决 |
| [中国核电首稿](../../../../output/stock-numeric-live-20261221/observed/601985-1-97f5076afc7c5629814954a730dca34e310a4b922a23d8d5147cb1193be6b6f9.json) | 通过 | 退回，1 处 | 反证已跨档，文字却称 3.30 元可以不变。该稿未正式提交 |
| [中国核电修正稿](../../../../output/stock-numeric-live-20261221/observed/601985-1-7afbc32c3422d2547234adae44bda9bca2d1a62be7ba6dc0255120e45447da57.json) | 通过 | 通过 | 反证报 3.31 元，本轮报 3.30 元。报告和价格地图逐字节重建一致 |

**迈瑞医疗。** 复算表把三年模型股利与预测实付之间每股约 5.611559 元的差额作为留存，加到期末权益价值中。正文和 branches[0].paths[0].bridge 却分别写成从期末价值扣除。原支持末值约 157.201978 元，反向处理则约 145.978859 元。这个差异足以改变最早复评点。程序只要求研究端解释并统一，保留其判断权。

在额外构造的副本中，只修正文仍会退回另一个位置。两处同步说明后，预检和组装通过，价格地图、研究控制和 T1 均未改变。该副本由回归程序构造，未重新送审，原 T1 仍为未决。

**中国核电。** 第一笔多派 0.05 元，期末价值等额减少。按原两年持有期和 8.5% 回报要求，现金提前收到使现值净增约 0.005257 元。连续边界从 3.299603 元移到 3.304860 元，按原规则向上取整为 3.31 元。原条件下仍为 3.30 元，核电修正稿把两者分开陈述。

## 2　原交付报告

| 股票 | 生成端 | 原 T1（元） | 原独立审核 | 候选版报告验收 | 原件 |
|---|---|---:|---|---|---|
| 迈瑞医疗 | Codex | 103.65 | [holding_return](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/4ca1602c14fe42fba5b195e72d5d936b/execution/SZ-300760/codex/runner/t1-review.json) | 通过 | [报告](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-codex.md) · [价格地图](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-price-map-codex.json) |
| 迈瑞医疗 | Grok | 136.39 | [unresolved](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/4ca1602c14fe42fba5b195e72d5d936b/execution/SZ-300760/grok/runner/t1-review.json) | 退回核正 | [报告](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-grok.md) · [价格地图](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-price-map-grok.json) |
| 中国核电 | Codex | 8.09 | [holding_return](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/95ea733247cf4d7e8de6fbba43c99332/execution/SH-601985/codex/runner/t1-review.json) | 通过 | [报告](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SH-601985/investment-601985-2026-12-21-research-codex.md) · [价格地图](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SH-601985/investment-601985-2026-12-21-price-map-codex.json) |
| 中国核电 | Grok | 3.30 | [holding_return](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/95ea733247cf4d7e8de6fbba43c99332/execution/SH-601985/grok/runner/t1-review.json) | 通过 | [报告](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SH-601985/investment-601985-2026-12-21-research-grok.md) · [价格地图](../../../../output/stock-numeric-live-20261221/methods/research/investment/companies/2026-12-21/SH-601985/investment-601985-2026-12-21-price-map-grok.json) |

报告验收与完整报告命令行检查一致。核电修正稿、两份 Codex 报告均通过。迈瑞首稿也是交付稿，两个检查阶段不重复计算命中数。补充扫描同日 v13 正式批次 14 份报告的 34 条情景路径，新增两项检查未产生退回。补充扫描只核新增项目。

## 3　验证边界

- 比对原始命令回执、草稿、生产同款价格校验及原报告的哈希。在独立副本保留原任务、历史基线、证据包、价格、控制和签名，仅启用 v15 的两项核对。实跑旧稿可在原合同下复现。新版批次冻结及重试入口另作无模型验证。
- 只对能明确识别的同笔现金和可唯一定位的路径判冲突。未能定位的转述、用途和证明仍需原端与独立审核核实。不同条件允许不同的期末支持与折扣，已计入、损失或权属不清不强行加回。风险折扣幅度继续只作诊断。
- 本次未调用研究模型、重新做 T1 实质审核、派发第三模型或改写生产产物。不能由离线通过推断 Grok 真实的一轮修正率。候选版尚未启用。
