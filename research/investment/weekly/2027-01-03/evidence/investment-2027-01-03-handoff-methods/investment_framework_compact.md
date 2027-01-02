<!-- stock-framework-dependencies: {"ai_business_supplement.md": "7506667cf95dbd0a0d7d1dbd88761cd13eee9293d7ce3d4aa7805441dfedcbe0", "dividend_framework.md": "17efccbf4d7573d2e3e222222be740a876abf5e260df5964a5dfa54473950daf", "dividend_framework_compact.md": "0900807e4860f2ce347d740422c4106c6ac9f7e4e119897e9fa9a104de697319", "dividend_report_template.md": "1e07244db997e2f24f026af9526cb79b278311cd17139660f8ddd14856ac54e4", "drug_pipeline_supplement.md": "e98bcae26d48a6baf2871d574bd2273b95cc57201b54240235f4cd46f44849ca", "stock_research_common.md": "7b5f081c13da65a5aeb1048a0f75f899232e2605ec106f823b7b6c07dd13225c"} -->
# 个股调研框架 · 精简版

交付方法修订于 2026-12-21。市场观察日见原位状态块。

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

对 **{{COMPANY_NAME}}（{{TICKER_OR_CODE}}）** 在 **{{VALUATION_DATE}}** 的中长期投资价值给出：评级 + 买入/观望/回避 + 增配/降配/观察 + Price Map（P1/T1/cap）+ 独立加仓约束、逻辑失效及持仓处置条件。市场范围：中国 A 股 + 港股。 先说明普通股回报来源、必要投入与反证，再核现价要求。机制权重只分配研究精力。分判价值、能否新增、持有理由及下一项关键证据。

本次方法修订日期为 2026-12-21。2026-11-17 已同步 canonical §4.1D 已给价报告的中性校准，接续有依据假设、留空复核、观察用途及 §4.1B–D/§5.2A；实际采纳以匹配正文指纹的 adopted handoff 为准。历史市场状态不刷新，隔离估值不提升正式报价。下述采纳记录保留历史接续依据。

两价初始采纳日期：2026-10-18；当前方法由已采纳的两价及控制语义接续R22与共享股东分配一致性，版本身份见文件头及最新 adopted 方法副本。未涉及的固定核心参数沿用 canonical。业务数据取证适配日期为 2026-11-22。T1 持仓复评选价修订日期为 2026-11-27。正文历史状态日期：2026-10-11（A/H 最近实际交易日10/9），受限观测按块内日期。与[完整版](investment_framework.md)同步；方法、参数及歧义以完整版为准。

控制语义采纳接续：`stock-two-price-controls-v2` 于2026-10-19先隔离验证，后经 PR #51（2026-10-20，`346caada9172b4346c6b9246cb66978b06024ba4`）合并 main、10/25及11/01 adopted handoff 接续；旧“仅隔离”注记不再代表当前生产状态。市场状态未刷新。

方法增补日期：2026-11-06。用户明确采纳 [R22] 并授权兼容检查后同步生产；新准备研究使用本版，旧批次保留冻结方法并在发布前核兼容，不追改历史报价。原正文状态日期与受限观测块保持原值。凭证见[生产接续记录](../research/investment/maintenance/2026-11-06/investment-2026-11-06-etf-relative-production-codex.md)。

历史分红估值采纳日期为2026-11-12；其专门预测与DDM细则现归红利HD4A，非红利只执行共享§4.1A的一致性规则。旧批次保留冻结方法并在发布前核兼容。依据、验证和接续见[采纳记录](../research/investment/maintenance/2026-11-12/investment-2026-11-12-dividend-production-codex.md)，初始设计见[适配记录](../research/investment/weekly/2026-11-12/investment-2026-11-12-adaption-report.md)。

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

## 0. 决策链总览

```
数据包自检(§2) → Precheck 10闸+必答(§4，硬失败→冻结/否决) → 机制归类(§5，六型→参数)
→ Gate 决策树 + Non-Price Risk(§6) → 估值 V50/V5 + 验证链(§7) → Terminal 隐含终局(§8)
→ Price Map P1/T1 + 独立加仓/逻辑失效/持仓处置(§9) → 结论输出(§10)
```

任何一步产出「冻结/否决」即终止后续买入型结论；冻结必须附解除条件。**价值可估性与买入资格分判**：仅市场状态/有实质暴露的事件临时冻结且公司事实可靠，继续 V50/V5、Terminal、折扣敏感性与观察 P1，报告/JSON 仍为 `frozen`，新建仓与追加买入均受阻，不作执行许可；真实公司硬失败/治理红线或核心事实不足则不产新 P1。旧 frozen 空值仍可读取。固定规则 R1–R21 保持原编号及定义，新增 R22；D1–D8 记录当期配置。规则引用不新增隐含条件。方法以[完整版](investment_framework.md)为准，精简版同步维护；§1 保存状态判据和历史示例。按估值截止内、方法兼容的已采纳观测逐项重判，旧“当期”不自动延续，缺证不解除原控制。

## 1. 动态配置层（历史快照 @2026-10-11，使用前按观测日期复核）

- **D1 紧缩体制 = 全面执行激活**（[R2][R3][R18]）：9/16 Fed 已加息 25bp 至 3.75%–4.00%；9 月 SEP 年底中值 4.10%用作“无降息、年内可能再加一次”的**估值压力情景**，不是 Fed 决定或市场概率。10/7 纪要称年内再加可能合适。美国财政部同口径 CMT 10/5—10/9 十年期 5.31/5.27/5.28/5.22/5.24%，10/9 三十年期 5.60%；美元当期同口径连续值 `null`。最近已核美国 8 月 CPI 3.4%未破 [R2] 的 >4%，9 月 CPI 待 10/14；沃什转鹰当期是否命中须待官方原文核验，状态 `unknown`；9/16 加息与 9 月 SEP 路径已核，不据旧 CPI 判当期新冻结。全面执行仍令高估值成长 `d_base` 取上沿、`cap_final` 下调一档，逐股过 [R3] 三项合取及盈利对冲例外；真实逐股复评执行 `null`。十年期同口径连续 5 个交易日收于 5% 上方是二次复评项，当前水位已满足，实际执行 `null`。

  **出口与窗口**：10/14 美国 9 月 CPI 同比 ≥3.6% **或** 核心环比 ≥0.3%→10/27—28 再加作为条件性基准、全面执行不变；同比 ≤3.2% **且** 核心环比 ≤0.1%→常态化复核前置，仍须后续 FOMC 条件。10/27—28 FOMC 再加 25bp→维持并复核是否加码；**不加息且官方证据支持紧缩路径回撤**→常态化复核（light）；不加但鹰派→维持。官方声明、发布会或正式 SEP 均可举证，须比较上次已采纳路径并定位原文；10 月无 SEP 不阻止复核，不加单项/反弹不放宽，不机械等待 12 月。逐股隐含降息压测与盈利对冲核验仍强制。
- **D2 分母冲击期与非对称双情景 = 激活**（[R13][R16][R18]）：基准为 D1 的无降息、可能再加一次压力情景 + 十年期 CMT >5% + 三十年期 10/9 为 5.60%；美元当期值 `null`。对称情景为后续不加息**且**官方声明、发布会或正式 SEP 支持紧缩路径回撤；不加单项不足，不锁某个 SEP 披露日。加减仓须回答两情景，基准情景站得住为必要条件；有正式报表硬证据、估值不依赖远期贴现的存量不因价格恐慌退出。
- **D3 油价/贵金属 = 一级约束维持，升降档待同口径核验**（[R14][R15][R17]）：V5 油价敏感成本端及中下游制造 **100→130 美元**压力情景与上游资源 **85 美元回落必答基准候选**保持；购进—出厂剪刀差从严。布伦特升级依据为同一主力合约连续 3 日结算 >100 美元；霍尔木兹实质封锁使主力站上 130→V5 上沿复核 150；同口径主力连续 5 个交易日收于 95 下方→复核降回准一级且供给冲击权重高→中高复核；霍尔木兹重开/实质缓和使主力跌至 85 下方→复核降回次级并强制复评涨价链。EIA 布伦特欧洲**现货** 10/2 为 135.51，与上期 12 月期货 102.25 不同标的；当前完整主力连续结算序列 `null`，全部升降档状态 `unknown`，不可用现货触发期货阈值。IEA 10/7 约 1 亿桶为 3 月既有承诺尚未释放余额，非 10 月新增释储。7 月/8 月 PPI 同比 +3.5%/+3.8% 主要受进口通胀驱动，不能凭正值判需求恢复；8 月购进 +5.8% > 出厂 +3.8%（2 个百分点）是既有中下游压力锚。9 月中国 PPI 原文本次未核，剪刀差不转中性。

  贵金属“强美元 + 加息落地”原基准情景及 [R17] `r_v5` 上调一档、加仓判断从严保持；当期黄金/美元同口径连续数据 `null`，不判新触发。黄金收复 4500→上调撤销复核、强美元注记降级为对称情景复核；黄金跌破 4200 **且**美元站稳 100→`r_v5` 再上调一档；黄金连续两周收于 4300 上方**且**美元 100 上方→强美元基准降为对称情景复核（light）。油气/煤炭/航运独立于强美元条件。未合并的“贵金属累计两档”不在册。
