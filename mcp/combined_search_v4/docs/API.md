# 接口与审计

服务 ID：`neodata-local-search-v4`。

输入研究问题，由 Search Agent 设计英文关键词、联合搜索本地新闻与 Neodata；Time Gate 过滤后仅将合规新闻交回 Search Agent，最后向作答模型返回带来源引用和未知项说明的问题答案。

现有宿主输入约定：

```json
{
  "question": "Research question (string)",
  "cutoff_utc": "date-time",
  "limit": "1-8 per internal query"
}
```

调用说明：

Provide a research question, not keywords. The Search Agent designs English keyword queries and searches the original Combined Search sources. Each query's news is filtered by the original timestamp and answer-leak Gate using the host's frozen target question and cutoff. Only approved news returns to the Search Agent, which answers the research question with source citations and explicit limitations. Never replace the frozen target question or cutoff. Up to 3 internal searches per research question and 8 per frozen case.

原始召回、时间核验、模型判定与返回内容按既有流程保存在 `results/` 的服务审计目录。检查失败时保持明确的失败／无结果状态，不释放未审核内容。
