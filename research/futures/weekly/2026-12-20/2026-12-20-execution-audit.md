# 期货执行审计 · 2026 年 12 月 20 日

**截至 12 月 18 日收盘，没有新增可执行方案。** 本期保留五个原登记，另复核一个未登记的历史触发。实际账户、成交、手数、收益与市场机会总数均未知。未执行交易。

## 覆盖与状态

|范围|已核|未核及处置|
|---|---|---|
|五品种配置和逐日主力|50 个合约日，1 次周中触发，49 次未触发。周五十张 T 均 no_signal。|仅价格筛选早停。五张 01 期限均已失败，见原案及期限表。|
|MA01–05、RB01–03、SR01–05|近月期限不足，G1、G3 失败。|无事前锚，G2 未评估。不同月份重做。|
|MA05–09、SR05–09、RB03–05|截至 18 日均满 61 根，前两对 09 均量未过 G1。|RB 需落实货龄、换批与区域成本。六对均 research_only。|
|全体|70 个合约日核公开参数。新方案通过 G1–G4 为 0，awaiting_account 及 ready 均为 0。|有已知失败兼必要未知的行列 incomplete，保留失败。实盘未知，未运行模拟空仓容量。|

## 周中触发为什么没有成案

RB2705 于 12/14 收 2938，低于原下沿 2954。当天成交缩量支持空方，减产去库和现货溢价构成反证。专项数据取得于 19:11:54，首次能确认的触发复核于 20:53:56，15 日 18:35:29 再核。v1.18.2 自动扫描当时只含 01。未登记计划，原 ID、登记和实际成交均空。局部检查不等于五品种日频覆盖。

理论带 2925–2951，初始止损为实际入场加 56 点，往返费用和滑点各预算 20 元/手，无固定目标。15、16 日分别按 3097、3088 的[上板压力复算](evidence/rb-stress.json)，最小 2.50、2.35 倍，减手不能消除单位压力否决。16 日日低 2952，原带已不可达。原 16 日截止不延长。只作历史诊断，未回填持仓或强造最晚持有日。

## 若确有存量敞口

|原信号|原价格与止损|复核行动|
|---|---|---|
|10/09 MA01 多，10/13 截止|3289–3387，参考 3338/3139|10/13 未到带内，参考路径 10/19 触及，11/06 及备选 11/09 时间界已过。核退出回单与周末无对冲风险。|
|10/15 M01 空，10/19 截止|未登记数值，10/16 越带取消|压榨恢复但区域去库。核实独立止损、期权到期后敞口与 18 日结算提保。|
|10/23 RB01 空，10/27 截止|3034–3050，参考 3047/3103|10/27 原报价不可达。11/20 或备选 11/23 均已过。需求走弱与减产并存，核实际时间退出。|
|11/13 SR01 空，11/17 截止|已失突破，无数值案|预报未等量转注册。核行权、提保后实仓和原有效止损。|
|11/27 RB01 多，12/01 截止|3076–3092，参考 3083/3020|原压力 2.51 倍。12/01 最高 3082。若有按原路径独立持仓，12/09 收盘算得 3051，下一时段生效，10 日低 3045 已穿。12/17 时间界亦过。|

参考价无法达到的备选只作反事实检查。按实际入场重算有效止损，以证伪、止损、时间及更早强制边界取严。仍有仓位先核为何未退出及剩余风险，按可成交条件处理，不允许因换月放宽。G5 需当日权益、资金、持仓、委托、实收和压力金额，G6 取全部适用硬容量的最小值。数据不全，全部为 null。

## 下次复核

12/21 复核 M01 规则换档、MA03 板幅及五张主力各自新通道，12/25 前复核 RB 期权相关敞口及 V 证据。上周 M 的日终限额解释和刷新子行日历标签已撤回，实际限额、各原截止和 G1/G3/G4/G6 影响见[变化判定](2026-12-20-change-decision.md)。[市场研究](2026-12-20-market-research.md)与[逐场证据](evidence/session-review.json)给出价格、公告和时点。结构检查使用环境 Python 运行 `scripts/validate_futures_audit.py --input research/futures/weekly/2026-12-20/2026-12-20-execution-audit.md`，退出 0，结果 valid，仅核结构。

