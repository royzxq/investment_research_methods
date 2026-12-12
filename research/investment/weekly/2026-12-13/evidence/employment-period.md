# 就业观测所属期核验

12/13 复核 [BLS 12 月 4 日就业原文](https://www.bls.gov/news.release/archives/empsit_12042026.htm)标题及首段。数据期为 **2026 年 11 月**，非农就业环比 −6,000 人，失业率 4.0%。披露日为 2026-12-04。上期 source-ledger S02、market-inputs 的两个 nov 字段及上期研究采用的月份一致。

#81 合入后，截至 870419d 的 canonical 和 compact 在 investment-state 中将 us_nonfarm_payroll_change 和 us_unemployment_rate 的 unit 写为 October period。只撤回这两项的 10 月归属。withdrawn 目录是从两份已冻结正文逐字节提取的旧对象，各对象在两份文件完全一致，作为 withdrawn_sources 的不可变撤回靶标。不可引用这两个片段评价 10 月。旧正文仅保留方法和错误定位功能。未来快照若仍有旧标签，按证券、原实例及上述 ID 排查，不能随方法切换恢复其 10 月含义。

新观察保留披露日期，单位改列 November 2026。受影响的是就业时间序列和事件归期，未发现错误标签导致具体价格、成交或风险解除。招行 12/4 就业触发继续 pending。没有撤回 BLS 原文、整份上期市场研究或获准的方法正文。
