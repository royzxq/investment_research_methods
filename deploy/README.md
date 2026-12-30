# 自动个股研究调度

执行目录的 `runner/` 保存运行器独立验收与遥测，代理自检写 `agent/` 或原 scratch；冻结输入不改。原生完成但因验收文件冲突未发布的 Codex 产物，可在明确授权后用 `scripts/research_recovery.py restore-publication --seal <原封口> --exchange <原exchange> --authorization <授权原文>` 重新验收并追加恢复封口；不启动研究、不覆盖原失败历史，消费者保留原 DSH 记录，只补 Codex。见 [文件边界与发布恢复 ADR](../docs/adr/ADR-20261026-research-publication-restore.md)。

本仓负责研究执行，`ai_investment` 负责信号/量价包及价格写回。上游保留原 codex/dsh 双席请求，本仓在准备批次时冻结实际研究顺序。Codex 占 gemini 业务席位，第二份研究的真实生成端 Grok 或 DSH 占 claude 业务席位。第三份只参与逐项定价，保留真实 generator。历史 Claude 批次保留 generator=claude 并继续用 CC，和 DSH 不能在同一批次重复占票。请求/结果/封口 v2 与 v1 并读，详见 [迁移 ADR](../docs/adr/ADR-20261023-dsh-research-seat-migration.md)。实际模型只从运行日志观察，无可核验值则为 null。

在本仓运行（Python 3.10+，只用标准库；示例复用相邻仓虚拟环境）：

```bash
../ai_investment/myenv/bin/python scripts/research_scheduler.py plan
../ai_investment/myenv/bin/python scripts/research_scheduler.py run
```

plan 不写台账、不启动研究。run 会真实使用 CLI 账户；默认每端超时3600秒，新准备的双端批次在同股 Codex 验收后派发第二端，双端封口命中分歧才派发计划内第三端，不同股票仍可并发，各生成端合计默认及上限均为5个根研究CLI进程。候选数据包抓取仍最多并发4路。旧冻结批次保持原并行合同。CLI内部工具/子代理不计为额外研究任务；`--max-concurrency 1|2|3|4|5` 可降低并发。主线程预先准备不可变输入、维护队列与预算，实际基础席位结束后逐股封口，失败端单独披露；取消时清理全部在途进程组，等待端不领取启动claim。详见 ai_investment 的 `docs/adr/ADR-20261009-research-provider-concurrency.md`。自动调度每个生成端失败后最多重试一次（总共两次），顺序占用原并发槽，成功端不重跑；超时、非零退出及模型交付失败可重试，取消/启动前校验失败/正式发布异常不重试，正常 frozen/rejected 不重试。首轮原目录与第二次 `execution/<task>/<generator>/retry-1/`、对应暂存目录分开，完整量价包和身份不变；统一日志记录 attempt、原因和实际模型。历史无重试标志及已封口批次不追溯补跑，重试不新增名额或推迟首启动冷却；手工批次 runner 仍单次。详见 ai_investment 的 `docs/adr/ADR-20261009-research-provider-retry.md`。launchd每15分钟仅唤醒时钟门控，定时入口以Asia/Shanghai判断时间，每日05:00前直接返回且不扫描、不写台账，05:00及以后首次唤醒只检查一次（`run --scheduled`），即使没有输入也保存daily-check.json，当天不再自动检查；重启服务不启动研究。每天最多5只上市证券，两端合用1个名额；超过5只按超30天、独立AI建仓/清仓、监控/财报/其它、纯止损四档排序，未入选顺延。实际启动后失败仍占名额，纯预检未启动可释放，A/H分别计数。同一上市证券所有自动触发来源至少间隔7×24小时，从同轮首次实际启动算起；新事件、新批次和服务重启均不能绕过。先剔除冷却中的证券，再排序取最多5只，pending保留等待次日当日新包，晨检先释放前日未启动预留再合并新包，使当日唯一检查即可领取有效新输入。不含新触发契约的旧批次不自动领取；手动 research_runner 不能作为绕过额度的自动入口。

