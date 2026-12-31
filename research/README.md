# 研究成果导航与输出契约

红利研究属于股票轨内的独立策略，复用本表的公司报告、maintenance、weekly路径与investment-前缀；主策略写报告§0，不新设research根目录。可选原始补充缓存写output/cache/investment/dividend；正式报告保留所用数据的来源、日期和哈希。跨策略复评不覆盖旧报告，generator/latest与审计语义不变。


正式研究、必要证据及持续状态保存在本目录；缓存和中间文件保存在被 Git 忽略的 `output/`。公司研究按日期优先组织，打开一天即可查看当天研究的公司；程序使用 `scripts/research_paths.py`。以下路径均相对仓库根，日期采用 Asia/Shanghai，目录按需创建。公司研究目录目前整体被 Git 忽略，只在本地保留，正式交付不等于自动入库。

股票研究入库时逐项选择正式研究结论、维护验收记录及复核所需证据。嵌套 `output/`、批量下载与提取、可重建的诊断明细留本地。共享周更交接应能在干净 checkout 中核验全部关联文件及内容哈希。依赖本地公司档案或冻结批次的交接连同必要凭证在本机保留，后续接续仍按原路径和指纹核验。

2026-11-15 估值回放的报告、计算输入、已核页摘录和结果仍可从 `investment/studies/valuation-revisions/` 查阅。各轮完整下载、提取、机械盘点与回放日志原位留本地，Git 历史中的完整新增归档见 `5b63e1b`。校验历史整包清单需要这些原件。

2026-12-13 周更已共享首版交接。r2、r3 的本地交接与证据及当天维护的本机诊断仍原位保留。共享的适配、验证与维护报告可能引用这些本地文件。已提交过的附件可从 `f180a9e` 查回，完整核验另需本机公司档案与原批次。

## 阅读入口

- 期货：[周更](futures/weekly/)、轻量刷新（`futures/refresh/`）、[快照](futures/snapshots/)、[维护](futures/maintenance/)、[基线](futures/baselines/)、[旧输出](futures/archive/)
- 股票：[周更](investment/weekly/)、[公司](investment/companies/)、[维护](investment/maintenance/)、[基线](investment/baselines/)
- ETF：[评审](etf/reviews/)、[快照](etf/snapshots/)、[专项研究](etf/studies/)、[维护](etf/maintenance/)、[历史方案](etf/archive/)
- [按日期生成的共享报告索引](INDEX.md)：不链接仅本地保存的公司产物；公司导航使用 `index --local` 生成到 `output/indexes/INDEX.md`。索引只用于导航，正文的证据完整性、市场日期和版本才决定可用性。新克隆不会包含公司产物，`latest-company` 无结果属于正常情况，不应以共享索引暗示这些报告已入库。

## 当前任务输出

| 任务 | 正式位置（research 下） | 本地产物 |
|---|---|---|
| 期货周更及单阶段 | `futures/weekly/<日期>/<日期>-{market-research,change-decision,execution-audit,adaption-report}.md` | `output/runs/futures/<日期>/<run-id>/` |
| 期货已采纳版本接续 | `futures/weekly/<日期>/<日期>-handoff.json`；旧采纳记录保留在同日 `evidence/handoff-history/` | 接续含独有选择与纠错范围，非可丢弃缓存 |
| 期货周更及独立轻量刷新（`futures_refresh.py`） | `futures/refresh/<日期>/<日期>-signal-refresh[-rN].{md,json}`，原料在同日 `evidence/` | 隔离取数工作目录 `output/futures-refresh-fetch/` |
| 期货日频盘后与补查（`futures_close.py`） | 仅在主 checkout 保存 | `futures/local-continuity/refresh/<日期>/<日期>-signal-refresh[-rN].{md,json}` 和同日 `evidence/`，台账在 `futures/local-continuity/close/<日期>/` |
| 期货 V 观察锚 | `futures/anchors/<日期>/<日期>-anchors[-rN].json`；来源计算留同日 evidence/研究报告，冻结及撤回不可变 | 共享接续后仍需核本期适用性 |
| 期货跨 worktree 本地接续 | 主 checkout 的 `futures/local-continuity/`：内容寻址来源副本、采纳索引 | Git 忽略的持续状态，非缓存；`scripts/futures_continuity.py location` 定位，不能仅留 memory |
| 股票周更及单阶段 | `investment/weekly/<日期>/investment-<日期>-{market-research,change-decision,adaption-report}[-rN].md` | `output/runs/investment/<日期>/<run-id>/` |
| AI 业务重点核验名单 | [版本、查询和周更说明](investment/tracking/ai-business/)；逐版保留证券及一手证据 | 已准备批次冻结对应证券的核验提示 |
| 股票状态、纠错及方法接续 | `investment/weekly/<日期>/investment-<日期>-handoff[-rN].json`；方法正文快照及必要来源放同日 `evidence/` | 采纳、替代和待复评凭证是持续研究记录，不是可丢弃缓存 |
| 保真审计、脚本同步 | 随本期报告；必要附件放本期 `evidence/`；data-sync 和 compact 摘要仍写适配报告原章节 | `output/audits/<轨道>/<日期>/<run-id>/` |
| 独立修复、治理、核对 | `<轨道>/maintenance/<日期>/` | 本次运行目录 |
| 期货完整快照 | `futures/snapshots/<日期>-data-snapshot.txt` | `output/cache/futures/` |
| ETF 完整快照 | `etf/snapshots/etf-<日期>-data-snapshot.txt`；日期机器读数 `etf-<日期>-drawdown.json` | `output/cache/etf/` |
| ETF 双月评审 | `etf/reviews/<评审日>/etf-<评审日>-review.md` | `output/runs/etf/<日期>/<run-id>/` |
| ETF 预注册、验证 | `etf/studies/timing-validation/`；冻结原件不重写，重跑隔离为 `-r2/-r3` | ETF 缓存及运行目录 |
| ETF 候选池研究 | `etf/studies/theme-pool/` | 本次运行目录 |
| 个股研究及复评 | `investment/companies/<估值日>/<市场>-<代码>/investment-<代码>-<估值日>-{research,price-map}-<生成端>.{md,json}` | `output/stock-research-<市场>-<代码>-<日期>-<生成端>[-rN]/` |
| 独立深度研究 | 优先具体公司或行业；未指定归属时 `investment/studies/<slug>/<日期>/investment-deep-<日期>-<slug>.md` | `output/deep-research/<日期>-<slug>/` |

