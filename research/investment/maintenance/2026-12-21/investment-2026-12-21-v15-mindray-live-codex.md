# 迈瑞医疗 v15 单股实跑复盘

2026 年 12 月 21 日 22:32–23:25（上海） · 300760.SZ · Codex · 隔离候选版

**Grok 主动预检，首次正式交付和首次独立 T1 审核均通过。留存现金从最早捕获的草稿起就写对了。** 本次没有观察到方向写反后再修正的过程，不能计算这类错误的一轮修正率。历史问题在临时副本中重现后，v15 仍能一次列出两处冲突。

## 提交前发生了什么

| 顺序 | 实际结果 | 随后的处理 |
|---|---|---|
| 23:22　[草稿 1](../../../../output/stock-v15-live-300760-20261221/observed/300760-1-e149d4ad6504433cf617c50511a14659c49a69d37f246d8a443f2df8e7110d2b.json)，现金专项检查 | 累计需求在极小数位上超过可派余额，命令退出码 2 | 每股预测分配向下截到小数点后 12 位，同步重算末值。下一次专项检查通过 |
| 23:23　[草稿 2](../../../../output/stock-v15-live-300760-20261221/observed/300760-1-21c9f345e87d8e6d26e6a157ef92cd24fbc71ce0fff179643ff13ebdfee1147a.json)，第一次完整预检 | 应有 9 节，实际 10 节。只报告结构错误 | 前八节未变，合并最后两节。此次退回不能当作已完成 T1 校验 |
| 23:24　[草稿 3](../../../../output/stock-v15-live-300760-20261221/observed/300760-1-d9f34e6017a0549be710676d55ea7c6d342b4f39ede2f029776aa43258d654c0.json)，第二次完整预检 | 修正一轮即通过 | Grok 继续将第 7 节的“未舍入数”改为实际采用的向下截位说明 |
| 23:24　[草稿 4](../../../../output/stock-v15-live-300760-20261221/observed/300760-1-3ed2438a5fbe252a400dbfb6f5d668de3a8105ec3cfba9aaf1c2b7419bfde6ea.json)，第三次完整预检 | 再次通过 | 原样提交，只有一次正式交付，无重试 |

完整预检的命令与回执位于事件 127–128、133–134、137–138，提交在 140。最终预检、工作区和[正式提交稿](../../../../output/stock-v15-live-300760-20261221/methods/output/runs/investment/2026-12-21/6c2100de8fdb45e0b6a180cefc04248f/execution/SZ-300760/grok/runner/grok-draft.json)的 SHA-256 相同，均为 3ed2438a5fbe252a400dbfb6f5d668de3a8105ec3cfba9aaf1c2b7419bfde6ea。由提交稿重建的报告和价格地图与验收文件逐字节相同。早期专项命令 119–120、125–126 根据时间顺序和实际输出关联留存稿，未把它们计为完整预检。

## 留存现金方向与 T1

[v14 独立审核](../../../../output/stock-numeric-live-20261221/methods/output/runs/investment/2026-12-21/4ca1602c14fe42fba5b195e72d5d936b/execution/SZ-300760/grok/runner/t1-review.json)把 136.39 元判为未决。上轮将每股约 5.61156 元留存加到末值，正文与一条反证说明又要求扣除。v15 这次独立采用两年期限，四份留存稿均将未派差额加回期末价值一次，T1 一直为 132.33 元。[本次独立审核](../../../../output/stock-v15-live-300760-20261221/methods/output/runs/investment/2026-12-21/6c2100de8fdb45e0b6a180cefc04248f/execution/SZ-300760/grok/runner/t1-review.json)认定为续持复评起点（holding_return）。

按[Grok 报告](../../../../output/stock-v15-live-300760-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-grok.md)的盈利、股本、增长率和前瞻倍数独立复算，以下均为每股人民币金额。

