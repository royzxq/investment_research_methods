# 股票维护接续与来源

本文件用于 full/refresh 的状态采用、同日修订、版本桥接；research/compare 单阶段仅研究，不自动采用结果。helper 为 `scripts/investment_maintenance.py`，标准库实现，只检查结构和来源，不判断金融语义、合并权限或执行交易。

## 三类变化

- `state_refresh`：以既有阈值/对象/动作/例外更新行情、事件日历及状态读数。全局市场约束只影响适用公司与买入资格，不自动阻断证据充分的价值研究。
- `evidence_correction`：更正错误来源、时间或错误“已执行”断言；列撤回证据及受影响结论，将缺乏完成凭证的逐股复评退回 pending。若更正改变方法定义，同时另列 method_change。
- `method_change`：任何权重、阈值、AND/OR、适用对象、动作、例外或解除路径变化。必须列 definition、economic_reason、scope、positive_case、negative_case、boundary_case、compatibility_impact 和 proposed/adopted；一个“light”名称不能豁免定义与验证。

## 跨工作区接续

1. 先核发布工作区的 canonical、compact 和依赖。关联 worktree 自动只读主 checkout 的周更档案。独立导出在本次命令环境中把 `INVESTMENT_ARCHIVE_ROOT` 指向完整的受信任档案根，保留导出目录的现行方法。不要全局设置。主项目只读调用时使用 `python3 -B scripts/investment_maintenance.py --root <工作区> diagnose --date YYYY-MM-DD` 和同参数的 `select`。
2. 对照 `archive_comparison` 的同名记录、两组待办差集、局部纠错、撤回来源，再查 `pending_reviews`。同键也要读新问题和原始控制。对账工具以 `--data-root <工作区>` 选择现行方法，核对主档案的公司交付。周更反馈默认取主档案，可用自身的 `--data-root` 显式指定归档。跨目录选择结果的 `source_root` 是该记录与引用的只读根。批次按原哈希冻结，不写回旧交接。
3. 随周更证据共享的 `investment-<日期>-archive.json` 只定位已采纳的本机修订和被撤回的具体表述。缺档时 `archive_required` 的待办数未知，先补齐档案再做接续，不得降级使用首版。本机采纳新修订后同步核对该日索引，保留修订、原件哈希、方法指纹和局部纠错。原始配对、批次与完成凭证仍留本机。无档案仍可独立研究当前市场。不得将本机闭环写成公开可验的完成。
4. 新交接在合并历史上运行 `check-continuity`，核验当前待办、全部撤回与局部纠错。若仅需传递旧语句禁用范围，可保留原 `statement_corrections` 的 company、scope、status=invalidated，source 中使用原 sha256 和指向上述已核索引的带日期 `scope_index` 引用。只能原样传递索引列明的范围，不构成完成证据。发布前在独立副本验证本期 handoff 自身的所有引用，私有原件不可随日志发布。

## 日期、修订和基线

`weekly_path(root,date,kind,revision=None)` 的 kind 为 market-research/change-decision/adaption-report/handoff。首份沿用正式名，后续 `-r2` 起；`next_revision(root,date)` 为整包分配同一 suffix。使用一次分配结果写整包，不能每写一份再次分配。同输入复用；新证据默认新 revision，不覆写旧记录。

```sh
python3 scripts/investment_maintenance.py path --date 2026-10-11 --kind handoff --next
python3 scripts/investment_maintenance.py select --date 2026-10-11
python3 scripts/investment_maintenance.py validate research/investment/weekly/2026-10-11/investment-2026-10-11-handoff-r2.json
```

严格发现允许 rN，但**发现不是采纳**。`select_adopted(root,as_of,methods)` 只选明确采用、来源哈希有效且与当前方法兼容的记录，返回 path/sha256/record 或 null；methods 是 canonical/compact 两个 `file_ref(root,path)`。它先应用所有已采用/撤销记录的 supersedes 与 withdrawn_sources，再匹配方法，防止切回旧方法时复活已撤回证据。

