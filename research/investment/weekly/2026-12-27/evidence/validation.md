# 股票周更验证记录｜2026-12-27

研究与交付证据截止：2026-12-27T02:00:00+08:00。验证在该截止后执行，不把验证时间当成新增市场证据许可。发布基线为 `0c12c158b24801a5ecfba7ac4e392dd59e985f6d`；全部操作在本期独立 worktree，原项目仅读取维护 helper、归档及授权的 Git 元数据。未修改实现或测试代码。

## 接续、归档与可发布来源

- 本机 `investment_maintenance.py --root <本期worktree> diagnose/select` 与 `investment_review_reconcile.py --data-root <本期worktree> --as-of 2026-12-27T02:00:00+08:00` 已运行。比较主档独有的 12/13-r2、12/13-r3、12/19-r2，保留同键纠错、原触发/截止与全部撤回；未把缺档解释为零待办。早于截止的试运行被未来截止守卫拒绝，截止后重新执行通过。
- 本机 `check-continuity` 通过：58 项旧 pending、7 个 withdrawn_sources、0 个 withdrawn_handoffs；5 个既有局部禁用声明继续保留。75 项本期待复评中，新增 17 项；35 家公司，completed=0、cancelled=0。三项仅本机季度完成没有作为共享销项或复制到发布包。
- 本机 helper 写入不可变 adopted handoff，SHA256 `cf4b776f2d9b097e97a6f5a32514a10c55ff33d946c14fbe5b10a5802aa70072`。本期 helper 来源/日期/依赖校验通过；最终 select 选中本期接续。
- 独立目录只复制 handoff 的 58 条显式路径/哈希引用及冻结方法依赖，不带 `.git`、公司报告、私有批次或完成凭证。函数和 CLI 校验均通过。独立目录不含完整受信任历史主档时，diagnose 明确返回 `archive_required`、pending_reviews=null；不降级到首版或空队列。完整历史归档核验仍依赖本机主档。
- 当前有效八份方法冻结自已合并 main。R22、共享 v15 及维护入口部署已核验；`deployment_pending=false`。新观测 PR 尚未采纳，不能用其完整正文哈希替代本期冻结方法。交接完整正文哈希与方法指纹分开保存。

## 结构与保真检查

- `python3 -B scripts/investment_framework_governance.py --check` 通过。
- `python3 -B scripts/stock_framework_bundle.py` 八份依赖闭包通过；没有执行 `--sync`，未重签方法依赖。
- `git diff --check` 通过；报告配对、75 项 pending、7 项撤回、5 项局部纠错断言通过；本期包密钥模式扫描未发现匹配。
- canonical/compact 的观测 JSON 相等；观测块外与发布基线逐字节一致。两份方法指纹仍为 `e4ad7e2771f60cc031d2b7d28ddf809caa9c09eb1adf1a4d19b6b4394b4b3910` / `8ffa64e1ecbf18c60a84acd24f57dc66f3c6b69d55a59698231ba5bc245b8fa7`。25 项既有观测更新、4 项新增；香港 CPI 月份标签与实际 11 月数据一致。观测修改及其适配记录只进入 PR。
- 现行 AI 业务名单 10 个成员对活跃池 65 个证券逐项匹配通过，名单来源哈希与截止前读取一致。未新增或删除名单成员。

## 离线测试：首轮与复跑分别记录

首轮按仓库完整发现命令 `python3 -B -m unittest discover -s tests -v` 执行，系统 Python 3.10 共 **1,891 项 / 390.834 秒，1 failure + 49 errors**。其中：维护测试 3 项夹具模块导入错误；代理测试 43 项和文档下载 1 项被沙箱禁止本机 HTTP 监听；文档恢复 1 项缺少 PyMuPDF；runner 2 项被禁止调用 `ps`。其余 1,841 项通过。没有把测试日志中的预期负例报错算作额外失败。

按环境文档使用 `/Users/xinquanzhou/miniconda3/bin/python3`（3.11），对需要本机监听/进程查询的离线测试使用允许该操作的环境，复跑如下：

|范围|实际结果|说明|
|---|---|---|
|`test_investment*.py`|121 项通过|含 maintenance 58 项；另一次 maintenance 58 项也通过，不重复累计为独立测试数|
|`test_research_experiment_proxy.py`|52 项通过|允许 127.0.0.1 测试服务；使用系统解释器，未调用外部模型|
|`test_research_document_recovery.py`|7 项通过|Conda PyMuPDF及本机 HTTP 夹具|
|`test_research_runner.py`|108 项中106通过，2项同样受限|再次明确定位为 `ps` 权限，未改测试或生产代码|
|runner 两项进程清理定向复跑|2 项 / 12.038 秒通过|`PYTHONPATH=tests`、允许进程查询；此前一次漏设模块路径导致导入失败，纠正调用后通过|
|ETF份额离线检查|6 项通过|口径/单位及缺失基线边界|
|研究池离线检查|3 项通过|现行池解析与名单核验相关|

首轮全部 50 个失败/报错项均已在对应模块或定向复跑中成功。未再运行一次全库干净结果，不能称“全库单次全绿”。测试中的 mock 公司任务和进程不是真实生产研究批次。原始日志保留本期 worktree 的 ignored `output/weekly-20261227/`，未随研究日志推送。

## 真实数据调用与未验证范围

真实调用 TuShare 指数、两融、ETF份额及5,609家公司季度截面，基金与公告入口；本期证据文件保存返回、口径、时间和缺口。70 个全类别公告请求中 A 股 50 个入口可读，港股 20 个入口403；10家重点港股中英目录另20次请求仍403。香港日行情5次403，TuShare HSI及5家公司有返回，02800/HSTECH为空。行情/公告缺口不等于零成交或无公告。

三只沪市 ETF 的18个日期份额核对通过；159915快照份额与供应商日序列不一致，仍标缺口。份额变化、估算申赎金额、成交额、深度和前瞻机会成本不混同。5,609家公司截面是供应商季度数据，不证明每家公司报表原文均已核验。无真实账户、交易接口或模型生成 API 验证；未执行交易、启动公司批次或重置七天冷却。

以上结构、离线测试和来源校验不能证明投资方法有效性、公司复评完成、未来收益或交易许可。实际 Git 发布与 PR 状态另记于运行回执及自动化 memory；本记录形成时尚未推送。