- **D4 机制权重表 = 原档位保持**：高 = 稳态现金流 / 供给冲击重估 / 事件驱动重估；中高 = 周期反转；中 = 负反馈修复（当前回退深化）/ 正反馈强化。权重是研究覆盖，不是买入许可；本期未有 A/H 近端正式盈利样本支持跨档。事件规划型新文件只到政策链 (a)。
- **D5 机制状态与负反馈状态机**：负反馈修复 = **回退深化（截至 2026-10-11）**：科创50 10/8、10/9 收 1456.32/1457.27，均 <1516.2，已**独立充分**满足原“任一深化线命中”条件。9/30 融资余额日差仅代理，完整两融净变动和 10/9 全市场融资余额 `null`；不能称三项深化线都已核。规则层低位承接候选池整体冻结、存量追加买入暂停；真实账户、持仓与成交执行 `null`。存量有正式订单/盈利硬证据者防守持有，卖出仍须证伪，不因指数破线机械清仓。

  **既有重建与回退条件（唯一状态机）**：成交连续 3 个交易日**严格 >2 万亿 且**同口径两融连续 3 日净流入**且**科创50收复 1577.36→恢复“启动确认”复核（light）；三项未同时达成不得给新承接买入型 Price Map。科创50跌破 1577.36 **或** 创业板跌破 3286.55→“重建进行中”浅回退“等待触发”（light）；若同时命中下列深化线，由**深化优先覆盖**，不能用浅回退解除冻结。成交跌破 1.6 万亿 **或** 科创50跌破 1516.2 **或** 同口径两融单日 -150 亿以上净偿还→回退深化并冻结候选池、暂停存量追加买入（light）。**本期新增的深化退出**唯一固定定义见 [R21]，当前不满足；退出只降回“等待触发”复核，不越过原重建三项。ETF 同口径**涨日净流出连续 3 日**→承接改判“兑现型”并注记；本期连续数据 `null`，不能用不同样本 ETF 净流入豁免深化。

  稳态现金流 = 高权重研究覆盖，围绕经营持续性、资本配置与下行保护，不以收息或风格轮动定义；收入暴露、现金流与实际流动性逐股核验。油气双属性按 85 美元情景重算。周期反转 = 中高权重但依赖内需的需求端只作观察；右侧升格须购进—出厂剪刀差收敛 **且** 社零/信贷回升 **且**成交回 2.3 万亿上方，三项合取，9 月硬数据待核；存储/供给分支分别按归型。供给冲击 = 高权重，油气/贵金属分支按 D3 分判，合约价/现金流现验；存储合约价只作价格证据，A 股 AI 存储默认仍归正反馈。事件重估 = 高权重，10/9 新质生产力《意见》仍仅 (a)，[R19] 第二环缺预算/招标/份额/收入。正反馈 = 中权重，旧 9 月镜像反攻只作历史样本；本期科创50深化优先，美光 FY26Q4/FY27Q1 是海外外部锚，A/H 正式订单/利润率/OCF `null`，不豁免 [R1][R3][R8]。

  **盈利兑现合格线**：利润率趋势 + OCF 匹配度为门槛；逐季兑现 **且**订单可见度**且**估值端低敏感，缺一不可。预告≠正式报表，海外锚≠A/H 报表。猪链子映射 9 月下旬官方外三元 10.3 元/kg <10.5，原“三季报映射”失效；旬价非企业实现售价，粮食/种业独立判定。[R20] 内需约束保留。
- **D6 在册事件窗口重点**（[R6]）：① 10/14 美国 9 月 CPI、10/27—28 FOMC 声明/发布会、12/8—9 正式 SEP；同口径十年期 CMT 连续 5 日 >5% 复评，真实逐股执行 `null`；美元连续值 `null`。② 10 月下旬海外 AI 大厂 capex 指引 **且** A/H 在手订单验证；光模块另核 S.5548 委员会/两院/成法及美国联邦关键系统订单敞口（9/24 提案、成法五年后限制，有例外；不是现行禁令）。③ 9 月中国 PPI/社零/新增贷款官方原文本次未核，披露状态不判；维持购进—出厂剪刀差从严及内需弱，待数据核 [R20] 合取。④ A/H 三季报正式利润率/订单/OCF；BD 逐项核对交易对手/付款主体→生效条件→交割→实际到账→上市公司收入确认→里程碑持续性。恒瑞 3 亿美元合同首付待交割、到账/收入 `null`；阿斯利康 20 亿美元股权投 Summit，非康方收款；美光仅海外锚；猪链映射见 D5。⑤ 10/9 新质生产力《意见》进政策窗口，仅 (a)，按 [R19] 查预算/招标/份额/收入第二环；重大政策会议前 48h 仍执行 [R6]。油价一级三层暴露与同口径主力结算按 D3 对每只适用标的入预案。
- **D7 当期防过度反应**：节后 A 股仅 10/8—10/9 两个交易日，不能以 ETF 不同样本净申购/单日反抽解除 D5 深化，不把融资余额差当两融净变动；也不因指数破线机械清仓硬证据存量。10 年期 CMT 五日 >5% 支持规则复评项，但逐股真实执行 `null`；旧 FedWatch 概率、9 月 SEP 中值不等于 10 月市场定价。10 月无 SEP，“不加”单项不放宽。EIA 现货/期货不混判，IEA 既有未释余额非新增。黄金/美元最新连续值缺，勿称新两档执行。S.5548 委员会提案非现行全面禁令；BD 合同/第三方股权款非 A/H 已入账；政策文件 (a) 非订单；猪价 10.3 只令猪链子映射失效，不证伪农业全体。
- **D8 内需暴露约束 = 激活**（[R20]）：8 月社零 +0.4%、新增贷款 600 亿（同比少增 5300 亿）、社融 1.66 万亿（少增 9083 亿）仍是最近已核硬锚；9 月社零/贷款/PPI 本次原文未核 `null`，不推断披露状态。收入端依赖内需的公司按从严收入假设，政策受益不豁免；不依赖内需的外需存储/AI/出口按各自证据判。解除按滚动月度：截至研究日最新已公布且两项均可核验的**同一月份**社零同比 **>2% 且**新增人民币贷款同比不少增→复核（light）；仅一项达成则维持并注记，缺原文/月份不齐/口径不可比补证、不混月，也不固定锁在 9 月。

## 2. 数据输入契约

有随附数据包时按本次估值版本取用。量价、估值、财务、分位及 Terminal 初值经自检后直接引用。影响结论的冲突或口径不明时定向核原文。

**自检 mini-gate（引用前必过）**：① 时效一致（最新交易日 vs 估值时点；财报为最新已披露期）；② 缺失检测（「—」/「数据为空」→ 转 `[需人工补充]`，禁止旧记忆或估算填充）；③ 异常标记（OCF/净利剧烈背离、分位=100%/0%、扣非与表观异常偏离 → 标「存疑」，不作 Gate/熔断硬依据，二次核对）。

**字段→模块**：量价快照→Price Map；估值分位（PE/PB/PS/换手 近1/3/5年）→[R1]仅②的PE/PB/不对称性；盈利数据（营收&YoY/归母&YoY/毛利净利率/扣非/ROE）→Precheck#1；现金流（OCF/OCF·净利比/应收·存货·合同负债/capex）→Precheck#3、#8；北向持股→Chip；

披露日历→[R6]；Terminal 初值（隐含终局利润=市值×K、隐含倍数=K×PE_TTM）→§8；温度代理（50ETF 波指、沪深300）+宏观（中国PPI/CPI、美国CPI）→§6 温度、Precheck#4。

