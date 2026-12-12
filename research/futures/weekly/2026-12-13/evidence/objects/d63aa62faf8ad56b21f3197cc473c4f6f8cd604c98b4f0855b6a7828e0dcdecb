# 期货执行审计 · 2026-12-06

实际采纳 v3.0。12/04 的五品种主力筛选均未触发，新增研究计划 0。另保留 RB2701 原月筛选。五项旧登记、六个当前单合约筛选、四条有序价差研究共 15 行；这些行包括重复检查，独立可执行机会总数未知。

|审计范围|原门或当前结果|本周处置|
|---|---|---|
|10/09 MA、10/15 M、10/23 RB、11/13 SR|原入场失效或已过期，真实持仓未知|MA 历史条件止损及时间上限已过；M 越带取消；RB 空头两条时间上限均过；SR 报价失去原突破。逐案列出原时钟、反证及持仓条件。|
|11/27 RB2701 多|原 G4 压力 2.51 倍超 2.0；本期 G3 到期|原参考价 3083、止损 3020、区间 3076–3092。11/30、12/01 有日线价格重叠。登记后报价时间、排队与真实成交未知；12/01 截止后没有入场时段。若有独立实仓，更早真实退出与 12/17 上限取严。|
|M/CF 周内突破|12/01、02 各有向上突破，原截止 12/03、04|事后价格核验列入日表。两品种原突破周末均已失效，未在本审计回填任何登记或成交。|
|MA/RB/SR 月差|缺信号前经济锚，G2 未知|近远腿结算、日期与身份已核；RB03–05 加做换月复核。MA05–09 准备对另列53/61。|
|账户及容量|G5、G6 未核|全部 final_lots、实际风险、成交和收益为 null。只有有效的实时账户和当前公开输入能支持进一步计算。|

郑商所末日与 20 日边界已在 G1 重评；历史数值与原稿留存，账户资料、临时场次和真实退出价格的缺口另列。公开事件与品种反证见[本期研究](2026-12-06-market-research.md)。检测命令为 `python3 scripts/validate_futures_audit.py --input <本报告>`，实际退出结果见本期交接附带的校验记录。

