# 个股投研框架 v13 采纳报告

2026 年 12 月 20 日 · 上海时间 · r5 · 已采纳

## 一　更新结论

按专项合并授权，经 [PR #92](https://github.com/royzxq/investment_research_methods/pull/92) 将两轮已验证的方法和执行改动一并从共享 v11 升至 v13。适用于新准备的普通与红利个股研究。历史冻结批次继续按原契约执行。没有刷新市场观察或授权交易。

## 二　受影响模块

- 共享规则 §4.1B、§6.1、§6.4、普通和红利正文与精简版、红利模板一起生效。红利对现金覆盖的论证仍在 HD3、HD4A。AI 和创新药补充模板内容未改。
- 手工研究、Codex 和 DSH 的底稿生成及检查使用相同的精度和提交前检查要求。Grok 在本股目录使用本端冻结输入调用正式组装逻辑，重试核对原校验文件和输入的哈希。正式交付和 T1 用途审核分别执行。
- 周度元研究需要同步。派息实施、资金上划、回款、减值会改变现金路径和剩余损失。已更新[元研究](../../../../projects/meta_investment_analysis/INSTRUCTIONS.md)与[变化分析](../../../../projects/investment_change_analysis/INSTRUCTIONS.md)，区分新披露、证据纠错、估值情景和显式折扣。纯精度修正不视作新经营变化，周更不自行改变红利方法。

## 三　修改说明

混入已锁定权益、漏计联动条件和中途取整都会改变首次需要新经营依据的报价。情景变化与显式收费应分开解释。

1. T1 按支付主体、权益归属、除息、支付日或预测窗口、首年笔数及累计可派能力核对。反证同时改变多项输入时，重算同一可行组合的现金流和除息末值，核对连续边界与离散报价。
2. 复算保留十进制原数，最终比较按声明精度核报价。Grok 提交前汇总可独立判定的问题，修改后重跑并核草稿哈希。解析或基础报价无法构造时先修复前置问题。证据遗漏、语义和反证合理性仍须独立审核。
3. 各实报 P1 分列未舍入基准、所选情景、情景降幅、显式折扣、总降幅与报价。新诊断并行记录，缺基数、超界或诊断异常均不触发重试，不阻断交付，不进入 T1 判定。原非零收费的剩余损失依据、唯一归属和 R22 计算校验保留。

| 案例 | 核验结果 |
|---|---|
| 符合 | 以除息与支付证据核对权益归属，前一格有支持，起点首次超出可支持区间。改变分配时同步复算除息末值。 |
| 需纠正 | 已取得的权益又作未来增量现金、提前舍入改变报价，或在仅末值下降且其他条件相同时将连续边界写成上升。 |
| 边界 | 同精度报价可持平，多变量联动重算净影响。没有数字 T1 不造表，缺证据留缺口。折扣诊断超界或缺基数不阻断交付。 |

## 四　不应过度反应

新准备的普通及红利个股任务和无历史冻结版本的新手工研究。各端独立选择模型、经营假设、估值、期限、回报要求、现金分配、折扣与复评点。 不引用另一端报价校准结论。第三模型维持原条件，P1 分歧严格大于 15% 或 T1 分歧严格大于 20% 才触发对应数值项，等于阈值不触发该项。原有其他触发和失败替补路径不变。历史快照和重试按原契约，不回填新字段，不重写原研究。原始限制、纠错范围、撤回和未结复评接续。未调整第三模型条件。

## 五　新版框架链接

下表链接各现行文件。合并版本的[八份不可变副本](evidence/investment-2026-12-20-handoff-r4-methods/)与[采纳记录](investment-2026-12-20-handoff-r5.json)同日归档。对应[当日变化判断](investment-2026-12-20-change-decision.md)的取证截止仍为 2026-12-20T02:00:00+08:00。

## 六　版本变更

从 stock-strategy-split-v5-common-v11-dcf-v4-ai-v1-pipeline-v1 升至 stock-strategy-split-v5-common-v13-dcf-v4-ai-v1-pipeline-v1。原提交 ddfb23d1152f18b06baa9aec25aa2228df639366，合并提交 64fe8268e0b2f3d1332f47df1e33349f69bd57c6。下表每格上行为完整 SHA-256，下行为排除已校验动态观察区的方法指纹。

| 文件 | 上版 | 本版 |
|---|---|---|
| [investment_framework.md](../../../../framework/investment_framework.md) | d555d43e6cdc5faf5d557c9237bc554126f5c3dbb5bdf498df6ce779b8189082<br>dad3574096309620bf525320e9b0dc07e99a81601f09d85a8c7196c5fd792b4c | 2d62e497c051c0bd6031d61eb5c3ecb0baf495cf00df5474156777803847efb0<br>323d179d325d09755d8000a4189652349549bbb00e4ba5a7bf385ba863aca4b0 |
| [investment_framework_compact.md](../../../../framework/investment_framework_compact.md) | 5fd0138ef1b1c83fd6a4143ee598b3ff7936858009b66654dc5bf3df248dfc67<br>f1f2f388e199a6a70ae7e1e4a8e13e7b6bd97ee5eba18a5f772f12620356340d | 0c0cd08428822b9f3ff9f7f50d02990a6e9b4db783d683cfb5a87f3ffbd5f362<br>c768fc676bf4798482ae11d6d46a7704a2b14ba06c2b1bb8efbc882ca0ff61ff |
| [stock_research_common.md](../../../../framework/stock_research_common.md) | 2b80fbca0a7c45b7491145bf85017b8fb8f50a8bdd068000b830423498e3d725<br>2b80fbca0a7c45b7491145bf85017b8fb8f50a8bdd068000b830423498e3d725 | 6d4229b8357867096eeba6d60a4ee7331f22881ec860bb67a444f84ba850c2f0<br>6d4229b8357867096eeba6d60a4ee7331f22881ec860bb67a444f84ba850c2f0 |
| [dividend_framework.md](../../../../framework/dividend_framework.md) | 5f3620e8eef6851f6450642407c4a24c629de0a132bbd6ad2563691fd8c26868<br>5f3620e8eef6851f6450642407c4a24c629de0a132bbd6ad2563691fd8c26868 | a40d88dab3c8dbce1a8f754bc7f3b35da3639bc2d1d2cec7770e17097311ff45<br>a40d88dab3c8dbce1a8f754bc7f3b35da3639bc2d1d2cec7770e17097311ff45 |
| [dividend_framework_compact.md](../../../../framework/dividend_framework_compact.md) | 82b06b812ea01ad38cbcb6a281f686bf3b882835f60defd353ad1881312d17e4<br>82b06b812ea01ad38cbcb6a281f686bf3b882835f60defd353ad1881312d17e4 | bee37897ee0d9230b47b1ce49082108e97dac6d3826cea60ebd7543331531866<br>bee37897ee0d9230b47b1ce49082108e97dac6d3826cea60ebd7543331531866 |
| [dividend_report_template.md](../../../../framework/dividend_report_template.md) | a406ac565af841256b57464f5c23a5ec79b2cd4d48a58db10b0ae83409022297<br>a406ac565af841256b57464f5c23a5ec79b2cd4d48a58db10b0ae83409022297 | 15059b24333612db95c254f911ebe831cff793bb57f20d2c4209a53672972b85<br>15059b24333612db95c254f911ebe831cff793bb57f20d2c4209a53672972b85 |
| [ai_business_supplement.md](../../../../framework/ai_business_supplement.md) | 7506667cf95dbd0a0d7d1dbd88761cd13eee9293d7ce3d4aa7805441dfedcbe0<br>7506667cf95dbd0a0d7d1dbd88761cd13eee9293d7ce3d4aa7805441dfedcbe0 | 7506667cf95dbd0a0d7d1dbd88761cd13eee9293d7ce3d4aa7805441dfedcbe0<br>7506667cf95dbd0a0d7d1dbd88761cd13eee9293d7ce3d4aa7805441dfedcbe0 |
| [drug_pipeline_supplement.md](../../../../framework/drug_pipeline_supplement.md) | e98bcae26d48a6baf2871d574bd2273b95cc57201b54240235f4cd46f44849ca<br>e98bcae26d48a6baf2871d574bd2273b95cc57201b54240235f4cd46f44849ca | e98bcae26d48a6baf2871d574bd2273b95cc57201b54240235f4cd46f44849ca<br>e98bcae26d48a6baf2871d574bd2273b95cc57201b54240235f4cd46f44849ca |

## 七　验证与后续观察

**验证范围更正**　更正 r4 第七节对专项实跑快照的描述。八份文件的方法指纹一致，其中六份全文相同。普通正文与精简版只在动态市场观察区不同，实跑使用 12 月 13 日观察，正式版接续 12 月 20 日周更。 撤回[上一版报告](investment-2026-12-20-adaption-report-r4.md)中把专项实跑快照与合并版等同为全文一致的表述。只更正核验范围，方法、执行流程、周更判断和待复评状态均未改变。继续引用 r4 按实际合并版本冻结的八份文件。

| 专项实跑快照 | 当时文件的完整 SHA-256 |
|---|---|
| investment_framework.md | ecf885ebc501798c0d46a2baa4985ac70ff5e8dfe0133e1e4b9f7ce63bf49c3f |
| investment_framework_compact.md | bc91dc5d10f3dd034583e9637af64edcfb49aec2f6c0e8c552195f7834c3f6da |

发布分支的框架治理、四个技能入口结构检查和本地 1,803 项离线测试通过。八份冻结副本与实际合并提交逐字节一致。接续原 58 项待复评、7 项来源撤回和 5 项表述纠错，不把方法修订记成复评完成。既有本机档案依赖不变。

后续按真实新批次分别统计首次预检、修订、提交稿哈希、正式验收、T1 用途审核及第三模型触发原因。单股实跑和离线验证不能推断总体通过率或投资效果。

## 八　精简版同步

两轨正文及精简版均同步方法标记、现金流和交付要求。方法治理检查与动态观察区比对通过，未改分流阈值。字节数及行数按原版到新版列示。

| 文件 | 字节 | 行数 |
|---|---:|---:|
| investment_framework.md | 114147 → 114892 | 1054 → 1058 |
| investment_framework_compact.md | 101607 → 102425 | 827 → 833 |
| stock_research_common.md | 53415 → 59213 | 213 → 234 |
| dividend_framework.md | 20169 → 20819 | 116 → 118 |
| dividend_framework_compact.md | 10532 → 11267 | 31 → 35 |
| dividend_report_template.md | 4096 → 4625 | 31 → 33 |
| ai_business_supplement.md | 6099 → 6099 | 31 → 31 |
| drug_pipeline_supplement.md | 6360 → 6360 | 34 → 34 |