`select` 返回空、跨方法接续或新建 adopted 前，运行 `python3 scripts/investment_maintenance.py diagnose --date YYYY-MM-DD`。按公司、trigger_id、trigger_date 对照 last_pending_id 与原证据截止，保留未完事项及撤回范围。逐项续列 pending，取消须给具体理由，完成须有覆盖原截止的正式凭证。诊断不授予采纳、方法兼容或解除资格。

历史正式报告首次桥接：读原报告、对应变化/适配与 Git 或用户明确采纳依据；将当时真正有效的两份方法正文保存在 evidence（不能拿今天正文冒充当时原文），明确报告所用版本与哪些结论仍兼容，建立新的 adopted 记录并写 adoption_basis。无凭证时保留 null，按当前已采纳方法重新评估受影响事实；不是永久研究门槛。未合并 PR、较新日期、上期“已采纳”自述均不能单独证明方法生效。

## 本期研究反馈

完整周更在元研究前用原项目的正式档案生成一次只读索引，供元研究和变化检测定位原报告。定向刷新按受影响对象取用。单独研究、比较和适配不强制扫描整库。例中日期须替换为实际证据截止，跨工作树用 `--data-root` 指向有正式研究及冻结批次的归档根。

```sh
python3 scripts/investment_maintenance.py select --date 2026-12-12
python3 scripts/investment_maintenance.py diagnose --date 2026-12-12
python3 scripts/investment_weekly_feedback.py --after 2026-12-06 --as-of 2026-12-12
```

- `--after` 取上次确有覆盖的证据截止，不含该时点。`--as-of` 含该时点。只给日期按北京时间日终，执行当天最多到实际运行时刻。日内应使用带时区的完整时间。无有效上期截止时列明选取的历史区间，不能把差异称为周环比。复核首次晚到或补领凭证时从受影响日期向前补查。
- 仅索引可经原批次、正式 v4 报告与价格文件、财报评分卡、研究完成和验收凭证核验的结果。按研究可核时间入窗，不从估值日推断下游发布时间。只读工具输出到标准输出，临时留底用 `output/`。要作为正式证据时按本期 revision 存入 weekly 的 evidence 并核原文、哈希、日期。不要把无法带走的本地原件路径当作可直接采纳的凭证。
- `new_reports`、`new_forecasts` 与 `review_records` 分开。评分按原预测、指标、单位、期限及已记录的基准核对。未评分、不可比、缺披露或时序不清都不计成功失败。不同口径的金额、比率和每股指标不混算。重复预测与多端同一披露不能充当独立结果。
- `groups` 按同批、同证券、同冻结包及方法文件汇总。三端同组只算一次，晚到端可以对照旧端，新报告数不重复计旧端。`different_scopes` 逐项比较状态，`eligibility_diff` 仅指一端有建仓研究资格、另一端没有。回查 `deliveries` 中完整限制引用和原文，不能由状态一致推断依据一致。价格差异另按原有估值口径核对，不改变第三端触发或共识权重。
- 缺正式配对、无评分卡的早期样本与隔离修订不在上述分母。`gaps` 列出扫描到但无法核验的相关缺口，不是所有历史缺口的全集。无可比组时写“无法比较”，不得推断零分歧。无可用存档时保留缺口并继续市场研究。报告通过结构检查不等于事项完成、控制解除、已对外发布或实际交易。

### 按分歧复核

`control_reviews` 每个状态有差异的可比组只列一次。先看 `eligibility_flips` 中的首笔与追加，再看 `different_scopes` 中持有及其余差异。`entry_eligibility_diff`、`add_eligibility_diff` 分别统计该范围是否有端具备资格而另端不具备。受限与未知不同但都不具备资格。各列可能重叠。按 `evidence` 回到原文、两价文件、回执、同端基线和具体控制引用，核披露时点、旧计划、生效范围和解除依据。无旧基线时单列，不复制别端历史。旧反馈没有该列表时可按同一组原记录只读复核，不改写旧反馈。

每份交付的 `reverse_check` 按基准实际利润和权益调整反推市场要求，与资格是否相同无关。仅在支持的 profit_pe、有效价格和正利润下解读 calculated。将所需利润相对基准的倍数与市价隐含的资本化倍数分开，与原报告逐项比对。其他模型标不适用，缺数据保留未知。工具不自动判断正文对错、授予资格或撤回价格。

