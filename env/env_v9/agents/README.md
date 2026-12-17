# 本环境的 Agent

- `agents/question_generation.py`：题目生成 Agent
- `agents/evaluation.py`：评估 Agent
- `agents/memory_leakage.py`：记忆泄漏检查 Agent
- `agents/data_eval.py` 由 Data Eval Agent 检查策略数据缺口并按题汇总。

本目录中的类和实现是独立文件副本。`contract.json` 保存角色与依赖说明；角色提示词位于本环境的 `prompts/`。记忆检查的运行元数据从本环境对应的 Agent 读取。
