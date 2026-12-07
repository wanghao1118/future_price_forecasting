# Env v7

Env v7（`env-v7`，兼容别名 `eval-v7`）复制 Env v5，额外要求模型独立预测下一交易日的涨跌方向。沿用 v5 的新闻与非指标信息约束、交易台 v0.2 规则、四条交易账本、账户串行续接、宿主参数和记忆泄漏检查。不继承 v6 新增的 Macro News 采集要求。

模型输出两个独立字段：

```json
{
  "direction": "flat",
  "next_day_direction": "up",
  "reason": "预测上涨，但当前交易条件不适合开仓。",
  "public_analysis": {
    "analysis_document": "基于本题实际提供证据的公开分析。"
  }
}
```

`direction` 为交易动作，取值 `long`、`short`、`flat`。新增必填字段 `next_day_direction` 为涨跌预测，取值 `up`、`down`、`flat`；即使主动空仓也必须预测。两个字段可以不同，宿主不会用交易动作推导或补齐缺失的涨跌预测。AIHub Chat、Responses、Codex CLI 及格式修复流程均执行这个契约。协议版本为 `env-v7-trade-and-next-day-direction-v1`，两个字段一起锁定并保存到预测凭证。

评估 Agent 在输出锁定、目标日真实收盘价可用后，比较目标交易日收盘价与题干当前交易日收盘价：大于为 `up`，小于为 `down`，完全相等为 `flat`。该口径与交易的开盘至退出盈亏分别评估。缺少有效收盘价时方向待评估；交易费率等结算参数缺失但两天收盘价有效时，可以先评估方向，交易继续待结算。

逐题结果保存 `direction_evaluation`，含预测、真实方向、正确性、比较基准和两个收盘价。汇总 API 的 `metrics` 中新增 `metric=next_day_direction` 行，`scope=family` 按品种统计，`scope=overall` 汇总全部题目。准确率为 `correct / count`，其中 `count` 为已有有效预测和真实收盘价的已评估题数；同时报告 `total`、`failed`、`pending`、`coverage`。没有已评估题目时准确率为空。每题只计一次，四条交易路径不会使样本数翻倍。

Setup 可单独选择 Env v7；实验详情展示整体及各品种的方向准确率、正确数、评估题数与覆盖，完整题目记录展示逐题方向评估。v5、v6 及其历史冻结运行保留原契约。新增环境不自动创建或启动实验。