目录日期与原产物日期一致，不按迁移时间或文件修改时间重命名。同一期修订留在该期；隔离版报告和 JSON 保持成对的 `-r2/-r3…` 后缀，不能混成下一期或自动提升为正式最新。公司标识使用 SH/SZ/HK 与证券代码。

公司研究示例：`investment/companies/2026-10-06/SH-601919/`。同一天不同公司并列，同一公司不同日期分别归档；附件跟随当期公司目录。报告索引按日期倒序列出公司名称、代码及报告/价格地图链接；跨日期复评继续由 `latest-company` 查找。

个股新产物按实际生成端区分：Codex 为 `codex`，Claude Code 为 `claude`，DeepSeek Harness 为 `dsh`，Grok Build 为 `grok`。例如同一公司同日分别生成 `investment-601919-2026-10-06-price-map-codex.json` 与 `investment-601919-2026-10-06-price-map-claude.json`，报告对应 `-research-codex.md` / `-research-claude.md`；JSON 的 `meta.generator` 同步标注。同端重复运行追加 `-r2/-r3`（如 `-price-map-codex-r2.json`），不同端互不占用版本号；附件使用本期公司目录内的 `evidence/<生成端>/`。

历史无生成端后缀、无 generator 字段的产物继续原样保留，视为“来源未标注”，不自动归类为 Claude。`latest-company --generator codex|claude|dsh|grok` 只查本端，缺少结果不会回退到另一端；省略参数或使用 `--generator unattributed` 只查无来源历史。跨端报告可明确作为研究材料引用，不能冒充本端结果。latest 分别为 `output/indexes/investment/<市场>-<代码>/investment-<代码>-latest-codex.json`、`-latest-claude.json`、`-latest-dsh.json` 和 `-latest-grok.json`；旧无后缀缓存只对应未标注来源的历史。

基线只放各轨 `baselines/`。普通旧报告留在原日期目录；`archive/` 仅存退出现行流程的类型，如 ETF 旧卡片、monthly-review、task-spec。旧 v1 卡片层级保留，不能据旧状态推定当前账户。历史审计 JSON 包含人工核对、豁免和原哈希，不能作为可重建日志批量删除。

## 通用技能映射

调用全局技能时先给定正式位置与临时目录，将工作流里的 `reports/`、默认 `outputs/` 映射到下表，`work/` 映射到 `output/`。不在仓库根另建平行产物树，不修改全局技能默认值。

| 技能 / 业务 | 归属（research 下） |
|---|---|
| investment-research、investment-team、earnings-review、management-deep-dive、news-pulse、单公司 checklist / quality-screen / dyp-ask | `investment/companies/<日期>/<公司标识>/`，不同业务使用不同文件名 |
| thesis-tracker | `investment/tracking/<公司标识>/`；投资逻辑是持续状态，日期检查另存或追加，不随某一期报告复制 |
| industry-research、industry-funnel | `investment/industries/<行业>/<日期>/` |
| 多公司 checklist、quality-screen | `investment/screens/<日期>/<主题>/` |
| bottleneck-hunter | `investment/bottlenecks/<主题>/`；保留总地图、watchlist、日期扫描和 deep-dive 的关系 |
| portfolio-review | `investment/portfolios/<组合>/<日期>/`；原始账户资料另行本地保存，持续状态不视为缓存 |
| private-company-research | `investment/private-companies/<公司>/<日期>/` |
| deep-company-series、wechat-article、earnings-team 的文章 | `publications/<主题或公司>/<系列或日期>/`；配图放相邻 `assets/`，研究底稿链接公司研究 |
| financial-data、团队证据附件 | 所属报告的 `evidence/`；临时提取和机械扫描放 `output/` |
| 文档、表格、图表导出 | 正式交付跟随所属报告；原始下载与临时转换放 `output/` |

技能要求交付的研究底稿、分角色报告和评审记录不能仅因“子代理生成”就视为可丢弃缓存。独立深研笔记在本地保留；正式报告必须包含关键出处及论证，不依赖被忽略笔记才能复核结论。

## 程序发现与写入

从仓库根运行；路径模块以脚本位置定位根，兼容子目录和 worktree：

```sh
python3 scripts/research_paths.py path --track futures --kind execution-audit --as-of 2026-10-05
python3 scripts/research_paths.py list --track investment --kind market-research --as-of 2026-10-05 --before
python3 scripts/research_paths.py list --track futures --kind data-snapshot --as-of 2026-10-05 --committed
python3 scripts/research_paths.py company-path --market HK --code 01952 --as-of 2026-10-06 --kind price-map --generator codex
python3 scripts/research_paths.py latest-company --market HK --code 01952 --as-of 2026-10-06 --generator codex
python3 scripts/research_paths.py latest-company --market HK --code 01952 --as-of 2026-10-05 --include-legacy
python3 scripts/research_paths.py rebuild-indexes --as-of 2026-10-05
python3 scripts/research_paths.py index --as-of 2026-10-05
python3 scripts/research_paths.py index --as-of 2026-10-05 --local
```

