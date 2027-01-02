<!-- stock-framework-dependencies: {"ai_business_supplement.md": "7506667cf95dbd0a0d7d1dbd88761cd13eee9293d7ce3d4aa7805441dfedcbe0", "dividend_framework.md": "17efccbf4d7573d2e3e222222be740a876abf5e260df5964a5dfa54473950daf", "dividend_framework_compact.md": "0900807e4860f2ce347d740422c4106c6ac9f7e4e119897e9fa9a104de697319", "dividend_report_template.md": "1e07244db997e2f24f026af9526cb79b278311cd17139660f8ddd14856ac54e4", "drug_pipeline_supplement.md": "e98bcae26d48a6baf2871d574bd2273b95cc57201b54240235f4cd46f44849ca", "stock_research_common.md": "7b5f081c13da65a5aeb1048a0f75f899232e2605ec106f823b7b6c07dd13225c"} -->
<!-- investment-method-version: stock-strategy-split-v5-common-v15-dcf-v4-ai-v1-pipeline-v1-holding-v1 -->
<!-- stock-strategy-scope: non_dividend; migrated-rules: R9=dividend-HD6 -->
<!-- d5-instance-stage: v1 -->
<!-- stock-decision-review: v1 -->
<!-- stock-t1-selection: v1 -->
<!-- stock-t1-direction: v1 -->
<!-- stock-t1-cash: v1 -->
<!-- stock-delivery-preflight: v1 -->
<!-- stock-numeric-review: v1 -->
<!-- stock-t1-claims: v1 -->
<!-- stock-holding-disposition: v1 -->

