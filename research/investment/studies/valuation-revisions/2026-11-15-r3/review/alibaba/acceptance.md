# R3 阿里根层验收

结论：**通过当前隔离修正层验收；未发现需要阻断交付的算术或范围错误。** 这不代表经营预测或中性估值获证实。正式报价与R2基线未修改。

本次只读检查根层 `review_adjustments.py`、`test_review_adjustments.py`、`report.md`，另比对 `comparison.json` 和本目录独立 `recalc.json`。未运行根层写入主入口，未修改共享文件。

## 已核项目

- 现金税以两业务各自正利润计税，相对原合并税基追加税额；基准追加税现值31.8513429363bn，V50=128.4403031847，P1=96.3302273885。与独立复算相符。报告明确25%仍为假设，未来优惠、主体抵扣和结转未获证实，没有把条件修正写成实际税负事实。
- 基准/高情景显式期末两业务盈利，终值税差取0被明确列为两业务继续盈利的条件；低情景Labs仍亏损，终值分业务税基未知，因此低情景完整V50/P1均为null，直接求值也抛错。没有用一个已知显式税桥冒充完整低值。
- 四档电商16%/17%/18%/20%均指总部前margin；每档一致扣除3.376/823.448总部比例，并叠加相同且独立的税修正。四档价格全部与独立recalc按同口径核对一致。
- 四个成熟资产条件同时固定EBITDA和投入资本、联动折旧/EBIT/NOPAT/ROIC，再叠加税修正。逐资产批次独立计算折旧，核对capex−DA=25.5、EBIT+DA=固定EBITDA、NOPAT/ROIC=固定资本，均通过。850是年10末、875.5是年11末，年末采购/次年折旧时点一致。
- 终值资产比例没有被当成披露事实或新中性值；报告提醒显式期与终值仍需衔接，未据维护支出机械重复扣价。
- adopted_v50/adopted_p1保持null；当前JSON与根层只读函数输出完全一致。阿里输入调用前后深度比较相同。报告表内阿里条件值、单位、每100亿元请求权影响及低情景留空与计算一致。

## 实际验证

1. `PYTHONDONTWRITEBYTECODE=1 myenv/bin/python -m pytest outputs/valuation_review_20261115_r3/test_review_adjustments.py -q -p no:cacheprovider`：9 passed。
2. 独立计算交叉：税桥、低情景拒绝报价、4档总部口径、4档终值条件、逐批次时点、输入不变、comparison一致，全部通过。

## 验收限制

本层是冻结输入的专用研究overlay，不是任意输入的通用DCF计算器。本验收没有新增对主营业务路径、税务主体、资产占比、期初未结请求权或权益法持续费用的事实背书；review.md所列缺口继续成立。不要求为了本次隔离复算给共享估值引擎增加接口。

## 本次读取版本（SHA-256）

- `review_adjustments.py`：`463bef5d3181e1c8167f8d4b4ba9b3bbd8965c42f1af695edd4fc1e7ef14db18`
- `test_review_adjustments.py`：`e0622c1b7dd322cc815dbde3cd85b2032a1bdbe5a6ea468e20d552f5deba60bb`
- `report.md`：`d89f1e6bacfb1334af12326d3a57963e46cd4e51eb3519a053be01b3459992ed`
- `comparison.json`：`a6aaef7a375cf594c2c907bd21ce90b43a99cbb2613024ef9714133e73e6d2e0`
