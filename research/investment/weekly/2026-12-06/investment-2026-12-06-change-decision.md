# 元框架变化检测结果：2026-12-06

generator=codex；日期/截止均为Asia/Shanghai 2026-12-06。

## 0. 上期预备观察项复核

本次helper选中11/29明确adopted接续，来源全哈希有效且方法指纹兼容；PR78观测更新已合并。继续保留原9项公司pending、0 completed和4项历史证据撤回。R21、新连续五日美债、R20各自重新检查，不用triggered代替公司研究完成。

|既有事项|本次复核|交接|
|---|---|---|
|R21修复退出、D5原重建|12/2–4各日科创50均低于1516.2；成交1.8182/1.6282/2.0232万亿元，12/4三市两融未全|两条退出路线均未触发，D5深化/等待不变；缺数据本身不掩盖已知失败条件。|
|R2新五日10Y>5%|最新已读11/27、11/30、12/1–3为4.94/4.93/5.06/5.07/5.08%；12/4unknown|新窗不达（含4.93）；12/4未知单列；历史已触发复评开放，不重新触发全市场或自动解冻。|
|R20需求约束|11月零售和信贷未齐，仍为10月同月0.4%和同比少增3200亿元|未达；PMI不能替代。|
|紧缩退出、事件窗口|就业下修不是政策路径回撤；下次FOMC12/10北京03:00|不解除旧约束；尚未进入决议前48h，仅实质暴露对象后续按R6评估。|
|R22固定样本与相对表现|补全本周6点份额/NAV/成交；沪市18格规模核对；ETF净值与场内价方向、幅度不同|传递流动性/基准上下文，不更新P1/T1；forward return=null。|
|既有公司完成状态|原项目只读盘点，恒瑞A/H、腾讯、阿里、小米最新本地配对通过strict audit；康方和两光模块未发现Codex配对|配对存在不代表当前触发完成；旧trigger日期/方法保留，本期新增两项pending，不发动批次。|

## 1. 基本信息

市场基线：[11/29元研究](../2026-11-29/investment-2026-11-29-market-research.md) SHA256 `c2c4c214d7e92d54bea781057c9502efc6fcd879cd6bb98b0125f743765f9476`；[11/29变化报告](../2026-11-29/investment-2026-11-29-change-decision.md) SHA256 `d50e820168b3b89e5328f8d04747dc4bca3e8e3b2f4c7bc9ba1de18436b96a37`；[11/29handoff](../2026-11-29/investment-2026-11-29-handoff.json) SHA256 `c0351addb6b16caa9acc30d37b835d483ec290701d56f09b6ea5dff0a8a669ce`。

当前方法`stock-strategy-split-v4-common-v7-dcf-v4-ai-v1-pipeline-v1`，正文为`framework/investment_framework.md`、`framework/investment_framework_compact.md`；本期原样冻结于evidence/investment-2026-12-06-handoff-methods/。方法指纹分别`5d99ce758ea4fdb2a5f16b3cbd82357aab47cf765f543affd0443865112004e9`、`23784ba0e16f9e7261bb9bea4044c8de43e395ba816e4f46e3ead60caba02de4`；实际两份正文全哈希与八份依赖在handoff中绑定。只以股票同轨市场报告比较，未用ETF/期货/公司报告替代市场基线。

本次市场与公司公告取证截止12/6；行情12/4、美国国债最新已得12/3、宏观统计按各发布日期。全引用及读取状态见本期source-ledger.md；不沿用旧报告“最新”断言。

## 2. 总结论

`state_refresh=true；evidence_correction=false；method_change=false；update_needed=false；update_level=none`。

新PMI、就业修订、临床结果、监管FAQ及市场数据均落在已采纳方法内。未发现足以撤回既有证据的错误；官方修订和延迟补齐属于新可得状态，不把上期初值/unknown写成虚假证据。canonical/compact观测JSON块拟随本期事实刷新，按授权单一PR审核；正文规则、阈值、红利方法、共享分流和工具实现均不改。本期状态handoff依用户full+publish授权立即adopted，不等待观测PR。

