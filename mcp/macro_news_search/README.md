# Macro News Search

服务 ID：`macro-news-search`。检索 `data_lake/macro_news/articles/` 中已经保存的新闻全文；不检索数值因子。数值、库存序列和合约结算价由 Macro Factors Search 提供。

```sh
python3 mcp/macro_news_search/main.py
```

工具 `macro_news_search` 接受英文关键词和发布时间区间：

```json
{"keywords":"crude oil inventories","start_date":"2026-11-01","end_date":"2026-12-07","limit":5}
```

或使用精确时间：

```json
{"keywords":"Hormuz disruption","start_time":"2026-12-01T00:00:00Z","end_time":"2026-12-07T09:00:00Z","limit":3}
```

日期包含两端，按 UTC+8 民用日解释；精确时间必须携带时区，终点不包含。两组区间参数只能选择一组。`limit` 为 1–8，默认 5；`offset` 用于分页。普通研究可选传 `question`，实验由宿主冻结完整预测问题，模型不能替换问题或放宽时间边界。

区间终点同时是 as-of 截止边界，实验还受宿主冻结截止时间约束。返回新闻必须满足：

1. 正文已在本地存档，正文哈希有效。
2. 新闻首发时间或完整的不确定时间区间落在检索范围内。
3. 首次观察、版本采集和本地正文可用时间严格早于截止点。
4. 独立 Time Gate Agent 阅读完整标题与正文，核对后续修订、未来已实现信息、预测目标的实际答案泄漏及时间冲突。

仅有日期时保留日期精度。来源时区未知时按所有可能的民用时区构造保守时间区间，再与本地已观察的时间上界相交，不猜测零点首发。区间重叠但无法确认范围、发布时间未知、正文不可用或 Agent 失败均不释放新闻。明确在截止前公布的预测或未来日程不当作已实现结果。

返回 `articles`：完整正文、标题、来源网址、首发精度、采集可用时间和逐条审计绑定；`time_gate` 保存时间和泄漏审核结果。没有合规新闻返回 `no_results`，请求或审核失败返回 `unavailable`。被拒绝的正文不返回给模型。

`macro_news_library_info` 仅说明接口和来源范围，不返回正文。请求、候选原文、实际模型输入输出及审计凭证存于 `results/macro-news-search/`。

实验会冻结新闻库及哈希，重放只检查已冻结原文和 Agent 凭证，不读取实时新闻或重新调用模型。此前冻结的数值版历史运行保留原协议，仅由 `env/runtime/legacy_*macro_news*` 读取；当前 MCP 对外只提供新闻检索。
