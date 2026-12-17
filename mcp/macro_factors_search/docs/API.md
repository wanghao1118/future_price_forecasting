# Macro Factors Search API

服务 ID：`macro-factors-search`。stdio 入口：`python3 mcp/macro_factors_search/main.py`。

工具 `list_macro_factors` 不接受参数，返回全部英文名称、ID、原始来源名称、单位、数据口径和独立检索函数；不返回数据值。

工具 `macro_factors_search`：

| 参数 | 要求 |
| --- | --- |
| `factor_name` | 必填，目录中的英文名称或 ID |
| `contract` | 可选，WTI 分月因子可指定精确合约，如 `CLZ26` 或 `CLZ26.NYMEX` |
| `start_date` | 必填，`YYYY-MM-DD`，包含起点 |
| `end_date` | 必填，`YYYY-MM-DD`，包含终点 |
| `data_cutoff` | 可选，带时区的 as-of 时间；普通查询默认当前宿主时间，实验使用冻结时间 |
| `limit` | 可选，1–240，默认 100，逐条审核后返回 |
| `offset` | 可选，默认 0，按确定顺序分页 |

返回 `factor`、`request`、`interval_gate`、`time_gate`、`rows`、`pagination` 及来源证据。金融因子保留 `observation` 中的原始字段及各组成子序列；原油序列保留统计期、原单位、合约／地区维度、来源版本及可用时间。`ok` 表示有审核通过的行，`no_results` 表示没有符合条件的存档，`unavailable` 表示请求或审核未通过。

返回行顶层及 `observation`、`evidence` 的 `published_at` 是正式因子登记中的 UTC+8 发布时间。`observation` 另含 `published_at_estimated`、`published_at_is_imputed`、`published_at_is_sentinel`、`publication_time_kind`、`publication_source_clock` 和 `publication_metadata_ref`。推定与日末补值保留标记；缺失数值的 2099 占位在返回前被排除。仅发布时间须不晚于（包含相等）截止时间；所有抓取时间字段从结果和审核输入中删除，原始来源快照及首发版本核验语义不变。

工作台测试：`POST /api/trading-return/mcp-test`，请求体另加 `"server":"macro-factors-search"`。HTTP 网关：`http://localhost:18768/?mcp=macro-factors-search`。

具体函数与时间规则见 [README](../README.md)。

## CL

`list_macro_factors` 返回 `cl_rule` 和 [cl_calendar](../factors/cl_calendar.csv)。每个合约都列出挂牌首日 `first_trade`、最后交易日 `last_trade` 和日历来源 `source`。日历覆盖 CLG26 至 CLG38 共 145 个合约。日历描述可交易区间，不承诺本地有报价。

例如，查询 2026 年 12 月交割合约在 10 月的结算价，可以这样请求。

```json
{"factor_name":"wti_settlement","contract":"CLZ26","start_date":"2026-10-05","end_date":"2026-10-23","data_cutoff":"2026-10-25T21:30:00Z"}
```

1. 先校验请求日期与宿主截止时间。以交易所交易日为准，将请求范围与挂牌首日至最后交易日取交集，含两端。尚未进入交割月、尚未成为主力都不妨碍查询。CLX26 截至 2026-10-20，CLZ26 截至 2026-11-20，CLH37 从 2026-11-23 起可查。
2. `interval_gate.cl_contract` 给出挂牌起止日和本次有效边界 `effective_start`、`effective_end`。完全在挂牌前、到期后或无适用交易日的请求分别返回 `no_results` 和原因 `before_first_trade`、`after_last_trade`、`no_cl_trade_date`，不计数据缺口。排除周末，结算价另排除 2026 年无日结算的节假日。其他年份需另核交易所休市安排。
3. `contract` 支持 WTI 开高低收、结算、成交量、分月成交量排名和最后交易日因子。按精确合约筛选后分页。没有登记的合约返回 `unknown_cl_contract`。未指定合约时可返回多个合约，须核对 `observation.dimensions.contract`。计算月差时分别查询 M 和 M+1 的同一交易日，禁止用主连、收盘价或其他月份补结算价。
4. 有效区间内仍须满足 `published_at <= data_cutoff` 和独立审核。没有通过的记录时核对发布时间、来源及返回的拒绝原因，再判断是否需要补库。不能把尚未发布或未通过审核等同于库内缺失。要求交易所原件时还须核实来源标识。

截至 2026-12-16，134 个未到期合约取自 [CME CL 日历](https://www.cmegroup.com/markets/energy/crude-oil/light-sweet-crude/calendar)。11 个已到期合约采用归档到期日，挂牌首日依 [NYMEX 历史挂牌规则](https://www.cmegroup.com/content/dam/cmegroup/market-regulation/rule-filings/2018/01/18-003.pdf#page=2) 推算，标记为 `archived_expiry_and_listing_rule`。新增月份或交易所调整日期时需更新日历文件，并按 [CME 假期安排](https://www.cmegroup.com/trading-hours) 更新年度结算休市日。
