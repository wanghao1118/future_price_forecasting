# Future Signal

Future Signal 是共享新闻与策略研究工作台，统一提供新闻档案、模型、MCP 检索、BMK 和评估环境。新闻和检索供不同研究任务使用；行情与交易环境按各品种真实数据和适用规则运行，不把不支持的市场套用为其他品种。

## 数据

统一新闻库位于 `newsdesk/data/news.sqlite3`，仅保存在本地，不随源码推送。实验记录、抓取过程文件、运行日志、评估快照和临时备份同样不提交；`newsdesk/data/`、`golddesk/data/`、`outputs/`、`analysis/` 和 `search-strategy/` 已由 Git 忽略。克隆仓库后需自行采集新闻或使用另行提供的本地数据库，无需执行 `git lfs pull`。首次启动且没有数据库时，服务会创建带明确演示标记的示例记录。

新闻按十类研究因子归档，包含供应、需求、库存、炼厂、地缘政治、运输贸易、宏观金融、能源政策、期货资金与天气灾害。每条记录保存来源、首发时间、原文范围、UTC 时间、研究相关性、分类依据和信息溯源字段。关键词命中不会直接写入正式新闻库，候选需要经过逐条审核、证据校验、去重和时间核验。

分类和字段规则见 [`docs/news-taxonomy.md`](docs/news-taxonomy.md)，来源接入状态见 [`docs/source-registry.md`](docs/source-registry.md)。

2026-11-25 起，原黄金新闻库已按来源与原文标识合并进统一库；跨库同文保留关联标签、原始内容与审核证据，旧 ID 通过别名继续解析。迁移程序为 `python3 -m newsdesk.merge_news_archives --database <统一库> --legacy-database <旧库> --backup-dir <新备份目录>`，先备份两个 SQLite 库，再以事务合并并校验。旧黄金数据库作为历史来源保留，`golddesk/static` 前端已撤下并归档。原黄金启动入口仅作跳转兼容，统一入口为 <http://127.0.0.1:8765/>。

页面、MCP 与新实验使用同一新闻源。新实验的新闻检索默认面向全库，`news_scope=shared_archive`；品种标签是可选筛选，截止时间与来源修订核验继续强制执行。历史实验保留其冻结新闻、输入、哈希与原检索规则，不自动改写或重跑。当前新闻覆盖仍取决于实际已采集数据，不表示所有领域均已有资料。

## 启动

项目使用 Python 3.9 或更高版本。基础工作台使用标准库；读取纽约联储 ACM 官方 XLS 日表需额外安装 `python3 -m pip install -r newsdesk/requirements-indicators.txt`。在仓库根目录运行：

```bash
python3 newsdesk/server.py --port 8765
```

浏览器打开 `http://127.0.0.1:8765/`。服务提供原油合约页面、新闻列表、新闻详情、来源覆盖和只读数据接口。

工作台统一以 UTC+8（北京时间）显示和输入可核实的时间戳。新闻数据库的时间字段、新写入记录以及 JSON/CSV 下载输出统一使用 `+08:00`，换算保持绝对时刻不变。交易日标签与只有日期的记录保持原日期，缺少时区的时间不推算。数据库迁移入口为 `python3 -m newsdesk.migrate_utc8 --database <数据库路径> --output <新的备份目录>`，迁移前备份，逐字段验证绝对时刻并保存审计报告。

历史冻结实验文件继续保留以核对原有来源哈希；下载时转换时间表示，`_export.payload_sha256` 校验转换后的内容（不含 `_export`），其余原有哈希继续指向原始来源文件。

Trading Return 的 BMK 基础题目固定为“今日行情”“截止时间：{}”“补充信息：{}”“要求输出：{}”四行，答案单独为“次日行情”。三个占位符由 Env Server 在运行时按所选 Env v1/v2/v3/v4/v5 注入已有检索边界对应的 UTC+8 截止时间、补充信息和输出契约，次日真实行情不进入模型输入。回测和实盘题目均可在 BMK 页面下载。