`list` 按日期升序，严格匹配轨道、类型和目录日期；默认不晚于截止日，`--before` 排除本期。`--committed` 要求路径与内容均和 HEAD 一致，暂存改动不算已提交。快照还核对头尾 AS_OF 与末行完整标记；ETF 的 v2.0 格式、10 天时效、指数覆盖和各市场锚仍由 etf-review 验收，路径检查不能替代业务验收。原框架审计与拟议重评按周更契约保留来源，不让归档和隔离副本进入影子账本扫描。

期货跨期优先使用 `scripts/futures_handoff.py resolve` 的明确采纳记录：保存确切报告路径、哈希、方法身份和纠错替代范围，允许显式采纳 `-rN`，不改写原始报告。`research_paths.py list` 对handoff/refresh仍只枚举严格正式名，不代表版本已验收。handoff默认只创建；明确更改采纳时用 `register --replace` 保留旧manifest并核原件未被篡改。published消费要求最新采纳记录及引用在HEAD中一致，不因它尚未提交就静默使用更旧结论。方法不兼容仅可显式作为历史事实，不继承执行状态。尚无handoff的历史期才使用原严格发现与基线回退。

轻量刷新只使用现行T/V工具生成价格筛查和原计划有效期检查，不自动完成产业、执行或账户判断。输出MD/JSON与冻结原料一并保存；同日重跑写新修订，失败不覆盖旧成功产物、不将过期信号延期。`--fetch`须有本次用户或自动化已有取数授权，使用环境文档解释器；隔离取数结果经完整性验收即可用于本次本地研究，获授权发布时连同必要原料纳入本期日志，提交后才能成为无人值守的历史交接证据。状态刷新、证据纠错、方法变更的唯一编排定义见期货skill，轻量输出不冒充schema 3完整执行审计。

股票周更用 `scripts/investment_maintenance.py` 区分状态刷新、证据纠错、方法变更。发现报告不代表采纳，`update_needed` 兼容字段只表达方法是否需要修改；无方法修改也可形成新的状态/纠错交接。同日新增证据写整个更新包的配套 `-rN`，明确采纳、替代及受影响结论，不覆盖旧日志。已采纳交接绑定确切方法正文与报告哈希；未合并提案只作研究线索。研究日志和状态交接按既有 publish 授权发布，框架正文及方法修改仍统一 PR，状态消费不等待该 PR。首次接续历史报告须明确证据截止与采用依据，不凭文件名或旧报告的“已执行”声明补造完成事实。

期货盘后与周更按各自目录独立编号。盘前和周更追查日频记录时，按主 checkout 台账的 `report` 和报告的 `source_inputs` 读取并核验哈希。旧台账仍指向 `futures/refresh/`，原件保留原位。本地备份时要同时包含台账和所引用的新旧证据。周更单独生成可共享的刷新和证据。

