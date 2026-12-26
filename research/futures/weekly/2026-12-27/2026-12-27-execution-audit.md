# 执行审计 · 2026 年 12 月 27 日

**28 日不按这两项 05 突破新开。** 棉花已越带。白糖只有在 28 日结算后复核完毕、原条件持续成立、下一场压力与其余全部条件通过时，才可在 29 日原窗内重新评估。观察登记仅保存失败路径，不是挂单或执行许可。

## 覆盖

五个旧案均已过原截止。五品种 [50 个 T 合约日](evidence/screen.json)有 5 个价格触发，含 21 日豆粕及 25 日糖、棉的 01 与 05。25 日其余 6 条 no_signal。01 余 14 场，G1 不合格。V 六对 30 个对日无事前锚，未评估。G1–G4 全部通过的新计划 0，awaiting_account 和 ready 均 0。实际账户未核，已核失败并存未知的行保留 incomplete。机会总数、成交、损益和最终手数均为 null。

## 新触发与失败路径

25 日 19:34:25.935489 首次发现四条空向收盘突破，盘后无登记。28、29 日为原两场。按[交易所原表与公开参数](evidence/public-readings.md)和[逐档计算](evidence/stress.json)作以下两条研究登记。25 日晚已发生，既不回填成交，也不延长截止。

|05 合约|经济证据与反证|原信号与算术参考，元/吨|压力及处置|
|---|---|---|---|
|CF2705|注册增 375 张、销售慢。正基差和惜售为反证。|14555 < 14995，ATR20 195.2013。14460–14650，示例 14555/SL 14950。每手 5 吨，双程费用 8.60 元、滑点 50 元，风险 2033.60 元。|夜盘低 14435，原带失效。按 15700 退出，39 档中最低 5308.60/2033.60=2.61 倍。G3、G4 均失败。|
|SR2705|注册增加、新糖报价下移。霜冻、外糖制约追空。|5101 < 5128，ATR20 52.7757。5075–5127，示例 5101/SL 5207。每手 10 吨，费用 4 元、滑点 20 元，风险 1084 元。|夜盘 5097–5122。按 5361 退出，53 档中最低 2364/1084=2.18 倍。G4 失败。不能靠减手通过。|

压力采用所属交易日不利涨停价、同口径成本，锁板可能更差。28 日有供应商板价，盘中限额未返回。两条 HV20/HV60 分别 1.222、0.887，未超 1.3。分歧对应 market_risk 仅一次 0.5，strategy 为 0.7。交易所缓冲、组合档位、资金、绝对压力承受额及可用手数留待临场核对。未模拟空仓运行容量。

若仅看时间算术，28、29 日入场最晚分别为 2027/01/25、26。空向 SL 按实际入场加两倍原 ATR 向上对齐，入场日收盘起取最近十日最高用于下一时段，只收紧。逻辑失效、止损和期限取最早，触及时按可成交价退出，无固定止盈。白糖若先越带、失突破或经济证据失效即取消。29 日板价须另取，不继承 28 日判定。

M2705 于 21 日 19:32:28.750813 首见，22 日 08:13:48 研究复核，未登记。原 2951–2981，算术参照 2972/2900，含费滑 23 元，风险 743 元。22、23 日最低压力 1933/743、1593/743，22 日最高 2985 已越带，23 日截止。以下复算不追认当时已知的产业资料。

## 若有存量及下次核查

[逐案条件路径](evidence/existing-review.json)与[公告、产业反证及窗口](evidence/public-readings.md)按原合约核验。MA01 参考 3139 于 10/19 被穿。M01、SR01 取消，无冻结数值止损。RB01 空时间已到，多原压力 2.51，12/10 穿收紧后的 3051。若有遗留，先查实际成交、有效止损、跳价、未撤单、行权后敞口和更早公司期限，按最早边界优先退出。无有效对冲 MA 核周五风险不超过 B 的 30%。不得放宽止损或自动续仓。

研究方在 28 日检查实际参数和 29 日风险，至迟 31 日核交割与休市。核入场前需当日账户事实，所有适用硬容量取严。[变化判定](2026-12-27-change-decision.md)说明郑州原表修订。当前采纳仍为 v3.0，机器块保留真实研究登记时间。环境 Python 执行 `scripts/validate_futures_audit.py --input research/futures/weekly/2026-12-27/2026-12-27-execution-audit.md`，退出 0，结构 valid。未验证收益或交易许可。

