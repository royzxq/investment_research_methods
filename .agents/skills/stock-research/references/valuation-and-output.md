# 估值与轻量输出契约

新策略拆分：共同估值/两价/控制定义见冻结stock_research_common.md，原canonical同节为链接入口。非红利沿原九节，红利用dividend_report_template.md并执行HD1–HD8；DDM等专项仍按下述other边界，轻量v4不扩字段，审计按冻结合同。旧快照不存在共享文件时读其原canonical正文，不从工作区补最新方法。


本文件是 `stock-research` 的报价提取与导出接口，不是第二份投资框架。规则、固定数值和强制映射以 canonical 为准。两价方法于2026-10-18明确本地采纳；旧历史仍按版本读取。研究阶段按框架论证 P1/T1 与独立控制，完成报告后再提取最终报价；导出不得重做研究结论。

研究计算及发布门禁见 [研究一致性](research-consistency.md)：报告内保留一份可核算输入与程序生成的可见表，校验利润桥、风险归属、基线折扣变化及冻结/解除合取。新runner批次强制检查，新交付为v4 + audit-v7（two-price-controls/v10；已冻结v9仍audit-v6、v8仍audit-v5、v7仍audit-v4、v6仍audit-v3、v1–v5仍audit-v2），忠实报价提取保留；计算检查只拒绝矛盾，不自动更改报价。

冻结普通正文含 `stock-t1-selection: v1` 时，两轨先按共享 §6.4 从经营证据推导复评价格，再对固定现金流反解，正文与复算表同时给出。用 `python3 scripts/research_decision_review.py --t1-selection` 读取字段。可用 `python3 scripts/research_t1_selection.py 复算表.json --currency CNY` 预检，港股用 HKD。最终在原有 check 命令加 `--t1-selection`，render 不加。核对可见正文、相邻报价与经营余量，明确不报时说明替代尝试和补证条件。旧快照不加。

冻结正文另含 `stock-t1-direction: v1` 时，依共享 §6.4 逐分支核反证，正文与 counter 对齐。单变 S 核同向或取整持平，联动时按净额重算，不确定写明取证条件。原字段说明、单股预检及最终 check 命令另加 `--t1-direction`。未启用的旧合同保持原样。

冻结正文含 `stock-t1-cash: v1` 时，字段说明用 `python3 scripts/research_decision_review.py --t1-cash`。有 T1 时用 `python3 scripts/research_t1_cash.py 复算表.json --currency CNY --as-of YYYY-MM-DD --table`（港股用 HKD，日期为估值日），复制完整生成段到 §7 复算表之前。Grok 草稿输入用原草稿，省去 `--table` 看复算，由组装器插表。最终 `check` 再加 `--t1-cash`，`render` 不加。按共享 §6.4 逐条核对收款权利、付款主体和联动条件，缺口不补零，修订后重新复算与审核。折扣提示仅留校验记录。旧冻结不加新字段。

冻结普通正文含 `stock-delivery-preflight: v1` 时，字段说明、`render` 和最终 `check` 均再加 `--delivery-preflight`，按共享 §6.1 复用十进制输入，比较上沿取报价地图已舍入值并更新所需末值与经营反解。Grok 在本股工作目录提交前用 `python3 -B research_grok_preflight.py agent/grok-draft.json` 试组装，重试路径加 `retry-1/`。按 errors 一并核对并复检。只核当前草稿哈希，不替代正式验收。并行观察见 `decision_review.discount_diagnostics.pricing`，情景降幅与显式折扣按乘法合成，零收费也列，诊断异常不退回。

冻结普通正文含 `stock-t1-claims: v1` 时，字段说明和完整报告 `check` 追加 `--t1-claims`，`render` 保持原参数。Grok 用本股的完整预检核对 §7 和各路径 bridge。按共享 §6.4 对照同笔少派现金的归属与期末价值方向，再按本端原约定逐条核反证取整和是否跨档。基准 T1 与变后档位分列，未决不猜。核对估值时点、折现期数与前瞻盈利所属年度，避免将下一年盈利当作下一年末估值。冲突由原端修订并复检，不替代独立用途审核。

冻结普通正文含 `stock-numeric-review: v1` 时，字段说明、`render` 和 `check` 再加 `--numeric-review`。render 只核提供的审计，必须对完整报告执行 check。Grok 仍运行同一预检命令。按共享 §6.1 对照本端费率及每股金额、元与亿元、各期实际派发额。历史合计同句列公告总额或逐笔列每股额×当期参与股数，缺证不拼合计。按实际语义保留 R14 未解项。折扣金额相对损失区间超界仅作诊断，原端修正数字矛盾后重检。旧冻结不追加。

### 核实持仓后处理缺报价