股票关联工作区只读主 checkout 的本机采纳记录。独立副本可用 `INVESTMENT_ARCHIVE_ROOT` 显式指向同一受信档案。周更 evidence 的 `investment-<日期>-archive.json` 只保留核对索引和局部禁用范围，详见[跨工作区接续](../.agents/skills/investment-weekly-review/references/maintenance-handoff.md#跨工作区接续)。

股票方法指纹仅排除通过严格结构验证的原位观测块；阈值、动作及混排 D 段仍在方法比较范围。正文任何其他变化需要明确兼容核对，不以相同版本标签证明规则相同。个股以估值截止内、方法兼容的已采纳交接刷新判断；没有交接时仍可按现行已采纳方法定向补证，不新增等待周更的门槛。触发、待复评、完成分别记录，完成需对应报告凭证；研究完成不等于账户执行。

期货与 ETF 取数默认拒绝覆盖同日快照。失败保留 `.partial`，旧正式文件不变；成功后才原子发布。`--no-snapshot` 不写正式快照及 latest。完整快照与必要日期 JSON 应提交；CSV 缓存、机械扫描、partial 和可重建索引不提交。

`output/indexes/` 的个股 latest 与 ETF latest 是可重建缓存。`latest-company` 默认只选截止日内最近合格的正式 v4/v3/v2 配对；`--include-legacy` 用于另查旧 v1 历史研究，不能将其作为当前价格地图。个股缓存按生成端分别重建且仅使用 v4/v3/v2，无合格配对则清除该公司该生成端的旧缓存；选择按估值日而非修改时间或价格是否非空，较新的冻结/不可估 v4/v3/v2 不能被旧的有价结果替代。较晚日期 v1 与较早日期 v4/v3/v2 并存时命令提示日期差异，不把较早估值升级到请求日期；报告索引保留并标注 v1 历史研究。隔离版须明确授权提升；提升时更新正式配对并保留被替代版本。thesis、watchlist、组合维护文件等含独有状态的文件不适用“latest 可忽略”规则。

新审计可将机械明细放 `output/audits/`，正式记录须保留人工核对、豁免理由、缺项、输入版本/哈希、生成命令和限制。未建立可复现生成器前不能删除旧证据。

## 个股复研批次交接验收

`ai_investment` 保留 `stock-research-request/v2` 的 `codex/dsh` 请求。实际参与者由已冻结的执行计划及逐股封口确定。Codex 占原 Gemini 业务席位，Grok 或 DSH 中实际完成第二份研究的一端占原 Claude 业务席位。第三端仅参与逐项定价。历史 v1 继续严格支持 `codex/claude`，原 v2 封口保持既有校验。历史不改身份，DSH 首份同端基线为 null，旧未解除控制由下游原稳定ID/scope接续。独立结果清单绑定请求原始字节哈希及确切报告/JSON 路径。只消费本轮结果，不使用七天窗口补历史来源；部分端尚无回执即缺席，不能记成拒绝或失败。单端成功可进入后续单席计算并披露。

以下 research_exchange 入口只做验收，不启动模型或调度、不更新 CSV/latest，不判断事实真实性或估值合理性：

```sh
python3 scripts/research_exchange.py check-request /path/to/request.json
python3 scripts/research_exchange.py check-results /path/to/result.json --request /path/to/request.json --artifact-root .
```

请求数据包路径相对请求所在目录，结果报告/JSON 路径相对 `--artifact-root`；均须根内、非空且 SHA-256 匹配。拒绝绝对路径、父目录穿越、逃出根的符号链接、重复 JSON 键和非有限数。请求估值日不得晚于请求创建时刻的北京时间日期；不依赖验收当天，可重放历史。

成功回执只接受日期优先目录内同生成端、同修订后缀的正式 v4/v3/v2 报告/JSON 配对，验证证券身份、名称、估值日、真实 `meta.generator`、`meta.report_path`、九节可见且非空的报告及时间顺序；HTML 注释和代码块内的标题不计章节。冻结/否决/不可估仍可以是成功研究交付，结构验收不增加执行许可。`-rN` 可作为本轮精确交付读取，不因此提升 latest。失败回执必须有理由且产物为 null；任务/端重复、错批次、错请求哈希或跨端配对均拒绝。

### GPT 综合裁决

自动队列在 `research-execution-plan/v5` 和 `gpt-synthesis/v2` 下由 Codex 完成完整主研。Grok 按同一截止日独立核对原文、遗漏、替代解释和反证，推导每股价值低、中、高区间。GPT 另开匿名初审会话，只在有决定性争点时请 DSH 独立补证或作反方检验。最终 GPT 在新会话逐方引用并重算假设、控制与报价。

补充意见经 `stock-opinion-result/v1` 验收，保存在单股执行目录的 `grok/runner/grok-draft.json` 或 `dsh/stock-workspace/agent/note.json`。公开的 `research-sealed-synthesis/v2` 用 `briefs` 绑定相应指纹。补充意见不生成交易报价、预测评分、独立控制或 latest。存量持续限制、到期财报复核、未核历史预测、Grok 缺额改由 DSH 替补等情形仍用完整报告。出现新增或待核硬限制、证据或区间不合格时，使用原有第二次尝试完成全量研究。无法形成必需交付时暂停发布。

当执行计划冻结为 `research-execution-plan/v4` 和 `synthesis=gpt-synthesis/v1` 时，Codex 主研与 Grok 独立研究各自保存原稿。GPT 另开只读会话审阅去除明显身份信息并打乱顺序的材料，判断已有证据是否充分。需要补证时，DSH 独立分析一个关键问题或构建反方情景，并保留完整独立报告。Grok 缺额由 DSH 替补时，GPT 审阅 Codex 和 DSH 两稿，不再重复派发 DSH。

最终 GPT 在新会话中审阅所有合格底稿。第 0 节逐方列明采纳、部分采纳、不采纳或待核的观点、原文及理由，交代最强反证、未决缺口、控制变化与估值重算。只以综合稿重新推导的 P1 和通过持有回报用途审核的 T1 作为本轮报价来源。未通过审核的 T1 保留在研报和回执中，不能直接消费原始数值。各端硬性限制与旧控制继续由下游逐项合并。正式价格对仍须通过完整性、顺序、时点和发布检查。配套写回支持单独保留已核验的 P1 作为观察价，缺少可用 T1 时只提醒复评，禁止用历史 T1 补齐或据此建仓、加仓。

综合稿独立保存于 `research/investment/companies/<日期>/<市场>-<代码>/synthesis/<批次>/`，作者标记 `codex`。原端 latest、历史基线、财报预测评分与周度分歧样本继续按独立研报接续，综合稿不重复计为一次 Codex 预测。查询最近经核验的正式综合价格地图用 `python3 scripts/research_paths.py latest-synthesis --market SH --code 600036 --as-of YYYY-MM-DD`，按返回 JSON 的 `meta.report_path` 打开综合研报。查询只读正式封口，排除候选批次。是否已写回和哪些价格可用，以综合封口的 `final.fields`、用途审核及下游写回回执为准。

双端底稿的私有封口位于执行目录 `synthesis/sealed/` 或 `synthesis/candidate-sealed/`。公开队列只接收一次综合封口（执行计划 v4 对应 v1，v5 对应 v2），绑定初审、必要的补证、最终报告和用途审核。初审要求的第三份交付失败或综合稿未通过验收时不发布原两端报价。启用与恢复说明见[部署说明](../deploy/README.md#启用-gpt-综合裁决)。

### 综合研究的跨期复评

新综合批次在 `framework-snapshot/manifest.json` 标记 `thesis_reviews.version=synthesis-thesis/v1`。准备时按各股估值日、请求时间和证据截止（含历史修订）的最早值，通过同级 AI 仓的 `scripts/research_prior.py` 只读核验历史发布。研究仓核验综合报告、价格地图与预测所属证券、批次和指纹，冻结在 `synthesis-priors/`。主研只增加该输入的指纹及预设中性科目与期间。自定义指标留给终审，避免将旧判断作为取证问题传递。独立端原有基线、评分及周度复评不变。旧快照不追补，重试与回放不查实时发布。

综合稿第 5 节用下列独立正文行。首次研究通常选择三至五个决定持有逻辑的假设，数量不作要求。没有可立假设且没有旧项时用“假设缺口｜具体原因”。下例的收入预测 ID 仅示意，没有关联预测时填减号。

```text
新假设 H2｜验收加快支持增长，延期且回款恶化推翻假设｜sales26｜2026年报｜分部应收账款
复评假设 H1｜未决｜保留｜年报尚未披露，原窗口未到｜维持收入路径，未确认增量｜2026年报｜营业收入
```

旧项逐个答支持、证伪或未决。保留时程序附原判据和原综合稿预测出处。替换时写“替换H2”并给出新行，终结写“终结”，两者均说明原因且最后两栏填减号。下一披露与中性取证指标分开，后者只写科目名或减号。新信息解决什么问题及对每股价值的影响由研究员判断。旧报告没有短 ID 时按其综合预测和证据审视变化，从本期建立记录。历史断点保留提示，不代替旧控制的解除证据。

第 0 节另列“跨期归因｜V50 经营与方法变化｜P1 情景与折扣｜T1 拟议持有回报”。跨轮价格单列日期，不以此解释单轮变动。用途审核和正式发布另行生效。该改动只接续单股报告与既有取证内容，普通及红利估值方法、周度跟踪对象、证据要求及交接条件不变，无需修改周度元研究。

#### 领先经营证据与财务兑现

终审可从已有假设中选一两项，用财报前能公开核实的经营变化检验判断。找不到可靠证据时不凑数。§5 在判断栏写明双向判据、影响的估值参数及后续哪一期财务结果能验证。若本轮该证券有同口径的监控项，连同判据引用其 ID。原报告指纹和原判据随假设接续，跨期不凭同名 ID 推定口径一致。§8 按假设 ID 交代下一取证来源和窗口。缺少可靠监控路径时列待补证，不为此调整正式监控或控制。

下两行分别示意两家公司的写法，不回填原报告。第一例区分月度运量与最终盈利，第二例保留尚未披露的订单金额缺口。

```text
新假设 H1｜运力扩张能带动盈利。OPS_RPK 连续两月运量增速落后于运力且客座率同比下降则下修运量与成本摊薄，量增且单位收益与成本差扩大才支持利润率上修，2027年半年报核毛利率｜-｜下一份月度运营公告｜旅客周转量
新假设 H1｜批量订单能转为现金。AI-BOND 需公开可归属终端、已验收合同和实收金额，验收及收款按期才支持上修增量，确认延期则延后现金流，2026年报核验收收入与回款｜-｜2026年报产品披露或单项重大公告｜设备验收收入
```

复评时区分先行证据和财务实绩，分别按首次公开时间核对。第二例若只披露取得订单、未分列金额或验收进度，保留未决，不能据此认定延期或利润兑现。本次综合稿已有同口径预测时，新假设行关联该预测 ID。各生成端的财报评分仍按原流程独立核算，综合判断不重复计分。以上只影响综合终审的写法，独立主研仍只收到预设中性科目和期间，周度跟踪及交接条件不变。

### Grok Build 自动补充报告

以下双端先发、按差价复核及数值汇总仅适用于未冻结 GPT 综合裁决的旧协议。独立研究、Grok 草稿装配、失败替补和事实包的要求在两种协议下均适用。

按 [生产配置顺序](../deploy/README.md#切换个股研究顺序) 冻结三个生成端。Grok 和 DSH 分别基于同股 Codex 验收事实包独立补证和估值。`grok_first` 对应 `research-execution-plan/v3` 和 `research-sealed/v3`，双端封口登记 Codex、Grok 两份回执及执行计划指纹。遇明确额度耗尽或同股 Grok 两次实际执行均失败时，封口登记 Codex、DSH 及逐股替补凭证，保留额度或两次失败的证据，终止本股第三端派发。无替补时，分歧复核的 DSH 交付沿用原 `stock-research-result/v2`，另以 `*-dsh-pricing.json` 绑定第三份报告、原封口和逐项汇总。第三端验收失败时保留双端结果。`dsh_first` 继续使用 v2 执行计划与双端封口，Grok 负责分歧复核。

双端正式封口后，以同一指标的较低报价为分母，P1 价差严格超过 15%、T1 价差严格超过 20%，或同一指标一端有报价而另一端明确无报价，任一条件成立且有可用的第三端时，该端使用同一份事实包进行补证和估值。Grok 报告第 0 节记录事实包哈希、沿用与纠错范围，正文和价格地图以 `-research-grok.md` 和 `-price-map-grok.json` 单独归档。正式配对可用 `latest-company --generator grok` 查询。

生产 Grok 在每次执行目录的 `agent/grok-draft.json` 写入证据、估值、预测与控制判断。运行器核对同一会话返回的草稿指纹，把验收输入保存为 `runner/grok-draft.json`，用共享脚本装配报告与价格地图。需要纠错时，原会话收到本地反馈并向 `retry-1/` 提交修订稿。

`dsh_first` 的双端封口只引用请求中的 Codex、DSH。两种顺序的 Grok 回执均使用单独的 `stock-research-supplement/v1`，自动任务保存在本批 `execution/<task_id>/grok/[retry-1/]queue-result.json`；队列条目的 `grok_supplement` 或 `dsh_supplement` 记录第三端终态和凭证。用 `research_exchange.py check-results <回执> --request <原请求> --artifact-root . --grok-supplement` 可核对本地补充回执。双端封口先发布，调度在 `<第三端>-review-route.json` 记录判定。完成时 `<第三端>-review-comparison.json` 汇总补证和报价差额，失败单独记录。冻结 `triggered-quotes/v1` 的计划另在原封口旁生成 `*-grok-pricing.json`，将验收回执与逐项报价绑定。写回程序在双端发布后，仅重算已触发并取得有效 Grok 报价的项目，三价取中位数、两价取均值，并保留原研究限制。

新计划 `reviewed-quotes/v2` 在三份研究验收后分别汇总 P1、T1。三份点报价取中位数，区间无基准只披露。遇明确拒报或不可估，按三份报告原文逐字段裁决，保留两份有据报价取均值，只剩一份标单家参考，共同基础存疑则该项暂缓。证据裁决和引用保存在本次第三端交付的 `runner/field-review.json`，封口和写回预演保留原始意见与逐项结果。正式 CSV 仍需完整有效两价；暂缓时发布原有价格不可用控制，独立成立的一项保留在逐项记录。框架接续标为 `needs_review` 的第三端报告归档供复核，正式价格继续采用双端结果。生产启用条件和 CLI 配置见[部署说明](../deploy/README.md#自动生成-grok-build-补充报告)。

### 明确授权的失败席位补充

`scripts/research_recovery.py correct-grok` 可在明确授权下对当日已封口的 Codex 成功、Grok 两次失败且有可核验草稿的旧任务，独立修订一次并追加恢复封口。修订历史失败须另加 `--historical-date YYYY-MM-DD`，与原批次的估值日完全一致。仍使用原始证据截止、模型与方法，授权和发布记录使用实际时间。补跑仍交付失败时，显式指定 `--fallback-dsh` 可由 DSH 接替，沿用原事实包、冻结计划和既有报价记录。原始报告、失败记录、额度与冷却保留。兼容性检查返回 `needs_review` 时仅保留隔离修订并返回状态码 2，不生成正式恢复封口。

`scripts/research_recovery.py prepare` 只恢复原 `codex/dsh` 配对中明确失败且无交付的 DSH 席位。先 `prepare` 绑定授权、原封口及方法快照的 SHA，创建 exchange/recoveries 下的独立 DSH-only 请求；`execute` 复用原模型、方法、数据包和同端基线及标准共享门禁，每席最多两次。成功研究中的拒绝、冻结或无报价不能据此重跑。原 Codex、全部失败及原封口保持不变，不重置普通调度额度或冷却。

只有验收成功的私有恢复封口才能发布 `research-sealed-recovery/v1`，分别绑定原封口、新 DSH 封口和唯一 intent。正常消费者先消费原封口再合并补充；报价库精确复用旧 Codex 来源，只登记新 DSH；同日目标行或报价来源冲突在 CSV 前 held，不覆盖人工改价。恢复后的双端报价先发布。已冻结 Grok 逐项定价的批次按同一规则复核分歧项。协议及失败边界见 [恢复 ADR](../docs/adr/ADR-20261024-research-seat-recovery.md)。

## 个股研究 CLI 执行（2026-10-07）

`scripts/research_runner.py` 在本仓准备并执行已验收请求，复用 stock-research 技能。各端均须通过原请求和冻结计划的身份与派发校验；不要只给股票代码就启动研究。

```sh
python3 scripts/research_runner.py prepare --request /absolute/path/to/request.json --runtime-config /absolute/path/to/research_runtime.production.json
python3 scripts/research_runner.py run --request /absolute/path/to/request.json --generator dsh --runtime-config /absolute/path/to/research_runtime.production.json --workers 3
python3 scripts/research_runner.py run --request /absolute/path/to/request.json --generator codex --workers 1
```

默认使用 PATH 中对应 CLI；可用 `--cli /absolute/path/to/cli` 指定安装位置。Codex/CC未显式选模型时继承既有配置，DSH使用显式模型配置与workspace-write/approval never，无需人工确认，不宣称与CC自动审批审查等价。运行需要实际凭据/网络；拒绝权限或模型失败会留失败回执，不跳过适配器的沙箱检查。`--timeout-seconds` 默认3600，超时终止本次进程组。该入口不安装定时任务、不写飞书/CSV、不提交Git。基础端的索引由原流程管理，Grok 正式配对另刷新本地 latest-grok 缓存；自动扫描、预算和失败恢复由 `research_scheduler.py` 管理。

本仓 Codex 适配器通过会话参数 `-c skills.config=...` 按名称禁用指定的 34 个技能，定时调度与手工 runner 均适用；根目录 `codex.sh` 读取同一份名单。名单维护在 `scripts/research_harness.py`，未列入的项目技能和通用投研技能不加入禁用规则，不写全局配置；Claude/DSH 沿用各自适配器。这是当前 Codex 进程的技能加载设置，不卸载插件、不禁用对应 MCP 工具，也不追改其他已运行会话。配置语义见 [官方技能配置说明](https://developers.openai.com/codex/build-skills)。

手动启动用 `./codex.sh [Codex CLI 参数或子命令]`，默认从 PATH 找 `codex`；应用内 CLI 不在 PATH 时，通过 `CODEX_CLI` 指定单个可执行文件路径，例如本机：

```sh
CODEX_CLI="/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex" ./codex.sh
```

2026-11-03 使用本机 Codex CLI 0.166.0-alpha.5.1 的独立 app-server，在禁止网络、禁止写全局配置和认证文件的条件下调用 `skills/list` 对照核验：已安装的25个名单内技能全部从enabled=true变为false，其余45个技能状态不变；没有发起模型轮次。名单中的Pages、Sites、Pets共9个云端技能未出现在离线清单，本次未验证其真实云端加载效果。两次清单均报告 `~/.agents/skills/investment-research/SKILL.md` 缺少YAML frontmatter，这是已有文件问题，此改动未处理。

2026-10-21 执行层已抽取 profile 与 harness adapter；不提供配置仍使用legacy Codex/CC默认。可给 prepare/run 或 scheduler 显式 `--runtime-config /absolute/runtime.json`，按[示例](../config/research_runtime.example.json)选择已有适配器支持的主模型/effort及子模型。新批次在 `framework-snapshot/execution-plan.json` 冻结完整选中配置并绑定原请求；已有批次按自己的计划或旧合同恢复，不受当前配置变化影响。2026-10-23起DSH已正式接入，新v2请求须选择含DSH的显式配置，例如[生产配置](../config/research_runtime.production.json)；旧v1/CC计划及原业务席位、共识与Coze规则保留。能力与继承语义见[执行配置ADR](../docs/adr/ADR-20261021-research-runtime-profiles.md)与[DSH迁移ADR](../docs/adr/ADR-20261023-dsh-research-seat-migration.md)。

Jev 默认 `auto`，Codex/Claude/DSH 均注册可审计的 `jev_research` 路由。可用 `run --jev-mode auto|off|force` 指定，或设置 `RESEARCH_JEV_MODE`（定时调度入口也继承该环境变量）；命令行优先，重试保留首次模式。批量公告/年报候选提交后由程序判断是否达到阈值，已精确定位及小批次记录跳过原因；全部候选保留，失败回退原文核验。触发参数和候选格式见 [Jev 条件路由](../.agents/skills/stock-research/references/jev-routing.md)。每端每次尝试在 `execution/<task_id>/<generator>/jev/` 留 `calls.jsonl`、排序结果和最终 `summary.json`，摘要同时进入 `process.json.jev`；retry-1 使用自己的目录。`not_requested` 表示没有提交候选，不能当作程序已评估后跳过。

Codex 运行要求 CLI 支持顶层 `--no-daemon` 和 `exec --approve-for-me`，以及结构化输出、临时会话等执行参数；本机已核验 `codex-cli 0.160.1`。旧版（例如审查环境的 `0.144.0-alpha.4`）不满足此能力契约，不能直接使用。runner 在领取任务前读取两级 `--help` 检查能力；不兼容、检查失败或超时即拒绝启动，不生成任务失败回执、不消耗本批次启动机会，可通过 `--cli` 选择兼容版本后重试。保留自动审批及独立进程清理语义，不自动降级为跳过权限检查。能力检查及命令解析通过不等于模型登录、联网研究或交付验收通过。

准备前校验请求及包，要求上游发布器标准 `packs/<task_id>.md` 路径和匹配证券的量价包标题；包内财务缺口可以进入研究补证。原始请求、包和两份框架实际正文复制到 `output/runs/investment/<估值日>/<batch_id>/`，框架与可用的已采纳状态交接及其来源保存在 `framework-snapshot/`，请求文件最后发布。每项 prompt 明确主、子研究读取这些冻结材料，不能在执行途中换读工作区最新框架；`input.json` 记录请求/包/提示词及框架哈希，`targets.json` 保存准备时在证券锁内选出的空闲版本。启动和发布前校验冻结材料，不能只要求报告抄写哈希。

发布前核对工作区与冻结方法：精确相同、仅受限观测块变化，或已有明确采纳且绑定双方方法的兼容审查时可正常交付，仍说明状态日期；同时核对冻结来源是否已被明确撤回。其余变化先记兼容性待复评，已完成研究保留为至少 `-r2` 的隔离配对，不冒充当前方法下的正式最新，也不因变化重跑整个批次。由于精确批次结果也可消费隔离版本，派生 JSON 的有价模式改为 frozen；v4阻断entry/add并保留holding风险，旧v3按其冻结协议暂停P2，原始研究与模型回执保留；不能只加一句文字警告却保留机器可读买入资格。旧 prepared 请求只有在工作区正文仍与其原指纹精确一致时才可保留旧材料并迁移出快照；原提示词按冻结的 pre-snapshot v2 模板逐字节核验，不随新版交付模板变化，原记录保持不变，运行提示词另存。无法恢复旧正文或提示词不匹配时报告缺口，要求新建批次，不伪造输入。已完成历史结果仍可按原协议读取，无需追溯重跑。

`process.json` 的 PID/状态证明实际进程启动，`events.jsonl`/`stderr.log` 保存执行原文；`cli-receipt.json` 是模型回执，不能代替正式价格JSON。正式产物仍位于日期优先公司目录；同日同端已有文件写配对隔离版本。模型只写本批 staged/<task_id>/<generator>/ 内的同结构暂存文件，JSON meta.report_path和回执使用确切最终相对路径；runner先读全并验证两份暂存字节，再复制成独立inode、以只创建的原子链接发布，拒绝覆盖旧文件。完成回执reason必须null、结论写summary；失败则reason有说明、两个路径null。报告第0节正文须绑定本批ID、包与框架指纹；输入匹配且九节/该批次冻结交付版本/配对验收通过才产生完成回执，不能把连接成功、文件准备或退出码0等同于完整研究交付。

基础端手工批次分别生成 `results-<generator>.json`，使用与本轮请求绑定的 `stock-research-result/v1|v2` 协议，不相互覆盖；缺席生成端不记失败。任务失败会留原因和 null 产物，同一批次同任务同端拒绝再次启动；修复后显式发布新批次重试，保留旧尝试。跨批同证券同端使用进程锁，执行前再次检查准备时目标未被占用。超时与SIGTERM/SIGINT统一清理进程组（含忽略SIGTERM的同组后代），清理完成后才释放证券锁；SIGKILL、断电或刻意脱离组的守护进程不作恢复保证。部分准备目录没有 request.json 则不可执行，不自动修补或覆盖。

### 两价正式交付（2026-10-18，已本地采纳）

本工作区普通新交付使用`stock-research/v4`：`meta/price_map/research_controls/monitoring`四顶层，price_map仅`mode/reason/v50/p1/t1`；P1显式单价或原报告实际区间，T1仅价格表达式，无P2/T2占位。报告保留全部加仓、逻辑失效、复评/减仓与退出条件，当时的 monitoring 为1–10项，当前新交付为0–7项，旧冻结沿原契约，均不截断完整条件；entry/add/holding摘要与audit-v2按稳定ID/scope一致。V50换算、P1原估值式、首笔/预留60/40及已有自动个股研究七天冷却期保留。新批次正式使用本协议，完成验收后更新本端latest并交原定时下游消费；不批量重写旧历史，调度节奏不变。

新批次冻结delivery_contract、prompt_template及`research_validation=stock-research-audit/v2`，继续冻结本端折扣基线。审计保留收入/利润/PE/股本桥、风险唯一归属、参数变化依据和P1算式，升级constraints的scope/action与按scope精确覆盖的release_all_of。only-add阻断不冻结entry；全局freeze/reject/unavailable同时限制entry+add；holding失效/退出阻断新增但不屏蔽卖出。clear必须有解除证据，来源缺席/遗漏/unknown不解除。具体见[输出契约](../.agents/skills/stock-research/references/valuation-and-output.md)与[研究一致性](../.agents/skills/stock-research/references/research-consistency.md)。

旧v3/v2原文、封口及audit-v1保持可读；格式版本不越过更晚估值日期。旧prepared仅按其原冻结合同恢复，运行器附加[旧v3输出](../.agents/skills/stock-research/references/legacy-v3-output.md)/[旧audit-v1](../.agents/skills/stock-research/references/legacy-audit-v1.md)指引；显式`build --legacy-snapshot <本批framework-snapshot/manifest.json>`通过绑定验证才可用旧writer。原prompt/input/hash不改，合同不可恢复则新建批次，不让活跃默认技能重解释旧研究。失败沿用原最多一次重试，不发布未验收报价。

正常报价与控制交同一属主原子发布；已验收的阻断/退出而报价缺失或歧义，必须先交付合法completed unavailable v4（p1=null、T1无报价、全部适用控制与audit完整验收）并正常seal，再交下游属主按control-only路径收紧，旧价格及日期不变；failed/未验收receipt不能发布controls，不能以报价失败保留旧eligible。研究侧不直接写业务CSV。available_at由真实封口/发布属主记录，不按估值日倒填。回滚代码/报价不撤销新风险事实。完整源码测试和影子对照不等于投资效果、真实API或生产切换验证。

### 自动研报的财报评分

新准备的 `two-price-controls/v11` 批次在 Codex、DSH 以及计划内 Grok 各自的正式 Markdown 研报中保存财报预测表与 `earnings-scorecard/v1` 数据块。每份选 2–3 项决定估值的预测，写明口径、期间、单位及当时可取得的同口径基准。正式估值不可用且无足够可辩护预测时列明缺口。普通和红利研究沿用各自的估值方法，周度元研究继续按现有条件触发个股复评。

每端单独冻结本证券历次正式报告中已到期且尚待核验的预测。收到 `earnings_disclosure` 任务时，对照发行人正式披露逐项核验。研究者记录实绩、来源、首次公开时间及该项偏差对估值、持有逻辑各自的影响。程序复算预测减实绩、绝对误差、基准绝对误差及相对基准减少的误差，生成并验收研报中的表与数据块。预告、缺披露、不可比或无法核实事前发布时间均写具体原因。未决项可在以后的正式披露继续核验。正式报告的历史版本分别保留；同一次预测已结算后不再作为未决项。评价不同模型时使用相同指标口径和预测时点。

数据块随报告和原有价格 JSON 成对发布。冻结输入位于对应批次的 `framework-snapshot/earnings-forecasts/`，按报告内容哈希和预测 ID 定位原判断。新冻结输入用生成端的成功回执证明发布时间；Codex 补发取正式发布后封存的结果时间。缺少凭证的报告列入覆盖缺口，补齐后再对账。公告只有日期且与研报同日、无法确定先后时记为 `timing_unknown`，保留至取得准确披露时刻。以往缺乏同口径或先后证据的排除项也可复核。旧研报未曾登记的字段留空，旧冻结批次继续按原合同恢复。下游行情、交易通知和模型权重沿用既有入口。

## 迁移与运行边界

[逐文件迁移清单](../docs/research-layout-migration.json)记录旧新路径、迁移前跟踪状态及前后哈希。冻结 ETF 预注册保留原文与原提交；文内旧输出路径是当时契约，由本文件映射到现行目录，不能用迁移提交冒充预注册提交。审计 JSON 的历史正文与来源哈希同样保留。

2026-10-06 公司目录改为日期优先：旧 `investment/companies/<公司标识>/<日期>/` 对应现行 `investment/companies/<日期>/<公司标识>/`。旧迁移清单与报告中的历史运行叙述保留当时路径；当前 JSON 的 `meta.report_path` 与导航使用新路径。本次本地迁移备份及逐文件校验记录位于 `output/layout-migration/2026-10-06-company-date-first/`。

本地备份位于被忽略的 `output/layout-migration/2026-10-05/`。迁移本身不授权 commit/push/PR。两个周更自动化通过根 AGENTS 和 skill 读取本契约；远端基线需包含完整迁移才能使用新规则，未提交新路径不能冒充已提交证据。

## 历史 Coze 补充

2026-12-06 起股票流程已移除 Coze 调用。已有 `research-sealed-coze/v1`、`v2` 及其证据可按历史格式读取。[历史契约](../docs/context/coze-research-automation.md)
