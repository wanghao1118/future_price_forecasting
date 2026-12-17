# Future Signal

本地期货研究工作台。前端保留 Trading Return、Futures、Macro Factors、Macro News 和 Local News；旧 Gold Desk、独立 Benchmark 与新闻因子挖掘已归档。

```text
futures_price_forecasting/
├── bmk/                  # 现用 BMK 代码、冻结题库及说明
│   └── data/             # Backtesting v1–v6 与 Live Trading 数据
├── env/                  # 每个环境独立保存 Agent、提示词和评分
│   ├── env_v1/ … env_v9/
│   ├── legacy/           # 旧检索／闭卷环境，按版本分目录
│   └── runtime/          # 通用执行基础设施
├── strategy/             # 实验策略编排、检索策略与提交策略库
│   ├── search/           # 原 search-strategy 内容
│   └── submitted/        # 按内容 SHA256 去重的策略文本与实验对应表
├── results/              # 每个实验一个真实目录：实验名称_提交人
│   └── <实验名称>_<提交人>/
│       ├── README.md     # 实验目的、配置、运行进度及结果说明
│       ├── config.json、strategy.md
│       └── runs/<运行编号>/  # 冻结输入、逐题结果、对话及检索审计
├── mcp/                  # 本地、联合、指标与 Macro News 检索及时间核验
│   ├── online_search/、local_search/
│   ├── combined_search_v1/ … combined_search_v4/
│   ├── macro_factors_search/、macro_news_search/
│   │   └── agents/、prompts/、docs/  # 每个 MCP 独立保存
│   └── time_gate_agent/  # 独立时间核验工具
├── data_lake/
│   ├── local_news/       # 统一新闻、来源说明、分类规则与来源清单
│   │   ├── docs/         # 来源登记、新闻分类、采集与扩展说明
│   │   └── catalog/      # 来源清单、权威分级、时区政策与接入评估
│   ├── macro_factors/    # 一个因子一个真实目录
│   │   ├── dxy/、us10y_real/、sc_settlement/、…
│   │   │   └── definition.json、manifest.json、captures/、README.md
│   │   └── _metadata/   # 总索引、需求清单及跨因子的原始来源证据
│   └── macro_news/       # 统一新闻正文与来源档案，不按品种分目录
├── front_end/            # Web 服务、前端、数据适配器与现用测试
├── archived/             # 旧 Gold Desk、旧研究栏目及其独占数据
└── ops/                  # 运维与目录索引工具
    └── runtime/          # 活动实验索引、调度状态、设置与进程锁
```

所有目录均为真实目录，不保留旧路径替身、符号链接或 Python 转接模块。代码直接从 `front_end`、`bmk`、`env`、`strategy` 和各 `mcp` 包导入；数据与运行状态直接使用上方对应目录。

## 启动

Python 3.9+。在仓库根目录运行：

```sh
python3 -m front_end.service
```

打开 <http://127.0.0.1:8765/>。该入口监管 Web、Indicator Search 和新闻英文翻译；只需单独 Web 时运行 `python3 -m front_end.server --port 8765`。原油独立采集器使用 `python3 -m front_end.news_supplyment.collect --watch`，有文件锁防止重复实例。读取 ACM 官方 XLS 日表的附加依赖：`python3 -m pip install -r front_end/requirements-indicators.txt`。

密钥继续只读环境变量或项目外的私密配置，不进入仓库、数据目录索引或日志。运行前检查是否已有 supervisor / collector，避免重复启动。

