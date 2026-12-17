# Macro Factors Search

服务 ID：`macro-factors-search`。实体目录：`mcp/macro_factors_search/`，不保留旧目录替身。

当前目录与前端一致，列出 103 个独立因子：WTI 12 个、SC 27 个、Brent 19 个、金融与宏观 45 个。因子实体存储于 `data_lake/macro_factors/<factor_id>/`；具体合约月份是因子内的维度，不再把整个 SC 或一组 OHLCV 当作一个目录条目。目录的 `coverage`、`gap_detail` 与实际返回决定可用程度。

2026-12-15 新增两个 EIA 官网现货因子，均为日频、USD/barrel：

| Factor ID | 可请求英文名 | 口径 |
| --- | --- | --- |
| `eia_wti_fob` | EIA WTI Cushing Spot Price FOB | 库欣 WTI FOB 现货；不替代期货开盘价或结算价 |
| `eia_brent_fob` | EIA Europe Brent Spot Price FOB | 欧洲 Brent FOB 现货；不替代 ICE 期货结算价 |

官网本次版本发布日期为 2026-12-09，已公布日价截至 2026-12-08，下次更新标注为 2026-12-16。导入保留全部原始 HTML、逐日单元格位置、官方空白说明与内容哈希。当前版本的 `published_at` 按本次页面发布日期在美国东部时区补 23:59:59，再转 UTC+8；不把每条观察日期当作历史首发日期。推定标记和历史首发未核验状态保留，12月9日至今尚未公布的值不填充。

更新命令：`python3 -m front_end.eia_spot_prices --download --input tmp/eia_fob_backfill --start 2026-01-01 --end 2026-12-15`，之后运行 `python3 ops/refresh_data_catalogs.py` 同步目录及 MCP manifest 的因子数量。

完整可请求列表：[FACTOR_LIST.md](FACTOR_LIST.md)；机器目录：[available_factors.json](factors/available_factors.json)。运行中的 MCP 每次列出或解析因子都会同步前端的最新独立因子索引，新增存档因子及来源绑定更新可在同一进程生效。列表保留单位、频率、来源字段、覆盖区间、有效/缺失计数及缺口；登记因子不表示已经采到数值。

冻结实验、离线或显式截止时间查询只返回因子身份与字段说明，隐藏当前完整性、最新区间及数量元数据；实际可用性继续由截止时间和审核后的观察值决定。

`python3 ops/refresh_data_catalogs.py` 会同时刷新前端与 MCP 的目录快照，单独导出 MCP 清单可运行 `python3 ops/export_macro_factor_catalog.py`。模型以实时 `list_macro_factors` 为准；数值字段由各因子的 `observation_value_field` 声明。

- `factors/individual.py`：独立因子与字段适配器。G8 拆成汇率和沪伦价差，多空持仓、SOFR/IORB、金银/金油/金铜比等分项分别查询。
- `front_end/factor_store.py`：独立因子的来源绑定、规范化投影、目录及完整性校验。
- `factors/financial.py`：既有金融来源读取函数；独立查询限定单个分项。
- `factors/petroleum.py`：库存、贸易流量、利用率与仓单函数。
- `factors/contracts.py`：各具体月份合约及固定月份组合的独立函数，不替换为主连或其他月份。
- `factors/oil_supplements.py`：Excel 任务 01/02/04/05/06/07/10 的历史组合入口，继续兼容既有调用；默认目录已改列独立字段。
- `factors/catalog.json`：历史源序列的英文身份、来源口径、单位、需求标签及对应函数。旧具体月份 ID 仍可解析，默认发现目录只列独立因子。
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

时间门先检查区间，再召回 `published_at` 不晚于（包含相等）截止的记录，最后由独立 `gpt-6.1-sol` Agent 逐条审核。未经审核的数据不会返回；来源不可用、没有截止前版本、区间无数据及审核失败会明确区分。未来事件日程只允许返回截止前已知的日程，不返回未来经济实现值。缺失值不填零，也不以代理或另一个合约补齐。

