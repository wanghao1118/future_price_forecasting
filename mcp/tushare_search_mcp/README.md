# tushare_search_mcp

独立 Tushare 只读 stdio MCP，入口 `main.py`，Python 3.9+，无需第三方包或网页服务。目录发现与查询工具会直接向模型提供数据字段和参数。

## 数据与字段

当前快照含 **317 个目录条目、264 个允许只读查询的 API、4,070 条输出字段定义**，字段跨接口重复计数。分类页、SDK 聚合方法、组合保存/删除和文件交付产品不可调用。允许调用表示本封装支持入口，不代表账号拥有所有独立权限或完整历史。

| 范围 | 典型字段/数据集 |
| --- | --- |
| 股票基本资料、日历 | stock_basic 的 ts_code/name/industry/list_date；trade_cal 开市日期 |
| 股票日线、分钟、实时、估值 | daily/stk_mins/rt_min 的 OHLC、vol、amount；复权因子、PE/PB、市值 |
| 期货行情与基本面 | fut_mapping.mapping_ts_code；fut_daily 的 close/settle/oi；ft_mins 分钟；仓单、持仓排名和库存 |
| 财务、股东和公司行为 | 财务三表、财务指标、分红、股东、质押、解禁、回购 |
| 资金、行业和市场行为 | 个股/板块资金、两融、龙虎榜、概念成分、涨跌停、竞价 |
| 基金、ETF、指数、债券、期权 | 净值/持仓/份额、行情、指数权重及债券/期权合约资料 |
| 港美股、外汇、黄金现货 | hk_daily/us_daily；外汇及上金所资料和价格 |
| 国内外宏观 | GDP/CPI/PPI/PMI、货币社融、Shibor 等利率/收益率 |
| 新闻、公告和研究语料 | news 标题/正文/时间；anns_d 公告 URL；irm_qa_sh 问题/回复 |

逐项字段、类型、官方含义和单位见 [FIELDS.md](./FIELDS.md)；机器定义及文档来源见 [catalog.json](./catalog.json)。运行时读取本地目录，不依赖 `tmp/`。

## 模型工具

| 工具 | 用途 |
| --- | --- |
| tushare_list_datasets | 按类别、接口或字段关键词查目录，offset/limit 分页 |
| tushare_describe_dataset | 查看输入参数/必填项和输出字段，可用 field_query 过滤 |
| tushare_query | 明确选字段，执行只读 API；可显式选择 account=1 或 2 |
| tushare_health | 仅查本地配置，不发送数据请求或输出凭据 |

模型规则见 [MODEL_GUIDE.md](./MODEL_GUIDE.md)，也通过 MCP 初始化 instructions 发送。顺序是 **查目录 → describe 查字段 → query**。

```json
{"name":"tushare_describe_dataset","arguments":{"dataset_id":"fut_daily","field_query":"oi"}}
```

```json
{"name":"tushare_query","arguments":{"dataset_id":"fut_daily","parameters":{"ts_code":"AU2702.SHF","trade_date":"20261204"},"fields":["close","settle","oi"],"max_rows":10}}
```

查询会补入文档中的代码/日期字段用于验证。max_rows 是模型预览上限；截断、缺失字段、源行数和供应商分页状态分别报告，不编造源分页或覆盖。

## 启动

凭据使用本目录被 Git 忽略的 `.env`（本机 0600），变量为 `TUSHARE_TOKEN`、可选 `TUSHARE_TOKEN_2`；环境变量优先，也支持 `--env-file`。真实凭据不在脚本或配置示例中。

```bash
python3 "/Users/jasson/Documents/ChatGPT/futures_price_forecasting/mcp/tushare_search_mcp/main.py"
```

服务通过标准输入输出等待 JSON-RPC，不启动 HTTP 网站，支持任意工作目录。客户端接入示例见 [mcp-config.example.json](./mcp-config.example.json)，不改写全局客户端配置。

Trading Return 实验可显式选择 `tushare_search_mcp`。宿主通过 `env/runtime/experiment_market_data.py` 冻结目录、绑定每题截止时间、执行原生发现与查询工具，并保存调用、供应商响应及审核回执。模型至少执行一次有效查询请求，目录发现不代替查询。查询日期及响应必须早于截止时间；普通修订统计缺少当时的发布与版本证据时按未知处理，不宣称供应商历史为严格 PIT。每题最多 8 次供应商请求，不自动重试或换账号。

## 口径与更新

- 股票日线 vol 为手、amount 为千元；股票分钟为股/元；期货日线成交额为万元。单位按该接口字段表处理。
- 主力分钟先 fut_mapping，再按实际月合约查 ft_mins。Tick 是额外 CSV 服务。
- 独立权限/限频/覆盖按实际响应；不自动切账号或原样重试。普通供应商历史不是严格 PIT，不能替代既有 Macro Factors Search 时间审核。

```bash
python3 mcp/build_market_catalogs.py --provider tushare
python3 mcp/build_market_catalogs.py --provider docs
python3 -m unittest discover -s mcp/tests -p test_market_data_mcps.py -v
```

来源：[Tushare 官方目录](https://tushare.pro/document/2)，采集时间和逐文档散列见 catalog.json。刷新只读文档，启动时不自动抓取全部文档。
