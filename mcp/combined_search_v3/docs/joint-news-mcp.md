# Neodata + Local News MCP

Trading Return → Base Server → MCP Server 中的 `Neodata + Local News`（ID：`neodata-local-search`）接收 `keywords`、`question`、`cutoff_utc`，可选 `limit`（1–8，默认 5），输出过滤后的新闻。所有新闻 Search MCP（Online、Local、Neodata + Local）的 `keywords` 统一要求英文；题目可继续使用原语言。非英文文字或中英混合关键词会在召回前被拒绝，返回可重试的 `keywords_must_be_english`，不消耗有效搜索次数。页面按 UTC+8 输入和展示，宿主按绝对时刻比较。

每次分别从冻结的本地统一新闻库和 Neodata `get_news_financial` 召回，合并候选、去重并保留 `retrieval_source`。Neodata 的日期参数仅帮助召回，实际边界由代码检查 `publishTime` 对应的精确时间；秒与毫秒 epoch 均按 UTC 转换。首发或源站修订时间必须严格 `< cutoff_utc`，相等也拒绝；只有日期、无时区或无效时间不放行。本地新闻沿用现有的来源、正文、标签和修订检查。每源最多审核 8 条候选，最终最多返回 `limit` 条。

代码检查后，独立 Gate Agent 经项目既有 AIHub 适配器调用 `gpt-6.1-sol`，逐批读取完整题目和候选标题、摘要、正文及来源字段，拒绝直接陈述该题目标结果的新闻，保留不直接泄漏答案的既有事实和预测。不会读取标准答案、评分、未来行情或其他实验结果。LLM 必须无冲突地覆盖每条候选。审核调用不可用、超时、返回格式错误、漏判或矛盾判断时，等待 10 秒再调用，总共最多尝试 5 次（4 次等待）；单次调用关闭 AIHub 通用适配器的额外重试，避免叠加退避。任何一批连续 5 次失败，整次检索返回 `status=failed`、`fatal=true`、`error.code=news_review_failed`，所有候选均不释放，该题评测记为失败，不继续生成交易或结算。真实的全部拒绝仍是 `no_results`。AIHub 作答链在工具结果返回后立即停止；Codex 作答链通过最终冻结回执校验将该题判为失败，即使其忽略工具错误继续作答也不会采纳预测。

当前 Local 和 Combined 均返回完整存档正文，不再设置原先单篇 4,000 字符、整次 6,000 字符和响应 45,000 字节预算；Combined 不再按 24,000 字符丢弃长候选，NeoData 传输也取消了 4 MB 响应上限。条数上限及时间、来源与答案泄漏核验保留。这些设置只涉及新闻证据，不改变作答模型的输出 token 配置。超出上游模型自身上下文等限制时，仍按审核失败规则处理。历史回执按当时的内容规则验证，不改写旧实验结果。

每个来源单独记录状态。一边召回不可用时，允许返回另一边经过全部 Gate 的新闻，并标记 `retrieval_status=partial`；页面明确提示部分来源不可用。无合规结果是 `no_results`，召回故障导致无法提供新闻是 `unavailable`，审核重试耗尽是 `failed`。Local 网页测试和 Online 网页测试中的 AIHub 二次审核也采用相同重试和失败标记；实验 Local 检索本身只有代码 Gate，不增加新的 AIHub 审核。

## 使用

网页测试使用现有 `POST /api/trading-return/mcp-test`，请求示例：

```json
{
  "server": "neodata-local-search",
  "keywords": "crude oil inventories",
  "cutoff": "2026-11-19T15:00:00+08:00",
  "question": "2026年11月20日SC原油期货的收盘价、最高价和最低价会是多少？",
  "limit": 5
}
```

独立 stdio MCP 启动命令：

```bash
python3 -m mcp.combined_search_v1.service --database data_lake/local_news/news.sqlite3
```

工具名为 `search_news`，必填三个参数 `keywords`、`question`、`cutoff_utc`。标准输出仅包含 JSON-RPC 消息。

在 Trading Return → Experiment → Setup 选中此 MCP 后，实验的 `search_news` 使用联合召回（与其他 MCP 同选时也采用此联合服务）。实验模式的题目与截止时间由宿主冻结并注入，作答模型只能传关键词和数量，不能自行改题或放宽时间；原有技术指标检索保持不变。仅创建或选择 MCP 不会启动实验。

## 配置和审计

Neodata 固定连接 `https://neodata.tencent.com/proxy/mcp`，启动时校验服务及工具。Bearer token 从 `NEODATA_TOKEN` 或 `NEODATA_TOKEN_FILE` 读取，默认文件 `~/.config/futures-front_end/neodata_token` 必须仅当前用户可读。AIHub 继续使用项目既有私有配置。凭据不进入仓库、模型输入或返回结果。

网页测试审核记录位于 `results/trading-return/neodata-local-search/<请求ID>/`；实验记录位于每题 `model/search/`。保存候选、代码判断、LLM 实际 Prompt/决定和返回新闻，实验沿用哈希绑定的检索凭证。每批 `review-N/retry.json` 记录尝试次数及状态，`attempt-N/` 保留各次实际 Prompt、决定和接口审计。审计重放只核对已冻结的候选与 Gate 决定、重新执行时间及内容绑定检查，不重新请求 Neodata 或 LLM。

