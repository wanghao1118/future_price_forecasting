# FinDesk MCP 接口

服务通过 `main.py` 提供只读 stdio JSON-RPC，不启动 HTTP 服务。

- `findesk_list_datasets`：发现本地数据集和公开端点。
- `findesk_describe_dataset`：读取参数、字段、单位及覆盖说明。
- `findesk_search_fields`：检索在线指标或专题字段。
- `findesk_list_capabilities`：查看官方能力及边界。
- `findesk_query`：执行已登记的只读查询。
- `findesk_health`：检查本地配置，不返回凭据。

参数示例与计量边界见 [服务说明](../README.md)；逐字段定义见 [FIELDS.md](../FIELDS.md)，机器目录见 [catalog.json](../catalog.json)。模型调用顺序见 [MODEL_GUIDE.md](../MODEL_GUIDE.md)。

实验宿主通过 `env/runtime/experiment_market_data.py` 绑定题目截止时间并保存调用与计量回执。供应商历史不自动具有严格 PIT 认证；日期不匹配、缺失值及查询失败按原有服务规则处理。