现行普通与红利研究执行[共享 §6.1](../../../../framework/stock_research_common.md#已持仓且缺报价)。旧批次以冻结的普通正文有无独立标记 `stock-holding-disposition: v1` 为准，不追补。

- 自动研究只采用本端提示中的持仓核实结果。按本端底稿给出的参数运行 `research_consistency.py check`，追加 `--holding-check --decision-request <本批冻结的 request.json>`。禁止改用当前账户、其他端、旧报告或任务来源推定持仓。Grok 沿用本股工作区内的预检。
- 手工新研究仅在本机通过 `../ai_investment/myenv/bin/python ../ai_investment/scripts/research_holding.py --code <含市场后缀的证券代码> --as-of <估值日 YYYY-MM-DD>` 查证。代码须完全一致且 `held_as_of` 有效，不得推断账户、股数和成本。无证明跳过此专项分析。原有最终检查加 `--holding-check`，手工红利同时加 `--dividend`。程序重新查证，若持仓变化，应按核实结果调整后再验。工具失败不得声称已验收。
- 确认持有且本端 P1 为空、P1 只有区间，或明确未报 T1 时，在 §7 的 `stock-review-v1` 增加 `holding_disposition`。其余情形省略此键。不要改原 `holding` 的 T1 复算用途，不报 T1 时该键仍为 null。
- 处置对象只填八个非空单行字符串。用 `status` 复述本端 `research_controls.holding.status`。另填 `reason` 缺价原因、`thesis` 原持有逻辑及当前有效性、`evidence` 关键证据或具体缺口、`reduce_if` 减仓评估条件、`exit_if` 退出条件、`next_review` 复评日期或明确披露事件、`counterevidence` 可推翻意见的证据。七项内容分别逐字呈现在 §1 或 §7 正文，不用占位词。
- §1 单独一行写 `已有持仓处置｜中文结论`。按 `normal`、`review_required`、`unknown`、`invalidated`、`exit_required` 顺序对应“继续持有”“复核持仓”“补证后复核”“持有逻辑失效，评估减仓或退出”“要求退出”。不得从缺价或冻结直接推出退出，不推算真实减仓比例、股数或成交。

## 研究假设如何形成

1. 收入、利润率、估值锚分别列低/中/高情景、证据日期、适用口径和最脆弱假设。利润须区分经常经营、一次性收入与估值收益；不得仅复制卖方目标价。
2. 对 `d_base/r_chip/r_v5/r_gov/r_terminal`，在报告列“已在盈利/倍数中反映的风险→仍需覆盖的风险→本次取值及理由→敏感性”。无额外风险时可论证取 0，不代表缺证据默认无风险。
3. canonical 的标准/上沿/一档未给绝对数值时，先解释本公司可接受的研究区间，再选基准；从严约束选择所论证区间的上侧。所有这些是**本次研究假设**，不是用户账户参数或框架常数。若范围尚无法论证，先尝试来源支持的代理、边界或替代模型并评估重要性；仍核心不可约束才不可估，不为避免 null 任填折扣。
4. 敏感性至少展示最重要假设变化对 V50/P1 的影响，并核对是否改变结论。敏感性结果不自动成为最终 P1 区间；报告须明确最终采用的 P1 单价或区间及各值含义，不为 JSON 凑齐三档。报告原有 P1 与框架算式冲突时，先回查并在报告内裁决，导出不得静默改价。
5. 不再论证 step_down 或 P2/T2 金额。cap 缺失留在报告参数化，不影响价格计算；首笔/预留60/40以cap_final约束后的计划目标仓位为分母，预留须独立复核且扣已用预算，不因取消追加转给首笔，不生成账户执行计划。

## 模型实际涉及的股东分配

新策略范围标记下，非红利执行共享§4.1A：对主模型或R22实际使用的分配、留存、现金/股本桥核证及消重，不强制红利台账、股息利差、逐年普通股息预测或DDM交叉核验。现金不因省略红利专题而变成0，真实分配及特别派息仍须进入适用估值。红利专项交付见[红利reference](../../dividend-research/references/valuation-and-output.md)。未含新范围标记的冻结批次，直接按其原canonical/compact中的分红要求执行。

## 模型审计接口（两轨共用）

- DDM、FCFE等不在FCFF自动计算覆盖范围的方法使用 `valuation.kind=other`，reason 定位专项计算及去重并提供真实未舍入V50。audit-v3及后续的PE模型（含独立权益加减项）使用 `profit_pe`，每情景必填`equity_adjustments`（无调整[]），核利润×真实PE＋权益调整＝股权价值，不将现金折入倍数/利润。旧冻结audit-v2仍按旧接口，确有复合模型用other完整披露，不以折入PE伪装纯PE。audit-v5及后续支持的持续经营非金融FCFF须用dcf_fcff逐年复算，详见研究一致性契约；其它非PE专项算术仍由研究者核对，不能声称程序自动验证DDM/FCFE或经济假设。旧audit-v1…v3的other保留原验证，不追补DCF。

## 定稿复算

两轨使用带 `<!-- stock-decision-review: v1 -->` 的冻结普通框架时，先核同股共同未解清单，再与本端历史合并审议。其他端可读事实不含其估值和结论。各自独立选择参数，不能从他端区间倒推。按共享 §4.1B、§4.1D、§6.1、§6.4、§6.6 逐项写出证据及反证。把本端数字附在 §7 的 `stock-review-v1` JSON 围栏里，沿用价格地图 v4 和审计 v7。投研提示包含填表说明。手工可执行 `python3 scripts/research_decision_review.py` 读取同版说明。复算时给原 `research_consistency.py check` 追加 `--decision-review`，有冻结请求时追加 `--decision-request <request.json>`，手工红利无请求时追加 `--dividend`。无请求只校验表和本端历史，不能代替旧限制查验。旧冻结不加要求。

两轨按各自已采纳模型完成，沿用共享 §4.1C、§4.1D、§5.2A、§6.4 和适用的 R6。先以本端独立预测定价，再做以下核对。旧冻结批次不追加工具输入或报告字段。

1. **现价反解**。在原计价式固定其他条件，只变一个可识别量，代回未复权价格。比较“所需利润是基准的几倍”时，分子分母须同期间、同一利润流、同权益归属、同税基。跨口径必须有完整转换。缺可信转换时保留未知。若经营价值已排除投资收益，另核相应资产归属。辅助速算不能代替主模型。
2. **持有回报**。单列 T1 起点、持有期、必要回报、分配时点和期末除息后剩余价值。把报告声称的经营条件代回，核能否支持该起点。列清与解释现价时所固定的假设有何不同。无法支持时回原逻辑补判，不移动估值区间或更改必要回报凑数。按冻结 §6.4 处理仍不可论证的 T1。
3. **资产与股数**。按报表附注列已加回的总额、各自包含的同一明细及可归属金额。合并口径重合和确切重复金额分判。优先用互斥明细，归属不清时给有据范围或保留缺口。分开核对回购付款、待注销、登记注销、行权现金与既有权利，分母与现金在每个节点只调整一次。
4. **事件**。在个股研究的实际证据截止重算时距，历史重放不使用运行时钟。核公司暴露、预案和原有控制。原周报未入窗不能直接沿用，日历已过不证明发布。跨界、未知与真实披露分别处理。定稿前把有实质影响的限制和解除依据回填至原报告及相应 scope。集团净敏感性可能包含相反方向的影响。由集团利率平移推断单一币种或业务的损失上界前，先证重定价、分项方向与套保抵消范围。不能证明则仅作集团压力情景，分项保留未知。
5. **触发条件**。核对决定首笔、仓位和退出条件的数字从原表到正文、控制和跟踪项目是否一致。按指标逐项区分监管底线、公司目标和研究预警。例如，银行总资本要求不适用于核心一级资本。若用涨价覆盖率解释成本传导，按同一产品和期间核单位价格增量与单位成本增量，区分增速比、毛利率和单件毛利。分母为零、为负或销量结构变化时说明可比性。

仅按适用性使用以下本地工具。输入与复算结果留在任务工作目录，原报告相应段落写关键证据和结果。工具不代替核查原件、方法选择或正式验收。

- `python3 scripts/investment_valuation_reconcile.py --report 报告路径` 从报告中唯一的审计块取已记录的市场价、profit_pe 基准利润、同一倍数、权益调整、股本和汇率，输出隐含利润、相对基准倍数与现价隐含的资本化倍数。逐项与正文核对。以实际乘倍数的 profit 及 profit_basis 为准，确认表头与正文是否准确。工具不从自然语言猜分母。没有适用模型或价格时不能据此下结论，仍按原式核实。Grok 单股隔离目录不含仓库脚本时按同一公式手工复算。
- `python3 scripts/investment_valuation_reconcile.py INPUT.json` 读取 `{"cases":[...]}`。字段见[程序说明](../../../../scripts/investment_valuation_reconcile.py)。金额为模型币亿元，股数为股，汇率为每单位模型币折合的报价币。仅适用于“利润 × 倍数 + 净资产”及可明确拆分的资产。逐年末分配按报价币每股列示，现金未明用 null。年内不规则分配、DDM、FCFF、变化股本和其他非线性模型用各自逐期原式。容差按报告舍入精度给出，不设投资阈值。资产按互斥底层成分列出，不自动猜重叠。返回成功仅代表运行成功，逐项读 status、原报告数值对应的回代价与未决问题。
- `python3 scripts/investment_event_window.py --as-of <带时区的证据截止> --scheduled-at <预计时间> --exposure material --basis <证据> --plan ready` 仅演示有据暴露且已有预案。按实填 material、none 或 unknown，预案用 ready、missing 或 unknown。区间加 `--scheduled-until`，不知时间不填虚构时刻，已核实披露用 `--published-at`。不同事件分别计算，保留原始时区及出处。工具只描述该事件，不能解除任何既有控制。

## 基准与市场隐含条件

实际方法含canonical §4.1D/§5.2A时，报告按中性联合经营路径建立V50，利润/增长/投资/资本回报一致，不能堆叠悲观参数后再重复扣价。PE/EV倍数给同口径利润、可比和增长/分配/资本成本依据；经营NOPAT资本化不得写归母PE。分部DCF列逐年收入、EBIT/税/DA/capex/ΔNWC、经营EV、权益桥、终值及敏感性，股份支付经济成本/稀释闭合，模型选择不以贴现价为目标。

独立估值后解释市价差异，市价在全部情景外专项复核而非强行收敛。K速算不替代同模型反解；每次一个未知量，固定其他条件，列搜索边界、回代、无解/缺口及业务可达证据。终值利润率反解不能伪装完整逐年经营路径，未知TAM/份额不以市价反推唯一事实。风险及持仓控制独立保留。audit-v6及后续必填valuation_review及availability_review，数据/假设/规则修复分别说明；旧冻结按原合同，不追加字段。

## 财务定义与估值分歧复核

适用于调整后/非准则利润、口径冲突及会改变估值结论的差异；在既有事实底稿和报告估值节完成，不要求所有公司新增一份表或一轮全量研究。

- **先核定义，再验算。** 定位公司原始披露的定义段、调节表列头/单位及相关附注，记录期间、合并/归母归属、原始利润、各项加回或扣除和结果。股份支付、投资公允价值、收购摊销等以本公司本期定义为准；不能凭“经调整”名称断言包含或剔除，也不把校验器通过当作定义已验证。
- **公司披露与研究模型分开。** 公司口径、研究者为经常盈利作的调整、预测期假设分别说明。若公司加回股份支付，须说明研究估值如何处理其经济成本及稀释，不能声称公司利润已承担该成本，也不能机械再扣一遍已经在模型承担的成本。现金、限制性资产和权益调整同样核归属与重复计入；半年累计不能直接冒称单季，年化属于假设。
- **纠错须追到结论。** 原文与报告冲突时先修事实底稿，追查利润率、盈利、现金桥及每股价值的影响；影响无法可靠量化就披露边界，不按发现的调节金额机械平移整份目标价。未解决的关键事实不进入单一已验证基准；依原契约给有依据的条件情景，仍无法估值才阻断受影响报价。
- **解释差异，不强求一致。** 独立估值完成后，若已有同证券可比报告或历史基线，按证据截止/预测期间、盈利口径、现金债务、股本/汇率、方法/倍数和折扣定位主要差异，给会改变结论的参数隔离敏感性。区分事实冲突与合理假设差异；没有另一端结果不等待、不声称完成跨模型比较，不从它的目标价反推本端输入。没有经过验证的通用分歧阈值，不新设硬阈值、强行收敛价格或调整共识权重。

- **资格和报价分开核。** 仅在本端独立结论完成且已有可比资料时，分别对照 entry、add、holding。即使 P1/T1 接近，也要把改变资格的分歧落实到该端完整限制 ID、原有未解主张、证据日期与适用范围。优先核事件的实际暴露、压力测试依据和不同买入计划。记录能推翻各自判断的最小补证，不用另一端的解除替代本端复评，不引入共识门槛。

## 监控触发与交付复核

- 核同一口径的**当前状态、未来触发、触发动作、解除条件、下一检查期**。当前值已满足本期判据时不能仍描述成“等待首次发生”；上一年度已满足而本轮观察下一年度时，明确年份与本轮状态，不把旧事实当新告警。定性条件可以使用，但判断方向和比较对象要明确。
- 恶化触发与关闭告警分别表达，不能把“新增处罚→关闭告警”混成一条无条件动作。确为无需继续的旧观察，写清关闭依据；若新处罚又需复评，另明确该条件。不能由摘要措辞自动清除 audit 中的有效约束。
- 日常核心项必须有可重复取得的公开指标或明确的正式披露事件。尚不知是否公开披露的采购、套保、内部成本或研究者自建压力现金桥属于补证工作，保留在完整报告/控制中，不冒充已有可监控指标；正式披露路径已确认但窗口未到的项目仍可 current/as_of=null。单纯“本轮暂停追加”等计划状态不替代外部监控变量，原限制仍完整保留。
- 最终每端摘要按原规则最多7项，同义观察合并且保留限定；不堆叠其它端整套变量，不混拼不同阈值。source 保留可定位出处，public_search 保留真实使用的检索词；`; ;`、`待补充`、孤立占位不能充当出处或查询路径。下游去掉 URL 后也应能凭机构/文档/期间查回原文。
- 新冻结 `two-price-controls/v5` 及后续合同的正常发布、方法隔离后发布、恢复验收执行同一质量检查。手动新交付用 `stock_price_map.py check <JSON> --require-monitoring-quality`；原 v4 公开监控合同、v3 证据合同及更早冻结批次保持原门禁，普通历史 check 不追补。程序只拒绝来源/检索占位、纯标点/数字和全半角/空白/大小写造成的重复变量，不判断任意自然语言触发逻辑、来源真实性或经济上的同义关系。

## 导出 v4（四个顶层键；历史 v3/v2 原样读取）

| 对象 | 固定字段 | 语义 |
|---|---|---|
| `meta` | `schema_version, code, name, valuation_date, currency, report_path, generator` | 新交付固定`stock-research/v4`；报告路径相对仓库根；报价币种；实际宿主codex、claude、dsh或grok |
| `price_map` | `mode, reason, v50, p1, t1` | P1/T1为仅有的核心价格；无p2/t2占位字段；无仓位或证据副本 |
| `research_controls` | `entry, add, holding` | 每项为`{status,refs}`，只表达当前研究判断 |
| `monitoring[]` | `id, kind, state, variable, current, as_of, trigger, action, source, next_check` | 新交付0–7个公开可查核心项目，不凑数；另有public_search检索词，ID和变量唯一；完整条件表不受限，历史1–10项可读 |

### 价格与用途

- `mode=buy_candidate/tracking/observation/frozen/rejected/unavailable`：分别为买入型候选、跟踪、观察、冻结、否决、核心输入不足不可估；不是下单许可。除买入型可为null外，reason必须解释限制。
- 前三种模式须有`v50={low,base,high}`和非空P1对象。单一明确价用`{"base":22.42}`；原报告有明确区间才带正数、有序且成对的low/high，base同时存在须在其内。仅区间用`{"base":null,"low":20,"high":24}`，不补中点或复制三档；不同独立方案不拼区间，先在报告裁决。不得从V50、折扣、敏感性或他端报价重建P1。
- 临时市场/相关事件冻结且事实可靠时完整核算V50/V5、折扣和观察P1，mode仍frozen，能论证的T1也保留；真实硬失败/核心事实不足时不产新P1，旧frozen空值可读。rejected/unavailable不产新P1；V50可保留注明来源和失效边界的已核参考，没有则null。缺价不停止持仓逻辑检查。
- `t1={price_condition}`仅一个完整价格表达式：明确金额`股价≥30.85元/股`（CNY可用元/CNY，HKD可用港元/HKD），或`接近V50上沿时复核`、`接近V50下沿时复核`、`接近V50基准时复核`；相应V50值必须存在。金额为有限正数，CNY最多2位、HKD最多3位有效小数；不由程序暗改精度。
- 读取本批冻结方法。含共享「6.4 T1 持仓复评起点」的研究，报告先论证持有回报及其经营条件，再明确金额或选定一个可核的 V50 点位。旧冻结方法允许基准兜底时仍按旧规则交付。确实无适用价格条件时只用`当前不适用`或`本轮不提供T1报价`，报告说明原因；冻结/tracking/当前持有不卖不是撤回观察报价。公式、百分比、现价及行情日只写报告，不夹入表达式。多报价未裁决不能任选或改成无报价。
- T1的非价格事件和全部适用旧T2事件按新canonical进入报告完整条件表：加仓约束、逻辑失效、复评/减仓、退出分别保留，逐条有去向，不受7项摘要上限限制。重点项进入monitoring，当前生效/未知的控制进入冻结合同对应audit；不重新报价P2/T2。

### 研究控制与监控

新交付 audit 显式填写 lifecycle，具体判据及旧冻结批次兼容见[研究一致性](research-consistency.md)。持续研究限制/必要资格缺证才进入未解集合；纯现价与收益条件交运行时，未触发信号仅观察。buy_candidate 不表示现价已满足 P1；holding-only 复评未知不扩大建仓/加仓。有效旧限制、TEMP、R6 事后复评和 D5 重建不能因精简自动清除；多来源独立主张逐项覆盖后才解除。

- entry/add的status为`eligible/blocked/unknown`；holding为`normal/review_required/invalidated/exit_required/unknown`。refs只引用本报告稳定约束/监控ID，条件的具体暂停/取消/从严含义、解除证据仍在完整表和审计中。
- eligible仍需价格、账户、组合与执行核验；entry/add任一eligible必须mode=buy_candidate，tracking/observation/frozen/rejected/unavailable均不得eligible。只加仓受限可entry eligible、add blocked；全局freeze/reject/unavailable必须覆盖entry+add，不使用entry-only freeze。
- entry/add unknown不能增加对应暴露；holding unknown要求补证/复评，不写成已失效/已清仓。确认invalidated/exit_required阻断entry+add，持仓复评不自动等于全局冻结。eligible/normal的refs=[]；blocked/unknown/review_required/invalidated/exit_required必须有可解析依据，refs精确等于audit该scope全部blocking/unknown ID的集合，不遗漏、不混入其它scope或普通经营观察。观察依据仍可留在monitoring。
- monitoring.kind为`general/entry_constraint/add_constraint/thesis_invalidation/exit_condition`；state为`watching/triggered/cleared/unknown`。控制相关项目与同ID审计相符：triggered→blocking，unknown→unknown，cleared→有非空clearance.evidence的clear或not_applicable；watching不进入未解集合。首次不适用可不填clearance，但解除历史阻断即使用not_applicable也须有解除证据。一般经营跟踪无需伪造constraint。
- two-price-controls/v4 及后续合同的每项必须有 public_search（非空字符串）：本轮实际使用的普通搜索检索词，能够定位 source 指定的公开原文；需实际读到无需内部权限或付费订阅的正文，不能只看摘要或声明“公开”。source 记录机构、文档/指标、披露期和章节或 URL。内部订单/渠道数据、私有访谈、付费终端指标不入摘要；有报告证据时用公开替代指标，否则保留研究局限。最多7项，按估值/逻辑失效影响排序、合并重复，不跨假设凑数；全无合格项用[]并披露。完整条件、audit全部限制及解除证据不因筛除/难查询而清除或截断。
- 历史 v2/v3/v4 的 public_search 可缺，原1–10项照常读取；新v4 build最多7项，runner新合同另校验公开检索声明；旧冻结合同/提示词按原分支验收。结构声明检查不证明公开来源真实性，事实核验由研究者负责。
- current为数值、带单位文字或null；非空必须有不晚于估值日的as_of。source定位URL/公告章节/包字段；trigger含窗口、单位、方向，action明确复评、重算、暂停追加或持仓处置。next_check为日期/明确事件；未取得时current/as_of可null，报告写补证路径，不以0冒充。
- 历史有效阻断按稳定ID/scope接续，来源缺席、未再提及、unknown不表示解除；新证据明确解除才清除。方法兼容性待复评时派生版本frozen并阻断entry/add，原报告、JSON、回执与holding风险保留，不自动提升latest。

字段不重复保存完整Gate、折扣、cap、评级、证据及推导；它们继续在报告，schema简化不删除研究。generator来自实际宿主，旧v2缺来源保持缺口，历史重提取宿主不能冒充原作者。

### 旧批次与风险收紧交付

普通build只写v4。旧冻结批次必须按已验证合同读取[legacy-v3-output](legacy-v3-output.md)及[legacy-audit-v1](legacy-audit-v1.md)，显式传`--legacy-snapshot <本批run/framework-snapshot/manifest.json>`，使用原冻结方法和原prompt/input/hash。不能只保留旧prompt却让新版默认技能/writer重解释旧产物；无法恢复原合同则新建批次。历史v3/v2读取不强加v4门禁，不自动批量迁移。

报价与已验收的控制应交同一发布属主处理；报价缺失/歧义/倒挂时不伪造金额或回退旧eligible。已确认阻断/退出可交属主按其control-only事务及时收紧，旧价格及价格日期不变。该路径仍须合法completed v4：本轮报价无法确认时mode=unavailable、p1=null、t1.price_condition="本轮不提供T1报价"；audit按事实记录unavailable约束覆盖entry/add，并保留已确认holding/add约束，报告记录弃用报价及原因，通过完整审计后正常seal。failed或未验收receipt本身不能发布controls；研究者不直接写业务CSV。available_at由真实封口/原子发布属主给出，不能按估值日零点倒填。回滚代码或报价不撤销已确认风险事实。本工作区不执行生产写入。

## 大模型价格提取与裁决（组装交付前）

由执行本轮`stock-research`的大模型阅读最终报告价格节，完成提取、消歧和取值，再核对候选JSON；程序负责结构、数值与状态校验。不把程序报格式错当成模型拒绝报价。先完成下列语义自检，再填 v4 字段：

1. **逐字段确认本轮最终含义**：P1取报告本轮最终明确单价/base；仅明确区间时保留边界、base=null；无明确 low/high 不补造。T1定位明确卖出阈值/复核起点。区分`有效报价`、`明确撤回/拒绝`、`未找到`和`仍有歧义`；现价、日期、百分比、估值上沿及P1只是各自字段，不能混作T1候选。旧值、历史例子、另一端结论不冒充本轮报价。
2. **T1取值优先级**：优先取报告明确且未撤回的唯一起点。若报告按本批方法明确选中 V50 上沿/下沿/基准，才引用该点本身。按共享 §6.4 选价的报告若漏判或只列 V50，先回报告补齐理由和结论；有根据的替代仍不足以定价才明确缺价。仅旧冻结方法允许且本轮报告有有效 V50、无独立起点/拒绝/边界时，沿原基准回退并注明来源。真正明确拒绝或价格条件不适用时才交付相应无报价表达式，说明原文依据。冻结/tracking/暂停追加及“当前持有不卖”是执行状态，有明确观察报价就保留。
3. **兜底止点**：P1 多个独立报价未裁决、缺价但未明确拒绝、V50文字/对象真实冲突、只有比例而无明确数值起点、无适用V50的未知缺项，都不能靠base、任选最低值/平均值、重算或清空字段绕过。先在本轮报告内裁决；仍无法确定则用failed回执说明缺项/冲突及所需澄清，保留旧生产数据；若已有可独立验收的风险收紧，按上文合法completed unavailable交付路径完整审计，不能直接消费failed回执。研究端不把P1改成V50或他端报价。
4. **算术与精度**：例如“≥30.85元，等于上沿34.28×90%”→T1=30.85；34.28是计算锚、22.80是现价，二者都不是另一卖出阈值。用确定性十进制工具核对公式、边界与原文精度；程序负责数值一致性，大模型负责解释字段归属。自动交付CNY2/HKD3位有效小数；过精度先核对源报告并明确修订精度和理由，不让程序暗改报价。仅有90%没有明示金额，不将计算结果冒充已提取报价。
5. **清晰交付与回读**：在既有报告价格节记录所选值、状态、原文位置/引句、排除的行情/旧值及引用或兜底理由；P1明确报价写相应字段，T1写上节单一表达式，控制按报告与audit提取，不自行增加契约外审计字段。按“报告→报价提取输入→build/check→回读实际输出”逐值核对一致性。格式错时模型定向提取/消歧后重新交付，不能仅改文字使检查通过而改变经济含义。

首次输出失败后，现有一次重试会提供原错误与本轮同端暂存草稿位置。它们是未验收数据，先核对股票/生成端/日期和本轮冻结输入，只读第一次草稿并写新的retry目录；仅语义/格式问题优先定向修正，不默认重新取证和估值。缺草稿、输入/来源失效或实际研究问题按原研究流程补证，哈希/路径/结构门禁照常。重试后仍失败就保留失败回执，不循环调用模型。人工自由文本录入另按ai仓交易决策skill取值及两位小数约定，不将其三席7天规则用于自动批次。

## 报价导出工具

先完成报告和最终价格裁决，再组装临时报价提取输入，放本次 `output/stock-research-.../`；生成候选 JSON、完成回读和语义验收后，再移到未占用的最终日期路径。工具保留 P1/T1 输入报价，不读取自然语言自动猜价、不取行情、不判 Gate、不更新 latest、不覆盖文件。

```sh
python3 scripts/stock_price_map.py build --generator codex --input output/<本次目录>/quote-input.json --output output/<本次目录>/investment-<代码>-<日期>-price-map-codex.json
python3 scripts/stock_price_map.py check output/<本次目录>/investment-<代码>-<日期>-price-map-codex.json --require-monitoring-quality
```

临时输入只有`meta, mode, reason, valuation, p1, t1, research_controls, monitoring`。除valuation单位换算外与最终字段同义。P1/T1均由报告明确提供；旧discounts/step_down/p2/t2输入拒绝，不保留重推价分支。meta可省略schema_version，默认补v4；旧冻结合同只有显式legacy writer可写v3。CLI必须`--generator codex|claude|dsh|grok`并与已有meta一致；输出JSON与报告名称按代码、估值日、生成端和rN后缀配对。

runner 提供 `--execution-folder` 时，build 与 check 均带该本次尝试目录。build 验证冻结上下文及 code/市场、日期、生成端、报告与暂存输出路径后，从冻结任务确定性填充 `meta.name`；check 对现有名称严格比较，不修正。独立研究不带此参数时保持原有显式元数据。最终 exchange 仍严格比较名称及全部身份，不删除 A/H 后缀或接受模糊别名。详见 [DSH 交付可靠性 ADR](../../../../docs/adr/ADR-20261101-dsh-delivery-reliability.md)。

`valuation` 二选一：

```json
{
  "kind": "equity_value",
  "values": {"low": 486, "base": 630, "high": 792},
  "currency": "CNY",
  "unit": "100_million",
  "shares": 2214000000,
  "fx_to_quote": 1
}
```

上例只是单位接口演示，不代表本期正式研究结论。`equity_value` 是归属于普通股股东的权益价值，不能直接填 EV；unit 仅 `currency/million/100_million`，股份数为实际股数，不是“亿股”。

```json
{
  "kind": "per_share",
  "values": {"low": 19, "base": 31, "high": 50},
  "currency": "HKD",
  "unit": "per_share",
  "fx_to_quote": 1
}
```

每股模式不再传 shares。跨币种必须补 `fx_source`（出处、日期、方向）；`fx_to_quote` 定义为“1 单位输入币种等于多少报价币种”。例如 1 HKD=0.865 CNY，HKD→CNY **乘 0.865**，CNY→HKD **乘 1/0.865**。同币种只能为 1；工具无法判断经济上正确的汇率方向，必须独立用反向等式验算。

以下仅演示buy_candidate下首笔可评估、仅加仓受限的片段；ADD_PLAN_CANCELLED必须在报告audit中真实存在并有取消原因/复核条件，实际报价与状态逐项提取原报告：

```json
{
  "p1": {"base": 22.42},
  "t1": {"price_condition": "股价≥30.85元/股"},
  "research_controls": {
    "entry": {"status": "eligible", "refs": []},
    "add": {"status": "blocked", "refs": ["ADD_PLAN_CANCELLED"]},
    "holding": {"status": "normal", "refs": []}
  }
}
```

只有原文另给区间时，P1 才可为 `{"base":22.42,"low":17.29,"high":28.18}`；原文仅给 17.29–28.18 时用 `{"base":null,"low":17.29,"high":28.18}`。单价不复制成三个相同值，区间不求平均。原报告多报价、公式与明示金额不一致时先裁决，不能为了通过校验改数字。

临时冻结且可估仍论证valuation/折扣并导出观察P1/T1，entry/add均不得eligible；rejected/unavailable或事实不足的frozen不产新P1。历史v3/v2不自动转v4；明确要求重提取时逐份读原报告，保留实际空值、来源和日期，新控制缺乏证据不能补造eligible。

P1/T1统一为报价币种/股，CNY最多2位、HKD最多3位有效小数；超精度先在报告明确修订，导出不静默舍入。V50仍可十进制换算单位/股本/汇率后舍入，不参与P1导出计算。build/check拒绝非有限数、布尔伪数、重复键、错误币种/状态及退役字段；检查P1结构、T1表达式/V50显式引用和控制摘要。完整scope/refs/解除关系另由research_consistency验证。程序不能证明原文提取、事实、模型合理性或全报告一致性。

## 验收后发布到本地

- 正式报告必须含本次研究的数值、单位、来源、假设和敏感性，以及明确最终 P1/T1 与独立控制/完整条件表；不要求用户翻 scratch 才能复核价格。
- JSON 与报告同一生成端、同一版本、同一隔离后缀（如 `-price-map-codex-r2.json` 与 `-research-codex-r2.md`）；报告 §0 记录数据包和两个框架的指纹及本次证据截止。新增来源、参数或证据状态变化都不能只凭旧文件存在而复用。
- `output/indexes/investment/<市场>-<代码>/investment-<代码>-latest-<生成端>.json` 只缓存同一生成端截止日内最近合格的正式 v4/v3/v2 配对，保持与日期 JSON 完全相同；`research_paths.py latest-company --generator <生成端>` 同口径；省略生成端或指定 `unattributed` 只查旧的未标注文件，`rebuild-indexes --as-of <日期>` 按该截止日重建，找不到合格配对时清除该公司的旧缓存。选择按估值日期而非格式版本、修改时间或价格是否非空：较新的 frozen/rejected/unavailable v4/v3/v2 仍优先，禁止回退到旧的有价结果。
- v1 只可经 `latest-company --generator unattributed --include-legacy` 作为历史研究读取，不参与当前价格缓存。若日期更晚的文件仍是 v1，明确告知“最近合格价格地图估值日”和“较晚 v1 历史日”，不能把旧空值误当本次结果，或把较早 v4/v3/v2 重新标成后日期估值。隔离版不更新 latest；升级须用户已有明确授权。

输入证据与计算版本：controls-v9/audit-v6及后续按[研究一致性](research-consistency.md)接续现金税、生产性资本、五类证据状态和null折扣，新增留空前可用性复核。支持中性区间的有依据假设可记bounded并用于V50/观察P1；普通缺口优先观察补证，不直接rejected。任一价格留空，报告须说明已尝试的边界/代理/替代、重要性、可用条件结果及固定假设/失效边界、下一有效证据；确无条件结果亦解释。核心未决仍按影响范围限制，资格/持仓独立控制，条件诊断不生成正式报价。旧controls-v8/audit-v5及更早版本保留原字段/提示/验收。

新controls-v10/audit-v7在不改变价格v4的前提下，按canonical §4.1D及research-consistency的neutral_review对所有已给V50完成中性校准；旧v9/audit-v6及更早冻结不追补。资本对账、风险去重、联合路径及敏感性必须报告可见，不为通过格式撤回有依据价格或调高估值。