访问转发入口：[公网](https://u505155-be48-b1b2c1b1.westd.seetacloud.com:8443/oil/) · [内网 DevCloud](http://jassonwang-any2.devcloud.woa.com:8765/oil/)。两条转发仍由原 SSH 隧道和远端代理提供，读取本机服务。

新增只读页面或 API 时，使用 `ops/sync_forward_routes.py` 同步两台代理的读取白名单，再重载对应代理。内网代理由 `tencent-jassonwang` 的 `futures-newsdesk-forward.service` 管理，公网代理由 `yitianyi` 的 Supervisor 程序 `futures-newsdesk-forward` 管理。

## 数据需求与标签

依据桌面 `数据需求清单/` 中 2026-12-03 的 WTI、SC、Brent 三份清单，原文副本及 SHA256 保存在 `data_lake/macro_factors/_metadata/requirements/`。编号采用 `WTI-1`—`WTI-8`、`SC-1`—`SC-9`、`Brent-1`—`Brent-8`。

- Macro Factors 按独立因子列出原油库存、炼厂开工、价格、成交量及金融指标；需求编号作为关联标签保留，合约月份和来源作为因子内的筛选维度。
- Macro News 为统一新闻入口，点击直接显示全部已采集新闻与文档，标题在站内打开本地正文。正文存储于 `data_lake/macro_news/articles/`；原始捕获版本和来源链接保留。
- 金融与黄金的 28 个原有指标继续保留；它们不属于这三份原油清单，不强行附加原油需求编号。
- 标签表示“与哪条需求相关”。`proxy_only`、`monthly_control_only`、`regional_candidate` 等说明继续区分辅助数据、候选与精确口径，不能据标签认定需求已满足。

前端与 API 动态读取当前索引。生成本地可直接查看的目录文件：

```sh
python3 ops/refresh_data_catalogs.py
```

Macro Factors Search 统一提供英文因子名称和时间段检索，逐因子函数及时间门说明见 `mcp/macro_factors_search/README.md`。

输出为 `data_lake/macro_factors/_metadata/catalog.json` 与 `data_lake/macro_news/catalog.json`；其中包含 `requirement_tags`、需求定义及对应关系。不会改写原始采集内容、时间戳或冻结实验哈希。统计期与首次可用时点继续分开，模型检索保留既有时间门。

## 归档与历史

`archived/retired-research/` 保存旧栏目 UI、独占后端、历史测试和 Exp00–Exp06 的 415 个执行目录；原执行路径的替身入口已移除，历史记录直接从归档目录读取。共享的 Benchmark/Evaluation 引擎与现用 Trading Return BMK 继续使用。`/api/research`、`/api/benchmark*` 和旧通用评估创建／列表入口返回 410，现用 Trading Return 接口和逐题记录下载继续有效。

`archived/golddesk/` 保存旧 Gold Desk，`archived/previous/` 保存此前已有归档。服务日志、开发验证和目录迁移记录已清理；`results/` 只保存实验资料及跨实验分析，每个目录附有说明。缺失的原始提交人标为“未知提交人”。

`data_lake/`（数据湖）、`tmp/`、`archived/`、`results/` 和 `ops/runtime/` 不提交 Git，包括其中的说明、索引和归档源码；`datalake/` 拼写也已忽略。本地数据库、抓取文件、BMK 数据和实验策略记录继续保存在本地。克隆源码不会自动取得这些内容，运行依赖的数据、来源目录和需求定义需另行准备。

Macro News 使用与 Local News 相同的列表、信源筛选、分页和正文抽屉。`macro_news_search` 以英文关键词与发布时间区间检索本地新闻全文，并检查时间边界及答案泄漏；数值序列使用 `macro_factors_search`。

## 原油缺口补充的前端入口（2026-12-08）

本地工作台入口为 `http://127.0.0.1:18768/`，由现有独立网关提供最新宏观档案，其余应用状态和回测仍由原 `8765` 主服务管理。旧主服务运行期间，从本地 `8765` 选择 Macro Factors / Macro News 会自动转到网关，并恢复所选栏目。主服务正常升级后可直接提供同一套档案接口；无需为新增数据中断正在运行的回测。

- 原油补充批次包含 7 个数据集，现已按下方独立因子目录拆分，保留缺口项。原始 SC 4,480 条、Brent 30,251 条行情中的各字段可从对应因子独立查询；合约、日期、来源与各时间字段继续保留。
- Macro News 增加「补充任务」筛选：EIA 48 条、仓单 3 条、炼厂 3 条、SC 费用及规则 10 条。详情展示核验状态、16 合约手续费表和 59 日期仓单变动表，保留原文及来源链接。
- 已核验补充记录用 `article_version` 固定到不可变捕获；列表与详情读取同一版本，并校验版本哈希。后续普通采集刷新同一 URL 的当前指针，不会把补充字段移植到另一篇正文或丢掉证据。
- 统一只读接口见 `front_end/macro_data_api.py`。数值查询支持 `contract`、`start_date`、`end_date`、`limit`（1–1000）、`offset`；新闻支持 `task=03|08|09|11|supplements`。详情支持 `id` 和可选 `version`。
- 页面是当前归档预览；缺失值不填 0，不倒推历史可用时间，不修改模型查询与冻结实验的时间门。主服务和独立网关均保持同源访问限制。

本次接入核验记录在 `tmp/frontend_oil_supplements_20261208/`，包含接口计数、进程快照、版本绑定清单与测试日志。公网及内网转发代理未在本次本地更新中重载。


## Macro Factors 独立因子目录（2026-12-08）

当前活动数据目录为 `data_lake/macro_factors/<factor_id>/`，一个因子一个文件夹，前端统一通过 Macro Factors 筛选页选择因子。共 98 项：WTI 8、SC 27、Brent 18、金融与宏观 45。SC 开盘/高低/收盘/结算、成交量、持仓、成交量排名、最后交易日及账户字段已独立；仓单、炼厂和进口等原有序列也分别列出。具体月份仍作为合约筛选，候选价与官方结算保持不同因子。

每个因子目录包含 `definition.json`、`manifest.json` 和 `captures/<hash>.json.gz`；捕获中只有本因子的值、单位、维度、来源和时间证据。前端从这些文件读取，不依赖旧 SC 组合选择器。G8 汇率/沪伦价差及金融多组成项也拆为独立目录；原单一金融指标的图表继续保留。

`python3 ops/organize_macro_factors.py` 根据当前捕获增量更新独立目录；`python3 ops/refresh_data_catalogs.py` 同时更新根目录元数据索引与新闻索引。`/api/macro-factors/catalog` 返回独立目录，`/api/macro-factors/series?indicator=sc_volume` 查询单个因子，支持日期、合约、来源序列和分页。目录检索会检查来源指纹变化并更新本地投影，不联网采集。

旧 `oil/`、`oil_supplements/`、`indicators/` 为原始捕获/来源缓存，继续保留以支持来源哈希和运行中的冻结回测。它们不是前端活动因子目录。历史组合 ID 的 MCP 调用继续兼容，`list_macro_factors` 默认只发现独立因子。拆分与迁移不改变原始可用时间、首发核验状态或模型时间门。


## Macro Factors 单页筛选（2026-12-08 更新）

侧栏 Macro Factors 只有一个入口，无品种子目录或因子子条目。进入后选择 Factor、开始日期和结束日期；查询结果按统计日期从近到远排序，再按每页20/50/100条分页。修改因子或时间范围会回到第一页。合约及其他维度在数据行中展示，来源和时间证据可展开查看。

后端仍按一个因子一个文件夹保存。`/api/macro-factors/series` 固定先按统计日期倒序、同日按可用时间及稳定维度倒序，再应用 offset/limit；与模型时间门和冻结实验相互独立。旧 `?macro=sc_volume` 等链接会预选筛选页的对应 Factor。
