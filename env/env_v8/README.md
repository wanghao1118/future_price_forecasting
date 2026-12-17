# Env v8

沿用 Env v7 的交易、账户续接、四条收益账本、涨跌准确率、题目生成、检索时间门和记忆泄漏检查。评估 Agent 在作答结束后增加逐题搜索 Rubric 评分，搜索分与交易及预测成绩分别报告。

当前 [搜索 Rubric](search_rubrics/README.md) 包含 WTI、SC、Brent 各30题，共636个采分点、2216条原子检查项。每题100分，只对实际检索行为和返回证据计分。无对应 rubric 的题目继续评估 v7 指标，搜索标记为未覆盖。运行时冻结 rubric，参考答案不进入被测模型输入。详见 [Env v8 流程](docs/env-v8.md)。

环境 ID：`env-v8`。本目录独立保存此环境的契约、Agent、提示词、评分及结算代码。修改其他 Env 的副本不会同步改变本环境。

## 文件

- `service.py`：本环境的题目组装、输出校验与宿主规则入口。
- `environment.json`：本环境的名称、输出结构与版本定义。
- `agents/`：本环境独立的 Agent 代码和角色契约。
- `prompts/`：本环境独立的模型注入、约束和 Agent 提示词。
- `docs/`：环境说明、接口说明与交易规则参考。
- `references/`：独立参考参数快照；保持来源、日期与原始 SHA256。
- `settlement.py + next_day.py`：沿用 v7 的涨跌评分与交易结算。
- `search_scoring.py`：评估 Agent 的搜索命中判定、证据核对和确定性计分。
- `rubrics.py`、`search_rubrics/`：仅当前版本的评分题库与逐运行冻结。

## Agent

- `agents/question_generation.py`：题目生成 Agent
- `agents/evaluation.py`：评估 Agent
- `agents/memory_leakage.py`：记忆泄漏检查 Agent

## 使用

```python
from env.env_v8.service import environment_spec, inject_bmk_question
from env.env_v8.agents.evaluation import EvaluationAgent

spec = environment_spec()
```

Web、实验与历史导入通过 `env/registry.py` 选择本目录的实现。通用模型适配、执行进程、冻结输入及结果读写在 `env/runtime/`；版本化 Agent 和规则在本目录。

## 提示词与历史记录

`prompts/injection.md` 实际注入被测模型，`policy.json` 中列出的约束在自定义指令下仍会附加。题目生成和评估的 Agent 说明通过目录接口展示，受控模板与数值计算由本目录代码执行；记忆泄漏检查使用本目录自己的 `prompts/memory-leakage.md`（若启用）。

编辑后重载服务。历史冻结题目、输入、模型输出、账本和审计记录保留在 `results/`，本次整理不改写它们；当前输出协议、费用、仓位、截止时间和评分口径与整理前一致。复制的旧接口辅助例程用于兼容历史调用，不改变本环境启用的 Agent 列表。
