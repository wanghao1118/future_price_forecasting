# indicator search

统一封装现有 28 个宏观指标、沪金策略因子与事件日历入口，包含各入口下的比值、原始组成序列。M 多因子模型不在目录中。服务显示名称为 **indicator search**，MCP 配置标识为 `indicator-search`，检索工具名为 `indicator_search`。另有 `list_indicators` 返回名称、ID、别名和已接入子序列，供模型发现指标。

## 输入与输出

```json
{
  "indicator_name": "G1 美元指数",
  "start_date": "2026-11-16",
  "end_date": "2026-11-20",
  "data_cutoff": "2026-11-26T16:30:00+08:00"
}
```

四项必填。查询日期包括两端，日度数据按来源观测日、月季度数据按期末日、事件按北京时间的预定发生日筛选。`data_cutoff` 是数据可用的最晚时点，必须有明确时区，严格比较 `<`，相等不放行；暂不接受未来截止时间。不是供应商请求的结束日期，也不是把统计日期当作发布时间。

`indicator_name` 接受完整名称、ID、代码和明确别名，例如 `us10y_real`、`R5 黄金避险比价`、`SOFR`、`gold_ratios:silver`、`G8 沪伦金价差`、`事件日历`。只传 G2、G3、G6、B3 等对应多个序列的因子代码会被拒绝，应先查目录。页面上的 TIPS 名义收益率别名映射 `us10y`，实际来源仍是普通美国 10 年名义国债收益率。

可选 `limit`（1–240，默认 100）、`offset`（默认 0）。按观测日期、子序列排序分页，只审核并返回当前页。下一页从 `pagination.next_offset` 继续；被审核 agent 拒绝的数据不补位，不能用返回条数计算下一页偏移。

返回 `rows[].observation` 数值及单位、指标身份、子序列、存档时间、快照哈希、时间审核状态、请求 ID 和分页信息。原始供应商响应、被拒绝的数值、区间外的全局最新参考值均不出现在检索结果中。`ok` 表示至少一条审核放行，`no_results` 表示没有满足条件的已核验数据，`unavailable` 表示请求无效或审核/服务故障，后两者无指标数值。

## 时间可用性与独立审核

1. 供应商接口继续使用原有 `MacroData` 接入、单位和因子计算。每次替换缓存前后保存不可覆盖的完整版本，绑定原始响应与规范化数据的 SHA-256。已有缓存首次纳入存档时，可用时间采用**本机抓取时间与同一缓存文件完成写入时间两者中的较晚值**，不根据历史统计日期回填。
2. 查询选择严格早于 `data_cutoff` 的最新有效存档。来源有新修订时不会覆盖旧存档。已过去的截止时点不触发无意义的历史回填；近期截止时间的查询会检查原有提供器并按缓存 TTL 刷新。请求截止之后新抓到的数据留待后续查询使用，不能进入本次结果。首次无缓存查询可能抓取成功但仍返回无结果，因为本次抓取晚于传入截止时间。
3. 确定性代码检查存档、观测完成标志、未来观测、明确发布日期及日历日程可用时间。日历可返回未来预定事件，前提是该日程已在截止前被获知并存档；不返回实际值、预测值或前值。未核实具体时刻的待定事件不返回。
4. 另起独立 AIHub `gpt-6.1-sol` 请求，每批最多 24 条，审核**最终将返回的完整行**及其截止时间、可用依据。该 agent 无工具、无答案或未来行情访问，所有来源文本仅作数据。它必须以绑定输入哈希的 JSON 逐条作出决定；漏判、重复、矛盾、未知原因、格式错误或超时均导致整个页面数据不释放。模型只能进一步拒绝，不能推翻代码拒绝。

**限制：现有数据并未全部具备原始首发时刻、历史修订版本。** 本机抓取版本只证明完整数据在某个较晚时点已可用，不能声称某个历史统计日即已可用。缺少历史截止前版本时，返回 `no_verified_capture_before_cutoff`。例如 11 月 26 日抓取的季度 GDP 修订值不能给 10 月 1 日的查询使用。独立模型审核也不能补造这个证据；语义判断仍可能出错，时间硬约束由宿主执行。

## 启动与接入

