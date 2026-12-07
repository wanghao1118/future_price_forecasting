# 契约与工作流

环境 ID：`env-v1`。

方向准确率、涨跌幅 MAE、最高价 MAE、最低价 MAE。

输出结构：

```json
{
  "direction": {
    "label": "下一日涨跌方向",
    "type": "enum",
    "values": [
      "up",
      "down",
      "flat"
    ]
  },
  "return_pct": {
    "label": "下一日涨跌幅",
    "type": "number",
    "unit": "percent"
  },
  "high": {
    "label": "下一日最高价",
    "type": "number"
  },
  "low": {
    "label": "下一日最低价",
    "type": "number"
  }
}
```

1. 题目生成 Agent 读取 BMK 今日行情和宿主检索边界，注入 Env v1 的预测输出契约。
2. 被测模型预测下一交易日方向、涨跌幅、最高价、最低价，宿主锁定输出。
3. 目标日行情可用后，评估 Agent 计算方向准确率与三个 MAE。
4. 下一题独立生成，不要求先获得上一题得分，可以并行执行独立题目。

Env v1 没有跨题账户依赖。上一题尚未评分不影响下一题生成；真实答案只供评估 Agent 在预测锁定后读取，题目生成 Agent 不接收当前目标日真值。

这两个 Agent 由宿主执行受控组装与规则计算，无需额外调用大模型；被测模型负责作答。