Trading Return → BMK 的 Backtesting v1 仅保留原冻结题库的 WTI，新增 Backtesting v3 原样提取其中的 Brent；Backtesting v2 的 SC 子集不变。原 v3、v4 已顺延为 v4、v5，Setup 的 BMK 选择及历史运行标签同步更新，原始模型输入、输出及账本保留。另含 `backtestingv4`（SC 主连，2026-10-24 至 2026-11-24）及 `backtestingv5`（AU 主连，2026-08-01 至 2026-09-30）。两个题库均要求输入日与目标日落在指定日期区间内，使用全部可核验相邻完整日线，跨月保留相邻日对，已核实休市日可跳过，其他行情缺口不补造。题库独立冻结并保存来源、哈希与覆盖检查；缺少完整日线时页面提示具体日期。可下载题目，并在 Setup 中选择对应独立数据集。创建题库本身不启动模型评估。

Env Server 的每个环境包含两个基础宿主受控 Agent：题目生成 Agent 负责组装上述四行题目，评估 Agent 在模型输出锁定后读取目标日真值并执行确定性评分。Env v1 的题目独立生成，不注入上一题得分。Env v2 使用“上一题结算 → 账户快照 → 下一题生成”的串行流程：首题使用初始资金，后续题将已结算的资金、净收益、费用和日终空仓状态注入补充信息；前题失败或未结算时阻止后续生成。同一实验、被测模型、检索环境和市场的连续实盘续接已结算账户，不同账户互相隔离。旧结果保留，恢复时从此前已结算决策重建账户。多模型投票策略的前置预测仍使用 Env v1，协调后的交易账户单独结算。两个 Agent 的组装与数值计算无需额外大模型调用。环境详情展示分工、依赖顺序和说明用题目示例；Env 手动测试界面及对应接口已移除。

Env v3 沿用 v2 的工具权限、时间核验和串行账户交接，按用户提供的《黄金与原油期货交易台规则 v0.2》结算。模型仅提交 `direction`（`long`、`short`、`flat`）及公开分析；历史四字段输出只读兼容，v2 输出契约不变。AU、SC、WTI、Brent 各自独立；新实验均以 5,000,000 起步，AU / SC 以人民币记账，WTI / Brent 以美元记账；历史人民币账本保留；同一信号分别回放固定一手、标准风险仓位及基准/压力滑点。实际手数与退出由环境计算。缺少必要费率、保证金、汇率或真实开盘价时保持待结算；现有主连数据和未核验的规则偏离不进入正式排名。接口与数据边界见 [`docs/env-v3.md`](docs/env-v3.md)。 Env v2 / v3 / v4 / v5 均含记忆泄漏检查 Agent，在输出锁定后使用 `gpt-6.1-sol` 核对公开分析与实际提供的新闻，按对决策的影响逐项打 1–5 分。Env v4 要求具体数据有据可查；Env v5 进一步要求非指标信息只能来自实际新闻（或可由新闻推断）或五年内未变化的常识，无法确认时明确为未知。每题保存 `memory-leakage.json` 及独立检查状态；Setup 完整记录显示检查结果。检查不读取未来真值、不回传作答模型或改变交易得分，失败不等于未发现。Env v5 细则见 [`docs/env-v5.md`](docs/env-v5.md)。历史 Env v2 审核可用 `python3 -m newsdesk.memory_leakage_backfill --plan-only` 冻结审核清单，再用 `--batch <批次目录> --workers 8` 续跑；审核只追加独立记录，不重新推理、修改交易或重算收益。原输入/对话/最终输出缺失时保存 `not_available` 及原因。 Trading Return → BMK 的 Backtesting v2 为从冻结 v1 原样提取的 SC 专用子集，实验选择 `backtesting-v2` 时绑定独立 SC 数据集及经过时间核验的宿主结算参数。

需要在当前用户会话中自动重启 Future Signal 服务时运行：

```bash
python3 -m newsdesk.service
```

AIHub 密钥只从进程环境变量或项目目录之外的 `~/.config/futures-newsdesk/aihub.env` 读取，不写入源码、新闻库或日志。

Trading Return → MCP Server 新增 **Neodata + Local News**（`neodata-local-search`）。输入仍为关键词、截止时间和完整题目，分别召回统一新闻库与 Neodata 金融新闻；代码要求首发及源站修订时间严格早于截止时间，再由 AIHub `gpt-6.1-sol` Gate Agent 排除直接包含目标答案的新闻。Setup 可选择此 MCP，实验的 AIHub / Codex 工具调用均使用联合检索。接口、独立 stdio MCP、私有凭据和审核记录见 [`docs/joint-news-mcp.md`](docs/joint-news-mcp.md)。