- 两年模型股利减去首年预测实付 8.928967406380，差额为 4.49997079。经营末值 140.21074512 加上这笔留存，得到 144.71071591。
- 按年回报要求 8.0054% 折现，连续边界为 132.32085784。132.32 所需末值 144.70971523 仍有支持，132.33 所需 144.72138039 已超过支持，最早复评价为 **132.33**。
- 若首年少派 1 元并在期末等额加回，连续边界变动为 −1/1.080054 + 1/1.080054²，约 -0.06862654。钱晚一年收到，取整后复评价为 **132.26**。若只将经营末值下调 1 元，结果为 **131.47**。两条路径分别核算，均与正文一致。

**额外离线对照。** 在内存副本中，仅将第 7 节和第二条反证的留存去向改成上次的“少派的现金要从S扣除”。同一 v15 组装程序一次同时指出 §7 和 branches[1].paths[0].bridge，原稿通过。这验证了识别能力，未要求 Grok 改写，也不计入实跑通过率。

**仍有一处时间表述不一致。** 第 7 节和 exit_basis 写“第三年末”，实际按两年折现。公式用第三年盈利乘前瞻市盈率，得到第二年末的除息价值。按此口径可复现 132.33 元。预检与独立审核均未指出这处措辞，原报告保留原样。

## 模型分歧和复核范围

| 研究端 | V50 基准 | 综合显式折扣 | P1 基准 | T1 | 正式交付及 T1 |
|---|---:|---:|---:|---:|---|
| [Codex](../../../../output/stock-v15-live-300760-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-codex.md) | 136.63 | 27.056% | 99.66 | 133.33 | [首轮通过](../../../../output/stock-v15-live-300760-20261221/methods/output/runs/investment/2026-12-21/6c2100de8fdb45e0b6a180cefc04248f/execution/SZ-300760/codex/runner/t1-review.json) |
| [Grok 4.7](../../../../output/stock-v15-live-300760-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-research-grok.md) | 134.95 | 0% | 134.95 | 132.33 | [首轮通过](../../../../output/stock-v15-live-300760-20261221/methods/output/runs/investment/2026-12-21/6c2100de8fdb45e0b6a180cefc04248f/execution/SZ-300760/grok/runner/t1-review.json) |

按高值除以低值减一，V50 分歧 1.24%，T1 分歧 0.76%。[路由回执](../../../../output/stock-v15-live-300760-20261221/methods/output/runs/investment/2026-12-21/6c2100de8fdb45e0b6a180cefc04248f/execution/SZ-300760/dsh-review-route.json)仅因 P1 分歧 35.41% 超过 15% 触发。T1 阈值仍为严格超过 20%。风险折扣只做并行诊断。依单股验证范围未实际派发第三模型，未切换生产版本或覆盖正式报告。

## 可比性与证据

- 同上轮使用 2026 年 12 月 21 日 04:32:31（上海）的数据包、历史基线、宏观背景及模型配置。新批次独立取证，Grok 未续接旧会话。共享包有 30 份来源、76 条事实，其中 27 份原件与上轮相同。两轮证据及模型选择存在差异，不能把变化完全归因于 v15。
- [自动公告目录](../../../../output/stock-v15-live-300760-20261221/methods/output/runs/investment/2026-12-21/6c2100de8fdb45e0b6a180cefc04248f/execution/SZ-300760/codex/runner/stock-announcements.json)因数据服务调用失败而不可用。Codex 按[上轮归档目录](../../../../output/stock-v15-live-300760-20261221/methods/output/archived-disclosures/SZ-300760/historical-announcement-index.json)定位并补查母公司 9 份文件，另核惠泰 5 份。目录在截止后生成，不能据此断言截止时无其他公告。Grok 在 R6 的 48 小时窗口判断中引用了截止后公布的 LPR，严格时点比较受限。上述 T1 复算未使用该数据。
- [正式验收](../../../../output/stock-v15-live-300760-20261221/methods/output/runs/investment/2026-12-21/6c2100de8fdb45e0b6a180cefc04248f/execution/SZ-300760/grok/accepted.json) · [Grok 价格地图](../../../../output/stock-v15-live-300760-20261221/methods/research/investment/companies/2026-12-21/SZ-300760/investment-300760-2026-12-21-price-map-grok.json) · [上一轮离线回归](investment-2026-12-21-v15-t1-replay-codex.md) · [逐项结果与校验记录](investment-2026-12-21-v15-mindray-live-codex.json)
