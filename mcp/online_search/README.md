# Online Search

在线新闻检索。服务 ID：`online-search`。当前输入约定见 [manifest.json](manifest.json)。

本目录独立保存实现、Agent、提示词和说明。不同 MCP 即使规则相同，也各自保留代码与提示词副本，可以单独修改。

## 文件

`service.py`：本服务实现。`agents/`：本服务的 Agent。`prompts/`：实际读取的 Markdown 提示词。`docs/`：接口与运行说明。`review.py` / `support.py`（若存在）：本服务自己的重试、审计和协议辅助代码。

## Agent

- `agents/time_gate.py`：Time Gate Agent：时间边界与语义／答案泄漏审核

## 运行

从项目根目录运行：

本服务沿用宿主调用方式，经前端 MCP 测试接口调用；Python 入口为 `mcp.online_search.service.run_search`。

## 修改约定

直接修改本目录的 Agent 与 Markdown 提示词；修改后重载对应服务。其他 MCP 的副本不会同步变化。冻结实验和已保存的审计输入不改写；现有时间边界、来源口径、缺失值规则、英文关键词要求及工具名称保持原有约定。

鉴权配置、模型调用适配器和数据源仍由项目提供，密钥不复制进本目录。数据源位于 `data_lake/`，运行与审计记录位于 `results/`。