```json
{
  "audit_schema_version": 3,
  "as_of_date": "2026-12-27",
  "generator": "codex",
  "research_mode": "public_data",
  "assessment_scope": "current_framework",
  "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
  "execution_permission": "not_evaluated",
  "framework": {
    "path": "framework/futures_framework.md",
    "version": "v3.0",
    "revision": "0c12c158b24801a5ecfba7ac4e392dd59e985f6d",
    "canonical_full_sha256": "0b6704e40865940e38442fcef0153bf87a708e2257057e037cea30f5393a3beb",
    "effective_rules": "c3b3f87f039c46fda68f8d584f28d9496529a166100526c44c04cb564c879a55"
  },
  "snapshot": {
    "market_trade_date": "2026-12-25",
    "market_captured_at": "2026-12-27T01:04:18.962060+08:00",
    "source_artifacts": [
      "research/futures/refresh/2026-12-27/2026-12-27-signal-refresh-r2.json",
      "research/futures/weekly/2026-12-27/evidence/validation.json",
      "research/futures/weekly/2026-12-27/evidence/stress.json",
      "research/futures/weekly/2026-12-27/evidence/contract-days.json"
    ],
    "account": {
      "actual_position_status": "unknown",
      "verified_at": null,
      "equity": null,
      "evidence": null,
      "open_positions": null,
      "pending_orders": null,
      "existing_risk": null,
      "reserved_order_risk": null,
      "margin_available": null,
      "configured_equity": null
    }
  },
  "coverage": {
    "completeness": "partial",
    "covered_scope": [
      "原五案",
      "五日50次价格复核",
      "六对30日",
      "70个合约日风险"
    ],
    "missing_scope": [
      "账户和执行回单",
      "当场限额和深度",
      "V经济锚"
    ],
    "research_only_scope": [
      "MA/SR/RB月差"
    ],
    "total_executable_opportunities": null,
    "historical_trade_performance": "unavailable",
    "current_registered_new_plans": 2,
    "active_execution_plans": 0
  },
  "evidence": [
    {
      "evidence_id": "PRICE",
      "metric": "逐日重算",
      "value": "50个实际合约日，逐根核61日",
      "unit": "每吨人民币、手、交易日或所列原口径",
      "observation_date": "2026-12-25",
      "published_at": "2026-12-27T01:20:16.708670+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-27/evidence/screen.json",
      "original_source": "本次研究摘录，时间为摘录冻结时刻。原发布方和时间见所引原表及 public-readings。",
      "price_basis": "同合约收盘与结算分开，限额按场次",
      "comparison_basis": "同一合约或同一统计口径",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "ECO",
      "metric": "产业与公告",
      "value": "糖棉注册增加，反证为霜冻、惜售和基差。其余品种见逐项表。",
      "unit": "每吨人民币、手、交易日或所列原口径",
      "observation_date": "2026-12-25",
      "published_at": "2026-12-27T01:20:16.708670+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-27/evidence/public-readings.md",
      "original_source": "本次研究摘录，时间为摘录冻结时刻。原发布方和时间见所引原表及 public-readings。",
      "price_basis": "同合约收盘与结算分开，限额按场次",
      "comparison_basis": "同一合约或同一统计口径",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "CAL",
      "metric": "原表及日历",
      "value": "郑州修订末日，01余14场、05余92场",
      "unit": "每吨人民币、手、交易日或所列原口径",
      "observation_date": "2026-12-25",
      "published_at": "2026-12-27T01:20:16.708670+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-27/evidence/contract-days.json",
      "original_source": "本次研究摘录，时间为摘录冻结时刻。原发布方和时间见所引原表及 public-readings。",
      "price_basis": "同合约收盘与结算分开，限额按场次",
      "comparison_basis": "同一合约或同一统计口径",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "V",
      "metric": "两腿证据",
      "value": "30对日，未提供事前锚",
      "unit": "每吨人民币、手、交易日或所列原口径",
      "observation_date": "2026-12-25",
      "published_at": "2026-12-27T01:20:16.708670+08:00",
      "source_url_or_file": "research/futures/anchors/2026-12-27/2026-12-27-anchors.json",
      "original_source": "本次研究摘录，时间为摘录冻结时刻。原发布方和时间见所引原表及 public-readings。",
      "price_basis": "同合约收盘与结算分开，限额按场次",
      "comparison_basis": "同一合约或同一统计口径",
      "role": "required_model",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "CLOCK",
      "metric": "原时钟和退出",
      "value": "五个原案，零个原入场窗存续",
      "unit": "每吨人民币、手、交易日或所列原口径",
      "observation_date": "2026-12-25",
      "published_at": "2026-12-27T01:20:16.708670+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-27/evidence/existing-review.json",
      "original_source": "本次研究摘录，时间为摘录冻结时刻。原发布方和时间见所引原表及 public-readings。",
      "price_basis": "同合约收盘与结算分开，限额按场次",
      "comparison_basis": "同一合约或同一统计口径",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "REG",
      "metric": "共享原件核对",
      "value": "M首稿登记缺失，r2补时，10/16取消",
      "unit": "每吨人民币、手、交易日或所列原口径",
      "observation_date": "2026-12-25",
      "published_at": "2026-12-27T01:20:16.708670+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-27/evidence/continuity-review.json",
      "original_source": "本次研究摘录，时间为摘录冻结时刻。原发布方和时间见所引原表及 public-readings。",
      "price_basis": "同合约收盘与结算分开，限额按场次",
      "comparison_basis": "同一合约或同一统计口径",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "TIME",
      "metric": "逐日核验",
      "value": "五天首跑有据，逐档时间见附件",
      "unit": "每吨人民币、手、交易日或所列原口径",
      "observation_date": "2026-12-25",
      "published_at": "2026-12-27T01:20:16.708670+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-27/evidence/session-review.json",
      "original_source": "本次研究摘录，时间为摘录冻结时刻。原发布方和时间见所引原表及 public-readings。",
      "price_basis": "同合约收盘与结算分开，限额按场次",
      "comparison_basis": "同一合约或同一统计口径",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "STRESS",
      "metric": "压力全区间",
      "value": "两张05不利板价压力最小倍数均超过2",
      "unit": "每吨人民币、手、交易日或所列原口径",
      "observation_date": "2026-12-25",
      "published_at": "2026-12-27T01:20:16.708670+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-27/evidence/stress.json",
      "original_source": "本次研究摘录，时间为摘录冻结时刻。原发布方和时间见所引原表及 public-readings。",
      "price_basis": "同合约收盘与结算分开，限额按场次",
      "comparison_basis": "同一合约或同一统计口径",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "NIGHT",
      "metric": "已过夜盘",
      "value": "CF低14435，SR区间5097至5122",
      "unit": "每吨人民币、手、交易日或所列原口径",
      "observation_date": "2026-12-25",
      "published_at": "2026-12-27T01:20:16.708670+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-27/evidence/quote.json",
      "original_source": "本次研究摘录，时间为摘录冻结时刻。原发布方和时间见所引原表及 public-readings。",
      "price_basis": "同合约收盘与结算分开，限额按场次",
      "comparison_basis": "同一合约或同一统计口径",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "LIMIT",
      "metric": "已开始夜盘的28日参数",
      "value": "供应商板价15700与5361，限仓缺行",
      "unit": "每吨人民币、手、交易日或所列原口径",
      "observation_date": "2026-12-25",
      "published_at": "2026-12-27T01:20:16.708670+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-27/evidence/next-parameters.json",
      "original_source": "本次研究摘录，时间为摘录冻结时刻。原发布方和时间见所引原表及 public-readings。",
      "price_basis": "同合约收盘与结算分开，限额按场次",
      "comparison_basis": "同一合约或同一统计口径",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "current"
    },
    {
      "evidence_id": "OLD",
      "metric": "历史候选原登记",
      "value": "信号、原计划、登记与期限",
      "unit": "每吨人民币、手、交易日或所列原口径",
      "observation_date": "2026-12-18",
      "published_at": "2026-12-27T01:20:16.708670+08:00",
      "source_url_or_file": "research/futures/weekly/2026-12-20/2026-12-20-execution-audit.md",
      "original_source": "本次研究摘录，时间为摘录冻结时刻。原发布方和时间见所引原表及 public-readings。",
      "price_basis": "同合约收盘与结算分开，限额按场次",
      "comparison_basis": "同一合约或同一统计口径",
      "role": "required_execution",
      "quality": "verified",
      "time_scope": "historical"
    },
    {
      "evidence_id": "BAD",
      "metric": "失效到期日用途",
      "value": "供应商六张郑州末日仍为20270114、20270514",
      "unit": "每吨人民币、手、交易日或所列原口径",
      "observation_date": "2026-12-25",
      "published_at": "2026-12-27T01:20:16.708670+08:00",
      "source_url_or_file": "research/futures/refresh/2026-12-27/2026-12-27-signal-refresh-r2.json",
      "original_source": "本次研究摘录，时间为摘录冻结时刻。原发布方和时间见所引原表及 public-readings。",
      "price_basis": "同合约收盘与结算分开，限额按场次",
      "comparison_basis": "同一合约或同一统计口径",
      "role": "required_execution",
      "quality": "invalid",
      "time_scope": "current"
    }
  ],
  "candidates": [
    {
      "candidate_id": "20261009-MA2701-trend-long-v3",
      "opportunity_id": "20261011-observe-MA2701-trend-long-v3",
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "MA2701"
      ],
      "strategy": "trend",
      "direction": "long",
      "signal": "triggered",
      "signal_evidence_refs": [
        "OLD",
        "REG"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原入场失效，实际持仓及退出未核。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "01当前余14场，12/17期满边界已过。",
          "evidence_refs": [
            "CAL",
            "CLOCK"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "参考3338/3139于10/19穿线，10/13未达带，11/06、09均过。外轮减少与内贸和复工分化，核旧需求反证和周末风险。 若有独立实仓，重核实际经济依据。",
          "evidence_refs": [
            "ECO",
            "OLD"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "参考3338/3139于10/19穿线，10/13未达带，11/06、09均过。外轮减少与内贸和复工分化，核旧需求反证和周末风险。 若有独立实仓，重核实际经济依据。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "原截止2026-10-13已过。参考3338/3139于10/19穿线，10/13未达带，11/06、09均过。外轮减少与内贸和复工分化，核旧需求反证和周末风险。",
          "evidence_refs": [
            "CLOCK",
            "OLD",
            "REG"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "复核原月行权、跳价、止损回单、盘口与实际可退出量，不能从入场到期推断退出。",
          "evidence_refs": [
            "CAL",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "复核原月行权、跳价、止损回单、盘口与实际可退出量，不能从入场到期推断退出。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "CLOCK",
        "ECO",
        "OLD",
        "REG"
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
      "execution_permission": "not_evaluated",
      "registered_at": "2026-10-11T18:14:54+08:00",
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
      "signal_scope": "original_price_signal",
      "entry_window_state": "expired",
      "holding_review": "参考3338/3139于10/19穿线，10/13未达带，11/06、09均过。外轮减少与内贸和复工分化，核旧需求反证和周末风险。",
      "diagnostic_evidence_refs": [
        "BAD"
      ]
    },
    {
      "candidate_id": "20261015-M2701-trend-short-v3",
      "opportunity_id": "20261015-observe-M2701-trend-short-v3",
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "M2701"
      ],
      "strategy": "trend",
      "direction": "short",
      "signal": "triggered",
      "signal_evidence_refs": [
        "OLD",
        "REG"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原入场失效，实际持仓及退出未核。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "01当前余14场，12/17期满边界已过。",
          "evidence_refs": [
            "CAL",
            "CLOCK"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "10/15 r2补时，次日越带取消，无数值止损。区域粕库下降与提货走弱并存，核21日换档、期权及退出。 若有独立实仓，重核实际经济依据。",
          "evidence_refs": [
            "ECO",
            "OLD"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "10/15 r2补时，次日越带取消，无数值止损。区域粕库下降与提货走弱并存，核21日换档、期权及退出。 若有独立实仓，重核实际经济依据。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "原截止2026-10-19已过。10/15 r2补时，次日越带取消，无数值止损。区域粕库下降与提货走弱并存，核21日换档、期权及退出。",
          "evidence_refs": [
            "CLOCK",
            "OLD",
            "REG"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "复核原月行权、跳价、止损回单、盘口与实际可退出量，不能从入场到期推断退出。",
          "evidence_refs": [
            "CAL",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "复核原月行权、跳价、止损回单、盘口与实际可退出量，不能从入场到期推断退出。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "CLOCK",
        "ECO",
        "OLD",
        "REG"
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
      "execution_permission": "not_evaluated",
      "registered_at": "2026-10-15T19:30:56+08:00",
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
      "signal_scope": "original_price_signal",
      "entry_window_state": "expired",
      "holding_review": "10/15 r2补时，次日越带取消，无数值止损。区域粕库下降与提货走弱并存，核21日换档、期权及退出。"
    },
    {
      "candidate_id": "20261023-RB2701-trend-short-v3",
      "opportunity_id": "20261025-observe-RB2701-trend-short-v3",
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "RB2701"
      ],
      "strategy": "trend",
      "direction": "short",
      "signal": "triggered",
      "signal_evidence_refs": [
        "OLD",
        "REG"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原入场失效，实际持仓及退出未核。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "01当前余14场，12/17期满边界已过。",
          "evidence_refs": [
            "CAL",
            "CLOCK"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "3047/3103参考跟踪至11/20未穿，10/27仅3034–3044可重合，备选11/23也过。建材成交改善反驳弱需求，核行权。 若有独立实仓，重核实际经济依据。",
          "evidence_refs": [
            "ECO",
            "OLD"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "3047/3103参考跟踪至11/20未穿，10/27仅3034–3044可重合，备选11/23也过。建材成交改善反驳弱需求，核行权。 若有独立实仓，重核实际经济依据。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "原截止2026-10-27已过。3047/3103参考跟踪至11/20未穿，10/27仅3034–3044可重合，备选11/23也过。建材成交改善反驳弱需求，核行权。",
          "evidence_refs": [
            "CLOCK",
            "OLD",
            "REG"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "复核原月行权、跳价、止损回单、盘口与实际可退出量，不能从入场到期推断退出。",
          "evidence_refs": [
            "CAL",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "复核原月行权、跳价、止损回单、盘口与实际可退出量，不能从入场到期推断退出。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "CLOCK",
        "ECO",
        "OLD",
        "REG"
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
      "execution_permission": "not_evaluated",
      "registered_at": "2026-10-25T01:06:50.045735+08:00",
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
      "signal_scope": "original_price_signal",
      "entry_window_state": "expired",
      "holding_review": "3047/3103参考跟踪至11/20未穿，10/27仅3034–3044可重合，备选11/23也过。建材成交改善反驳弱需求，核行权。"
    },
    {
      "candidate_id": "20261113-SR2701-trend-short-v3",
      "opportunity_id": "20261113-observe-SR2701-trend-short-v3",
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "SR2701"
      ],
      "strategy": "trend",
      "direction": "short",
      "signal": "triggered",
      "signal_evidence_refs": [
        "OLD",
        "REG"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原入场失效，实际持仓及退出未核。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "01当前余14场，12/17期满边界已过。",
          "evidence_refs": [
            "CAL",
            "CLOCK"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "登记时已失突破，无数值止损。注册增加与霜冻并存，核行权风险。 若有独立实仓，重核实际经济依据。",
          "evidence_refs": [
            "ECO",
            "OLD"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "登记时已失突破，无数值止损。注册增加与霜冻并存，核行权风险。 若有独立实仓，重核实际经济依据。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "原截止2026-11-17已过。登记时已失突破，无数值止损。注册增加与霜冻并存，核行权风险。",
          "evidence_refs": [
            "CLOCK",
            "OLD",
            "REG"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "复核原月行权、跳价、止损回单、盘口与实际可退出量，不能从入场到期推断退出。",
          "evidence_refs": [
            "CAL",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "复核原月行权、跳价、止损回单、盘口与实际可退出量，不能从入场到期推断退出。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "CLOCK",
        "ECO",
        "OLD",
        "REG"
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
      "execution_permission": "not_evaluated",
      "registered_at": "2026-11-15T01:17:47.773776+08:00",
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
      "signal_scope": "original_price_signal",
      "entry_window_state": "expired",
      "holding_review": "登记时已失突破，无数值止损。注册增加与霜冻并存，核行权风险。",
      "diagnostic_evidence_refs": [
        "BAD"
      ]
    },
    {
      "candidate_id": "20261127-RB2701-trend-long-v3",
      "opportunity_id": "20261127-observe-RB2701-trend-long-v3",
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "RB2701"
      ],
      "strategy": "trend",
      "direction": "long",
      "signal": "triggered",
      "signal_evidence_refs": [
        "OLD",
        "REG"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原入场失效，实际持仓及退出未核。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "01当前余14场，12/17期满边界已过。",
          "evidence_refs": [
            "CAL",
            "CLOCK"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "原压力2.51淘汰，12/01报价3083不可达，参考3020收紧至3051于12/10穿线。社库累积反驳做多，核25日行权。 若有独立实仓，重核实际经济依据。",
          "evidence_refs": [
            "ECO",
            "OLD"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "原压力2.51淘汰，12/01报价3083不可达，参考3020收紧至3051于12/10穿线。社库累积反驳做多，核25日行权。 若有独立实仓，重核实际经济依据。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "原截止2026-12-01已过。原压力2.51淘汰，12/01报价3083不可达，参考3020收紧至3051于12/10穿线。社库累积反驳做多，核25日行权。",
          "evidence_refs": [
            "CLOCK",
            "OLD",
            "REG"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "复核原月行权、跳价、止损回单、盘口与实际可退出量，不能从入场到期推断退出。",
          "evidence_refs": [
            "CAL",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "复核原月行权、跳价、止损回单、盘口与实际可退出量，不能从入场到期推断退出。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "CLOCK",
        "ECO",
        "OLD",
        "REG"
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
      "execution_permission": "not_evaluated",
      "registered_at": "2026-11-29T01:10:52.509006+08:00",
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
      "signal_scope": "original_price_signal",
      "entry_window_state": "expired",
      "holding_review": "原压力2.51淘汰，12/01报价3083不可达，参考3020收紧至3051于12/10穿线。社库累积反驳做多，核25日行权。"
    },
    {
      "candidate_id": "20261221-M2705-trend-long-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-21",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "M2705"
      ],
      "strategy": "trend",
      "direction": "long",
      "signal": "triggered",
      "signal_evidence_refs": [
        "PRICE"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原窗和当前报价、压力与账户分别评估。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "pass",
          "details": "21日主力余95场，20日均量592028.95手。",
          "evidence_refs": [
            "CAL",
            "TIME"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "2964突破2950。全国实榨增加与东北粕库下降并存，提货减少。若再触发须核同口径供应与提货，不倒填21日证据。",
          "evidence_refs": [
            "PRICE",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "2964突破2950。全国实榨增加与东北粕库下降并存，提货减少。若再触发须核同口径供应与提货，不倒填21日证据。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "22日高2985越过原带上限2981，23日截止。未登记。",
          "evidence_refs": [
            "STRESS",
            "TIME",
            "PRICE"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "fail",
          "details": "两日下板压力最低2.60、2.14倍。",
          "evidence_refs": [
            "STRESS",
            "CAL"
          ]
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "ECO",
        "PRICE",
        "STRESS",
        "TIME"
      ],
      "all_blockers": [
        "G3",
        "G4"
      ],
      "first_blocker": "G3",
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
      "execution_permission": "not_evaluated",
      "roles": [
        "mapped"
      ],
      "original_detection": "2026-12-21|M2705|long",
      "signal_scope": "price_only",
      "signal_date": "2026-12-21",
      "valid_until": "2026-12-23",
      "registered_at": null,
      "first_seen_at": "2026-12-21T19:32:28.750813+08:00",
      "review_completed_at": "2026-12-22T08:13:48+08:00",
      "plan": null
    },
    {
      "candidate_id": "20261225-CF2701-trend-short-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "CF2701"
      ],
      "strategy": "trend",
      "direction": "short",
      "signal": "triggered",
      "signal_evidence_refs": [
        "PRICE"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原窗和当前报价、压力与账户分别评估。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "原月仅余14场。",
          "evidence_refs": [
            "CAL"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "15285低于15385。注册增加，近月交割支持程度未独立核足，须按月核货权。",
          "evidence_refs": [
            "PRICE",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "15285低于15385。注册增加，近月交割支持程度未独立核足，须按月核货权。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "已越可持有期限，不给移仓计划。",
          "evidence_refs": [
            "CAL"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "仅在处置遗留风险时核交割限制、当场深度、压力与公司时限。",
          "evidence_refs": [
            "CAL",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "仅在处置遗留风险时核交割限制、当场深度、压力与公司时限。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "ECO",
        "PRICE"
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
      "execution_permission": "not_evaluated",
      "roles": [
        "configured"
      ],
      "original_detection": "2026-12-25|CF2701|short",
      "signal_scope": "price_only",
      "signal_date": "2026-12-25",
      "valid_until": "2026-12-29",
      "registered_at": null,
      "first_seen_at": "2026-12-25T19:34:25.935489+08:00",
      "review_completed_at": "2026-12-27T01:20:16.708670+08:00",
      "plan": null,
      "diagnostic_evidence_refs": [
        "BAD"
      ]
    },
    {
      "candidate_id": "20261225-CF2705-trend-short-v3",
      "opportunity_id": "20261225-observe-CF2705-trend-short-v3",
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "CF2705"
      ],
      "strategy": "trend",
      "direction": "short",
      "signal": "triggered",
      "signal_evidence_refs": [
        "PRICE"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原窗和当前报价、压力与账户分别评估。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "pass",
          "details": "余92场，20日均量311378.25手，盘口另核。",
          "evidence_refs": [
            "CAL"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "pass",
          "details": "14555跌破14995。公检和仓单增加，销售慢，惜售与正基差为反证。",
          "evidence_refs": [
            "PRICE",
            "ECO"
          ]
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "夜盘低14435越过14460，取消，不因回带重启。",
          "evidence_refs": [
            "NIGHT",
            "STRESS"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "fail",
          "details": "15700压力至少2.61倍。28日当场限额与可成交深度待核。",
          "evidence_refs": [
            "STRESS",
            "LIMIT",
            "CAL",
            "ECO"
          ]
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "ECO",
        "LIMIT",
        "NIGHT",
        "PRICE",
        "STRESS"
      ],
      "all_blockers": [
        "G3",
        "G4"
      ],
      "first_blocker": "G3",
      "only_blocker": false,
      "unknown_checks": [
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
      "execution_permission": "not_evaluated",
      "roles": [
        "mapped"
      ],
      "original_detection": "2026-12-25|CF2705|short",
      "signal_scope": "registered_research_only",
      "signal_date": "2026-12-25",
      "valid_until": "2026-12-29",
      "registered_at": "2026-12-27T01:20:16.708670+08:00",
      "first_seen_at": "2026-12-25T19:34:25.935489+08:00",
      "review_completed_at": "2026-12-27T01:20:16.708670+08:00",
      "plan": {
        "entry": 14555.0,
        "entry_range": [
          14460,
          14650
        ],
        "signal_date": "2026-12-25",
        "valid_until": "2026-12-29",
        "targets": null,
        "stop": 14950.0,
        "exit_rule": "initial_2atr_and_prior10_channel_tighten_only_max20_sessions",
        "entry_date": "2026-12-28",
        "latest_exit_date": "2027-01-25",
        "registered_at": "2026-12-27T01:20:16.708670+08:00",
        "registration_scope": "research_arithmetic_only_no_execution",
        "entry_window_state": "cancelled_outside_band",
        "round_trip_fee_budget": 8.6,
        "round_trip_slippage_budget": 50,
        "unit_risk": 2033.6,
        "alternate_entry": {
          "entry_date": "2026-12-29",
          "latest_exit_date": "2027-01-26",
          "same_signal_valid_until": "2026-12-29",
          "availability": "cancelled"
        }
      },
      "entry_window_state": "cancelled_outside_band",
      "gap_details": {
        "kind": "acquisition",
        "owner": "research",
        "next_action": "核对应场次参数、报价、深度及直接重大公告。",
        "due_at": "before_execution"
      },
      "diagnostic_evidence_refs": [
        "BAD"
      ]
    },
    {
      "candidate_id": "20261225-M2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "M2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅价格筛查可用。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "3048 ≤ 3134 ≤ 3254，收盘未突破。",
          "evidence_refs": [
            "PRICE"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE"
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
      "execution_permission": "not_evaluated",
      "roles": [
        "configured",
        "review_only"
      ]
    },
    {
      "candidate_id": "20261225-M2705-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "M2705"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅价格筛查可用。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "2831 ≤ 2911 ≤ 2985，收盘未突破。",
          "evidence_refs": [
            "PRICE"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE"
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
      "execution_permission": "not_evaluated",
      "roles": [
        "mapped"
      ]
    },
    {
      "candidate_id": "20261225-MA2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "MA2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅价格筛查可用。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "3100 ≤ 3399 ≤ 3484，收盘未突破。",
          "evidence_refs": [
            "PRICE"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE"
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
      "execution_permission": "not_evaluated",
      "roles": [
        "V_current",
        "configured",
        "registered"
      ]
    },
    {
      "candidate_id": "20261225-MA2703-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "MA2703"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅价格筛查可用。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "2855 ≤ 3215 ≤ 3307，收盘未突破。",
          "evidence_refs": [
            "PRICE"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE"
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
      "execution_permission": "not_evaluated",
      "roles": [
        "mapped"
      ]
    },
    {
      "candidate_id": "20261225-RB2701-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "RB2701"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅价格筛查可用。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "3009 ≤ 3052 ≤ 3097，收盘未突破。",
          "evidence_refs": [
            "PRICE"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE"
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
      "execution_permission": "not_evaluated",
      "roles": [
        "V_current",
        "configured",
        "registered"
      ]
    },
    {
      "candidate_id": "20261225-RB2705-trend-screen-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "RB2705"
      ],
      "strategy": "trend",
      "direction": "unknown",
      "signal": "not_triggered",
      "signal_evidence_refs": [
        "PRICE"
      ],
      "evidence_quality": "adequate",
      "data_feasibility": "available",
      "data_feasibility_reason": "仅价格筛查可用。",
      "evaluated_checks": [
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "fail",
          "details": "2930 ≤ 2973 ≤ 3072，收盘未突破。",
          "evidence_refs": [
            "PRICE"
          ]
        }
      ],
      "evaluation_order": [
        "G2"
      ],
      "evidence_refs": [
        "PRICE"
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
      "execution_permission": "not_evaluated",
      "roles": [
        "V_roll_preparation",
        "mapped"
      ]
    },
    {
      "candidate_id": "20261225-SR2701-trend-short-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "SR2701"
      ],
      "strategy": "trend",
      "direction": "short",
      "signal": "triggered",
      "signal_evidence_refs": [
        "PRICE"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原窗和当前报价、压力与账户分别评估。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "原月仅余14场。",
          "evidence_refs": [
            "CAL"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "5060低于5082。注册增加，近月交割支持程度未独立核足，须按月核货权。",
          "evidence_refs": [
            "PRICE",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "5060低于5082。注册增加，近月交割支持程度未独立核足，须按月核货权。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "已越可持有期限，不给移仓计划。",
          "evidence_refs": [
            "CAL"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "仅在处置遗留风险时核交割限制、当场深度、压力与公司时限。",
          "evidence_refs": [
            "CAL",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "仅在处置遗留风险时核交割限制、当场深度、压力与公司时限。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "ECO",
        "PRICE"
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
      "execution_permission": "not_evaluated",
      "roles": [
        "V_current",
        "configured",
        "registered"
      ],
      "original_detection": "2026-12-25|SR2701|short",
      "signal_scope": "price_only",
      "signal_date": "2026-12-25",
      "valid_until": "2026-12-29",
      "registered_at": null,
      "first_seen_at": "2026-12-25T19:34:25.935489+08:00",
      "review_completed_at": "2026-12-27T01:20:16.708670+08:00",
      "plan": null,
      "diagnostic_evidence_refs": [
        "BAD"
      ]
    },
    {
      "candidate_id": "20261225-SR2705-trend-short-v3",
      "opportunity_id": "20261225-observe-SR2705-trend-short-v3",
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "SR2705"
      ],
      "strategy": "trend",
      "direction": "short",
      "signal": "triggered",
      "signal_evidence_refs": [
        "PRICE"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "temporary_gap",
      "data_feasibility_reason": "原窗和当前报价、压力与账户分别评估。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "pass",
          "details": "余92场，20日均量260530.2手，盘口另核。",
          "evidence_refs": [
            "CAL"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "pass",
          "details": "5101跌破5128。仓单增加且集团报价下移，霜冻、巴西产量预估回落为反证。",
          "evidence_refs": [
            "PRICE",
            "ECO"
          ]
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "pass",
          "details": "夜盘5097–5122仍在带内。按5101/5207核算，无固定止盈。",
          "evidence_refs": [
            "NIGHT",
            "STRESS"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "fail",
          "details": "5361压力至少2.18倍。28日结算后另核29日，原时钟不变。28日当场限额与可成交深度待核。",
          "evidence_refs": [
            "STRESS",
            "LIMIT",
            "CAL",
            "ECO"
          ]
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "ECO",
        "LIMIT",
        "NIGHT",
        "PRICE",
        "STRESS"
      ],
      "all_blockers": [
        "G4"
      ],
      "first_blocker": "G4",
      "only_blocker": null,
      "unknown_checks": [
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
      "execution_permission": "not_evaluated",
      "roles": [
        "V_current",
        "V_roll_preparation",
        "mapped"
      ],
      "original_detection": "2026-12-25|SR2705|short",
      "signal_scope": "registered_research_only",
      "signal_date": "2026-12-25",
      "valid_until": "2026-12-29",
      "registered_at": "2026-12-27T01:20:16.708670+08:00",
      "first_seen_at": "2026-12-25T19:34:25.935489+08:00",
      "review_completed_at": "2026-12-27T01:20:16.708670+08:00",
      "plan": {
        "entry": 5101.0,
        "entry_range": [
          5075,
          5127
        ],
        "signal_date": "2026-12-25",
        "valid_until": "2026-12-29",
        "targets": null,
        "stop": 5207.0,
        "exit_rule": "initial_2atr_and_prior10_channel_tighten_only_max20_sessions",
        "entry_date": "2026-12-28",
        "latest_exit_date": "2027-01-25",
        "registered_at": "2026-12-27T01:20:16.708670+08:00",
        "registration_scope": "research_arithmetic_only_no_execution",
        "entry_window_state": "do_not_enter_28_stress_reassess_before_29",
        "round_trip_fee_budget": 4,
        "round_trip_slippage_budget": 20,
        "unit_risk": 1084.0,
        "alternate_entry": {
          "entry_date": "2026-12-29",
          "latest_exit_date": "2027-01-26",
          "same_signal_valid_until": "2026-12-29",
          "availability": "requires_fresh_limits_and_reassessment"
        }
      },
      "entry_window_state": "do_not_enter_28_stress_reassess_before_29",
      "gap_details": {
        "kind": "acquisition",
        "owner": "research",
        "next_action": "核对应场次参数、报价、深度及直接重大公告。",
        "due_at": "before_execution"
      },
      "diagnostic_evidence_refs": [
        "BAD"
      ]
    },
    {
      "candidate_id": "20261225-MA2701-MA2705-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "MA2701",
        "MA2705"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "signal": "unknown",
      "signal_evidence_refs": [
        "V"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "无事前经济区间，补可实现成本、收敛与反证后另行冻结。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "近腿期限不足。",
          "evidence_refs": [
            "CAL",
            "V"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "未评估。按月补独立经济区间、修复催化及反证，冻结在信号之前。",
          "evidence_refs": [
            "V",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "未评估。按月补独立经济区间、修复催化及反证，冻结在信号之前。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "近腿已过有效持有界。",
          "evidence_refs": [
            "V",
            "CAL"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核同步限价、滑点上限、裸腿时限与处置、锁板和扩板压力。",
          "evidence_refs": [
            "CAL",
            "V"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "核同步限价、滑点上限、裸腿时限与处置、锁板和扩板压力。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "ECO",
        "V"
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
      "execution_permission": "not_evaluated",
      "diagnostic_evidence_refs": [
        "BAD"
      ]
    },
    {
      "candidate_id": "20261225-RB2701-RB2703-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "RB2701",
        "RB2703"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "signal": "unknown",
      "signal_evidence_refs": [
        "V"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "无事前经济区间，补可实现成本、收敛与反证后另行冻结。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "近腿期限不足。",
          "evidence_refs": [
            "CAL",
            "V"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "未评估。按月补独立经济区间、修复催化及反证，冻结在信号之前。",
          "evidence_refs": [
            "V",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "未评估。按月补独立经济区间、修复催化及反证，冻结在信号之前。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "近腿已过有效持有界。",
          "evidence_refs": [
            "V",
            "CAL"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核同步限价、滑点上限、裸腿时限与处置、锁板和扩板压力。",
          "evidence_refs": [
            "CAL",
            "V"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "核同步限价、滑点上限、裸腿时限与处置、锁板和扩板压力。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "ECO",
        "V"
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
      "execution_permission": "not_evaluated"
    },
    {
      "candidate_id": "20261225-SR2701-SR2705-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "SR2701",
        "SR2705"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "signal": "unknown",
      "signal_evidence_refs": [
        "V"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "无事前经济区间，补可实现成本、收敛与反证后另行冻结。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "近腿期限不足。",
          "evidence_refs": [
            "CAL",
            "V"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "未评估。按月补独立经济区间、修复催化及反证，冻结在信号之前。",
          "evidence_refs": [
            "V",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "未评估。按月补独立经济区间、修复催化及反证，冻结在信号之前。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "fail",
          "details": "近腿已过有效持有界。",
          "evidence_refs": [
            "V",
            "CAL"
          ]
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核同步限价、滑点上限、裸腿时限与处置、锁板和扩板压力。",
          "evidence_refs": [
            "CAL",
            "V"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "核同步限价、滑点上限、裸腿时限与处置、锁板和扩板压力。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "ECO",
        "V"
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
      "execution_permission": "not_evaluated",
      "diagnostic_evidence_refs": [
        "BAD"
      ]
    },
    {
      "candidate_id": "20261225-SR2705-SR2709-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "SR2705",
        "SR2709"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "signal": "unknown",
      "signal_evidence_refs": [
        "V"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "无事前经济区间，补可实现成本、收敛与反证后另行冻结。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "pass",
          "details": "两腿期限和均量均过，盘口未评。",
          "evidence_refs": [
            "CAL",
            "V"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "未评估。按月补独立经济区间、修复催化及反证，冻结在信号之前。",
          "evidence_refs": [
            "V",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "未评估。按月补独立经济区间、修复催化及反证，冻结在信号之前。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "unknown",
          "details": "以可实现经济边界建立止损、近侧目标并核全区间最差净R。",
          "evidence_refs": [
            "V",
            "CAL"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "以可实现经济边界建立止损、近侧目标并核全区间最差净R。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核同步限价、滑点上限、裸腿时限与处置、锁板和扩板压力。",
          "evidence_refs": [
            "CAL",
            "V"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "核同步限价、滑点上限、裸腿时限与处置、锁板和扩板压力。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "ECO",
        "V"
      ],
      "all_blockers": [],
      "first_blocker": null,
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
      "execution_permission": "not_evaluated",
      "diagnostic_evidence_refs": [
        "BAD"
      ]
    },
    {
      "candidate_id": "20261225-MA2705-MA2709-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "MA2705",
        "MA2709"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "signal": "unknown",
      "signal_evidence_refs": [
        "V"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "无事前经济区间，补可实现成本、收敛与反证后另行冻结。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "fail",
          "details": "远腿均量不足。",
          "evidence_refs": [
            "CAL",
            "V"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "未评估。按月补独立经济区间、修复催化及反证，冻结在信号之前。",
          "evidence_refs": [
            "V",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "未评估。按月补独立经济区间、修复催化及反证，冻结在信号之前。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "unknown",
          "details": "以可实现经济边界建立止损、近侧目标并核全区间最差净R。",
          "evidence_refs": [
            "V",
            "CAL"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "以可实现经济边界建立止损、近侧目标并核全区间最差净R。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核同步限价、滑点上限、裸腿时限与处置、锁板和扩板压力。",
          "evidence_refs": [
            "CAL",
            "V"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "核同步限价、滑点上限、裸腿时限与处置、锁板和扩板压力。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "ECO",
        "V"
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
      "execution_permission": "not_evaluated",
      "diagnostic_evidence_refs": [
        "BAD"
      ]
    },
    {
      "candidate_id": "20261225-RB2703-RB2705-V-v3",
      "opportunity_id": null,
      "trade_date": "2026-12-25",
      "evaluated_at": "2026-12-27T01:20:16.708670+08:00",
      "contracts": [
        "RB2703",
        "RB2705"
      ],
      "strategy": "economic_reversion",
      "direction": "unknown",
      "signal": "unknown",
      "signal_evidence_refs": [
        "V"
      ],
      "evidence_quality": "weak",
      "data_feasibility": "research_only",
      "data_feasibility_reason": "无事前经济区间，补可实现成本、收敛与反证后另行冻结。",
      "evaluated_checks": [
        {
          "rule_id": "G1",
          "applicable": true,
          "result": "pass",
          "details": "两腿期限和均量均过，盘口未评。",
          "evidence_refs": [
            "CAL",
            "V"
          ]
        },
        {
          "rule_id": "G2",
          "applicable": true,
          "result": "unknown",
          "details": "未评估。按月补独立经济区间、修复催化及反证，冻结在信号之前。",
          "evidence_refs": [
            "V",
            "ECO"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "未评估。按月补独立经济区间、修复催化及反证，冻结在信号之前。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G3",
          "applicable": true,
          "result": "unknown",
          "details": "以可实现经济边界建立止损、近侧目标并核全区间最差净R。",
          "evidence_refs": [
            "V",
            "CAL"
          ],
          "gap": {
            "kind": "plan",
            "owner": "research",
            "next_action": "以可实现经济边界建立止损、近侧目标并核全区间最差净R。",
            "due_at": "next_report"
          }
        },
        {
          "rule_id": "G4",
          "applicable": true,
          "result": "unknown",
          "details": "核同步限价、滑点上限、裸腿时限与处置、锁板和扩板压力。",
          "evidence_refs": [
            "CAL",
            "V"
          ],
          "gap": {
            "kind": "acquisition",
            "owner": "research",
            "next_action": "核同步限价、滑点上限、裸腿时限与处置、锁板和扩板压力。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G5",
          "applicable": true,
          "result": "unknown",
          "details": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "核当日权益、资金、持仓、未撤单、实收费用保证金、绝对压力承受额和剩余额度。",
            "due_at": "before_execution"
          }
        },
        {
          "rule_id": "G6",
          "applicable": true,
          "result": "unknown",
          "details": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
          "evidence_refs": [],
          "gap": {
            "kind": "account",
            "owner": "user",
            "next_action": "取得当日账户后用 size-v3 核预算、执行、保证金、限仓、压力及适用周末容量。",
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
        "CAL",
        "ECO",
        "V"
      ],
      "all_blockers": [],
      "first_blocker": null,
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
      "execution_permission": "not_evaluated"
    }
  ],
  "evidence_corrections": [
    {
      "withdrawn_evidence_id": "BAD",
      "reason": "撤回六张郑州旧末日当前用途，22日起原表修订。按1月15日、5月19日重核期限和退出，上期历史及原时钟不变。",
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
          "candidate_id": "20261113-SR2701-trend-short-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261113-SR2701-trend-short-v3",
          "rule_id": "G3"
        },
        {
          "candidate_id": "20261225-CF2701-trend-short-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261225-CF2701-trend-short-v3",
          "rule_id": "G3"
        },
        {
          "candidate_id": "20261225-CF2705-trend-short-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261225-CF2705-trend-short-v3",
          "rule_id": "G3"
        },
        {
          "candidate_id": "20261225-SR2701-trend-short-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261225-SR2701-trend-short-v3",
          "rule_id": "G3"
        },
        {
          "candidate_id": "20261225-SR2705-trend-short-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261225-SR2705-trend-short-v3",
          "rule_id": "G3"
        },
        {
          "candidate_id": "20261225-MA2701-MA2705-V-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261225-MA2701-MA2705-V-v3",
          "rule_id": "G3"
        },
        {
          "candidate_id": "20261225-SR2701-SR2705-V-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261225-SR2701-SR2705-V-v3",
          "rule_id": "G3"
        },
        {
          "candidate_id": "20261225-SR2705-SR2709-V-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261225-SR2705-SR2709-V-v3",
          "rule_id": "G3"
        },
        {
          "candidate_id": "20261225-MA2705-MA2709-V-v3",
          "rule_id": "G1"
        },
        {
          "candidate_id": "20261225-MA2705-MA2709-V-v3",
          "rule_id": "G3"
        }
      ],
      "recalculation": "completed"
    }
  ],
  "unresolved_items": [
    {
      "item": "原时钟内重核SR05下一场、原月退出及V证据",
      "owner": "research",
      "due_at": "next_report",
      "required_evidence": [
        "CAL",
        "ECO",
        "V"
      ],
      "resolution": "pending"
    }
  ],
  "shadow_plans": [],
  "performance_status": "not_automated"
}
```