```json
{
  "audit_schema_version": 3,
  "as_of_date": "2026-12-20",
  "research_mode": "public_data",
  "assessment_scope": "current_framework",
  "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
  "execution_permission": "not_evaluated",
  "framework": {
    "path": "framework/futures_framework.md",
    "version": "v3.0",
    "revision": "ebeccb3a43a464b21cadadab10f8d499d1d4c268",
    "sha256_full": "8ea29f7b1e3c24fc06d7feb8bddcd2233b0c1b708c1dabe52a8612d783ea0d2e"
  },
  "snapshot": {
    "market_trade_date": "2026-12-18",
    "market_captured_at": "2026-12-20T00:57:13.019542+08:00",
    "source_artifacts": [
      "research/futures/refresh/2026-12-20/2026-12-20-signal-refresh-r2.json",
      "research/futures/snapshots/2026-12-20-data-snapshot.txt",
      "research/futures/weekly/2026-12-20/evidence/independent.json",
      "research/futures/weekly/2026-12-20/evidence/contract-days.json",
      "research/futures/weekly/2026-12-20/evidence/validation.json"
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
      "五个原登记",
      "一次未登记盘后触发",
      "25个配置和25个映射合约日",
      "六对30个对日",
      "70个公开参数合约日"
    ],
    "missing_scope": [
      "日内首次发现的完整历史",
      "可成交报价、真实账户与成交",
      "DCE逐日原表和独立日终行",
      "V经济区间与收敛机制"
    ],
    "research_only_scope": [
      "MA/RB/SR有序月差"
    ],
    "total_executable_opportunities": null,
    "historical_trade_performance": "unavailable",
    "current_registered_new_plans": 0,
    "observed_historical_breakout_bars": 1
  },
  "evidence": [
    {
      "evidence_id": "BASE",
      "metric": "五个原登记",
      "value": "原始时钟、计划和压力复核",
      "unit": "见指标及来源",
      "observation_date": "2026-12-13",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/2026-12-13-execution-audit.md",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "historical"
    },
    {
      "evidence_id": "SHARED",
      "metric": "接续原件",
      "value": "28 份范围与38组纠错，M登记冲突按同日r2裁决",
      "unit": "见指标及来源",
      "observation_date": "2026-12-20",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/continuity-review.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "CLOCK",
      "metric": "独立核原期限和跟踪退出",
      "value": "五案已过期，条件路径不证明成交",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/existing-review.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "DATE",
      "metric": "交易日历与期限",
      "value": "三所实际日历，五张01期限不足",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/terms.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "SESSION",
      "metric": "逐日观察和历史纠错",
      "value": "独立RB复核及大商所盘中行",
      "unit": "见指标及来源",
      "observation_date": "2026-12-20",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/session-review.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "VENUE",
      "metric": "公开风控",
      "value": "45郑州和15上海原表，10大连多表",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/public-risk-exchange-checks.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "DAILY",
      "metric": "同月价格与量",
      "value": "70个合约日",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/contract-days.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "EVENT",
      "metric": "事件、公告、经济反证",
      "value": "分月提保和交割规则，真实账户未知",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/public-readings.md",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "ECON",
      "metric": "周度产业",
      "value": "豆粕压榨回升与东北去库，螺纹减产去库且表需下降，甲醇港库下降，白糖注册持平，棉花注册增加",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/public-readings.md",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "各自同源统计口径",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "STRESS",
      "metric": "12/14 原信号两日压力",
      "value": "最优仍为2.50、2.35",
      "unit": "见指标及来源",
      "observation_date": "2026-12-16",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/rb-stress.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PAIR",
      "metric": "有序对",
      "value": "30个对日，末根六组各61根",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/ordered-pairs.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "ANCHOR",
      "metric": "锚复核",
      "value": "六对无合格事前锚，无可撤回锚",
      "unit": "见指标及来源",
      "observation_date": "2026-12-20",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/anchors/2026-12-20/2026-12-20-anchors.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "DCE-OLD",
      "metric": "撤回旧限额用途",
      "value": "M01 12/09–11 表列68177、65325、59647作为独立日终",
      "unit": "见指标及来源",
      "observation_date": "2026-12-11",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-13/2026-12-13-market-research.md",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_execution",
      "quality": "invalid",
      "time_scope": "historical"
    },
    {
      "evidence_id": "LABEL-OLD",
      "metric": "撤回旧标签用途",
      "value": "四个计划子行的SSE文字作为本次日期来源",
      "unit": "见指标及来源",
      "observation_date": "2026-12-20",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/refresh/2026-12-20/2026-12-20-signal-refresh-r2.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_execution",
      "quality": "invalid",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-CF2701",
      "metric": "收盘相对此前20日区间",
      "value": "CF2701 低界 15325 ≤ 收盘 15725 ≤ 高界 15795。",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/contract-days.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-CF2705",
      "metric": "收盘相对此前20日区间",
      "value": "CF2705 低界 14890 ≤ 收盘 15340 ≤ 高界 15465。",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/contract-days.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-M2701",
      "metric": "收盘相对此前20日区间",
      "value": "M2701 低界 3048 ≤ 收盘 3112 ≤ 高界 3254。",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/contract-days.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-M2705",
      "metric": "收盘相对此前20日区间",
      "value": "M2705 低界 2792 ≤ 收盘 2902 ≤ 高界 2950。",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/contract-days.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-MA2701",
      "metric": "收盘相对此前20日区间",
      "value": "MA2701 低界 2955 ≤ 收盘 3409 ≤ 高界 3484。",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/contract-days.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-MA2703",
      "metric": "收盘相对此前20日区间",
      "value": "MA2703 低界 2727 ≤ 收盘 3226 ≤ 高界 3255。",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/contract-days.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-RB2701",
      "metric": "收盘相对此前20日区间",
      "value": "RB2701 低界 2980 ≤ 收盘 3029 ≤ 高界 3097。",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/contract-days.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-RB2705",
      "metric": "收盘相对此前20日区间",
      "value": "RB2705 低界 2930 ≤ 收盘 2947 ≤ 高界 3072。",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/contract-days.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-SR2701",
      "metric": "收盘相对此前20日区间",
      "value": "SR2701 低界 5007 ≤ 收盘 5142 ≤ 高界 5248。",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/contract-days.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "PRICE-SR2705",
      "metric": "收盘相对此前20日区间",
      "value": "SR2705 低界 5058 ≤ 收盘 5196 ≤ 高界 5278。",
      "unit": "见指标及来源",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-20T01:11:32.865197+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/evidence/contract-days.json",
      "original_source": "本周复核摘录，published_at 为形成时间。原发布者与时间依所引原料和 public-readings。",
      "price_basis": "同一真实合约，价格元/吨，手数按具体场次",
      "comparison_basis": "同合约前期或原登记，产业事实按同口径比较",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    }
  ],
  "candidates": [
    {
      "candidate_id": "20261009-MA2701-trend-long-v3",
      "opportunity_id": "20261011-observe-MA2701-trend-long-v3",
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "MA2701"
      ],
      "strategy": "trend",
      "direction": "long",
      "signal": "triggered",
      "signal_evidence_refs": [
        "BASE",
        "SHARED"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原案已失效，真实持仓、退出与可成交性仍待核。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "原月合约已过20261216期限边界，12/18后仅余18个交易日。",
          "evidence_refs": [
            "DATE",
            "CLOCK",
            "DAILY"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "10/12参考3338的3139于10/19触及，备选10/13未达带，11/06及备选11/09时间界已过。去库与低MTO并存。核提保后风险和无对冲周末单仓上限。 若有实盘，核当初对应经济逻辑与当前反证，不能沿用历史通过。",
          "evidence_refs": [
            "ECON",
            "BASE",
            "EVENT",
            "CLOCK"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "10/12参考3338的3139于10/19触及，备选10/13未达带，11/06及备选11/09时间界已过。去库与低MTO并存。核提保后风险和无对冲周末单仓上限。 若有实盘，核当初对应经济逻辑与当前反证，不能沿用历史通过。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "原入场截止2026-10-13，不重启。10/12参考3338的3139于10/19触及，备选10/13未达带，11/06及备选11/09时间界已过。去库与低MTO并存。核提保后风险和无对冲周末单仓上限。",
          "evidence_refs": [
            "CLOCK",
            "BASE",
            "SHARED"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "若有实际敞口，复核当前场次、盘口、提保后退出及压力，不能沿旧场次限额。",
          "evidence_refs": [
            "EVENT",
            "VENUE",
            "SESSION"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "若有实际敞口，复核当前场次、盘口、提保后退出及压力，不能沿旧场次限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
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
      "evidence_refs": [
        "BASE",
        "CLOCK",
        "DAILY",
        "DATE",
        "ECON",
        "EVENT",
        "SESSION",
        "SHARED",
        "VENUE"
      ],
      "all_blockers": [
        "G1",
        "G3"
      ],
      "first_blocker": "G1",
      "only_blocker": false,
      "unknown_checks": [
        "G2",
        "G4",
        "G5",
        "G6"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "registered_at": "2026-10-11T18:14:54+08:00",
      "signal_scope": "original_signal_only",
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
      "entry_window_state": "expired",
      "holding_review": "10/12参考3338的3139于10/19触及，备选10/13未达带，11/06及备选11/09时间界已过。去库与低MTO并存。核提保后风险和无对冲周末单仓上限。",
      "diagnostic_evidence_refs": [
        "LABEL-OLD"
      ]
    },
    {
      "candidate_id": "20261015-M2701-trend-short-v3",
      "opportunity_id": "20261015-observe-M2701-trend-short-v3",
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "M2701"
      ],
      "strategy": "trend",
      "direction": "short",
      "signal": "triggered",
      "signal_evidence_refs": [
        "BASE",
        "SHARED"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原案已失效，真实持仓、退出与可成交性仍待核。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "原月合约已过20261217期限边界，12/18后仅余19个交易日。",
          "evidence_refs": [
            "DATE",
            "CLOCK",
            "DAILY"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "10/16越带取消，原案无数值止损。压榨恢复但东北去库，复核行权、12/18提保及第15场换档。 若有实盘，核当初对应经济逻辑与当前反证，不能沿用历史通过。",
          "evidence_refs": [
            "ECON",
            "BASE",
            "EVENT",
            "CLOCK"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "10/16越带取消，原案无数值止损。压榨恢复但东北去库，复核行权、12/18提保及第15场换档。 若有实盘，核当初对应经济逻辑与当前反证，不能沿用历史通过。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "原入场截止2026-10-19，不重启。10/16越带取消，原案无数值止损。压榨恢复但东北去库，复核行权、12/18提保及第15场换档。",
          "evidence_refs": [
            "CLOCK",
            "BASE",
            "SHARED"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "若有实际敞口，复核当前场次、盘口、提保后退出及压力，不能沿旧场次限额。",
          "evidence_refs": [
            "EVENT",
            "VENUE",
            "SESSION"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "若有实际敞口，复核当前场次、盘口、提保后退出及压力，不能沿旧场次限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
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
      "evidence_refs": [
        "BASE",
        "CLOCK",
        "DAILY",
        "DATE",
        "ECON",
        "EVENT",
        "SESSION",
        "SHARED",
        "VENUE"
      ],
      "all_blockers": [
        "G1",
        "G3"
      ],
      "first_blocker": "G1",
      "only_blocker": false,
      "unknown_checks": [
        "G2",
        "G4",
        "G5",
        "G6"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "registered_at": "2026-10-15T19:30:56+08:00",
      "signal_scope": "original_signal_only",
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
      "entry_window_state": "cancelled_and_expired",
      "holding_review": "10/16越带取消，原案无数值止损。压榨恢复但东北去库，复核行权、12/18提保及第15场换档。",
      "diagnostic_evidence_refs": [
        "DCE-OLD"
      ]
    },
    {
      "candidate_id": "20261023-RB2701-trend-short-v3",
      "opportunity_id": "20261025-observe-RB2701-trend-short-v3",
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "RB2701"
      ],
      "strategy": "trend",
      "direction": "short",
      "signal": "triggered",
      "signal_evidence_refs": [
        "BASE",
        "SHARED"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原案已失效，真实持仓、退出与可成交性仍待核。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "原月合约已过20261217期限边界，12/18后仅余19个交易日。",
          "evidence_refs": [
            "DATE",
            "CLOCK",
            "DAILY"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "10/26参考3047对应3103，原路径最迟11/20时间退出。备选日原价未到，交集3034–3044，11/23界已过。表需降但减产去库，核交割及限仓。 若有实盘，核当初对应经济逻辑与当前反证，不能沿用历史通过。",
          "evidence_refs": [
            "ECON",
            "BASE",
            "EVENT",
            "CLOCK"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "10/26参考3047对应3103，原路径最迟11/20时间退出。备选日原价未到，交集3034–3044，11/23界已过。表需降但减产去库，核交割及限仓。 若有实盘，核当初对应经济逻辑与当前反证，不能沿用历史通过。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "原入场截止2026-10-27，不重启。10/26参考3047对应3103，原路径最迟11/20时间退出。备选日原价未到，交集3034–3044，11/23界已过。表需降但减产去库，核交割及限仓。",
          "evidence_refs": [
            "CLOCK",
            "BASE",
            "SHARED"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "若有实际敞口，复核当前场次、盘口、提保后退出及压力，不能沿旧场次限额。",
          "evidence_refs": [
            "EVENT",
            "VENUE",
            "SESSION"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "若有实际敞口，复核当前场次、盘口、提保后退出及压力，不能沿旧场次限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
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
      "evidence_refs": [
        "BASE",
        "CLOCK",
        "DAILY",
        "DATE",
        "ECON",
        "EVENT",
        "SESSION",
        "SHARED",
        "VENUE"
      ],
      "all_blockers": [
        "G1",
        "G3"
      ],
      "first_blocker": "G1",
      "only_blocker": false,
      "unknown_checks": [
        "G2",
        "G4",
        "G5",
        "G6"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "registered_at": "2026-10-25T01:06:50.045735+08:00",
      "signal_scope": "original_signal_only",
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
      "entry_window_state": "expired",
      "holding_review": "10/26参考3047对应3103，原路径最迟11/20时间退出。备选日原价未到，交集3034–3044，11/23界已过。表需降但减产去库，核交割及限仓。",
      "diagnostic_evidence_refs": [
        "LABEL-OLD"
      ]
    },
    {
      "candidate_id": "20261113-SR2701-trend-short-v3",
      "opportunity_id": "20261113-observe-SR2701-trend-short-v3",
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "SR2701"
      ],
      "strategy": "trend",
      "direction": "short",
      "signal": "triggered",
      "signal_evidence_refs": [
        "BASE",
        "SHARED"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原案已失效，真实持仓、退出与可成交性仍待核。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "原月合约已过20261216期限边界，12/18后仅余18个交易日。",
          "evidence_refs": [
            "DATE",
            "CLOCK",
            "DAILY"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "登记时已失突破，未形成数值止损。预报增但仓单未增。查12/11行权风险与15日提保后敞口。 若有实盘，核当初对应经济逻辑与当前反证，不能沿用历史通过。",
          "evidence_refs": [
            "ECON",
            "BASE",
            "EVENT",
            "CLOCK"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "登记时已失突破，未形成数值止损。预报增但仓单未增。查12/11行权风险与15日提保后敞口。 若有实盘，核当初对应经济逻辑与当前反证，不能沿用历史通过。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "原入场截止2026-11-17，不重启。登记时已失突破，未形成数值止损。预报增但仓单未增。查12/11行权风险与15日提保后敞口。",
          "evidence_refs": [
            "CLOCK",
            "BASE",
            "SHARED"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "若有实际敞口，复核当前场次、盘口、提保后退出及压力，不能沿旧场次限额。",
          "evidence_refs": [
            "EVENT",
            "VENUE",
            "SESSION"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "若有实际敞口，复核当前场次、盘口、提保后退出及压力，不能沿旧场次限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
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
      "evidence_refs": [
        "BASE",
        "CLOCK",
        "DAILY",
        "DATE",
        "ECON",
        "EVENT",
        "SESSION",
        "SHARED",
        "VENUE"
      ],
      "all_blockers": [
        "G1",
        "G3"
      ],
      "first_blocker": "G1",
      "only_blocker": false,
      "unknown_checks": [
        "G2",
        "G4",
        "G5",
        "G6"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "registered_at": "2026-11-15T01:17:47.773776+08:00",
      "signal_scope": "original_signal_only",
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
      "entry_window_state": "cancelled_quote_lost_breakout_and_expired",
      "holding_review": "登记时已失突破，未形成数值止损。预报增但仓单未增。查12/11行权风险与15日提保后敞口。",
      "diagnostic_evidence_refs": [
        "LABEL-OLD"
      ]
    },
    {
      "candidate_id": "20261127-RB2701-trend-long-v3",
      "opportunity_id": "20261127-observe-RB2701-trend-long-v3",
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "RB2701"
      ],
      "strategy": "trend",
      "direction": "long",
      "signal": "triggered",
      "signal_evidence_refs": [
        "BASE",
        "SHARED"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原案已失效，真实持仓、退出与可成交性仍待核。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "原月合约已过20261217期限边界，12/18后仅余19个交易日。",
          "evidence_refs": [
            "DATE",
            "CLOCK",
            "DAILY"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "原压力1680/670超限。12/01参考3083未到。若有同路径仓，12/10低3045穿前收生效3051，12/17界已过。需求降与厂库去化相抵，查跳价未退出和25日期权敞口。 若有实盘，核当初对应经济逻辑与当前反证，不能沿用历史通过。",
          "evidence_refs": [
            "ECON",
            "BASE",
            "EVENT",
            "CLOCK"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "原压力1680/670超限。12/01参考3083未到。若有同路径仓，12/10低3045穿前收生效3051，12/17界已过。需求降与厂库去化相抵，查跳价未退出和25日期权敞口。 若有实盘，核当初对应经济逻辑与当前反证，不能沿用历史通过。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "原入场截止2026-12-01，不重启。原压力1680/670超限。12/01参考3083未到。若有同路径仓，12/10低3045穿前收生效3051，12/17界已过。需求降与厂库去化相抵，查跳价未退出和25日期权敞口。",
          "evidence_refs": [
            "CLOCK",
            "BASE",
            "SHARED"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "fail",
          "details": "原压力2.51超过2.0。若有独立持仓另核实盘报价、可退出性。",
          "evidence_refs": [
            "BASE",
            "EVENT",
            "VENUE"
          ]
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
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
      "evidence_refs": [
        "BASE",
        "CLOCK",
        "DAILY",
        "DATE",
        "ECON",
        "EVENT",
        "SHARED",
        "VENUE"
      ],
      "all_blockers": [
        "G1",
        "G3",
        "G4"
      ],
      "first_blocker": "G1",
      "only_blocker": false,
      "unknown_checks": [
        "G2",
        "G5",
        "G6"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "registered_at": "2026-11-29T01:10:52.509006+08:00",
      "signal_scope": "original_signal_only",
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
      "entry_window_state": "do_not_enter_stress_limit_and_expired",
      "holding_review": "原压力1680/670超限。12/01参考3083未到。若有同路径仓，12/10低3045穿前收生效3051，12/17界已过。需求降与厂库去化相抵，查跳价未退出和25日期权敞口。",
      "diagnostic_evidence_refs": [
        "LABEL-OLD"
      ]
    },
    {
      "candidate_id": "20261214-RB2705-trend-short-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "RB2705"
      ],
      "strategy": "trend",
      "direction": "short",
      "signal": "triggered",
      "signal_evidence_refs": [
        "SESSION",
        "DAILY"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "历史价格触发，未登记，压力失败且过期。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "月限及均量满足，未取得完整可交易场次双边深度与更早经纪商限制。",
          "evidence_refs": [
            "DATE",
            "DAILY"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "月限及均量满足，未取得完整可交易场次双边深度与更早经纪商限制。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "pass",
          "details": "只核14日当时的方向与经济最低依据，2938跌破2954，建材成交缩量，减产、去库和贴水为反证。",
          "evidence_refs": [
            "DAILY",
            "ECON",
            "SESSION"
          ]
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "原15、16日两场日期窗已过，16日日低2952高于2951。未登记，不能补填。",
          "evidence_refs": [
            "DAILY",
            "SESSION",
            "DATE"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "fail",
          "details": "27档按两日上板退出，最优2.50与2.35均超2.0，实际成交和盘口未知。",
          "evidence_refs": [
            "VENUE",
            "STRESS"
          ]
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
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
      "evidence_refs": [
        "DAILY",
        "DATE",
        "ECON",
        "SESSION",
        "STRESS",
        "VENUE"
      ],
      "all_blockers": [
        "G3",
        "G4"
      ],
      "first_blocker": "G3",
      "only_blocker": false,
      "unknown_checks": [
        "G1",
        "G5",
        "G6"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "signal_scope": "expired_unregistered_observation",
      "signal_date": "2026-12-14",
      "valid_until": "2026-12-16",
      "registered_at": null,
      "first_documented_evaluation": "2026-12-14T20:53:56.127421+08:00",
      "reviewed_again_at": "2026-12-15T18:35:29.874049+08:00",
      "plan": null
    },
    {
      "candidate_id": "20261218-CF2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "CF2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-CF2701"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅61根完整日线价格判断。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "CF2701 低界 15325 ≤ 收盘 15725 ≤ 高界 15795。价格早停。",
          "evidence_refs": [
            "PRICE-CF2701"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE-CF2701"
      ],
      "all_blockers": [
        "G2"
      ],
      "first_blocker": "G2",
      "only_blocker": null,
      "unknown_checks": [],
      "status": "no_signal",
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "mapped": false,
      "configured": true
    },
    {
      "candidate_id": "20261218-CF2705-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "CF2705"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-CF2705"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅61根完整日线价格判断。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "CF2705 低界 14890 ≤ 收盘 15340 ≤ 高界 15465。价格早停。",
          "evidence_refs": [
            "PRICE-CF2705"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE-CF2705"
      ],
      "all_blockers": [
        "G2"
      ],
      "first_blocker": "G2",
      "only_blocker": null,
      "unknown_checks": [],
      "status": "no_signal",
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "mapped": true,
      "configured": false
    },
    {
      "candidate_id": "20261218-M2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "M2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-M2701"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅61根完整日线价格判断。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "M2701 低界 3048 ≤ 收盘 3112 ≤ 高界 3254。价格早停。",
          "evidence_refs": [
            "PRICE-M2701"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE-M2701"
      ],
      "all_blockers": [
        "G2"
      ],
      "first_blocker": "G2",
      "only_blocker": null,
      "unknown_checks": [],
      "status": "no_signal",
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "mapped": false,
      "configured": true
    },
    {
      "candidate_id": "20261218-M2705-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "M2705"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-M2705"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅61根完整日线价格判断。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "M2705 低界 2792 ≤ 收盘 2902 ≤ 高界 2950。价格早停。",
          "evidence_refs": [
            "PRICE-M2705"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE-M2705"
      ],
      "all_blockers": [
        "G2"
      ],
      "first_blocker": "G2",
      "only_blocker": null,
      "unknown_checks": [],
      "status": "no_signal",
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "mapped": true,
      "configured": false
    },
    {
      "candidate_id": "20261218-MA2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "MA2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-MA2701"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅61根完整日线价格判断。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "MA2701 低界 2955 ≤ 收盘 3409 ≤ 高界 3484。价格早停。",
          "evidence_refs": [
            "PRICE-MA2701"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE-MA2701"
      ],
      "all_blockers": [
        "G2"
      ],
      "first_blocker": "G2",
      "only_blocker": null,
      "unknown_checks": [],
      "status": "no_signal",
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "mapped": false,
      "configured": true
    },
    {
      "candidate_id": "20261218-MA2703-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "MA2703"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-MA2703"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅61根完整日线价格判断。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "MA2703 低界 2727 ≤ 收盘 3226 ≤ 高界 3255。价格早停。",
          "evidence_refs": [
            "PRICE-MA2703"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE-MA2703"
      ],
      "all_blockers": [
        "G2"
      ],
      "first_blocker": "G2",
      "only_blocker": null,
      "unknown_checks": [],
      "status": "no_signal",
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "mapped": true,
      "configured": false
    },
    {
      "candidate_id": "20261218-RB2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "RB2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-RB2701"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅61根完整日线价格判断。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "RB2701 低界 2980 ≤ 收盘 3029 ≤ 高界 3097。价格早停。",
          "evidence_refs": [
            "PRICE-RB2701"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE-RB2701"
      ],
      "all_blockers": [
        "G2"
      ],
      "first_blocker": "G2",
      "only_blocker": null,
      "unknown_checks": [],
      "status": "no_signal",
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "mapped": false,
      "configured": true
    },
    {
      "candidate_id": "20261218-RB2705-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "RB2705"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-RB2705"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅61根完整日线价格判断。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "RB2705 低界 2930 ≤ 收盘 2947 ≤ 高界 3072。价格早停。",
          "evidence_refs": [
            "PRICE-RB2705"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE-RB2705"
      ],
      "all_blockers": [
        "G2"
      ],
      "first_blocker": "G2",
      "only_blocker": null,
      "unknown_checks": [],
      "status": "no_signal",
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "mapped": true,
      "configured": false
    },
    {
      "candidate_id": "20261218-SR2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "SR2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-SR2701"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅61根完整日线价格判断。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "SR2701 低界 5007 ≤ 收盘 5142 ≤ 高界 5248。价格早停。",
          "evidence_refs": [
            "PRICE-SR2701"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE-SR2701"
      ],
      "all_blockers": [
        "G2"
      ],
      "first_blocker": "G2",
      "only_blocker": null,
      "unknown_checks": [],
      "status": "no_signal",
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "mapped": false,
      "configured": true
    },
    {
      "candidate_id": "20261218-SR2705-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "SR2705"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE-SR2705"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅61根完整日线价格判断。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "SR2705 低界 5058 ≤ 收盘 5196 ≤ 高界 5278。价格早停。",
          "evidence_refs": [
            "PRICE-SR2705"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE-SR2705"
      ],
      "all_blockers": [
        "G2"
      ],
      "first_blocker": "G2",
      "only_blocker": null,
      "unknown_checks": [],
      "status": "no_signal",
      "not_evaluated_after_no_signal": [
        "G1",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "mapped": true,
      "configured": false
    },
    {
      "candidate_id": "20261218-MA2701-MA2705-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "MA2701",
        "MA2705"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "signal": "unknown",
      "signal_evidence_refs": [
        "ANCHOR"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "01已越期限，不能使用。按新月份重核可流通货权、港口装卸和注销。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "近腿已越20日边界。",
          "evidence_refs": [
            "DATE",
            "PAIR",
            "DAILY"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "缺信号形成前合格经济锚。01已越期限，不能使用。按新月份重核可流通货权、港口装卸和注销。",
          "evidence_refs": [
            "ANCHOR",
            "PAIR",
            "ECON"
          ],
          "gap": {
            "kind": "definition",
            "owner": "research",
            "next_action": "缺信号形成前合格经济锚。01已越期限，不能使用。按新月份重核可流通货权、港口装卸和注销。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "近月无法容纳5–20日修复期。",
          "evidence_refs": [
            "ANCHOR",
            "DATE"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核两腿同步限价、费用和滑点上限、裸腿时限、撤单及压力退出。",
          "evidence_refs": [
            "VENUE",
            "EVENT"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "核两腿同步限价、费用和滑点上限、裸腿时限、撤单及压力退出。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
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
      "evidence_refs": [
        "ANCHOR",
        "DAILY",
        "DATE",
        "ECON",
        "EVENT",
        "PAIR",
        "VENUE"
      ],
      "all_blockers": [
        "G1",
        "G3"
      ],
      "first_blocker": "G1",
      "only_blocker": false,
      "unknown_checks": [
        "G2",
        "G4",
        "G5",
        "G6"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "signal_scope": "not_evaluated",
      "volatility_ratio": 0.9440097446511854
    },
    {
      "candidate_id": "20261218-RB2701-RB2703-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "RB2701",
        "RB2703"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "signal": "unknown",
      "signal_evidence_refs": [
        "ANCHOR"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "01已越期限，不能使用。核可交割生产批次与新月份仓库。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "近腿已越20日边界。",
          "evidence_refs": [
            "DATE",
            "PAIR",
            "DAILY"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "缺信号形成前合格经济锚。01已越期限，不能使用。核可交割生产批次与新月份仓库。",
          "evidence_refs": [
            "ANCHOR",
            "PAIR",
            "ECON"
          ],
          "gap": {
            "kind": "definition",
            "owner": "research",
            "next_action": "缺信号形成前合格经济锚。01已越期限，不能使用。核可交割生产批次与新月份仓库。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "近月无法容纳5–20日修复期。",
          "evidence_refs": [
            "ANCHOR",
            "DATE"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核两腿同步限价、费用和滑点上限、裸腿时限、撤单及压力退出。",
          "evidence_refs": [
            "VENUE",
            "EVENT"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "核两腿同步限价、费用和滑点上限、裸腿时限、撤单及压力退出。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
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
      "evidence_refs": [
        "ANCHOR",
        "DAILY",
        "DATE",
        "ECON",
        "EVENT",
        "PAIR",
        "VENUE"
      ],
      "all_blockers": [
        "G1",
        "G3"
      ],
      "first_blocker": "G1",
      "only_blocker": false,
      "unknown_checks": [
        "G2",
        "G4",
        "G5",
        "G6"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "signal_scope": "not_evaluated",
      "volatility_ratio": 1.4602570708918738
    },
    {
      "candidate_id": "20261218-SR2701-SR2705-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "SR2701",
        "SR2705"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "signal": "unknown",
      "signal_evidence_refs": [
        "ANCHOR"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "01已越期限，不能使用。核新糖分级、预报兑现率与月间可替代性。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "近腿已越20日边界。",
          "evidence_refs": [
            "DATE",
            "PAIR",
            "DAILY"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "缺信号形成前合格经济锚。01已越期限，不能使用。核新糖分级、预报兑现率与月间可替代性。",
          "evidence_refs": [
            "ANCHOR",
            "PAIR",
            "ECON"
          ],
          "gap": {
            "kind": "definition",
            "owner": "research",
            "next_action": "缺信号形成前合格经济锚。01已越期限，不能使用。核新糖分级、预报兑现率与月间可替代性。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "近月无法容纳5–20日修复期。",
          "evidence_refs": [
            "ANCHOR",
            "DATE"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核两腿同步限价、费用和滑点上限、裸腿时限、撤单及压力退出。",
          "evidence_refs": [
            "VENUE",
            "EVENT"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "核两腿同步限价、费用和滑点上限、裸腿时限、撤单及压力退出。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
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
      "evidence_refs": [
        "ANCHOR",
        "DAILY",
        "DATE",
        "ECON",
        "EVENT",
        "PAIR",
        "VENUE"
      ],
      "all_blockers": [
        "G1",
        "G3"
      ],
      "first_blocker": "G1",
      "only_blocker": false,
      "unknown_checks": [
        "G2",
        "G4",
        "G5",
        "G6"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "signal_scope": "not_evaluated",
      "volatility_ratio": 1.4086785566082047
    },
    {
      "candidate_id": "20261218-SR2705-SR2709-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "SR2705",
        "SR2709"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "signal": "unknown",
      "signal_evidence_refs": [
        "ANCHOR"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "09均量9701.8手不足，核适用细则、糖年度、地区与新糖销售速度。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "远腿20日均量不足万手。",
          "evidence_refs": [
            "DATE",
            "PAIR",
            "DAILY"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "缺信号形成前合格经济锚。09均量9701.8手不足，核适用细则、糖年度、地区与新糖销售速度。",
          "evidence_refs": [
            "ANCHOR",
            "PAIR",
            "ECON"
          ],
          "gap": {
            "kind": "definition",
            "owner": "research",
            "next_action": "缺信号形成前合格经济锚。09均量9701.8手不足，核适用细则、糖年度、地区与新糖销售速度。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "unknown",
          "details": "取得经济区间后，核独立失效价、近边目标、全带净R及期限。",
          "evidence_refs": [
            "ANCHOR",
            "DATE"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "取得经济区间后，核独立失效价、近边目标、全带净R及期限。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核两腿同步限价、费用和滑点上限、裸腿时限、撤单及压力退出。",
          "evidence_refs": [
            "VENUE",
            "EVENT"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "核两腿同步限价、费用和滑点上限、裸腿时限、撤单及压力退出。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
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
      "evidence_refs": [
        "ANCHOR",
        "DAILY",
        "DATE",
        "ECON",
        "EVENT",
        "PAIR",
        "VENUE"
      ],
      "all_blockers": [
        "G1"
      ],
      "first_blocker": "G1",
      "only_blocker": null,
      "unknown_checks": [
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "signal_scope": "not_evaluated",
      "volatility_ratio": 1.2753246720152067
    },
    {
      "candidate_id": "20261218-MA2705-MA2709-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "MA2705",
        "MA2709"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "signal": "unknown",
      "signal_evidence_refs": [
        "ANCHOR"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "09均量9341.05手不足，补适用月份注销和再注册成本、进口货权与资金报价。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "远腿20日均量不足万手。",
          "evidence_refs": [
            "DATE",
            "PAIR",
            "DAILY"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "缺信号形成前合格经济锚。09均量9341.05手不足，补适用月份注销和再注册成本、进口货权与资金报价。",
          "evidence_refs": [
            "ANCHOR",
            "PAIR",
            "ECON"
          ],
          "gap": {
            "kind": "definition",
            "owner": "research",
            "next_action": "缺信号形成前合格经济锚。09均量9341.05手不足，补适用月份注销和再注册成本、进口货权与资金报价。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "unknown",
          "details": "取得经济区间后，核独立失效价、近边目标、全带净R及期限。",
          "evidence_refs": [
            "ANCHOR",
            "DATE"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "取得经济区间后，核独立失效价、近边目标、全带净R及期限。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核两腿同步限价、费用和滑点上限、裸腿时限、撤单及压力退出。",
          "evidence_refs": [
            "VENUE",
            "EVENT"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "核两腿同步限价、费用和滑点上限、裸腿时限、撤单及压力退出。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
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
      "evidence_refs": [
        "ANCHOR",
        "DAILY",
        "DATE",
        "ECON",
        "EVENT",
        "PAIR",
        "VENUE"
      ],
      "all_blockers": [
        "G1"
      ],
      "first_blocker": "G1",
      "only_blocker": null,
      "unknown_checks": [
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "signal_scope": "not_evaluated",
      "volatility_ratio": 0.8520246268665624
    },
    {
      "candidate_id": "20261218-RB2703-RB2705-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-18",
      "evaluated_at": "2026-12-20T01:11:32.865197+08:00",
      "contracts": [
        "RB2703",
        "RB2705"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "signal": "unknown",
      "signal_evidence_refs": [
        "ANCHOR"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "两腿均量通过，仍缺换批实价、区域运费、仓单生产日、冬储与春季订单差，不能把26元/吨当修复空间。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "unknown",
          "details": "月限和均量满足，核同步盘口深度、交割库与更早退出边界。",
          "evidence_refs": [
            "DATE",
            "PAIR",
            "DAILY"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "月限和均量满足，核同步盘口深度、交割库与更早退出边界。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "缺信号形成前合格经济锚。两腿均量通过，仍缺换批实价、区域运费、仓单生产日、冬储与春季订单差，不能把26元/吨当修复空间。",
          "evidence_refs": [
            "ANCHOR",
            "PAIR",
            "ECON"
          ],
          "gap": {
            "kind": "definition",
            "owner": "research",
            "next_action": "缺信号形成前合格经济锚。两腿均量通过，仍缺换批实价、区域运费、仓单生产日、冬储与春季订单差，不能把26元/吨当修复空间。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "unknown",
          "details": "取得经济区间后，核独立失效价、近边目标、全带净R及期限。",
          "evidence_refs": [
            "ANCHOR",
            "DATE"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "取得经济区间后，核独立失效价、近边目标、全带净R及期限。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核两腿同步限价、费用和滑点上限、裸腿时限、撤单及压力退出。",
          "evidence_refs": [
            "VENUE",
            "EVENT"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "核两腿同步限价、费用和滑点上限、裸腿时限、撤单及压力退出。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "提供当日真实权益、资金、持仓、挂单、有效止损和经纪商实收及限额。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得真实占用、未撤单、个人限额和压力承受金额后，由研究方按所有容量取严。",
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
      "evidence_refs": [
        "ANCHOR",
        "DAILY",
        "DATE",
        "ECON",
        "EVENT",
        "PAIR",
        "VENUE"
      ],
      "all_blockers": [],
      "first_blocker": null,
      "only_blocker": null,
      "unknown_checks": [
        "G1",
        "G2",
        "G3",
        "G4",
        "G5",
        "G6"
      ],
      "status": "incomplete",
      "not_evaluated_after_no_signal": [],
      "risk_evaluation": {
        "canonical_ref": "framework/futures_framework.md#r-v3-budget",
        "calculator_ref": "scripts/futures_risk.py size-v3",
        "result": null
      },
      "final_lots": null,
      "signal_scope": "not_evaluated",
      "volatility_ratio": 1.0215968146996615
    }
  ],
  "evidence_corrections": [
    {
      "withdrawn_evidence_id": "DCE-OLD",
      "reason": "参数当日行已用于盘中，撤回重复日终。12/10、11 补核盘中65325、59647手，G4实际场次仍待核，G6不由公表推算。",
      "affected_checks": [
        {
          "candidate_id": "20261015-M2701-trend-short-v3",
          "rule_id": "G4"
        },
        {
          "candidate_id": "20261015-M2701-trend-short-v3",
          "rule_id": "G6"
        }
      ],
      "recalculation": "completed"
    },
    {
      "withdrawn_evidence_id": "LABEL-OLD",
      "reason": "以三所原始交易日历替代旧子行来源标签，独立复算四案日期，原钟未变。",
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
      ],
      "recalculation": "completed"
    }
  ],
  "unresolved_items": [
    {
      "item": "按场次复核公开参数及退出能力",
      "owner": "research",
      "due_at": "before_execution",
      "required_evidence": [
        "VENUE",
        "EVENT"
      ],
      "resolution": "pending"
    },
    {
      "item": "补各月可实现的区间与证伪",
      "owner": "research",
      "due_at": "next_report",
      "required_evidence": [
        "PAIR",
        "ANCHOR"
      ],
      "resolution": "pending"
    },
    {
      "item": "核当日真实账户、回单和挂单",
      "owner": "user",
      "due_at": "before_execution",
      "required_evidence": [],
      "resolution": "pending"
    }
  ],
  "shadow_plans": [],
  "performance_status": "not_automated"
}
```
