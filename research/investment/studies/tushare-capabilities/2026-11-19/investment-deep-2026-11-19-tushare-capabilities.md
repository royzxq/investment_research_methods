# Tushare 能给股票和期货投研框架提供哪些数据

2026-11-19，北京时间。对象为 Tushare Pro、当前工作树的 A/H 股共用规则、普通股票与红利策略，以及国内期货 v3.0。查阅官方目录、接口参数和交易所披露规则，对照仓库采集入口与 11 月 15 日周更原响应，并用当前账号抽查 29 个接口。采用完整调研，仓库内已有按任务保存的 Tushare 数据和国家队持仓来源研究，未发现同范围能力报告。历史样本用来核验字段和权限，研究日期不代表样本行情日期。

**结论。** A 股数据包的量价、历史估值、标准三表已大量接入；增量价值在能直接取得的主营拆分、审计意见和分红实施记录。港股日线可取；用户给出的资产负债表以及其余三项港股财务接口本次均返回权限错误。期货已具备真实月份行情，当前账号还可以取交易所日历、公开费用与仓单。最难补齐的仍是分红可持续性、企业自由支配的现金、期货产业供需与可交割成本，以及实际账户约束。

## 1. 平台的能力和获取方式

| 数据族 | 官方目录提供的内容 | 与当前研究的关系 |
|---|---|---|
| A 股 | 证券主档、日历、停复牌、未复权/复权行情、估值、三表及财务指标、公司事件、股东与质押回购、融资融券、资金流、机构调研、卖方预测和因子 | 个股数据包、预警、同行比较及周更，可用上市、退市和历史成分信息控制样本偏差 |
| 港股、美股 | 各自证券主档、日历、行情及财报，覆盖字段和授权按市场分别规定 | 港股公司研究、境外可比公司和风险背景 |
| 指数、ETF、公募 | 指数及成分权重、行业指数、ETF 行情与复权、份额规模和部分申赎数据、公募净值/持仓/分红 | 为 R22 选可投资替代、算历史相对表现、观察资金变化 |
| 期货、期权、现货 | 国内期货合约与日历、日线、主力映射、结算参数、仓单和部分交易所库存，另有期权合约及行情；现货专题主要列上海黄金 | 国内商品期货信号及合约约束的主要数据来源；期权可作波动率研究原料 |
| 债券、外汇、宏观 | 国债曲线、可转债、债券回购、人民币汇率、银行间利率、国内经济数据、美国利率和部分经济指标、财经日历 | 利差筛选、跨币种换算、风险事件定位及产业背景 |
| 文本及工具 | 公告、政策、研报、新闻和互动问答；另列量化因子库及自选组合接口 | 找文件、查市场预期、整理研究池；公告条款仍须读原文，自选组合不提供券商账户权益或成交回报 |

