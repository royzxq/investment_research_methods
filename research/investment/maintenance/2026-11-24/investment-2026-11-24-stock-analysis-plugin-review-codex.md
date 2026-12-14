# stock-analysis-plugin 对现有投资框架的补充价值

评估日期为 2026-11-24（北京时间）。以本地投资框架提交 `fcf9ae5` 和插件 2026-11-23 的提交 `1d98e974` 为准。插件包版本为 0.2.11，实际统计到 75 个工具定义和 21 个技能。以下结论来自固定提交的实现、公开数据抽查和本仓既有取证记录。[插件源码快照](https://github.com/Weaxs/stock-analysis-plugin/tree/1d98e97424f7adbf33ef1fad84295129a4d67de2)

**建议优先用公告检索找回上次研究以来的原始披露，用境内 ETF 持仓明细核对个股与基金的重叠。** 前者能把现有的巨潮、披露易查找步骤做成一次明确的调用，后者能给个股 R22 和主题 ETF 评审提供可核对的持仓底表。研究员仍须回答盈利如何兑现、现金归谁、未来可分配多少、当前价格隐含什么。现有证据支持工具接入评估，尚不足以修改估值方法或买卖条件。[本仓取证流程](../../../../.agents/skills/stock-research/references/data-acquisition.md) · [股票共享规则](../../../../framework/stock_research_common.md)

## 实测发现

| 检查 | 结果 | 对研究的影响 |
|---|---|---|
| 比亚迪 A/H 三季报检索 | 用不带 API 凭据的插件 CLI，分别查 002594 和 01211.HK，窗口为 2026-10-26 至 10-31，类别 quarterly。巨潮返回 10-30 的中文报告，披露易返回 10-29 的英文报告。两次各命中一份，未标截断，两个 PDF 链接均与 11 月 3 日独立存档逐字一致。 | 降低重复查主体和找附件的操作成本。两次均返回 `body_extracted=false`。同一发行人的两地版本分别保留披露日期与语言，只算一项经济事实。两次命中不能估计通用召回率。[巨潮原报](https://static.cninfo.com.cn/finalpage/2026-10-30/1225641442.PDF) · [披露易原报](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1029/2026102900816.pdf) · [本仓原链接清单](../2026-11-03/evidence/dsh-plugin-evaluation.json) |
| 512480 半导体 ETF 的半年报股票明细 | 实际运行 `get_etf_details` 的半年报持仓获取函数。返回 2026-06-30 的 120 行。核对基金中报第 41–44 页，指数投资 87 行、积极投资 33 行，总数相符。第一行兆易创新占净值 7.82%，与原报一致；插件为 2,438,600 股，原报为 2,438,583 股。上游网页以万股展示，乘回 10,000 后多出 17 股。 | 可以找共同重仓、估算主题重叠。计算精确持股量时回到原报。半年报持仓日期为 6 月 30 日，报告送出日期为 8 月 31 日，历史研究应按实际可见日使用。基金持股、指数成员和当日申赎篮子分别取证。[基金中报第 41 页起](https://pdf.dfcfw.com/pdf/H2_AN202608301828741709_1.pdf#page=41) · [插件持仓解析](https://github.com/Weaxs/stock-analysis-plugin/blob/1d98e97424f7adbf33ef1fad84295129a4d67de2/tools/value_data.py#L1301-L1374) |
| 公告变化的不可比期间 | 给 `analyze_disclosure_changes` 输入两份合成材料，前期是 FY2025 全年收入 120 亿元，后期是 H1 2026 半年收入 72 亿元，单位与“合并”标签相同。工具标记 `comparable=true`、差额 −48、增幅 −40%。源码检查单位与会计口径，保存了期间但未校验期间长度。 | 用变更行及来源定位修订。同比、环比和累计转单季由现行财务口径核对后再算。另一个工具 `compare_stocks` 会检查同行期间标签是否相同，两者行为有差异。[公告与同行比较实现](https://github.com/Weaxs/stock-analysis-plugin/blob/1d98e97424f7adbf33ef1fad84295129a4d67de2/tools/stateless_analysis.py#L842-L944) |

在临时检出的插件源码上，选跑了公告、港股通名单、同行/快照比对、DCF 和组合压力等相关上游用例，**26 项通过，140 项未选**。这些是离线行为测试。联网样本覆盖一家公司两个市场的目录及一只基金的持仓子功能；基金仅核总行数与首行，未逐项核完。全流程耗时、漏报率、付费港股财务库和策略收益均未验证。

## 在现有工作流里怎样使用

| 优先级 | 场景 | 具体用途与边界 |
|---|---|---|
| 第一 | 个股财报及重大事项复评 | 以“上次研究截止日至本次截止日”为窗口调用 `get_announcements`，得到主体、标题、日期、原文 URL 和截断标志。重大风险检索还要看不带类别的目录，以免遗漏更正、补充或其他类别。港股实现一次最多载入 500 行且输出只保留日期，截断时缩短窗口，盘中判断再核发布时间。原 PDF 接本仓已有读取、核页及来源留存。11 月 19 日账号抽样时 Tushare 的 `anns_d` 权限受限，插件提供了一条实测有效的公开入口。[公告实现](https://github.com/Weaxs/stock-analysis-plugin/blob/1d98e97424f7adbf33ef1fad84295129a4d67de2/tools/value_data.py#L1552-L1753) · [Tushare 抽样记录](../../studies/tushare-capabilities/2026-11-19/investment-deep-2026-11-19-tushare-capabilities.md) |
| 第一 | R22 的可投资替代与主题 ETF 穿透 | 已选定一只同业 ETF 后，用 `get_etf_details` 的披露持仓核对个股敞口，也可对比两只境内 ETF 的共同重仓，再判断买个股比持基金多承担了什么。该接口限境内场内 ETF；港股上市的 02800、场外联接基金、全市场反查某股被哪些基金持有，均需走各自入口。已有 ETF 快照处理费率、跟踪差异、02800 净值日期等，正式评审沿用其口径。[R22](../../../../framework/stock_research_common.md#66-etf流动性与相对行业表现r22) · [ETF 框架](../../../../framework/etf_framework.md) · [ETF 取数](../../../../scripts/etf_data.py) |
| 第二 | 普通股财报复评与跨公司核对 | 用 `analyze_disclosure_changes` 找新旧文本的增删行，例如回购用途改变、资本开支承诺修订。用 `compare_stocks` 复算预先整理的可比指标，用 `compare_analysis_snapshots` 区分字段消失、取数失败和恢复。资料要由调用方提供，原报告段落、会计口径、币种和披露时间仍需留底。项目已有数据健康检查及按页补证，这些小工具主要节省逐项比对的工时。[无状态比较实现](https://github.com/Weaxs/stock-analysis-plugin/blob/1d98e97424f7adbf33ef1fad84295129a4d67de2/tools/stateless_analysis.py#L842-L988) · [已有读取与补证](../../../../.agents/skills/stock-research/references/data-acquisition.md) |
| 按缺口使用 | 港股初筛、长周期财务和境外可比公司 | 港股通筛选合并沪深两所买卖名单，南向持股可取港交所披露日及比例。筛选快照可能漏覆盖或剔除缺 PE/PB 的公司，尤其影响亏损成长股。港股非金融公司可选理杏仁多期财务，需相应授权，回退后要读实际期间与来源。本仓已有 AKTools 港股样本，首次核报的增量取决于该公司究竟多出哪些期间和字段。境外业务用美股 SEC 文件核对客户或同业资本开支时有帮助，申报数据需配置 SEC 联系标识。[名单与持股](https://github.com/Weaxs/stock-analysis-plugin/blob/1d98e97424f7adbf33ef1fad84295129a4d67de2/tools/value_data.py#L533-L615) · [理杏仁财务](https://github.com/Weaxs/stock-analysis-plugin/blob/1d98e97424f7adbf33ef1fad84295129a4d67de2/tools/lixinger.py#L25-L120) · [已有 AKTools 样本](../2026-11-03/investment-2026-11-03-dsh-plugin-rollout-codex.md) |
| 按缺口使用 | 红利股台账 | 用 `get_dividends` 和公告检索列出待查的派息事件、每股金额、除息日和实施状态。区分单股历史、行情商股息率和港股指定财年排行榜，后者采用供应商财年股息率。共享 C0 自动分流需要同日 TTM 税前股息率与中国十年国债，HD3/HD4A 还要求普通与特别分配、新买入者的权利、未来可分配现金与资本约束。把普通分红、特别分配和汇率交由原公告裁定。银行等金融股另查监管资本与资产质量。[分红实现](https://github.com/Weaxs/stock-analysis-plugin/blob/1d98e97424f7adbf33ef1fad84295129a4d67de2/tools/value_data.py#L798-L1118) · [红利框架](../../../../framework/dividend_framework.md) |

## 对估值、策略与期货的判断

- **普通股估值。** 插件的 FCFF 计算器可用同一组显式假设复算终值占比及资本成本、永续增长率的敏感性。现金、债务、少数股东权益等项目省略时按零处理。现有引擎已经能分部估值、逐项记录权益调整的来源，并反解现价要求的终局利润率。估值分位只统计正值，遇到周期亏损还要核样本窗口。用于会改变 V50、P1 或 T1 的判断时，新增证据须先落到经营假设或资本桥上。[插件 DCF](https://github.com/Weaxs/stock-analysis-plugin/blob/1d98e97424f7adbf33ef1fad84295129a4d67de2/tools/stateless_analysis.py#L199-L311) · [本仓估值实现](../../../../scripts/research_valuation.py) · [历史分位实现](https://github.com/Weaxs/stock-analysis-plugin/blob/1d98e97424f7adbf33ef1fad84295129a4d67de2/tools/value_data.py#L95-L111)
- **组合与回测。** 给定持仓、汇率和冲击，组合工具能拆出损失贡献，适合比较两个持仓方案。现有 ETF 评审已有固定压力情景及主题预算。插件的事件窗口、次日开盘成交和滚动样本外验证可用于独立研究假说；交易限制取决于行情字段，日线回测未模拟排队、部分成交和市场冲击。均线、情绪、综合打分及短期胜率目前没有本仓证据支持成为仓位或交易规则。[插件工具边界](https://github.com/Weaxs/stock-analysis-plugin/blob/1d98e97424f7adbf33ef1fad84295129a4d67de2/docs/tool-behavior.md) · [回测成交假设](https://github.com/Weaxs/stock-analysis-plugin/blob/1d98e97424f7adbf33ef1fad84295129a4d67de2/docs/backtest-dsl.md) · [本仓 ETF 择时检验记录](../../../../docs/context/etf-timing-validation.md)
- **国内期货。** 股票市场状态与信用指数可作宏观背景。插件工具清单未提供国内商品期货所需的真实合约双腿结算、仓单与交割成本链、合约级保证金及账户容量，对 T/V 核心流程的直接补充很小。[插件工具定义](https://github.com/Weaxs/stock-analysis-plugin/blob/1d98e97424f7adbf33ef1fad84295129a4d67de2/tools/tool_schemas.json) · [期货框架](../../../../framework/futures_framework.md)

## 接入取舍

若安排一次试点，选历史上已有核页记录的 A/H 公司和已核过持仓的境内 ETF，和现有流程使用同一截止日、同一原文基准。分别记关键公告漏了几份、有没有把未来披露带回历史、ETF 日期及权重与原报差多少、研究员核到可引用原文花了多久。把“原文找对且少花时间”和“新字段足以改变原判断”分别记录。确认有增益的工具可在个股研究的按需取证入口启用；公告及持仓之外的工具待真实缺口出现再选。上游提供 MCP 和独立 CLI，MCP 只暴露工具，21 个工作流可独立选择。本次在临时目录调用源码，本仓交付为评估报告。[接入方式](https://github.com/Weaxs/stock-analysis-plugin/blob/1d98e97424f7adbf33ef1fad84295129a4d67de2/docs/mcp.md)