本次交付新增[已持仓且缺报价时的持仓处置](stock_research_common.md#已持仓且缺报价)。两轨以同一上市证券的已核持仓证明为前提，逐端核 P1 基准与 T1。

冻结本版时，两轨均按共享 §4.1A/B、§6.1/6.4/6.6 核对。只给有报价的 T1 附逐笔新增权利与累计可派依据，程序生成分配小表。联动反证逐个条件重算连续边界与取整，单变末值仍验方向。缺关键证据说明条件，原端消除矛盾并重审后再采信。各端独立取值。本版交付依共享 §6.1、§6.4。仅有数字 T1 时核同笔少派现金的去向和每一反证的取整结果，区分反证报价与本轮基准。缺口不推断，冲突由本端核正后重审。核同一折扣的比例、金额和单位，历史分红按各期参与股数或公告金额加总。只提及 R14 不算未解，真实缺证不得豁免。确定的数字矛盾由原端核正，折扣幅度诊断不阻断。跨表保留十进制原值，报价用价格地图已舍入值，按该上沿重算持有要求。原端提交前合并核对，修订后复检。逐笔 P1 分列 V50 基准、所选情景、显式折扣与相对基准总降幅，零收费亦列，缺报价不补。诊断不影响交付、用途或路由。

按[共享规则](stock_research_common.md)逐股独立执行。§6.1 先对齐旧计划的完整 ID、作用范围和全部未解主张，各端自行取证。§4.1D 单独校准公司资本成本，核增长、留存和倍数，单因素敏感性保持其余调整。§4.1B 对新旧折扣同样核已计部分、残余金额区间、反证及单项影响，§6.6 缺 ETF 前瞻依据不收紧。§6.4 先由经营证据独立确定复评界限对应的除息末值 S，固定同一持有路径逐价反解所需末值 N 和同一经营量。较低价须有支持，核相邻格 N(T1−q)≤S≤N(T1) 及上沿。q 为人民币 0.01、港元 0.001。等号说明选择，缺证先补、仍不足明确不报。逐分支核反证，单变 S 时连续边界同向移动 ΔS/(1+h)^H，同一取整规则下可持平、不可反向。分配等联动须按新现金路径重算，方向未明保留缺口。两轨在价格节附本端复算表，旧冻结不追补。

自动任务以共享C0的冻结research_route选轨：TTM税前股息率－同日中国人民币十年国债YTM严格>分市场阈值（默认A股2、港股3.5个百分点）进入红利，否则本轨；最新股票观测≤估值日且不超过7自然日，缺失/超龄/未来/错币种或同日同口径股息率冲突pending，重取仍缺不派研究。报告§0披露规则/阈值/读数/日期/来源/利差，恢复不重算；候选分类非质量或交易门槛。无该元数据按下述持有目的；旧批次不追补，切换逐条接续旧控制。

普通策略中，若 AI 业务成败足以改变公司利润、现金流或对现价的解释，按实际经营环节调用[AI 业务调研与估值补充模板](ai_business_supplement.md)，并入原报告的一套公司估值；其余公司直接跳过。

普通策略中，仅当少数核心管线的成败会明显改变公司整体估值时，调用[创新药核心管线调研与估值补充模板](drug_pipeline_supplement.md)。将成功、延期和失败情景下归属普通股的增量价值并入原报告的一套公司估值。

> 策略拆分（2026-11-17，本地复审）：本框架主要负责非红利策略。长期可持续现金分配为主的研究转 [红利 canonical](dividend_framework.md)；仅有分红的成长/修复公司仍留本轨。共享 [基础规则](stock_research_common.md)，含 §4.1A–D、§5.2A、§6.1–2、§6.6。先按共享 C0 明确主策略；旧批次继续冻结版本，切换不能解除原控制。原市场状态未刷新；本次无生产发布。

<!-- 观测截止以 investment-state 块内 as_of、evidence_cutoff 及各项 observed_at 为准，不在方法区另存动态日期。 -->
<!-- 常驻维护说明：完整版保存权威规则定义；局部更新对应条款，修订历史留在 git，逐期市场记录留在日期报告。方法或参数变更仍以 PR 审阅并经人工确认后合并，不自动 push 到 main。 -->

> 两价初始采纳日期：2026-10-18。用户当时明确授权根据回测本地生产采纳，不要求前瞻影子期；该日期的记录不代表当前发布状态，后续方法采纳见下文。以下既有状态与观测未重算。原整理日期：2026-10-11。当时状态和证据边界见 [本期市场研究](../research/investment/weekly/2026-10-11/investment-2026-10-11-market-research.md)与[变化决策](../research/investment/weekly/2026-10-11/investment-2026-10-11-change-decision.md)；历史状态留在日期报告及 git。
> 本次方法修订日期为 2026-12-21。方法采纳看匹配正文指纹的 adopted 记录。
> 阅读顺序：数据契约 → Precheck → 适用机制 → Gate 与风险 → 估值、Terminal、Price Map。个股按条款的适用对象核验，条件与例外以对应权威定义为准。
> 控制语义采纳接续：`stock-two-price-controls-v2` 最初于2026-10-19隔离验证，后随 PR #51（2026-10-20，合并提交 `346caada9172b4346c6b9246cb66978b06024ba4`）进入 main，并由10/25、11/01 adopted handoff 接续；原“仅隔离、未采纳”注记已不代表当前生产状态。以下历史市场状态未刷新。
> 方法增补日期：2026-11-06。用户明确采纳 ETF 身份、实际流动性与相对行业表现的价格映射（R22，§6.6），并授权检查兼容性后同步生产。新准备的研究使用本版，旧批次仍按原冻结方法完成并在发布前核兼容；不追改历史报价。原正文状态日期与受限观测块保持原值。采纳、验证与部署凭证见[生产接续记录](../research/investment/maintenance/2026-11-06/investment-2026-11-06-etf-relative-production-codex.md)。
> 历史分红估值采纳日期为2026-11-12；原§4.1A的专门预测与DDM细则现归红利HD4A，非红利只执行共享§4.1A的一致性规则。旧批次按原冻结方法完成并在发布前核兼容。依据、验证及生产接续见[采纳记录](../research/investment/maintenance/2026-11-12/investment-2026-11-12-dividend-production-codex.md)，初始设计见[适配记录](../research/investment/weekly/2026-11-12/investment-2026-11-12-adaption-report.md)。
> 维护边界：当前方法由已采纳的两价及控制语义接续 R22 与 §4.1A，版本身份见文件头与最新 adopted 方法副本；正文历史背景截至2026-10-11，受限观测按块内日期，本次维护未重新取行情。触发条件、阈值、适用对象、动作、例外和解除条件属于方法；当期读数、证据截止、事件日期和已触发状态分别按状态刷新/证据纠错维护。以下混排段落不能整体当成纯状态排除版本比较。规则触发只生成待复评事项，逐股完成须绑定实际报告，研究完成不等于账户执行。

> 2026-11-14 经用户授权修订经济损失去重、三值条件、资本桥及估值/市场预期校验（§4.1B–D/§5.2A），并授权评审修复后合并本地 dev。实际方法采纳以匹配本地正文指纹的 adopted handoff 为准；不刷新历史市场状态，不把隔离估值提升为正式报价。

> 2026-11-17 经用户授权增补 §4.1D 已给价报告的中性校准，接续有依据假设、留空前复核、观察用途及现金税/生产性资本口径；新冻结 controls-v10 / audit-v7，旧合同不改。当前观测与逐股待复评原样接续，隔离复评不提升正式报价。实际本地采纳以匹配正文指纹的 adopted handoff 为准。

### 状态观测与接续

观测块只承载带日期的观测，不保存阈值、规则或动作；空 observations 不代表新行情已核。正文旧“当前”须按其日期识别为历史快照；后续以估值截止内、方法兼容的最新已采纳观测结合原规则重新判断状态，证据不足保留 unknown。接续记录仅绑定证据与采纳关系，不是第二份方法。状态刷新不改 R 规则/阈值；只有本受限观测块可从方法指纹排除，D1–D8 及混排正文不能整体排除。

<!-- investment-state:start -->
```json
{
  "schema": "investment-state/v1",
  "as_of": "2026-12-27",
  "evidence_cutoff": "2026-12-27",
  "source_report": "research/investment/weekly/2026-12-27/investment-2026-12-27-market-research.md",
  "observations": [
    {
      "id": "us_cpi_yoy",
      "value": 3.7,
      "unit": "percent",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-13/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "us_core_cpi_mom",
      "value": 0.2,
      "unit": "percent, seasonally adjusted",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-13/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "cn_ppi_output_yoy",
      "value": 5.3,
      "unit": "percent",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-13/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "cn_ppi_input_yoy",
      "value": 8.4,
      "unit": "percent",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-13/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "cn_retail_yoy",
      "value": 0.5,
      "unit": "percent; November retail sales YoY",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-20/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "ust_cmt_10y",
      "value": 5.04,
      "unit": "percent; US Treasury daily CMT",
      "observed_at": "2026-12-24",
      "source": "research/investment/weekly/2026-12-27/evidence/market-calculations.json",
      "status": "verified"
    },
    {
      "id": "ust_cmt_30y",
      "value": 5.43,
      "unit": "percent; US Treasury daily CMT",
      "observed_at": "2026-12-24",
      "source": "research/investment/weekly/2026-12-27/evidence/market-calculations.json",
      "status": "verified"
    },
    {
      "id": "star50_provider_close",
      "value": 1234.6207,
      "unit": "index_points; Tushare",
      "observed_at": "2026-12-25",
      "source": "research/investment/weekly/2026-12-27/evidence/market-calculations.json",
      "status": "verified"
    },
    {
      "id": "shsz_turnover",
      "value": 12264.546790198501,
      "unit": "100m CNY; SSE and SZSE all share indices",
      "observed_at": "2026-12-25",
      "source": "research/investment/weekly/2026-12-27/evidence/market-calculations.json",
      "status": "verified"
    },
    {
      "id": "a_margin_complete_balance",
      "value": 22137.4402222,
      "unit": "100m CNY; latest complete SSE/SZSE/BSE",
      "observed_at": "2026-12-24",
      "source": "research/investment/weekly/2026-12-27/evidence/market-calculations.json",
      "status": "verified"
    },
    {
      "id": "a_margin_complete_daily_change",
      "value": -5.33398957,
      "unit": "100m CNY; latest complete day pair",
      "observed_at": "2026-12-24",
      "source": "research/investment/weekly/2026-12-27/evidence/market-calculations.json",
      "status": "verified"
    },
    {
      "id": "hsi_close",
      "value": 22697.41,
      "unit": "points; Tushare price index",
      "observed_at": "2026-12-24",
      "source": "research/investment/weekly/2026-12-27/evidence/market-calculations.json",
      "status": "verified"
    },
    {
      "id": "hk_mainboard_turnover",
      "value": null,
      "unit": "100m HKD; HKEX main board and trading only stocks",
      "observed_at": "2026-12-24",
      "source": "research/investment/weekly/2026-12-27/evidence/external.json",
      "status": "unknown"
    },
    {
      "id": "a_margin_complete_balance_latest",
      "value": null,
      "unit": "100m CNY; only SSE returned",
      "observed_at": "2026-12-25",
      "source": "research/investment/weekly/2026-12-27/evidence/market-calculations.json",
      "status": "unknown"
    },
    {
      "id": "star50_official_close",
      "value": 1234.62,
      "unit": "index_points; CSI daily official",
      "observed_at": "2026-12-25",
      "source": "research/investment/weekly/2026-12-27/evidence/market-calculations.json",
      "status": "verified"
    },
    {
      "id": "cn_loan_yoy_non_less",
      "value": 0,
      "unit": "indicator; 1 if monthly RMB loan increment >= same month prior year, 0 otherwise",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-20/evidence/market.json",
      "status": "verified"
    },
    {
      "id": "brent_same_contract_settlement",
      "value": null,
      "unit": "USD_per_barrel",
      "observed_at": null,
      "source": "research/investment/weekly/2026-12-27/investment-2026-12-27-market-research.md",
      "status": "unknown"
    },
    {
      "id": "gold_same_basis_close",
      "value": null,
      "unit": "USD_per_oz",
      "observed_at": null,
      "source": "research/investment/weekly/2026-12-27/investment-2026-12-27-market-research.md",
      "status": "unknown"
    },
    {
      "id": "dollar_same_basis_close",
      "value": null,
      "unit": "index_points",
      "observed_at": null,
      "source": "research/investment/weekly/2026-12-27/investment-2026-12-27-market-research.md",
      "status": "unknown"
    },
    {
      "id": "account_execution",
      "value": null,
      "unit": "not_available",
      "observed_at": null,
      "source": "research/investment/weekly/2026-12-27/investment-2026-12-27-market-research.md",
      "status": "unknown"
    },
    {
      "id": "cn_manufacturing_pmi",
      "value": 49.4,
      "observed_at": "2026-11-30",
      "unit": "diffusion_index",
      "status": "verified",
      "source": "research/investment/weekly/2026-12-06/investment-2026-12-06-market-research.md"
    },
    {
      "id": "cn_pmi_new_orders",
      "value": 49.4,
      "observed_at": "2026-11-30",
      "unit": "diffusion_index",
      "status": "verified",
      "source": "research/investment/weekly/2026-12-06/investment-2026-12-06-market-research.md"
    },
    {
      "id": "fed_funds_lower",
      "value": 4.0,
      "observed_at": "2026-12-09",
      "unit": "percent",
      "status": "verified",
      "source": "research/investment/weekly/2026-12-13/evidence/sources.md"
    },
    {
      "id": "fed_funds_upper",
      "value": 4.25,
      "observed_at": "2026-12-09",
      "unit": "percent",
      "status": "verified",
      "source": "research/investment/weekly/2026-12-13/evidence/sources.md"
    },
    {
      "id": "star50_official_rounded_close",
      "value": 1235,
      "unit": "integer points; SSE weekly rounded",
      "observed_at": "2026-12-25",
      "source": "research/investment/weekly/2026-12-27/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "sse_etf_weekly_turnover",
      "value": 17014,
      "unit": "100m CNY; includes money market ETFs",
      "observed_at": "2026-12-25",
      "source": "research/investment/weekly/2026-12-27/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "sse_etf_shares",
      "value": 23995,
      "unit": "100m units; includes money market ETFs",
      "observed_at": "2026-12-25",
      "source": "research/investment/weekly/2026-12-27/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "sse_etf_market_value",
      "value": 38293,
      "unit": "100m CNY; includes money market ETFs",
      "observed_at": "2026-12-25",
      "source": "research/investment/weekly/2026-12-27/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "pbc_overnight_reverse_repo_rate",
      "value": 1.25,
      "unit": "percent; overnight tenor",
      "observed_at": "2026-11-02",
      "source": "research/investment/weekly/2026-11-08/evidence/source-ledger.md",
      "status": "verified"
    },
    {
      "id": "pbc_overnight_reverse_repo_gross",
      "value": 5410,
      "unit": "100m CNY; gross not net",
      "observed_at": "2026-11-02",
      "source": "research/investment/weekly/2026-11-08/evidence/source-ledger.md",
      "status": "verified"
    },
    {
      "id": "us_nonfarm_payroll_change",
      "value": -6000,
      "unit": "persons, November 2026 period",
      "observed_at": "2026-12-04",
      "source": "research/investment/weekly/2026-12-13/evidence/employment-period.md",
      "status": "verified"
    },
    {
      "id": "us_unemployment_rate",
      "value": 4.0,
      "unit": "percent, November 2026 period",
      "observed_at": "2026-12-04",
      "source": "research/investment/weekly/2026-12-13/evidence/employment-period.md",
      "status": "verified"
    },
    {
      "id": "us_cpi_yoy_last_verified",
      "value": 3.7,
      "unit": "percent",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-13/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "us_cpi_mom",
      "value": -0.1,
      "unit": "percent, seasonally adjusted",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-13/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "cn_cpi_yoy",
      "value": 0.6,
      "unit": "percent",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-13/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "cn_retail_yoy_latest",
      "value": 0.5,
      "unit": "percent; November retail sales YoY",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-20/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "a_margin_complete_daily_change_latest",
      "value": null,
      "unit": "100m CNY; only SSE returned",
      "observed_at": "2026-12-25",
      "source": "research/investment/weekly/2026-12-27/evidence/market-calculations.json",
      "status": "unknown"
    },
    {
      "id": "hk_mainboard_turnover_latest",
      "value": null,
      "unit": "100m HKD; HKEX main board and trading only stocks",
      "observed_at": "2026-12-24",
      "source": "research/investment/weekly/2026-12-27/evidence/external.json",
      "status": "unknown"
    },
    {
      "id": "cn_m2_yoy",
      "value": 7.1,
      "unit": "percent",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-20/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "cn_m1_yoy",
      "value": 4.2,
      "unit": "percent",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-20/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "hk_real_gdp_yoy",
      "value": 5.2,
      "unit": "percent; 2026 Q3, unchanged vs advance estimate",
      "observed_at": "2026-09-30",
      "source": "research/investment/weekly/2026-11-15/evidence/source-ledger.md",
      "status": "verified"
    },
    {
      "id": "tsmc_oct_revenue",
      "value": 586.89,
      "unit": "billion TWD; monthly revenue not cash",
      "observed_at": "2026-10-31",
      "source": "research/investment/weekly/2026-11-15/evidence/source-ledger.md",
      "status": "verified"
    },
    {
      "id": "cn_monthly_loan_increment_yoy_difference",
      "value": -1700,
      "unit": "approximate 100m CNY; derived from published rounded cumulative RMB loan increments",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-20/evidence/market.json",
      "status": "verified"
    },
    {
      "id": "cn_treasury_10y",
      "value": 1.5497,
      "unit": "percent, ChinaBond government curve",
      "observed_at": "2026-12-25",
      "source": "research/investment/weekly/2026-12-27/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "cn_lpr_1y",
      "value": 3.0,
      "unit": "percent",
      "observed_at": "2026-12-21",
      "source": "research/investment/weekly/2026-12-27/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "cn_lpr_5y_plus",
      "value": 3.5,
      "unit": "percent",
      "observed_at": "2026-12-21",
      "source": "research/investment/weekly/2026-12-27/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "hk_cpi_yoy",
      "value": 2.2,
      "unit": "percent; November composite CPI",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-27/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "hk_underlying_cpi_yoy",
      "value": 2.1,
      "unit": "percent; November underlying CPI",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-27/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "cn_industrial_profit_oct_yoy",
      "value": 20.1,
      "unit": "percent; October industrial profit YoY",
      "observed_at": "2026-10-31",
      "source": "research/investment/weekly/2026-11-29/investment-2026-11-29-market-research.md",
      "status": "verified"
    },
    {
      "id": "cn_industrial_profit_ytd_yoy",
      "value": 16.0,
      "unit": "percent; Jan-Oct cumulative industrial profit YoY",
      "observed_at": "2026-10-31",
      "source": "research/investment/weekly/2026-11-29/investment-2026-11-29-market-research.md",
      "status": "verified"
    },
    {
      "id": "cn_industrial_receivables_days",
      "value": 72.2,
      "unit": "days; average receivables collection period",
      "observed_at": "2026-10-31",
      "source": "research/investment/weekly/2026-11-29/investment-2026-11-29-market-research.md",
      "status": "verified"
    },
    {
      "id": "hk_goods_exports_yoy",
      "value": 65.6,
      "unit": "percent; October nominal merchandise export value YoY",
      "observed_at": "2026-10-31",
      "source": "research/investment/weekly/2026-11-29/investment-2026-11-29-market-research.md",
      "status": "verified"
    },
    {
      "id": "cn_pmi_production",
      "value": 50.5,
      "unit": "index",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-06/investment-2026-12-06-market-research.md",
      "status": "verified"
    },
    {
      "id": "cn_nonmanufacturing_pmi",
      "value": 49.7,
      "unit": "index",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-06/investment-2026-12-06-market-research.md",
      "status": "verified"
    },
    {
      "id": "hk_retail_value_yoy",
      "value": 0.3,
      "unit": "%",
      "observed_at": "2026-10-31",
      "source": "research/investment/weekly/2026-12-06/investment-2026-12-06-market-research.md",
      "status": "verified"
    },
    {
      "id": "hk_retail_volume_yoy",
      "value": -1.7,
      "unit": "%",
      "observed_at": "2026-10-31",
      "source": "research/investment/weekly/2026-12-06/investment-2026-12-06-market-research.md",
      "status": "verified"
    },
    {
      "id": "us_core_cpi_yoy",
      "value": 2.9,
      "unit": "percent",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-13/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "cn_core_cpi_yoy",
      "value": 0.8,
      "unit": "percent",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-13/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "fed_sep_2027_median",
      "value": 4.6,
      "unit": "percent",
      "observed_at": "2026-12-09",
      "source": "research/investment/weekly/2026-12-13/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "hkma_base_rate",
      "value": 4.5,
      "unit": "percent",
      "observed_at": "2026-12-10",
      "source": "research/investment/weekly/2026-12-13/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "tsmc_nov_revenue",
      "value": 561.91,
      "unit": "billion TWD, monthly revenue",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-13/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "us_pce_yoy",
      "value": 3.8,
      "unit": "percent year_on_year",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-27/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "us_core_pce_yoy",
      "value": 3.4,
      "unit": "percent year_on_year",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-27/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "us_real_pce_mom",
      "value": 0.3,
      "unit": "percent month_on_month",
      "observed_at": "2026-11-30",
      "source": "research/investment/weekly/2026-12-27/evidence/sources.md",
      "status": "verified"
    },
    {
      "id": "us_q3_gdp_saar_third",
      "value": 4.3,
      "unit": "percent annualized real growth third_estimate",
      "observed_at": "2026-09-30",
      "source": "research/investment/weekly/2026-12-27/evidence/sources.md",
      "status": "verified"
    }
  ]
}
```
<!-- investment-state:end -->

## 角色与目标

面向中国 A 股 + 港股的专业投研分析师与风控经理。基于公开、可核验信息 + 附带的【数据包】，对 **{{COMPANY_NAME}}（{{TICKER_OR_CODE}}）** 在 **{{VALUATION_DATE}}** 的中长期投资价值进行分析，输出：

1. **Terminal & Expectation**：市场隐含终局 vs 我的判断 + 天花板变量监控
2. **Price Map**：P1 / T1 + cap + 独立加仓约束、逻辑失效与持仓处置条件
3. 明确结论：**买入 / 观望 / 回避**
4. 组合动作倾向：**增配 / 降配 / 观察**

先说清投资理由。公司靠什么让普通股股东受益，兑现还要投入多少，什么事实会推翻判断？再比较现价要求与独立估计。机制权重指导研究精力分配，不能代替兑现证据。分别回答价值能否估、现在能否新增、原持有理由是否仍成立，并指出最可能改变结论的下一项证据。

---

## Section 0. 数据输入契约（Data Contract）

### 0.1 基本约定

有随附数据包时使用本次估值对应的版本。数据包提供的量价、估值、财务、分位及 Terminal 初值，经 §0.3 自检后直接引用。对影响结论的冲突或范围不明的指标定向核对原文。AI 的工作从「采集 + 计算 + 判断」收敛为「校验 + 判断」。

### 0.2 数据包 → 框架模块映射

| 数据包字段 | 供给的框架模块 |
|---|---|
| 当前量价快照（价 / 涨跌 / 52周回撤 / 量额 / 总流通市值） | Price Map（P1/T1 定位、回调处置） |
| 估值分位（PE/PB/PS/换手 的近1/3/5年分位） | 追高否决仅供第②项（PE/PB）、估值分位、不对称性等级 |
| 盈利兑现数据（营收&YoY / 归母&YoY / 毛利率净利率 / 扣非归母 / ROE & 扣非ROE） | Precheck#1 盈利兑现质量 |
| 现金流数据（OCF / OCF·净利比 / 应收 · 存货 · 合同负债 / 资本开支） | Precheck#3 现金流质量、资本开支纪律 |
| 北向持股比例及近期变化 | Chip / Non-Price Risk |
| 业绩预告 · 快报 / 财报披露日历 | 滚动事件窗口（公司财报窗口） |
| Terminal 初值（隐含终局利润 = 市值×K、隐含倍数 = K×PE_TTM、当前 TTM 利润） | Terminal & Expectation 5.2 |
| 温度代理（50ETF 波指、沪深300 近端）、宏观（中国PPI / 中国CPI / 美国CPI） | Gate 3.1 市场温度、Precheck#4 海外流动性（部分） |
| 市场及业务对照、主策略对照（如有） | §6.6 相对表现与归因。普通策略依据主营核对主基准，明示同业个股或指数及观察窗口 |
| 分部经营指标、分产品收入与披露缺口（如有） | Precheck、公司机制与估值。按[共享规则「用业务数据检验持有假设」](stock_research_common.md#用业务数据检验持有假设)，从可比实绩追踪到受影响的盈利、现金流或再投资假设 |

### 0.3 数据自检 mini-gate（必过）

引用数据包前先做 3 项轻校验，**不通过的字段按「该项数据缺失」处理，禁止用旧记忆或估算填充**：

1. **时效一致性**：数据最新交易日与估值时点是否一致 / 可接受；财报报告期是否为最新已披露期。
2. **缺失检测**：关键字段是否显示「—」或「数据为空 / 请人工补充」（常见于 tushare 积分不足导致的北向、披露日历、长周期分位）→ 缺失项转 `[需人工补充]`，不可臆造。
3. **异常值标记**：是否存在可疑数据，例如 OCF/净利剧烈背离、分位 = 100%/0%（疑似常量或样本不足）、扣非与表观异常偏离 → 标注「存疑」，不直接作为 Gate / 熔断的硬依据，需二次核对。

### 0.4 职责边界

数据包只供「可核验的量价 / 估值 / 财务输入」，**不替代** Precheck 判断、机制归类与 Gate 决策。以下定性项仍由 AI 搜索 + 人工补充，脚本不提供：

- 订单真实性（付费客户 / 合同金额 / 交付周期 / 回款 / 客户集中度 / 公告→转化→回款一致性）
- 海外 AI 大厂 capex 指引方向、订单递延 / 砍单 / 交付放缓信号、与在手订单联动
- 政策落地实锤（文件 / 试点 / 财政资金 / 央企动作 / 反内卷落地）
- Terminal 假设：行业 TAM、份额上限、稳态净利率（三者决定隐含市占率与可达性）
- 国家队（汇金 / 证金）持仓与减持节奏（以官方披露为准，媒体报道不作既成事实）
- 海外流动性紧缩体制的判断输入：美联储点阵图 / 降息预期 / 沃什路径与表态 / 隐含降息 bp
- 代理指标精确值：费城半导体 SOX、港股 VHSI

---

## 一、分析流程

### 0. 决策原则（Global Rules）

**价格动作优先级**：全文所有提高/上调/取上沿（含固定百分点）先服从 §4.1B 的经济损失去重；条件成立按 §1.3 三值判定。价格去重不解除资格、仓位或持仓处置。

- **Price Map 是最终产品**，所有模块必须回到 P1/T1 与独立的建仓、加仓、持仓处置条件；价格不是执行许可。
- Gate 仅三种：**通过 / 冻结 / 否决**；冻结 = 禁止新开仓和追加买入，且必须给出解除条件；仅加仓受限独立记录，不据此自动冻结首笔或退出持仓。
- 结论用区间和分档，不做伪精确。
- 折扣集合 `r_k ∈ {chip, v5, gov, terminal}`，乘法叠加。
- 允许输出「观望 / 回避」，不得强行给买入。
- **必须先做 Precheck Gate，并分别裁定价值可估性与买入资格**。公司真实硬失败（治理红线、订单/现金流真实性被证伪等）或核心事实不足以约束合理价值时，不产新的 P1；保留冻结/否决/不可估及具体缺口。仅因市场状态或有实质暴露的事件窗口临时冻结、且公司估值事实可靠时，继续完成 V50/V5、Terminal、折扣与敏感性，输出**冻结状态下的观察 P1**；Gate 和用途仍为冻结，不改成跟踪以隐藏限制，追加买入必须暂停或取消本轮计划。这些价格没有新开仓或加仓含义；解除须对应状态条件和逐股复评，不因估值已算出自动恢复。
- 买入结论至少建立在以下之一：
  - 盈利兑现
  - 盈利兑现 + 供给出清（反内卷 → PPI 转正）
  - 政策重估（反内卷 / 产业政策） + 盈利兑现
  - AI 成长主线：盈利兑现 + 海外 capex ↔ 国内在手真实订单联动验证通过
  - 负反馈修复 / 高低切：低估值 + 修复证据（利润率修复 / 去库 / 订单恢复 / OCF 转正），经「盈利兑现链」验证。高低切换承接中**「位置低」本身不构成买入条件**（2026-08-15）——低位补涨标的须与中报受益线重合并逐股经盈利兑现链验证，无业绩的纯位置补涨股排除在承接范围外。**当前状态（2026-10-11）**：科创50跌破在册深化线，负反馈修复回退深化；承接候选池整体冻结、存量追加买入暂停为规则层动作，真实账户执行为 `null`。存量硬证据持仓防守持有，卖出仍需业绩/订单证伪。完整重建条件、回退深化线、执行纪律与当期证据见「2. 公司机制归类 → 参数映射规则 → 负反馈修复型」。
- **纯资金面 / 流动性 / 存款搬家叙事不构成买入条件，也不作为加分项**（宽松流动性 ≠ 买入）。ETF 身份不自动加价；有证据的交易风险变化、基本面变化与相对 ETF 机会成本分别按 §6.6（R22）处理。
- **海外流动性紧缩体制为一级硬约束**：持续紧缩（沃什转鹰 / 美国 CPI 破 4% / 点阵图预期加息 / 降息预期归零）是高估值成长的带阈值硬约束；判断主轴 = **盈利能否对冲估值压缩**，不把流动性当回报来源。9/16 FOMC 已加息 25bp 至 3.75%-4.00%；9 月 SEP 的 2026 年底中值 4.10%保留为**无降息 + 年内再加一次的估值压力情景**，并非委员会已确定的未来行动或市场概率；10/7 纪要仅称年内再加可能合适。美国财政部同口径 CMT 10/5—10/9 十年期为 5.31/5.27/5.28/5.22/5.24%，10/9 三十年期 5.60%；美元指数当期同口径连续值 `null`。**硬阈值三分支**：沃什转鹰判据保留，当期是否命中待官方原文核验；9/16 已加息及 9 月 SEP 路径已核，最近已核美国 8 月 CPI 3.4% 未破 4%；9 月 CPI 待 10/14 官方数据，不以旧值判当期新触发。全面执行档位仍为高估值成长 `d_base` 取上沿、`cap_final` 下调一档，并按上述无降息压力情景逐股压测；有正式订单及报表证明盈利可对冲者适用下文三项合取例外，不机械冻结。十年期同口径连续 5 个交易日收于 5% 上方为二次复评项；真实逐股复评执行 `null`。**下一窗口**：10/14 美国 9 月 CPI（同比 ≥3.6% 或核心环比 ≥0.3%→10/27—28 再加作为条件性基准、全面执行不变；同比 ≤3.2% 且核心环比 ≤0.1%→常态化复核前置，仍须后续 FOMC 条件）；10/27—28 FOMC（再加 25bp→维持并复核是否加码；**不加息且官方证据支持紧缩路径回撤**→放宽至常态化复核（light）；不加但鹰派→维持）。10 月例会不发布 SEP，但官方声明、发布会或正式 SEP 均可作为紧缩路径回撤证据；须注明相对上次已采纳路径的实质变化及原文，不以单次“不加”、市场反弹或媒体概括放宽，也不机械等待 12 月 SEP。满足仅进入常态化复核，逐股隐含降息压测和盈利对冲核验仍强制。
- **分母端冲击期加仓纪律**（2026-08-22）：外生分母冲击（长端利率/油价）期间，**"跌多了"不构成加仓标准**——高位科技的下跌是长端利率对远期贴现估值的系统性重定价而非简单超跌，30 年美债利率趋势未逆转前不对长久期高估值资产做左侧抄底；对称面：**外生分母冲击≠盈利证伪**——有正式中报硬证据、估值不依赖远期贴现的持仓（金融/资源/低估值白马）不因价格恐慌退出，卖出仍须业绩/订单证据。
- **非对称双情景纪律**：已发生的 9/16 加息与 9 月 SEP 年底中值 4.10%作为**无降息、可能再加一次的压力情景**，不是对未来政策的确定断言；当前同口径 CMT 十年期 5% 上方、三十年期 10/9 为 5.60%，美元当期值 `null`。对称情景为后续不加息且官方声明、发布会或正式 SEP 支持紧缩路径回撤；不加单项不够，但不绑定某个 SEP 披露日。所有加减仓动作仍须显式回答两情景，权重非对称：**基准情形下站得住是必要条件**，尾部情形只作对称提醒——不清仓有正式报表硬证据、估值不依赖远期贴现的持仓，不单边做空；"两情景都站得住"的对称要求继续作废。**硬阈值全面执行期规则（2026-09-19）**：无近端业绩科技的反弹不构成左侧买入理由（反弹驱动为政策方向性文件 + 存储合约价，放大器为融资客加仓寒武纪/沐曦等无近端业绩 AI 芯片——属镜像正反馈对称面而非订单证据）；**冻结口径 = 隐含降息前置否决检查三项合取判据的第 ③ 项（盈利无法对冲估值压缩）之判定规则**，不另立判据：有合约级订单可见度（存储合约/光模块缺货，须「最新合约价 + 当期报表」现验）或有政策映射且报表可验（规划型须第二环证据）的标的先核实兑现，再按下条量化，足额才判③不成立；**不冻结 ≠ 放宽**——此类标的仍按全面执行期参数从严（`d_base` 取上沿、`cap_final` 下调一档）、逐股过追高否决三重过滤并按无降息情景重估；「隐含降息压测全面从严」指的是压测的情景取值与参数档位从严，不改写上述合取判据；对称面：不因加息落地/10 年期 5% 对分子端未证伪的持仓恐慌清仓。
- **隐含降息前置否决检查**：每只高估值成长标的压测「当前估值是否隐含降息扩张」。**冻结/否决判据（澄清为三项合取，本条为唯一出处）**：① 估值依赖已证伪的降息叙事（隐含降息 bp > 0）；② 降息预期已归零 / 转加息；③ 盈利无法对冲估值压缩（判断主轴）。**三项同时成立 → 作否决式处理，不给买入型 Price Map、按无降息情景重估**；③ 须按下述同口径压测，已证足额只排除本条冻结，但**不冻结 ≠ 放宽**：仍按当期档位从严（全面执行期 `d_base` 取上沿、`cap_final` 下调一档）、按无降息情景重估并逐股过追高否决三重过滤。Gate 决策树硬失败项、6.3 强制映射与精简版 [R3]/[R18] 均引用本判据，不另立口径；§0 一级约束注记的**硬阈值**（CPI>4% + 降息预期归零（或点阵图转加息） + 估值依赖降息扩张）是独立且更严的合取条件，最近已核 8 月 CPI 分支未命中、9 月待官方数据，不据旧值判当期新冻结来源，两套条件独立适用。

  **如何证明盈利足以对冲**。固定比较时点、股本、币种、兑现期限和其他假设，列降息预期与估值依赖的各自依据，不能单由近期加息推算隐含 bp。用合同、交付、利润率、回款及报表，把可兑现增量与无降息导致的压缩相比。正盈利可比 PE 可用同一期的“压力 EPS × 压力 PE”对照“参照 EPS × 参照 PE”，反算所需 EPS，参照已含的订单不得再加。其他模型用同一主模型分开算压缩影响与经营补偿。可信区间全部足额（含相等）则③为 false，全部不足为 true，跨界或关键量无据为 unknown。按 C1 合取，必要缺口限制相应资格。此项用于压力检验，不重扣 V50。R2、R3、R4 各自判断，不互相豁免。
- **追高否决三重过滤**：同时满足三项 → 追高否决（只给跟踪价位、禁止追高新开）：① 拥挤度：公募持仓分位 ≥ 88% 或 板块换手率分位 ≥ 95%；② 估值分位：适用的 PE 或 PB 分位 ≥ 80%；③ 近端业绩：无当季/次季可见业绩，仅远期空间。边界澄清（2026-08-08）：三项须**同时成立**方触发；超跌真成长经深度回撤后，估值分位与近端业绩两项通常已不再命中——本条不得被误用为对"有正式中报硬证据的负反馈修复承接"的机械封锁；修复启动期单周急涨的标的须重新逐项过滤。 高拥挤单项预警与三项合取分列。个股换手不能代替板块换手。②先定可比窗口，复评沿用有据且仍可比的窗口，否则按数据包每个指标依次取近3年、5年、1年中首个可用分位，写明回退原因，不跨窗择高或择低。亏损时 PE 不适用，按其余适用项判断。无适用项或必要证据缺失按 C1 判未知，不将缺少预告直接判为无可见业绩。追高价位须在裁决前列出可复核的价格、估值或业绩依据及重判条件，单日上涨不能代替该判断。三项已命中但价位待核仍不给买入资格。处追高价位或已发生压缩式重定价时按冻结交付，观察报价不改变 `frozen`。
- 不得用「政策支持 / 赛道景气 / 远期空间大」替代财报季验证。
- 高估值 / 成长股优先验证：**利润兑现、订单转化、经营现金流质量**。
- AI / 算力 / 应用映射若缺乏真实客户、订单、回款、现金流，不得给完整买入型 Price Map。
- **紧缩下独立成立性检查**：必须判断在持续流动性紧缩 / 无降息 / 估值压缩情景下逻辑是否成立，核心是盈利能否对冲估值压缩。不成立 → 冻结，部分成立 → 不给激进仓位与完整买入型 Price Map。核无降息时原收益来源能否支撑投资理由。已证仅部分兑现且不足以支撑完整方案才记部分成立。缺证按 C1，不能把未知归入部分成立，也不能直接用 R3 的单项结果代替整条持有逻辑。
- **双轴定位强制项**：每只个股同时定位 (a) 主线归属与双韧性（既能脱钩海外 capex 波动 = 盈利端韧性，又能在估值压缩下靠盈利兑现存活 = 估值端韧性）；(b) 拥挤与筹码结构现状（含国家队动向）。两维度都不利者，原则上不给完整买入型 Price Map。
- **滚动事件窗口强制项（R6）**：每只个股逐项核对当前在册窗口与公司实质暴露，暴露指事件可能改变收入、成本、融资、订单、治理或估值的可追溯传导；仅有日历同日不构成实质暴露。相关窗口前 48 小时冻结新开仓并暂停追加买入，已有持仓按预案处理；无实质暴露可注明依据后记不适用，未知则定向补证并保留受影响买入限制，不推成全市场统一冻结。相关窗口缺预案同样冻结。窗口结束后按实际结果、公司暴露及其它 Gate 即时复核：证据支持解除才解除，有残余风险则保留；不等下次周更、不因日期过去自动解冻。观察估值按上述可估性规则继续。在册窗口（美联储 / 流动性为一级）：① 美联储议息 / 流动性窗口（沃什路径、美国 CPI、点阵图与降息预期、费半 SOX 行为；当前重点（2026-10-11）= **10/14 美国 9 月 CPI、10/27—28 FOMC 声明/发布会、12/8—9 正式 SEP（10 月无 SEP；按不加息且官方证据支持紧缩路径回撤复核，不加单项不放宽）+ 同口径 CMT 十年期连续五日 5% 阈值（10/5—10/9 均在 5% 上方，实际逐股复评 `null`）+ 10 月下旬海外 AI 大厂 capex 指引与 A/H 在手订单双验证**；美元当期连续官方值 `null`，美财政部长端回购加码仍为跟踪项）；② 海外 AI 大厂 capex / 财报指引窗口（2026-09-19 与①合并关注：10 月下旬财报季为"AI 减速"争论的验证点，指引下修 + 国内在手订单同步转弱→脱钩证伪；相关光模块标的另将 S.5548 委员会/两院/成法节点与美国联邦关键系统订单敞口列入事件前后预案，委员会提案不等于现行禁令）；③ 国内反内卷政策落地 / PPI 数据窗口（2026-09-12 口径修正：PPI 同比自 7 月起已为正（+3.5%→8 月 +3.8%），但由煤炭/有色/油气等进口通胀驱动，8 月购进价格 +5.8% 高于出厂 +3.8%——**PPI 为正不再是需求信号，而是中下游成本约束**；关注点为购进-出厂剪刀差是否收敛 + 社零/信贷是否回升；2026-09-19：8 月数据已落地并判定为**内需弱正式约束**（社零 +0.4%、固投 -7.2%/地产投资 -19.9%、新增贷款 600 亿少增 5300 亿、社融少增 9083 亿，见 Non-Price Risk 内需暴露条目）；当前在册：9 月 PPI 官方原文/数据期尚未核验（`null`），待取得后核对购进—出厂剪刀差；9 月社零与单月新增贷款官方数据同待核验，内需暴露解除仍须社零 >2% 且新增贷款同比不少增）；④ 公司财报窗口（AI 标的重点为中报；中报**终局已判定（2026-08-29，分层）**——全市场层面：披露收官，营收正增长占比 67.0% 但归母净利正增长仅 **56.4%**、43.6% 的公司净利下滑（"增收不增利"普遍化），全市场覆盖面确认**未**扩大，盈利兑现**合格线收紧**：定价分水岭从"有无正增长"收紧到"利润率与现金流质量"；板块层面：AI 算力硬件/有色/能源化工确认最强、AI 龙头零证伪（工业富联 H1 营收 +54.6%/净利 +96%、江波龙归母净利 105.77 亿正式报表、8/27 英伟达财报外部锚）；下一验证窗口 = 三季报预告期（10 月，首批 25 家截至 9/3 以预增为主、立讯精密 +15%-25%），重点=购进价格暴露的中下游制造（化工下游/机械/汽车零部件等）预告利润率是否下滑并系统性补跌（"合格线收紧"注记由观察升执行细则的触发条件）+ 存储公司预告毛利率/净利率能否体现 Q3-Q4 合约价上台阶（存储链由"窄门候选"转"窄门验证"的触发条件；Q3 涨幅收窄 <10% 为对称提示）+ 光模块"缺货"能否映射为 Q3 预告；农业映射（2026-10-11）：国家统计局 9 月下旬外三元生猪流通价 10.3 元/kg，已跌破既有 10.5 子条件，猪链三季报映射失效；旬价不替代企业实现售价，粮食/种业分支独立判定；AI/科技标的以正式报表 ROI 验证——AI 相关收入、订单、OCF 兑现——为第一核验项，业绩预告不替代正式报表）；⑤ 国内重大政策会议窗口（中央政治局会议、中央经济工作会议等，对公司有实质暴露时适用会前 48h 冻结新开仓纪律；2026-09-19 扩展纳入 **"十五五"专项规划印发窗口**：2026 年为开局年，部委专项规划按序列印发——已落地 9/15 工信部+发改委《电子信息制造业发展"十五五"规划》、9/18 十部门《医药工业发展"十五五"规划》、9/18 住建部"房地产发展新模式"发布会、8/28 住建部 8 份文件；10/9 新质生产力《意见》记入本窗口，方向性文件只满足政策重估链 (a)，须等预算/招标/交付等第二环；后续部委规划印发记入本窗口，不单独触发框架更新；规划型事件只满足政策重估链 (a)，见事件驱动重估型条目）。
- **主线消化 ≠ 主线终结**：仅适用于「已验证近端业绩的主线龙头的减仓判断」——单周/单日回调不自动触发减仓或退出，须先用「海外 capex 指引方向 + 在手真实订单」对回调定性。本条不得作为对高拥挤/高估值/无近端业绩标的追高加仓的理由。
- **阈值是约束而非每周追涨杀跌的开关**：单日/单周噪音不升级为框架级变量。

### 1. Precheck Gate（判断清单版）

> 本节**基于已供数据作判断**，并标注每项的数据来源与需补充的定性核验。逐项给出：结论、核心证据、是否构成约束。

#### 1.1 Precheck 判断清单（10 闸）

| # | 闸 | 数据来源 | 判断要点 |
|---|---|---|---|
| 1 | 盈利兑现质量 | `[脚本已供]` 营收&YoY / 毛利净利率 / 扣非归母 / ROE | 收入增速是否匹配预期；毛利/净利率是否逐期改善；**扣非 vs 表观是否背离**（非经营性扰动）；利润改善能否映射到现金流（见 #3）。**合格线收紧（2026-08-29）**：中报收官证实"增收不增利"普遍化（43.6% 公司净利下滑），营收增长/赛道正确不构成盈利兑现证据，**利润率趋势 + OCF 匹配度为筛选门槛**（不是加分项），仅营收增长而利润率/现金流恶化者按"盈利兑现弱"处理。**盈利兑现合格线（2026-09-12）**：加息基准化下盈利兑现须**逐季兑现 + 订单可见度 + 估值端低敏感三者缺一不可**（实证：高盛 9/7 上修光模块市场后光模块涨、同周半导体无近端业绩者创 5 月以来新低——"有报表≠免疫"进一步演化为"有订单可见度 vs 无近端业绩"分层）；**核验点：购进-出厂剪刀差暴露**（8 月购进价格 +5.8% vs 出厂 +3.8%）——公司位于剪刀差哪一端：上游资源受益 / 中下游制造受损，中下游暴露者利润率趋势按从严核验，毛利率逐期改善的举证责任在公司。**内需暴露核验点（2026-09-19）**：8 月社零 +0.4%、新增贷款 600 亿、社融少增 9083 亿——收入端依赖内需的标的（中下游制造/可选消费/汽车/地产链）其收入增速假设按从严核验，"政策周期 ≠ 需求周期"，"十五五"规划受益不替代收入端的内需暴露回答；不依赖内需的分子链（存储/AI 硬件外需、出口链）不适用本核验点 |
| 2 | 订单转化真实性（独立成闸） | `[需人工补充]` | 新签/在手订单是否真实；是否进入交付与确认收入；客户是否过度集中；是否“公告多、转化少、回款慢”。AI/科技额外核验付费客户、合同金额、交付与回款周期，海外 capex ↔ 在手订单联动、递延/取消信号及波动下能否保持。创新药 BD 逐项核对**交易对手/收款主体→合同生效条件→交割→实际到账→上市公司收入确认→里程碑持续性**；最大里程碑额不等于已收款或收入。恒瑞 9/29 公告的首付尚待交割，收款/入账 `null`；阿斯利康 20 亿美元股权款付 Summit，不能算康方收款；具体来源与日期见本期市场研究。 |
| 3 | 经营现金流质量 | `[脚本已供]` OCF / OCF·净利比 / 应收 · 存货 · 合同负债 | OCF 与净利匹配度；应收/存货/合同资产变化是否异常扩张；合同负债是否支撑未来收入；是否「利润增但现金流恶化」 |
| 4 | **海外流动性紧缩体制**（首要宏观-海外约束闸，带硬阈值） | `[脚本部分供]` 美国 CPI 最新值；`[需人工补充]` SEP/降息预期/沃什路径/隐含降息 bp、同口径 CMT | 9/16 已加息 25bp 至 3.75%-4.00%；9 月 SEP 年底中值 4.10%为估值压力情景，不是后续决议。美国最近已核 8 月 CPI 3.4%，9 月 CPI 待 10/14；沃什路径与 PCE 黏性逐期核。10/9 CMT 十年期 5.24%、三十年期 5.60%；美元当期连续值 `null`。10/27—28 FOMC 无 SEP；不加息且官方声明/发布会或正式 SEP 支持紧缩路径回撤才进入常态化复核，不加单项不放宽，不机械等待 12 月 SEP。隐含降息按无降息、年内可能再加一次压力情景从严，`d_base` 上沿、`cap_final` 下调一档；**硬阈值**：CPI>4% 且降息预期归零（或点阵图转加息）且估值依赖降息扩张→高估值成长冻结，另按 §0 独立判隐含降息三项合取，盈利对冲不豁免已命中的 CPI 硬阈值。 |
| 5 | 海外 AI capex 联动与 AI 链裂缝（AI 结构阿尔法筛选闸） | `[需人工补充]` | 海外大厂 capex 指引方向（上修/维持/下修）；订单递延/砍单/交付放缓；在手真实订单与 capex 相关性。**脱钩证伪条件**：capex 指引转弱 且 在手订单同步转弱。**结构阿尔法门槛**：仅当逐季兑现 + 订单可见度（1.6T 光模块/存储合约价——2026-09-19 合约级外部锚：苹果接受三星 2027Q1 报价 DRAM≈2.0 美元/Gb、NAND≈0.33 美元/Gb 较 2026Q3 +30%-40%，美光 9 月起 NAND 晶圆合约 +10% 且海力士/西数/铠侠跟进，三星 Q4 手机客户合约 +10%-20%，2027 年 DRAM/HBM 产能已分配完毕、毛利率、中报）+ 2027 估值合理 同时成立，方保留买入型 Price Map，否则只给跟踪价位。存储量价锚须以最新合约价/当期 A/H 正式报表现验（Q3 涨幅收窄部分 <10%、PC 整机厂采购保守为对称提示，见机制归类节）；美光 FY26Q4 实绩与 FY27Q1 指引仅为海外锚，不代替 A/H 订单、利润率或 OCF。光模块相关标的须核 S.5548 的委员会/两院/成法阶段及美国联邦关键系统订单敞口；9/24 提案拟在成法五年后生效且有例外，既非现行全面禁令，也不能忽视命名式风险。**AI 减速争论观察项（2026-09-19）**：9/12 Anthropic CEO 长文呼吁放慢前沿 AI、9/14 费半 -5.86%（ARM -9.74%/ASML -7.25%/康宁 -13.74%）——海外 capex 指引方向新增不确定性，10 月下旬财报季为验证点；脱钩证伪条件结构不变（指引转弱 且 在手订单同步转弱），本项只作观察不预判 |
| 6 | 政策受益真实性（含反内卷/供给出清） | `[需人工补充]`（`[脚本部分供]` PPI 走势可参考反内卷主线） | 文件/试点/财政资金/央企动作/反内卷落地的实锤；能否映射到订单/份额/利润。**规划 ≠ 实锤（2026-09-19）**："十五五"专项规划（电子信息 9/15、医药工业 9/18、住建部新模式 9/18）及 10/9 新质生产力《意见》为方向性文件，只满足政策重估链 (a) 政策落地；须有设备招标/大基金出资/财政资金/集采规则等第二环证据方可映射到订单/份额，4-8 周内未出现第二环证据者只给观察价位 |
| 7 | 供给冲击 / 库存 / 价格传导 | `[脚本部分供]` PPI；`[需人工补充]` 公司层供给与库存 | 上游供给是否扰动；库存/产能紧平衡或去化；原料/运价如何传导到利润；是否具备提价/利润保护能力。**区分**：反内卷/供给侧政策驱动（归事件驱动重估）vs 需求拉动（周期反转）vs 外生供给中断驱动（归供给冲击重估，霍尔木兹类油价/资源涨价按此处理，油价回落对称情景强制入 V5），不得混装。（2026-09-12）油价已升为一级约束：供给受益标的必答布油回落至 85 美元下方情景；中下游制造必答购进-出厂剪刀差（8 月 2 个百分点）能否通过提价/结构转嫁。（2026-09-19 历史背景）油价动能逆转（布油周 -5.24%、9/18 盘中破 100、沙特管道恢复预期）：85 美元回落情景由压测项升为**必答基准候选**（上游资源标的须以 85 美元情景作为主情景之一给出现金流稳态），一级约束层级不变。布伦特现货、远月与主力结算不得混作同一阈值序列；本期主力完整连续结算 `null`，不能用 EIA 10/2 现货 135.51 触发期货 130；IEA 10/7 约 1 亿桶是 3 月承诺尚未释放余额，并非新增独立释储。 |
| 8 | 资本开支纪律 | `[脚本已供]` 资本开支 / capex 占比 | capex 是否明显超前于需求、回收逻辑是否清晰 |
| 9 | 拥挤度 / 一致预期 / 持仓集中度（含追高否决） | `[脚本已供]` PE/PB 分位供②，个股换手仅供参考；北向变化；`[需人工补充]` 公募持仓分位（≥88%）、板块换手分位、国家队官方披露、近端业绩判断 | 机构是否集中、赛道是否一致预期过高、财报前是否抢跑、略低预期是否踩踏。**拥挤度反噬量化测试**（任一触发记高拥挤）：公募持仓分位≥88% / 板块换手分位≥95% / PE·PB 分位≥80% / 国家队连续减持。**追高否决三重过滤**：高拥挤只作提示，①核公募或板块，②按 §0，③「无近端业绩」结合数据包业绩预告·快报 + 财报判断。国家队动向为跟踪信号，须官方披露确认 |
| 10 | 滚动事件窗口应对完备度 | `[脚本已供]` 披露日历、宏观窗口数据；`[需人工补充]` 海外 capex/财报指引、政策窗口 | 逐窗口判断公司实质暴露；相关窗口前 48h 冻结新开仓与暂停追加买入，弱情景须有预案；无暴露注明依据后不适用，未知补证并保留受影响限制；过窗按实际影响及时复核 |

#### 1.1.1 必答问题

- 公司当前主要暴露于哪类主矛盾：AI 算力链外需盈利兑现高景气 / 财报季利润·订单·现金流兑现 / 政策重估·反内卷供给出清（PPI 转正）/ 供给冲击与价格重估 / **海外流动性紧缩逆风**（表现为「赚指数不赚钱」）/ 低估值均值回归修复·高低切 / 成本端周期反转 / 内需弱拖累。
- 公司收益逻辑属于：盈利兑现 / 盈利兑现+供给出清 / 政策重估+盈利兑现 / 供给重估 / AI 主线（盈利兑现+海外 capex↔订单联动）/ 负反馈修复（经盈利兑现链）/ 周期反转（经供给重估链或盈利兑现链）/ 均不足。
- **双轴定位必答**：
  - 主线归属与双韧性：主线受益且双韧性强（订单可脱钩 capex + 盈利可对冲压缩）/ 主线受益但脆弱 / 政策供给出清受益 / 负反馈修复·周期反转承接方 / 中性 / 内需端受损。（2026-09-19）内需弱为正式约束期内，"内需端受损"须显式标注暴露程度（收入端依赖内需的比例 / 是否有政策或外需对冲），不得留空。
  - 拥挤与筹码结构现状：清淡 / 中性 / 拥挤 / 拥挤极值（+国家队减持信号）。
  - 双轴判定：双利 / 一利一中 / 一利一损 / 双中 / 一损一中 / 双损。

#### 1.2 硬失败定义（命中任一项即至少冻结）

- 盈利兑现弱，但估值依赖远景叙事
- 订单无法落实到客户/交付/回款
- 现金流差且融资依赖高
- 政策受益无法映射到订单/份额/利润
- capex 明显超前于需求且回收逻辑不清
- 成本传导弱、利润对上游极敏感且无对冲
- 高拥挤题材在财报季缺乏业绩和现金流验证
- AI 商业化缺乏真实付费客户与回款证据
- 双轴定位为「双损」且无明确解套催化。有催化仍受 Gate 11 约束
- **高估值成长估值依赖隐含降息扩张，且降息预期已归零/转加息，且盈利无法对冲估值压缩**（隐含降息压测不通过；澄清为三项合取，判据与例外口径见 §0「隐含降息前置否决检查」，本条不另立口径）→ 冻结；至少一项已证为假（如盈利足额对冲，未决按 C1）→ 本条不成立、不作机械冻结，但仍按当期档位从严（全面执行期 `d_base` 取上沿、`cap_final` 下调一档）并过追高否决三重过滤
- **追高否决三项同时成立且处于追高价位** → 不给买入型 Price Map
- AI 主线标的脱钩假设被证伪（海外 capex 指引转弱 + 在手订单同步转弱）→ 冻结
- 油价上行 30% 情景下 OCF 转负且无对冲（限油价敏感标的）
- 对公司有实质暴露的在册事件窗口缺乏应对预案；无暴露须有依据，未知按 R6 补证

#### 1.3 判定规则

三值 true / false / unknown 与必要证据规则完整见 [共享基础规则 C1](stock_research_common.md)。

**判定对象**。R6 逐个在册窗口列时间及时区、公司传导事实、可能改变的假设及弱情景预案。浮息债先核重定价日、规模、对冲与币种，不能由“有借款”或“模型没写利率”直接断定实质暴露与否。预案不能替代相关窗口前 48h 的限制。按相同时区核至事件的剩余时间，大于零且不超过 48h 即入窗。时间不确且可能跨界按未知，事件实际公布后用已披露影响复核。R14 分开写利率、上游收益、下游成本及转嫁。先判哪条链适用，再判对应 V5 是否通过。直接采购以外须核运费、合同调价时滞、库存及套保；已有证据排除某层时说明依据，缺数据只标受影响项未知并保留必要限制，不推定 OCF 已转负。

**D5 复评**。先核买入或追加是否依赖负反馈修复。单纯回撤不认定为新承接。原计划沿用完整 ID，新增独立计划用 `D5:<实例>`，按各自作用范围记录阶段和证据。R21 退出只回等待，原重建路径仍可独立使用。重建条件满足且逐股复评完成、证据齐备才能解除该实例。改名、换轨不跳过旧计划。

本节价格动作先按 §4.1B 复核已吸收与独立残余，cap/资格动作按原作用范围执行。

- 命中 1 项硬失败 → **冻结**；治理/红线 → **否决**。
- 命中 2 项及以上中度风险 → 上调 `r_v5`、`r_chip`，下调 `cap_final`，必要时取消本轮追加计划。
- 「拥挤高 + 验证弱」同时成立 → 优先冻结。
- **高估值成长隐含降息扩张 + 降息预期归零/转加息 + 盈利无法对冲估值压缩（三项合取，判据与例外口径见 §0「隐含降息前置否决检查」）** → 冻结（否决式前置）。
- **追高否决三项成立** → 只给跟踪价位，禁止追高新开。
- 「双轴一利一损 + 验证弱」→ 上调 `r_chip` 与 `r_v5`，下调 `cap_final` 30% 以上。
- 双轴双损或 §3.4 的 R5 另两项组合成立 → 冻结，不给完整买入型 Price Map。
- 全部通过 → 进入买入型估值判断；仅市场/相关事件临时冻结而事实可靠 → 继续观察估值，保持冻结和 追加买入暂停/本轮取消。

输出：Precheck 状态、主要约束、双轴定位、隐含降息压测结果、追高否决结果、价值可估性与买入资格分别判定、对 P1/cap/加仓约束的影响。

---

### 2. 公司机制归类

本节机制及其历史权重服务非红利主策略；稳态现金流不等于必须走红利。现金分配为主的长期持有改用红利 HD1，原R9专用规则已迁入HD6，本框架只保留历史索引，不把它用于新研究。

归入以下一类并映射参数：

- **稳态现金流型**：看现金流稳态、估值锚、下行保护
- **负反馈修复型**：看利润率修复、去库、订单恢复、现金流转正
- **周期反转型**：看成本、库存、供给、资产负债表
- **供给冲击重估型**：看供给约束、库存变化、价格弹性、利润传导
- **事件驱动重估型**：看政策、治理、资产处置、份额变化能否验证
- **正反馈强化型**：看景气/动量自我强化，须以盈利兑现和现金流支撑为护栏

**机制权重表**：**高权重 = 稳态现金流型 / 供给冲击重估型 / 事件驱动重估型**；中高权重 = 周期反转型；中权重 = 负反馈修复型（当前回退深化）/ 正反馈强化型。机制权重档位不变；截至 2026-10-11 科创50已命中负反馈深化线，猪链子映射失效，政策新文件仍只到 (a)，A/H 三季报兑现未核。各型适用性、状态与证据限制见下列参数映射及本期市场研究。

**权重含义澄清**：权重 = 研究关注度/覆盖权重，**不等于买入倾向放宽**。负反馈修复降[中] = 新承接暂停（见参数映射回退注记），不等于存量硬证据持仓的退出指令。正反馈[中] ≠ 放弃 AI；AI 算力链由全面贝塔收敛为**结构阿尔法筛选**，保守约束（高 `d_base`、鉴别清单、追高否决）作护栏保留。高低切至多为短期切换，非成长→价值大切换。稳态现金流[高] = 经营现金持续性的研究覆盖权重，**不等于买入倾向放宽**；实际拥挤与容量按通用追高过滤和§6.6核验。供给冲击重估升[高]（2026-09-12）= 上游资源/油气/煤炭/航运覆盖权重与稳态现金流并列，**不等于对涨价叙事放宽验证**——供给证据+利润传导核验、85 美元回落对称情景、贵金属分支强美元基准情景全部强制；负反馈修复[中]：一般“等待触发”状态的新承接仅给跟踪价位；**本期回退深化优先**，新承接候选池整体冻结、存量追加买入暂停（规则层），存量硬证据持仓可防守持有，卖出仍需业绩/订单证据；研究权重不等于买入许可。事件驱动重估升[高]（2026-09-19）= "十五五"专项规划直接受益方向（半导体设备/材料/存储、创新药/器械、地产新模式相关、银发经济）的覆盖权重升高，**不等于规划即买入**——规划型政策重估只到政策重估链 (a)，映射到 (b) 前只给观察价位，Precheck#6 实锤要求不放松；"政策周期 ≠ 需求周期"，政策 beta 不豁免内需暴露核验。

**参数映射规则**：
- 稳态现金流型：**高权重**；标准 `d_base`，保留P1并在全部适用条件满足时评估追加买入；围绕经营现金持续性、资本配置和下行保护，不预设低利率受益或低估值敏感性。收入端是否依赖内需、正式经营现金流、盈利、拥挤与实际容量逐股现验，沿通用追高过滤及§6.6处理；油气上游具“供给冲击+稳态现金流”双属性，估值锚仍按布油回落至85美元必答基准候选重算，不以现货/期货错配或100+油价固化稳态。

原R9仅保留迁移索引：红利专用定义及旧控制复核见[红利HD6](dividend_framework.md#hd6-利差估值与拥挤的角色)，不属于本框架新研究的强制映射。
- 负反馈修复型：**中权重**；典型对象券商/非银/被错杀创新药，扩展纳入**双创深跌后有真实盈利与现金流的超跌真成长**——承接触发条件显式化：修复启动必须以**正式报表 ROI 验证**（收入/订单/OCF 兑现）为证据，"跌幅足够大"本身不构成修复启动信号；承接候选池合格线收紧（2026-08-29）：中报收官证实"增收不增利"占比 43.6%，候选标的须过**"利润率 + 现金流质量"双验证**（营收增长不构成证据，见 Precheck#1 合格线收紧）（估值体系 capex 定价→ROI 定价切换不是普通回调，不会靠情绪修复自动复原）；修复证据弱则下调 `cap_final`、取消本轮追加计划。**执行纪律**：新承接（含低位价值轮动候选白酒/化工/有色/医药）暂停；存量有硬证据持仓按"外生冲击≠盈利证伪"防守持有，卖出仍须业绩/订单证据。预告≠正式报表；确认≠全赛道反转；覆盖面持续跟踪（中报终局分层：全市场净利正增长仅56.4%，合格线收紧适用）；位置低≠承接理由。2026-09-12 曾进入“等待触发”；资金面启动失效不等于修复原始报表 ROI 证据被证伪。**重建条件（2026-09-12 起）**：成交连续 3 个交易日严格 >2 万亿 + 同口径两融连续 3 日净流入 + 科创50 收复 1577.36（9/4 收盘）→ 恢复"启动确认"复核（light）；**回退深化线在册**：成交跌破 1.6 万亿 或 科创50 跌破 1516.2（9/11 盘中低点）或 两融再现单日 -150 亿以上偿还 → 回退深化：低位承接候选池整体冻结、存量持仓追加买入暂停（light）。**当前状态：回退深化（截至 2026-10-11）**：科创50 10/8、10/9 收于 1456.32/1457.27，均低于 1516.2，独立充分触发既有“任一命中”深化线；9/30 融资余额日差仅是代理，完整两融净变动与 10/9 融资余额 `null`，不称三项深化线均已核实。规则层承接候选池整体冻结、存量追加买入暂停；真实账户、持仓与成交执行 `null`。存量硬证据持仓防守持有，卖出仍须订单/盈利证伪。**深化退出阶梯（R21，2026-10-11 方法澄清；当前状态未重算）**：取同一组连续 **3 个 A 股交易日**，每一日均须沪深成交额 **>1.6 万亿元**、同口径完整两融净变动 **>-150 亿元**、科创50**官方收盘价 ≥1516.2**；三项按同一日期组逐日齐备后，才降回“等待触发”复核（light）。成交恰等于 1.6 万亿元或两融恰等于 -150 亿元不通过；指数恰等于 1516.2 通过。交易日依据 A 股交易日历，周末/休市日不计、不要求三个自然日连续；缺日、不同日期组、只得盘中值、代理融资余额日差或任一关键缺口记 unknown，不以缺口推定满足。退出只解除深化级状态，不能直接恢复新承接买入型 Price Map 或追加买入；仍须原重建条件和逐股复评。此澄清是本次授权的方法变更，不追溯冒充旧规则已可执行。原重建路径独立可用，不必先经本阶梯。既有重建条件仍为成交连续 3 日 **>2 万亿** + 同口径两融连续 3 日净流入 + 科创50收复 1577.36，三项同时成立才恢复“启动确认”复核；当前成交仅两个交易日且均 <2 万亿，科创50亦未守深化线。ETF 涨日净流出连续 3 日→承接改判“兑现型”并注记；本期同口径连续序列 `null`，不得用 ETF 净流入豁免深化。科创50跌破 1577.36 或创业板跌破 3286.55→“重建进行中”回退“等待触发”（light）的原状态转移继续有效；已命中 1516.2 深化线时由回退深化优先覆盖，不据较浅回退解除冻结。
- 周期反转型：**中高权重**；典型对象 PPI/油价资源品；必须先过「正反馈强化 vs 周期反转鉴别清单」；反内卷/供给侧驱动的 PPI 转正不得归此型，应归事件驱动重估型。归型澄清（2026-08-22）：**本轮资源涨价的驱动是供给冲击（霍尔木兹关闭+IEA 缺口预警）而非需求复苏，此类标的应归供给冲击重估型处理，不得因"涨价+报表兑现"就归入周期反转右侧**。**需求端升格条件（2026-09-12 起）**："PPI 转正"本身不代表需求改善——PPI 同比自 7 月起已为正（+3.5%→8 月 +3.8%）且由煤炭/有色/油气等进口通胀驱动，8 月购进价格 +5.8% 高于出厂 +3.8%，需求端升格须满足**"需求驱动的 PPI 改善：购进-出厂剪刀差收敛 + 社零/信贷回升 + 成交回 2.3 万亿上方"**三者同时达成方复核右侧升格；**需求端分支适用度下降（2026-09-19，内需弱正式约束期）**：8 月数据落地——社零 +0.4%、固投 -7.2%、新增贷款 600 亿（少增 5300 亿）、社融少增 9083 亿——三条件全部未达成且"内需弱"升为正式约束（见 Non-Price Risk），本分支在约束解除前**只作观察，不作归型依据**；依赖内需的周期反转候选（化工下游/机械/汽车零部件/消费品）须先过内需暴露核验；本型权重维持中高（供给驱动分支与存储涨价子链仍适用）；供给驱动分支已获报表级验证（2026-08-15 化工/有色批量中报印证、2026-08-22 北方稀土 +120.46% 落地）的事实记入供给冲击重估型条目；本型权重维持中高，需求端升格条件继续在册。
- 供给冲击重估型：**高权重（2026-09-12 起）**；油价升一级的触发与升降档条件见「3.3 Non-Price Risk → 油价/PPI 敏感度」。**归型指引**：油气/能源金属/贵金属/受益涨价的化工上游等供给冲击驱动标的按本型参数处理——供给证据（中断持续性/库存/产能）+利润传导核验强制，**油价回落对称情景强制入 V5**（霍尔木兹重开→布伦特回落 85 下方的重定价风险，供给冲击定价不得固化为永久假设）；供给证据强且利润传导顺畅可在全部适用条件满足时评估追加买入，否则提高 `r_v5`。贵金属类标的双向情景必答（通胀情景 + 强美元情景）。**涨价链两分支脱钩（2026-09-12）**：**贵金属分支**——"强美元 + 加息基准化"为**基准情景**：贵金属标的 `r_v5` 上调一档、加仓判断从严，通胀受益属性只作为对称情景保留，不得单边押注；对称复核在册：黄金收复 4500→上调撤销复核、强美元注记降级为对称情景；黄金跌破 4200 且美元站稳 100→`r_v5` 再上调一档。**油气/煤炭/航运分支**——不受强美元条件约束，按油价一级约束独立判定（见 Non-Price Risk）；两分支不得再作为一个整体研究或整体升降级。**分支当前状态（2026-10-11）**：油价一级约束及 85 美元回落必答基准候选保留；主力合约完整结算序列 `null`，现货与期货阈值不混判，升降档状态待核。贵金属最新同口径日终与连续周结算、美元连续官方序列 `null`；既有 `r_v5` 档位与 4500/4200、两周 4300 等复核条件保留，不宣称新触发或真实执行。**存储涨价子链归型指引（2026-09-19 起）**：存储合约价上台阶（苹果/三星 2027Q1 +30%-40%、Q4 +10%-20%、2027 产能分配完毕）+ 客户为苹果/云厂商真实付费——鉴别清单指向"真实供需缺口 + 分散真实付费"，可经供给重估链验证；但 A 股存储标的默认仍按 AI 算力链归正反馈强化型的结构阿尔法筛选（见正反馈条目），本型只提供价格证据链，不改变归型默认。
- 事件驱动重估型：**高权重（2026-09-19）**——升权依据：2026 年为"十五五"开局年，部委专项规划按序列印发，一周内三份部委级文件（9/15 工信部+发改委《电子信息制造业发展"十五五"规划》：2030 年规上营收突破 30 万亿、研发强度 3.5%、集成电路全链条攻关列 17 项任务首位、"以存强算/以存代算"、HBM/高带宽闪存/新型存储；9/18 十部门《医药工业发展"十五五"规划》：创新药产业规模年均增速 >20%、5 个以上 10 亿美元品种、FIC 占全球 25%、AI 赋能研发；9/18 住建部"存量时代、现房销售大势所趋、项目公司制/主办银行制/现房销售制三项基础性制度"）+ 9/18 国常会（银发经济、医疗康复护理扩容），市场反应 9/16 科创50 +4.14%（半导体设备/硅片/第三代/光芯片 >5%）、9/18 半导体 +3.95%-4.35%/创新药 ETF +2%/地产走强——国内正向事件流为可预期的专项规划序列；海外负向窗口同时在册（10/14 CPI、10 月下旬 AI 大厂 capex 指引、10/27—28 FOMC、12/8—9 SEP），双向不对称改为"两端同高"。**规划型政策重估口径**：专项规划为方向性文件，只满足政策重估链 (a) 政策落地，须在 4-8 周内映射到 (b) 份额传导（设备招标/大基金出资/财政资金/集采规则等第二环证据）方可作估值锚，否则只给观察价位；催化弱则下调 `cap_final`，必要时取消本轮追加计划；反内卷供给出清归此桶；央企市值管理类可适当放宽，但仍需财报兑现锚点；政策 beta 不豁免内需暴露核验（"政策周期 ≠ 需求周期"）。10/9 新质生产力《意见》仅到 (a)，公司级预算、招标、交付与收入仍待验证。
- 正反馈强化型：**中权重**（AI 算力链由全面贝塔→结构阿尔法）；默认提高 `d_base`、下调 `cap_final`，兑现弱则取消本轮追加计划；仅逐季兑现 + 订单可见度（1.6T 光模块/存储量价、毛利率、中报）+ 2027 估值合理 者保留买入型 Price Map，并须通过追高否决与隐含降息压测。**存储量价证据锚**：**审慎标记解除（2026-08-29，按预设复核兑现）**——中报终局分层判定达成板块级确认：工业富联 H1 营收 +54.6%/净利 +96%、江波龙归母净利 105.77 亿正式报表落地、8/27 英伟达财报提供外部业绩锚，AI 龙头零证伪；解除的是"审慎标记"这一额外枷锁，**"最新合约价 + 当期报表现验"仍为引用该锚的强制纪律**，不得沿用历史涨价叙事作为订单可见度证据；结构阿尔法门槛三条件与追高否决不变。**结构阿尔法外部锚（2026-09-12）**：高盛 9/7 首覆中际旭创 H 股"买入"（目标价 3267 港元）并上修 2026-28 全球光模块市场至 677/1314/1485 亿美元（+33%/81%/115%），光模块龙头市值重上 1 万亿；同周半导体/科创50 创 5 月以来新低——市场用真金白银验证了"逐季兑现 + 订单可见度（1.6T/CPO 交付）+ 2027 估值合理"的窄门：**窄门只对满足三条件且过追高否决者开放，不得外推为 AI 硬件全体免疫**；9/7 CPO +5.77%/光通信 +5.19% 单日急涨后，窄门标的须重新逐项过追高否决三重过滤（公募持仓分位≥88% 或换手分位≥95%、PE/PB 分位≥80%、近端业绩），命中则转跟踪价位。**镜像负反馈监控**：量能塌缩环境下本型存在"下跌→融资偿还→再下跌"的负向自反馈，两融净偿还规模列为监控项。**历史镜像逆转样本（2026-09-19；不代表 10/11 当前状态）**：科创50 9/14 收 1528.27（5 连跌）后 9/16 +4.14%、9/18 +2.88%，周 +6.39%；两融 9/16-9/18 三连升 +122.44 亿，电子融资余额 +64.20 亿居首，**寒武纪 +12.45 亿、沐曦 +7.24 亿居前**——镜像负反馈被"政策（电子信息规划）+ 存储合约价"打断并逆转为反攻，但**放大器是融资客加仓无近端业绩 AI 芯片，属镜像正反馈的对称面，不是订单证据**；硬阈值全面执行期内（2026-09-19 起），此类标的追高否决三重过滤与隐含降息压测逐股必过，反弹不构成左侧买入理由，冻结口径只适用于估值依赖隐含降息扩张且盈利无法对冲者（见非对称双情景纪律）。**结构阿尔法第二外部锚（2026-09-19）**：存储合约价——苹果接受三星 2027Q1 报价较 2026Q3 +30%-40%、美光 NAND +10%、三星 Q4 手机客户合约 +10%-20%、2027 年 DRAM/HBM 产能分配完毕；美股闪迪 9/18 +11%、A 股存储芯片 9/16、9/18 领涨——窄门由光模块扩展到存储链，但仍须"最新合约价 + 当期报表现验"（Q3 涨幅收窄部分 <10%、PC 整机厂采购保守为对称提示），10 月三季报预告为验证点；光模块窄门维持（光博会"缺货 + 扩产"、订单排至明年、中际旭创回购 6.90 亿，9/14 -5.72% 后 9/16 +4.71%）。**当前监控（2026-10-11）**：科创50低于 1516.2，负反馈深化优先；9/30 融资余额日差仅为代理，完整两融净变动及 A/H 近端正式报表 `null`，不以旧反攻样本或单日反弹豁免结构阿尔法三条件、追高否决与隐含降息压测。长久期高估值分支叠加 10/9 同口径 CMT 30 年期 5.60% 的估值压缩，利率趋势逆转前不做左侧抄底（见分母端冲击期加仓纪律）。

**正反馈强化 vs 周期反转鉴别清单**（强制，重点 AI 算力/半导体设备/人形机器人）：
1. 涨价/景气来自真实供需缺口（周期）vs 资本开支驱动的下游虚需求（正反馈）
2. 库存方向：去化中（周期）vs 上下游共振扩产（正反馈）
3. 终端付费客户结构：分散真实付费（周期）vs 同业互锁/算力大厂闭环（正反馈）
4. 现金流验证：OCF 显著好转（周期）vs 利润表好看但 OCF 背离（正反馈）→ `[脚本已供]` OCF·净利比可直接对照
5. 估值分位：低位反转（周期）vs 高位继续抬升（正反馈）→ `[脚本已供]` PE/PB 分位可直接对照

任意 3 项以上指向「正反馈」→ 强制按正反馈强化型处理（即使基本面看似改善）。AI 算力链默认按正反馈强化型，须以证据反证方可归他类；反内卷供给出清归事件驱动重估型。即使归正反馈强化型，在当前体制下亦按**结构阿尔法**对待，须逐季业绩与订单能见度背书方给买入型 Price Map。

---

### 3. Gate & Non-Price Risk

#### 3.1 市场温度

- A 股：China-MM 恐惧与贪婪 `[脚本以 50ETF 波指 + 沪深300 近端做粗略代理；精确恐惧贪婪需人工]`
- 港股：VHSI.HI `[需人工补充]`
- 分桶：冷 / 中 / 热。温度单独只影响 `d_base`、`cap`，另按 Gate 10 检查与负预期差的合取，不能替代 Precheck 与基本面验证。列市场、指标、观察日、分档依据及代理局限。没有可信分档时记未知。

#### 3.2 Gate 决策树（按顺序）

先记已知限制。依赖估值、终局或预期差的分支在相应分析完成后回填，再定最终 Gate。不得把暂缺项当作通过，也不能用拟给的价格倒推判据。公司硬失败、否决和不可估仍按原停止条件。

1. Precheck 硬失败 → 冻结/否决
2. 永久性损失风险高 → 否决
3. 治理一票否决 → 否决
4. **高估值成长命中 §0 的 R2 独立硬阈值或 R3 隐含降息三项合取 → 冻结**
5. Chip = FREEZE → 冻结
6. 拥挤度极高 + 财报验证偏弱 → 冻结
7. 持续紧缩下投资逻辑独立成立性（R4）判为不成立，尤其核验高叙事依赖者→ 冻结
8. **追高否决三项同时成立且处于追高价位 → 拒绝买入型 Price Map / 临时冻结新开仓**（不冻结已有合理持仓）
9. 按 §5.2A 证实现价隐含终局不可达或原持有逻辑必要终局不可达 → 冻结
10. 预期差为负且温度热 → 冻结 预期差负而温度未知时本项为 unknown，核对应市场同口径数据，必要缺口按 C1，不能报已通过或已触发。
11. R5 任两项成立（含双损，计数及解除按 §3.4）→ 冻结
12. AI 主线标的脱钩假设被证伪（capex 指引转弱 + 在手订单同步转弱）→ 冻结
13. 对公司有实质暴露的在册事件窗口前 48 小时，或相关窗口缺应对预案 → 临时冻结新开仓、暂停追加买入；无暴露/过窗按 R6

#### 3.3 Non-Price Risk（必查）

- Chip：减持、解禁、再融资、杠杆、资金流恶化、事件抛压、国家队持仓变化方向（跟踪信号，官方披露确认）。`[脚本已供]` 北向持股变化
- 拥挤度 / 一致预期 / 持仓集中度（量化阈值见 1.1；含追高否决三重过滤）。`[脚本已供]` 估值/换手分位
- 治理 / 合规 / 红线
- 成本冲击 / 供给链扰动 / 资本开支纪律 / 现金流承压
- **海外流动性紧缩体制（美联储路径/沃什/美国 CPI/油价/费半 SOX）→ 首要海外-宏观风险**；核心 = 估值压缩，判断盈利能否对冲
- 海外 AI capex 联动与 AI 链裂缝 → AI 结构阿尔法风险
- 油价/PPI 敏感度 → **一级约束（2026-09-12 起，与海外流动性紧缩体制并列且互为驱动）**；升级判据"布油连续 3 个及以上交易日收于 100 美元上方"已命中。**执行要求（三层暴露必答）**：油价同时驱动①分母端（通胀→利率→估值压缩）、②上游分子端（资源链利润）、③**中下游分子端（8 月购进价格 +5.8% 高于出厂 +3.8% 的 2 个百分点剪刀差 = 利润率挤压）**，个股分析必须显式回答自己在三层中的暴露——油价敏感成本端标的（航空/物流/化工下游等）与**购进价格暴露的中下游制造（强制适用）**：**V5 压力情景上沿 100→130 美元强制适用**，不过则提高 `r_v5`、取消本轮追加计划；资源受益标的对称核验布油回落至 85 美元下方情景（见供给冲击重估型），不得用 100+ 油价固化稳态假设。**升降档条件在册**：霍尔木兹实质封锁使布油站上 130 → V5 上沿复核 150；布油连续 5 个交易日收于 95 美元下方 → 复核降回准一级 + 供给冲击重估型权重高→中高复核；霍尔木兹重开或实质缓和使布油回落至 85 美元下方 → 复核降回次级 + 涨价链强制复评。**当前口径（2026-10-11）**：一级约束与 85 美元回落必答基准候选维持；EIA 10/2 布伦特欧洲现货 135.51 美元/桶，与上期所引 12 月期货 102.25 不是同一标的。升降档按同一布伦特主力合约结算及事件条件连续核，当前完整主力结算五日序列 `null`，不得用现货 135.51 触发主力“站上 130”或据此把 V5 上沿提至 150；低于 95、85 的同口径触发同样待核。IEA 10/7 所称约 1 亿桶为 3 月集体行动尚未释放的承诺余额，非 10 月新增独立释储。9 月中国 PPI 官方原文/数据期本次未核（`null`），剪刀差保持从严，不按已过的 10/9 日期自动转中性。
- **内需暴露 → 正式约束（2026-09-19，上期预设条件"信贷/社融同比少增兑现→内需弱记入约束"命中）**——依据：8 月社零 +0.4%（1-8 月 +1.1%）、1-8 月固投 -7.2%（基建 -4.0%/制造业 -2.3%/地产 -19.9%/民间 -10.1%）、新开工 -24.8%、到位资金 -21.0%（国内贷款 -33.3%）、8 月新增人民币贷款 600 亿（同比少增 5300 亿）、社融 1.66 万亿（少增 9083 亿，年内最大）、1-8 月居民贷款 -1.03 万亿、直接融资占增量 50.31% 首超贷款、70 城一线新房 +0.1%/二三线 -0.1%/-0.2%、猪价月内 -3.8%。**执行要求**：收入端依赖内需的标的（中下游制造/可选消费/汽车/地产链/依赖内需的周期反转候选）必须显式回答内需暴露程度与对冲（政策/外需/提价），收入增速假设按从严核验；"政策周期 ≠ 需求周期"——"十五五"规划受益不替代内需暴露回答；**不适用对象由「收入端是否依赖内需」单一判定，不由「是否政策受益」判定**——收入端不依赖内需的分子链（存储/AI 硬件外需、出口链）不适用本条从严；"十五五"规划受益标的若收入端仍依赖内需，**照常适用本条从严**（与本条「政策周期 ≠ 需求周期」及「2. 公司机制归类 → 权重含义澄清」中的「政策 beta 不豁免内需暴露核验」一致）。**解除方法（滚动月度）**：采用截至研究日最新已公布且两项均可核验的同一月份，社零同比 **>2% 且**该月新增人民币贷款同比不少增，两条同时达成→复核解除（light）；只达成一条则维持并注记。披露月份不齐、缺原文或口径不可比时补证，不混用不同月，也不固定锁在 9 月；后续月份满足可触发复核。9 月社零与新增贷款官方原文本次未核（`null`），内需弱约束维持；9 月 PMI 50.1 不替代两项解除证据

#### 3.4 联动规则

条件按 §1.3 三值判定；价格动作服从 §4.1B，不因重复命中累加。

- 成本传导弱、capex 激进、现金流差中至少两项有证据成立 → 重评经营/再投资假设，下调 `cap_final`，必要时冻结。只有超出上述估值处理的独立现金短缺、追索或融资尾部才进入 `r_v5`；不得因另一规则再次命中继续上调。
- 机构持仓集中 / 验证不足 / 估值高位：任两项成立 → 上调 `r_chip` 并下调 `cap_final`；三项同时成立 → 原则上不提供完整买入型 Price Map。
- 高估值成长 + 估值依赖降息扩张 + 降息预期归零（或转加息） + 盈利无法对冲估值压缩：四项成立 → 冻结（判据与例外口径见 §0「隐含降息前置否决检查」）。
- 追高否决三项同时成立 → 禁止追高，只给跟踪价位。
- R5 分别核主线/韧性不利、拥挤/筹码不利、国家队减持（官方披露确认）。同一减持不能兼作筹码不利的唯一依据。三项按 C1 任两项成立即冻结，双损本身已足够。任一变化重算，仍满两项不解冻。已证不足两项才可解除本项，并逐一复核其余限制。
- 对公司有实质暴露的在册事件窗口前 48 小时：新开仓冻结、追加买入暂停，已有持仓按预案；无暴露可不适用，过窗按实际影响及时复核（R6）。
- **回调处置**：主线龙头单周/单日回调先以 capex/订单证据定性，不自动联动减仓（主线消化 ≠ 终结，仅限已验证近端业绩龙头）；对追高否决标的，其上行/反弹触发追高否决检查而非加仓。

---

### 4. Valuation Engine（标注预供值）

估值方法：稳定盈利 PE/PFCF；经营现金流DCF/股权现金流FCFE；金融重资产 PB-ROE/RIM；周期 EV/EBITDA（归一化）；未盈利高增 EV/Sales·GP；多元控股 NAV/SOTP。所用模型涉及的股东分配与留存按共享§4.1A闭合，不要求另做红利专题。

#### 4.1 V50（正常情形）

给出：收入假设、利润率假设、估值锚假设。`[脚本已供]` 当前 PE/PB/PS 及其分位、当前净利率，作为锚与分位参照。

收益验证链：
- **盈利兑现链**：订单/出货/利用率/毛利率/净利率/回款/OCF（负反馈修复型的利润率修复/订单恢复/OCF 转正经此链验证）。`[脚本已供]` 毛利净利率、OCF·净利比
- **供给重估链**：供给收缩/去库/价格提升/利润传导/现金流改善（限真实供给冲击；周期反转型的成本/库存/价格经此链或盈利兑现链验证）
- **政策重估链**：(a) 政策落地 (b) 份额传导 (c) 资本回报；反内卷供给出清作为子链纳入
- **海外 AI capex 传导链**（AI 标的首要盈利兑现链）：海外 capex 指引/订单 → 国内在手订单/出货/产能利用 → 毛利/盈利兑现；须与「估值压缩压测」配对
- **海外货币/通胀（流动性紧缩）传导链 = 首要约束/压缩通道**：美联储路径（无降息/加息）+ 沃什 + 美国 CPI>4% → 全球无风险利率/久期上行 → 高估值成长估值压缩。此链为一级约束、不作加分项，此处必须运行隐含降息压测

#### 4.1A 股东分配与估值一致性

完整权威定义见 [共享基础规则](stock_research_common.md) 同节；本节编号保留，按原适用条件执行。

#### 4.1B 全局经济损失唯一计价

完整权威定义见 [共享基础规则](stock_research_common.md) 同节；本节编号保留，按原适用条件执行。

#### 4.1C 资本变动与资产负债桥

完整权威定义见 [共享基础规则](stock_research_common.md) 同节；本节编号保留，按原适用条件执行。

#### 4.1D 基准估值、现金流与市场预期校验

完整权威定义见 [共享基础规则](stock_research_common.md) 同节；本节编号保留，按原适用条件执行。

#### 4.2 高强度结论限制

- 多条链都弱 → 不得给买入/强推；只有一条成立 → 必须指出最脆弱环节。
- 盈利兑现弱于叙事强度 → 不得把高估值合理化。
- AI/科技映射只有空间故事、无客户-订单-回款-现金流闭环 → 不得给激进估值锚。
- 仅政策重估链成立而无盈利锚点 → 只给观察价位。
- **高估值成长估值隐含降息扩张（依赖已证伪降息叙事）→ 必须按无降息情景重估；是否不给买入型 Price Map，按「0. 决策原则 → 隐含降息前置否决检查」的三项合取判据及例外，不另立单条件判据**。
- AI 主线即使联动通过，若 2027 估值不合理 或 命中追高否决三项 → 不给激进估值锚。
- 仅靠远期空间、无近端业绩的科技映射，在紧缩体制下 → 只给跟踪价位。

#### 4.3 V5（生存情形）

压力项：**降息预期归零/美联储转加息→估值压缩**（9/16 已加息；9 月 SEP 2026 年底 4.10%仅为“无降息 + 可能再加一次”的压力情景，非确定预测）、**长端利率再创新高**（10/9 同口径 CMT 十年期 5.24%、三十年期 5.60%，五日阈值按同口径复评）、高利率维持更久（2027 年中枢 4.0%、中性利率上修 25bp）、**强美元 + 加息落地→贵金属分支基准情景**（黄金与美元当期同口径最新值 `null`，保留对称复核）、美国 CPI 黏性（最近已核 8 月 3.4%，9 月数据待 10/14；PCE 按正式公布期核验）/**油价上行**（一级：油价敏感成本端与购进价格暴露中下游制造 100→130 美元情景强制；供给受益标的对称核验回落至 85 下方，85 为上游资源必答基准候选；现货/期货不得混触发）、**内需弱延续**（最近已核 8 月社零 0.4%/贷款 600 亿，9 月数据 `null`）→收入端依赖内需标的的收入不及假设、海外 AI capex 转弱/订单递延（AI 专项）、capex 回收期延长、现金回款弱于利润表、财报后预期下修+拥挤出清、国家队再平衡致筹码松动（官方披露确认）。

V5 核心 = 看最坏情况下能否活下来、会不会因现金流/融资/供给/**估值压缩**压力被迫出局。

#### 4.4 不对称性

- 低：cap 系数 1.0；中：0.7–0.9；高：0.5–0.7（禁重仓）。`[脚本已供]` 估值分位辅助判断不对称性。

---

### 5. Terminal & Expectation（标注预供值）

#### 5.1 固定速算参数（仅粗筛，不是 DCF 资本成本）

- A 股：r=8%，g=2%，N=7，K≈0.10
- 港股：r=10%，g=2%，N=7，K≈0.16

#### 5.2 市场隐含终局四步 `[脚本已供粗筛初值]`

- 隐含终局利润 = 当前市值 × K　**← 数据包已算**
- 隐含终局收入 = 隐含终局利润 ÷ 稳态净利率　（稳态净利率 `[需人工补充]`；数据包给当前净利率作参考）
- 隐含市占率 = 隐含终局收入 ÷ 行业 TAM　（TAM `[需人工补充]`）
- 隐含倍数 = 隐含终局利润 ÷ 当前利润 = **K × PE_TTM**　**← 数据包已算（量纲无关，最稳口径）**

以上K速算未完整覆盖预测期现金流、再投资及权益桥，不能单独证明不可达、作为唯一V50依据或触发终局冻结。沿用数据包初值不代表已经完成下节反向估值；旧冻结方法仍按原合同恢复，不重写历史判定。

#### 5.2A 同模型反向估值与业务边界

完整权威定义见 [共享基础规则](stock_research_common.md) 同节；本节编号保留，按原适用条件执行。

#### 5.3–5.4 可达性分档 / 预期差

- 可达性：不可能 / 困难 / 可能 / 容易
- 预期差：正 / 中性 / 负

区分两个问题。**现价要求是否可达**决定预期差和 Gate 9。**原持有逻辑赖以成立的经营条件是否仍可达**决定终局熔断。写清各自最关键的量、期限、业务边界及反证。仅前者证实不可达时冻结新增、复评持仓，不能据此认定后者失效。只有后者也有独立证据或另有退出条件成立时才要求退出。复核现价或假设后逐项验证解除依据。

#### 5.5 天花板变量监控

至少监控：政策受益真实性、盈利兑现证据、TAM、份额上限、稳态净利率、资本结构/capex、治理/合规、订单质量、付费客户真实性、回款周期、OCF/净利匹配度、拥挤预期是否过度计价、**海外流动性紧缩体制 + 隐含降息压测（首要）**、**估值分位 + 近端业绩 + 拥挤度（追高否决三重）**、海外 AI capex 指引方向与在手订单（AI 结构阿尔法）、国家队持仓暴露与减持节奏、政策曝光真实性、**油价/PPI 敏感度（一级，三层暴露：分母端/上游利润/中下游剪刀差）**、**内需暴露（2026-09-19 正式约束：收入端依赖内需的比例与对冲）**、**规划型政策重估的第二环映射进度（2026-09-19：招标/大基金/财政资金/集采规则）**。

其中 `[脚本已供]`：盈利兑现证据、OCF/净利匹配度、估值分位、拥挤度（分位口径）、北向持仓暴露、PPI/美国 CPI。`[需人工补充]`：TAM、份额上限、稳态净利率、政策实锤、海外 capex 指引、国家队官方披露、隐含降息判断。

#### 5.6 触发动作

价格动作先按 §4.1B 复核剩余影响；同一损失不按触发次数加扣。

- 政策传导链断裂 → 至少下修评级一级
- 盈利兑现弱于原假设 → 重算 V50
- 资本结构恶化或 capex 失控 → 上调 `r_v5`，重评是否冻结
- 订单转化弱于预期或回款显著拉长 → 上调 `r_v5` 与 `r_terminal`
- 财报兑现弱 + 板块拥挤高 → 下调 `cap_final`，必要时冻结
- **降息预期归零/美联储转加息，且标的估值依赖降息扩张 → 至少下修评级一级，按无降息情景重算 V50/V5（首要宏观触发）**
- **追高否决三项成立 → 撤销买入型 Price Map，可估时仅供跟踪，命中冻结保留 `frozen`**
- 海外 AI capex 指引转弱 + 在手订单同步转弱 → 至少下修评级一级，重算盈利兑现链
- 油价上行 + 公司位于油价敏感成本端 → 上调 `r_v5`，重算 V5
- 购进-出厂剪刀差扩大且本公司无法转嫁 → 将普通成本影响计入利润率；只有未被利润率、再投资、现金桥及倍数覆盖的额外尾部才调整 `r_v5`。分别列已吸收与残余部分；未量化宏观代理不直接按比例扣公司利润。
- 内需暴露高（收入端依赖内需）+ 无政策/外需/提价对冲证据 → 按从严收入增速假设重算 V50，`cap_final` 下调（2026-09-19）
- 规划型政策重估标的 4-8 周内未出现第二环证据（招标/大基金/财政资金/集采规则）→ 撤销买入型 Price Map 候选资格，转观察价位（2026-09-19）
- 国家队在所属板块连续减持（官方披露确认）→ 上调 `r_chip`，下调 `cap_final` 至少 20%
- 政策曝光被证伪 → 下修评级一级，重算政策链权重
- 单周/单日回调但 capex/订单证据未转弱 → 不触发评级动作（仅限已验证龙头）

#### 5.7 流动性紧缩下的独立成立性

判断（持续流动性紧缩 / 无降息 / 估值压缩情景下）：成立（盈利可对冲压缩）/ 部分成立 / 不成立。不成立 → 直接冻结；部分成立 → 不得给激进仓位与完整买入型 Price Map。本项不把流动性作为回报来源，而是把紧缩作为压缩风险，检验盈利的对冲能力。

---

### 6. Price Map（标注预供值）

#### 6.1 两个核心价格与用途

完整权威定义见 [共享基础规则](stock_research_common.md) 同节；本节编号保留，按原适用条件执行。

#### 6.2 仓位预算与加仓约束

完整权威定义见 [共享基础规则](stock_research_common.md) 同节；本节编号保留，按原适用条件执行。

#### 6.3 强制映射规则

本节价格动作均先服从 §4.1B；上调/取上沿要求残余风险复核，不是每项触发的自动扣价。 同一风险的多项仓位上限均从 §6.2 同一调整前预算计算，取最严上限，不逐次连乘。已进温度或系数的同一影响不再扣。下调一档须列原档、目标、依据，缺档不自造统一比例。不同风险并存时先满足每个上限，另有更紧的联合容量限制须列依据。

以下“跟踪/观察价位”表示可估参考；已命中冻结/否决 Gate 时仍保留对应 mode，不用映射措辞隐藏限制。

- Precheck = 警惕 → `d_base` 取上沿，`cap_final` 下调 20%–30%，必要时取消本轮追加计划
- **高估值成长硬阈值全面执行（2026-09-19 起）**：9/16 加息与 9 月 SEP 路径已落地，高估值成长 `d_base` 取上沿、`cap_final` 下调一档仍为系统性档位；隐含降息以“无降息 + 年内可能再加一次（9 月 SEP 年底中值 4.10%）”作压力情景，不把未来加息当已决定。真实逐股复评执行 `null`。出口为**不加息且官方证据支持紧缩路径回撤**才进入常态化复核（light）；声明、发布会或正式 SEP 均可举证，须比对上次采纳路径，不加单项/反弹均不满足，不锁到 12 月；逐股压力核验仍强制；再加 25bp 则维持并复核是否加码，鹰派指引维持从严。盈利可对冲者按 §0 三项合取例外不机械冻结。
- 贵金属标的（供给冲击重估型贵金属分支，2026-09-12）→ 强美元 + 加息基准化为基准情景：`r_v5` 上调一档、加仓判断从严；黄金收复 4500 后撤销复核；黄金连续两周收于 4300 上方且美元 100 上方→基准情景降级为对称情景复核（2026-09-19）
- 油价敏感成本端 / 购进价格暴露的中下游制造（2026-09-12）→ V5 100→130 美元情景不过则提高 `r_v5`、取消本轮追加计划；供给受益标的 85 美元回落情景不过则 加仓判断从严（2026-09-19 起 85 美元情景为上游资源标的必答基准候选）
- 负反馈修复**回退深化（截至 2026-10-11）**→ 新承接候选（含低位价值轮动）整体冻结，存量追加买入暂停；真实账户执行 `null`。本期新增三项合取深化退出阶梯当前未满足，降回“等待触发”仍不能跳过既有三项重建条件直接恢复买入型 Price Map；存量硬证据持仓防守持有，卖出需业绩/订单证据。
- 内需暴露标的（2026-09-19）→ 收入端依赖内需且无对冲证据者按从严收入假设重算 V50、`cap_final` 下调；"十五五"规划受益不豁免
- 规划型政策重估标的（2026-09-19）→ 政策重估链只到 (a) 者只给观察价位；出现第二环证据（招标/大基金/财政资金/集采规则）后方进入买入型 Price Map 候选，仍须过盈利锚点
- 正反馈强化型 → 提高 `d_base`，下调 `cap_final`
- 政策链弱 + 盈利兑现链弱 → 只给跟踪价位
- 叙事依赖高 → 先识别 V50 实际资本化的远期收益。未资本化的远景不另扣终局风险；低增长/倍数已吸收部分不再收 `r_terminal`。影响现有利润持续期或有独立剩余终局损失时，给边界后选 `r_terminal`；只有另一独立生存/融资尾部才同时选 `r_v5`。不得由叙事标签自动同时上调；远期 PE 本身含持续性判断，未单列 AI 溢价不证明没有终局风险。
- 成本传导弱 + capex 激进 + 现金流差 → 即使便宜也不得机械重仓
- 高估值 + 财报兑现弱 + 拥挤高 → 上调 `r_chip`、`r_terminal`，显著下调 `cap_final`
- AI/科技纯概念映射缺乏真实客户/订单/回款/现金流 → 只给跟踪价位
- 供给冲击重估型若库存去化/价格传导/利润释放证据不足 → 提高 `r_v5`，加仓判断从严
- 双轴双不利 → 冻结，符合观察估值条件才给观察价
- 双轴一利一损 + 国家队减持（确认）→ 上调 `r_chip` 至少 3 个百分点，`cap_final` 下调 30% 价格和仓位映射不覆盖 R5 冻结，价格先按 §4.1B 去重。
- 鉴别清单判定为正反馈强化型 → 强制按正反馈强化型参数，不得用「便宜」放宽
- **高估值成长估值依赖隐含降息扩张、降息预期归零/转加息、且盈利无法对冲估值压缩（三项合取，判据与例外口径见 §0「隐含降息前置否决检查」）→ 只给跟踪/观察价位**；至少一项已证为假（如盈利足额对冲，未决按 C1）→ 不适用本条，但仍按当期档位从严（全面执行期 `d_base` 取上沿、`cap_final` 下调一档）并过追高否决三重过滤
- **追高否决三项成立 → 只给跟踪价位，禁止追高新开**
- AI 主线即使联动通过、2027 估值不合理 → 上调 `r_terminal`，`cap_final` 下调，加仓判断从严
- AI 主线脱钩假设未验证 → 只给跟踪价位
- 对公司有实质暴露的在册事件窗口前 48 小时 → 临时冻结新开仓，追加买入暂停；过窗按实际影响、其它 Gate 与解除依据复核，不自动解冻、不等下周（R6）
- 仅政策重估链成立而无盈利锚点 → 只给观察价位

#### 6.4 T1 与独立持仓处置条件

**T1 价格条件**按[共享 §6.4 持仓复评起点](stock_research_common.md#64-t1-持仓复评起点)执行。报告说明继续持有所需回报、隐含经营要求、兑现证据，以及为什么在选定价格开始评估。若有利条件在上沿之前就必须同时兑现，可提前复评；选择上沿同样须举证。明显高于 V50 时，应按高估程度评估减仓/退出，不另报第二个卖出金额，也不把高估直接当成经营逻辑证伪。

**复评 / 减仓评估条件（不等待 T1）**：可达性「可能」转「困难」；预期差正转中性；政策传导/盈利兑现弱化；订单/回款/现金流弱化；拥挤度上升但基本面未同步加强；双轴由「双中/一利一中」恶化为「一利一损」；板块国家队首次明显减持（确认）；**美联储/沃什边际转鹰、降息预期下修**（高估值成长）；**估值分位升至追高否决阈值附近（PE/PB 分位接近 80%）** `[脚本已供分位可直接判]`；海外 AI capex 指引边际转弱（订单未转弱时先观察/复评）。单周/单日回调本身不构成减仓或退出条件（须 capex/订单证据转弱，仅限已验证龙头）。

**逻辑失效与风险处置（不依赖 P1/T1）**：下列各项必须逐条注明事实、适用性、确认/未知状态、作用对象、动作和解除/重新研究依据，不把风险程度与处置动作混为一个价格。

| 条件 | 新增暴露与持仓处置 |
|---|---|
| 原持有逻辑必需的经营条件经 §5.2A 证实不可达 | 终局逻辑失效；冻结新增，形成持仓退出要求 |
| 财报证伪核心盈利假设；核心盈利兑现与现金流验证被证伪 | 逻辑失效，冻结新增并形成持仓退出要求；未确认的边际弱化仍按复评处理 |
| OCF 显著弱于利润表 | 复核利润与现金真实性、评估减仓；确认核心现金流逻辑被证伪时按上一条退出，不能把暂时背离直接写成证伪 |
| 海外 capex 指引转弱 **且** 在手订单同步转弱（脱钩证伪） | 按 R7 冻结并重算盈利链、复评持仓；达到 §6.5 的大幅下修且高度依赖条件时形成退出要求 |
| 预期差为负且温度热；持续紧缩下逻辑不成立（盈利无法对冲压缩）；双轴恶化为「双损」 | 按对应 Gate 冻结新增并复评/评估减仓；仅这些市场/估值风险不自动形成清仓要求 |
| 关键 Precheck 项恶化；高拥挤板块踩踏式重定价 | 按硬失败/中度风险/拥挤熔断分别判断，复评/评估减仓；只有对应硬失败或红线得到确认才升级动作 |
| 降息预期归零/转加息且估值依赖降息扩张（估值压缩证实）；追高否决三项同时成立且仍处追高价位 | R2/R3 分别合取，盈利对冲例外只适用于 R3。R1 单独判断三项合取，按对应规则重评/冻结新增并评估持仓，不机械退出盈利未证伪者 |
| 油价冲高到 V5 压力情景（油价敏感标的） | 按 R14 的同口径情景与暴露强制复评、执行适用的折扣/cap/加仓约束；不单凭油价数字清仓 |
| 在册窗口弱情景实现且公司直接暴露 | 按 R6 既有预案和实际影响处理；证伪时进入相应退出条件，未证伪时保留适用限制与复评 |

**完整条件表**：报告逐项保留全部适用的加仓、逻辑失效、复评/减仓和退出条件，不受当前重点监控 0–7 项（旧快照依原契约）的展示上限限制。未触发的条件不是当前阻断；unknown 不当作已证伪或已解除。已确认逻辑失效/退出要求阻断新建仓与追加买入；持仓复评本身不自动阻断全部新增，须回到对应规则。退出要求属于研究判断，执行仍依账户与交易约束，不能伪报成交。已验收的风险收紧不得因报价失败而被隐藏；价格与控制的具体交付/发布隔离见技能输出契约。

#### 6.5 复评 / 熔断

**复评触发**：天花板变量变化、隐含假设跳变、Chip 恶化、政策真实性下降、盈利兑现转弱、订单转化转弱、回款拉长、成本冲击超预期、capex/现金流恶化、拥挤度升温、供给重估逻辑逆转、海外 AI capex 指引转弱、国家队连续减持（确认）、政策曝光被证伪、双轴恶化一档、**降息预期跳变（归零/转加息）、美联储/沃什路径转鹰、美国 CPI 破 4% 且黏性、估值分位突破追高否决阈值、近端业绩缺失确认**。同一布伦特主力合约结算价突破 V5 情景为**一级复评项**（2026-09-12 自准一级上调；含中下游剪刀差暴露标的；2026-09-19 反向：布油连续 5 日收于 95 下方→上游资源标的按 85 美元情景强制复评）；30 年美债收益率再创新高（10/9 同口径 CMT 为 5.60%）与**10 年期站稳 5%（连续 5 个交易日）**为复评项（长久期高估值标的强制；本期连续五个同口径 CMT 观测日 >5%，真实逐股复评执行 `null`）；**硬阈值全面执行复评（2026-09-19，已触发）**——9 月 FOMC 按第一出口落地（加息 + 连续路径），高估值成长按“无降息 + 年内可能再加一次”压力情景复评；真实逐股执行 `null`；**下一强制复评项 = 10/27-28 FOMC 落地**（再加→复核是否加码；不加息且官方证据支持紧缩路径回撤→全面执行放宽至常态化复核；不加但鹰派→维持；10 月无 SEP，声明/发布会亦可举证路径回撤，不加单项不放宽，不机械等待 12 月），10/14 9 月 CPI 为前置观察；贵金属标的于黄金收复 4500 或跌破 4200 时复评（2026-09-12），连续两周收于 4300 上方且美元 100 上方时对称复评（2026-09-19）；负反馈修复重建条件/回退深化线任一命中时承接候选池整体复评（2026-10-11 科创50 <1516.2 已触发回退深化；新增退出阶梯三项合取当前不满足；原重建仍须成交连续 3 日 >2 万亿、同口径两融三连入、科创50收复 1577.36）；规划型政策重估标的于第二环证据出现或 4-8 周窗口到期时复评（2026-09-19）；内需暴露约束解除条件（最新已公布可核验同月社零 >2% 且新增人民币贷款同比不少增）达成时内需暴露标的复评（2026-09-19）。

**熔断触发**：
- 基本面熔断：红线命中 → 否决
- 筹码熔断：Chip = FREEZE → 冻结
- 终局熔断：原持有逻辑必需的经营条件证实不可达 → 逻辑失效、形成持仓退出要求
- 财报熔断：核心盈利兑现与现金流验证被证伪 → 冻结新增、逻辑失效并形成持仓退出要求
- 拥挤熔断：高拥挤题材业绩证伪 + 集中减持/资金流恶化 → 冻结
- 事件窗口熔断：(a) 海外 capex 指引大幅下修且公司高度依赖 → 脱钩证伪标的冻结新增并形成持仓退出要求；(b) Q 财报核心盈利证伪 → 冻结新增并形成持仓退出要求；(c) 美联储路径意外鹰派/降息预期归零/沃什转鹰冲击风格端 → 成长端高估值标的重评/冻结（R2、R3、R4 独立判断，盈利对冲只排除 R3）
- 双轴熔断：双轴骤降为「双损」→ 强制冻结
- 流动性熔断：降息预期归零/美联储转加息冲击风格端，且估值依赖降息扩张 → 高估值成长重评/冻结（按 §0 R2、R3 和 R4 分判，均已排除冻结者按「重评 + 当期档位从严」处理，不作机械冻结）
- 追高熔断：追高否决三项成立且发生估值压缩式重定价 → 冻结

#### 6.6 ETF、流动性与相对行业表现（R22）

完整权威定义见 [共享基础规则](stock_research_common.md) 同节；本节编号保留，按原适用条件执行。

---

## 二、输出格式

### 个股调研结果

#### 0. 数据自检结论
- 主策略：non_dividend；持有目的与路由理由；自动任务披露冻结research_route的规则版本、阈值、TTM股息率、匹配十年政府债YTM、利差/日期/币种/来源；若为 dividend 使用独立模板。
- 数据时效（最新交易日 vs 估值时点）：
- 缺失字段（转人工补充项）：
- 异常/存疑标记：

#### 1. DCS（先给结论）
- 评级：
- 动作：
- 组合动作倾向：增配 / 降配 / 观察
- Gate / 价值可估性 / 买入资格（分别说明；冻结观察价无执行含义）：
- Precheck：
- 机制类型 / 当前权重（高/中高/中）（负反馈修复型须注明当前状态、新增退出三项合取是否满足及真实账户执行证据状态；本期未取得执行证据填 `null`，后续取得可核证据则如实填写；供给冲击重估型须注明贵金属/油气分支；事件驱动重估型须注明"规划型（政策链 (a)）/ 实锤型（(b) 及以上）"；内需暴露程度须标注）：
- 支撑持有逻辑的关键假设与收益验证主线（复评引用上次预期，变化原因和估值影响见 §5）：
- 叙事依赖度：
- 紧缩下独立成立性（成立/部分成立/不成立——盈利能否对冲估值压缩）：
- 温度：
- cap_final：
- P1 / T1：
- 新建仓 / 追加买入 / 持仓处置研究判断（分别列限制与依据）：
- 三条核心理由：
- 双轴定位（主线归属与双韧性 + 拥挤/筹码现状 + 双轴判定）：
- 海外流动性紧缩体制定位与隐含降息压测结果（估值是否依赖降息扩张 / 压缩幅度 / 盈利对冲能力）：
- 追高否决三重过滤结果（拥挤度 / 估值分位 / 近端业绩 三项是否命中）：
- 海外 capex↔国内订单联动验证（仅 AI/算力标的）：
- 在册事件窗口适用性及预案（无实质暴露注明依据后不适用；相关窗口逐项对应「0. 决策原则 → 滚动事件窗口强制项」的当前在册窗口；油价一级约束与内需暴露同时核对「3.3 Non-Price Risk」）：美联储/流动性、油价三层暴露、海外 AI capex/财报指引、国内反内卷/PPI/经济金融数据、公司财报、国内重大政策会议及专项规划。逐项填写窗口、公司暴露、前后预案与触发动作；不得漏项。

#### 2. Precheck Gate
| 项目 | 数据来源（已供/需补） | 结论 | 核心证据 | 是否构成约束 |

#### 3. 公司机制归类
- 类型 / 当前权重：
- 归类理由：
- 对 d_base / cap_final / 加仓约束的影响：
- 正反馈强化 vs 周期反转鉴别清单结果（仅当归此两类时填）：
- 若为 AI 正反馈强化型：是否满足结构阿尔法门槛（逐季兑现 + 订单可见度 + 2027 估值合理）：

#### 4. Gate & Non-Price Risk
- 市场温度 / 对 d_base·cap 的影响：
- ETF/指数身份及有效日期、实际流动性与被动资金暴露（§6.6，来源/统计覆盖/缺口/容量与风险归属）：
| 模块 | 结论 | 风险等级 | 对 Price Map 的影响 |

#### 5. Valuation Engine
- 估值方法 / V50 核心假设 / V5 核心假设：
- §4.1B 经济损失归属（事实/期间→损失→已吸收→独立残余→唯一计价位置→敏感性）；§4.1C 股本—资金—用途—收益桥及条件情景：
- 资本配置与模型实际涉及的股东分配（共享§4.1A）/ 留存、必要投入与期末价值桥 / 唯一计价与敏感性；不要求红利专用台账或逐年股息预测：
- 不对称性等级 / `r_v5` / 高强度结论是否受限：
- 收益验证链选择：
- 主行业/辅助基准、固定观察窗口与含分红同口径相对表现；盈利/估值/风险暴露/资金归因及不能归因部分（§6.6）：
- 隐含降息压测（隐含降息 bp / 无降息情景压缩 / 盈利对冲能力）：

#### 6. Terminal & Expectation
- 隐含终局利润 `[已供]` / 隐含倍数=K×PE_TTM `[已供]` / 隐含终局收入 / 隐含市占率：
- 现价要求、可达性与预期差 / 原持有逻辑必需的经营条件与可达性（分别列期限、证据、反证及处置）：
| 变量 | 当前假设 | 监控信号 | 触发动作 |

#### 7. Price Map
- `d_base` / `r_chip` / `r_v5` / `r_gov` / `r_terminal`：
- P1 / T1（唯一两个核心价格）：
- R22 机会成本（量化/未量化/无合适替代及依据；H、h_abs、ETF预期回报、a、分配与期末价值、成本/风险口径、原P1与最终P1桥）；ETF/流动性/相对表现逐项唯一归属，T1变动或不变理由：
- 完整条件表（稳定 ID / 条件与证据 / 当前状态 / 作用对象 / 动作 / 解除或重新研究依据）：
- 复评触发条件 / 熔断条件：
- 在册事件窗口期临时规则 / 追高否决·隐含降息 临时规则：

#### 8. 最终结论
- 是否值得跟踪/买入：
- 当前最重要的正面因素：
- 当前最重要的风险因素：
- 哪些信号出现后可以解除冻结或提高评级：
