# Env v6

策略只提交多、空或空仓方向，沿用账户串行流程，按交易台规则 v0.2 对 AU、SC、WTI、Brent 独立结算。固定一手与标准风险仓位各自并列基准、压力滑点；缺少必要结算数据时等待补齐。分析必须依据实际返回的新闻数据；未查到的数据明确为未知，禁止脑补或自行补充。非指标信息必须来自实际新闻（或可由新闻推断），或属于五年内未变化的常识；否则必须标为未知。 Macro News oil-data acquisition rules and independent as-of auditing.

环境 ID：`env-v6`。本目录独立保存此环境的契约、Agent、提示词、评分及结算代码。修改其他 Env 的副本不会同步改变本环境。

## 文件

- `service.py`：本环境的题目组装、输出校验与宿主规则入口。
- `environment.json`：本环境的名称、输出结构与版本定义。
- `agents/`：本环境独立的 Agent 代码和角色契约。
- `prompts/`：本环境独立的模型注入、约束和 Agent 提示词。
- `docs/`：环境说明、接口说明与交易规则参考。
- `references/`：独立参考参数快照；保持来源、日期与原始 SHA256。
- `settlement.py`：本环境实际使用的预测评分／交易结算。

## Agent

- `agents/question_generation.py`：题目生成 Agent
- `agents/evaluation.py`：评估 Agent
- `agents/memory_leakage.py`：记忆泄漏检查 Agent

## 使用

```python
from env.env_v6.service import environment_spec, inject_bmk_question
from env.env_v6.agents.evaluation import EvaluationAgent

spec = environment_spec()
```

Web、实验与历史导入通过 `env/registry.py` 选择本目录的实现。通用模型适配、执行进程、冻结输入及结果读写在 `env/runtime/`；版本化 Agent 和规则在本目录。

## 提示词与历史记录

`prompts/injection.md` 实际注入被测模型，`policy.json` 中列出的约束在自定义指令下仍会附加。题目生成和评估的 Agent 说明通过目录接口展示，受控模板与数值计算由本目录代码执行；记忆泄漏检查使用本目录自己的 `prompts/memory-leakage.md`（若启用）。

编辑后重载服务。历史冻结题目、输入、模型输出、账本和审计记录保留在 `results/`，本次整理不改写它们；当前输出协议、费用、仓位、截止时间和评分口径与整理前一致。复制的旧接口辅助例程用于兼容历史调用，不改变本环境启用的 Agent 列表。
