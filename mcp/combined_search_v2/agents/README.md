# 本 MCP 的 Agent

- `agents/local_time_gate.py`：Local Time Gate：宿主冻结时间窗口的确定性核验
- `agents/source_time.py`：Source Time Agent：原文时区识别与 UTC+8 换算
- `agents/time_gate.py`：Time Gate Agent：时间边界与语义／答案泄漏审核

这些文件均为独立代码副本；本目录内的检索实现直接使用它们，不通过另一个 MCP 的 Time Gate 或其他 Agent。模型调用适配器与来源数据继续使用项目统一配置。
