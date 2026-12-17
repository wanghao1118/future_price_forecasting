# MCP

新增数据源：[tushare_search_mcp](<tushare_search_mcp/README.md>)、[findesk_search_mcp](<findesk_search_mcp/README.md>)。两者均有独立 stdio 入口、可供模型检索的接口/字段目录、模型调用说明和客户端配置示例；普通供应商查询不替代下述已有时间审核，也未自动加入回测实验。

每个 MCP 一个目录，实现、Agent、Markdown 提示词和说明放在一起。Time Gate、基础召回、审核重试等按服务独立复制，不在几个 MCP 之间共用 Agent 实现。

| 目录 | 服务 | 额外 Agent |
| --- | --- | --- |
| [online_search](online_search/README.md) | Online Search | 时间与答案泄漏核验 |
| [local_search](local_search/README.md) | Local Search | 本地时间窗口、语义时间核验 |
| [loca_lembedding_search](loca_lembedding_search/README.md) | Local Embedding Search | BGE-M3 段落检索、本地时间窗口、语义时间核验 |
| [combined_search_v1](combined_search_v1/README.md) | 2 Source Combined Search | 本地时间窗口、答案泄漏核验 |
| [combined_search_v2](combined_search_v2/README.md) | Combined Search MCP v2 | 独立时区识别 Agent |
| [combined_search_v3](combined_search_v3/README.md) | Combined Search MCP v3 | 独立新闻摘要 Agent |
| [combined_search_v4](combined_search_v4/README.md) | Combined Search MCP v4 | 独立查询规划与证据作答 Agent |
| [macro_factors_search](macro_factors_search/README.md) | Macro Factors Search | 独立指标时间泄漏审核 Agent |
| [indicator_search](indicator_search/README.md) | Indicator Search | 独立合约行情区间、完整 K 线与截止时间审核 Agent |
| [macro_news_search](macro_news_search/README.md) | Macro News Search | 独立宏观存档时间泄漏审核 Agent |

目录通用结构：

```text
<某个 MCP>/
  README.md
  manifest.json
  service.py
  agents/
    time_gate.py
    ...
  prompts/
    time-gate.md
    ...
  docs/
    API.md
```

`registry.py` 只负责既有联合检索版本的分发。`time_gate_agent/` 是此前独立时间核验工具与环境历史兼容实现，现用八个 MCP 的 Agent 各自保存在上述目录。鉴权、模型调用适配器和原始数据仍使用项目配置，不复制密钥或数据。

指标与 Macro News 的 stdio 入口分别为 `mcp/macro_factors_search/main.py`、`mcp/macro_news_search/main.py`，客户端直接启动对应目录中的入口。