## 独立的 v2、v3、v4

三者分别继承原 `2 Source Combined Search` 的本地库 + NeoData 召回、严格发布时间/修订边界、答案泄漏审核及冻结审计，不是依次叠加的流水线。原 v1 与历史实验不变。网页 MCP Server、Setup 和 AIHub/Codex 运行时均可使用；每个实验只能选择一个 Combined 版本，可同时选择其他独立 MCP。

| 页面名称 | 服务 ID | 输入 | 返回给作答模型 |
| --- | --- | --- | --- |
| Combined Search MCP v2 | `neodata-local-search-v2` | 英文关键词；宿主冻结题目与截止时间 | 正文中的时间经来源时区 Agent 识别、代码转换为 UTC+8 的新闻 |
| Combined Search MCP v3 | `neodata-local-search-v3` | 英文关键词；宿主冻结题目与截止时间 | 每条新闻的独立摘要，含关键信息和原文数据记录 |
| Combined Search MCP v4 | `neodata-local-search-v4` | 研究问题；宿主冻结截止时间 | Search Agent 的答案、来源引用和未知项 |

### v2：来源时区与正文时间

先运行原时间与答案泄漏 Gate，再调用独立 `gpt-6.1-sol` 来源时间 Agent。Agent 只提出原文中精确时间片段及来源时区的提取计划，不改写新闻；代码用 `zoneinfo` 的历史夏令时将其转换为 `+08:00`。来源默认时区仅用于无显式时区的来源本地时钟，正文明确的事件时区优先。EIA/BLS/Fed 等发布机构和中国新闻机构有明确配置；Reuters 等全球媒体不按总部位置推断事件时区，存储后的 `Z`/`+08:00` 发布时间也不作为原文时区证据。

转换后的正文保留有标签的原时间片段。只有日期时表示 UTC+8 下的整日区间，不制造精确时刻；未知时区、夏令时重复/不存在的时钟、无法确定的日期和统计期间明确标注未转换。`published_at` 展示为 UTC+8，`source_published_at` 保留原值；截止审核始终使用原始绝对时刻，不放宽边界。

`time-normalization-N/attempt-N/` 保存完整输入和计划，时间 Gate 凭据绑定原文、计划和转换后正文。重放时逐项检查来源、片段、数值换算及哈希，不再调用模型或供应商。

### v3：逐条摘要与数据保留

原 Gate 放行后，由独立 `gpt-6.1-sol` News Summary Agent 对每条将返回的新闻分别生成摘要，包含事件、相关主体、供需影响、关键事实、预测/实际属性及不确定性。数值性要点必须逐字引用证据，禁止改单位、改精度或计算新值；宿主另外保留原文所有含数字的句子，带上单位、日期和上下文，防止摘要漏掉数据。定性摘要可以压缩，数据密集的报道可能仍有较长的数据部分。

作答模型收到的每条 `articles[].body/summary` 均为摘要内容，`provided_content_scope=article_summary_with_source_data`。完整原文仅留在冻结召回/审核记录；摘要决策、证据和输出均可离线重放校验。

### v4：问题驱动的 Search Agent

模型的 `search_news` 参数是 `question`，可选 `limit`，不接受 `keywords`、目标题覆盖或截止覆盖。研究问题可使用中文；Search Agent 内部生成英文关键词。每个问题最多设计 3 个互补检索，整个冻结题目最多执行 8 个内部检索，重启后继续计数。

每次内部检索仍以宿主原冻结题目执行发布时间和答案泄漏 Gate；研究子问题不能替代目标题以绕过审核。只有 Gate 放行的新闻会进入 Search Agent 的回答阶段。答案附带真实新闻 ID、精确证据片段、来源和未知项；没有合规证据时明确无法回答，不以模型记忆补全。完整正文不返回外层作答模型，只返回答案与引用片段。逐题记忆泄漏审核会同时读取模型实际看到的 Search Agent 答案和引用，区分检索工具内容与作答模型自行补充的事实，不读取未放行的内部候选。

网页测试 `POST /api/trading-return/mcp-test` 的 v4 请求如下，不含 `keywords`：

```json
{"server":"neodata-local-search-v4","question":"截止前最新的美国商业原油库存及炼厂投入变化是什么？","cutoff":"2026-11-19T15:00:00+08:00","limit":5}
```

独立 stdio 命令分别为 `python3 -m mcp.combined_search_v2.service`、`python3 -m mcp.combined_search_v3.service`、`python3 -m mcp.combined_search_v4.service`。v2/v3 与 v1 一样接受 `keywords + question + cutoff_utc`；v4 只接受 `question + cutoff_utc`，均可加 `limit`。

新 Agent 沿用最多 5 次、间隔 10 秒的审核重试策略。任一阶段耗尽重试时返回 `news_review_failed` 和具体 `stage`，不退回原文、未审核结果或无依据答案；本题评估停止。各版本审计写入各自服务 ID 对应的目录。
