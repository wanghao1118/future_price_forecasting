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

1. 正文存在且正文哈希有效。
2. `published_at` 落在查询区间内，不晚于（包含相等）区间终点和宿主截止时间；相等时允许。
3. 独立 Time Gate Agent 阅读完整标题与正文，核对后续修订、未来已实现信息、预测目标的实际答案泄漏及时间冲突。

`published_at` 统一为 UTC+8。精确来源时间直接换算；仅有日期且时区未知时，采用全部可能民用时区范围的保守发布上界，设置 `published_at_is_imputed`、`published_at_estimated` 和 `publication_time_kind`，不声称是确切首发时点。未知发布时间、正文不可用或审核失败不释放新闻。明确在截止前公布的预测或未来日程不当作已实现结果。

本 MCP 仅按发布时间判断信息可用性；返回结果、候选数据、模型审核输入和新审计记录均删除所有抓取时间字段。正文保持原文，来源和正文哈希用于核对。日期较早的历史资料只要发布时间符合原题截止即可进入审核，但不因此获得未修订首发版本认证。

返回 `articles`：完整正文、标题、来源网址、UTC+8 发布时间、时间推定标记和逐条审计绑定；`time_gate` 保存时间和泄漏审核结果。无合格新闻返回 `no_results`，请求或审核失败返回 `unavailable`。被拒绝的正文不返回给模型。

`macro_news_library_info` 仅说明接口和来源范围，不返回正文。请求、候选原文、实际模型输入输出及审计凭证存于 `ops/runtime/macro-news-search/`。

实验会冻结新闻库及哈希，重放只检查已冻结原文和 Agent 凭证，不读取实时新闻或重新调用模型。此前冻结的数值版历史运行保留原协议，仅由 `env/runtime/legacy_*macro_news*` 读取；当前 MCP 对外只提供新闻检索。

2026-12-08 原油补充仅接收 Excel 任务 03/08/09/11，新闻及资料共 64 份。每条保留原文、原始标题、来源 URL、发布时间精度及推定标记，并完整返回 `task_number` 与 `structured_evidence`。未知发布时间的参考资料不通过时间检索：

| 任务 | 英文检索词示例 | 结构化证据 |
| --- | --- | --- |
| 03 EIA 48 期 | `EIA weekly crude inventory report availability` | 2026 年 01-07—12-02 已发布各周的 `report_date`、`release_upper_bound_at`、`exact_first_release=false`；是报道时间上界，不是机构首发瞬间。|
| 08 SC 仓单 | `INE SC warehouse warrant article publication` | 09-04/09-11 仅证明报道时间；动态图表不证明该时刻已公布当期数值，`value_release_at_article_time_verified=false`。另存首批 59 日的日期级日历参考，未知精确时刻不放行。|
| 09 炼厂样本 | `China major refinery utilization secondary report` | 两期数值匹配的研报及 OilChem 样本调整说明；`juyuan_crosswalk_verified=false`，不认定聚源固定样本已补齐。|
| 11 参数公告 | `INE SC exchange fee schedule` / `INE SC margin trading limit` | 10 份手续费、保证金及开仓限额资料，包括 06-25 生效的交易所费率原始附件、09/10 月规则。一般、套保、平今与经纪商加收须区分；不是完整账户成本时间线。|

这些元数据与原文一并送独立审核并绑定哈希。补充索引为 `data_lake/macro_news/articles/oil_supplements.json`。历史查询以冻结的原题截止和 `published_at` 判断资格；首发版本未认证的限制明确保留。