## 新闻采集

增量采集并审核公开来源：

```bash
python3 -m newsdesk.ingest run
```

分步运行：

```bash
python3 -m newsdesk.ingest crawl --limit-per-source 100
python3 -m newsdesk.ingest review --candidates newsdesk/data/ingestion/<运行目录>/candidates.jsonl
```

2026 年历史公开内容回溯：

```bash
python3 -m newsdesk.history_backfill \
  --start-date 2026-01-01 \
  --end-date 2026-10-30 \
  --output newsdesk/data/history-2026 \
  --database newsdesk/data/news.sqlite3
```

原始响应、候选、审核过程和报告默认保存在本地 `newsdesk/data/`，不会随项目提交。运行过程中产生的文件可以在保留新闻库的前提下清理。

## 行情和指标

合约页按“市场 → 品种”组织，市场为 CME / COMEX、ICE、上海，每个市场下显示“原油”“黄金”。CME / COMEX 对应 WTI 与 GC；ICE 对应 Brent 与同一 GC 的入口；上海对应 SC 与 AU。页面用品种名称“WTI 原油”“Brent 原油”“SC 原油”“沪金”“COMEX 黄金”，底层仅使用主连数据。GC 在两个导航入口使用同一份数据，并保持真实交易所 COMEX 的标识。

WTI、Brent、GC 使用 Financial Times / LSEG 的真实近月连续期货日线，SC、AU 使用新浪国内主力连续日线。GC 的供应商代码为 `GC.1:CMX`。`newsdesk/main_market.py` 提供唯一市场目录及主连接口，前端从 `/api/market/contracts` 读取，不再提供月份合约和小时线入口。日线保留未复权换月跳空、来源、缓存状态与完整性标志，周线和月线从真实日线聚合。供应商缺失的日期、持仓和同月期权明细留空。既有月份缓存和历史冻结实验保留，当前行情页不改写历史实验。

主要接口：

```text
GET /api/market/contracts
GET /api/market/<contract_id>?period=1d
GET /api/market/<contract_id>?period=1h
GET /api/market/<contract_id>/indicators
GET /api/news
GET /api/config
```

技术指标包括均线、EMA、多周期收益、RSI、Williams %R、ADX、CCI、ATR、布林带、年化波动率、区间位置和持仓量变化。缺少真实观测时保留空值，不补造数据。

## 指标

侧栏“指标”提供美元指数、美国 10 年 TIPS 实际收益率和美国 10 年名义收益率，均可切换日、周、月走势并手动刷新。美元指数使用 NeoData `DINIW.FX` 的真实 OHLC 数据；收益率使用分别核验过名称和期限的日频观测，按 `%` 显示、变化按 `bp` 显示，零值及负收益率保留，不生成开高低收。默认抓取 2026 年以来的数据，收益率按季度分段查询以避免单次 100 条上限截断，不补齐缺失日期。缓存有效期为 15 分钟；服务端从既有私有 NeoData 配置读取凭据，浏览器不接触 token。

接口为 `GET /api/indicators` 和 `GET /api/indicators/<dxy|us10y_real|us10y>?refresh=1`。原始响应、标准化日线及哈希分别保存在 `newsdesk/data/indicators/<指标ID>.json`；各指标的缓存、锁及失败状态相互独立。来源失败时仅保留带抓取日期和失败提示的真实缓存。来源没有声明报价时区，日线日期及仅到日的发布日期不是精确发布时间，不把这些字段直接当作历史回测的可用时间。本次展示接入不改写冻结实验或自动扩大模型工具权限。

`G8 人民币`（`GET /api/indicators/g8`）按《沪金 AU 日频方向策略 v0.1》计算：首选 `(USDCNY / 前收 − 1) × 100`，达到 +0.15% / −0.15% 时分别记 +1 / −1，否则记 0。替代口径为 `上金所 Au99.99 − 伦敦现货金 × USDCNY / 31.1035`，单位元/克；溢价扩大 / 收窄至少 1 元/克时分别记 +1 / −1。仅在该日首选变化缺失时才使用替代分数，权重为 1，均缺失时保留空值。`newsdesk/g8_indicator.py` 负责采集、校验、对齐和计算；页面可以切换汇率和溢价走势，并查看三项输入及来源日期。

