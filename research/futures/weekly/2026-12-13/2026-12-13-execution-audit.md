# 期货执行审计 · 2026-12-13

**本周没有新增可执行计划。** 五项原入场均已到期。优先核查 RB2701 旧多头的条件退出。按原路径，12 月 10 日首次触及收紧后的参考止损。账户、真实成交、实际盈亏和市场机会总数均未知。

## 覆盖与研究处置

|对象|已知结果|未决项或处理|
|---|---|---|
|12/11 M01、RB05、MA01、SR05、CF05，另核 RB01、SR01、CF01|8 张收盘均在原月前 20 日区间内，no_signal|周内 25 项逐日主力筛选、25 项配置筛选分别 0 次触发。换月前后均使用独立日线。未触发后早停。|
|MA01–05、RB01–03、SR01–05|无事前锚，G2 未评估；新计划 G3 剩余天数不足|到近月边界只余 3、4、3 日。须换月重做成本、期限及经济机制。|
|MA05–09、RB03–05|无事前锚，G2 未评估。MA09 还存在 G1 失败|MA09 均量 7723.2 手且缺三天历史。RB 需核适用交割库与生产批次。|
|实盘、公开规则和账户|公开风控查验 55 行，DCE 5 行为供应商记录，M 12/10–11 两项限额未知|缺实时盘口、账户及压力承受金额。全部 final_lots=null。新方案 G1–G4 通过 0，awaiting_account 0，ready 0；已知失败与未完成项并列。|

## 原计划与持仓条件

|信号和方向|原案数字及截止|本期处理|
|---|---|---|
|10/09 MA01 多|3289–3387，参考 3338，初始 3139，10/13 截止|10/13 未到带内。10/12 条件路径最迟 10/20 穿止损，11/06 时间界已过。若仍有敞口，先核实退出与无对冲周末限额。|
|10/15 M01 空|10/19 截止，未形成数值案|10/16 越带取消。首稿空登记由同日 r2 的 19:30:56 补足，原件均在。复核供需事件至 12/14 和实际客户限额。|
|10/23 RB01 空|3034–3050，参考 3047，初始 3103，10/27 截止|备选交集 3034–3044。11/20 或 11/23 时间界均已过。区域交割库退出须按实际依赖复核。|
|11/13 SR01 空|11/17 截止，未形成数值案|登记时失去严格突破。核 12/11 行权后敞口与 12/15 结算提保。|
|11/27 RB01 多|3076–3092，参考 3083，初始 3020，12/01 截止|原下板情景 2919，含开平费与滑点共 40 元，单位压力 1680/670=2.51，原 G4 淘汰继续。若另有按原案持仓，12/09 收盘算出的 3051 于下一时段生效。12/10 低 3045，已越线。查实际成交、跳价与未能退出风险，不等待 12/17 上限。|

若存在实仓，以真实成交、已收紧止损、逻辑失效、期限及经纪商提前退出要求中最早者管理。未核实成交不推算剩余预算。不得把上述原案价格重新用于入场。T 保留 targets=null，无固定目标。V 未估计目标与净 R。未启用旧影子结算。

## 下一次复核与纠错

[本周市场研究](2026-12-13-market-research.md)给出各自产业反证、事件和期限。每个交易日收盘按同一合约复算，实际拟执行前再核盘口、当场制度与账户。12/06 旧案行中沿用的 11/27 日期不能用于判定上期复核行情日，已按 12/04、12/11 的真实行情分别核日历、期限和退出。机器块旧案 trade_date 为本次复核行情日，signal 仅指历史原信号，原时钟以 plan.signal_date、registered_at、valid_until 为准。[纠错对照](evidence/review-dates.json)保留原数值与撤回范围。此前 MA、RB 备选路径、过期标签和郑州末日纠错继续有效。所有入场均未恢复，预算与真实手数保持未知。

命令 `python3 scripts/validate_futures_audit.py --input <本报告>` 的实际退出码与输出见交接附带的 validation.json。结构通过不验证经济因果、账户或收益。