返回保留各因子自己的数据结构、组成项、单位、地区／合约维度及来源时间证据。原始首发版本未核实时保持未核实状态。请求审计位于 `ops/runtime/macro-factors-search/`，金融来源与数值均以内容哈希核对，实验冻结两类来源及哈希。

正式发布时间存于 `data_lake/macro_factors/<factor_id>/captures/` 的每条记录及 `_metadata/publication_times/` 的版本化登记和自包含证据中，运行不依赖 tmp。MCP 的石油与金融路径均读取该登记；返回行顶层、`observation` 和 `evidence` 的 `published_at` 使用 UTC+8。`publication_source_clock` 保留原时区、原日期与时点，`published_at_estimated`、`published_at_is_imputed` 和 `publication_time_kind` 标记推定或补值，`publication_metadata_ref` 可追溯正式证据。

旧的具名合约入口（如 `BRN202612.ICE_official_settlements`）与月度行情入口缺少发布时间时，也按同一来源、合约、观测日和数值读取独立因子的时间登记。已有显式时点不重写。多字段行情行仅在所有非空字段都有对应标注时继承时间，使用其中最晚的时点，并在 `publication_metadata_ref.field_bindings` 保留各字段的证据绑定。不会以其他月份、不同数值、抓取时间或观测日期替代缺失的发布时间；原始归档和旧实验快照不改写。

只有日期的记录先按原时区补当天 23:59:59，再转 UTC+8。数值缺失保持 null，`published_at` 标为 `2099-12-31T23:59:59+08:00`、`published_at_is_sentinel=true`。唯一可用性边界是 `published_at <= data_cutoff`；未知发布时间和2099占位在分页和模型审核前被排除。

所有抓取时间字段从返回值、候选数据、模型审核输入和新审计记录中删除。金融路径直接读取经来源哈希验证的数据，不再按抓取时间选择快照；石油多版本按发布时间选择，发布时间相同而数值冲突时排除并报 `conflicting_publication_versions`。来源版本改变后，只在因子、日期、维度、来源和数值一致时沿用时间标记，并标为推定；数值变化时不继承。历史资料可以按其已知发布时间进入审核，首发版本未认证的标记继续保留。

2026-12-08 原油补充入口：

| 英文 ID | 可访问字段及边界 |
| --- | --- |
| `oil_sc_monthly_market` | 日期、具体合约、交割月、开高低收、官方结算、成交量、持仓量、最后交易日、逐日成交量排名、字段单位、合约信息查询时间。零成交保留 0，无成交开盘保留 null。账户类型、减仓期限、实际交易月未取得时为 null。|
| `oil_brent_monthly_market` | 具体 ICE 合约、交割月、结算、单位、到期状态；四个目标月附官方日历依据和最后交易日。开盘、成交量、精确公布时刻仍缺。|
| `oil_wti_monthly_market` | 2026全年回补按下文的五个独立价格因子访问。保留CLX26/CLZ26原有Yahoo归档、二手报道与到期日参考；Close不作结算，逐行区分供应商与交易所原始数据。|
| `oil_wti_selection_panel` | 8/31、9/30各36个归档月份的成交量。`all_months_complete=false`；缺少CLV26等挂牌月，`volume_rank_all_months=null`，`observed_subset_rank`仅为已取得子集排名。|
| `oil_brent_selection_panel` | 尚未取得全月份日成交量面板。|
| `oil_middle_east_actual_loadings` / `oil_global_onshore_commercial_stocks` | 尚未取得同口径授权日表／周表，不以月度、地区或航运代理代替。|

补充行的字段完整保存在 `observation`，来源哈希和发布时间在 `evidence`。同一日可返回多个合约，用 `dimensions.contract` 识别并分页；成交量排名不代表账户实际选月。历史观察值是否能进入查询以其 `published_at` 和原题冻结截止为准。

