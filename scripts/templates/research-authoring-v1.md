# 价格 v4、审计 v7 与验收 v1 的底稿

三份 JSON 已填入本批身份、报价币种、报告路径和历史报告绑定。其余数值、状态、引用和数组行由研究员按当期证据填写。原始核验、九节报告、财报评分及事实包按本批提示交付。

## 价格输入

`price-input.json` 用于 build。先按公司和冻结框架完成估值论证，再填写输入。mode 可选 buy_candidate、tracking、observation、frozen、rejected、unavailable。valuation.currency 填三档输入值实际使用的币种。每股数值用 kind=per_share、unit=per_share；权益总额用 kind=equity_value、对应的 currency、million 或 100_million 单位及实际股数 shares。fx_to_quote 表示一单位输入币种可兑换的报价币种数额，同币种填 1，跨币种使用有日期和出处的汇率并填 fx_source。使用已经换算的每股值时核对报告中的原币换算过程。无估值时 valuation 可为 null。

从本轮报告提取 P1 的明确字段和 T1 的单一价格条件。仅区间时 P1 的 base 为 null 并填 low/high；确无报价时 p1 为 null。有价字段才进 audit.p1_basis，值为对应的 low/base/high 情景名。entry/add 取 eligible、blocked、unknown，holding 取 normal、review_required、invalidated、exit_required、unknown。逐范围填入全部实际未解约束的 ID，核对 audit.release_all_of 和 acceptance.recovery.scopes。监控项 kind 取 general、entry_constraint、add_constraint、thesis_invalidation、exit_condition，state 取 watching、triggered、cleared、unknown；使用实际的 public_search，无符合项用 []。

## 审计与验收

- 将本轮已论证的估值方法映射至 valuation-models.json 的 profit_pe、dcf_fcff、other 或 unavailable。适用 PE 或受支持的持续经营 FCFF 时使用对应的可核算模型。DDM、FCFE 等专项方法用 other 承载，具体模型、情景、反证和敏感性保留在报告。PE 和 FCFF 金额均用模型币种亿元。预测调整项填有依据的条目，无项用 []。DCF 的 years 连续编号，首年为 1，每年使用 cash_tax，终值使用 invested_capital。
- input_basis 的 status 取 resolved、bounded、unresolved、not_applicable，affects 取 v50、p1、none。V50 或 P1 留空时填写 availability_review 对象，字段 decision_reason、attempts、diagnostic_summary、next_evidence。每个 attempt 填 inputs（输入键数组）、method、bounds_or_failure、impact、conclusion。已给 V50 时填 neutral_review，资本桥 status 取 reconciled、approximate、unavailable、not_applicable。未给 V50 时按适用性处理 neutral_review。
- reverse_dcf.status 取 solved、no_solution、unavailable、not_applicable。solved 的 case 填 scenario、segment_id、variable（terminal_margin）、target_price、lower、upper、parameter、modeled_price、residual。no_solution 只用前六项。两类无实算状态用空 cases。FCFF 按同一模型做反解。
- 五项 discounts.change.kind 取 initial、unchanged、new_evidence、correction、model_change、method_change。baseline.discounts 的 quote 要逐字引自冻结上期原件。风险 owner 取 revenue、margin、multiple、equity_adjustment、eligibility 或某一折扣键。
- 约束 scope 由 entry、add、holding 组成，status 取 blocking、unknown、clear、not_applicable，lifecycle 取 persistent、runtime、observation。action 取 freeze、eligibility、reject、unavailable、review_holding、invalidated、exit_required。解除时补 clearance.evidence，多来源解除按原合同填写 clearance.covers，D5 的阶段写 clearance.stage。需要约束指纹时运行 `python3 scripts/research_consistency.py claims --audit <文件>`。
- R14 applicability 取 applicable、unknown、not_applicable，stress_test 取 passed、failed、unknown、not_applicable，四类输入的 status 取 supported、bounded、assumption、unknown。calculation 有实算时填 scenario、report_quote，后者逐字引用本次报告。sources[].path 相对仓库根，sha256 绑定 UTF-8 原文摘录，quote 可在文件内逐字定位。

按具体字段查询 stock-research/references 下的 research-consistency.md、acceptance-gates.md、valuation-and-output.md。运行下列命令时使用仓库根目录和同一个 shell。首次准备底稿后填写研究内容。重新修正时保留已填底稿，已有暂存报价仍遵从 build 的只创建约束。

```sh
<!-- task-paths -->
mkdir -p "$scratch" "$(dirname "$price")"
cp -n "$forms/price-input.json" "$forms/audit.json" "$forms/acceptance.json" "$scratch/"
```

确认数据后运行，生成的展示块放入同一暂存报告一次。报告定稿后运行最后两条检查。

```sh
python3 scripts/stock_price_map.py build --generator "$generator" --execution-folder "$attempt" --input "$scratch/price-input.json" --output "$price"
python3 scripts/research_consistency.py render --audit "$scratch/audit.json" --acceptance "$scratch/acceptance.json" --price-map "$price" > "$scratch/research-blocks.md"
python3 scripts/stock_price_map.py check "$price" --execution-folder "$attempt" --require-monitoring-quality
python3 scripts/research_consistency.py check --report "$report" --price-map "$price" --require-lifecycle --require-acceptance --expected-schema stock-research-audit/v7
```