```json
{
  "audit_schema_version": 3,
  "as_of_date": "2026-12-13",
  "research_mode": "public_data",
  "assessment_scope": "current_framework",
  "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
  "execution_permission": "not_evaluated",
  "framework": {
    "path": "framework/futures_framework.md",
    "version": "v3.0",
    "revision": "631191405855738604d72882608f92e28848827b",
    "sha256_full": "91c660d77e906cfa18573974d4ae974f602d712355c5f641db4d02531bc58b54"
  },
  "snapshot": {
    "market_trade_date": "2026-12-11",
    "market_captured_at": "2026-12-13T01:00:06.331468+08:00",
    "source_artifacts": [
      "research/futures/refresh/2026-12-13/2026-12-13-signal-refresh.json",
      "research/futures/refresh/2026-12-13/2026-12-13-signal-refresh.md",
      "research/futures/anchors/2026-12-13/2026-12-13-anchors.json",
      "research/futures/snapshots/2026-12-13-data-snapshot.txt",
      "research/futures/weekly/2026-12-13/evidence/continuity-review.json",
      "research/futures/weekly/2026-12-13/evidence/contract-mapping.json",
      "research/futures/weekly/2026-12-13/evidence/daily-screens.json",
      "research/futures/weekly/2026-12-13/evidence/extra-risk.json",
      "research/futures/weekly/2026-12-13/evidence/ordered-pairs.json",
      "research/futures/weekly/2026-12-13/evidence/public-source-records.json",
      "research/futures/weekly/2026-12-13/evidence/review-dates.json",
      "research/futures/weekly/2026-12-13/evidence/venue-checks.json",
      "research/futures/weekly/2026-12-13/evidence/public-readings.md"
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
      "5 registered histories",
      "25 configured and 25 mapped, 40 distinct including secondary contracts",
      "5 ordered pairs",
      "55 public contract-days"
    ],
    "missing_scope": [
      "DCE original tables, M2701 12/10 and 11 intraday position limits",
      "live sessions/quotes, orders, broker terms, fills and verified positions",
      "V economic intervals and convergence evidence"
    ],
    "research_only_scope": [
      "MA/RB/SR V"
    ],
    "total_executable_opportunities": null,
    "historical_trade_performance": "unavailable",
    "current_registered_new_plans": 0,
    "observed_historical_breakout_bars": 0
  },
  "evidence": [
    {
      "evidence_id": "PRIOR",
      "metric": "原信号和登记",
      "value": "原5项计划及风险处置始终按各自时钟读取",
      "unit": "详见来源",
      "observation_date": "2026-12-06",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-06/2026-12-06-execution-audit.md",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "historical"
    },
    {
      "evidence_id": "SHARED",
      "metric": "采纳和冲突",
      "value": "25条来源、32组纠错。10/15豆粕初稿未登记，r2补19:30:56，取消和到期保持。",
      "unit": "详见来源",
      "observation_date": "2026-12-13",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/continuity-review.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "STALE-DATE",
      "metric": "上期旧案行trade_date用作上期行情日",
      "value": "五项均为11/27，与12/04复核行情不符。仅撤回此用途。",
      "unit": "详见来源",
      "observation_date": "2026-12-06",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-06/2026-12-06-execution-audit.md",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "invalid",
      "time_scope": "historical"
    },
    {
      "evidence_id": "DATES",
      "metric": "复核行情与原登记分列",
      "value": "上期12/04，本期12/11。5个原信号、真实登记、原入场截止及更早退出均不重置。",
      "unit": "详见来源",
      "observation_date": "2026-12-11",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/review-dates.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "HIST",
      "metric": "旧路径",
      "value": "MA原案最迟10/20触及，10/13备选不可达。RB空10/27可见价带交集3034–3044，11月时间边界均过。",
      "unit": "详见来源",
      "observation_date": "2026-11-27",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-11-29/evidence/historical-path-source.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "historical"
    },
    {
      "evidence_id": "STRESS",
      "metric": "RB01多头原下板压力",
      "value": "下板2919，1680/670=2.51，超过2.0，入场排除。",
      "unit": "详见来源",
      "observation_date": "2026-11-29",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-11-29/evidence/rb-observation.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "historical"
    },
    {
      "evidence_id": "RBPATH",
      "metric": "条件跟踪止损",
      "value": "12/09收盘得3051，12/10生效，低3045。条件触及，实际退出未核。",
      "unit": "元/吨",
      "observation_date": "2026-12-10",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/daily-screens.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "historical"
    },
    {
      "evidence_id": "CAL",
      "metric": "三所交易日历与合约",
      "value": "12/07–11五日完整；郑州701末日01/14、M及RB01末日01/15，原2日均重算。",
      "unit": "详见来源",
      "observation_date": "2026-12-11",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/contract-mapping.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "VENUE",
      "metric": "限额、期限和流动性",
      "value": "55合约日，郑州35和上海15有交易所原表，M五日供应商，其中12/10、11前表不匹配，盘中限额空。",
      "unit": "详见来源",
      "observation_date": "2026-12-11",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/venue-checks.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "ECON",
      "metric": "独立产业与反证",
      "value": "减榨和东北粕库升；厂库增、表需降但减产去库；港库降而仓单增；新糖注册；棉花国内供应增、海外预测收紧。",
      "unit": "详见来源",
      "observation_date": "2026-12-11",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/public-readings.md",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "EVENT",
      "metric": "相关风险日期",
      "value": "M、CF供需至12/14。郑州701提保排期12/15结算，M01为12/18结算，RB广州一库12/08退出。",
      "unit": "详见来源",
      "observation_date": "2026-12-11",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/public-readings.md",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "ANCHORS",
      "metric": "事前锚",
      "value": "原锚与撤回均空，逐对无事前可用双侧区间。",
      "unit": "详见来源",
      "observation_date": "2026-12-13",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/anchors/2026-12-13/2026-12-13-anchors.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PAIR",
      "metric": "同对逐日结算/均量",
      "value": "4对完整。MA05–09有58/61，09均量7723.2手。",
      "unit": "详见来源",
      "observation_date": "2026-12-11",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/ordered-pairs.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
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
      "evidence_id": "PRICE-M2701",
      "metric": "收盘、前20低、前20高",
      "value": [
        3150.0,
        3041.0,
        3254.0
      ],
      "unit": "元/吨",
      "observation_date": "2026-12-11",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/daily-screens.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-MA2701",
      "metric": "收盘、前20低、前20高",
      "value": [
        3328.0,
        2955.0,
        3458.0
      ],
      "unit": "元/吨",
      "observation_date": "2026-12-11",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/daily-screens.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-CF2701",
      "metric": "收盘、前20低、前20高",
      "value": [
        15610.0,
        15325.0,
        15795.0
      ],
      "unit": "元/吨",
      "observation_date": "2026-12-11",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/daily-screens.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-CF2705",
      "metric": "收盘、前20低、前20高",
      "value": [
        15245.0,
        14890.0,
        15395.0
      ],
      "unit": "元/吨",
      "observation_date": "2026-12-11",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/daily-screens.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-SR2701",
      "metric": "收盘、前20低、前20高",
      "value": [
        5115.0,
        5007.0,
        5248.0
      ],
      "unit": "元/吨",
      "observation_date": "2026-12-11",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/daily-screens.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-SR2705",
      "metric": "收盘、前20低、前20高",
      "value": [
        5152.0,
        5058.0,
        5278.0
      ],
      "unit": "元/吨",
      "observation_date": "2026-12-11",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/daily-screens.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-RB2701",
      "metric": "收盘、前20低、前20高",
      "value": [
        3036.0,
        2955.0,
        3097.0
      ],
      "unit": "元/吨",
      "observation_date": "2026-12-11",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/daily-screens.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-RB2705",
      "metric": "收盘、前20低、前20高",
      "value": [
        2969.0,
        2954.0,
        3072.0
      ],
      "unit": "元/吨",
      "observation_date": "2026-12-11",
      "published_at": "2026-12-13T01:11:58.715272+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/evidence/daily-screens.json",
      "original_source": "本期复核摘录；published_at为摘录形成时间，原发布者和原始观测/发布日期详见所引数据与证据表",
      "price_basis": "同合约日线或同口径调查",
      "comparison_basis": "相同合约、同源口径与原登记时钟",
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
      "entry_window_state": "expired",
      "holding_review": "港库下降与仓单增加分化，旧产业通过不恢复。原参考3338/3139；10/13未到原带，10/12路径最迟10/20穿止损，11/06时间界已过。核实仓、未退出风险、MA无对冲周末上限和12/15提保。",
      "signal": "triggered",
      "signal_scope": "original_signal_only",
      "signal_evidence_refs": [
        "PRIOR",
        "SHARED"
      ],
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原案入场已结束。实盘持仓、盘口、有效止损和回单待核。",
      "evidence_quality": "weak",
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "diagnostic_evidence_refs": [
        "STALE-DATE"
      ],
      "trade_date": "2026-12-11",
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "已按本期日历、真实合约、均量复核；若有余仓，须核实时深度与适用的更早强平边界。",
          "evidence_refs": [
            "DATES",
            "CAL",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "已按本期日历、真实合约、均量复核；若有余仓，须核实时深度与适用的更早强平边界。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "港库下降与仓单增加分化，旧产业通过不恢复。原参考3338/3139；10/13未到原带，10/12路径最迟10/20穿止损，11/06时间界已过。核实仓、未退出风险、MA无对冲周末上限和12/15提保。 真实持有逻辑如存在，核其是否已证伪。",
          "evidence_refs": [
            "ECON",
            "EVENT",
            "PRIOR"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "港库下降与仓单增加分化，旧产业通过不恢复。原参考3338/3139；10/13未到原带，10/12路径最迟10/20穿止损，11/06时间界已过。核实仓、未退出风险、MA无对冲周末上限和12/15提保。 真实持有逻辑如存在，核其是否已证伪。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "入场截止 2026-10-13 已过。港库下降与仓单增加分化，旧产业通过不恢复。原参考3338/3139；10/13未到原带，10/12路径最迟10/20穿止损，11/06时间界已过。核实仓、未退出风险、MA无对冲周末上限和12/15提保。",
          "evidence_refs": [
            "DATES",
            "PRIOR",
            "SHARED",
            "CAL",
            "HIST"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "若有实仓按事件和原退出时限重核报价、跳空、可成交性、临时公告与当场参数。",
          "evidence_refs": [
            "EVENT",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "若有实仓按事件和原退出时限重核报价、跳空、可成交性、临时公告与当场参数。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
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
      "first_blocker": "G3",
      "unknown_checks": [
        "G1",
        "G2",
        "G4",
        "G5",
        "G6"
      ],
      "only_blocker": null,
      "final_lots": null,
      "evidence_refs": [
        "CAL",
        "DATES",
        "ECON",
        "EVENT",
        "HIST",
        "PRIOR",
        "SHARED",
        "VENUE"
      ],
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
      "entry_window_state": "cancelled_and_expired",
      "holding_review": "减榨和东北粕库增加相抵。10/16越带已取消，10/19结束。无数值SL。若有实仓先核真实SL、WASDE窗至12/14及12/16期权衍生头寸。两日盘中客户限额待核。",
      "signal": "triggered",
      "signal_scope": "original_signal_only",
      "signal_evidence_refs": [
        "PRIOR",
        "SHARED"
      ],
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原案入场已结束。实盘持仓、盘口、有效止损和回单待核。",
      "evidence_quality": "weak",
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "diagnostic_evidence_refs": [
        "STALE-DATE"
      ],
      "trade_date": "2026-12-11",
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "已按本期日历、真实合约、均量复核；若有余仓，须核实时深度与适用的更早强平边界。",
          "evidence_refs": [
            "DATES",
            "CAL",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "已按本期日历、真实合约、均量复核；若有余仓，须核实时深度与适用的更早强平边界。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "减榨和东北粕库增加相抵。10/16越带已取消，10/19结束。无数值SL。若有实仓先核真实SL、WASDE窗至12/14及12/16期权衍生头寸。两日盘中客户限额待核。 真实持有逻辑如存在，核其是否已证伪。",
          "evidence_refs": [
            "ECON",
            "EVENT",
            "PRIOR"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "减榨和东北粕库增加相抵。10/16越带已取消，10/19结束。无数值SL。若有实仓先核真实SL、WASDE窗至12/14及12/16期权衍生头寸。两日盘中客户限额待核。 真实持有逻辑如存在，核其是否已证伪。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "入场截止 2026-10-19 已过。减榨和东北粕库增加相抵。10/16越带已取消，10/19结束。无数值SL。若有实仓先核真实SL、WASDE窗至12/14及12/16期权衍生头寸。两日盘中客户限额待核。",
          "evidence_refs": [
            "DATES",
            "PRIOR",
            "SHARED",
            "CAL"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "若有实仓按事件和原退出时限重核报价、跳空、可成交性、临时公告与当场参数。 补豆粕实际盘中持仓限额。",
          "evidence_refs": [
            "EVENT",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "若有实仓按事件和原退出时限重核报价、跳空、可成交性、临时公告与当场参数。 补豆粕实际盘中持仓限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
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
      "first_blocker": "G3",
      "unknown_checks": [
        "G1",
        "G2",
        "G4",
        "G5",
        "G6"
      ],
      "only_blocker": null,
      "final_lots": null,
      "evidence_refs": [
        "CAL",
        "DATES",
        "ECON",
        "EVENT",
        "PRIOR",
        "SHARED",
        "VENUE"
      ],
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
      "entry_window_state": "expired",
      "holding_review": "表需弱与减产去库并存。原参考3047/3103，备选只能与3034–3044相交，11/20及11/23均过。核原退出、4500手档、实际有效SL和广州库点依赖。",
      "signal": "triggered",
      "signal_scope": "original_signal_only",
      "signal_evidence_refs": [
        "PRIOR",
        "SHARED"
      ],
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原案入场已结束。实盘持仓、盘口、有效止损和回单待核。",
      "evidence_quality": "weak",
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "diagnostic_evidence_refs": [
        "STALE-DATE"
      ],
      "trade_date": "2026-12-11",
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "已按本期日历、真实合约、均量复核；若有余仓，须核实时深度与适用的更早强平边界。",
          "evidence_refs": [
            "DATES",
            "CAL",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "已按本期日历、真实合约、均量复核；若有余仓，须核实时深度与适用的更早强平边界。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "表需弱与减产去库并存。原参考3047/3103，备选只能与3034–3044相交，11/20及11/23均过。核原退出、4500手档、实际有效SL和广州库点依赖。 真实持有逻辑如存在，核其是否已证伪。",
          "evidence_refs": [
            "ECON",
            "EVENT",
            "PRIOR"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "表需弱与减产去库并存。原参考3047/3103，备选只能与3034–3044相交，11/20及11/23均过。核原退出、4500手档、实际有效SL和广州库点依赖。 真实持有逻辑如存在，核其是否已证伪。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "入场截止 2026-10-27 已过。表需弱与减产去库并存。原参考3047/3103，备选只能与3034–3044相交，11/20及11/23均过。核原退出、4500手档、实际有效SL和广州库点依赖。",
          "evidence_refs": [
            "DATES",
            "PRIOR",
            "SHARED",
            "CAL",
            "HIST"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "若有实仓按事件和原退出时限重核报价、跳空、可成交性、临时公告与当场参数。",
          "evidence_refs": [
            "EVENT",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "若有实仓按事件和原退出时限重核报价、跳空、可成交性、临时公告与当场参数。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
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
      "first_blocker": "G3",
      "unknown_checks": [
        "G1",
        "G2",
        "G4",
        "G5",
        "G6"
      ],
      "only_blocker": null,
      "final_lots": null,
      "evidence_refs": [
        "CAL",
        "DATES",
        "ECON",
        "EVENT",
        "HIST",
        "PRIOR",
        "SHARED",
        "VENUE"
      ],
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
      "entry_window_state": "cancelled_quote_lost_breakout_and_expired",
      "holding_review": "新糖注册转增，开榨能力仍低于去年。原报价失去突破且11/17截止，无数值SL。若有实仓核期权到期新增敞口、有效SL、12/15结算与12/16边界。",
      "signal": "triggered",
      "signal_scope": "original_signal_only",
      "signal_evidence_refs": [
        "PRIOR",
        "SHARED"
      ],
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原案入场已结束。实盘持仓、盘口、有效止损和回单待核。",
      "evidence_quality": "weak",
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "diagnostic_evidence_refs": [
        "STALE-DATE"
      ],
      "trade_date": "2026-12-11",
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "已按本期日历、真实合约、均量复核；若有余仓，须核实时深度与适用的更早强平边界。",
          "evidence_refs": [
            "DATES",
            "CAL",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "已按本期日历、真实合约、均量复核；若有余仓，须核实时深度与适用的更早强平边界。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "新糖注册转增，开榨能力仍低于去年。原报价失去突破且11/17截止，无数值SL。若有实仓核期权到期新增敞口、有效SL、12/15结算与12/16边界。 真实持有逻辑如存在，核其是否已证伪。",
          "evidence_refs": [
            "ECON",
            "EVENT",
            "PRIOR"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "新糖注册转增，开榨能力仍低于去年。原报价失去突破且11/17截止，无数值SL。若有实仓核期权到期新增敞口、有效SL、12/15结算与12/16边界。 真实持有逻辑如存在，核其是否已证伪。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "入场截止 2026-11-17 已过。新糖注册转增，开榨能力仍低于去年。原报价失去突破且11/17截止，无数值SL。若有实仓核期权到期新增敞口、有效SL、12/15结算与12/16边界。",
          "evidence_refs": [
            "DATES",
            "PRIOR",
            "SHARED",
            "CAL"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "若有实仓按事件和原退出时限重核报价、跳空、可成交性、临时公告与当场参数。",
          "evidence_refs": [
            "EVENT",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "若有实仓按事件和原退出时限重核报价、跳空、可成交性、临时公告与当场参数。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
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
      "first_blocker": "G3",
      "unknown_checks": [
        "G1",
        "G2",
        "G4",
        "G5",
        "G6"
      ],
      "only_blocker": null,
      "final_lots": null,
      "evidence_refs": [
        "CAL",
        "DATES",
        "ECON",
        "EVENT",
        "PRIOR",
        "SHARED",
        "VENUE"
      ],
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
      "entry_window_state": "do_not_enter_stress_limit_and_expired",
      "holding_review": "厂库增、成交弱，社库仍降。原不新开，12/01截止。参考3020于12/09收盘收紧至3051，自12/10生效，当日低3045已穿；如按此持有查回单和无法成交风险，不能等12/17或放宽。",
      "signal": "triggered",
      "signal_scope": "original_signal_only",
      "signal_evidence_refs": [
        "PRIOR",
        "SHARED"
      ],
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原案入场已结束。实盘持仓、盘口、有效止损和回单待核。",
      "evidence_quality": "weak",
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "diagnostic_evidence_refs": [
        "STALE-DATE"
      ],
      "trade_date": "2026-12-11",
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "已按本期日历、真实合约、均量复核；若有余仓，须核实时深度与适用的更早强平边界。",
          "evidence_refs": [
            "DATES",
            "CAL",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "已按本期日历、真实合约、均量复核；若有余仓，须核实时深度与适用的更早强平边界。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "厂库增、成交弱，社库仍降。原不新开，12/01截止。参考3020于12/09收盘收紧至3051，自12/10生效，当日低3045已穿；如按此持有查回单和无法成交风险，不能等12/17或放宽。 真实持有逻辑如存在，核其是否已证伪。",
          "evidence_refs": [
            "ECON",
            "EVENT",
            "PRIOR"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "厂库增、成交弱，社库仍降。原不新开，12/01截止。参考3020于12/09收盘收紧至3051，自12/10生效，当日低3045已穿；如按此持有查回单和无法成交风险，不能等12/17或放宽。 真实持有逻辑如存在，核其是否已证伪。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "入场截止 2026-12-01 已过。厂库增、成交弱，社库仍降。原不新开，12/01截止。参考3020于12/09收盘收紧至3051，自12/10生效，当日低3045已穿；如按此持有查回单和无法成交风险，不能等12/17或放宽。",
          "evidence_refs": [
            "DATES",
            "PRIOR",
            "SHARED",
            "CAL",
            "RBPATH"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "fail",
          "details": "原2919情景压力1680/670=2.51超线，原案不能新开。实际退出和跳空另核。",
          "evidence_refs": [
            "STRESS",
            "RBPATH",
            "VENUE"
          ]
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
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
      "first_blocker": "G3",
      "unknown_checks": [
        "G1",
        "G2",
        "G5",
        "G6"
      ],
      "only_blocker": false,
      "final_lots": null,
      "evidence_refs": [
        "CAL",
        "DATES",
        "ECON",
        "EVENT",
        "PRIOR",
        "RBPATH",
        "SHARED",
        "STRESS",
        "VENUE"
      ],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      }
    },
    {
      "candidate_id": "20261211-M2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-11",
      "contracts": [
        "M2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "本行仅覆盖61根同月收盘筛选。",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-M2701"
      ],
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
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
          "details": "3041.0 ≤ 3150.0 ≤ 3254.0，价格未突破，独立产业证据未作开仓通过判定。",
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
      },
      "mapped": true,
      "configured": true
    },
    {
      "candidate_id": "20261211-MA2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-11",
      "contracts": [
        "MA2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "本行仅覆盖61根同月收盘筛选。",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-MA2701"
      ],
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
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
          "details": "2955.0 ≤ 3328.0 ≤ 3458.0，价格未突破，独立产业证据未作开仓通过判定。",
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
      },
      "mapped": true,
      "configured": true
    },
    {
      "candidate_id": "20261211-CF2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-11",
      "contracts": [
        "CF2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "本行仅覆盖61根同月收盘筛选。",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-CF2701"
      ],
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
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
          "details": "15325.0 ≤ 15610.0 ≤ 15795.0，价格未突破，独立产业证据未作开仓通过判定。",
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
      },
      "mapped": false,
      "configured": true
    },
    {
      "candidate_id": "20261211-CF2705-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-11",
      "contracts": [
        "CF2705"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "本行仅覆盖61根同月收盘筛选。",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-CF2705"
      ],
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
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
        "PRICE-CF2705"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "14890.0 ≤ 15245.0 ≤ 15395.0，价格未突破，独立产业证据未作开仓通过判定。",
          "evidence_refs": [
            "PRICE-CF2705"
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
      },
      "mapped": true,
      "configured": false
    },
    {
      "candidate_id": "20261211-SR2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-11",
      "contracts": [
        "SR2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "本行仅覆盖61根同月收盘筛选。",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-SR2701"
      ],
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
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
          "details": "5007.0 ≤ 5115.0 ≤ 5248.0，价格未突破，独立产业证据未作开仓通过判定。",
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
      },
      "mapped": false,
      "configured": true
    },
    {
      "candidate_id": "20261211-SR2705-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-11",
      "contracts": [
        "SR2705"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "本行仅覆盖61根同月收盘筛选。",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-SR2705"
      ],
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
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
        "PRICE-SR2705"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "5058.0 ≤ 5152.0 ≤ 5278.0，价格未突破，独立产业证据未作开仓通过判定。",
          "evidence_refs": [
            "PRICE-SR2705"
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
      },
      "mapped": true,
      "configured": false
    },
    {
      "candidate_id": "20261211-RB2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-11",
      "contracts": [
        "RB2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "本行仅覆盖61根同月收盘筛选。",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-RB2701"
      ],
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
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
          "details": "2955.0 ≤ 3036.0 ≤ 3097.0，价格未突破，独立产业证据未作开仓通过判定。",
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
      },
      "mapped": false,
      "configured": true
    },
    {
      "candidate_id": "20261211-RB2705-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-11",
      "contracts": [
        "RB2705"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "本行仅覆盖61根同月收盘筛选。",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-RB2705"
      ],
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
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
          "details": "2954.0 ≤ 2969.0 ≤ 3072.0，价格未突破，独立产业证据未作开仓通过判定。",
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
      },
      "mapped": true,
      "configured": false
    },
    {
      "candidate_id": "20261211-MA2701-MA2705-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-11",
      "contracts": [
        "MA2701",
        "MA2705"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "分库可流通量、跨注销与融资成本、MTO实际复产。01在12/16以前至多余3场交易日，已不能覆盖新5日机制。",
      "signal": "unknown",
      "signal_evidence_refs": [
        "ANCHORS"
      ],
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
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
        "PAIR",
        "VENUE"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "两腿日期与均量已核，补同步盘口、深度与更早强制退出时间。",
          "evidence_refs": [
            "PAIR",
            "CAL",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "两腿日期与均量已核，补同步盘口、深度与更早强制退出时间。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "无事前经济锚。分库可流通量、跨注销与融资成本、MTO实际复产。01在12/16以前至多余3场交易日，已不能覆盖新5日机制。 取得独立区间和修复机制后另行前瞻冻结。",
          "evidence_refs": [
            "ANCHORS",
            "PAIR",
            "ECON"
          ],
          "gap": {
            "kind": "definition",
            "owner": "research",
            "next_action": "无事前经济锚。分库可流通量、跨注销与融资成本、MTO实际复产。01在12/16以前至多余3场交易日，已不能覆盖新5日机制。 取得独立区间和修复机制后另行前瞻冻结。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "新计划最多还有3个可持有交易日，容不下新的5–20交易日机制。无锚，未设目标。",
          "evidence_refs": [
            "CAL",
            "VENUE",
            "ANCHORS"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核双腿同步限价、滑点、裸腿时间上限、撤单及平裸腿预案、反向跳空与事件窗口。",
          "evidence_refs": [
            "VENUE",
            "EVENT"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "核双腿同步限价、滑点、裸腿时间上限、撤单及平裸腿预案、反向跳空与事件窗口。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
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
      },
      "signal_scope": "not_evaluated",
      "volatility_ratio": 0.814302566360948
    },
    {
      "candidate_id": "20261211-RB2701-RB2703-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-11",
      "contracts": [
        "RB2701",
        "RB2703"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "替代库、同规格同批次生产日期和运费。01至12/17最多4个交易日，无法覆盖新5日机制。",
      "signal": "unknown",
      "signal_evidence_refs": [
        "ANCHORS"
      ],
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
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
        "PAIR",
        "VENUE"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "两腿日期与均量已核，补同步盘口、深度与更早强制退出时间。",
          "evidence_refs": [
            "PAIR",
            "CAL",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "两腿日期与均量已核，补同步盘口、深度与更早强制退出时间。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "无事前经济锚。替代库、同规格同批次生产日期和运费。01至12/17最多4个交易日，无法覆盖新5日机制。 取得独立区间和修复机制后另行前瞻冻结。",
          "evidence_refs": [
            "ANCHORS",
            "PAIR",
            "ECON"
          ],
          "gap": {
            "kind": "definition",
            "owner": "research",
            "next_action": "无事前经济锚。替代库、同规格同批次生产日期和运费。01至12/17最多4个交易日，无法覆盖新5日机制。 取得独立区间和修复机制后另行前瞻冻结。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "新计划最多还有4个可持有交易日，容不下新的5–20交易日机制。无锚，未设目标。",
          "evidence_refs": [
            "CAL",
            "VENUE",
            "ANCHORS"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核双腿同步限价、滑点、裸腿时间上限、撤单及平裸腿预案、反向跳空与事件窗口。",
          "evidence_refs": [
            "VENUE",
            "EVENT"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "核双腿同步限价、滑点、裸腿时间上限、撤单及平裸腿预案、反向跳空与事件窗口。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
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
      },
      "signal_scope": "not_evaluated",
      "volatility_ratio": 1.3959536620504949
    },
    {
      "candidate_id": "20261211-SR2701-SR2705-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-11",
      "contracts": [
        "SR2701",
        "SR2705"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "核糖年度、质量、仓库及批次配月，计入双月仓储、利息及出入库。01至12/16最多3个交易日。",
      "signal": "unknown",
      "signal_evidence_refs": [
        "ANCHORS"
      ],
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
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
        "PAIR",
        "VENUE"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "两腿日期与均量已核，补同步盘口、深度与更早强制退出时间。",
          "evidence_refs": [
            "PAIR",
            "CAL",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "两腿日期与均量已核，补同步盘口、深度与更早强制退出时间。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "无事前经济锚。核糖年度、质量、仓库及批次配月，计入双月仓储、利息及出入库。01至12/16最多3个交易日。 取得独立区间和修复机制后另行前瞻冻结。",
          "evidence_refs": [
            "ANCHORS",
            "PAIR",
            "ECON"
          ],
          "gap": {
            "kind": "definition",
            "owner": "research",
            "next_action": "无事前经济锚。核糖年度、质量、仓库及批次配月，计入双月仓储、利息及出入库。01至12/16最多3个交易日。 取得独立区间和修复机制后另行前瞻冻结。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "新计划最多还有3个可持有交易日，容不下新的5–20交易日机制。无锚，未设目标。",
          "evidence_refs": [
            "CAL",
            "VENUE",
            "ANCHORS"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核双腿同步限价、滑点、裸腿时间上限、撤单及平裸腿预案、反向跳空与事件窗口。",
          "evidence_refs": [
            "VENUE",
            "EVENT"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "核双腿同步限价、滑点、裸腿时间上限、撤单及平裸腿预案、反向跳空与事件窗口。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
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
      },
      "signal_scope": "not_evaluated",
      "volatility_ratio": 1.4323621966916391
    },
    {
      "candidate_id": "20261211-MA2705-MA2709-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-11",
      "contracts": [
        "MA2705",
        "MA2709"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "09合约9月15日才上市，缺9月10、11、14日，58/61；20日均量7723.2手，未达一万。最早12/16收盘重新核61日和均量，再核跨期成本和到港。",
      "signal": "unknown",
      "signal_evidence_refs": [
        "ANCHORS"
      ],
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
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
        "PAIR",
        "VENUE"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "MA09二十日均量7723.2手不足一万，盘口另核。",
          "evidence_refs": [
            "PAIR",
            "CAL"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "无事前经济锚。09合约9月15日才上市，缺9月10、11、14日，58/61；20日均量7723.2手，未达一万。最早12/16收盘重新核61日和均量，再核跨期成本和到港。 取得独立区间和修复机制后另行前瞻冻结。",
          "evidence_refs": [
            "ANCHORS",
            "PAIR",
            "ECON"
          ],
          "gap": {
            "kind": "definition",
            "owner": "research",
            "next_action": "无事前经济锚。09合约9月15日才上市，缺9月10、11、14日，58/61；20日均量7723.2手，未达一万。最早12/16收盘重新核61日和均量，再核跨期成本和到港。 取得独立区间和修复机制后另行前瞻冻结。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "unknown",
          "details": "补足信号与经济锚，按经济失效设止损、近侧目标，计双腿成本及全区间最差净R。",
          "evidence_refs": [
            "ANCHORS"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "补足信号与经济锚，按经济失效设止损、近侧目标，计双腿成本及全区间最差净R。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核双腿同步限价、滑点、裸腿时间上限、撤单及平裸腿预案、反向跳空与事件窗口。",
          "evidence_refs": [
            "VENUE",
            "EVENT"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "核双腿同步限价、滑点、裸腿时间上限、撤单及平裸腿预案、反向跳空与事件窗口。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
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
        "G1"
      ],
      "unknown_checks": [
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "first_blocker": "G1",
      "only_blocker": null,
      "final_lots": null,
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "signal_scope": "not_evaluated",
      "volatility_ratio": null
    },
    {
      "candidate_id": "20261211-RB2703-RB2705-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-11",
      "contracts": [
        "RB2703",
        "RB2705"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "核可换批成本、生产日、库区、春季订单与区域价差，需独立5–20日收敛证据。",
      "signal": "unknown",
      "signal_evidence_refs": [
        "ANCHORS"
      ],
      "evaluated_at": "2026-12-13T01:11:58.715272+08:00",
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
        "PAIR",
        "VENUE"
      ],
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "两腿日期与均量已核，补同步盘口、深度与更早强制退出时间。",
          "evidence_refs": [
            "PAIR",
            "CAL",
            "VENUE"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "两腿日期与均量已核，补同步盘口、深度与更早强制退出时间。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "无事前经济锚。核可换批成本、生产日、库区、春季订单与区域价差，需独立5–20日收敛证据。 取得独立区间和修复机制后另行前瞻冻结。",
          "evidence_refs": [
            "ANCHORS",
            "PAIR",
            "ECON"
          ],
          "gap": {
            "kind": "definition",
            "owner": "research",
            "next_action": "无事前经济锚。核可换批成本、生产日、库区、春季订单与区域价差，需独立5–20日收敛证据。 取得独立区间和修复机制后另行前瞻冻结。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "unknown",
          "details": "补足信号与经济锚，按经济失效设止损、近侧目标，计双腿成本及全区间最差净R。",
          "evidence_refs": [
            "ANCHORS"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "补足信号与经济锚，按经济失效设止损、近侧目标，计双腿成本及全区间最差净R。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核双腿同步限价、滑点、裸腿时间上限、撤单及平裸腿预案、反向跳空与事件窗口。",
          "evidence_refs": [
            "VENUE",
            "EVENT"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "核双腿同步限价、滑点、裸腿时间上限、撤单及平裸腿预案、反向跳空与事件窗口。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日可追溯权益、持仓和有效止损、挂单、预留风险、实收保证金、费用、资金及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "补当日账户和绝对压力承受金额，按真实压力、执行与适用周末容量取严，运行size-v3。",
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
      },
      "signal_scope": "not_evaluated",
      "volatility_ratio": 1.115675653532909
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
          "candidate_id": "20261211-MA2701-MA2705-V-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261211-SR2701-SR2705-V-v3",
          "rule_id": "G1"
        }
      ],
      "recalculation": "completed",
      "classification": "inherited_reassessment_no_new_error"
    },
    {
      "withdrawn_evidence_id": "STALE-DATE",
      "reason": "撤回11/27作为上期五项存量复核行情日的用途。已逐件比对原登记并以12/04、12/11两端重核G1日历和G3窗口，参考退出另列。",
      "recalculation": "completed",
      "affected_checks": [
        {
          "candidate_id": "20261009-MA2701-trend-long-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261009-MA2701-trend-long-v3",
          "rule_id": "G3"
        },
        {
          "candidate_id": "20261015-M2701-trend-short-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261015-M2701-trend-short-v3",
          "rule_id": "G3"
        },
        {
          "candidate_id": "20261023-RB2701-trend-short-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261023-RB2701-trend-short-v3",
          "rule_id": "G3"
        },
        {
          "candidate_id": "20261113-SR2701-trend-short-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261113-SR2701-trend-short-v3",
          "rule_id": "G3"
        },
        {
          "candidate_id": "20261127-RB2701-trend-long-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261127-RB2701-trend-long-v3",
          "rule_id": "G3"
        }
      ]
    }
  ],
  "unresolved_items": [
    {
      "item": "豆粕盘中限额与当场风控、真实报价",
      "owner": "research",
      "due_at": "before_execution",
      "required_evidence": [],
      "resolution": "pending"
    },
    {
      "item": "账户持仓、挂单、退出成交及有效止损",
      "owner": "user",
      "due_at": "before_execution",
      "required_evidence": [],
      "resolution": "pending"
    },
    {
      "item": "核5组分月货权与可实现成本",
      "owner": "research",
      "due_at": "next_report",
      "required_evidence": [],
      "resolution": "pending"
    }
  ],
  "shadow_plans": [],
  "performance_status": "not_automated"
}
```
