# 项目执行约定

本仓维护股票、期货与 ETF 三条研究轨道。现有 `framework/`、`projects/`、`scripts/` 和 `research/` 继续原位使用；迁移不改变投资方法或执行交易。日期、评审周期与报告名使用 `Asia/Shanghai`。

## 入口与权威

| 请求 | Codex 入口 |
|---|---|
| 红利股投研、长期收息或现金分配逻辑复评 | `.agents/skills/dividend-research/SKILL.md` |
| 个股深度调研、价格地图或复评 | `.agents/skills/stock-research/SKILL.md` |
| 独立深度研究或个股研究取证后端 | `.agents/skills/deep-research-auto/SKILL.md` |
| 股票市场元研究、变化比较、框架更新或完整周更 | `.agents/skills/investment-weekly-review/SKILL.md` |
| 期货元研究、执行诊断、框架/脚本同步或完整周更 | `.agents/skills/futures-weekly-review/SKILL.md` |
| 主题 ETF 双月研究与持仓目标复核 | `.agents/skills/etf-review/SKILL.md` |
| 股票/期货 canonical 与 compact 保真同步 | `.agents/skills/framework-condense/SKILL.md` |

按请求读取对应入口及需要的阶段 reference；用户只要求单阶段时仅执行该阶段。阶段方法继续使用 `projects/*/INSTRUCTIONS.md`，不假定存在专用 skill 调用 API。

自然语言“使用进行股票投研：<股票信息>”路由到 `stock-research`，默认按北京时间当天估值并本地保存。Codex 运行标记 `generator=codex`；报告、JSON 和 latest 与 Claude/DSH/Grok Build 按真实生成端隔离，遵循 `research/README.md`，不改写未标注来源的历史文件。

- 方法、参数及歧义裁决以现行 canonical 为准：`framework/investment_framework.md`、`framework/futures_framework.md`、`framework/etf_framework.md`。compact 是同一框架的执行导航，保留数值、逻辑、例外与解除条件。
- 每次修改股票投研框架（含普通、红利、共享规则和补充模板），均按[股票框架适配流程](projects/investment_adaption/INSTRUCTIONS.md)判断是否需要同步调整周度元研究。在适配报告或 PR 中写明结论和理由。
- 股票主策略先按已校验的冻结research_route自动分流（共享C0，默认A股利差严格>2、港股严格>3.5个百分点，均以中国十年国债作筛选基准）；无此元数据的手工/旧任务按持有目的分流：非红利用 investment_framework，红利用 dividend_framework，两者共享 stock_research_common；红利报告用 dividend_report_template。新快照v4冻结八份文件，普通策略按各自条件选读AI业务或创新药核心管线补充模板；旧v3保留原七份、v2保留原六份、v1保留原两份；v2不代表都采用最新方法，以冻结正文的stock-strategy-scope标记判R9迁出。原框架R9仅历史索引；红利模型/预测在HD4A，共享§4.1A只保留分配一致性。先审方法再显式运行 scripts/stock_framework_bundle.py --sync 绑定依赖，治理检查不自动修复哈希。共享规则/红利变更也须核股票维护接续与旧控制。常规股票周更按现行红利方法更新证据、触发个股复评。红利方法修订，以及会影响红利分流、估值或风险判断的共享规则修订，均留待单独授权的专项复评。
- 股票文件以 `investment-` 开头，ETF 文件以 `etf-` 开头，期货日期报告无前缀；发现历史时严格匹配本轨文件类型。实际读取完整标记、数据日期和行情锚，不继承旧报告对“最新”的断言。
- ETF 框架 v2.1 接受 v2.0 快照；旧卡片、旧 schema、旧预算和已删除的分配工具仅属历史。
- 当前待办与历史边界见 `docs/context/project-state.md`；运行数据脚本或排查环境时读 `docs/context/environment.md`。
- 涉及回测判据时读 `docs/context/etf-timing-validation.md`；涉及恒指含分红序列时读 `docs/context/hsi-total-return-proxy.md`。两者是待复现研究发现，不能自行升级为有效投资规则。
- `.claude/` 不是 Codex 技能发现位置；其中 `stock-research`、`deep-research-auto` 仅作指向 `.agents/skills/` 同名技能的 Claude 兼容入口，其余保留为历史来源。`framework/reference.md` 依赖缺失文件，是未采用草稿，不作为第三份权威框架。

## 搜索与证据

- Codex 个股复评接续上次实际取证截止查全类别公告，新生产批次预取近 90 天目录。R22 选定具体境内场内 ETF、或 ETF 双月评审核对底仓重叠时，查询按截止日可用的基金持仓。执行[公告复评与 ETF 持仓核验](.agents/skills/stock-research/references/data-acquisition.md#codex-的公告复评与-etf-持仓核验)，从已读原文提取可共享事实。
- 普通联网检索默认使用当前会话内置网页搜索与页面读取；暂不调用 `gemini-search` / `gemini_web_search`，也不先尝试 Gemini。
- 检索摘要用于发现资料；关键事实继续打开原始来源核验并记录日期，不能声称未读的正文已验证。OpenAI 产品问题遵循 `openai-docs` 的官方来源顺序。
- Gemini 密钥只从 `GEMINI_API_KEY` 环境变量读取；不输出变量值，不将密钥写入仓库。服务实现为 `.codex/mcp/gemini_search_mcp.py`。

## 输出、更新与协作

- 输出位置统一遵循 [research/README.md](research/README.md)：按轨道、业务类型和日期存放；保留文件名前缀，不向 research 根目录新增报告。通用技能的 reports/、outputs/ 映射到该表的正式位置，work/ 与中间材料映射到 output/；不修改全局技能默认值。脚本用 scripts/research_paths.py 构造路径与严格发现历史。持续状态（thesis/watchlist 等）不是可丢弃缓存。
- 默认本地保存。运行研究或更新框架的请求本身不授权 Git 推送、创建/合并 PR、对外发消息或交易；用户已有明确授权时按授权完成，不重复确认。
- 框架发布使用分支与单一 PR；子阶段不各自开 PR。期货周更将研究日志、原料、交接和框架更新放入同一个面向 `main` 的 PR，禁止直推 `main` 或自动合并。其他轨道沿用各自发布流程。创建 PR 后附加到当前 Codex 聊天。分支默认 `codex/` 前缀。
- 同日重复运行先检查已有产物；默认复用或写隔离输出，覆盖须有用户明确指示。取数脚本仍以正式完成标记区分 `.partial`，不以已有文件名证明完成。
- 多个聊天要同时写同一批文件时使用独立 worktree 或分配互不重叠的文件；不要移除仍由活动会话持有的锁。Claude 的 `EnterWorktree`、旧分类器限制和写锁实现不自动适用于 Codex。
- 项目规则与动态市场状态保持在原文件内分区；历史留在日期报告及 Git，不新增平行规则副本或重写未受影响条目。

## 验证

- 数据脚本优先用环境文档中的可用解释器，继承 `TUSHARE_TOKEN`；缺数据或账户字段保持缺口和 `null`，不推断真实成交或执行许可。
- 框架保真结构检查：期货 `python3 scripts/futures_framework_governance.py --check`；股票 `python3 scripts/investment_framework_governance.py --check`。检查不证明全部语义等价或投资方法有效性。
- 离线回归：`python3 -m unittest discover -s tests -v`。新增/更新 skill 运行 bundled `skill-creator/scripts/quick_validate.py`，另检查单阶段边界及领域契约。
- 汇报实际运行结果，区分结构检查、离线测试、真实 API 验证与未验证内容；非平凡修改优先检验边界和失败路径。