台账在 `output/research_queue/state.json`；新增 `last_started` 记录上市证券最近一轮首次启动，兼容原v1台账，不重置已有额度。历史从原runner的已校验请求/claim/process（进程记录缺失时使用entry）迁移，新runner在Popen返回后保存相同的started_at/launched_at，两端同轮取最早可信启动时刻。旧process只有预检started_at时，改以completed_at保守计算，原历史缓存同步向后校正；旧在途或缺进程证据的claim以当前检查时间保持冷却，直到证据补齐。PID证明实际启动，明确pid为空且失败不计冷却；旧一批可延长等待，不能提前准入。plan只在内存迁移，输出 `cooldown_skipped` 与 `next_eligible_at`，run原子保存并写统一日志。`sealed/` 是 ai 消费依据，`refresh-needed.json` 提供延期财报重抓线索。已开始的同批次、同请求任务恢复及双端补完不算新轮、不推进首次启动时刻，恢复时先查原 entry/process/claim；不能确认原进程终止时不重复启动。已有claim但process/PID缺失或仍是starting/pid为空时，会在每日检查与新准入前停止，要求核对尝试目录及实际进程；明确failed/pid为空的预检记录可恢复。一次性队列写盘错误也停止新派发，启动检查间隙取消不把未启动端记成最终失败。坏账或初始化后台账消失拒绝运行，不能删除台账重置额度。需要备份整个 queue、相应 `output/runs/investment` 和正式 `research/investment/companies` 文件。

定时晨检在预留配额前最多等待一次，最长 3 分钟。只考虑在此期间可结束冷却、满足当日准入且按优先级有名额的请求与指定候选。等待在原检查和队列锁内进行，取消时不占用新名额。醒来后重新读取已发布的请求，按真实北京时间检查冷却和准入，保留既有持仓重大财报例外。手工运行和预览均不等待。

`python3 -B scripts/research_scheduler.py refresh` 只读预览当前刷新清单。加 `--apply-refresh` 后在队列空闲时持锁重建 `refresh-needed.json` 与 `refresh-audit/YYYY-MM-DD.json`。不执行研究，不改原始队列、写回凭证、已用名额或当天检查标记。定时检查无论是否派发均会更新这两份文件。

- 历史请求有同批或更新估值日的正式写回凭证，或纯候选复核后来明确沿用同一份研究证据时，记为 `retired`。历史纯候选或超龄请求若已暂停监控则记为 `paused`，解除暂停后重新判断。两类均从刷新清单排除，审计文件保留理由与证据。原队列仍保留历史状态，防止旧轮次意外写回。
- 清仓核销只处理早于今天、无失败记录且唯一来源为 `sell_agent` 的请求。调度器在独立只读进程中复用相邻 `ai_investment` 的持仓校验。要求最后成交日只有卖出，卖出数量按账户和币种与卖出前一日的全部可核收盘持仓相符，卖出结单有已验证覆盖，正式及最新持仓的账户一致且均已归零，且无待确认变动。零股截图、部分卖出、重新持有、账本不完整或读取失败均保留请求。
- 成交只有日期，同日仅认北京时间 09:00 前的请求。若同一告警在卖出后再次打包，须找回卖出前同一证券、来源和事件证据的原请求，校验原批次及数据包。新包如有清仓当日或之后的持仓凭证，保留请求。审计标记 `retired / position_closed`，保留成交日和结单摘要。后续重建会重新核对，凭证失效时恢复显示。不删除历史记录，不登记研究成功，不改变冷却或配额。
- `cooldown`、`admission_wait` 和 `pending` 分别表示冷却、准入等待和排队。检查 `next_eligible_at` 和准入决定，冷却到期仅恢复资格。`failed` 和 `stale_input` 分别表示未解决的执行失败和需要核实的历史输入。审计时间取实际汇总时刻。启动前失败即使退回配额、重回队列，仍按失败汇报。无凭证时保留需求。暂停和候选结论不能核销失败、持仓或财报需求。
- 紫金矿业清仓回放可运行 `../ai_investment/myenv/bin/python -B -m unittest discover -s tests -p test_research_position_exits.py -v`。跨仓用例在临时目录模拟正式成交，不读取实盘持仓。缺少相邻仓库时跳过跨仓用例。
- 八股离线回放及边界检查可运行 `python3 -B -m unittest discover -s tests -p test_research_refresh.py -v`。

用户确认已手动接手的股票，可在同一 queue 中保存 `manual_holds.json`（`research-manual-holds/v1`）。顶层为 `schema_version` 和 `tasks`；后者按 task_id 映射 `event_key`、`reason`、带时区的 `created_at`。plan/run 均跳过这些证券的同轮信号，包括中断恢复和次日重新抓包；触发证据改变产生新事件后可正常入队。这是人工声明，不代表研究完成，不复用人工报告或伪造封口。格式损坏时停止调度。