```json
{
  "audit_schema_version": 3,
  "as_of_date": "2026-12-06",
  "research_mode": "public_data",
  "assessment_scope": "current_framework",
  "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
  "execution_permission": "not_evaluated",
  "framework": {
    "path": "framework/futures_framework.md",
    "version": "v3.0",
    "revision": "64059fffaa8d3822b3346f963051d4d50e423e2c",
    "sha256_full": "954ce34d09f3d9c063a607f55a0c9ef6f9d8ec61cf5273f61665405881c39610"
  },
  "snapshot": {
    "market_trade_date": "2026-12-04",
    "market_captured_at": "2026-12-06T01:01:04.410582+08:00",
    "source_artifacts": [
      "research/futures/refresh/2026-12-06/2026-12-06-signal-refresh.json",
      "research/futures/anchors/2026-12-06/2026-12-06-anchors.json",
      "research/futures/weekly/2026-12-06/evidence/contract-mapping.json",
      "research/futures/weekly/2026-12-06/evidence/daily-screens.json",
      "research/futures/weekly/2026-12-06/evidence/ordered-pairs.json",
      "research/futures/weekly/2026-12-06/evidence/delivery-dates.json",
      "research/futures/weekly/2026-12-06/evidence/venue-checks.json",
      "research/futures/weekly/2026-12-06/evidence/venue-sources.json",
      "research/futures/weekly/2026-12-06/evidence/continuity-review.json",
      "research/futures/weekly/2026-12-06/evidence/public-readings.md",
      "research/futures/weekly/2026-12-06/evidence/public-source-records.json"
    ],
    "account": {
      "verified_at": null,
      "evidence": null,
      "equity": null,
      "open_positions": null,
      "pending_orders": null,
      "existing_risk": null,
      "reserved_order_risk": null,
      "margin_available": null,
      "configured_equity": null,
      "actual_position_status": "unknown"
    }
  },
  "coverage": {
    "completeness": "partial",
    "covered_scope": [
      "5 previous registered observations",
      "5 configured and 5 mapped products per session, 25 weekly observations per lens; 6 distinct contracts Friday",
      "3 configured V and RB03–05 rollover appraisal; MA05–09 preparation data",
      "50 contract-days public parameters"
    ],
    "missing_scope": [
      "temporary sessions, live quote and actual fills/positions/effective stops/broker conditions",
      "DCE daily official sheets and near-delivery customer category",
      "physical V intervals, costs, convergence and joint execution"
    ],
    "research_only_scope": [
      "unanchored MA/RB/SR ordered pairs"
    ],
    "total_executable_opportunities": null,
    "historical_trade_performance": "unavailable",
    "current_registered_new_plans": 0,
    "observed_historical_breakout_bars": 4
  },
  "evidence": [
    {
      "evidence_id": "SHARED",
      "metric": "原ID与冲突裁决",
      "value": "23条记录、28组纠错、1个冲突，真实账户未知",
      "unit": "见来源",
      "observation_date": "2026-12-06",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-06/evidence/continuity-review.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "OLDPATH",
      "metric": "原冻结条件路径",
      "value": "MA备选不可达，RB空备选3034–3044，原退出上限均已过",
      "unit": "见来源",
      "observation_date": "2026-11-23",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/weekly/2026-11-29/evidence/historical-path-source.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "historical"
    },
    {
      "evidence_id": "STRESS",
      "metric": "11/27 RB多头原冻结压力",
      "value": "1680 / 670 = 2.51，淘汰线2.0",
      "unit": "见来源",
      "observation_date": "2026-11-29",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/weekly/2026-11-29/evidence/rb-observation.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "historical"
    },
    {
      "evidence_id": "RBPATH",
      "metric": "RB原案入场日和后续路径",
      "value": "11/30区间3062–3088；12/01区间3058–3082；至12/04最低3058",
      "unit": "见来源",
      "observation_date": "2026-12-04",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-06/evidence/contract-mapping.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "DELIVERY",
      "metric": "郑商所逐合约截止",
      "value": "MA/SR/CF701 最后交易日01/14；20日界12/16",
      "unit": "见来源",
      "observation_date": "2026-12-04",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-06/evidence/delivery-dates.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "CAL",
      "metric": "合约资料和交易所日历",
      "value": "M/RB01 01/15，20日界12/17；RB05自身行情和主力映射独立核对",
      "unit": "见来源",
      "observation_date": "2026-12-04",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-06/evidence/contract-mapping.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "EVENT",
      "metric": "事件窗与合约公告",
      "value": "M/CF WASDE国内T=12/11；三种郑州期权到期只限期权敞口",
      "unit": "见来源",
      "observation_date": "2026-12-04",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-06/evidence/public-readings.md",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "VENUE",
      "metric": "交易所及供应商公开参数",
      "value": "45行交易所原表与5行大商所供应商记录；RB01 12/01进入4500手档",
      "unit": "见来源",
      "observation_date": "2026-12-04",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-06/evidence/venue-checks.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "ECON",
      "metric": "各品种当前产业证据",
      "value": "减榨与东北粕累库；螺纹减产、厂社库降；甲醇港库增、新糖产量增、棉花预报增",
      "unit": "见来源",
      "observation_date": "2026-12-04",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-06/evidence/public-readings.md",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "ANCHORS",
      "metric": "逐对经济锚可用性",
      "value": "没有提前冻结的经济区间，五对逐腿核验、保留价差与缺失日期",
      "unit": "见来源",
      "observation_date": "2026-12-06",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/anchors/2026-12-06/2026-12-06-anchors.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRIOR",
      "metric": "原信号已在历史审计核验",
      "value": "原ID、价格触发、真实登记与截止在11/29 r2逐案引用",
      "unit": "见来源",
      "observation_date": "2026-11-29",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-06/evidence/continuity-review.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "historical"
    },
    {
      "evidence_id": "MA-ALT-OLD",
      "metric": "inherited invalid applicability",
      "value": "10/13 original band unavailable; already withdrawn 11/15",
      "unit": "record",
      "observation_date": "2026-11-15",
      "published_at": "2026-11-22T01:06:18.091729+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-06/evidence/continuity-review.json",
      "original_source": "dated original API or read public source; local published_at is freeze time, original publication dates in cited file",
      "price_basis": "exact_contract_close_or_declared_historical_plan",
      "comparison_basis": "same contract/sample/date only",
      "role": "required_execution",
      "quality": "invalid",
      "time_scope": "historical"
    },
    {
      "evidence_id": "RB-ALT-OLD",
      "metric": "inherited invalid applicability",
      "value": "10/27 original reference3047 unreachable; already withdrawn 11/15",
      "unit": "record",
      "observation_date": "2026-11-15",
      "published_at": "2026-11-22T01:06:18.091729+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-06/evidence/continuity-review.json",
      "original_source": "dated original API or read public source; local published_at is freeze time, original publication dates in cited file",
      "price_basis": "exact_contract_close_or_declared_historical_plan",
      "comparison_basis": "same contract/sample/date only",
      "role": "required_execution",
      "quality": "invalid",
      "time_scope": "historical"
    },
    {
      "evidence_id": "RB-WINDOW-OLD",
      "metric": "inherited invalid applicability",
      "value": "remaining_window despite10/27 expiry; already withdrawn11/08",
      "unit": "record",
      "observation_date": "2026-11-15",
      "published_at": "2026-11-22T01:06:18.091729+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-06/evidence/continuity-review.json",
      "original_source": "dated original API or read public source; local published_at is freeze time, original publication dates in cited file",
      "price_basis": "exact_contract_close_or_declared_historical_plan",
      "comparison_basis": "same contract/sample/date only",
      "role": "required_execution",
      "quality": "invalid",
      "time_scope": "historical"
    },
    {
      "evidence_id": "CZ-END-ESTIMATE",
      "metric": "已撤回的月份推算",
      "value": "01/15曾与MA/SR API字段并列；禁止据相同推算延后CF01退出",
      "unit": "见来源",
      "observation_date": "2026-11-29",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-06/evidence/continuity-review.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "invalid",
      "time_scope": "historical"
    },
    {
      "evidence_id": "PRICE-CF2701",
      "metric": "CF2701收盘与严格前20日边界",
      "value": [
        15635.0,
        15250.0,
        15795.0
      ],
      "unit": "元/吨",
      "observation_date": "2026-12-04",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/refresh/2026-12-06/2026-12-06-signal-refresh.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-M2701",
      "metric": "M2701收盘与严格前20日边界",
      "value": [
        3189.0,
        3041.0,
        3254.0
      ],
      "unit": "元/吨",
      "observation_date": "2026-12-04",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/refresh/2026-12-06/2026-12-06-signal-refresh.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-MA2701",
      "metric": "MA2701收盘与严格前20日边界",
      "value": [
        3344.0,
        2955.0,
        3407.0
      ],
      "unit": "元/吨",
      "observation_date": "2026-12-04",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/refresh/2026-12-06/2026-12-06-signal-refresh.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-RB2701",
      "metric": "RB2701收盘与严格前20日边界",
      "value": [
        3075.0,
        2955.0,
        3093.0
      ],
      "unit": "元/吨",
      "observation_date": "2026-12-04",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/refresh/2026-12-06/2026-12-06-signal-refresh.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-SR2701",
      "metric": "SR2701收盘与严格前20日边界",
      "value": [
        5143.0,
        5007.0,
        5266.0
      ],
      "unit": "元/吨",
      "observation_date": "2026-12-04",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/refresh/2026-12-06/2026-12-06-signal-refresh.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-RB2705",
      "metric": "RB2705收盘与严格前20日边界",
      "value": [
        3043.0,
        2954.0,
        3064.0
      ],
      "unit": "元/吨",
      "observation_date": "2026-12-04",
      "published_at": "2026-12-06T01:14:07.349491+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-06/evidence/contract-mapping.json",
      "original_source": "所引冻结核验记录；published_at为本次研究记录时间，原始发布日另见来源",
      "price_basis": "按合约收盘、两腿结算或所列口径",
      "comparison_basis": "同合约、同样本与原时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    }
  ],
  "candidates": [
    {
      "candidate_id": "20261009-MA2701-trend-long-v3",
      "opportunity_id": "20261011-observe-MA2701-trend-long-v3",
      "contracts": [
        "MA2701"
      ],
      "strategy": "trend",
      "direction": "long",
      "plan": {
        "entry": 3338,
        "entry_date": "2026-10-12",
        "stop": 3139,
        "targets": null,
        "entry_range": [
          3289,
          3387
        ],
        "signal_date": "2026-10-09",
        "valid_until": "2026-10-13",
        "latest_exit_date": "2026-11-06",
        "exit_rule": "initial_2atr_and_prior10_channel_tighten_only_max20_sessions",
        "evaluated_at": "2026-10-11T18:14:54+08:00",
        "registered_at": "2026-10-11T18:14:54+08:00",
        "earliest_future_execution_at": "2026-10-12T09:00:00+08:00",
        "entry_quote_status": "historical_only",
        "round_trip_fee_budget": 20,
        "round_trip_slippage_budget": 20,
        "cost_basis": "研究预算，非用户实收；实际费用/滑点变化后必须重算",
        "alternate_entry": {
          "entry_date": "2026-10-13",
          "latest_exit_date": "2026-11-09",
          "same_signal_valid_until": "2026-10-13",
          "availability": "outside_original_entry_range"
        },
        "arithmetic_ref": "research/futures/weekly/2026-10-18/evidence/shared-sources/objects/ec72726d1dd2d82308f236fc8d3f2724192b1b206f1d9f42606711b83da4b14a",
        "entry_window_state": "expired"
      },
      "registered_at": "2026-10-11T18:14:54+08:00",
      "trade_date": "2026-11-27",
      "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原入场已结案；如有独立真实持仓，核实际有效止损、执行回单及经纪商更早边界。",
      "signal": "triggered",
      "signal_evidence_refs": [
        "PRIOR"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "evidence_refs": [
        "CAL",
        "DELIVERY",
        "ECON",
        "EVENT",
        "OLDPATH",
        "PRIOR",
        "SHARED",
        "VENUE"
      ],
      "entry_window_state": "expired",
      "holding_review": "10/13最高3278，未到原带下沿3289；若10/12按原案入场，最迟10/20已触原止损路径，11/06及备选11/09时间界均过。港库大增与待发订单增加并存。无新入场；如仍有同合约实际多头，先按原有效SL、时间退出及MA周末预算核实和管理。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "合约日与20日边界已核；如仍有实仓，复核真实客户类别的更早强制退出及当前盘口。",
          "evidence_refs": [
            "CAL",
            "DELIVERY",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "合约日与20日边界已核；如仍有实仓，复核真实客户类别的更早强制退出及当前盘口。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "原触发已核，当前产业正反证见来源；如仍有真实持仓，须结合原持有因果及当前失效证据。",
          "evidence_refs": [
            "PRIOR",
            "ECON"
          ],
          "gap": {
            "kind": "raw_data",
            "owner": "research",
            "next_action": "原触发已核，当前产业正反证见来源；如仍有真实持仓，须结合原持有因果及当前失效证据。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "10/13最高3278，未到原带下沿3289；若10/12按原案入场，最迟10/20已触原止损路径，11/06及备选11/09时间界均过。港库大增与待发订单增加并存。无新入场；如仍有同合约实际多头，先按原有效SL、时间退出及MA周末预算核实和管理。",
          "evidence_refs": [
            "OLDPATH",
            "SHARED"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "逐日参数及相关公告已核；若有实仓先核真实退出报价、现有SL和不利跳空。",
          "evidence_refs": [
            "EVENT",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "逐日参数及相关公告已核；若有实仓先核真实退出报价、现有SL和不利跳空。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
            "due_at": "before_execution"
          }
        }
      ],
      "evaluation_order": [
        "G1",
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "all_blockers": [
        "G3"
      ],
      "unknown_checks": [
        "G1",
        "G2",
        "G4",
        "G5",
        "G6"
      ],
      "first_blocker": "G3",
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      }
    },
    {
      "candidate_id": "20261015-M2701-trend-short-v3",
      "opportunity_id": "20261015-observe-M2701-trend-short-v3",
      "contracts": [
        "M2701"
      ],
      "strategy": "trend",
      "direction": "short",
      "plan": {
        "entry": null,
        "stop": null,
        "targets": null,
        "entry_range": null,
        "signal_date": "2026-10-15",
        "valid_until": "2026-10-19",
        "latest_exit_date": null,
        "exit_rule": "initial_2atr_and_prior10_channel_tighten_only_max20_sessions",
        "registered_at": "2026-10-15T19:30:56+08:00",
        "entry_window_state": "cancelled_and_expired",
        "entry_quote_status": "historical_only"
      },
      "registered_at": "2026-10-15T19:30:56+08:00",
      "trade_date": "2026-11-27",
      "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原入场已结案；如有独立真实持仓，核实际有效止损、执行回单及经纪商更早边界。",
      "signal": "triggered",
      "signal_evidence_refs": [
        "PRIOR"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "evidence_refs": [
        "CAL",
        "DELIVERY",
        "ECON",
        "EVENT",
        "OLDPATH",
        "PRIOR",
        "SHARED",
        "VENUE"
      ],
      "entry_window_state": "cancelled_and_expired",
      "holding_review": "10/16已跌出3292–3326并取消入场，10/19截止。保留10/15 19:30:56真实补登记。减榨是旧做空供应假设的反证，东北粕累库属区域证据。无原数值Entry/SL；若有独立实仓，按实际回单、既有有效SL及12/11供应事件复核。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "合约日与20日边界已核；如仍有实仓，复核真实客户类别的更早强制退出及当前盘口。",
          "evidence_refs": [
            "CAL",
            "DELIVERY",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "合约日与20日边界已核；如仍有实仓，复核真实客户类别的更早强制退出及当前盘口。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "原触发已核，当前产业正反证见来源；如仍有真实持仓，须结合原持有因果及当前失效证据。",
          "evidence_refs": [
            "PRIOR",
            "ECON"
          ],
          "gap": {
            "kind": "raw_data",
            "owner": "research",
            "next_action": "原触发已核，当前产业正反证见来源；如仍有真实持仓，须结合原持有因果及当前失效证据。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "10/16已跌出3292–3326并取消入场，10/19截止。保留10/15 19:30:56真实补登记。减榨是旧做空供应假设的反证，东北粕累库属区域证据。无原数值Entry/SL；若有独立实仓，按实际回单、既有有效SL及12/11供应事件复核。",
          "evidence_refs": [
            "OLDPATH",
            "SHARED"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "逐日参数及相关公告已核；若有实仓先核真实退出报价、现有SL和不利跳空。",
          "evidence_refs": [
            "EVENT",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "逐日参数及相关公告已核；若有实仓先核真实退出报价、现有SL和不利跳空。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
            "due_at": "before_execution"
          }
        }
      ],
      "evaluation_order": [
        "G1",
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "all_blockers": [
        "G3"
      ],
      "unknown_checks": [
        "G1",
        "G2",
        "G4",
        "G5",
        "G6"
      ],
      "first_blocker": "G3",
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      }
    },
    {
      "candidate_id": "20261023-RB2701-trend-short-v3",
      "opportunity_id": "20261025-observe-RB2701-trend-short-v3",
      "contracts": [
        "RB2701"
      ],
      "strategy": "trend",
      "direction": "short",
      "plan": {
        "entry": 3047,
        "stop": 3103,
        "targets": null,
        "entry_range": [
          3034,
          3050
        ],
        "signal_date": "2026-10-23",
        "valid_until": "2026-10-27",
        "entry_date": "2026-10-26",
        "latest_exit_date": "2026-11-20",
        "exit_rule": "initial_2atr_and_prior10_channel_tighten_only_max20_sessions",
        "registered_at": "2026-10-25T01:06:50.045735+08:00",
        "earliest_future_execution_at": "2026-10-26T09:00:00+08:00",
        "alternate_entry": {
          "entry_date": "2026-10-27",
          "latest_exit_date": "2026-11-23",
          "same_signal_valid_until": "2026-10-27",
          "original_reference_quote_reachable": false,
          "daily_range_intersection": [
            3034,
            3044
          ]
        },
        "round_trip_fee_budget": 20,
        "round_trip_slippage_budget": 20,
        "cost_basis": "research cost budget, not actual broker fee; revalidate actual fill and costs",
        "arithmetic_ref": "research/futures/weekly/2026-11-01/evidence/shared-sources/objects/5ca506b6db3213a317f866c2bb615cdf95d91b12aad56a6c77752a97584fc297.blob",
        "entry_window_state": "expired",
        "entry_quote_status": "historical_only"
      },
      "registered_at": "2026-10-25T01:06:50.045735+08:00",
      "trade_date": "2026-11-27",
      "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原入场已结案；如有独立真实持仓，核实际有效止损、执行回单及经纪商更早边界。",
      "signal": "triggered",
      "signal_evidence_refs": [
        "PRIOR"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "evidence_refs": [
        "CAL",
        "DELIVERY",
        "ECON",
        "EVENT",
        "OLDPATH",
        "PRIOR",
        "RBPATH",
        "SHARED",
        "VENUE"
      ],
      "entry_window_state": "expired",
      "holding_review": "冻结空头备选只可能在10/27的3034–3044区间交易。两条第20日上限11/20、11/23均过。11/23高3008低于原参考SL3051；无法证明平仓。12/04去库加快、近月提保及限仓均须用于任何实际剩余暴露。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "合约日与20日边界已核；如仍有实仓，复核真实客户类别的更早强制退出及当前盘口。",
          "evidence_refs": [
            "CAL",
            "DELIVERY",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "合约日与20日边界已核；如仍有实仓，复核真实客户类别的更早强制退出及当前盘口。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "原触发已核，当前产业正反证见来源；如仍有真实持仓，须结合原持有因果及当前失效证据。",
          "evidence_refs": [
            "PRIOR",
            "ECON"
          ],
          "gap": {
            "kind": "raw_data",
            "owner": "research",
            "next_action": "原触发已核，当前产业正反证见来源；如仍有真实持仓，须结合原持有因果及当前失效证据。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "冻结空头备选只可能在10/27的3034–3044区间交易。两条第20日上限11/20、11/23均过。11/23高3008低于原参考SL3051；无法证明平仓。12/04去库加快、近月提保及限仓均须用于任何实际剩余暴露。",
          "evidence_refs": [
            "OLDPATH",
            "SHARED",
            "RBPATH"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "逐日参数及相关公告已核；若有实仓先核真实退出报价、现有SL和不利跳空。",
          "evidence_refs": [
            "EVENT",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "逐日参数及相关公告已核；若有实仓先核真实退出报价、现有SL和不利跳空。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
            "due_at": "before_execution"
          }
        }
      ],
      "evaluation_order": [
        "G1",
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "all_blockers": [
        "G3"
      ],
      "unknown_checks": [
        "G1",
        "G2",
        "G4",
        "G5",
        "G6"
      ],
      "first_blocker": "G3",
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      }
    },
    {
      "candidate_id": "20261113-SR2701-trend-short-v3",
      "opportunity_id": "20261113-observe-SR2701-trend-short-v3",
      "contracts": [
        "SR2701"
      ],
      "strategy": "trend",
      "direction": "short",
      "plan": {
        "entry": null,
        "stop": null,
        "targets": null,
        "entry_range": null,
        "signal_date": "2026-11-13",
        "valid_until": "2026-11-17",
        "latest_exit_date": null,
        "exit_rule": "initial_2atr_and_prior10_channel_tighten_only_max20_sessions",
        "registered_at": "2026-11-15T01:17:47.773776+08:00",
        "registration_scope": "research_observation_and_entry_disposition_only_no_execution_plan",
        "entry_window_state": "cancelled_quote_lost_breakout_and_expired"
      },
      "registered_at": "2026-11-15T01:17:47.773776+08:00",
      "trade_date": "2026-11-27",
      "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原入场已结案；如有独立真实持仓，核实际有效止损、执行回单及经纪商更早边界。",
      "signal": "triggered",
      "signal_evidence_refs": [
        "PRIOR"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "evidence_refs": [
        "CAL",
        "DELIVERY",
        "ECON",
        "EVENT",
        "OLDPATH",
        "PRIOR",
        "SHARED",
        "VENUE"
      ],
      "entry_window_state": "cancelled_quote_lost_breakout_and_expired",
      "holding_review": "11/15登记时的报价失去原严格突破，原11/17截止；取消继续。未登记可执行Entry/SL。新榨季产销均增而库存同比高，12/04白糖仓单零。若有实仓，先核真实仓位与退出路径；12/11系列期权到期仅在有行权/履约敞口时关联。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "合约日与20日边界已核；如仍有实仓，复核真实客户类别的更早强制退出及当前盘口。",
          "evidence_refs": [
            "CAL",
            "DELIVERY",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "合约日与20日边界已核；如仍有实仓，复核真实客户类别的更早强制退出及当前盘口。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "原触发已核，当前产业正反证见来源；如仍有真实持仓，须结合原持有因果及当前失效证据。",
          "evidence_refs": [
            "PRIOR",
            "ECON"
          ],
          "gap": {
            "kind": "raw_data",
            "owner": "research",
            "next_action": "原触发已核，当前产业正反证见来源；如仍有真实持仓，须结合原持有因果及当前失效证据。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "11/15登记时的报价失去原严格突破，原11/17截止；取消继续。未登记可执行Entry/SL。新榨季产销均增而库存同比高，12/04白糖仓单零。若有实仓，先核真实仓位与退出路径；12/11系列期权到期仅在有行权/履约敞口时关联。",
          "evidence_refs": [
            "OLDPATH",
            "SHARED"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "逐日参数及相关公告已核；若有实仓先核真实退出报价、现有SL和不利跳空。",
          "evidence_refs": [
            "EVENT",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "逐日参数及相关公告已核；若有实仓先核真实退出报价、现有SL和不利跳空。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
            "due_at": "before_execution"
          }
        }
      ],
      "evaluation_order": [
        "G1",
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "all_blockers": [
        "G3"
      ],
      "unknown_checks": [
        "G1",
        "G2",
        "G4",
        "G5",
        "G6"
      ],
      "first_blocker": "G3",
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      }
    },
    {
      "candidate_id": "20261127-RB2701-trend-long-v3",
      "opportunity_id": "20261127-observe-RB2701-trend-long-v3",
      "contracts": [
        "RB2701"
      ],
      "strategy": "trend",
      "direction": "long",
      "plan": {
        "entry": 3083,
        "stop": 3020,
        "targets": null,
        "entry_range": [
          3076,
          3092
        ],
        "signal_date": "2026-11-27",
        "valid_until": "2026-12-01",
        "latest_exit_date": "2026-12-17",
        "exit_rule": "initial_2atr_and_prior10_channel_tighten_only_max20_sessions",
        "registered_at": "2026-11-29T01:10:52.509006+08:00",
        "registration_scope": "frozen_research_arithmetic_only_stress_failure_no_execution",
        "entry_window_state": "do_not_enter_stress_limit_and_expired",
        "entry_date": "2026-11-30",
        "alternate_entry": {
          "entry_date": "2026-12-01",
          "latest_exit_date": "2026-12-17"
        },
        "round_trip_fee_budget": 20,
        "round_trip_slippage_budget": 20,
        "unit_risk": 670
      },
      "registered_at": "2026-11-29T01:10:52.509006+08:00",
      "trade_date": "2026-11-27",
      "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原入场已结案；如有独立真实持仓，核实际有效止损、执行回单及经纪商更早边界。",
      "signal": "triggered",
      "signal_evidence_refs": [
        "PRIOR"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "evidence_refs": [
        "CAL",
        "DELIVERY",
        "ECON",
        "EVENT",
        "PRIOR",
        "RBPATH",
        "SHARED",
        "STRESS",
        "VENUE"
      ],
      "entry_window_state": "do_not_enter_stress_limit_and_expired",
      "holding_review": "11/29已登记不新开的压力处置，原11/30、12/01两日均过。11/30全日3062–3088，含登记以前的周五夜盘；12/01为3058–3082，两日都有部分价格与原带3076–3092重叠。原1680/670=2.51倍压力失败继续。若有独立实仓仅作条件检查：至12/04每日低点均高于参考3020；收盘后近10日低点2955、2955、2975、2980、2980均未将该参考SL收紧。原合约最迟12/17；实际入场、更严有效止损、临交割和提前退出边界取严。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "合约日与20日边界已核；如仍有实仓，复核真实客户类别的更早强制退出及当前盘口。",
          "evidence_refs": [
            "CAL",
            "DELIVERY",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "合约日与20日边界已核；如仍有实仓，复核真实客户类别的更早强制退出及当前盘口。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "原触发已核，当前产业正反证见来源；如仍有真实持仓，须结合原持有因果及当前失效证据。",
          "evidence_refs": [
            "PRIOR",
            "ECON"
          ],
          "gap": {
            "kind": "raw_data",
            "owner": "research",
            "next_action": "原触发已核，当前产业正反证见来源；如仍有真实持仓，须结合原持有因果及当前失效证据。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "11/29已登记不新开的压力处置，原11/30、12/01两日均过。11/30全日3062–3088，含登记以前的周五夜盘；12/01为3058–3082，两日都有部分价格与原带3076–3092重叠。原1680/670=2.51倍压力失败继续。若有独立实仓仅作条件检查：至12/04每日低点均高于参考3020；收盘后近10日低点2955、2955、2975、2980、2980均未将该参考SL收紧。原合约最迟12/17；实际入场、更严有效止损、临交割和提前退出边界取严。",
          "evidence_refs": [
            "STRESS",
            "SHARED",
            "RBPATH"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "fail",
          "details": "原诊断下板2919、1680/670=2.51，超过2.0淘汰线；原案到期。实际持仓的压力和退出报价须按实价再核。",
          "evidence_refs": [
            "STRESS",
            "VENUE",
            "EVENT"
          ]
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
            "due_at": "before_execution"
          }
        }
      ],
      "evaluation_order": [
        "G1",
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "all_blockers": [
        "G3",
        "G4"
      ],
      "unknown_checks": [
        "G1",
        "G2",
        "G5",
        "G6"
      ],
      "first_blocker": "G3",
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "diagnostic_plan_ref": "research/futures/weekly/2026-11-29/evidence/rb-observation.json"
    },
    {
      "candidate_id": "20261204-CF2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-04",
      "contracts": [
        "CF2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "同合约连续61日资料完整，收盘未超出前20日高低。",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-CF2701"
      ],
      "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
      "status": "no_signal",
      "plan": {
        "entry": null,
        "stop": null,
        "targets": null,
        "entry_range": null,
        "signal_date": null,
        "valid_until": null,
        "latest_exit_date": null,
        "exit_rule": "initial_2atr_and_prior10_channel_tighten_only_max20_sessions"
      },
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "evidence_refs": [
        "PRICE-CF2701"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "15250.0 ≤ 15635.0 ≤ 15795.0，未突破。",
          "evidence_refs": [
            "PRICE-CF2701"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "all_blockers": [
        "G2"
      ],
      "unknown_checks": [],
      "first_blocker": "G2",
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      }
    },
    {
      "candidate_id": "20261204-M2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-04",
      "contracts": [
        "M2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "同合约连续61日资料完整，收盘未超出前20日高低。",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-M2701"
      ],
      "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
      "status": "no_signal",
      "plan": {
        "entry": null,
        "stop": null,
        "targets": null,
        "entry_range": null,
        "signal_date": null,
        "valid_until": null,
        "latest_exit_date": null,
        "exit_rule": "initial_2atr_and_prior10_channel_tighten_only_max20_sessions"
      },
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "evidence_refs": [
        "PRICE-M2701"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "3041.0 ≤ 3189.0 ≤ 3254.0，未突破。",
          "evidence_refs": [
            "PRICE-M2701"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "all_blockers": [
        "G2"
      ],
      "unknown_checks": [],
      "first_blocker": "G2",
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      }
    },
    {
      "candidate_id": "20261204-MA2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-04",
      "contracts": [
        "MA2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "同合约连续61日资料完整，收盘未超出前20日高低。",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-MA2701"
      ],
      "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
      "status": "no_signal",
      "plan": {
        "entry": null,
        "stop": null,
        "targets": null,
        "entry_range": null,
        "signal_date": null,
        "valid_until": null,
        "latest_exit_date": null,
        "exit_rule": "initial_2atr_and_prior10_channel_tighten_only_max20_sessions"
      },
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "evidence_refs": [
        "PRICE-MA2701"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "2955.0 ≤ 3344.0 ≤ 3407.0，未突破。",
          "evidence_refs": [
            "PRICE-MA2701"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "all_blockers": [
        "G2"
      ],
      "unknown_checks": [],
      "first_blocker": "G2",
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      }
    },
    {
      "candidate_id": "20261204-RB2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-04",
      "contracts": [
        "RB2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "同合约连续61日资料完整，收盘未超出前20日高低。",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-RB2701"
      ],
      "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
      "status": "no_signal",
      "plan": {
        "entry": null,
        "stop": null,
        "targets": null,
        "entry_range": null,
        "signal_date": null,
        "valid_until": null,
        "latest_exit_date": null,
        "exit_rule": "initial_2atr_and_prior10_channel_tighten_only_max20_sessions"
      },
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "evidence_refs": [
        "PRICE-RB2701"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "2955.0 ≤ 3075.0 ≤ 3093.0，未突破。",
          "evidence_refs": [
            "PRICE-RB2701"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "all_blockers": [
        "G2"
      ],
      "unknown_checks": [],
      "first_blocker": "G2",
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      }
    },
    {
      "candidate_id": "20261204-SR2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-04",
      "contracts": [
        "SR2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "同合约连续61日资料完整，收盘未超出前20日高低。",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-SR2701"
      ],
      "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
      "status": "no_signal",
      "plan": {
        "entry": null,
        "stop": null,
        "targets": null,
        "entry_range": null,
        "signal_date": null,
        "valid_until": null,
        "latest_exit_date": null,
        "exit_rule": "initial_2atr_and_prior10_channel_tighten_only_max20_sessions"
      },
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "evidence_refs": [
        "PRICE-SR2701"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "5007.0 ≤ 5143.0 ≤ 5266.0，未突破。",
          "evidence_refs": [
            "PRICE-SR2701"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "all_blockers": [
        "G2"
      ],
      "unknown_checks": [],
      "first_blocker": "G2",
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      }
    },
    {
      "candidate_id": "20261204-RB2705-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-04",
      "contracts": [
        "RB2705"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "同合约连续61日资料完整，收盘未超出前20日高低。",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-RB2705"
      ],
      "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
      "status": "no_signal",
      "plan": {
        "entry": null,
        "stop": null,
        "targets": null,
        "entry_range": null,
        "signal_date": null,
        "valid_until": null,
        "latest_exit_date": null,
        "exit_rule": "initial_2atr_and_prior10_channel_tighten_only_max20_sessions"
      },
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "evidence_refs": [
        "PRICE-RB2705"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "2954.0 ≤ 3043.0 ≤ 3064.0，未突破。",
          "evidence_refs": [
            "PRICE-RB2705"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "all_blockers": [
        "G2"
      ],
      "unknown_checks": [],
      "first_blocker": "G2",
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      }
    },
    {
      "candidate_id": "20261204-MA2701-MA2705-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-04",
      "contracts": [
        "MA2701",
        "MA2705"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "缺该对分月货权、可辩护经济区间和5–20日收敛证据。",
      "signal": "unknown",
      "signal_evidence_refs": [
        "ANCHORS"
      ],
      "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
      "status": "incomplete",
      "plan": {
        "entry": null,
        "stop": null,
        "targets": null,
        "entry_range": null,
        "signal_date": null,
        "valid_until": null,
        "latest_exit_date": null,
        "exit_rule": null
      },
      "not_evaluated_after_no_signal": [],
      "evidence_refs": [
        "ANCHORS",
        "CAL",
        "ECON",
        "EVENT",
        "VENUE"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "逐合约公开规则已查；需复核同期双腿盘口、组单深度与账户更早边界。",
          "evidence_refs": [
            "VENUE",
            "CAL"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "逐合约公开规则已查；需复核同期双腿盘口、组单深度与账户更早边界。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "按该有序对取得当前可实现的交割经济区间、机制及反证，并在未来信号前独立冻结。",
          "evidence_refs": [
            "ANCHORS",
            "ECON"
          ],
          "gap": {
            "kind": "definition",
            "owner": "research",
            "next_action": "按该有序对取得当前可实现的交割经济区间、机制及反证，并在未来信号前独立冻结。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "unknown",
          "details": "按该锚计算整段净R、双腿成本和经济止损、退出目标与期限。",
          "evidence_refs": [
            "ANCHORS"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "按该锚计算整段净R、双腿成本和经济止损、退出目标与期限。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "补可同步执行双腿的报价、最大总滑点、裸腿时间及不能成交时的退出和压力方案。",
          "evidence_refs": [
            "VENUE",
            "EVENT"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "补可同步执行双腿的报价、最大总滑点、裸腿时间及不能成交时的退出和压力方案。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
            "due_at": "before_execution"
          }
        }
      ],
      "evaluation_order": [
        "G1",
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "all_blockers": [],
      "unknown_checks": [
        "G1",
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "first_blocker": null,
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      }
    },
    {
      "candidate_id": "20261204-RB2701-RB2703-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-04",
      "contracts": [
        "RB2701",
        "RB2703"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "缺该对分月货权、可辩护经济区间和5–20日收敛证据。",
      "signal": "unknown",
      "signal_evidence_refs": [
        "ANCHORS"
      ],
      "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
      "status": "incomplete",
      "plan": {
        "entry": null,
        "stop": null,
        "targets": null,
        "entry_range": null,
        "signal_date": null,
        "valid_until": null,
        "latest_exit_date": null,
        "exit_rule": null
      },
      "not_evaluated_after_no_signal": [],
      "evidence_refs": [
        "ANCHORS",
        "CAL",
        "ECON",
        "EVENT",
        "VENUE"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "逐合约公开规则已查；需复核同期双腿盘口、组单深度与账户更早边界。",
          "evidence_refs": [
            "VENUE",
            "CAL"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "逐合约公开规则已查；需复核同期双腿盘口、组单深度与账户更早边界。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "按该有序对取得当前可实现的交割经济区间、机制及反证，并在未来信号前独立冻结。",
          "evidence_refs": [
            "ANCHORS",
            "ECON"
          ],
          "gap": {
            "kind": "definition",
            "owner": "research",
            "next_action": "按该有序对取得当前可实现的交割经济区间、机制及反证，并在未来信号前独立冻结。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "unknown",
          "details": "按该锚计算整段净R、双腿成本和经济止损、退出目标与期限。",
          "evidence_refs": [
            "ANCHORS"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "按该锚计算整段净R、双腿成本和经济止损、退出目标与期限。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "补可同步执行双腿的报价、最大总滑点、裸腿时间及不能成交时的退出和压力方案。",
          "evidence_refs": [
            "VENUE",
            "EVENT"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "补可同步执行双腿的报价、最大总滑点、裸腿时间及不能成交时的退出和压力方案。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
            "due_at": "before_execution"
          }
        }
      ],
      "evaluation_order": [
        "G1",
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "all_blockers": [],
      "unknown_checks": [
        "G1",
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "first_blocker": null,
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      }
    },
    {
      "candidate_id": "20261204-SR2701-SR2705-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-04",
      "contracts": [
        "SR2701",
        "SR2705"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "缺该对分月货权、可辩护经济区间和5–20日收敛证据。",
      "signal": "unknown",
      "signal_evidence_refs": [
        "ANCHORS"
      ],
      "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
      "status": "incomplete",
      "plan": {
        "entry": null,
        "stop": null,
        "targets": null,
        "entry_range": null,
        "signal_date": null,
        "valid_until": null,
        "latest_exit_date": null,
        "exit_rule": null
      },
      "not_evaluated_after_no_signal": [],
      "evidence_refs": [
        "ANCHORS",
        "CAL",
        "ECON",
        "EVENT",
        "VENUE"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "逐合约公开规则已查；需复核同期双腿盘口、组单深度与账户更早边界。",
          "evidence_refs": [
            "VENUE",
            "CAL"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "逐合约公开规则已查；需复核同期双腿盘口、组单深度与账户更早边界。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "按该有序对取得当前可实现的交割经济区间、机制及反证，并在未来信号前独立冻结。",
          "evidence_refs": [
            "ANCHORS",
            "ECON"
          ],
          "gap": {
            "kind": "definition",
            "owner": "research",
            "next_action": "按该有序对取得当前可实现的交割经济区间、机制及反证，并在未来信号前独立冻结。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "unknown",
          "details": "按该锚计算整段净R、双腿成本和经济止损、退出目标与期限。",
          "evidence_refs": [
            "ANCHORS"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "按该锚计算整段净R、双腿成本和经济止损、退出目标与期限。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "补可同步执行双腿的报价、最大总滑点、裸腿时间及不能成交时的退出和压力方案。",
          "evidence_refs": [
            "VENUE",
            "EVENT"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "补可同步执行双腿的报价、最大总滑点、裸腿时间及不能成交时的退出和压力方案。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
            "due_at": "before_execution"
          }
        }
      ],
      "evaluation_order": [
        "G1",
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "all_blockers": [],
      "unknown_checks": [
        "G1",
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "first_blocker": null,
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      }
    },
    {
      "candidate_id": "20261204-RB2703-RB2705-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-04",
      "contracts": [
        "RB2703",
        "RB2705"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "缺该对分月货权、可辩护经济区间和5–20日收敛证据。",
      "signal": "unknown",
      "signal_evidence_refs": [
        "ANCHORS"
      ],
      "evaluated_at": "2026-12-06T01:14:07.349491+08:00",
      "status": "incomplete",
      "plan": {
        "entry": null,
        "stop": null,
        "targets": null,
        "entry_range": null,
        "signal_date": null,
        "valid_until": null,
        "latest_exit_date": null,
        "exit_rule": null
      },
      "not_evaluated_after_no_signal": [],
      "evidence_refs": [
        "ANCHORS",
        "CAL",
        "ECON",
        "EVENT",
        "VENUE"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "逐合约公开规则已查；需复核同期双腿盘口、组单深度与账户更早边界。",
          "evidence_refs": [
            "VENUE",
            "CAL"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "逐合约公开规则已查；需复核同期双腿盘口、组单深度与账户更早边界。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "按该有序对取得当前可实现的交割经济区间、机制及反证，并在未来信号前独立冻结。",
          "evidence_refs": [
            "ANCHORS",
            "ECON"
          ],
          "gap": {
            "kind": "definition",
            "owner": "research",
            "next_action": "按该有序对取得当前可实现的交割经济区间、机制及反证，并在未来信号前独立冻结。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "unknown",
          "details": "按该锚计算整段净R、双腿成本和经济止损、退出目标与期限。",
          "evidence_refs": [
            "ANCHORS"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "按该锚计算整段净R、双腿成本和经济止损、退出目标与期限。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "补可同步执行双腿的报价、最大总滑点、裸腿时间及不能成交时的退出和压力方案。",
          "evidence_refs": [
            "VENUE",
            "EVENT"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "补可同步执行双腿的报价、最大总滑点、裸腿时间及不能成交时的退出和压力方案。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核真实权益、持仓、挂单、实收保证金及有效退出指令。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当期账户输入后，由研究方按全部适用上限计算最终手数。",
            "due_at": "before_execution"
          }
        }
      ],
      "evaluation_order": [
        "G1",
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "all_blockers": [],
      "unknown_checks": [
        "G1",
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "first_blocker": null,
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      }
    }
  ],
  "evidence_corrections": [
    {
      "withdrawn_evidence_id": "MA-ALT-OLD",
      "reason": "Inherited11/15 withdrawal retained; original alternate10/13 not reachable, no widening.",
      "recalculation": "completed",
      "affected_checks": [
        {
          "candidate_id": "20261009-MA2701-trend-long-v3",
          "rule_id": "G3"
        }
      ],
      "classification": "inherited_reassessment_no_new_error"
    },
    {
      "withdrawn_evidence_id": "RB-ALT-OLD",
      "reason": "Inherited11/15 withdrawal retained;10/27 3047 unavailable, only3034–3044 conditional prices.",
      "recalculation": "completed",
      "affected_checks": [
        {
          "candidate_id": "20261023-RB2701-trend-short-v3",
          "rule_id": "G3"
        }
      ],
      "classification": "inherited_reassessment_no_new_error"
    },
    {
      "withdrawn_evidence_id": "RB-WINDOW-OLD",
      "reason": "Inherited11/08 withdrawal retained; original entry deadline10/27 stays expired.",
      "recalculation": "completed",
      "affected_checks": [
        {
          "candidate_id": "20261023-RB2701-trend-short-v3",
          "rule_id": "G3"
        }
      ],
      "classification": "inherited_reassessment_no_new_error"
    },
    {
      "withdrawn_evidence_id": "CZ-END-ESTIMATE",
      "reason": "撤回MA/SR701元月15日的推算依据。12/04郑商所合约参考表与Tushare同为元月14日；CF701同表核定，按原交易日历重算20日边界12/16。旧原计划时钟及真实成交未知继续。",
      "affected_checks": [
        {
          "candidate_id": "20261009-MA2701-trend-long-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261113-SR2701-trend-short-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261204-MA2701-MA2705-V-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261204-SR2701-SR2705-V-v3",
          "rule_id": "G1"
        }
      ],
      "recalculation": "completed"
    }
  ],
  "unresolved_items": [
    {
      "item": "若有真实未结暴露，提交原成交、实际持仓挂单及有效SL，由研究方复算逐仓风险。",
      "owner": "user",
      "due_at": "before_execution",
      "required_evidence": [
        "SHARED",
        "VENUE"
      ],
      "resolution": "account_unknown"
    },
    {
      "item": "从同品级分月可交货源、同库费用及5–20日可验证机制研究各有序对。",
      "owner": "research",
      "due_at": "2026-12-11",
      "required_evidence": [
        "ANCHORS"
      ],
      "resolution": "research_only"
    },
    {
      "item": "补大商所逐日原表及油厂同样本库存/提货。",
      "owner": "research",
      "due_at": "next_report",
      "required_evidence": [
        "VENUE",
        "ECON"
      ],
      "resolution": "temporary_gap"
    }
  ],
  "shadow_plans": [],
  "performance_status": "not_automated"
}
```
