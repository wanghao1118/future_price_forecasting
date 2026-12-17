# Environment

一个 Env 一个文件夹，采用与 MCP 相同的组织方式。前端现用 9 个环境各有独立配置、Agent、Markdown 提示词、评分与结算实现。

| 目录 | 环境 | Agent 与差异 |
| --- | --- | --- |
| [env_v1](env_v1/README.md) | Env v1 | 独立出题与预测评分 |
| [env_v2](env_v2/README.md) | Env v2 | 四项交易动作、账户结算、记忆泄漏检查 |
| [env_v3](env_v3/README.md) | Env v3 | v0.2 交易规则、方向信号与四路径结算 |
| [env_v4](env_v4/README.md) | Env v4 | 实际新闻数据依据约束 |
| [env_v5](env_v5/README.md) | Env v5 | 非指标信息与五年稳定常识约束 |
| [env_v6](env_v6/README.md) | Env v6 | 原油数据获取规则与宏观存档接入 |
| [env_v7](env_v7/README.md) | Env v7 | 交易收益与独立次日涨跌评分 |
| [env_v8](env_v8/README.md) | Env v8 | 沿用v7，评估 Agent 增加逐题搜索 Rubric 评分 |
| [env_v9](env_v9/README.md) | Env v9 | 沿用 v8，传入策略时由 Data Eval Agent 逐题评估数据缺口并汇总 |

```text
env/
  env_v1/ … env_v9/
    README.md
    manifest.json
    service.py
    environment.json
    agents/
    prompts/
    docs/
    references/
  legacy/
    env00/ env00_extend/ env01/ env02/ env03/ env04/
  runtime/
  registry.py
  agents.py
  ids.py
```

题目生成、评分、记忆检查 Agent 和交易计算按环境独立保存为实际文件；这些文件和提示词没有指向其他 Env 的共享链接。各版本保持原有规则，后续可以单独修改。

`registry.py` 与 `agents.py` 负责稳定接口和环境分发。`runtime/` 放通用模型适配、执行进程、结果存取、账户冻结数据绑定和维护工具。`legacy/` 按环境分别保存旧检索／闭卷规则，继续解析历史实验。

导入直接使用 `env.runtime.evaluation`、`env.registry`、`env.agents` 或各版本自己的模块。题目、模型输入输出、账本和执行结果位于 `results/`。