按[共享业务取证规则](stock_research_common.md#用业务数据检验持有假设)执行。主策略依 C0。字段齐全度、业务标签与短窗涨跌本身均不构成估值加减项或交易门槛。§1/3 首研列持有假设及反证，复评对照上次预期，未留预期从本期建基线。§2–5 按实际分部核主体、期间、可见披露与原产品口径，分开集团实绩、业务实绩及行业参考，去除分项重叠。对决定结论的变化说明维持或调整哪个盈利、现金流或投入假设及每股影响，已有计价只计一次。分别核报告期、披露日和观测日；只有观测时间的产品分项须用当时冻结值或截止内原文做历史研究。方向、旧期或缺数按 §4.1D 补证或设界；旧包无补充段仍可研究，旧冻结按原方法。§6–7 按 [R22] 匹配同日同口径的宽基/行业/同行，5/20/60 日是近期观察，价格与含息收益分列，差额缺证则分别列可核读数。只有股价变化时沿用有依据的经营假设，核对现价隐含条件与预期回报；命中既有价格或风险条件按原条件处理。§8 列下一项能改变假设的披露。

**数据包不替代**（AI 搜索+人工补充）：订单真实性；海外 capex 指引与订单联动；政策实锤；Terminal 假设（TAM/份额上限/稳态净利率）；国家队持仓（[R11]）；紧缩体制判断输入（点阵图/降息预期/沃什路径/隐含降息 bp）；SOX、VHSI 精确值。

## 3. 全局规则（R-ID 权威定义）

**价格优先级**：全文上调/提高/取上沿及固定百分点先按 §7 经济唯一计价（canonical §4.1B）；三值条件按 §4，所有资格/cap/持仓限制独立保留。

- **R1 追高否决三重过滤**：① 公募持仓分位 ≥88% 或 板块换手率分位 ≥95%；② 适用的 PE 或 PB 分位 ≥80%；③ 无当季/次季可见业绩仅远期空间。**三项同时成立 → 追高否决**：只给跟踪价位、禁止追高新开；处于追高价位 → 拒绝买入型 Price Map/临时冻结新开仓（不冻结已有合理持仓）。边界：超跌真成长深度回撤后 ②③ 通常不再命中，本条不得机械封锁"有正式中报硬证据的负反馈修复承接"；修复期或窄门标的单周急涨后重新逐项过滤。 单项高拥挤仅提示。①不能用个股换手。②事先定窗，复评承接仍可比的有据窗口，否则各指标依次取近3/5/1年首个可用值并说明回退，不择极值。亏损剔除PE，无适用项记未知。③缺预告不证明业绩不可见。缺项按C1。追高价位事前列价格/估值/业绩依据及重判条件，单日上涨不够。三项已中、价位待核不给资格。处追高价位或已压缩式重定价保留`frozen`。
- **R2 海外流动性紧缩体制一级约束（带硬阈值）**：紧缩是高估值成长的压缩风险（非回报来源），判断主轴=**盈利能否对冲估值压缩**。**硬阈值：美国 CPI>4% 且 降息预期归零（或点阵图转加息）且 估值依赖降息扩张 → 高估值成长冻结**。三分支当期状态与执行档位见 D1（全面执行时按 [R18]）。本条硬阈值是**独立且更严**的三项合取（含 CPI>4%），最近已核 8 月 CPI 分支未命中、9 月待官方数据；不以旧值判当期新触发（D1）；

  [R2] 与 [R3] 分判，盈利对冲不豁免已命中的 [R2]。
- **R3 隐含降息压测（前置否决）**：高估值成长逐标压测（隐含降息 bp/无降息情景压缩幅度/盈利对冲能力），基准情景由 D1 给定。**冻结判据（三项合取，本条为唯一出处；[R18] 与引用本判据的检查使用本条，[R2] 独立硬阈值仍按 [R2]）**：① 估值依赖已证伪降息叙事（隐含降息 bp > 0）；② 降息预期归零/转加息；

  ③ 盈利无法对冲估值压缩。**三项同时成立 → 冻结**，不给买入型 Price Map，按无降息情景重估。③ 的判定：有合约级订单可见度（存储合约/光模块缺货，[R8] 现验通过）或有政策映射且报表可验（[R19] 第二环达成）→ 进入下述压测，已证足额才排除 [R3] 冻结；**不冻结 ≠ 放宽**——仍按 D1 当期档位从严（全面执行期 `d_base` 上沿、`cap_final` 下调一档）、按无降息情景重估，并逐股过 [R1][R5][R8]。

  分证估值依赖与降息预期，不能由加息反推隐含bp。固定时点/期限/股本/币种及其余假设，核订单→交付→利润率→回款/报表。在同一主模型比较经营补偿与压缩，正盈利可比时用压力EPS×压力PE对参照EPS×参照PE，反求所需EPS，已计订单不再加。可信区间全足额（含相等）则③false，全不足true，跨界/缺关键量unknown。按C1，不重扣V50，[R2][R3][R4]独立。
- **R4 紧缩下独立成立性**：持续紧缩/无降息/估值压缩情景下逻辑成立性判定：成立/部分成立/不成立。不成立→冻结，部分成立→不给激进仓位与完整买入型 Price Map。核无降息时原收益来源能否支撑投资理由。已证仅部分兑现且不足以支撑完整方案才记部分成立。缺证按 C1，不能把未知归入部分成立，也不能直接用 R3 的单项结果代替整条持有逻辑。
- **R5 双轴定位强制**：(a) 主线归属与双韧性（订单可脱钩海外 capex + 盈利可对冲估值压缩）；(b) 拥挤与筹码结构（含国家队 [R11]）。双损或§6联动的任两项成立 → 冻结、不给完整买入型 Price Map。D8 激活时 (a) 的"内需端受损"须显式标注暴露程度与对冲，不得留空（[R20]）。
- **R6 滚动事件窗口强制**：逐项核对 D6 在册窗口对公司的实质暴露（收入、成本、融资、订单、治理或估值的可追溯传导，日历同日不够）。相关窗口前 **48h** 冻结新开仓、暂停追加买入，已有持仓按预案；相关窗口缺预案同样冻结。无实质暴露可说明依据后不适用；未知则定向补证并保留受影响买入限制，不扩大为全市场统一冻结。过窗按实际影响、其它 Gate 与解除证据及时复核，不因日期过去自动解冻，不等下周；临时冻结且事实可靠者继续观察估值。 记时区与传导。浮息债核规模/重定价日/币种/对冲，不能凭有债或模型遗漏断有无暴露，预案不抵48h限制。按相同时区核至事件的剩余时间，大于零且不超过 48h 即入窗。时间不确且可能跨界按未知，事件实际公布后用已披露影响复核。
- **R7 AI 脱钩证伪**：海外 capex 指引转弱 且 在手订单同步转弱 → 冻结。
- **R8 AI 结构阿尔法门槛**：逐季兑现 + 订单可见度（1.6T 光模块/CPO 交付/**存储合约价**、毛利率、正式报表；存储锚引用须以最新合约价+当期报表现验，当期锚值见 D5）+ 2027 估值合理 三者同时成立方保留买入型 Price Map（仍须过 [R1][R3]），否则只给跟踪价位；窄门通过者不得外推至同板块其他标的（当期验证见 D5）。
- **R9 已迁出：红利专用规则索引**：现行定义见[红利HD6](dividend_framework.md#hd6-利差估值与拥挤的角色)。非红利新研究不执行旧红利三项数据门槛；此编号仅供历史追溯，不再列入强制映射。旧冻结批次与既有效力控制按原方法逐项复核，不自动解除。
- **R10 主线消化≠主线终结**：仅适用于已验证近端业绩的主线龙头之减仓判断——单周/单日回调不自动触发减仓或退出，先以"海外 capex 指引 + 在手真实订单"定性。不得反用为对高拥挤/高估值/无近端业绩标的的追高理由。
- **R11 国家队口径**：持仓变化为跟踪信号，须官方披露确认，媒体报道不作既成事实。
- **R12 高低切位置纪律**：「位置低」本身不构成买入条件——低位补涨标的须与中报受益线重合并逐股经盈利兑现链验证，无业绩纯补涨股排除承接；卖出同样以证据（业绩证伪/订单转弱）而非价格回调为准。
- **R13 分母端冲击期加仓纪律**（D2 激活时生效）：「跌多了」不构成加仓标准——长久期高估值资产在 30 年美债利率趋势逆转前禁止左侧抄底；对称面：外生分母冲击≠盈利证伪——有正式中报硬证据、估值不依赖远期贴现的持仓不因价格恐慌退出。
- **R14 油价约束（三层暴露必答）**（层级由 D3 定，当期一级）：油价同时驱动 ①分母端（通胀→利率→估值压缩）、②上游分子端（资源链利润）、③中下游分子端（购进-出厂剪刀差 = 利润率挤压，D3 激活时生效）。油价敏感成本端标的（航空/物流/化工下游等）与购进价格暴露的中下游制造 → V5 压力情景（上沿由 D3 定，当期 100→130 美元）**强制适用**，不过则提高 `r_v5`、取消本轮追加计划；

  剪刀差扩大且本公司无法转嫁 → 普通成本进利润率，只有未被利润率/再投资/现金桥/倍数吸收的额外尾部才调 `r_v5`，列已吸收与残余；未量化宏观代理不按比例扣公司利润；资源受益标的 → 对称核验油价回落至 85 美元下方情景（[R15]；D3 标注"必答基准候选"时须作为主情景之一给出现金流稳态），不过则 加仓判断从严；油价上行 30% 情景 OCF 转负且无对冲 → 硬失败。 分层判适用性再判V5，核运费、调价时滞、库存及套保。不适用须有据，缺数据按C1保留受影响限制，不推定OCF转负。
- **R15 供给冲击归型指引**：外生供给中断驱动的涨价（霍尔木兹类油价/资源）→ 归**供给冲击重估型**，不得因"涨价+报表兑现"归周期反转右侧（需求端条件见 D5）；供给证据（中断持续性/库存/产能）+利润传导核验强制，**油价回落对称情景强制入 V5**（供给冲击定价不固化为永久假设）；贵金属分支与油气/煤炭/航运分支分别判定，不得整体升降级（[R17]、D3）。
- **R16 非对称双情景纪律**（D2 双情景窗口激活时生效）：在册宏观事件窗口期内所有加减仓动作须显式回答 D2 给定的基准/尾部两种落地情形，权重非对称：**基准情形下站得住是必要条件**，尾部情形只作对称提醒——不清仓有正式报表硬证据、估值不依赖远期贴现的持仓，不单边做空；对称提醒：不因"利空出尽"叙事对无近端业绩科技左侧抄底（被定价的是单次动作，未被定价的是路径），也不因基准情形对分子端未证伪的持仓恐慌清仓。
- **R17 贵金属分支基准情景**（D3 贵金属分支=强美元基准时生效）：贵金属类标的以"强美元 + 加息落地"为基准情景给折扣——`r_v5` 上调一档、加仓判断从严；通胀受益属性只作为对称情景保留，不得单边押注；撤销/再上调/降级条件见 D3。
- **R18 硬阈值全面执行期规则**（D1 全面执行激活时生效）：① 高估值成长标的 `d_base` 取上沿、`cap_final` 下调一档为**系统性执行**（非预防性）；② [R3] 按 D1 基准情景全面从严——从严的对象是压测的情景取值与参数档位，冻结与否仍以 [R3] 三项合取判据为准，本条不另立冻结口径；

  ③ 无近端业绩科技的反弹不构成左侧买入理由（杠杆回流是镜像正反馈对称面，非订单证据），[R1] 与 [R3] 逐股必过；④ **冻结口径 = [R3] 判据第 ③ 项（盈利无法对冲估值压缩）的判定规则**——有合约级订单可见度（存储合约/光模块缺货）或有政策映射且报表可验的标的仍须按 [R3] 量化足额，才排除该项冻结；

  **不冻结 ≠ 放宽**：本条 ① 的系统性参数与 [R1] 追高否决对其全额适用；⑤ 反弹不撤销：全面执行的放宽只由 D1 所列下一窗口出口触发。
- **R19 规划型政策重估口径**："十五五"专项规划等方向性文件只满足政策重估链 (a) 政策落地；须在 4-8 周内出现第二环 (b) 份额传导证据（设备招标/大基金出资/财政资金/集采规则等）方可作估值锚、进入买入型 Price Map 候选（仍须过盈利锚点）；第二环证据出现前只给观察价位；4-8 周窗口到期无证据 → 撤销买入型候选资格、转观察价位。政策 beta 不豁免 [R20]（"政策周期 ≠ 需求周期"）。
- **R20 内需暴露约束**（D8 激活时生效）：适用对象由"收入端是否依赖内需"决定（中下游制造/可选消费/汽车/地产链/依赖内需的周期反转候选），不由"是否政策受益"决定——必须显式回答内需暴露程度（收入端依赖内需的比例）与对冲（政策/外需/提价），收入增速假设按从严核验；暴露高且无对冲证据 → 按从严收入增速假设重算 V50、`cap_final` 下调；

  不依赖内需的分子链（存储/AI 硬件外需、出口链）不适用本条从严。解除条件见 D8。
- **R21 负反馈回退深化的对称退出（2026-10-11 方法澄清）**：处于 D5“回退深化”时，取**同一组连续 3 个 A 股交易日**，每一日均须沪深成交额 **>1.6 万亿元 且**同口径**完整两融净变动 >-150 亿元 且**科创50**官方收盘价 ≥1516.2**；三项逐日齐备→仅降回“等待触发”**复核（light）**。成交=1.6 万亿元或两融=-150 亿元不通过；指数=1516.2 通过。按 A 股交易日历，周末/休市不计、不要求自然日连续；缺日、不同日期组、只得盘中值、代理融资余额日差或关键缺口为 unknown，不能据此判满足。不能直接恢复买入型 Price Map 或追加买入，仍须 D5 原重建三条件与逐股复评；原 >2 万亿元路径独立可用，不必先过本阶梯。canonical §2 参数映射为唯一来源；此为本次授权的方法澄清，不追溯冒充旧规则已完整。当前状态未重算。

**D5 复评**。先核买入或追加是否依赖负反馈修复。单纯回撤不认定为新承接。原计划沿用完整 ID，新增独立计划用 `D5:<实例>`，按各自作用范围记录阶段和证据。R21 退出只回等待，原重建路径仍可独立使用。重建条件满足且逐股复评完成、证据齐备才能解除该实例。改名、换轨不跳过旧计划。
- **R22 ETF、流动性与相对行业表现**：全部 A/H 个股（含非成分股）必答，完整执行口径见 §9「R22 价格映射与去重」，唯一 canonical 来源为 §6.6。身份/历史涨跌不直接调价；交易风险变化复核原属折扣/容量，基本面变化重算 V50/T1，证据足够的 ETF 机会成本仅收紧 P1。每项经济影响唯一归属，不覆盖 Gate/独立持仓规则，不设统一 ETF/alpha 奖罚。
- 其他恒定原则：Price Map 是最终产品，一切模块回到 P1/T1 与独立控制；Gate 仅 通过/冻结/否决；结论用区间分档不做伪精确；折扣 `r_k ∈ {chip, v5, gov, terminal}` 乘法叠加；允许观望/回避，不强行给买入；纯资金面/流动性/存款搬家叙事不构成买入条件也不加分；不得用「政策支持/赛道景气/远期空间」替代财报季验证；

  高估值成长优先验证利润兑现/订单转化/OCF 质量；AI 映射缺真实客户-订单-回款-现金流不给完整买入型 Price Map；阈值是约束而非每周开关，单日/单周噪音不升级为框架级变量。
- 买入结论合法基础（至少其一）：盈利兑现；盈利兑现+供给出清（反内卷→PPI 转正；归型仍按反内卷政策驱动归事件重估、需求端升格另按 D5 三项合取）；政策重估+盈利兑现（规划型受 [R19] 约束）；AI 主线（盈利兑现+海外 capex↔国内真实订单联动验证通过）；负反馈修复/高低切（低估值+修复证据，经盈利兑现链验证，受 [R12] 与 D5 状态约束——本期回退深化时候选池冻结，退出深化后仍待原重建条件才可恢复买入型 Price Map）。

## 4. Precheck Gate（10 闸）

逐项给出：结论、核心证据、是否构成约束。条件记 true/false/unknown 并附证据；unknown 不补成立数。AND 有false即false、全true才true、否则unknown；OR 有true即true、全false才false、否则unknown。至少k项：已真数T≥k为true，T+未知数U<k为false，其余unknown。三取二 true+true+unknown 成立，true+unknown+false 为unknown，不能称已触发或已证不成立；未证触发不等于资格通过，必要缺证仍限制原 entry/add。未知持仓、治理或现金用途不自动当高拥挤/已损失或扣价；不确定性安全边际须单独论证未覆盖误差与区间（canonical §1.3）。

| # | 闸 | 数据来源 | 判据 |
|---|---|---|---|
| 1 | 盈利兑现质量 | 脚本已供 | 收入增速匹配预期；毛利/净利率逐期改善；扣非 vs 表观背离；利润→现金流映射（#3）。**合格线（当期档位见 D5）：利润率趋势 + OCF 匹配度为筛选门槛（非加分项）**，营收增长/赛道正确不构成证据，仅营收增长而利润率/现金流恶化者按"盈利兑现弱"处理；再加 **订单可见度 + 估值端低敏感**，三者缺一不可。**剪刀差核验点**：公司位于购进-出厂剪刀差哪一端（上游受益/中下游受损），中下游暴露者利润率趋势从严核验，毛利率逐期改善的举证责任在公司（[R14]③）。**内需暴露核验点**（D8 激活时）：收入端依赖内需者收入增速假设从严（[R20]） |
| 2 | 订单转化真实性 | 需人工 | 新签/在手订单、交付、收入确认、客户集中度及回款；AI 付费客户/合同金额/交付/回款与海外 capex↔在手订单联动。创新药 BD 强制拆解**交易对手/收款主体→合同生效→交割→实际到账→上市公司收入确认→里程碑持续性**；最大里程碑额不是已收款或收入。恒瑞 3 亿美元合同首付待 Q4 预计交割，到账/收入 `null`；阿斯利康 20 亿美元股权款付 Summit，非康方。 |
| 3 | OCF 质量 | 脚本已供 | OCF·净利匹配；应收/存货/合同资产异常扩张；合同负债支撑度；「利润增现金流恶化」 |
| 4 | 紧缩体制闸 | 部分供 | 9/16 Fed 已加息 25bp；9 月 SEP 年底中值 4.10%仅作估值压力情景，非市场概率/后续决议；10/9 同口径 CMT 十年期 5.24%、三十年期 5.60%，美元当期连续值 `null`。美国 9 月 CPI 待 10/14；10/27—28 FOMC 无 SEP；不加息且官方声明/发布会或正式 SEP 支持紧缩路径回撤才进入复核，不加单项不放宽、不锁到 12 月。按 [R2] 独立 CPI>4% 三项合取、[R3] 盈利对冲三项合取与 [R18] 全面执行档位逐股判。 |
| 5 | AI capex 联动闸 | 需人工 | 海外 capex 指引、递延/砍单/交付放缓与 A/H 在手订单联动；指引转弱**且**订单同步转弱→[R7] 证伪；[R8] 逐季兑现+订单可见度+2027 估值合理三项合取，存储最新合约价须当期 A/H 正式报表现验，美光实绩仅海外锚。光模块另核 S.5548 委员会/两院/成法阶段及美国联邦关键系统订单敞口；9/24 提案拟成法五年后限制且有例外，非现行禁令。 |
| 6 | 政策受益真实性 | 需人工 | 文件/试点/财政资金/央企动作/反内卷实锤→订单/份额/利润；10/9 新质生产力《意见》与既有专项规划仍只到政策链 (a)，不能替代 [R19] 的预算、招标、大基金出资、集采规则等第二环 (b) 及盈利锚，4–8 周到期仍无第二环转观察价位。 |
| 7 | 供给/库存/价格传导 | 部分供 | 供给扰动、库存、传导及提价；反内卷政策→事件重估 / 需求拉动→周期反转 / 外生供给中断→供给冲击 [R15]。油价一级下上游必答 85 美元回落基准候选，中下游必答 100→130 美元及购进—出厂剪刀差 [R14]；升降档只用同一布伦特主力合约结算，现货/远月不混判，当前主力连续序列 `null`（D3）。 |
| 8 | 资本开支纪律 | 脚本已供 | capex 是否超前需求、回收逻辑清晰度 |
| 9 | 拥挤度闸 | 部分供 | 高拥挤判定（任一即记）：公募持仓分位≥88% / 板块换手分位≥95% / PE·PB 分位≥80% / 国家队连续减持（[R11]）；执行 [R1]（③项结合预告·快报+财报判断） |
| 10 | 事件窗口完备度 | 部分供 | [R6]：逐窗口判实质暴露；相关窗口前 48h 冻结/暂停追加买入，缺预案不过；无暴露有依据可不适用，过窗按实际影响复核 |

**必答**：主矛盾暴露类别（AI 算力外需兑现/财报季兑现/政策重估·反内卷/供给冲击价格重估/紧缩逆风/低估值修复·高低切/成本端周期反转/内需弱拖累）；收益逻辑归属；双轴定位（[R5]：双利/一利一中/一利一损/双中/一损一中/双损；D8 激活时内需端受损须显式标注暴露程度与对冲）。

**硬失败（命中任一 → 至少冻结；治理/红线 → 否决）**：盈利弱而估值依赖远景；订单无法落实到客户/交付/回款；现金流差且融资依赖高；政策受益无法映射订单/份额/利润；capex 超前且回收不清；成本传导弱且无对冲；高拥挤题材财报季无业绩现金流验证；AI 商业化无真实付费与回款；双轴双损无解套催化；[R3] 压测不通过；

[R1] 成立且处追高价位；[R7] 脱钩证伪；油价上行 30% 情景 OCF 转负且无对冲（限油价敏感标的，[R14]）；[R6] 预案缺失。

**判定（价格侧先按 §7 去重）**：1 项硬失败→冻结；≥2 项中度风险→上调 `r_v5`/`r_chip`、下调 `cap_final`、必要时取消本轮追加计划；拥挤高+验证弱→优先冻结；双轴一利一损+验证弱→上调 `r_chip`/`r_v5`、`cap_final` 下调 ≥30%；双轴双损→冻结；全部通过→进入买入型估值判断；仅市场/相关事件临时冻结且事实可靠→继续观察估值，仍冻结/追加买入暂停或本轮取消。

## 5. 机制归类（六型 → 参数）

先归型再映射参数；当期权重与状态一律查 D4/D5。

- **稳态现金流型**（看现金流稳态/估值锚/下行保护）：标准 `d_base`，保留 P1 并在全部适用条件满足时评估追加买入；围绕经营现金稳态及资本配置，不预设低利率受益或估值低敏感；油气上游双属性标的估值锚按油价回落情景重算（[R15]，当期 85 美元必答基准候选 D3）。
- **负反馈修复型**（看利润率修复/去库/订单恢复/OCF 转正）：典型券商/非银/错杀创新药+双创深跌后有真实盈利现金流的超跌真成长；**修复启动唯一合法证据 = 正式报表 ROI 验证（收入/订单/OCF 兑现），「跌幅足够大」不构成启动信号**；**承接候选池须过"利润率 + 现金流质量"双验证**（合格线见 D5，营收增长不构成证据）；

  修复证据弱→下调 `cap_final`、取消本轮追加计划；证据强且通过[R5]及其他适用条件才可承接；执行纪律：预告≠正式报表；确认≠全赛道反转（无硬证据跟风题材不承接）；覆盖面跟踪（中报终局已判定，见 D5）；[R12]。承接开关与状态机（等待触发/重建进行中/启动确认/运行确认，含重建条件、回退条件与回退深化线）当期值见 D5。
- **周期反转型**（看成本/库存/供给/资产负债表）：典型 PPI/油价资源品；必须先过鉴别清单（下）；反内卷驱动的 PPI 改善归事件驱动重估；外生供给中断涨价归供给冲击重估（[R15]）；需求端右侧升格条件与当期适用度见 D5；D8 激活时依赖内需的候选先过 [R20]。
- **供给冲击重估型**（看供给约束/库存/价格弹性/利润传导）：[R15] 归型入口；供给证据强且利润传导顺畅可在全部适用条件满足时评估追加买入，否则提高 `r_v5`；油价回落对称情景强制入 V5；贵金属分支按 [R17]（当期基准情景与撤销/降级条件见 D3）；油气/煤炭/航运分支按 [R14] 一级独立判定；存储涨价子链只提供价格证据链、不改归型默认（D5）。
- **事件驱动重估型**（看政策/治理/资产处置/份额验证）：催化弱→下调 `cap_final`、必要时取消本轮追加计划；反内卷供给出清归此桶；央企市值管理可放宽但须财报兑现锚；规划型事件按 [R19]（当期规划清单见 D5）；输出须注明"规划型（政策链 (a)）/ 实锤型（(b) 及以上）"。
- **正反馈强化型**（看景气动量自强化，以盈利与现金流为护栏）：默认提高 `d_base`、下调 `cap_final`，兑现弱取消本轮追加计划；AI 算力链默认归此型（结构阿尔法 [R8]），须证据反证方可归他类；镜像状态、外部锚与杠杆回流当期值见 D5；D1 全面执行期按 [R18]；D2 激活时已破位长久期分支不做左侧抄底（[R13]）。

**权重含义**：权重=研究覆盖度，≠买入倾向放宽；负反馈修复[中]·当前回退深化=候选池整体冻结、存量追加买入暂停（规则层，真实执行 `null`）；硬证据持仓不因指数破线自动退出（D5）；正反馈[中]≠放弃 AI；稳态现金流[高]=研究覆盖，实际拥挤与容量按[R1]/[R22]核验，不因现金稳定放宽；供给冲击重估[高]=上游资源/油气/煤炭/航运覆盖与稳态现金流并列，≠放宽涨价验证——供给证据+利润传导核验、85 美元对称情景、[R17] 全部强制；

事件驱动重估[高]="十五五"规划直接受益方向（半导体设备/材料/存储、创新药/器械、地产新模式相关、银发经济）覆盖升高，≠规划即买入——[R19] 与 Precheck#6 实锤要求不放松，政策 beta 不豁免 [R20]。

**正反馈 vs 周期反转鉴别清单**（强制，重点 AI 算力/半导体设备/人形机器人；≥3 项指向正反馈 → 强制按正反馈处理）：① 涨价来自真实供需缺口(周期) vs capex 驱动虚需求(正反馈)；② 库存去化(周期) vs 上下游共振扩产(正反馈)；③ 分散真实付费(周期) vs 同业互锁/大厂闭环(正反馈)；

④ OCF 显著好转(周期) vs 利润表好看 OCF 背离(正反馈)[脚本已供]；⑤ 估值分位低位反转(周期) vs 高位续抬(正反馈)[脚本已供]。

## 6. Gate & Non-Price Risk

**温度**：A 股 China-MM 恐惧贪婪（脚本以 50ETF 波指+沪深300 代理）；港股 VHSI[需人工]；冷/中/热，单独只影响 `d_base`/`cap`，另判⑩合取，不替代 Precheck。列市场、指标、观察日、分档依据及代理局限，无可信分档记未知。

先记已知限制。依赖估值、终局或预期差的分支在相应分析完成后回填，再定最终 Gate。不得把暂缺项当作通过，也不能用拟给的价格倒推判据。公司硬失败、否决和不可估仍按原停止条件。

**Gate 决策树（顺序执行）**：① Precheck 硬失败→冻结/否决；② 永久性损失风险高→否决；③ 治理一票否决→否决；④ 高估值成长命中 [R2] 硬阈值或 [R3] 三项合取→冻结；⑤ Chip=FREEZE→冻结；⑥ 拥挤极高+财报验证弱→冻结；⑦ [R4] 不成立（重点核高叙事依赖者）→冻结；⑧ [R1] 成立且处追高价位→拒买入型 Price Map/临时冻结新开仓；

⑨ 按§5.2A证实现价隐含或持有必需终局不可达→冻结；⑩ 预期差负且温度热→冻结（负且温度未知按C1记unknown）；⑪ [R5]任两项成立（含双损）→冻结；⑫ [R7] 脱钩证伪→冻结；⑬ 对公司有实质暴露的窗口前 48h，或相关窗口缺预案→临时冻结新开仓、暂停追加买入；无暴露/过窗按 [R6]。

**Non-Price Risk 必查**：Chip（减持/解禁/再融资/杠杆/资金流/事件抛压/国家队方向 [R11]；北向脚本已供）；拥挤度（阈值见 §4#9、[R1]）；治理/合规/红线；成本冲击/供给链/资本开支/现金流承压；紧缩体制（[R2]，首要海外-宏观风险，与油价一级互为驱动；当期 [R18]）；AI 链裂缝（[R7][R8]）；

油价/PPI 敏感度（层级见 D3，规则 [R14]，三层暴露）；**内需暴露**（D8 激活时，[R20]）。

**联动规则**：成本传导弱/capex 激进/现金流差 至少两项已证true→重评经营/再投资假设，下调 `cap_final`、必要时冻结；超出估值处理的独立现金短缺/追索/融资尾部才入 `r_v5`，不按再次命中追加；机构集中/验证不足/估值高位 任两项→上调 `r_chip`+下调 `cap_final`，三项→原则上不给完整买入型 Price Map；高估值成长且 [R3] 冻结判据三项合取成立（含「盈利无法对冲估值压缩」）→冻结；

[R5] 主线/韧性不利、拥挤/筹码不利、官方确认国家队减持，独立计数（同笔减持不独力占两项），按C1任两项冻结。变化后重算，已证不足两项才解除本项，复核其他限制；有实质暴露窗口前 48h→[R6]；回调处置→[R10]，追高否决标的反弹触发 [R1] 检查而非加仓。

## 7. Valuation Engine

估值方法：稳定盈利 PE/PFCF；经营现金流DCF/股权现金流FCFE；金融重资产 PB-ROE/RIM；周期 EV/EBITDA（归一化）；未盈利高增 EV/Sales·GP；多元控股 NAV/SOTP。

**经济损失唯一计价（canonical §4.1B，全局优先）**

先列收入、利润率、再投资、现金/权益桥、资本化倍数已吸收影响，再选残余折扣。同一期间/范围的同一损失不因检查项、章节或不同ID再扣；多个触发合并一次本期参数裁决，不按数量叠百分点/连乘，不因多次“上沿”扩大已论证区间。所有提高/上调/取上沿均是残余复核；独立损失分别列期间、机制、金额或区间与已有模型差异。d_base只覆盖合理价值后的剩余估计误差与明确回报要求，不重复模型/其它折扣中的同一损失。无依据不填罚分，可约束时给有依据条件情景，核心事实无法约束价值按不可估；确认重扣可用correction，不需新公司新闻。价格与仓位/资格可同受一证据影响，去重不解Gate或持仓风险；“筹码至少上调3个百分点”也须证独立残余并核已吸收范围，原数值保留。

**股本—资金—用途—收益桥（canonical §4.1C）**

已完成融资同时核实际新增股数、净款、费用、已支出/承诺/受限、币种/日期/归属；不只计稀释，未完成不先加现金，旧股转让不算公司资金。先声明模型为经营EV、已扣融资成本的权益PE或含现金收益的整体权益；只调整尚未计资产/请求权。EV完成净债务/少数权益桥，净利润PE不再机械扣全净债务；单列现金排除其利息重复资本化，整体计收益须收益与倍数/资本成本匹配。

计划扩产/并购不等于耗尽/价值零，也不等于可全分红。逐项目核本期预测销量利润所需增量投入、已入估值/现金流金额、剩余款与权利限制；闭合项目价值与支出后只计一次未含剩余资产，不同时计项目与已耗现金，也不两者都排除。未知用途/回报不等于100%损失，条件情景须有金额依据，核心不可约束则阻断相应估值；坏投资/治理流失/受限/税折价分别举证范围，“保守”不豁免。基金/受托/少数权益资产负债成对：排NAV却扣第三方负债须核资产是否已在现金内、母公司追索及净归属，资产不透明不自动资产零负债全额。储备区分经营必要/预计消耗/压力备付；同支出已扣不得再折扣，但经营必要现金未加回不证明所有尾部已覆盖；新增尾部与储备用途/期间/受损范围逐项核对。

**股东分配与估值一致性（共享§4.1A）**

对实际涉及的现金分配/回购/留存核权益、时点、币种、税与股本；完整权益模型不叠股息现值，特别分配减对应资产，利润不同时派出与留存，回购不产生虚拟到账。期末价值、必要投资/融资与现金桥闭合；仅留存改同日派息且其他条件相同的合计价值应相等。未知分配不默认0，税后与税前模型保持匹配。已反映的价值/风险只计一次，P1与R22按原公式。非红利不强制红利台账、逐年普通分红/减派压力、股息利差或DDM比较；所选模型实际依赖的分配输入仍取证，DDM专项自选引用红利HD4A的模型边界。缺口先按共享§4.1D复核，不影响独立可支持的估值，原控制不自动解除。

**估值依据与现金流（canonical §4.1D）**：V50 base是证据约束的中性经营路径，low/high为假设情景，不冒称统计分位；收入、利润率、投资、融资、股本与兑现期联动，多重悲观参数共同进入基准须联合依据，否则归压力，V5用途独立。未知补证/有依据区间，不逐参数悲观化再叠罚。

多业务/投入期非金融公司优先分部DCF，合并总部/抵消/共同投资；缺关键输入说明替代/条件估值，不编数；金融、周期、有限资源/寿命保留适用方法。PE/PFCF/EV倍数说明分子分母、TTM/预测/正常化期间、SBC/一次性调整、增长持续期、资本回报、再投资/分配、资本成本与可比口径，无统一15/18倍，NOPAT资本化不叫归母PE。主辅模型解释分歧、选唯一基准，不挑最高/最低或无依据平均。

`FCFF_t=EBIT_t×(1-tax_t)+DA_t-capex_t-ΔNWC_t`配WACC，FCFE配权益成本；逐年列时点/币种/来源及假设，年末简化不适用改具体时点。预测期按兑现周期；短期高投入/亏损不永久化，增长必须配投资。稳态论证优势衰减、利润率/ROIC，`reinvestment=g/ROIC`，`FCFF_(N+1)=NOPAT_(N+1)×(1-g/ROIC)`，`TV_N=FCFF_(N+1)/(WACC-g)`，WACC>g且经营/再投资闭合；有限寿命或无稳态不永续。自动计算仅覆盖正终局利润、`0≤g<ROIC`的持续经营FCFF，其余披露专项计算与未覆盖范围。分列显式期/终值现值，对资本成本/g/ROIC/利润率/预测期作有依据敏感性；不以WACC≈g凑价，名义现金流/增长/资本成本同币种，不因上市市场机械套成本。

本次FCFF计算边界补充：残差业务可显式设终值利润率=0且g=0，表示终值价值为0，仍完整计入显式期成本及投入；不能为通过审计编造正利润。非零增长的亏损/零利润终局仍不适用该永续式；反向求解仍要求正终局利润率的可识别条件解。

**输入依据与联动（canonical §4.1D，2026-11-15）**：长期利润=当前同口径利润＋竞争/补贴恢复＋费用/后续增长/总部抵消；区分单季年化、管理层目标、研究假设，不用目标利润倒挤费用或将一次修复永续化。毛利/费用独立论证，PE以同口径现金转换、增长期限、必要投入交叉核验。收入变则ΔNWC联动；CapEx按资产类别、产能/利用率、投用/寿命桥接DA，维护/增长/承诺分列；必要投入非预算上限，单批资产敏感性不外推整个路径。固定产出改采购成本不白得经营收益，税盾需同实体可用依据。

`NOPAT=EBIT-cash_tax`、`FCFF=NOPAT+DA-capex-ΔNWC`；原EBIT×(1-tax)只在有效现金税率能表示实际现金税时等价。经营分部/税务主体分别核应税利润、可用亏损/抵扣及支付时点，合并亏损不代表无税或退款。终值`IC_N`为显式期末稳态生产性资本，`reinvestment_(N+1)=IC_N×g`、`ROIC_(N+1)=NOPAT_(N+1)/IC_N`；纯税务敏感性固定产出及IC，若投入也变单列原因/交互。IC不等于可分配现金、不重复资本加回/扣减。新计算器用现金税/IC，正持续终值FCFF或既有零利润/零增长残差；退款、无稳态/不能表达时点用专项模型。统一年末偏移只用于同长度年流量，披露每期距估值日年分数，改变期间不是纠错。

资金余额≠法律所有权≠普通股经济归属≠可分配能力；未行权期权仍有请求权，SBC费用不代表已结清。期权/LP/NCI/受限/预提税须与已入模资产或收益配对；保证金/客户负债匹配资产，留存利润不直接作跨境税基。利润/投入/税/资本/残余折扣五项保留截止内来源、resolved/bounded/unresolved/not_applicable、影响范围与缺口。未来参数允许有依据研究假设，无须未来结果已证实；未披露精确值、明细不全、有风险不单独构成核心未决。事实/假设分列，公司历史/披露计划/资产寿命/可比口径等可作合理代理，说明差异、区间及联动。足以支持中性路径与情景区间即bounded，可采纳V50/观察P1；反证或越界时更新估值/资格，不重扣同一风险、不掩盖核心缺口。

**留空前复核（canonical §4.1D，2026-11-16）**：说明缺口→普通股价值/P1的路径，尝试合理边界、保守代理或替代模型，列方法、边界依据/失败原因、价值影响、裁决。优先量化敏感性，无法量化说明方向/重要性/不能设界原因，不强造数字；按能否改变价值区间或资格判断重要性，无统一金额/比例门槛。相关输入合组，有价无需额外留空论证。复核后仍实质不可约束才unresolved；影响V50则正式V50/P1=null，仅影响P1则保留V50、P1=null。任一留空在正式报告展示原因、已试路径、可用条件结果及固定假设/失效边界、下一有效证据，无条件结果亦解释；诊断不冒充采纳。已确认硬否决且无估值未决者，无P1只须否决及重研条件，不虚构缺口。

**用途分判**：未触发现有硬否决，风险/普通缺口优先观察补证；可计价风险在现金流/资本桥/独立折扣计一次，情景说明安全垫。暂时资格限制按scope保留，已触发freeze仍frozen并可留观察价；rejected引用已触发现有硬否决，unavailable说明复核后核心不可约束。降价不自动解除治理失效/偿付问题/必要资格缺证，不承诺安全价格。entry/add/holding、原AND/OR/例外/解除证据不变。

**已给价中性校准（canonical §4.1D，2026-11-17）**：凡采纳V50均复核投入/现金回收/终值/资本成本/普通股归属，列截止内依据、反证、可支持替代及取舍；base不是两端均值，不为提高报价或贴另一模型。可设界但不精确仍有界估值/敏感性/观察，本复核不新增机械留空或资格否决。投入密集模型逐年列期初生产性资产＋CapEx−折旧＋处置/减值/并购/汇率等变化＝期末资产，接营运资本/其他生产性资本与终值IC；现金购建/资产增加、集团/归母差异单列，不以不明调节凑平，代理披露依据及未覆盖范围。长期CapEx高于/低于DA均核产能、利用率、寿命、增长和稳态效率，不把峰值投入或效率改善永久化；终值年份据业务稳态，粗筛年限非DCF强制期。逐风险核现金流/资本桥/资本成本/P1的位置；同币种资金成本、系统性风险及权重有依据或有界代理，提高折现率说明未补偿部分，不重扣普通经营损失，也不把预期损失和系统性风险补偿自动等同；共同宏观影响须分传导及残余。多项不利或有利假设入base都给联合依据及可比替代，无依据则分项敏感性，不伪造联合概率。复评复算旧模型后列顺序、单项/组合/交互，不可量化说明原因和方向，不编数；经济中性由人工复核。

未知折扣null不当0，同事实/期间/范围/损失机制用同经济键，跨ID不重扣，也不因无显式溢价清零。固定日期/包/时点/假设先等价迁移，再列纠错、假设/模型变化与交互，旧价不作校准目标。仅新冻结controls-v10/audit-v7适用，接续留空复核，已采纳V50的中性校准亦报告可见；机器核结构/声明/算术，不证明来源/中性/尝试充分；旧合同/报告不追补。

EV经§7资本桥转普通股权益；现金收益/资产本金、项目与已用资金不双计，已入capex/ΔNWC/亏损的同笔资金不再扣预留，区分期初应付、必要经营资本与独立尾部。SBC经济成本/现有期权/未来稀释不漏不重，亏损税盾有可用依据，不自动现金退款。资本缺口不以低倍数/任意折扣掩盖。

独立估值后用截止日前同币种未复权行情（日/来源）解释市价差异，缺值unknown。市价在全部情景外专项核增长/利润率/投资/资本成本/资产桥/时间及反证，不为贴价扩大区间、反推基准或触发买卖。按§8反解；经营财报误差/同输入稳定性与触价收益回撤/机会成本分别检验，不以触价率证明准确。同包对照先固定经营倍数纠规则/资本桥，再固定修复规则比较模型与新增假设，交互及顺序依赖明示，自由输出差非规则因果效应。

**V50**：收入/利润率/估值锚假设（脚本已供当前 PE/PB/PS 分位与净利率作锚）。收益验证链五条：盈利兑现链（订单/出货/利用率/毛利率/净利率/回款/OCF——负反馈修复经此链验证）；供给重估链（供给收缩/去库/提价/传导/现金流——限真实供给冲击，周期反转与供给冲击重估经此链或盈利兑现链；存储涨价子链可经此链验证价格证据）；

政策重估链（(a) 落地→(b) 份额传导→(c) 资本回报，反内卷为子链；规划型止于 (a) 者按 [R19]）；海外 AI capex 传导链（capex→国内订单/出货→盈利，须与估值压缩压测配对）；海外货币/通胀紧缩传导链=**一级约束/压缩通道，不作加分项**，此处必须运行 [R3]。

**高强度结论限制**：多链弱→不得买入/强推；仅一链成立→指出最脆弱环节；盈利弱于叙事→不得合理化高估值；AI 无客户-订单-回款-现金流闭环→不得激进估值锚；仅政策链无盈利锚→只给观察价位；[R3] 不通过→按无降息情景重估；AI 联动通过但 2027 估值不合理或命中 [R1]→不给激进估值锚；紧缩体制下仅远期空间无近端业绩→只给跟踪价位。

**V5（生存情形）压力项**：降息预期归零/转加息→估值压缩（首要；全面执行中，压力情景 = 无降息、年内可能再加一次（9 月 SEP 年底中值 4.10%，非未来决议））；长端利率再创新高（30 年期 CMT 10/9 为 5.60%、10 年期同口径连续五日 >5%）→长久期压缩；高利率更久（2027 年中枢 4.0%、中性利率上修 25bp）；强美元 + 加息落地（当期美元/黄金连续数据 `null`）→贵金属分支的基准情景而非压测项（[R17]，对称面：黄金抗跌）；

美国 CPI 黏性（最近已核 8 月 3.4%，9 月待 10/14；PCE 按正式公布期核验，本次当期原文未核）；油价（[R14] 一级：敏感成本端与购进价格暴露的中下游 100→130 美元强制、受益标的回落至 85 下方对称核验——当期必答基准候选）；**内需弱延续（社零 0.4%/贷款 600 亿）→收入端依赖内需标的的收入不及假设（限 [R20] 适用对象）**；

AI capex 转弱/订单递延；capex 回收期延长；回款弱于利润表；财报后下修+拥挤出清；国家队再平衡（[R11]）。核心=最坏情形能否存活、会否因现金流/融资/供给/估值压缩被迫出局。

**不对称性 → cap 系数**：低 1.0；中 0.7–0.9；高 0.5–0.7（禁重仓）。

## 8. Terminal & Expectation

固定速算参数（非DCF资本成本）：A 股 r=8%, g=2%, N=7, K≈0.10；港股 r=10%, g=2%, N=7, K≈0.16。

四步（脚本已供初值）：隐含终局利润=市值×K；隐含终局收入=÷稳态净利率[需人工]；隐含市占率=÷TAM[需人工]；隐含倍数=K×PE_TTM。可达性：不可能/困难/可能/容易；预期差：正/中性/负。 分列现价要求与原持有必需的经营条件、期限及反证。仅前者证实不可达冻结新增、复评持仓，不自动退出。后者证实不可达触发终局熔断。解除逐项核据。

**反向校验（canonical §5.2A）**：K仅粗筛，未完整含期间现金流/再投资/权益桥，不能单独证明不可达、作为唯一V50依据或触发终局冻结。正向独立预测后，同资本桥把市场权益还原EV，同模型每次反求一个变量，其余经营/投资/成本/期限固定；列有依据区间、解/无解、回代残差及来源，跨合理组合敏感性，不放开多个变量贴现价。自动反解仅指定分部终值利润率，显式期冻结，不冒充全面市场预期或逐年改善。条件解映射同范围TAM/份额/销量/产能/客户/投入回报，公司市值不全归单一新业务。区间无解仅否定该组固定条件；非DCF用同一适用模型反求条件，缺证unknown/条件情景，不制造唯一业务天花板。终局不可达须详细模型与业务证据共证；原Gate及按scope合取解除保留，不以换模型/有价格解冻。旧冻结按原方法恢复，不改历史。

**天花板监控**：政策真实性、盈利兑现、TAM、份额上限、稳态净利率、资本结构/capex、治理、订单质量、付费真实性、回款周期、OCF/净利匹配、拥挤计价、紧缩体制+压测（首要 [R2][R3][R18]）、追高三重（[R1]）、AI capex+订单（[R7][R8]）、国家队（[R11]）、油价/PPI（[R14] 一级三层暴露，层级 D3）、内需暴露（[R20]：收入端依赖内需比例与对冲）、规划型政策重估第二环映射进度（[R19]：招标/大基金/财政资金/集采规则）。

**触发动作**：政策链断裂→下修一级；盈利弱于假设→重算 V50；资本结构恶化/capex 失控→上调 `r_v5`、重评冻结；订单转化弱/回款拉长→上调 `r_v5`+`r_terminal`；财报弱+拥挤高→下调 `cap_final`、必要时冻结；降息预期归零/转加息且估值依赖降息→下修一级+无降息情景重算 V50/V5（首要）；

[R1] 成立→撤买入型 Price Map，可估仅供跟踪，冻结保留`frozen`；[R7]→下修一级+重算盈利链；油价上行+敏感成本端→上调 `r_v5` 重算 V5（[R14]）；剪刀差扩大+本公司无法转嫁→普通成本进利润率，独立残余尾部才调 `r_v5`（§7去重）（[R14]③）；内需暴露高+无政策/外需/提价对冲证据→从严收入增速假设重算 V50、`cap_final` 下调（[R20]）；

规划型政策重估标的 4-8 周内无第二环证据→撤销买入型候选资格、转观察价位（[R19]）；国家队板块连续减持(确认)→上调 `r_chip`、`cap_final` 下调 ≥20%；政策曝光证伪→下修一级；单周/单日回调而 capex/订单未转弱→不触发（[R10]）。

## 9. Price Map

**两个核心价格**：`P1 = V50 × (1-d_base) × ∏(1-r_k)`；T1 是唯一价格型减仓/卖出评估起点。P1 允许明确单价或真实区间，不补下沿；触价不等于执行。退休 P2/T2 报价及步长，不以别名重建第二买卖价/研究止损价；V50/V5、敏感性仍为估值与风险依据。

**R22 价格映射与去重（canonical §6.6）**：所有 A/H 个股及非成分股必答，报告留底，不新增轻量 JSON 字段。执行顺序为经营模型→未吸收的风险→机会成本；不覆盖 Gate/加仓/持仓条件，T1 不承诺期限或卖价。

- **输入**：截至估值日的指数/ETF 名称代码、成分生效日、持仓披露日/来源，区分实际持仓、指数身份和拟调入/出；可得时给跟踪规模、个股权重、被动持仓/自由流通股比例、申赎/个股成交额及统计覆盖，联接/底层ETF穿透去重。ETF数量、二级成交额、价格推动的净值增长不是净申购，搜索未找到不判非成分，缺项 unknown。流动性记录起止日/交易日/币种、日均/中位成交额、价差、可得盘口/冲击成本，结合计划规模判断正常/压力退出能力；账户、参与率或压力数据缺则条件判断，不造参数，一次放量不证明持续改善。
- **基准与归因**：比较前按主营/市场币种/风险风格选主行业基准，必要时宽基/同业辅助，说明权重集中和个股自身权重，行业加权指数不等于同行简单平均；预先确定与持有逻辑匹配的短/长窗口及复评起点，复评沿用，业务改变换基准须保留原因和旧比较，不能跑输后换。统一有效交易日、含分红总收益、复权/汇率/税费；可投资ETF计费用/跟踪差异/交易成本，净收益已扣费用不重扣。价格指数/短历史只能作有局限参考，不声称持续alpha已验证。区分盈利现金流、估值、行业风格风险、资金贡献，未分辨记未知；未经风险调整仅称相对收益。历史跑赢/跑输只触发归因，未来比较用同期限同情景预测，不外推涨幅。
- **映射**：仅身份/拟纳入/历史跑赢跑输→P1/T1不动，不奖罚成分身份、不自动买卖。实际交易条件持续改善→先复核容量/执行，只有原独立风险减轻才减少原属折扣，最多解除该项，不设负折扣；原无折扣不新加奖励。拥挤/赎回调仓抛压/退出成本恶化有证据→论证未进模型的原属折扣（交易筹码通常 `r_chip`）或容量限制，无统一幅度；上述交易变化均不机械改T1，风险可按已有规则提前复评。经营/竞争优势/持续融资成本实质改变假设→重算收入/利润率/估值锚及V50/V5，再重算P1并按共享§6.4复核持仓回报与T1；旧模型已包含改善不再上修。仅倍数上涨/资金推动/较高行业风险→不抬合理价值追认涨幅，V50未变则T1不变，必要时按原规则复评。
- **机会成本**：必答相对可投资行业ETF的预期优势或缺证；无合适ETF说明原因，行业/同行仍作经营和历史比较，不造替代。只有个股分配/期末价值、ETF预期回报、绝对底线、额外选股要求及风险可比性均可论证才量化。`H>0`年；同口径年化小数 `h=max(h_abs,E[R_ETF]+a)`，`h_abs>0`、`a≥0`逐次论证来源/区间/敏感性，无默认数值；a是主动要求非集中风险保证补偿，不改§8固定Terminal参数。按独立预测的各期分配 `D_t` 与期末每股 `V_H` 算净回报/IRR，与§7共用经营/分配假设，期限不同须桥接，V_H为截至H已计分配后的剩余价值，不把已折现V50/T1当未来卖价；增长、分红、期末净现金/留存及股本桥一致，利润不既分掉又留存。成本/税费/汇率/再投资与ETF一致，风险不同须调整或标不能量化，不用任意a掩盖。
  内部每股买入报价上限U与P1同币种/股，按净现金流达到h求解；买入费用另计初始现金流，含费总支出不当报价，成本只记一次。忽略成本且分配折至H年末为D_H时，`U=(V_H+D_H)/(1+h)^H`。原P1暂记B，最终 `P1=min(B,U)`，等号满足回报但不解除Gate；ETF回报低/为负或U>B不放宽B；无有限正可行价格则无可支持的新买入报价，不报负价。U/B只是核算变量，不新增交易价档。
  保持原P1公式：B及此处d_base是本期基础估值/风险约束下、未计R22残余的结果；复评单列上期仅归R22的残余，按本期证据重算，不把上期收紧当基础折扣累计。原归属不明/缺新依据不得擅自归零，减少残余须说明原假设被何种新证据替代，不解除其它风险。`A=V50×∏(1-r_k)>0`，仅U<B时把尚未满足的机会成本归入 `d_base_final=max(d_base,1-U/A)`，留原值/理由/敏感性，不以负值或≥1折扣造价，正值桥不适用时停止该桥并说明。不增 `r_etf/r_alpha`，不把已满足要求连乘第二项折扣；只交付唯一P1/T1，原有真实区间才逐情景核。现审计仅一套最终折扣，各情景min(B,U)无法准确共用时只报明确基准P1，其余留敏感性，不反推V50、改其它风险或补造区间过审计。
  缺输入→“机会成本未量化”，继续原框架可支持估值，不填0/编收益/称alpha通过；买入论证依赖未证优势时按范围保留资格限制/观察价。已核交易/风险限制依自身证据解除，身份变化/相对收益转正不自动解除；补齐后重算。纯现价/回报门槛不足为§6.1的runtime价格条件，不造永久冻结，模型/风险改变才重研。优势消失的持仓独立复评、核税费/换仓成本/组合作用，不机械降T1或因短期跑输退出。
- **去重审计**：逐项“旧假设/参数→新证据→唯一计价位置→已吸收/残余→P1/T1/容量影响→解除/复评依据”。同一影响只进收入/利润率/倍数资本成本或一个既有折扣，改名/拆ID重复奖罚仍违规；独立经营损失与交易冲击分别举证。价格与容量可同时受影响，但价格内不重扣；改善已进V50不再减折扣奖励，历史alpha不作倍数。机会成本取更严条件而非U/B再乘P1，a与已有折扣覆盖部分明确消重。保持五项折扣/风险独占审计，同证据先沿用同端基线，缺口不转固定罚分，示例比例不成为规则。

**控制生命周期（canonical §6.1）**：persistent 仅为已触发持续研究限制或对应资格的必要缺证，按 scope 接续，缺证不自动解除；纯现价/P1/T1/最低收益交现有 runtime 规则，buy_candidate 是研究资格，未到价仍可 HOLD；未触发信号/路标为 observation，不进未解集合。完整合同内 holding-only 复评未知不扩大 entry/add；整个合同缺失、确认失效/退出、对应买入缺证仍阻断新增。同 ID 不同来源主张全部保留，不同 ID 不自动消重；旧价格阻断经原证据明确纠正才解除。TEMP 无等价运行时接替仍保留；R6=实质暴露且（前48小时或相关窗口缺预案），过窗须按实际结果逐股复评；D5/R21 阶段、原独立重建路径及合取/替代逻辑不变。解除须覆盖全部独立主张，未覆盖继续受限；日期过去/价格回落/来源缺席不解除持续限制。

**用途与范围**：新建仓、追加买入、存量处置分别判定。全局冻结/否决/不可估限制全部新增暴露；仅加仓受限不冻结首笔。跟踪/观察价不赋予任何新增资格；只有买入型候选可继续评估 entry/add。冻结但事实可靠者继续观察 P1/可论证 T1；真实硬失败/红线/核心事实不足不产新 P1，持仓风险与退出通道仍保留。历史空值不补造。

**仓位**：`cap_final = min(单票硬上限, 温度仓位上限) × cap系数`。以其约束后的计划目标仓位为分母，首笔 60%、预留 40%，不再绑定两档价；预留须独立加仓复核并扣已用预算，重复触及 P1 不重置 60%。取消/暂停不把预留转给首笔；账户未知只给公式/缺项。高不对称/Chip=Penalty/可达性=困难→P1 从严或取消本轮追加计划；P1 调整回既有估值/折扣论证，不另加固定折价，60/40 不变。

**加仓约束**：取消本轮追加计划→本轮不安排追加，保留原因和重新研究条件，不等于永久禁持或卖出；暂停追加→保留窗口、适用对象、全部解除及逐股复评，不因时间/跌价/单项解除恢复；加仓判断从严→按相关风险证据逐股裁决，折扣/cap 继续适用，关键加仓证据不明不追加，仅同时命中 entry 约束时限制首笔，不自动全局冻结或新增比例。“必要时”须论证，“可评估”仍需全部适用条件和账户/组合预算。稳定 ID 接续，缺席/遗漏/unknown 不解除。

**强制映射**：“跟踪/观察价位”表示可估参考；已命中冻结/否决 Gate 仍保留对应 mode，不隐藏限制。Precheck=警惕→`d_base` 上沿、`cap_final` 下调 20%–30%、必要时取消本轮追加计划；D1 全面执行激活时→高估值成长 `d_base` 取上沿、`cap_final` 下调一档系统性执行（[R18]，下一出口见 D1）；[R17] 生效时→贵金属标的 `r_v5` 上调一档、加仓判断从严（撤销/降级条件见 D3）； 同一风险的多项仓位上限均从 §6.2 同一调整前预算计算，取最严上限，不逐次连乘。已进温度或系数的同一影响不再扣。下调一档须列原档、目标、依据，缺档不自造统一比例。不同风险并存须满足各上限，联合从严另举证。

[R14] 敏感成本端/中下游 V5 情景不过→提高 `r_v5`、取消本轮追加计划，受益标的 85 美元情景不过→加仓判断从严；D5 负反馈修复若为回退深化→新承接候选（含低位价值轮动）整体冻结、存量追加买入暂停（规则层，真实执行 `null`）；[R21] 三项合取退出在10/11快照未满足，即便退出仍须 D5 原重建三条件全部成立方恢复“启动确认”复核；存量硬证据持仓防守，卖出须业绩/订单证伪；D8 激活时内需暴露标的→收入端依赖内需且无对冲证据者按从严收入假设重算 V50、`cap_final` 下调（[R20]，规划受益不豁免）；

规划型政策重估标的→政策链只到 (a) 者只给观察价位，第二环证据出现后方进入买入型候选、仍须过盈利锚点（[R19]）；正反馈型→提高 `d_base`、下调 `cap_final`；政策链弱+盈利链弱→只给跟踪价位；叙事依赖高→先核实际资本化远期收益；未资本化远景/低增长或倍数已吸收部分不再扣终局，现有利润持续期或独立剩余终局损失给边界后才选 `r_terminal`；另一独立生存/融资尾部才同时用 `r_v5`，不凭标签双扣，PE含持续性、无AI溢价不证明无终局风险；成本弱+capex 激进+现金流差→不得机械重仓；

高估值+兑现弱+拥挤高→上调 `r_chip`/`r_terminal`、显著下调 `cap_final`；AI 纯概念→只给跟踪价位；供给冲击重估证据不足→提高 `r_v5`、加仓判断从严；双损→冻结，可估才给观察价；双轴一利一损+国家队减持(确认)→`r_chip` 上调 ≥3 个百分点、`cap_final` 下调 30%； 价格和仓位映射不覆盖 R5 冻结，价格先按 §4.1B 去重。

鉴别清单判正反馈→强制正反馈参数，不得用「便宜」放宽；[R3] 不通过→只给跟踪/观察价位；[R1] 成立→只给跟踪价位；AI 2027 估值不合理→上调 `r_terminal`、`cap_final` 下调、加仓判断从严（[R8]）；AI 脱钩未验证→只给跟踪价位（[R7]）；有实质暴露窗口前 48h→临时冻结新开仓、追加买入暂停；过窗按实际影响复核、不自动解冻也不等下周（[R6]）；

仅政策链无盈利锚→只给观察价位。

**T1 价格条件**按[共享 §6.4](stock_research_common.md#64-t1-持仓复评起点)。以主模型的持有期、同币种回报依据、期间分配和分配后期末价值，比较较低价位和上沿的隐含经营要求、兑现证据与补证条件。关键有利假设更早成为必要条件时取有据的较早金额，上沿有独立理由时可引用，缺上沿或情景重合时以有据敏感性检验。无可论证起点则明确缺价；无统一回报率或折数。只报一个 T1，股价≥T1 启动评估。明显高于 V50→按高估程度评估减仓/退出，不再报另一卖出金额，不据高估认定经营证伪。

**独立复评/减仓条件（不等待 T1）**：可达性可能→困难；预期差正→中性；政策/盈利兑现弱化；订单/回款/现金流弱化；拥挤升而基本面未同步；双轴由双中/一利一中恶化为一利一损；国家队首次明显减持(确认)；美联储/沃什边际转鹰、降息预期下修（高估值成长）；PE/PB 分位接近 80%（脚本可判）；AI capex 边际转弱（订单未弱先观察/复评）。单周/单日回调本身不构成减仓/退出（[R10]）。

**逻辑失效/风险处置（不依赖 P1/T1；canonical §6.4）**：① 原持有逻辑必需的经营条件证实不可达，或财报确认核心盈利假设/核心盈利与现金流被证伪→逻辑失效、冻结新增并形成退出要求；边际弱化未确认不升级。② OCF 显著弱于利润表→核真实性、复评/减仓；确认核心现金流证伪再退出。③ [R7] capex与订单同步转弱→冻结、重算盈利链及持仓复评；大幅下修且高度依赖、脱钩证伪→下列熔断退出。④ 预期差负且温度热、[R4]不成立、双损→按Gate冻结新增并复评/减仓，不自动清仓。⑤ 关键Precheck恶化、高拥挤踩踏→按硬失败/中度风险/拥挤熔断分判，复评/减仓，确认相应硬失败/红线才升级。⑥ 降息归零/转加息且估值依赖降息（压缩证实）、[R1]三项成立且仍在追高价→[R2][R3]各自合取，对冲例外仅限[R3]，保留[R1]三项，按原规则重评/冻结并评估持仓，不机械退出盈利未证伪者。⑦ 油价冲高至V5情景（敏感标的）→[R14]同口径/暴露下强制复评及适用折扣/cap/加仓约束，不单凭油价清仓。⑧ 在册窗口弱情景实现且直接暴露→[R6]预案和实际影响，证伪才进入相应退出条件。

**完整条件表与控制**：全部适用加仓/逻辑失效/复评减仓/退出条件逐项列稳定ID、事实/适用性、当前状态、作用对象、动作、解除或重新研究依据，不受当前重点监控0–7项（旧快照依原契约）上限限制。未触发不是当前阻断；unknown不当作证伪/解除。确认失效/退出阻断entry+add；仅持仓复评不自动冻结新增。退出是研究要求，不是成交；报价失败不隐藏已验收的风险收紧，交付/发布隔离按技能契约。

**复评触发**：天花板变量变化、隐含假设跳变、Chip 恶化、政策真实性下降、盈利/订单转弱、回款拉长、成本冲击超预期、capex/现金流恶化、拥挤升温、供给重估逻辑逆转、AI capex 转弱、国家队连续减持(确认)、政策证伪、双轴恶化一档、降息预期跳变、美联储/沃什转鹰、美国 CPI>4% 且黏性、估值分位破追高阈值、近端业绩缺失确认；**同一布伦特主力合约结算**突破 V5 情景或连续 5 日 <95（上游资源按 85 情景强制复评；当前主力序列 `null`，D3）；30 年美债再创新高（10/9 CMT 5.60%）或十年期同口径连续 5 个交易日 >5%（本期水位满足，真实逐股复评 `null`）；10/14 美国 CPI 前置观察、10/27—28 FOMC 强制复评（10 月无 SEP；官方声明/发布会亦可证实路径回撤，不加单项不放宽、不锁到 12 月，D1）；黄金收复 4500、跌破 4200，或连续两周收于 4300 上方且美元 100 上方时复评（当期数据 `null`，D3）；D5 原浅回退、深化任一命中、三项重建，以及 [R21] 新增对称退出条件到期时复评；[R19] 政策第二环出现或 4–8 周窗口到期；[R20] 内需解除两项合取达成。所有规则层复评不代表真实账户动作。

**熔断**：红线→否决；Chip=FREEZE→冻结；原持有逻辑必需的经营条件证实不可达→逻辑失效、持仓退出要求；核心盈利与现金流证伪→冻结新增、逻辑失效及持仓退出要求；高拥挤业绩证伪+集中减持/资金流恶化→冻结；capex 大幅下修且高依赖、[R7] 脱钩证伪→冻结新增及持仓退出要求；季报核心证伪→冻结新增及持仓退出要求；美联储意外鹰派/降息归零/沃什转鹰冲击风格→高估值成长按[R2][R3][R4]分判重评/冻结；双轴骤降双损→强制冻结；估值依赖降息且流动性证伪→重评/冻结（[R2][R3]）；[R1] 成立且发生压缩式重定价→冻结。

## 10. 输出格式（个股调研结果）

0. 数据自检结论（时效/缺失转人工/存疑标记）
1. DCS：评级；动作；组合倾向（增配/降配/观察）；Gate；价值可估性与买入资格分别判定（冻结观察价无执行含义）；Precheck；机制类型/当前权重（查 D4；负反馈修复须按截止日重判是否仍处“回退深化”、[R21] 解除三项合取是否满足及真实账户执行证据状态（本期缺证填 `null`，后续取得可核证据如实填写），供给冲击重估须注明贵金属/油气分支，事件驱动重估须注明"规划型/实锤型"，内需暴露程度须标注）；收益验证主线；叙事依赖度；[R4] 成立性；温度；cap_final；P1/T1；新建仓/加仓/持仓处置研究判断及依据；三条核心理由；双轴定位（[R5]）；[R2][R3][R18] 结果；[R1] 三项命中情况；AI 联动验证（仅 AI 标的）；[R6] 各窗口实质暴露与预案（无暴露注明依据后不适用，当期重点查 D6，含油价一级三层暴露 [R14]）
2. Precheck Gate 表（项目/来源/结论/证据/是否约束）
3. 机制归类（类型/权重/理由/对 d_base·cap_final·加仓约束影响/鉴别清单结果/[R8] 判定）
4. Gate & Non-Price Risk（温度影响 + 模块/结论/风险等级/Price Map 影响表；[R22] ETF/指数身份日期来源、实际流动性/被动资金覆盖、缺口及容量/风险归属）
5. Valuation（方法/V50/V5 假设；§7经济损失归属与股本—资金—用途—收益桥及条件情景；§7资本配置与所用模型实际涉及的股东分配/留存及期末价值桥、去重与敏感性；不对称性与 `r_v5`；验证链选择；[R3] 压测明细；[R22] 基准/固定窗口/含分红同口径相对表现及盈利/估值/风险/资金归因与未知部分）
6. Terminal（四步值/现价要求和原持有必需经营条件的可达性、期限、证据、反证及处置/预期差/监控表：变量-假设-信号-动作）
7. Price Map（`d_base`/`r_chip`/`r_v5`/`r_gov`/`r_terminal`；P1/T1；[R22] 机会成本量化/未量化/无替代及依据，H/h_abs/ETF回报/a/分配与期末价值/成本风险口径、原P1→最终P1桥、逐项唯一归属及T1变/不变理由；完整条件表（ID/条件证据/状态/作用对象/动作/解除或重新研究依据）；复评/熔断条件；窗口期与 [R1][R3][R17][R18][R19][R20] 临时规则）
8. 最终结论（是否跟踪/买入；最重要正面因素；最重要风险；解除冻结/升评级信号）
