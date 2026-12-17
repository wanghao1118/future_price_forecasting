# Agent 与宿主分工

本服务是供应商数据适配器，`manifest.json` 的 `agents` 为空，没有独立的模型 Agent 实现。

只读目录、动态字段发现与查询由本服务的 `service.py` 执行；实验调用的冻结目录、题目截止时间绑定、响应审核与回执保存由 `env/runtime/experiment_market_data.py` 负责。具体边界见 [服务说明](../README.md)。
