# Macro News Search API

工具：`macro_news_search`。

| 参数 | 说明 |
| --- | --- |
| `keywords` | 必填，英文关键词，1–256 字符 |
| `start_date` / `end_date` | 包含两端的 UTC+8 民用日期，`YYYY-MM-DD` |
| `start_time` / `end_time` | 或使用带时区的精确时间，终点不包含 |
| `question` | 可选研究问题，用于检查答案泄漏；实验由宿主提供 |
| `limit` | 1–8，默认 5 |
| `offset` | 默认 0 |

两种时间区间必须且只能选择一组。模型不能传入文件路径、数据截止时间或更换冻结问题。区间终点也是信息截止点，且不能超出宿主边界。

返回：`status`、`articles`、`returned_count`、`request`、`time_gate`、`pagination`。每篇新闻保留全文与来源时间证据，先经过确定性时间检查，再经过独立 Agent 的完整正文时间／答案泄漏审核。失败关闭，不释放未审核新闻。

工作台测试请求 `POST /api/trading-return/mcp-test`，额外加 `"server":"macro-news-search"`。只读新闻列表为 `GET /api/macro-news/library`，站内正文为 `GET /api/macro-news/article?id=<article_id>`。

2026-12-10：仅按 `published_at` 不晚于（包含相等）查询终点及原题截止过滤；返回值、审核输入和新审计记录删除所有抓取时间字段。UTC+8 发布时间及推定标记随正文返回。
