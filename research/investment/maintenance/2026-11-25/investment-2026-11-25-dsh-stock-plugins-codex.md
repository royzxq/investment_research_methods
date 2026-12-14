# DeepSeek Harness 的 A 股和港股研究插件怎么选

核验日期为 2026-11-25（北京时间）。评估对象是 DeepSeek Harness（DSH）的原生插件，以及可通过其 MCP 客户端接入的数据服务。优先考察发布者身份、数据实际来自谁、能否回到原件、缺数据如何表现，以及本仓是否有可复查的调用结果。DSH 上游客户端支持本地 stdio 和远程 Streamable HTTP，具体供应商的认证和版本兼容仍需分别验证。[DSH 客户端实现](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/mcp/mcp-client/src/index.ts)

**选择建议。** A/H 个股公告首选 Weaxs 的 `get_announcements`。日线和标准财务继续用本仓 Tushare MCP，AKTools 作补充。只看沪深盘面，可选 AnacondaKC 的 `dsh-stock-market`。如果要新增商业数据，A/H 财务和研报优先考察 Wind，港股盘中行情优先考察长桥。当前 DSH 生产配置已启用 Tushare、AKTools 和官方搜索。Weaxs 的两个工具已在 Codex 项目配置启用，DSH 目前可复用同股查出的公告事实。[生产配置](../../../../config/research_runtime.production.json) · [本仓工具记录](../../../../docs/context/environment.md)

## DSH 原生插件

