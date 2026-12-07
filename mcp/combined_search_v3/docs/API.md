# 接口与审计

服务 ID：`neodata-local-search-v3`。

继承原 Combined Search 的联合检索与 Time Gate；由独立模型逐条总结合规新闻，保留关键事件、数值、单位、统计期及不确定性，向作答模型返回每条新闻的摘要。

现有宿主输入约定：

```json
{
  "keywords": "English keywords only (string, 1–256 characters)",
  "question": "string",
  "cutoff_utc": "date-time",
  "limit": "1-8"
}
```

调用说明：

Use English search keywords only. Translate concepts into English and transliterate names before calling any news search tool, even when the question or source news is in another language. Examples: crude oil inventories, gold demand, OPEC, Federal Reserve interest rates. Provide keywords, the full question and cutoff_utc. Search local news and Neodata behind the original timestamp and answer-leak gates. After filtering, a separate News Summary Agent summarizes every returned article independently. Returned summaries contain key information, qualifications and a verbatim source-data ledger preserving figures, dates, units and context. Cite the source and article id. Original full articles remain in private audit records; this tool returns per-article summaries.

原始召回、时间核验、模型判定与返回内容按既有流程保存在 `results/` 的服务审计目录。检查失败时保持明确的失败／无结果状态，不释放未审核内容。