在仓库根目录运行：

```bash
python3 -m newsdesk.indicator_search
```

标准 stdio JSON-RPC MCP，支持协议版本协商、初始化、`tools/list`、`tools/call` 与 `ping`，标准输出仅包含协议消息。无须依赖网页服务运行。遵循 [MCP stdio 传输规范](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports) 与 [工具规范](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)。

任意工作目录的客户端配置示例（替换 Python 路径为本机实际解释器）：

```toml
[mcp_servers.indicator-search]
command = "/usr/bin/python3"
args = ["/Users/jasson/Documents/ChatGPT/futures_price_forecasting/scripts/indicator_search_mcp.py"]
tool_timeout_sec = 1200
```

可通过 `--cache-dir` 指定来源缓存目录、`--audit-dir` 指定请求审计目录；版本存档固定放在缓存目录的同级 `indicator-search/snapshots/`，确保提供器刷新与不同审计目录共享同一份历史。通过 `--max-cutoff 2026-11-24T12:00:00Z` 锁定宿主拥有的时间上限，调用方无法放宽。独立 agent 使用项目已有 AIHub 私有配置，来源接口使用已有凭据，不复制密钥进 MCP 配置或返回值。

网页入口：Trading Return → Base Server → MCP Server → indicator search → 测试。请求经本机 `POST /api/trading-return/mcp-test`，请求体与工具参数一致，另加 `"server":"indicator-search"`。未扩展公共代理的 POST 权限。

AIHub 实验可在 Setup 同时选择 Combined Search 与 indicator search。前者对应 `search_news`，后者对应 `indicator_search`，环境原有 `search_indicators` 技术工具保留。每题至少完成一次宏观检索，`ok` 或经核验的 `no_results` 都属于完成；未调用或审核故障不能静默跳过。当前 Codex CLI 预测实验尚未接入宏观工具，配置接口会明确拒绝这种组合。

启用此 MCP 的新运行在开始时冻结策略正文、附加 Prompt 和指标存档集合，记录清单与内容哈希。每题从该集合查询，不联网补历史、不读取运行期间新增的指标版本。`data_cutoff` 由宿主按本题预测时段开始前 30 分钟固定，模型不能放宽或替换。返还数值继续经过确定性检查与独立审核 agent；逐次请求、响应和 agent 凭证保存在题目的 `model/macro-indicators/`，重放审核不再次调用模型。缺少历史版本时明确返回无合格存档，不使用当前修订数据回填，也不把缺失因子当作零值。

### 正在运行任务时更新工作台入口

`python3 -m newsdesk.indicator_gateway` 提供 `http://localhost:18768/` 的本机工作台入口。指标目录和指标测试使用新模块，其余页面、API 和实验记录转发给原来的 `127.0.0.1:8765` 服务，数据和任务不迁移、不重复启动。网关只绑定本机，验证 Host 和请求 Origin，保持原页面的安全策略。旧服务目录尚未加载指标 MCP 时，页面从同源 `mcp-extensions.json` 补充卡片，点击后进入带指标查询能力的工作台并自动打开详情；原服务正常加载新版目录后，直接使用原接口。

`newsdesk.service` 已加入该网关的后续进程监管。当前旧的主管进程保持运行，新网关独立启动；以后完整启动主管进程时，监管子进程先等待已有网关释放锁，再接续监听，不会重复占用端口。独立 MCP 的 stdio 配置不受工作台地址变化影响。

## 审计位置

默认 `newsdesk/data/indicator-search/`：

- `snapshots/<指标ID>/<SHA256>.json`：不可覆盖版本，包括原始响应、规范化数据与抓取完成时间。
- `requests/<请求ID>/request.json`、`retrieval.json`：输入、存档选择、代码检查和候选。
- `requests/<请求ID>/agent/batch-*/`：真实模型输入与输出，不公开到调用方。
- `agent/agent-receipt.json`：哈希绑定的逐条审核结果或失败状态。
- `response.json`、`receipt.json`：最终返回与请求、版本、agent 输入的哈希绑定。

查询无合格存档时不会调用模型，并明确标记 `not_needed_no_candidates`；不能把这类请求算作 agent 审核成功。
