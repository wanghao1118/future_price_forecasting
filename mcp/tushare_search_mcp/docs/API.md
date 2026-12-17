# Tushare MCP 接口

服务通过 `main.py` 提供只读 stdio JSON-RPC，不启动 HTTP 服务。

- `tushare_list_datasets`：按关键词或类别发现数据集。
- `tushare_describe_dataset`：读取参数、字段及单位定义。
- `tushare_query`：按明确的数据集、参数和字段执行查询。
- `tushare_health`：检查本地配置，不返回凭据。

参数示例、账号选择与查询限制见 [服务说明](../README.md)；逐字段定义见 [FIELDS.md](../FIELDS.md)，机器目录见 [catalog.json](../catalog.json)。模型调用顺序与缺失值规则见 [MODEL_GUIDE.md](../MODEL_GUIDE.md)。

实验宿主通过 `env/runtime/experiment_market_data.py` 绑定题目截止时间并保存调用回执。普通供应商历史不自动具有严格 PIT 认证，缺失值与供应商错误按实际响应保留。
