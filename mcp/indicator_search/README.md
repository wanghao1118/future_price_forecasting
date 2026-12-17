# Indicator Search

独立合约指标 MCP。目录为 `mcp/indicator_search`，前端显示名称为 **Indicator Search**，服务 ID 为 `indicator-search`。复用现有 `MarketData` 的真实具体月份合约行情；不把主连或其他月份当作请求合约。

输入合约名称、日期区间和带时区的信息获取截止时间；输出按时间排序的 K 线及成交量、持仓量列表。日期包含两端，按来源交易日；默认日线，可选小时、周、月线。先调用 `list_indicator_contracts` 获取当前支持的合约，当前为 WTI、Brent、SC、AU 的 12 个具体月份合约。未知或未指定月份的模糊名称不会自动切换到主力合约。

```sh
python3 -m mcp.indicator_search
# 也可在任意工作目录用绝对路径启动 mcp/indicator_search/main.py
```

无需新增第三方依赖。模型审核沿用项目现有 AIHub 私密配置，不复制密钥。客户端配置示例见 [mcp-config.example.json](mcp-config.example.json)，接口见 [docs/API.md](docs/API.md)。

```json
{"contract_name":"SC2701","start_date":"2026-11-16","end_date":"2026-11-20","data_cutoff":"2026-11-21T12:00:00+08:00"}
```

时间门先检查请求，再检查每根 K 线是否完整、是否严格早于截止时间，最后由本目录独立 `gpt-6.1-sol` Time Gate Agent 逐条审核。小时 K 线保守等待标记时间后一小时；日线等待来源当地日期结束，周/月线等待整个自然周期结束，而且整周期必须位于查询区间内。请求无法放宽 `--max-cutoff` 宿主边界。Agent 超时、输出缺项、哈希不匹配或异常时整页返回空列表。

这是**已完成历史行情的回溯查询**。抓取可发生在截止后；成交价格和数量没有历史原始版本认证，不宣称严格 PIT、最终结算价或完整历史覆盖。`completion_bound_utc` 是保守完成边界，不是已核实的原始公布时间。缺失成交量或持仓量保持 `null`，单位保留供应商原生数量口径，不补零、不插值。源缓存较旧时返回 `source.stale`。原始来源和审核材料保存在 `ops/runtime/indicator-search/requests/<id>/`，未通过的值不会出现在公开结果中。

前端入口为 Trading Return → MCP Server → Indicator Search，支持说明、测试和 stdio 配置。可在实验中选择 `indicator-search`。`env/runtime/experiment_contract_indicators.py` 冻结现有具体月份行情缓存，逐题绑定宿主截止时间，向模型提供独立的 `list_indicator_contracts` 与 `indicator_search`；与内置 `search_indicators` 分开调用。目录发现不代替实际查询；快照缺失时返回不可用，不联网刷新、不换合约、不补值。每次调用保留原服务的 Time Gate 审核，并在评分前重放快照、数值、时间和审核绑定。

验证：

```sh
python3 -m unittest mcp.tests.test_indicator_search -v
node front_end/tests/test_contract_indicator_search_ui.mjs
```
