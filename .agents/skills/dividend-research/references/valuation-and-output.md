# 红利估值与交付

手工红利研究无冻结快照时，按当前工作区正文和共享规则执行。最终 `check` 使用对应决策复算与 T1 开关并加 `--dividend`。

仅红利主策略执行，方法权威为冻结红利canonical HD3/HD4A及共享规则，报告§5/7保留计算、输入及唯一计价位置。非红利仅在明确选择专项模型时引用对应计算边界。旧冻结依其实际原文执行，不按快照schema推定适用新版。

- 冻结普通框架带 `stock-decision-review: v1` 时，按[通用输出接口](../../stock-research/references/valuation-and-output.md)交付本端复算表。逐笔核关键分配时点和偿债顺序，T1 依赖高分配时单列该情景付款主体可用额、所需额及缺口来源，缺证不能沿用已覆盖结论。
- 新冻结带 `stock-t1-selection: v1` 时，依共享 §6.4 和通用输出接口核可支持的经营界限、三处反解与相邻格。可派能力不能被盈利直接替代。

冻结正文另含 `stock-t1-direction: v1` 时，依共享 §6.4 逐分支核反证，正文与 counter 对齐。单变 S 核同向或取整持平，联动时按净额重算，不确定写明取证条件。原字段说明、单股预检及最终 check 命令另加 `--t1-direction`。未启用的旧合同保持原样。

冻结正文含 `stock-t1-cash: v1` 时，字段说明用 `python3 scripts/research_decision_review.py --t1-cash`。有 T1 时用 `python3 scripts/research_t1_cash.py 复算表.json --currency CNY --as-of YYYY-MM-DD --table`（港股用 HKD，日期为估值日），复制完整生成段到 §7 复算表之前。Grok 草稿输入用原草稿，省去 `--table` 看复算，由组装器插表。最终 `check` 再加 `--t1-cash`，`render` 不加。按共享 §6.4 逐条核对收款权利、付款主体和联动条件，缺口不补零，修订后重新复算与审核。折扣提示仅留校验记录。旧冻结不加新字段。

冻结普通正文含 `stock-delivery-preflight: v1` 时，字段说明、`render` 和最终 `check` 均再加 `--delivery-preflight`，按共享 §6.1 复用十进制输入，比较上沿取报价地图已舍入值并更新所需末值与经营反解。Grok 在本股工作目录提交前用 `python3 -B research_grok_preflight.py agent/grok-draft.json` 试组装，重试路径加 `retry-1/`。按 errors 一并核对并复检。只核当前草稿哈希，不替代正式验收。并行观察见 `decision_review.discount_diagnostics.pricing`，情景降幅与显式折扣按乘法合成，零收费也列，诊断异常不退回。

冻结普通正文含 `stock-t1-claims: v1` 时，字段说明和完整报告 `check` 追加 `--t1-claims`，`render` 保持原参数。Grok 用本股的完整预检核对 §7 和各路径 bridge。按共享 §6.4 对照同笔少派现金的归属与期末价值方向，再按本端原约定逐条核反证取整和是否跨档。基准 T1 与变后档位分列，未决不猜。核对估值时点、折现期数与前瞻盈利所属年度，避免将下一年盈利当作下一年末估值。冲突由原端修订并复检，不替代独立用途审核。

冻结普通正文含 `stock-numeric-review: v1` 时，字段说明、`render` 和 `check` 再加 `--numeric-review`。render 只核提供的审计，必须对完整报告执行 check。Grok 仍运行同一预检命令。按共享 §6.1 对照本端费率及每股金额、元与亿元、各期实际派发额。历史合计同句列公告总额或逐笔列每股额×当期参与股数，缺证不拼合计。按实际语义保留 R14 未解项。折扣金额相对损失区间超界仅作诊断，原端修正数字矛盾后重检。旧冻结不追加。

- 按适用性补取派息原文、正常化盈利与可分配现金、资本/再投资约束、股本及除息/支付时点。列每期分红预测、贴现率、期限和分配后剩余价值的依据，区分特别股息、回购、历史收益率和已除息未付权益。
- 采用 DDM/FCFE 等时完整列现金流与现值、期末现金/净债务/留存/股本桥，统一币种与税务口径。用其他主方法时量化解释分红能力已如何进入估值，DDM 可作交叉核验，缺输入则给替代依据与缺口。先裁决唯一 V50，再计算基础 P1 与适用的 R22 约束，避免相加完整模型价值。
- 在敏感性中核减派/停派、贴现率和终值变化，以及同日留存现金改派息的等值场景。模型内已反映的分配价值和风险改善不再调整折扣重复奖励。R22 未量化的原因与基础估值可支持范围分别写清。
- DDM、FCFE等不在FCFF自动计算覆盖范围的方法使用 `valuation.kind=other`，reason 定位专项计算及去重并提供真实未舍入V50。audit-v3及后续的PE模型（含独立权益加减项）使用 `profit_pe`，每情景必填`equity_adjustments`（无调整[]），核利润×真实PE＋权益调整＝股权价值，不将现金折入倍数/利润。旧冻结audit-v2仍按旧接口，确有复合模型用other完整披露，不以折入PE伪装纯PE。audit-v5及后续支持的持续经营非金融FCFF须用dcf_fcff逐年复算，详见研究一致性契约；其它非PE专项算术仍由研究者核对，不能声称程序自动验证DDM/FCFE或经济假设。旧audit-v1…v3的other保留原验证，不追补DCF。


共同v4 JSON、audit及价格/控制校验继续见[通用输出接口](../../stock-research/references/valuation-and-output.md)，不另建红利JSON格式。
