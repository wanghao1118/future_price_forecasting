# 段落检索接口

stdio 使用 JSON-RPC，工具 `search_news`。宿主提供 `environment_id`、公开 `case`、绝对 `news_snapshot_path`、`news_snapshot_sha256` 和服务名 `news_service=loca_lembedding_search`。必须使用经宿主核验的精确 UTC 时间窗。模型每题最多八次，每次最多八段。

```json
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search_news","arguments":{"query":"How did changes in US crude inventories affect refinery demand?","limit":5}}}
```

工作台使用已有的 `POST /api/trading-return/mcp-test`，传入 `server`、`question`、带时区的 `cutoff`、`query` 和可选的 `family`、`limit`。工作台返回 `results`，模型返回 `articles`。每项的 `body` 只含对应段落，`id` 与 `chunk_id` 相同，`article_id` 对应新闻，`chunk_number` 从 1 开始。时间字段含 `published_at`、`published_at_utc`、`collected_at` 以及存在的修订时点。回补版本保留 `historical_version_unverified` 标记。归一化内积即余弦相似度。

创建向量实验时服务自动绑定当前索引。配对关键词实验可显式传相同的 `local_news_snapshot` 哈希以冻结同一新闻范围并启用相同的语义审核。两组均保留 Env 内置技术工具。独立审核记录包含时间门决策及模型审核结果。重放使用冻结的查询向量和审核决定，重新筛选、排序并核对响应哈希，不会重新访问模型。