| 项目与发布者 | 适合做什么 | 信任依据与使用边界 |
|---|---|---|
| **Weaxs / stock-analysis-plugin**，原生包 `@weaxs/dsh-stock-analysis` | 优先用于 A 股巨潮、港股披露易的公告目录和原文链接。其他可用能力包括行情、筛选、财务和回测。 | 本仓固定 0.2.11 的公告工具有真实调用和原件对照，本轮复核了中国平安与腾讯。返回的类别和期间比较仍可能出错。原生包的安装钩子会准备 Python 环境和依赖；现有 MCP 入口可单独使用公告能力。本轮实测走 Codex MCP，未安装或复测 DSH 原生包。[原生包说明](https://raw.githubusercontent.com/Weaxs/stock-analysis-plugin/main/dsh/README.md) · [固定版本抽查](../2026-11-24/investment-2026-11-24-stock-analysis-plugin-review-codex.md) |
| **AnacondaKC / dsh-stock-market** | 沪深 A 股盘面、K 线、个股事件和新闻。适合需要 DSH 侧栏、希望免密钥查行情的人。 | 作者列出东财、腾讯、新浪、同花顺四家公开接口。工具限定证券代码与参数，按作者说明，切源造成排行、资金流或页面资讯口径变化时会标记 `degraded`。作者明确这些接口没有 SLA。侧栏有恒生指数，个股工具只覆盖沪深。核过作者的接口表和限制，本轮未跑插件。[作者仓库](https://github.com/AnacondaKC/dsh-stock-market) |
| **v587d / capital-generation** | 想在 DSH 交互界面里集中查 A/H 行情、公告、新闻、研报并生成图表时，可作为研究工作台试用。 | 作者按功能列出同花顺 Fuyao、Wind Alice、东财公告及其他来源。部分功能需各家的密钥或额度，生成内容还经过清洗、提炼。看具体字段采用了哪个来源，再决定能否引用。对已有取数和估值流程的项目，增量主要在检索体验，当前证据不足以给整份自动报告背书。[作者仓库与上游分工](https://github.com/v587d/capital-generation) |
| **ashareapi / ashareapi-dsh-plugin** | 想用一个服务做 A 股行情查询时可备选。 | 服务商亲自发布 DSH 连接包，客户端把请求转给自家托管服务。能核实连接包身份，本次所读材料未建立逐字段的原始来源或交易所授权链。服务商注明免费 K 线固定前复权，用其复核历史真实成交价会用错口径。[服务商插件页](https://ashareapi.com/dsh/) · [复权说明](https://ashareapi.com/changelog/) |

## 可通过 MCP 接入的研究数据服务

| 服务 | 适合的缺口 | 已核实的边界 |
|---|---|---|
| **Tushare Pro + 本仓只读 MCP** | A/H 收盘价、A 股估值和标准财务、账号可取的港股财务 | 本仓维护桥接，DSH 和 Codex 共用。此次中国平安 A/H 日线和港股利润表均有真实返回。港股指标名需要精确匹配，接口返回未单列币种。11 月 19 日旧抽查曾遇港股财务权限问题，11 月 25 日本例已成功，其他接口及公司各自核验。[本仓桥接说明](../../../../docs/context/environment.md) · [历次能力抽查](../../studies/tushare-capabilities/2026-11-19/investment-deep-2026-11-19-tushare-capabilities.md) |
| **AKTools / AKShare 项目** | 补取 A/H 财务表或覆盖不同字段 | 上游项目提供 MCP，本仓以前做过 DSH 真实调用及分页。比亚迪 A/H、洛阳钼业样本合计八个字段与公告匹配，港股样本返回缺币种。一条数据若经 AKTools 和另一插件都来自同一财经网站，只算一个来源。[上游仓库](https://github.com/akfamily/aktools) · [本仓验证与局限](../../../../docs/adr/ADR-20261103-dsh-research-tools.md) |
| **万得 Wind AliceMarket** | 需要 A/H 商业数据库、跨市场财务、公告新闻与研报检索时优先评估 | 官方文档明确分别用 `stock_data` 和 `global_stock_data` 取 A 股和港美股行情、财务。数据访问有 Key 和服务权限要求。本次核到供应商与接口说明，未用账号验证授权范围、历史深度或本机 DSH 握手。[Wind 官方项目](https://github.com/Wind-Alice/AliceMarket) · [股票工具契约](https://github.com/Wind-Alice/AliceMarket/blob/main/skills/wind-mcp-skill/references/stock.md) |
| **长桥 Longbridge MCP** | 港股盘中报价、K 线和盘口 | 券商直接发布。开发者行情文档列出基础港股 BMP 约延迟 15 分钟、不支持推送，实时和深度取决于 OpenAPI 权限，App 权限另算。官方 MCP 同时提供账户和交易工具，研究场景只需行情权限与工具。本次核了官方文档，未登录实测。[官方 MCP](https://github.com/longbridge/longbridge-mcp) · [行情权限表](https://open.longbridge.com/zh-CN/docs/quote/overview) |
| **同花顺 iFinD 官方 MCP** | 已有 iFinD 数据授权，要在研究流程检索行情、财务、公告与宏观数据 | 官网明确产品归属和这四类用途。公开入口没有列出具体港股历史财务字段和账号权限，本次未验证。本项与开源插件读取同花顺公开网页是两种数据接入方式。[iFinD 官方入口](https://mcp.51ifind.com/) |

## 本次只读抽查

| 对象与调用 | 结果 | 可支持的判断 |
|---|---|---|
| 中国平安 `601318`、`02318.HK`，Weaxs 公告工具，8 月 17–31 日，类别 `interim` | 巨潮返回 8 月 21 日的中文中报一份，记录类别写为 `other`。披露易返回 8 月 20 日两条记录，其中一条是中期业绩公告。打开中文中报和英文业绩公告，均对应截至 6 月 30 日的同一报告期。 | 这次类别筛选命中了文件，但在结果上再按类别严格过滤会误删 A 股中报。重大事项复评宜先取全类别目录，再读 PDF；数条跨市场记录也可能对应同一经济事实。[巨潮中报](https://static.cninfo.com.cn/finalpage/2026-08-21/1225487480.PDF) · [披露易中期业绩](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0820/2026082000761.pdf) |
| 腾讯控股 `00700.HK`，Weaxs 公告工具 | 11 月 10–13 日的全类别查询返回空。按业绩实际发布日期 11 月 18 日再查，当天的全类别和季度类查询各命中同一份三个月及九个月业绩公告，英文 PDF 共 50 页，主体、期间与港交所中文版相符。 | 工具适用于纯港股例子。返回的目录字段为 `body_extracted=false`，打开文件才取得正文。这里只验证指定文件能找到，未测总体召回率。[英文原件](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1118/2026111800448.pdf) · [中文原件](https://www.hkexnews.hk/listedco/listconews/sehk/2026/1118/2026111800449_c.pdf) |
| 中国平安，Tushare `daily`、`hk_daily`、`hk_income` | 11 月 24 日 A/H 日线均按请求返回一行。2026 年中期港股利润表不带指标名返回 35 行；查“基本每股盈利”返回空表，查“每股基本盈利”返回 5.30。披露易原件载基本每股盈利人民币 5.30 元、摊薄 4.60 元，两项与全表返回相符。 | 实测确认本账号在这个公司和期间可取港股利润表；空表可能来自字段命名。币种和每股口径可以回到附注核实。日线只验证成功返回，未另做收盘价对账。[披露易附注第 16 项](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0820/2026082000761.pdf#page=145) |

就本仓而言，新增能力的优先顺序取决于缺口。需要独立从 DSH 重查原公告时，优先考虑已经核过原件的 Weaxs 公告工具；需要补港股财务覆盖或卖方资料时，再评估 Wind；需要盘中报价时，再看长桥相应行情权限。这轮考察验证了指定数据和原件，未运行新插件的安装脚本，也未对第三方依赖做完整安全审计。