## 3. 新旧七变量比较表

|变量|上期|本期|变化分类|
|---|---|---|---|
|MAIN_CONTRADICTION|利润修复与现金/资本回报尚未一致|需求/现金恢复仍受算力投入、美元成本和许可边界约束|state_refresh：细化传导|
|DOMINANT_RETURN_DRIVERS|选择性盈利兑现、政策/外部重估|保留；加入PFS和BIS授权边界，仍未作量化因子归因|state_refresh|
|KEY_CONSTRAINTS|投入兑现、风险窗口、修复持续性|生产恢复与订单弱并存；未来算力服务分新旧适用；R21继续失败|state_refresh|
|PRIORITY_MECHANISMS|六机制，稳态/事件/供给高覆盖|六机制保留，优先级是研究覆盖，不放宽交易资格|无方法变化|
|FRAGILE_NARRATIVE|利好投入/利润自动变普通股现金|加入“所有算力立即断供”和“PFS即全球获批”的相反过度外推|state_refresh|
|TOP_MISTAKE_TO_AVOID|重复计价、阈值即完成|保留；补全初值修订、半年与季度、回购与注销边界|state_refresh|
|PRECHECK_ITEMS|现金/资本、连续门槛、事件证据|许可与资本回报；管线及兑现；连续修复与基准|state_refresh|

ETF_LIQUIDITY_CONTEXT和BENCHMARK_CONTEXT继续与七变量并存。本期数据替换窗口但不改变定义；两个上下文详市场报告第3.2/4节和r22.json。缺前瞻假设不新增全市场冻结。

## 4. 重要变化项

|ID|old_value→new_value / direction|change_type / importance|research_meaning / downstream_impact|
|---|---|---|---|
|C01|10月PMI49.3→11月49.4，生产49.8→50.5，订单仍49.4|state_refresh / 中|供给产出回升不等同需求和现金闭环；同月零售/信贷未齐，R20不变。|
|C02|上期10月美国新增就业初值165000→修订144000；11月−6000，失业4.0%|state_refresh / 高|就业走弱与利率反弹并存；不能据此判Fed紧缩退出，不改资本成本默认参数。|
|C03|12/2–4科创50均低于1516.2；12/4两融未全|state_refresh / 高|R21 not_triggered；原重建亦not_triggered。已采纳方法无需新日历信号重启。|
|C04|11/27两融由上期未齐→本期补齐；12/4仍null|state_refresh / 中|保持每个取证时点，不改写旧unknown。历史行情重取可能微幅修订，不把新值覆盖旧冻结输入。|
|C05|康方CRL尚开放→新增不同一线鳞癌PFS积极/OS未最终|state_refresh / 高|独立适应症与权利边界，新增11/30pending；疗效、安全、获批、里程碑与分成分开。|
|C06|BIS11/19规则及公司旧风险判断→12/1FAQ明确既有服务授权期与新增服务不适用宽限|state_refresh / 高|新增HK-09988定向复评，合同是否覆盖/许可/退出成本unknown；原11/19现金流pending不改日期。听证证词非执法裁定。|
|C07|R22上期窗口→本期基金份额、NAV及价格分化|state_refresh / 中|沪市18格复核相同，深市完整原表/公司行动仍有缺口；不把份额折算当实际申赎现金，不作成分因果推断。|
|C08|海光回购/华工集团业务边界/恒瑞适应症新增披露|state_refresh / 中|回购非注销，授权非实际使用，获批非合同到账；交公司核已吸收成本和残余，不制定全市场折扣。|

本期没有同输入税损误抵、重复投入或资本归属错配的已证新纠错；若逐股后续发现，沿§4.1D单独纠错，不把本报告state_refresh当豁免。公司缺关键参数时先设有依据边界，仍不可约束才留空，不把未知预填为0。

## 5. 方法变化审议

无正式方法提案。现有§4.1B–D、R6、R20、R21、R22及创新药补充模板足以表达新事实与缺口。没有新增阈值、模型、固定损失率、股息利差或公司研究资格要求。无需改变元研究/变化检测指令：其已有现金流、AI、创新药、两项R22上下文及三类维护分类已承接本周事实。红利规则仅按已采纳方法更新证据，不触发未经授权的专项方法复评。

