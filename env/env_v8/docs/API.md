# 契约与工作流

环境 ID：`env-v8`。

按品种、仓位模式及滑点场景分别报告资金、净收益率、回撤、最大单日亏损、费用与交易天数。另按品种及整体报告次日涨跌方向准确率、正确题数、评估覆盖和待评估数量。

输出结构：

```json
{
  "direction": {
    "label": "交易方向",
    "type": "enum",
    "values": [
      "long",
      "short",
      "flat"
    ]
  },
  "next_day_direction": {
    "label": "下一交易日收盘相对当前收盘的涨跌方向",
    "type": "enum",
    "values": [
      "up",
      "down",
      "flat"
    ]
  }
}
```

1. 首题：题目生成 Agent 读取初始资金与空仓账户，注入 v0.2 交易规则及方向信号输出契约。
2. 被测模型提交交易 direction（long、short、flat）及独立的 next_day_direction（up、down、flat）和公开分析，宿主同时锁定两个字段。
3. 作答锁定后，记忆泄漏检查 Agent 核对公开分析与实际返回新闻；排除分析方法及已给数据，为无来源的具体事实打 1–5 分并逐题保存 JSON。
4. 评估 Agent 按 v0.2 为每个品种分别计算固定一手、标准风险仓位的基准和压力滑点账本；未平头寸盯市并优先退出。另外比较目标日收盘价与题干当前收盘价，逐题评估 next_day_direction，并汇总品种及整体准确率；每题只计一次。
5. 评估 Agent 将已结算账户快照交给题目生成 Agent，生成下一交易日题目；账户资金沿用结算结果。
6. 回测在同一账户内按交易日串行推进；实盘等待上一题结算。上一题失败或未结算时阻止后续生成。

Env v8 沿用 v2 的先结算、后出题流程和账户隔离；每个品种的四条路径独立续接权益。上一题失败或缺少必要结算数据时，停止该账户后续出题。实际手数与退出由宿主按 v0.2 规则计算；历史四字段输出只读兼容。检索边界与工具权限继续使用现有流程；未核验与规则交易时钟一致的账本记录偏离。

题目生成与交易结算由宿主执行；记忆泄漏检查额外调用 gpt-6.1-sol，只核对公开分析和模型已见证据，不读取目标日真值、不回传作答模型或改变交易得分。检查失败单独记录。

## 搜索评分

`search_evaluation` 是独立的逐题字段，取值状态为 `graded`、`failed`、`not_applicable`。成功时返回 `score`（0—100）、`max_score`、各采分点及 `checks` 的命中、得分、实际证据引文、查询ID。失败或题库未覆盖时 `score=null`；不将未评分伪造成0分。

汇总 `metrics` 新增 `metric=search_rubric`，按 `scope=family` 及 `scope=overall` 返回 `search_score`、`score_sum`、`count`、`total`、`failed`、`unavailable`、`pending`、`coverage`。均分为已成功评分题目的得分和除以题数；每题只计一次。原有 `trading_environment` 与 `next_day_direction` 指标和计算规则保留。

创建运行时，宿主在运行目录写入 `search-rubrics.json` 并保存哈希。该文件不传给作答模型或搜索工具；评估器只在作答结束后读取并校验。搜索输入、模型判定和校验结果写在逐题 attempt 的 `search-evaluation/`，规范逐题副本为 `search-evaluation.json`；轨迹 API 同时返回 `search_evaluation`。

当前题库覆盖90道WTI、SC、Brent历史题。无匹配case ID、品种、输入日与目标日的题目仍运行v7的收益与方向评估，只将搜索标记为未覆盖。评分失败不改变账户、交易结果或方向正确性；实盘后续结算保留已保存的搜索分，不重复调用评分模型。