对依据有疑点的风险或退出条件，逐项核原表的指标、单位、层级与生效日，注明是监管要求、公司目标还是研究假设。成本传导要核单位金额增量与产品结构，不能仅凭增速比判定。回查正文、控制和跟踪项目是否用同一依据，交接受影响范围和其余仍有效的独立限制。

若有事件时差、估值代回或资产重叠问题，按[定稿复算](../../stock-research/references/valuation-and-output.md#定稿复算)核实。周报传递事件时间及预案，个股再按自身证据截止计算。复算疑点与证实的错误分别写入原变化报告，交受影响公司复评。隔离试验、无可比组和工具输出均不能核销待办。

## 逐项对账

有未决项目时，可在实际档案所在仓库使用以下命令。按本次研究证据截止替换示例时间，日内用北京时间完整时间。只读结果打印到标准输出，留底时另存本期证据。单阶段任务不用因此启动完整周更。

```sh
python3 scripts/investment_review_reconcile.py --as-of 2026-12-13T02:00:00+08:00
```

- 默认按当前两份方法指纹选择交接。没有匹配时 `issues=null`，先核 `selection` 的原因。需要定位历史时加 `--compare-handoff` 指定不晚于截止的已采用文件。若 `comparison_only=true`，只用于历史核对，不能替代当前选择。日期决定待办版本，时刻约束证据与回执可见性，回放过去某次决定还须核实际采纳时点。
- 逐项核上市代码、原规则 ID、触发日和证据截止。按 `decision_rows` 回到原问题，凭 `report_sha256` 在 `deliveries` 查原报告、价格地图、批次和冻结合同。对照 `trigger_evaluations`、`origin` 的原文位置和未解除条件，名称相同也要检查适用范围。触发日期不同的两个窗口分别验收。
- `no_verified_pair` 先补正式配对与回执。旧日期需要定向复核，方法不同另需单项兼容审查。日期和指纹都符合时仍要读公司原文及其引用。优先缺口 `finding` 只显示一项，逐个候选还要核 `covers_cutoff`、`methods_match` 和 `matches_live_methods`。历史触发方法、当时要求和今天的方法分开记录。早于评分卡的报告按原冻结合同核，不能虚构评分卡。
- 逐条写明实际答案、仍缺证据、具体行号或页码与下次核验条件。脚本不会写入 `manual_review`、改变待办、重置冷却或发布。只有正式交接可以变更研究完成状态。对应 `completion` 的报告、价格文件和原审计需要的基线、原文摘录应随交接一并核验。将间接依赖也列入 `evidence`，在隔离镜像验证原合同，避免原工作区偶然补齐缺件。公司本地档案不随 Git 自动分发。
- 周度反馈中 `strategy` 取冻结分流，缺值保留空。`currency` 和 `valuation` 保留该次正式交付的币种、V50、P1 和原 T1 条件，包括拒报。按原期限、披露日期、基准、资格和风险比较，不能把触价或研究回执当成成交。避免只追踪允许新增的公司。

## 写入前逐项接续

使用原方法作本期状态判断。若 `diagnose` 显示 `needs_recheck`，仅按独立触发证据重新核对相关待办，不能恢复已撤回来源。将新、旧事项按上市代码、原规则 ID、原触发日分开，同一公司同一规则不同日不可互相结案。一个报告可支持多项，须逐项定位它回答的不同问题。

拟采纳的完整交接先作为独立候选文件保存在 `output/`。使用 `python3 scripts/investment_maintenance.py check-continuity output/investment-handoff-candidate.json` 检查声明为 `adopted` 的候选内容。命令不写文件、不代表采纳授权，不能把方法提案伪装为已采纳。普通 `proposed` 和历史记录继续用 `validate`。新建 adopted 时 `write_handoff` 复用同一检查。

逐项接续 pending 的首次识别日期，取证截止不得倒退。completed 核原正式配对、冻结版本及受影响问题的回答，cancelled 必须有具体理由。完整承接撤回来源，不能在别处重新使用。若检查未通过先核对输入、补证或继续保留未决事项，不改旧文件。检查通过仍由研究者核经济含义与采纳依据。

## handoff 最小格式

- `schema: investment-maintenance/v1`；`id` 与文件 stem 一致；`as_of`、`revision`（首份 null，后续 >=2）。
- `status: proposed|adopted|withdrawn`，`adoption_basis` 写明确授权/采纳记录或合并提交；`supersedes` 为被替代 handoff id 列表。proposal 无权 supersede；采用修订不修改旧文件。
- `method_status: adopted`；`methods` 含 canonical/compact 的仓库相对 `path`、完整 `sha256`、`method_sha256`，必须指不可变方法副本。`freeze_methods(root,date,revision)` 从**已核验为已采纳的**工作区方法复制；它本身不证明采纳。先冻结旧方法，再编辑提案。
- `reports` 含 market_research/change_decision 的 path/sha256/as_of，可另加 adaption；`evidence` 为实际使用的其他来源 refs。`withdrawn_sources` 列撤回 refs，撤回记录本身不再作为有效证据。
- `changes` 逐项列 kind/summary；方法项另列完整定义字段与 status。`classification` 使用 `classify_changes(changes)` 生成，其中 update_needed 只代表 method_change。有独立状态和待审方法时，handoff 可 adopted，但其 methods 仍绑定旧的已采纳方法，方法项保持 proposed。
- `rule_evaluations`：rule_id、as_of、rule_status=adopted/proposed、result=triggered/not_triggered/unknown/invalidated、affected_objects、evidence。affected_objects 可用具体公司、SH/SZ/HK/A 或 all，必须覆盖被安排复评的公司；triggered 必须有证据。提案评估仅为研究，不能产生有效交易约束。
- `reviews`：company（例如 HK-06886）、trigger_id、status=pending/completed/cancelled；completed 必须有 completion.report 与 completion.price_map 的完整 ref、evidence_cutoff 和实际使用的 methods；要求完整 stock-research/v4（兼容历史 v2/v3）、证券/日期/生成端匹配、可见的0–8节与价格引用有效；v4完成验收还必须通过research_consistency.validate_report，按实际审计版本核验audit/v2、v3或v4、可见计算视图、按scope控制及基线约束接续，不能只凭外部报告/JSON配对即完成。audit-v3/v4分别属于controls-v6/v7，完成登记必须保留其原合同的显式lifecycle与完整acceptance块；缺块或仅算术通过不能完成。v3权益调整、v4逐年DCF及反解须闭合；旧冻结audit/v2及历史价格v2/v3不追补新字段，也不从日期推断旧合同新增门禁，方法兼容另按来源审查，不从周更日期推断审计版本。报告第0节需显示这两份方法的完整sha256。evidence_cutoff 必须覆盖已采纳触发与证据日期；旧报告补 dated reassessment ref 可完成受影响部分复核，不强制全文重跑。方法不同还须 compatibility_review ref。没有公司报告就 pending，不能用 meta-only JSON 或“已命中”代替。缺旧方法来源先补核，不复填当前hash冒充历史；完成研究不代表账户交易。

决策来源的日期是必填项，不能因 `file_ref(root,path)` 默认只保存内容身份而省略：reports、evidence、compatibility.review、reviews.reassessment / compatibility_review、completion.report / price_map 的 ref 必须有真实可知日期 `as_of`，且不晚于该 handoff 的 as_of；rule_evaluations.evidence 还不得晚于所属规则评估的 as_of。`withdrawn_sources` 是被撤回旧内容的身份引用，可以只有 path/sha256，不要求补造旧来源未知的可用日；撤回决定日期由 handoff.as_of 表示，支持这次纠错的 reports/evidence 仍必须带真实日期。若撤回目标显式提供 as_of，也不得晚于决定日；不能以未来正向材料回写旧日纠错决定。`as_of` 表示这份证据/审查当时已经可用的日期，不是可随意填回的财报期末日。旧公司报告的定向 reassessment 仍须覆盖 reviews.evidence_cutoff，并在 handoff 日期内可知。纯 methods/content 身份引用可无日期。completion.report / price_map 的 ref.as_of 表示实际产物已可用日期，必须不晚于 handoff；v2 配对的 meta.valuation_date 另用于估值及触发覆盖，不能拿回溯估值日冒充报告完成日。不额外要求产物日期等于估值日；旧报告仍可用当日定向 reassessment 复核受影响部分。所有引用若显式声明 as_of，均必须为标准 ISO 日期且不晚于 handoff。程序检查声明的日期链，不会自动证明源文档真实披露日；研究者仍须读原文核验，缺日期保持待补证，不捏造时间。

`write_handoff(root,record)` 校验后独占创建，完全相同可幂等返回，不同内容必须新 revision。报告、冻结来源和 handoff 一起保存/按授权发布，不能仅推一个含失效本地路径的 JSON。个股批次消费时将已采用 handoff 与来源正文一同冻结；无记录不会禁止研究，应按当前方法取证。新 adopted/supersedes 记录承接仍 pending 的复评与有效撤回，不能因换周或换方法遗漏而默认关闭；关闭必须给 cancelled 理由或 completed 凭证。发布公司结果前用 `check_adoption_lifecycle(root,as_of,frozen_record)` 核对显式撤回/替代，普通无关新状态不自动阻断发布。

## 版本兼容和局部刷新

完整正文哈希用作来源锁定。`method_fingerprint(raw)` 只排除唯一 `investment-state:start/end` 内严格 JSON 事实块：schema/as_of/evidence_cutoff/source_report/observations，观测仅 id/value/unit/observed_at/source/status。坏标记、重复键、非有限值、规则键都不能判为纯状态。旧无标记文本按全文 hash；混排 D 段、方法版本标签、阈值、例外都继续参与比较。

两个方法指纹均相同时，可接续不同状态字节版本；只凭版本标签相同不够。正文其他差异默认需审查，受影响判断重评。确属兼容澄清时可新增 compatibility 项，包含 status=adopted、reason、对方两份不可变 methods、review 报告 ref；审查说明阈值/逻辑/适用对象/动作/例外/解除条件是否改变。helper 只验证该凭证完整，不证明语义等价。

事件触发或按需 refresh 只补有关证据，不强制每日全市场研究。新证据更新受影响观察和复评队列，不凭状态变化重置公司研究历史。R21 辅助 `evaluate_repair_exit(observations,trading_days,calendar=...)` 只计算已定义的深化退出：提供权威完整交易日历并校验连续三个 A 股交易日；研究流程另核实所选窗口截至 AS_OF 是最新可用的完整三日，helper 不把全年日历末尾当当前窗口。三个交易日中各日成交>1.6万亿元、完整两融日变动>-150亿元、科创50官方收盘>=1516.2。缺口 unknown；融资代理、盘中指数、混日数据拒绝。输出 met 仅可回等待复核，旧独立重建路径及逐股买入检查照常，不由 helper 代替。

输入桥方法（canonical §4.1D / controls-v8 / audit-v5）采纳后，按新正文哈希建立新handoff；继续带回原pending、撤回证据及原触发/截止，不重写历史或冒称旧估值等价。五类输入补证及未决范围从元研究经变化检测接框架适配；隔离诊断/条件区间不是公司completed凭证。新audit-v5完成报告同v3/v4强制lifecycle和acceptance；旧合同仍按自身版本检查，不因新入口补字段。

2026-11-16可用性复核（canonical §4.1D / controls-v9 / audit-v6）仅用于新冻结。沿用五类输入及lifecycle/acceptance，任一正式V50/P1留空须有报告可见availability_review；有依据bounded可用，核心unresolved仍限制对应价格。新方法明确采纳后建立匹配正文的新handoff，旧pending/触发日期/撤回证据原样接续；方法修改不自动完成或取消个股复评，旧完成凭证按原审计核验。

2026-11-17中性校准接续：新controls-v10/audit-v7保留v6可用性复核，所有已采纳V50须完成neutral_review；完成凭证仍核lifecycle/acceptance，旧冻结v1–v9不追补，隔离对照不清除pending。新方法以明确采纳和正文指纹接续，不更新历史市场证据。
