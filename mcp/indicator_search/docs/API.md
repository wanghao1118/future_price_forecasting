# Indicator Search API

提供 JSON-RPC stdio MCP：`initialize`、`ping`、`tools/list`、`tools/call`；入口支持任意客户端工作目录。

## `list_indicator_contracts`

输入 `{}`，返回 `contracts`（具体月份名称、代码、ID、交易所、价格单位）、`periods`、`indicators`。不返回行情值。

## `indicator_search`

| 输入 | 说明 |
| --- | --- |
| `contract_name` | 必填，目录中的精确代码、ID 或带月份名称；如 `SC2701`、`sc-202701`、`上海原油2027年1月` |
| `start_date`, `end_date` | 必填，`YYYY-MM-DD`，含两端，按来源交易日；周/月整周期必须位于区间内 |
| `data_cutoff` | 必填，带明确时区的 ISO 时间；不允许未来截止时间，完成边界必须严格早于它 |
| `period` | `1h`、`1d`（默认）、`1w`、`1M` |
| `indicators` | 可选，默认全部：`open`、`high`、`low`、`close`、`volume`、`open_interest` |
| `limit`, `offset` | 默认 100、0；最多每页审核 240 根；用 `pagination.next_offset` 翻页 |

拒绝未知字段、无效日期、倒序区间、未来区间、模糊合约、非法指标、无时区时间、放宽宿主截止时间。非法请求不会读取供应商行情。

成功响应包括 `contract`、`period`、`interval`、`cutoff_utc`、`indicators`、`units`、`source`、`time_gate`、`pagination` 和 `rows`。每行包含 `row_id`、`date`、所选指标值、`completion_bound_utc`；小时线另含 `time_utc`。日线的日期是交易日标签，不冒充 UTC 午夜可用时间。

`status` 为 `ok`、`no_results` 或 `unavailable`。`unavailable` 的 `rows` 总为空；`reason` 给出请求、来源或审核失败原因。无候选时不调用模型。分页偏移针对硬性检查合格的候选；Agent 拒绝的行仍计入本页 `examined_count`。不在公开结果回传供应商全文或最新行情摘要，避免附带区间外数值。

`source.fetched_at` 是本次使用的来源版本抓取时间，`source.capture_sha256` 对应私有 `source.json`。`point_in_time_certified=false`、`coverage_complete=false` 明确披露历史版本和完整覆盖尚未认证。

工作台 `POST /api/trading-return/mcp-test` 接受同一参数对象，另加 `"server":"indicator-search"`；保持既有本机及同源校验。