`config/research_candidates.json` 保存人工指定的调研候选及北京时间 `research_on`。05:00 晨检先用 `ai_investment` 的同一数据包构建器抓取当日候选，再按清单顺序优先领取成功交接的证券。候选与原信号共用每日 5 只及 7 天冷却。抓包失败按股记录，原队列继续运行；手动 `run` 可在同一估值日补抓尚未交接且仍满足门禁的候选。候选研究保留正式报告与独立的 `candidate-sealed/` 封口，供本地查阅。

增加或清除人工接手记录前先暂停本服务，确认本服务在途子进程已结束，在 `queue.lock` 下备份并原子写入记录。调度器在合并新证据前核对接手旧条目的claim/process：确认已停止后结束旧自动恢复状态，已启动的记 failed并保留启动历史和额度，未启动的释放预留并改回 pending；仍存活或启动状态不明确时停止新准入。新event_key可替换该条目，但仍受旧轮七天冷却及每日额度约束，原尝试文件保留。已实际启动的名额仍保留；确认两端均没有 claim/进程记录的预留才可释放。保留旧 entry/process/claim 和输入，不修改用户手动任务。人工研究已完成且需重新允许同轮信号时，显式删除对应记录；不得自动把“已接手”标成“已完成”。

安装前先输出 plist 供核对，传入本机已验证的绝对可执行路径：

```bash
../ai_investment/myenv/bin/python scripts/install_research_service.py \
  --python /绝对路径/ai_investment/myenv/bin/python \
  --codex-cli /绝对路径/codex --claude-cli /绝对路径/claude \
  --dsh-cli /绝对路径/dsh --runtime-config /绝对路径/config/research_runtime.production.json
```

