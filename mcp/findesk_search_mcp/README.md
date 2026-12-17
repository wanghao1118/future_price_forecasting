# findesk_search_mcp

独立 FinDesk 只读 stdio MCP，入口 `main.py`，Python 3.9+，无需第三方包、网页服务或临时测试目录。

## 数据与字段

当前目录有 **140 个 REST 端点/公开 function 条目，其中 136 个允许只读 JSON 查询**；另可发现 96 个官方 MCP 工具的能力说明。部分官方工具没有对应公开 REST 入口，本封装不假定可直接调用同名工具。

字段索引有 **7,598 条按数据集计算的响应路径**，包含数据字段、响应元信息和已观察样本字段，跨数据集重复计数；不是 7,598 个独立市场指标。`official_response_schema` 与 `official_observed_example` 分别标记，均不保证每次有值。动态指标和专题字段需继续在线检索精确字典。

| 范围 | 典型字段或入口 |
| --- | --- |
| 股票/期货历史 | history 的 time/code、OHLC、volume/amt、期货持仓量 |
| 全球宏观 | global_macro_series 的 data.rows[].date/value/value_raw/series_id、频率/单位/覆盖 |
| 精确宏观 | macro 的 time/edb_value 或 id/time/value；describe 返回已登记代码映射 |
| 国际商品现货 | international_commodity_spot 的 date/price/unit/frequency/price_type/definition_id |
| 新闻和历史资讯 | latest_news/search_news/news_history 的 headline/facts/insight/pub_dt/source_url、评分和情感 |
| 研报 | search_library/library_detail 的 file_id/file_name/publish_date/organization/summary |
| 财务、资金、股东、板块 | 公开 function 与专用模板的原生字段 |
| 基金、ETF、指数、债券、港美股、加密资产 | 对应端点的价格/净值/持仓/估值/基础资料 |
| 产业和研究级时点事实 | 产业指标、历史行业/公司事件/财务事实、版本与覆盖 |

完整路径见 [FIELDS.md](./FIELDS.md)，机器合同见 [catalog.json](./catalog.json)。响应 JSON 路径不是自动可传给 indicators 的名称；优先用字典返回的精确代码，或带 `request_field` 的指标名。

## 模型工具

| 工具 | 用途 |
| --- | --- |
| findesk_list_datasets | 本地检索数据集、端点和 function |
| findesk_describe_dataset | 查参数、字段/类型/单位、覆盖、计费和字典来源；宏观含精确映射 |
| findesk_search_fields | 在线查 indicators/topics 字段，支持 f/w、模板和分页 |
| findesk_list_capabilities | 查官方工具的市场、粒度、状态和边界 |
| findesk_query | 查询固定公开路径或 function，保留错误、覆盖、计费回执 |
| findesk_health | 仅检查本地配置，不请求数据、不返回 Key |

模型规则见 [MODEL_GUIDE.md](./MODEL_GUIDE.md)，也通过 MCP 初始化 instructions 发送。调用顺序为 **查目录 → describe → 必要时检索动态字段 → query**。

```json
{"name":"findesk_search_fields","arguments":{"query":"收盘价","scope":"indicators","channel":"f","limit":10}}
```

```json
{"name":"findesk_describe_dataset","arguments":{"dataset_id":"global_macro_series","field_query":"rows[].value"}}
```

```json
{"name":"findesk_query","arguments":{"dataset_id":"global_macro_series","parameters":{"series_id":"DGS10","start_date":"2026-09-21","end_date":"2026-09-25","limit":10,"transform":"level"}}}
```

## 宏观修正和数据边界

- 精确宏观别名按官方字典解析为 query_code，并披露 code_mappings。人民币别名对应 M002842089；metadata_code 不用作数值码。原生码仍可能被服务端能力门拒绝。
- 实际日期落在原请求区间外时返回 date_mismatch，不把回退值及包含该值的 warnings/嵌套元信息释放为原日期数据；保留真实日期和扣点回执。
- 空结果是 no_results，保留实际收费；缺失收费字段保持未知，不宣称免费或已退款。不自动重复 POST、换日期/指标或补值。
- DGS10 指定日缺口、CPI 同比原生码拒绝仍是供应商运行态边界。CPIAUCSL 水平值不替代 CPI 同比；日频快照不叫逐笔实时。
- 期权通道暂停、L2 专项、二进制下载不由本封装执行；不开放组合交易或账户管理写操作。
- 普通历史没有项目既有 Macro Factors Search 的可用时点审核，不声明严格 PIT，不自动接入回测实验。

## 启动和更新

凭据使用本目录被 Git 忽略的 `.env`（本机 0600）或进程环境变量 FINDESK_API_KEY，也支持 `--env-file`，环境变量优先。Key 只放固定 FinDesk HTTPS 请求头，不放 URL 或模型参数。

```bash
python3 "/Users/jasson/Documents/ChatGPT/futures_price_forecasting/mcp/findesk_search_mcp/main.py"
```

这是标准输入输出 MCP，不启动 HTTP 网站。客户端示例见 [mcp-config.example.json](./mcp-config.example.json)，不改写全局配置。

Trading Return 实验可显式选择 `findesk_search_mcp`。宿主通过 `env/runtime/experiment_market_data.py` 冻结目录、绑定每题截止时间、执行原生发现、字段检索和查询工具，并保存调用、供应商响应、计量及审核回执。模型至少执行一次有效查询请求，目录发现不代替查询。查询日期及响应必须早于截止时间；普通修订统计缺少当时的发布与版本证据时按未知处理，不宣称供应商历史为严格 PIT。每题最多 8 次供应商请求，不自动重试。

```bash
python3 mcp/build_market_catalogs.py --provider findesk
python3 mcp/build_market_catalogs.py --provider docs
python3 -m unittest discover -s mcp/tests -p test_market_data_mcps.py -v
```

来源：[能力契约](https://ffd.findesk.cn/api/v1/catalog/public-capabilities)、[REST 合同](https://ffd.findesk.cn/ffd-rest-endpoint-contracts.json)、[宏观字典](https://ffd.findesk.cn/ffd-macro-series-dictionary.json)。刷新后重启读取新目录；在线字段检索和数据查询的计量以实际回执为准。
