# Macro Factors Search

服务 ID：`macro-factors-search`。实体目录：`mcp/macro_factors_search/`，不保留旧目录替身。

统一检索前端 Macro Factors 中的全部 421 个因子：28 组金融指标，以及 393 个库存、炼厂利用率、仓单、进出口、具体月份结算价、固定合约月差等序列。每个因子均登记独立命名的检索函数。

- `factors/financial.py`：28 个金融因子函数，分别处理日序列、G8 双序列、月季组成项、持仓多空分项、比值和事件日历。
- `factors/petroleum.py`：库存、贸易流量、利用率与仓单函数。
- `factors/contracts.py`：各具体月份合约及固定月份组合的独立函数，不替换为主连或其他月份。
- `factors/catalog.json`：英文身份、来源口径、单位、需求标签及对应函数。
- `agents/time_gate.py` / `prompts/time-gate.md`：本 MCP 独立的区间检查与逐条模型审核。
- `service.py`、`main.py`、`gateway.py`：统一分发、stdio 和本地工作台网关。

```sh
python3 mcp/macro_factors_search/main.py
```

先调用 `list_macro_factors` 获取英文名称和 ID，再调用：

```json
{"factor_name":"US Dollar Index","start_date":"2026-11-01","end_date":"2026-11-30"}
```

```json
{"factor_name":"commercial_crude_ex_spr","start_date":"2026-11-01","end_date":"2026-11-30"}
```

三个必填参数是英文 `factor_name`、`start_date`、`end_date`。可选 `data_cutoff`、`limit`、`offset`。普通查询由宿主使用当前截止时间；实验自动绑定冻结的历史截止时间，模型不能放宽。日期区间包含两端，金融月季因子按期末日期，日历按北京时间的事件日期。

时间门先检查区间，再按截止前可用的真实存档召回，最后由独立 `gpt-6.1-sol` Agent 逐条审核。未经审核的数据不会返回；来源不可用、没有截止前版本、区间无数据及审核失败会明确区分。未来事件日程只允许返回截止前已知的日程，不返回未来经济实现值。缺失值不填零，也不以代理或另一个合约补齐。

返回保留各因子自己的数据结构、组成项、单位、地区／合约维度及来源时间证据。原始首发版本未核实时保持未核实状态。请求审计位于 `results/macro-factors-search/`，金融来源版本位于 `data_lake/macro_factors/macro-factors-search/snapshots/`。实验另行冻结两类来源及哈希，不能读取实时数据填补历史缺口。