入库命令为 `python3 -m front_end.news_supplyment.backfill_oil_gaps`，仅合并本地已核验资料并抓取公开证据，不改原 Excel、实验快照、原 collector 清单或其他新闻索引。


独立因子示例：`sc_open`、`sc_settlement`、`sc_volume`、`sc_open_interest`、`sc_warehouse`、`sc_refinery_major`、`g8_fx`、`g8_premium`、`gold_ratios_silver`。SC 账户类别、实际选月和账户减仓截止日等缺口也保留独立定义，不以公开行情推断账户事实。

模型调用仍先通过历史可用时间与独立审核。拆分不复制其他字段的数值作为当前因子，也不把候选数据并入官方结算。旧实验的原始捕获和冻结文件继续按原路径读取。

2026-12-15 CL价格回补：现有145个具名合约（CLG26至CLG38范围内的已登记月份）保留在原有五个因子中，不为每个合约新建因子。查询以下ID，按返回的 `observation.dimensions.contract`、`delivery_month` 选择实际月份，并使用 `offset` 分页：

| 因子ID | 数值字段 | 去重后的具名合约×日期有值数 |
|---|---|---:|
| `wti_open` | `observation.value`：开盘价 | 4,510 |
| `wti_high` | `observation.value`：最高价 | 6,030 |
| `wti_low` | `observation.value`：最低价 | 5,803 |
| `wti_close` | `observation.value`：收盘价 | 24,215 |
| `wti_settlement` | `observation.value`：结算价 | 24,238 |

范围为2026-01-01至12-15，实际最新日线为12-11；不同来源版本不重复计数。NeoData单日真实月合约面板最多返回100项，远月OHLC存在空值；CLX26/CLZ26独立查询为空，仅在明确标注为实际主力的日期归属未复权日线。主连 `CL.NYM` 仍是独立维度。CME新增12-11官方日报67条结算；B/A买卖报价未冒充成交高低，日报没有收盘列。供应商结算不标为交易所原件。

日线发布时间沿用v7推定规则；CME FINAL按下一工作日源日期处理，历史首发版本仍未认证。现有Python长连接如已加载旧读库模块，须重新连接；磁盘stdio入口和18768工作台网关使用新版本。逐合约逐字段缺失日期及原因见 [回补报告](../../outputs/cl_contract_prices_20261215/回补报告.md) 与 [CSV](../../outputs/cl_contract_prices_20261215/逐合约逐字段缺口.csv)。

## WTI 分月查询

先从 `list_macro_factors.cl_calendar` 获取 [145 个 CL 合约的挂牌区间](factors/cl_calendar.csv)。例如，查询 2026 年 10 月的 CLZ26 结算价，用 `factor_name=wti_settlement` 和 `contract=CLZ26`。以交易日核对挂牌期，以发布时间判断当时能否使用。完整说明见 [CL 请求规则](docs/API.md#cl)。

### 2026-12-16 结算价增量

仅更新 `wti_settlement`。12 月 11 日与 14 日已取得 CME 425 FUT Final 各 134 个具名合约。12 月 11 日的 121 个已有值均与 CME 一致，另补 13 条。CLX26 和 CLZ26 另补 7 条 NeoData 与具体月份报道交叉核验的记录，保留非交易所原件标记。9 月 18 日和 10 月 15 日来自下一交易日的 `prev_settle`，按下一交易日纽约日末推定发布时间。CME Final 本批以次一工作日芝加哥日末保守推定，未核实历史首发时刻。

剔除挂牌前 8 条供应商记录后，截至 12 月 14 日，145 个具名合约在 239 个参考交易日共有 30,627 个应查合约日，其中 24,384 个有值，6,243 个无值。12 月 15 日的初报和 11 月 24 日由次日变动反推的价格单列，不用于历史决策。详见 [回补明细](../../outputs/cl_gap_20261216/CL本次入库结算明细.csv) 和 [剩余缺口](../../outputs/cl_gap_20261216/CL回补后剩余缺口.csv)。
