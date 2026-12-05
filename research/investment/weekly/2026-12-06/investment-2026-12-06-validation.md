# 2026-12-06 股票周更验证回执

北京时间2026-12-06 02:22；generator=codex；发布前基线3ce1a6670b591b1ad6b3d85a3d6fe7b3680004b9。

- `investment_maintenance.validate_handoff`：通过；全部引用实际内容哈希及证据日期有效，八份方法依赖闭包有效。`select_adopted`选中本期handoff，生命周期active。27条规则记录，11 pending、0 completed；四项撤回继续有效。
- `python3 scripts/investment_framework_governance.py --check`：passed，版本`stock-strategy-split-v4-common-v7-dcf-v4-ai-v1-pipeline-v1`，状态12/6。canonical/compact观测块相同；块外正文逐字节不变，两个方法指纹与main一致。没有执行`--sync`，因为依赖正文未修改、无需改绑定。
- 相关离线回归：`PYTHONPATH=tests /Users/xinquanzhou/miniconda3/bin/python3 -m unittest tests.test_investment_maintenance tests.test_investment_framework_governance tests.test_stock_framework_bundle tests.test_quarterly_peers tests.test_weekly_etf_shares tests.test_stock_ai_watchlist tests.test_ai_watchlist_pool tests.test_research_paths -v`，**129 tests / OK**。首轮同命令未设PYTHONPATH，因`research_audit_fixture`导入路径报5个error；修正调用后全通过，未改源码/测试。未运行全仓离线回归。
- `git diff --check`：通过。原项目未写；临时取数/拼装脚本均在本worktree忽略的output目录，不随研究日志发布。
- 实际取数：Tushare十三组市场查询、四基金周份额/NAV/成交/因子、六接口Q3分页成功；四组ETF详情返回。SSE三基金六日18份额格与供应商差值均0；深交所完整窗口原表未取得。12/4三市两融不全，12/4美债值未取得，保持null。
- 原始网页/附件：阅读范围、披露日、数据期和获取失败见source-ledger；CSI、Treasury、HKEX/SSE及相关公司公告直接下载HTTP200，hash见下载回执。未将网页搜索摘要当全文核验。
- AI活跃池：64，名单11/11匹配，复用11/29有效名单，未扩题材池。公司本地6配对strict audit通过仅证明相应报告合同结构，不证明这11项trigger均完成；未发布公司全文或交易凭证。

限制：结构与离线算术检查不证明投资方法有效、来源全部事实真实、语义全局等价或公司价值准确。本次没有实际账户执行API、没有交易、没有模型价格重算；未验证信息继续unknown。PR只含两份观测块及适配报告，状态handoff按旧有效方法独立发布。