## 6. 不应过度反应、待复评、撤回与兼容影响

本期**11 pending、0 completed**，9项承接+2项新增。没有交易或新公司批次，168小时冷却不重置。完成须精确公司、trigger date、方法接续、证据截止及报告/JSON配对且相关事项已研究。本地目录存在6组严格审计通过配对（含医渡名单盘点）不代表发布的触发验收；company-inventory.json只保存路径、哈希及审计状态，不搬运私人公司全文到公开市场报告。

|公司|触发日期/事项|本期状态|
|---|---|---|
|SZ-300308、SZ-300502|9/24 S5548点名敞口，各1项|pending×2；最新全立法行动原件未获；本周听证不等于该法案生效。|
|SH-600276、HK-01276|9/29 Novo结算/到账，各1项|pending×2；本地新报告配对存在但原事项完成凭证未发布；新适应症不关闭旧款项核验。|
|HK-09926|10/5许可/现金|pending，原日期/方法保留。|
|HK-09926|11/16美国特定申报CRL|pending；新PFS与此不等价。|
|HK-00700|11/18三季现金|pending；本地11/22配对审计通过，未注册该trigger完成。|
|HK-09988|11/19九月季度现金|pending；本地12/1配对审计通过，半年报核心财务非新季度。|
|HK-01810|11/24财报后现金/业务核验|pending；本地11/24配对审计通过，取证截止与事项覆盖未完成发布验收。|
|HK-09926|**11/30 HARMONi-3鳞癌节点**|**新增pending**，核OS/安全/注册概率/地域分成。|
|HK-09988|**12/1 BIS远程算力授权边界**|**新增pending**，核既有合同/新服务/许可与经济后果；不推定统一断供。|

撤回：四项历史来源原样列于handoff.withdrawn_sources；本期无新增撤回。supersedes明确指向11/29handoff；不复活10/11错误证据或旧方法切换时已撤回来源。旧pending保存原方法和证据截止，required_completion_methods指向当前已采纳方法；观测块变化方法指纹不变，旧冻结报告不被强制追补新合同。若未来发生真实方法修订须单独提出兼容审议。

## 7. 结构化输出

```yaml
MAINTENANCE_CLASSIFICATION:
  state_refresh: true
  evidence_correction: false
  method_change: false
FRAMEWORK_UPDATE_DECISION:
  update_needed: no
  update_level: none
  decision_reason: 新证据可由现行方法表达；观测块刷新另走单一PR。
KEY_VARIABLE_CHANGES:
  - {id: C01-C08, kind: state_refresh, research_meaning: 见第4节逐项证据、已吸收位置和下游影响}
UPDATE_FOCUS: [采用本期状态handoff, canonical与compact观测块待审]
DO_NOT_OVERREACT_ITEMS: [初值修订不改写历史, PFS不等于获批, 回购不等于注销, 份额不等于现金, 听证不等于判决]
RULE_EVALUATIONS:
  - {rule: R21, result: not_triggered, window: 2026-12-02至2026-12-04}
  - {rule: D5原重建, result: not_triggered}
  - {rule: R20, result: not_triggered, period: 2026-10}
  - {rule: R2新连续五日, result: not_triggered, latest_date_unknown: 2026-12-04}
  - {rule: R6/HARMONi-3, result: triggered, company: HK-09926, trigger_date: 2026-11-30}
  - {rule: R6/BIS-FAQ, result: triggered, company: HK-09988, trigger_date: 2026-12-01}
PENDING_COMPANY_REVIEWS: 11
COMPLETION_EVIDENCE: []
WITHDRAWN_SOURCES: 4项历史撤回原样承接，见handoff
```

实际来源引用、方法完整哈希、逐条规则身份/状态和公司待办以本期不可变handoff为可核验交接。结构及离线验证见同包验证回执，均不证明方法投资有效性或实际账户执行。