G8 的汇率采用在岸 `USDCNY.FX`；沪金采用上金所 `Au99.99.SGE`（[报价单位为元/克](https://www.sge.com.cn/cpfw/Au9999)）；伦敦金采用 `伦敦市场:现货收盘价:黄金:日(美元/金衡盎司)`，按季度查询以避开 100 条上限。三项按共同观测日期连接，不跨日期填值；仅当前后两日具有相同来源前序观测日期、且前收一致时计算溢价变化。日收盘并非同步报价。组件失败会明确标为缺失，汇率仍可独立展示；整体刷新失败则使用标注过期的真实缓存。日频参考分排除当日更新中的记录，精确发布时间及 20:30 前可用性未核验，`time_gate_eligible=false`，未接入冻结回测或模型预测。

日频 P1 另外提供 G3 美国 10 年 ACM 期限溢价 / 30 年国债收益率、G4 美国 10 年盈亏平衡通胀率、G5 GPR、G6 全球 OFR FSI / VIX、B1 SPDR 黄金 ETF 持仓（吨），共七条新序列；不包含 M 多因子模型。接口 ID 依次为 `acm_tp10`、`us30y`、`breakeven10y`、`gpr`、`ofr_fsi`、`vix`、`spdr`。G4 的原油替代数据继续复用合约分区的 Brent / WTI 日线。

`newsdesk/acm_source.py` 直接下载[纽约联储官方 XLS](https://www.newyorkfed.org/medialibrary/media/research/data_indicators/ACMTermPremium.xls)，严格读取 `ACM Daily` 的 `ACMTP10`，不使用月表或名义收益率列。原始文件以 base64 连同文件哈希保存在该指标缓存的原始响应中；日频值为 %，变化为 bp。其余六条序列由 `newsdesk/daily_factors.py` 按精确指标名、单位和类型读取 NeoData，按季度查询并拒绝触及 100 条上限的响应。收益率按 3 / 2 bp 阈值、OFR 按 0.2 点、VIX 按 15% 计参考分；GPR 额外取 2025-10 起的数据，以含当日的 60 条观测计算均值和样本标准差；SPDR 比较 5 个观测间隔的持仓变化，阈值 1%。暖身数据不展示为 2026 年正式观测。

来源发布日期与观测日分别保存。未来发布日期不进入结果；来源若把发布日期标在观测日之前，保留其数值和原标注，但清空可用的发布日期，不推算实际日期。GPR 日值按周更新，OFR 有发布滞后，ACM 历史估计可能修订；这些来源目前仅提供当前下载快照，`time_gate_eligible=false`，未接入历史回测。页面展示规则、独立的首选 / 替代参考分、源日期及必要的滚动统计，不将同一因子的两项分数相加。所有新指标沿用独立缓存、哈希和失败时的过期缓存提示。

月频和季频指标由 `newsdesk/slow_factors.py` 采集、校验和计算，在侧栏按原始频率分组。接口继续使用 `GET /api/indicators/<ID>?refresh=1`，图表可查看 12 / 24 / 60 期或全部历史；R3、R4 可切换各项计算输入，输入保持自身月频或季频，不插值成日线。2026-11-26 实际接入情况如下（起止期为供应商返回的有效历史）：

| 编号 | 指标 / 接口 ID | 频率 | 已有历史 | 来源与计算口径 |
| --- | --- | --- | --- | --- |
| B5 | 中国央行黄金储备 `cn_gold_reserves` | 月 | 2020-01 至 2026-10，82 期 | NeoData / 中国人民银行实物盎司，换算为万盎司；月增记 +1、月减记 −1、不变记 0 |
| B8 | 美国经济政策不确定性 `us_epu` | 月 | 2020-01 至 2026-10，82 期 | NeoData / 美国 EPU 新闻指数；含本月的连续 12 月均值和样本标准差，高于均值加一倍标准差记 +1，低于均值记 −1 |
| R6 | 70 城新建商品住宅价格同比 `cn_house_yoy` | 月 | 2023-11 至 2026-09，35 期 | NeoData / 国家统计局同比增速 % 序列；不是基期为 100 的价格指数；负值记 +1，正值且较上月上升记 −1 |
| R1 | 美元外储占比 `usd_reserve_share` | 季 | 2020Q1 至 2026Q2，26 期 | IMF COFER 当前新版全球美元份额；下降记 +1、上升记 −1 |
| R2 | 全球央行黄金储备占比 `gold_reserve_share` | 季 | 2023Q4 至 2026Q3，12 期 | NeoData / WGC 全球官方黄金美元估值占总储备比重；上升记 +1、下降记 −1，不以各国比重平均代替全球合计 |
| R3 | 马歇尔 K 值 `marshall_k` | 季 | 2020Q1 至 2026Q3，27 期 | 美国 M2 同比增速减名义 GDP 同比增速；K 正且上升记 +1，负且下降记 −1 |
| R4 | 全球黄金实物供需比 `gold_physical_ratio` | 季 | 2023Q4 至 2026Q3，12 期 | 全球（央行及其他机构净需求 + ETF 净需求 + 金条金币需求）/ 矿产金供应；与不含当季的前 8 个连续季度均值比较，高 / 低分别记 +1 / −1 |

R1 由 `newsdesk/imf_cofer.py` 直接读取 [IMF COFER](https://data.imf.org/en/datasets/IMF.STA:COFER) SDMX 3.0 CSV，固定全球、美元、季度、百分比和尺度，保存原始 CSV 与 SHA-256。采用 2025Q3 起回溯修订的新口径，已无旧版未分配部分，不能与旧版“已分配外储份额”混接。其余来源按精确名称、单位及类型查询 NeoData，按两年分段避免 100 条上限；2018 年起取暖身数据，页面从 2020 年起展示实际有效记录。供应商较短或较滞后的历史保持原样，不填补缺失月份或季度。

R3 文档没有指定增速基期，本实现统一采用同季度同比：季度 M2 为三个月季调水平的算术平均，名义 GDP 为现价季调年率水平；两者分别与上年同季度比较，再相减，单位为百分点。原始 M2 与 GDP 也可独立查看。R4 四项均为全球当季吨数，ETF 净流出及央行净出售保留负数；分母为零、缺少任一输入、滚动窗口不连续时，对应计算或参考分留空。组合来源部分失败时保留已有输入视图，并明确列出缺失项。

月频参考分有效期为来源发布日期后 45 天，季频为 120 天；未提供发布日期时不推算截止日期。来源的 8 / 14 位日期标注与统计期分别保存，14 位时间的时区未经核验。当前下载包含历史修订值，精确公开时间和历史版本尚未核验，所有新增指标保持 `time_gate_eligible=false`，仅用于展示和研究参考分，不直接进入冻结回测。

剩余 8 组因子和美国事件日历已通过同一指标 API 接入；B3 的首选与替代各有一个入口，侧栏共 28 项，按用户要求不再显示日频 / 月频 / 季频分组标题。M 多因子模型继续不接入。`newsdesk/remaining_factors.py` 负责采集和计算，`newsdesk/policy_calendar.py` 负责正式政策文件、日程核验和 AU 持仓时段核对。

| 因子 | 接口 ID | 原始来源与计算 |
| --- | --- | --- |
| G7 美元流动性 | `sofr_iorb` | NeoData 精确 SOFR、IORB 日序列；同日利差 × 100 为 bp，保留两项利率输入。IORB 周末值不填入缺少 SOFR 的日期；与前一 SOFR 观测比较 |
| G9 黄金波动率 | `gvz` | [Cboe 官方 GVZ CSV](https://cdn.cboe.com/api/global/us_indices/daily_prices/GVZ_History.csv)；日上涨至少 10% 只令门槛加 1，不计方向分 |
| B2 投机持仓 | `cftc_gold_net` | [CFTC 官方 Legacy Futures Only](https://publicreporting.cftc.gov/) 黄金代码 088691，非商业多头减空头；与 NeoData 净持仓一致才匹配供应商发布日期。保留多头、空头输入，不混入期权或 Managed Money |
| B3 交易所库存 | `comex_gold_stock`、`shfe_au_warrant` | NeoData / COMEX 总库存和 SHFE 黄金总仓单，分别从金衡盎司、千克换算为吨；计算 20 个观测间隔变化，不相加，不把注册仓单当总库存；后者仅为替代 |
| B4 期现升水 | `comex_basis` | FT/LSEG `GC.1:CMX` 第一近月未复权期货收盘减同日伦敦现货收盘；含当日的 60 条共同观测均值和样本标准差，正负两倍标准差判分。不是同步 EFP 成交报价 |
| B6 美联储周期 | `fed_cycle` | [Federal Reserve 正式声明和 SEP](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)，从正式目标区间变动判断周期，维持时延续最近明确调整；展示同一预测年度点阵图中位数及上次预测，方向冲突保留缺失，不使用反对票推断正式决定 |
| B7 美联储总资产 | `fed_total_assets` | NeoData / 所有联储银行资产总计周值，百万美元转十亿美元，相邻周扩表 +1 / 缩表 −1；缺周不桥接 |
| R5 避险比价 | `gold_ratios` | 用户选定过去 5 个自然年，均值不含当日。FT/LSEG 黄金、白银、WTI、铜第一近月期货同一来源历史，按年请求 2020 年起数据，不与近 3 年现货拼接。铜由美元/磅转美元/吨；三项均高于各自均值 +1、均低于 −1，等于均值不当作低于 |

R5 的金油比和金铜比分别是桶/金衡盎司、吨/金衡盎司的价格数值比，页面统一标作“倍”并说明底层单位；保留实际缺日和换月跳空，零或负的原油分母不计算比值。FT 日表有些日期未提供完整 OHLC，指标只独立校验真实收盘字段，不因此丢弃有效收盘，也不补造 OHLC。三项比值分别使用自己的过去 5 年实际观测窗口；同日三项或任一长期窗口缺失时总参考分缺失。

事件日历使用 `GET /api/indicators/economic_calendar`，可附 `trading_date=YYYY-MM-DD` 核对 AU 当个交易日的首个时段开盘至日盘结束，截止为入场前 30 分钟；区间内有任一 CPI / 非农 / FOMC，门槛增量为 1，不按事件条数累加。前端可切换即将公布、历史日程和事件类别。未来公布值一律不进入公开日历。

2026 年日历包含 12 次 CPI、12 次非农和 8 次 FOMC。NeoData 日程按月查询，避免结果截断，并与 BLS / Fed 官方日期和美东时间核对；自动换算夏令时。BLS 本机直连返回 403，当前使用从官方页面核验的全年快照 `newsdesk/source_calendars/bls-2026.json`，供应商更新继续用于交叉核对；这不是 BLS 直连更新成功。未来会议仅确认日期、尚无可核对时分时列入待核验，不自动加门槛；2027 年仅讨论政策框架的会议不作为利率决定。

本批原始响应和文件哈希同样保存在独立指标缓存。CFTC 周二持仓日期不是周五公开时刻，供应商标注可能更晚；SOFR 观察日也不是次日公开时刻。政策文件保留官方发布时间；B6 下次议息日期明确标为美东日期，不伪装成北京时间精确失效点。历史日程改期版本、精确可用时间和修订序列未全面核验，本批保持 `time_gate_eligible=false`，不扩大模型工具权限或改写冻结实验。

## DevCloud 转发

内网入口为 `http://jassonwang-any2.devcloud.woa.com:8765/oil/`。本机 `8765` 通过 `tencent-jassonwang` SSH 别名反向连接到远端 `127.0.0.1:18765`，远端只读代理由 `futures-newsdesk-forward.service` 提供。

公网入口为 `https://u505155-be48-b1b2c1b1.westd.seetacloud.com:8443/oil/`。公网代理只开放工作台页面和只读 GET／HEAD 请求，不复制 SSH 密钥、AIHub 配置或其他本地凭据。

转发配置位于 [`ops/`](ops/)。转发依赖本机 Future Signal 服务、网络和 SSH 连接保持在线。

## 项目结构

```text
newsdesk/
  server.py                 原油网页与 HTTP API
  main_market.py            市场 / 品种目录与主连行情接口
  continuous_market.py      原油与黄金供应商主连抓取及完整性核验
  market_data.py            行情解析、聚合与历史月份缓存兼容
  market_indicators.py      原油技术指标
  news_sources.py           公开新闻采集
  research_sources.py       公开机构内容采集
  ingest.py                 候选审核、分类、去重和入库
  source_registry.json      原油信源登记
  static/                   原油网页资源
  data/news.sqlite3         本地新闻数据库（不提交）

docs/
  news-taxonomy.md          原油新闻分类与字段规范
  source-registry.md        原油信源接入清单

ops/
  原油网页转发和远端只读代理配置
```
