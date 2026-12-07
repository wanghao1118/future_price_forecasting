# Macro Factors Search API

服务 ID：`macro-factors-search`。stdio 入口：`python3 mcp/macro_factors_search/main.py`。

工具 `list_macro_factors` 不接受参数，返回全部英文名称、ID、原始来源名称、单位、数据口径和独立检索函数；不返回数据值。

工具 `macro_factors_search`：

| 参数 | 要求 |
| --- | --- |
| `factor_name` | 必填，目录中的英文名称或 ID |
| `start_date` | 必填，`YYYY-MM-DD`，包含起点 |
| `end_date` | 必填，`YYYY-MM-DD`，包含终点 |
| `data_cutoff` | 可选，带时区的 as-of 时间；普通查询默认当前宿主时间，实验使用冻结时间 |
| `limit` | 可选，1–240，默认 100，逐条审核后返回 |
| `offset` | 可选，默认 0，按确定顺序分页 |

返回 `factor`、`request`、`interval_gate`、`time_gate`、`rows`、`pagination` 及来源证据。金融因子保留 `observation` 中的原始字段及各组成子序列；原油序列保留统计期、原单位、合约／地区维度、来源版本及可用时间。`ok` 表示有审核通过的行，`no_results` 表示没有符合条件的存档，`unavailable` 表示请求或审核未通过。

工作台测试：`POST /api/trading-return/mcp-test`，请求体另加 `"server":"macro-factors-search"`。HTTP 网关：`http://localhost:18768/?mcp=macro-factors-search`。

具体函数与时间规则见 [README](../README.md)。
