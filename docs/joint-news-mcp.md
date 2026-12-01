# Neodata + Local News MCP

Trading Return → Base Server → MCP Server 中的 `Neodata + Local News`（ID：`neodata-local-search`）接收 `keywords`、`question`、`cutoff_utc`，可选 `limit`（1–8，默认 5），输出过滤后的新闻。页面按 UTC+8 输入和展示，宿主按绝对时刻比较。

每次分别从冻结的本地统一新闻库和 Neodata `get_news_financial` 召回，合并候选、去重并保留 `retrieval_source`。Neodata 的日期参数仅帮助召回，实际边界由代码检查 `publishTime` 对应的精确时间；秒与毫秒 epoch 均按 UTC 转换。首发或源站修订时间必须严格 `< cutoff_utc`，相等也拒绝；只有日期、无时区或无效时间不放行。本地新闻沿用现有的来源、正文、标签和修订检查。每源最多审核 8 条候选，最终最多返回 `limit` 条。

代码检查后，独立 Gate Agent 经项目既有 AIHub 适配器调用 `gpt-6.1-sol`，逐批读取完整题目和候选标题、摘要、正文及来源字段，拒绝直接陈述该题目标结果的新闻，保留不直接泄漏答案的既有事实和预测。不会读取标准答案、评分、未来行情或其他实验结果。LLM 必须无冲突地覆盖每条候选。审核调用不可用、超时、返回格式错误、漏判或矛盾判断时，等待 10 秒再调用，总共最多尝试 5 次（4 次等待）；单次调用关闭 AIHub 通用适配器的额外重试，避免叠加退避。任何一批连续 5 次失败，整次检索返回 `status=failed`、`fatal=true`、`error.code=news_review_failed`，所有候选均不释放，该题评测记为失败，不继续生成交易或结算。真实的全部拒绝仍是 `no_results`。AIHub 作答链在工具结果返回后立即停止；Codex 作答链通过最终冻结回执校验将该题判为失败，即使其忽略工具错误继续作答也不会采纳预测。

当前 Local 和 Combined 均返回完整存档正文，不再设置原先单篇 4,000 字符、整次 6,000 字符和响应 45,000 字节预算；Combined 不再按 24,000 字符丢弃长候选，NeoData 传输也取消了 4 MB 响应上限。条数上限及时间、来源与答案泄漏核验保留。这些设置只涉及新闻证据，不改变作答模型的输出 token 配置。超出上游模型自身上下文等限制时，仍按审核失败规则处理。历史回执按当时的内容规则验证，不改写旧实验结果。

每个来源单独记录状态。一边召回不可用时，允许返回另一边经过全部 Gate 的新闻，并标记 `retrieval_status=partial`；页面明确提示部分来源不可用。无合规结果是 `no_results`，召回故障导致无法提供新闻是 `unavailable`，审核重试耗尽是 `failed`。Local 网页测试和 Online 网页测试中的 AIHub 二次审核也采用相同重试和失败标记；实验 Local 检索本身只有代码 Gate，不增加新的 AIHub 审核。

## 使用

网页测试使用现有 `POST /api/trading-return/mcp-test`，请求示例：

```json
{
  "server": "neodata-local-search",
  "keywords": "原油 库存",
  "cutoff": "2026-11-19T15:00:00+08:00",
  "question": "2026年11月20日SC原油期货的收盘价、最高价和最低价会是多少？",
  "limit": 5
}
```

独立 stdio MCP 启动命令：

```bash
python3 -m newsdesk.joint_news_search --database newsdesk/data/news.sqlite3
```

工具名为 `search_news`，必填三个参数 `keywords`、`question`、`cutoff_utc`。标准输出仅包含 JSON-RPC 消息。

在 Trading Return → Experiment → Setup 选中此 MCP 后，实验的 `search_news` 使用联合召回（与其他 MCP 同选时也采用此联合服务）。实验模式的题目与截止时间由宿主冻结并注入，作答模型只能传关键词和数量，不能自行改题或放宽时间；原有技术指标检索保持不变。仅创建或选择 MCP 不会启动实验。

## 配置和审计

Neodata 固定连接 `https://neodata.tencent.com/proxy/mcp`，启动时校验服务及工具。Bearer token 从 `NEODATA_TOKEN` 或 `NEODATA_TOKEN_FILE` 读取，默认文件 `~/.config/futures-newsdesk/neodata_token` 必须仅当前用户可读。AIHub 继续使用项目既有私有配置。凭据不进入仓库、模型输入或返回结果。

网页测试审核记录位于 `newsdesk/data/trading-return/neodata-local-search/<请求ID>/`；实验记录位于每题 `model/search/`。保存候选、代码判断、LLM 实际 Prompt/决定和返回新闻，实验沿用哈希绑定的检索凭证。每批 `review-N/retry.json` 记录尝试次数及状态，`attempt-N/` 保留各次实际 Prompt、决定和接口审计。审计重放只核对已冻结的候选与 Gate 决定、重新执行时间及内容绑定检查，不重新请求 Neodata 或 LLM。