以上按数据族覆盖，以下按实际框架选取接口。可用 Python SDK，也可向官方 HTTPS 服务 POST 接口名、凭证、参数与字段。应同时检查业务返回码、返回列、日期和身份，以及实际非空行；HTTP 成功本身不足以验收。常规积分分档，另有按产品独立授权。港股财报、港股历史日线、公告、分钟数据的权限要分别判断。目录还含文件交付，例如国内期货历史 Tick 由网盘交付 CSV，无在线 Tick API。[数据目录](https://tushare.pro/document/2) · [HTTPS 调取说明](https://tushare.pro/document/1?doc_id=130) · [权限与频次](https://tushare.pro/document/1?doc_id=290) · [期货历史 Tick](https://tushare.pro/document/2?doc_id=314)

## 2. A 股及每周市场研究

| 框架输入 | 可以直接获取 | 需要计算或补证 |
|---|---|---|
| 量价、流动性、估值分位 | `daily` 日线量价，`daily_basic` 的收盘、换手率、PE/PE TTM、PB、PS TTM、股本、总/流通市值、TTM 股息率，`adj_factor` 复权因子 | 52 周回撤、1/3/5 年历史分位和区间收益按数据包窗口计算。估值现价用未复权价，跨除权的比较注明调整方式；股本万股、市值万元、A 股日线成交额千元。PE TTM 亏损或空值不能用上一次正 PE 补位。[日线](https://tushare.pro/document/2?doc_id=27) · [每日指标](https://tushare.pro/document/2?doc_id=32) · [复权因子](https://tushare.pro/document/2?doc_id=28) |
| 盈利兑现与现金流 | `income.n_income_attr_p` 归母净利，`fina_indicator.profit_dedt/roe_dt` 扣非利润与扣非 ROE，`cashflow.n_cashflow_act/c_pay_acq_const_fiolta` 经营净现金流及购建长期资产支付现金，`balancesheet` 应收、存货、合同负债等 | 先选实际披露日、合并口径及报表版本。累计季度要转单季或 TTM 再同比；经营现金流减购建支出可作初步观察，维持性资本开支、受限现金、母公司可上划金额、金融企业资本约束仍须核附注。[利润表](https://tushare.pro/document/2?doc_id=33) · [资产负债表](https://tushare.pro/document/2?doc_id=36) · [现金流量表](https://tushare.pro/document/2?doc_id=44) · [财务指标](https://tushare.pro/document/2?doc_id=79) |
| 收入结构、治理与减值预警 | `fina_mainbz` 按产品/地区等返回主营收入、利润、成本及币种；`fina_audit` 给审计结果、机构等。季末十大流通股东、质押及回购进展也有表 | 两个财务接口本次均有数据。主营结果要剔除与分项重叠的合计、匹配跨期分部定义；审计意见只是入口。控股股东资金占用、订单回款、资产减值充分性、回购注销对股本的真实影响仍核原文。[主营构成](https://tushare.pro/document/2?doc_id=81) · [审计意见](https://tushare.pro/document/2?doc_id=80) · [股东](https://tushare.pro/document/2?doc_id=62) · [回购](https://tushare.pro/document/2?doc_id=124) |
| 财报、事件和市场预期 | `forecast/express/disclosure_date` 查业绩预告、快报、预约及实际披露日期；`anns_d` 提供公告标题及 PDF 下载 URL；`report_rc` 提供机构盈利预测 | 预告、快报、定期报告各保留版本。公告索引和机构预测分别用于定位条款和观察预期。合同金额、约束力、订单转化、TAM、稳态份额和利润率须研究。公告接口本次权限受限，可走交易所或巨潮原文。[预告](https://tushare.pro/document/2?doc_id=45) · [快报](https://tushare.pro/document/2?doc_id=46) · [披露日历](https://tushare.pro/document/2?doc_id=162) · [公告](https://tushare.pro/document/2?doc_id=176) · [卖方预测](https://tushare.pro/document/2?doc_id=292) |
| 周更市场温度、杠杆、行业与流动性 | `trade_cal/index_daily/index_global/margin` 可取日历、指数和分市场两融读数；`sw_daily` 取申万行业指数。`cn_cpi/cn_ppi/cn_pmi`、`us_tycr.y10`、`vix_index` 可供宏观背景 | 本仓 11/15 周更已存日历、A 股和恒生指数、两融的原响应；11/13 缺深交所及北交所对应该日的两融行，三所合计仍为空。市场宽度、行业超额和分位要按样本对齐；美国 VIX、恒指和期权日线各有自己的标的，不能填 VHSI、50ETF 波指或 SOX 的精确读数。[国际指数清单](https://tushare.pro/document/2?doc_id=211) · [美国 VIX](https://tushare.pro/document/2?doc_id=498) · [中国 CPI](https://tushare.pro/document/2?doc_id=228) · [PPI](https://tushare.pro/document/2?doc_id=245) · [PMI](https://tushare.pro/document/2?doc_id=325) · [美债曲线](https://tushare.pro/document/2?doc_id=219) |
| R22 的可投资 ETF 和历史比较 | `etf_basic` 查跟踪指数，`index_weight` 查月度成分权重，`fund_daily` 查场内行情，`fund_adj` 提供复权因子，`etf_share_size` 可取日份额、规模及可选净值 | 本次 ETF 日线、基础份额和净值均可取，专门的份额规模接口受限。价格收益、含分红收益、净值收益各需匹配口径与区间；南北向/跨境标的还需处理币种和交易日。份额变化乘净值仅为流量估算，不能归因为特定机构；ETF 历史涨幅不能填 R22 前瞻回报。个股净回报、要求回报及价格上限 U 由研究论证后计算。[ETF 主档](https://tushare.pro/document/2?doc_id=385) · [指数权重](https://tushare.pro/document/2?doc_id=96) · [ETF 份额规模](https://tushare.pro/document/2?doc_id=408) |
| 北向与国家队 | 可取已披露时点的股东名称与数量，筛选后去发行人或基金报告核对；北向查询须保留持股所属日和发布日期 | 港交所自 2024-08-19 起，在每季度第 5 个沪深股通交易日公布上季度末北向持股。已有代码请求近 120 日不代表有逐日真实持股可供算净增减。ETF 成交额、资金流估计和十大股东排名也不能还原汇金逐日交易。[港交所披露规则](https://www3.hkexnews.hk/sdw/search/mutualmarket_c.aspx) · [十大流通股东](https://tushare.pro/document/2?doc_id=62) |

在资本变动和 R22 上，另有三组针对性输入。

- 增发接口 `stk_seasoned` 返回发行阶段、实际股数、净募资和发行费。可以据此找到稀释或净现金桥接所需的公告，再核验资金到账、用途及是否已计入期末资产。[上市公司增发](https://tushare.pro/document/2?doc_id=494)
- 沪深基金基础份额 `fund_share.fd_share`（万份）配合同基金同日 `fund_nav.unit_nav`（元/份）可估算相邻日的份额变化金额。本次已用实数验证两表都能取。跨折算、合并和特殊分配日要先调口径，基金净值看公告日；ETF 可实物申赎，估算金额不能直接写成资金实付。申赎清单给篮子和现金替代规则，基金季末实际持仓另取 `fund_portfolio`，注意公告滞后及其披露覆盖。[基础份额](https://tushare.pro/document/2?doc_id=207) · [基金净值](https://tushare.pro/document/2?doc_id=119) · [基金持仓](https://tushare.pro/document/2?doc_id=121) · [沪市申赎篮子](https://tushare.pro/document/2?doc_id=471)
- 对指数中个股自身权重较高的情形，`ci_index_weight_d` 提供中信各级行业指数日度成分及权重，可辅助核算剔除个股自身贡献的行业表现。R22 涉及退出成本时，可另采有授权的 `rt_k` 一档买卖价量和报价时间；压力时段的冲击成本还依赖委托规模及多时段深度。[中信行业日度权重](https://tushare.pro/document/2?doc_id=518) · [实时盘口字段](https://tushare.pro/document/2?doc_id=372)

当前本地自动流程使用的数据包生成器位于相邻仓库。A 股已经请求日线、每日指标、财务四表、预告、快报、披露日历和北向候选数据；研究端优先读已冻结的包，减少重复抓取。港股已有 Tushare 日线及其他行情回退，历史估值和财务有其他供应源；宏观代理也有独立路径。包内既定值与 Tushare 原始返回要区分，例如 52 周回撤、估值分位和 Terminal 算术初值均属派生。V50、最终 P1/T1、风险解除及前瞻行业优势属于研究结论。[数据包实际入口](../../../../../../ai_investment/share_data.py) · [股票 §0 数据契约](../../../../../framework/investment_framework.md) · [共享 §4.1 与 R22](../../../../../framework/stock_research_common.md)

## 3. 港股与红利研究

**用户链接里的腾讯例子。** `hk_balancesheet(ts_code='00700.HK', period='20241231')` 按“证券代码、名称、报告期、科目名、科目值”逐行返回，可加 `ind_name` 查单科目。样例把受限制存款及现金与现金及等价物分开，对净现金估值有直接帮助。单只股票、单次最多 10,000 行，文档标注人民币元；输出未列实际披露日、原报表币种和换算汇率。做历史回测要补港交所公告时间，做港元每股价值要另核原币、归属、股本和换算日。该表本次账号返回权限错误，下述科目来自官方文档示例。[港股资产负债表](https://tushare.pro/document/2?doc_id=390)

| 研究输入 | Tushare 能提供什么 | 对当前框架的处理 |
|---|---|---|
| 港股价格、股本、业绩 | `hk_daily` 未复权日线；`hk_daily_adj` 另含股本、市值、换手及复权因子。港股专用 `hk_income/hk_balancesheet/hk_cashflow/hk_fina_indicator` 覆盖业绩；指标表含归母净利、ROE、每股指标及股利相关列 | 日线本次取到腾讯收盘；三表与指标均无权限。港股财报与日线独立授权。复权因子会回刷，用于历史研究应冻结取数时点。财报期的股利指标须核定义、时间窗和币种。[港股日线](https://tushare.pro/document/2?doc_id=192) · [复权及股本](https://tushare.pro/document/2?doc_id=339) · [利润表](https://tushare.pro/document/2?doc_id=389) · [现金流量表](https://tushare.pro/document/2?doc_id=391) · [财务指标](https://tushare.pro/document/2?doc_id=388) |
| A 股历史股息率、分红事件 | `daily_basic.dv_ttm` 为滚动股息率，单位 %；`dividend` 有预案/实施进度、税前每股金额 `cash_div_tax`、税后列 `cash_div`、登记/除息/派付日、实施公告日 | 当前脚本已使用，两接口本次均成功。C0 将供应商 TTM 作为历史税前代理；字段文档给出除息和报告期筛法，未单列普通/特别分类及税基。同一报告期会有多行预案或分配，应按权利事件去重、辨认中期/末期及普通/特别。历史税后字段不能代入用户渠道净到手金额。[每日指标](https://tushare.pro/document/2?doc_id=32) · [分红送股](https://tushare.pro/document/2?doc_id=103) |
| 自动分流 C0 | A 股 TTM 股息率、同日中债十年国债到期收益率理论上均可从 Tushare 取。后者用 `yc_cb`，国债曲线 `1001.CB`、`curve_type=0`、`curve_term=10`、返回 `yield` 单位 % | 当前账号国债曲线受限。工作树现行实现对两地采用中债公开源；港股用外部港元收盘与历史派息事件构建 TTM。筛选取最近有效股票日（最多 7 自然日），国债须同日，做百分点减法，A 股严格 >2、港股严格 >3.5（默认）。缺数 pending。报告期 `dividend_rate` 缺少日度权利链及口径证明，不能直接替换港股分流输入。[中债曲线接口](https://tushare.pro/document/2?doc_id=201) · [共享 C0](../../../../../framework/stock_research_common.md) · [当前分红脚本](../../../../../scripts/dividend_data.py) |
| 币种、权利与前瞻分红 | `fx_midrate` 提供人民币中间价。样本 2025-03-14 返回 `CNYHKD=92.303`，该序列单位为人民币元/100 港元，折合 0.92303 元/港元 | 中间价可供估值换算，实际支付汇率、派付选择和投资者税费须核公告/渠道。港股分红尚未核到能恢复普通/特别、权利归属、方案阶段及派付日的完整 Tushare 事件接口，沿用 HKEXnews 或发行人原文。C0 允许跨币种筛选，HD6 实际估值利差另配同币种基准。HD3/HD4A 的可持续普通 DPS 要由盈利、现金、资本、分配政策与压力情景推算。[汇率说明](https://tushare.pro/document/2?doc_id=517) · [红利框架](../../../../../framework/dividend_framework.md) |

这里的“当前脚本”指查阅时的本地工作树，包含尚未提交的红利取数变动；线上部署版本未核验。金融企业可分配资本、周期企业维护性开支和母公司现金能力，均需按公司行业及正式披露处理。

## 4. 国内期货 v3.0

| 框架环节 | 可以直接获取 | 本地计算或另取证据 |
|---|---|---|
| G1 真实合约、有效日和流动性 | `fut_basic` 的确切代码、交易所、上市/最后交易日、每手数量、报价单位；`fut_trade_cal` 的分所交易日；`fut_daily` 的量、持仓；`fut_mapping` 的逐日主力月份 | 用真实月份和分所日历算到期剩余交易日、逐腿 20 日日均量。商品数值要用 `per_unit` 配交易/报价单位，不能一律读只适用国债与指数期货的 `multiplier`。滚动主力会换月，映射只辅助选腿。[合约信息](https://tushare.pro/document/2?doc_id=135) · [期货日历](https://tushare.pro/document/2?doc_id=467) · [主力映射](https://tushare.pro/document/2?doc_id=189) |
| G2 趋势 T | M、RB、MA、SR、CF 真实月份的日 `high/low/close`；`vol/oi` 单位手，日线成交额万元。每行核实返回 `ts_code` | 用同一合约 61 个连续完整交易日重算前 20 日突破、Wilder ATR20、波动及退出通道。不能以结算价补收盘。11/13 白糖 SR2701 收 5146、结 5155，前 20 日低为 5154，两个价格落在触发线两侧。这是已存的框架实例。[期货日线](https://tushare.pro/document/2?doc_id=138) · [原响应](../../../../futures/weekly/2026-11-15/evidence/tushare-supplement.json) · [当期判断](../../../../futures/weekly/2026-11-15/2026-11-15-market-research.md) |
| G2 月差经济回归 V | MA、RB、SR 同品种确切近/远两腿各自的同日 `settle` 和量 | 本地算 1:1 月差、三日确认与 61 日波动。两腿和日期保持一致，不拼接换月。独立产业证据、收敛机制、信号前冻结的合理价差区间仍需研究。11/15 周更的三个研究对虽有足够结算样本，仍缺合格事前经济锚。[日线](https://tushare.pro/document/2?doc_id=138) · [期货数据协议](../../../../../framework/FUTURES_DATA_PROTOCOL.md) |
| G2 产业事实及反证 | `fut_wsr` 给分品种/仓库仓单、单位及变化；`fut_holding` 给会员排名；`fut_inv_weekly` 给上期所周度分仓库库存；`fut_rcpt_mat` 给上期所仓单到期量 | 仓单按原单位去合计和重复，分清厂库/仓库、注册库存/产业库存。豆粕仍向产业端取到港、压榨、油厂豆粕库存、提货和地区基差；螺纹仍取同口径产量、厂库+社库、表需/成交和同规格现货。不能以仓单推全国库存或以减产去库推出需求复苏。上期所库存周报本次权限受限。[仓单](https://tushare.pro/document/2?doc_id=140) · [持仓排名](https://tushare.pro/document/2?doc_id=139) · [库存周报](https://tushare.pro/document/2?doc_id=495) · [到期量](https://tushare.pro/document/2?doc_id=496) |
| G3/G4 成本、涨跌停与事件 | `fut_settle` 有公开费用、费率与方向保证金，明确请求非默认 `fee_type/fee_unit/offset_today_fee`；`ft_limit` 有合约上下限价和最低保证金率 %；郑商所 `fut_trade_param`、大商所 `fut_trade_param_dce` 有不同的 tick/限单、限仓或保证金字段；`eco_cal` 给全球财经事件日期、时间和预期值 | 本次公开结算参数成功，其余三个板价/分所参数接口权限受限，可回交易所当期规则。需区分定额/比例、开平/平今及买卖方向，核临时调保、夜盘归属、产业报告原发布时间、双腿报价和执行风险。历史分钟/实时分钟分别授权，只能缩小路径不确定性。[每日结算参数](https://tushare.pro/document/2?doc_id=141) · [涨跌停](https://tushare.pro/document/2?doc_id=368) · [郑商所参数](https://tushare.pro/document/2?doc_id=497) · [大商所参数](https://tushare.pro/document/2?doc_id=502) · [财经日历](https://tushare.pro/document/2?doc_id=233) |
| G5/G6 账户与最终容量 | Tushare 公开数据可给风控计算提供价格、合约单位与交易所基准 | 当日账户权益、可用资金、实际持仓挂单、经纪商加收保证金/手续费、账户限额与成交，取自账户及经纪商。最坏点风险和最终手数由本地工具结合账户快照计算；缺失时保留 `final_lots=null`。[期货框架](../../../../../framework/futures_framework.md) · [风险计算](../../../../../scripts/futures_risk.py) |

已有的 `future_data.py` 日常采集使用 `fut_basic/fut_daily` 和上交所日历作为机械筛查日历。11/15 周更另外用 `trade_cal` 请求了 DCE、SHFE、CZCE 的日历；本次直接测试了专用 `fut_trade_cal` 的大商所返回。分所日历可避免把沪市开市日当作期货合约日历，临时休市和夜盘时刻仍须核交易所。主力映射在现脚本的旧 D8 路线，不属于默认 v3 的 T/V 输入。[期货采集](../../../../../scripts/future_data.py) · [11/15 期货原始响应](../../../../futures/weekly/2026-11-15/evidence/tushare-supplement.json) · [11/15 行情刷新](../../../../futures/refresh/2026-11-15/2026-11-15-signal-refresh.md)

## 5. 当前账号的 29 项只读抽样

选用已结束的历史交易日 2025-03-14、贵州茅台与腾讯的 2024 年年报期，并按接口另选分红、公告及合约样本。从官方 HTTPS 地址读取。成功指服务返回业务码 0、有行且有请求字段；不代表每只证券、任一时期、所有字段都可用。拒绝项均返回服务端权限错误 40203，没有把拒绝或空值当成数据为零。样本记录保存请求参数、返回字段、行数和最多两条公开样例。[第一批原始抽样](../../../../../output/deep-research/2026-11-19-tushare-capabilities/api-sample.json) · [第二批原始抽样](../../../../../output/deep-research/2026-11-19-tushare-capabilities/api-supplement.json) · [ETF 份额替代接口验证](../../../../../output/deep-research/2026-11-19-tushare-capabilities/api-etf.json)

| 查询范围 | 有数据，18 个 | 权限受限，11 个 |
|---|---|---|
| A 股财务、事件、行情 | `daily_basic`、`income`、`balancesheet`、`cashflow`、`fina_indicator`、`fina_mainbz`、`fina_audit`、`dividend` | `anns_d` |
| 港股、利率与汇率 | `hk_daily`、`fx_midrate` | `hk_income`、`hk_balancesheet`、`hk_cashflow`、`hk_fina_indicator`、`yc_cb` |
| ETF | `fund_daily`、`fund_share`、`fund_nav` | `etf_share_size` |
| 国内期货和日历 | `trade_cal`（DCE）、`fut_trade_cal`（DCE）、`fut_daily`、`fut_settle`、`fut_wsr` | `ft_limit`、`fut_trade_param`、`fut_trade_param_dce`、`fut_inv_weekly` |

四个样本说明怎样使用这些返回值。

- **财报可见日。** 贵州茅台 2024 年年报的报告期是 2024-12-31，样本返回实际披露日 2025-04-03。2025-03-14 的行情可以用于当日价格分析，该份年报尚不能用于当日估值。当前取到的修订后历史，还需按披露版本还原。
- **分红重复与状态。** 茅台样本中两行均标为“实施”，每股税前 27.673 元、除息及支付日均为 2025-06-26，但公告日分别为 04-03 和 05-20。直接加总会把同一笔金额翻倍。应核对应实施公告，再按同一权利事件归并；回测时还要排除当时不可见的后续实施状态。文档将 `end_date` 列为输出，正式取数按其已列输入查，再本地核报告期。
- **合约成本与价格。** M2505.DCE 在 2025-03-14 收盘 2901、结算 2890 元/吨；公开交易手续费样本为 1.5 元/手，`fee_type` 为绝对值，费率列为空。读取空费率时应保留定额费用；账户实际费用另核。仓单样本还返回“手”作单位，不能把原数直接写成吨。

- **ETF 份额。** 510300.SH 在 2025-03-13 至 03-14 的基础份额增加 13,320 万份，按 03-14 单位净值 4.1046 元作简单折算约 5.47 亿元。该净值的公告日是 03-15；如用于 03-14 盘中决策会引入未来信息。此例演示字段和单位，并未核验该日一级市场实收金额。

## 6. 现有流程的接入顺序

1. **先用当前账号已验证的增量。** A 股在已冻结数据包之外，按需增加 `fina_mainbz` 和 `fina_audit` 供业务拆分、审计核对；在现有分红台账加入按实施公告、权利日去重的复核。期货优先用分所 `fut_trade_cal`，把 `fut_settle` 的公开费用和 `fut_wsr` 分仓单明细带入已有证据包；跨币种计算可用 `fx_midrate` 复核日期、标价单位和方向。
2. **港股财报是最明确的独立授权缺口。** 若经常研究港股且人工摘三表耗时，港股财报授权可减少录入。即便开通仍须保留发行人原报作披露日、币种、附注及普通/特别分配的依据。中债利率当前已有官方来源，公告已有交易所路径；取数被拒本身不构成购买理由。
3. **按具体问题补高门槛数据。** R22 先用已验证的基础份额与净值；确需专表的规模、更新或覆盖特性时再评估；做交易所公开风控参数的批量核对时再评估板价和分所参数。分钟行情适用于特定盘中路径问题。日频的成功响应不能证明分钟授权或实际成交能力。

本次为能力调研及样本验证。没有更改框架、采集程序或生产权限。账户抽样限定于表中 29 项，当期全市场覆盖率、完整分页、盘中延迟、供应商历史版本以及线上工作流部署状态均未作验收。