增加 `--install` 才会安装到当前用户 LaunchAgents，标签为 `com.investment-research-methods.research`；StartCalendarInterval为每小时00/15/30/45分的轻量时钟唤醒（Hour省略为通配，见[Apple文档](https://github.com/apple-oss-distributions/launchd/blob/main/man/launchd.plist.5)），实际研究检查由Asia/Shanghai时间门控和daily-check.json限定为每日05:00起一次；不依赖系统时区，兼容夏令时及半小时/四分之一小时时区。无StartInterval或RunAtLoad，运行中的实例不会重入。睡眠错过05:00时由唤醒后的首次门控补检。默认只展示plist。已安装服务可加 `--replace-when-idle` 等在途研究结束后自动备份旧plist、替换并重载；不得为更改排期取消研究。

启动脚本与 ai 已有 launchd 入口一致，只加载 `~/.zshrc` 的 export 行，不输出凭据；runner 会移除生产应用环境变量。登录状态、模型访问权限、CLI技能/工具能力及睡眠/合盖条件需在部署前实测。服务日志在 `output/research_queue/service*.log`；逐股过程保存在原 runner 目录。没有新候选时不调用 CLI。

安装后，在仓库根目录日常启停（使用PATH中的Python 3.10+，不需要额外依赖）：

```bash
./start.sh  # 重载已安装的plist，恢复每日05:00排期
./stop.sh   # 临时暂停服务，保留plist和全部台账
```

两个脚本从自身位置定位仓库，可以在其它目录用绝对路径执行。`start.sh` 和 `stop.sh` 都持有共享 `queue.lock`，可与只读备份同时执行。两个脚本还共用一把启停锁，确保一次只有一个命令更改排期。已有启停操作、研究持独占锁或定时服务仍有运行 PID 时，请等相应操作结束后重试。start不调用kickstart，不立即启动研究，不重置当日检查、额度、冷却或人工hold；stop重复执行仍成功。尚未安装、状态查询失败或启停命令失败时明确报错；修改安装路径或排期仍使用安装脚本重新渲染plist。

AI 每天07:30/22:00消费已封口结果；用户2026-10-08已明确授权真实飞书/CSV写回，取代原影子期门禁，接纳当天起的自动批次。价格/监控原始报价、派生P2和最终CSV行仍保存预览和事务回执；结构通过不能证明事实或语义正确。本仓研究进程不负责生产写入。

统一日志：相邻ai仓的 `logs/research_loop/events.jsonl`，本仓使用 `scripts/research_loop_log.py` 的标准库实现，保持与ai相同的 `research-loop-event/v1` 格式、脱敏和跨进程锁/fsync协议；独立检出无需读取ai源码。定时检查记录空检查、候选/人工接手、名额、各端结果与实际模型、封口路径；ai记录触发、飞书确认及CSV前后指纹/行值。保持原service/events/完整回执，用batch_id与task_id串联；不记录环境凭据或CLI全文。该统一日志由ai每日22:45备份，23:00日终审计。周末08:00数据包晚于每日研究检查，供人工使用，不在当天再自动领取。

七天间隔裁决及迁移边界见 [ADR-20261008-research-weekly-cooldown](../docs/adr/ADR-20261008-research-weekly-cooldown.md)。

## 单批 Sol 公告事实试点

在工作根运行 `python3 scripts/research_sol_pilot.py arm YYYY-MM-DD`，让每日调度从北京时间该日起将一次试点绑定到首个合格批次。最多两家公司由 Sol 批量提取公告事实，Astra 继续研究及定价。试点状态保存在 `output/research_queue/sol-facts-pilot-v1.json`。运行 `python3 scripts/research_sol_pilot_metrics.py --save` 可刷新 `output/audits/investment/sol-facts-pilot-v1/metrics.json`。

- **返查次数**按打开原件的次数计。同次打开一份公告核对多个字段或页码计一次，再次打开另计。额外网页或 PDF 返查用本次 CLI 的工具事件和来源登记。缺少登记或已知原件打开记录的用途有歧义时，合计为 `null`，保留可核实的分项。自定义脚本或无法直接识别的资料读取需在批后对照工具记录复核。
- **未缓存输入**逐次取 CLI 的 `input_tokens - cached_input_tokens`。每家公司汇总一次 Sol 抽取、Astra 各次主研究及各次 T1 复核。已计量的终态失败也记入支出。缺用量时保留已知小计，精确总数为 `null`。同批变化率仅在两组均有完整交付和用量时计算。同公司历史对照使用相同策略及主模型配置，两边均扣除 T1。
- **关键反证**按本批独立核验的原件与最终报告逐项比对，记录引句、位置、影响、Sol 抽取范围及 Astra 最终是否补回。尚未审阅的公司保留未知。

## 自动生成 Grok Build 补充报告

### 启用 GPT 综合裁决

先确认相邻 `ai_investment` 写回进程已加载同时支持 `research-sealed-synthesis/v1` 和 `v2` 的版本。旧常驻进程需要按该仓部署流程在安全窗口重载。随后在[生产配置](../config/research_runtime.production.json)顶层保留 `"research_order": "grok_first"` 并设置 `"synthesis": "gpt-synthesis/v2"`。切换到 `gpt-synthesis/v1` 可恢复各端完整研报。本仓调度每次启动读取配置。移除 `synthesis` 字段可将尚未准备的任务切回原协议。切换配置不会升级或降级已冻结的批次，不可为回退目的重签或复制私有基础封口。

执行计划 v5（补充意见）与 v4（各端完整报告）适用于 Codex、Grok、DSH 自动队列，主研、初审、终审沿用冻结的 Codex 主模型和推理强度。三端都须配置 T1 审核，只有正式研报执行该项。仅在两端均提交正式研报时，原 15% / 20% 和一报一拒保留为提示。补充意见不参与报价比较，初审同时看通过用途审核的差异、持有理由、首笔与追加资格、风险折扣与经营假设是否抵消、共同盲点。模式 `none` 直接终审，`independent` 派独立补证，`counter` 派反方压力测试。每股只占一个名额，评审、必要的 DSH 及综合稿生成串行共用一个并发槽。终审跨过写回时间窗时等待下一次消费，不提前发价。

单股目录的 `dsh-review-route.json` 记录初审问题、理由、引文及输入指纹。`synthesis/decision/` 保留匿名材料、草稿及审核凭证。恢复时按冻结计划重验原报告、原路由及已验收交付。初审、必要的补证和终审都通过，才可消费[综合稿与封口](../research/README.md#gpt-综合裁决)。中断保留原批次，已终结的失败沿用原冷却及新输入规则。失败不得将私有旧格式封口提升到公开目录。下文的双端先发和数值汇总仅用于未启用综合裁决的批次。

### 补充意见与完整研究

新准备的 v5 计划冻结 `triage=stock-synthesis-review/v2`。旧计划无此标记，恢复时继续按原规则校验。Grok 缺席时 DSH 仍承担完整第二席，保留两席初审，禁止再派第三席。正常双席由 GPT 先核两方原文，再按下表选一个决定性争点。程序从 `kind` 推导派发模式，价差仍只用于定位分歧。

| 初审分类 | 去向 | 适用情形 |
| --- | --- | --- |
| `resolved`、`judgment`、`unavailable` | 直接终审 | 已有材料可裁决、仅为参数偏好，或仅缺未来实绩及非公开材料且无可检验的替代证据。保留未决事项和原有限制。 |
| `disclosure`、`rebuild` | 独立补证 | 有尚未核验的截止日前原件，或可用已披露数据独立重建一项影响判断的关键口径。 |
| `counter` | 反方检验 | 双方依赖相同脆弱假设，存在可检验、足以改变判断的反证。 |
| `hard_risk` | 直接完整独立研究 | 具体证据指向新增、遗漏或错误解除的首笔、追加或持有硬限制，需要独立核查。 |

派发须提供 `target`、`test` 和一条中性问题，说明可核资料或复算方法、什么结果会改变哪项判断。直接终审时目标为 `none`，检验和问题留空。两个席位的逐字引文和初审理由始终必填。初审不合格仍只重试一次，不能当作跳过。初审理由、检验预期和来源映射不传入 DSH 或终审。

DSH 专项不报价。新意见用 `resolution` 区分已回答 `answered`、有条件结论 `bounded`、无法可靠设界 `material_gap` 和估值基础失效需重建 `reprice`。有条件结论必须说明范围或压力情景、影响、缺失证据和推翻条件，由终审复核。后两项即使误填 `escalate=false` 也升级。显式升级、任何风险检查升级、交付或证据未通过均不能靠有条件结论放行。原有存量限制、财报复核、替补及最多两次尝试保持不变。

补充意见保留原文与原始 SHA256。验收先核回执和事实包，正文与 Grok 估值计算式都可引用事实。仅过滤确实存在于本批事实包且未被引用的多列编号，保留全部新增原文，实际证据仍须为 1 至 40 条。未知编号、引用失效、超限或缺少分析不予放行。完整 DSH 研究分节暂存，升级时可按回执复用自己的补充意见作为待核线索。单步触顶以 `dsh_max_tokens` 区分，不增加自动重试次数。

### DSH 完整研报回执纠错

DSH 返回 `completed`、`reason=null` 且把两个路径都写成冻结的研报路径时，运行器只用该次冻结的 `price_map_path` 纠正回执副本。原始 `cli-receipt.json` 保留。校验通过后，`runner/receipt-path-correction.json` 记录原始回执摘要、纠正后的回执和两份文件的指纹。仍须通过原有的身份、暂存文件、报告一致性、证据与 T1 用途审核。缺文件、其他路径错误或错误身份仍会失败。补充意见沿用双空路径。

已终结的 v5 第三方 DSH 重试若仅因这项误填失败，授权补跑时可单独保存 `retry-1/receipt-recovery/` 验收记录。回读时须与原失败进程、回执、冻结目标、T1 审核及原路由逐项核对。原失败记录保持不变，用量统计按实际模型调用计数。恢复不重置名额和冷却。

对于已终结、完整研究在第二次尝试中触顶的 v5 第三方 DSH，授权补跑可在 `retry-1/continuation/` 保留同会话续交，原失败记录不变。回读核对原失败事件、会话前缀、新完成回执、冻结目标、已验收报告和 T1 记录。若原意见只因列出过多编号而失败、重试触顶且无完整交付，可在 `note-recovery/` 重验原始补充意见，不生成模型报价。两条路径均保留原配额、路由和冷却。

若同日周更明确取代冻结接续，仅在逐股复核后允许使用 `synthesis/maintenance-review.json`。记录锁定任务、请求、原接续与新接续哈希、当前全部框架哈希、复核依据和保留冻结截止日的决定。发布前复核采用状态、原方法对、观测区外内容、其他依赖、撤回与纠错、个股复评。方法变化、撤回、个股专项复评或缺少复核时仍保持拦截。

### 分阶段 token 用量

新初审的最后一次调用和相应 DSH 尝试用 `dsh_triage` 记录争点分类。通过专项内容校验的 DSH 意见另记 `brief_resolution`。按 `brief_outcome` 区分验收通过、主动升级、风险检查、关键缺证、估值重建和交付失败。续交单列 `continuation`，累计会话计数扣除原重试计数。原记录绑定异常或计数倒退时标为缺失。复用原回执的验收不新增调用。

运行 `python3 scripts/research_token_usage.py --date YYYY-MM-DD` 从既有日志只读复算，可加 `--batch <批次>` 或 `--json`。调度结束时自动写入 `output/audits/investment/<估值日>/token-usage/<批次>.json`，逐股保留每次调用和阶段合计。阶段包括财报取证、主研、独立分析、初审、专项补证或替补、终审及各正式报价的 T1 用途审核。未派发阶段不计调用。失败和升级重试按实际调用计入。

`known` 汇总有可核数据的调用。缺失、冲突和不完整计数列入 `missing`，此时 `total` 为空。Codex 输入扣除缓存读取，思考用量已含在输出内。Grok 取终态汇总，DSH 使用绑定的会话统计（含子会话）。缓存读写单列，缓存写入仅含单独上报的值。`uncached_plus_output` 便于同口径比较，不含缓存读写。各端原生计量不同，外部搜索等无独立用量的开销无法覆盖，不据此估算账单。计量失败不影响研究验收。

### 切换个股研究顺序

切回旧协议时，先移除 [生产配置](../config/research_runtime.production.json) 顶层的 `synthesis`，再按下表选择 `research_order`。本机定时入口每次调度读取一次配置，无需重启。手工调度要显式传入同一份 `--runtime-config`。已准备的批次始终按原执行计划恢复，同批未开始的股票也沿用原顺序。切换不重置每天 5 只的名额、7 天冷却或当日检查标记。

| research_order | Codex 通过验收后 | 分歧复核 | Grok 明确报告额度耗尽 |
|---|---|---|---|
| `grok_first`（生产） | Grok | DSH | DSH 接替第二席，停止派发第三份 |
| `dsh_first`（回退） | DSH | Grok | 保留基础结果，跳过该次调度中尚未启动的 Grok |

省略该字段沿用旧配置行为。未知值拒绝准备新批次。`grok_first` 需要三个已启用的模型和支持 `base-divergence/v3`、`reviewed-quotes/v2` 的 Grok 配置。两套顺序都先发布双端结果，再比较两份已验收价格地图。沪深和港股采用同一规则，P1、T1 任一项命中即派发一次第三端。

- 两端都有可比数值时，比较同一指标的高价与低价。以较低报价为分母，P1 价差严格超过 15% 或 T1 价差严格超过 20% 即触发。价差恰好等于对应阈值时跳过该项。P1 使用基准价，T1 使用明确数值或报告明确引用的 V50 档位对应值。
- 一端给出该项报价，另一端在已验收的交付中明确无报价或 T1 不适用，即触发。两端都明确无报价，该项一致。仅给区间的 P1 算有报价，缺少基准价时记录数值比较缺口。历史 T1 文字无法唯一解析时也记录缺口。
- 收盘是否触线，以及首笔、追加、持有状态和研报定性结论均留在原研究流程。仅有比较缺口时跳过。缺少整端有效交付时记录 `incomplete_pair`，当前轮次在取得有效恢复封口后可于下次调度重新判定。

历史计划按冻结的路由版本恢复和校验。v2 沿用 P1、T1 各 10% 的阈值，v1 沿用原判据。各生成端共用原并发上限，基础任务优先。第三端失败单独计入 `supplement_failures`，保留双端结果。Grok 明确报告账户额度或余额耗尽时，回执标记 `grok_quota_exhausted`，本轮停止重试。该次调度中待启动的 Grok 记录为 `skipped_quota_exhausted`，已启动的进程按各自回执收尾。Grok 为第二端时，遇到这两种情况会先记录每股 `quota-fallback.json`，绑定原额度错误与执行计划，再派发 DSH。恢复时沿用已经确认的替补。下次调度的新任务重新尝试 Grok。普通 HTTP 429、超时及交付验收失败先重试一次。Grok 为第二端且两次实际执行均失败时，凭两份进程记录标记 grok_attempts_exhausted，仅本股改由 DSH 替补，不停用其他股票的 Grok。取消、预检未启动、发布异常和已经验收的冻结意见不会触发替补。替补不再参与第三端复核。仍只有一个基础端成功时，调度摘要 partial_successes 记录缺席端及原因，写回沿现有通知渠道提示并去重。

单股执行目录按第三端保存 `dsh-review-route.json` 或 `grok-review-route.json`，其中有输入指纹、双端报价、价差百分比、触发原因及比较缺口。第三端收到中性的核查问题，独立使用同股行情、已验收事实包、冻结方法和本端历史材料。补充验收后，`<第三端>-review-comparison.json` 并列三份判断、价格差额及补证说明。新计划冻结 `reviewed-quotes/v2`。派发条件保持原门槛，三份报告定稿后两项独立汇总。三份有效点价取中位数；缺基准的区间不取中点。存在拒报且有其他点报价时，调度沿用本批冻结的 Codex 模型和推理强度，以只读模式对三份已验收报告复核，记录原文摘录、保留的席位及理由。两份证据成立取均值，一份成立标单家，全部存疑则暂缓。裁决失败只重试未通过的字段一次，仍失败则记录技术原因并暂缓该项。消费封口只回验既有裁决。完整两价和研究控制仍由原 CSV 发布入口校验；一项暂缓时逐项结果留在封口，收紧报价可用性控制。旧 `triggered-quotes/v1` 仅重算其触发项。

离线重放执行 `python3 scripts/research_grok_review.py replay`。可用 `--output <文件>` 保存逐股明细。该入口只读封口及其绑定的制品，输出正式和候选样本各自的分母、首次封口与恢复后的结果。

生产计划的三个研究端各自冻结 `t1_reviewer`。交付数字 T1 时单独调用只读 Codex，使用本份报告可见正文、价格条件、币种和金额核验持有回报复评用途。每席结果清单绑定原始 T1、判定、理由及原文摘录，恢复和写回重用已记录判定。基础发布与第三端定价只聚合通过的数字，该席 P1 独立。无报价免复核，其他用途、含混或技术失败均排除该席 T1。旧批次按冻结的模型配置重放。

Codex 原生失败诊断明确报告账户额度耗尽时，任务保留失败和供应商提供的恢复时间提示，跳过当前尝试的立即重试。普通限频及暂时执行错误继续走原重试规则。

Grok Build 进程使用 `--permission-mode auto` 和 `--sandbox workspace`。只有采用 `base-divergence/v3` 与 `reviewed-quotes/v2` 的单股草稿，在核实启动目录及未占用的文件路径后，额外允许编辑本次 `agent/grok-draft.json` 和运行精确命令 `shasum -a 256 agent/grok-draft.json`。重试使用 `retry-1/` 前缀，授权补跑使用独立目录。其他配置沿用自动判定。其余工具仍受 CLI 权限、钩子与管理策略约束。需要交互且未交付时按失败处理，不能自动升级为全部放行。工作区沙箱仍允许联网和读取工作区外文件。每次尝试的 `process.json` 记录请求模式和附加规则，不代表实际批准结果。

运行器从 PATH 查找 `grok`，调度 CLI 也接受 `--grok-cli /绝对路径/grok`。Grok Build 使用本机 CLI 的模型和推理设置，实际模型取自事件流；生产配置 `grok-build-reviewed-pricing-v2` 以 `--single` 在工作区沙箱内启动，每股使用独立会话 ID。Grok 提交研究草稿及其 SHA-256。执行计划 v5 的补充意见单独验收，保留证据和估值区间。仅在交付完整研究时，本地装配器生成九节报告、价格地图和审计表，复核冻结行情、证据哈希与实际 CLI 会话后进入原有发布验收。Grok 可在单股工作目录对草稿运行 `python3 research_control_links.py agent/grok-draft.json`，逐项核对限制的适用范围，以及监测项与同名审计约束的状态、范围和解除证据。提交后本地装配器独立复核，按字段位置和 ID 一次返回这两类问题的完整清单。首次交付错误时，队列至多再试一次，用 `--resume` 接续已初始化的原会话，读取前稿并接收具体错误。原会话尚未初始化时按首次输入启动。每次尝试单独留档。旧配置仍接收既有 CLI 结构化回执。查看正式报告及同日修订的归档规则见[研究输出契约](../research/README.md#grok-build-自动补充报告)。

## Codex 先行、DSH 增量研究（2026-10-29）

新准备的两价 v11 批次在快照登记 `authoring_aids=stock-research-authoring/v1`。每次实际启动 Codex 或 DSH 时，运行器在该股、该端、该尝试的 `runner/authoring/` 生成三份待填 JSON 和四种估值模型骨架。`format.md` 给出本次暂存路径与 build、render、check 命令。估值方法、输入单位和汇率按本次论证填写。`reading.md` 定位本端上期报告全文及冻结框架条文。复评通读原研究正文，核对审计、验收、展示表和财报预测中的独有证据，接续全部历史控制及解除理由。正式验收绑定完整冻结原件。

新批次的 `single_copy_inputs=true` 使基础研究提示词只在 `data_pack_meta.research_route` 展示完整路由。多个触发来源共享相同持仓控制时，`holding_controls_from` 将各来源映射到保留完整控制的来源，原始请求保留全部字段。Grok 首轮补充研究在原有输入上限内直接获得事实、缺口、覆盖范围和来源清单，同时按冻结事实包回查关键来源原件。重试和恢复沿用原批次的输入格式。

`grok_first` 在方法快照写入 `codex-then-grok-evidence/v1`，`dsh_first` 保留 `codex-then-dsh-evidence/v1`。Codex 继续交付完整报告，另外在执行目录 `agent/shared-evidence/bundle.json` 提交公开事实、原始来源及精确摘录；运行器校验身份、估值截止日、路径、哈希和引句后复制至 `runner/shared-evidence/`。完成验收、发布且原进程组已结束后，才派发该股第二端。就绪的第二端优先衔接；多个并发槽下保持至少一路待启动 Codex 的推进机会，避免后续股票被持续推迟。并发设为1时逐股完成 Codex 和第二份研究。后续研究使用冻结事实及来源独立补证、反向搜索、判断和估值，第0节显式记录事实包哈希及复用/新增/纠错。研究模式仍要求完整九节报告与现有验收。

共享包不承载 Codex 的完整报告、P1/T1、预测假设、折扣或规则适用结论。两端原始输出和生成端归属继续分别保存；共享证据的两份判断不能解释为两套独立取证。事实包检验不证明事实或摘录语义真实，现有工作区也没有阻断 DSH 读取其他报告的操作系统级隔离；内容边界通过明确提示和结构化交接执行。

Codex 失败或事实包缺失时，后续端记录依赖失败且不启动，不自动退回全量研究。自动重试保持每端最多两次；DSH 重试绑定同一事实包。显式恢复失败 DSH 时继续绑定父轮 Codex 的已验收证据；历史无此标记的批次仍按原合同处理。恢复、预算、冷却、共识和写回接口不变。详见[顺序研究 ADR](../docs/adr/ADR-20261029-sequential-stock-evidence.md)。

2026-10-29 本机实际安装排期核对为每日05:00一次（不是安装器模板的每15分钟唤醒），下游仍于07:30/22:00消费封口。顺序研究不能保证赶上07:30；未封口结果不会提前消费。每日已检查标记阻止同日再次自动运行，整个服务中断需要显式恢复。本次未改动排期。

## DSH 生产接入（2026-10-23）

显式生产配置为 `config/research_runtime.production.json`：Codex 使用 GPT-6.2 Astra、Extra High（`gpt-6.2-astra` / `xhigh`），DSH 主/子使用 DeepSeek Flash、high；保留 CC 绑定供旧请求准备/恢复。双端请求的执行顺序见上方切换说明。仅改变 active 不会把旧 CC 请求改为 DSH，回退同样只影响新请求。手工 runner 的默认无配置行为保留 legacy；DSH 必须带含 DSH 的显式配置。

DSH 使用官方 headless、每次独立 HOME/状态目录、workspace-write + approval never，后台不弹确认。此策略不宣称与 CC auto-review 等价。完成必须有有序 completed 终态、正式严格 JSON 回执与共享验收，退出码0不能代替交付。DeepSeek 凭据仅内存转交；Jev 使用已存在的受限 key 文件，可信工具桥仅转交 TUSHARE_TOKEN，不恢复其它应用秘密。不得将密钥写入 profile、patch、日志。

当时部署 DSH 代码时空闲重载方法服务与 AI 调度器，不 kickstart 研究，不改队列、daily-check、额度或冷却；旧 frozen plan 原样保留。此次保留本机已安装的每日05:00 calendar，安装器新渲染的每15分钟唤醒仍由同一个每日门控限制。具体部署和运行验证以当日 maintenance 报告为准。
