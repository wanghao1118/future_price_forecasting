# Future Signal

本地期货研究工作台。前端保留 Trading Return、futures、Macro Factors、Macro News 和 Local News；旧 Gold Desk、独立 Benchmark 与新闻因子挖掘已归档。

```text
futures_price_forecasting/
├── bmk/                  # 现用 BMK 代码、冻结题库及说明
│   └── data/             # Backtesting v1–v6 与 Live Trading 数据
├── env/                  # 每个环境独立保存 Agent、提示词和评分
│   ├── env_v1/ … env_v7/
│   ├── legacy/           # 旧检索／闭卷环境，按版本分目录
│   └── runtime/          # 通用执行基础设施
├── strategy/             # 实验策略编排、检索策略与提交策略库
│   ├── search/           # 原 search-strategy 内容
│   └── submitted/        # 按内容 SHA256 去重的策略文本与实验对应表
├── results/              # 实验结果、执行记录、分析、输出、日志与审计
│   ├── experiments/      # 89 个现用实验的配置与冻结策略副本
│   ├── evaluations/      # 当前实验执行与逐题结果
│   ├── outputs/          # 原 outputs
│   ├── analysis/         # 原 analysis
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
│   ├── macro_factors/    # 原“指标”及 Macro News 中的数值序列
│   │   ├── indicators/   # 现有金融／黄金指标存档
│   │   ├── oil/          # 原油数值序列、原始凭据、采集状态
│   │   ├── market/       # 期货行情
│   │   ├── continuous-market/
│   │   └── requirements/ # 桌面三份原始 HTML 和 25 条需求定义
│   └── macro_news/       # 事件、发布时间表、公告和来源文档
├── front_end/            # Web 服务、前端、数据适配器与现用测试
├── archived/             # 旧 Gold Desk、旧研究栏目及其独占数据
└── ops/                  # 运维、迁移与目录索引工具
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

依据桌面 `数据需求清单/` 中 2026-12-03 的 WTI、SC、Brent 三份清单，原文副本及 SHA256 保存在 `data_lake/macro_factors/requirements/`。编号采用 `WTI-1`—`WTI-8`、`SC-1`—`SC-9`、`Brent-1`—`Brent-8`。

- Macro Factors 把原油库存、炼厂开工、分月结算价、月差等按需求编号分组，同一需求下可以查看不同来源、具体月份和候选序列。
- Macro News 为统一新闻入口，点击直接显示全部已采集新闻与文档，标题在站内打开本地正文。正文存储于 `data_lake/macro_news/articles/`；原始捕获版本和来源链接保留。
- 金融与黄金的 28 个原有指标继续保留；它们不属于这三份原油清单，不强行附加原油需求编号。
- 标签表示“与哪条需求相关”。`proxy_only`、`monthly_control_only`、`regional_candidate` 等说明继续区分辅助数据、候选与精确口径，不能据标签认定需求已满足。

前端与 API 动态读取当前索引。生成本地可直接查看的目录文件：

```sh
python3 ops/refresh_data_catalogs.py
```

Macro Factors Search 统一提供英文因子名称和时间段检索，逐因子函数及时间门说明见 `mcp/macro_factors_search/README.md`。

输出为 `data_lake/macro_factors/catalog.json` 与 `data_lake/macro_news/catalog.json`；其中包含 `requirement_tags`、需求定义及对应关系。不会改写原始采集内容、时间戳或冻结实验哈希。统计期与首次可用时点继续分开，模型检索保留既有时间门。

## 归档与历史

`archived/retired-research/` 保存旧栏目 UI、独占后端、历史测试和 Exp00–Exp06 的 415 个执行目录；原执行路径的替身入口已移除，历史记录直接从归档目录读取。共享的 Benchmark/Evaluation 引擎与现用 Trading Return BMK 继续使用。`/api/research`、`/api/benchmark*` 和旧通用评估创建／列表入口返回 410，现用 Trading Return 接口和逐题记录下载继续有效。

`archived/golddesk/` 保存旧 Gold Desk，`archived/previous/` 保存此前已有归档。迁移前完整项目说明见 `archived/workspace-readme-before-20261207.md`；目录迁移记录见 `results/layout-migration-20261207.json`。

`data_lake/`（数据湖）、`tmp/`、`archived/` 和 `results/` 整个目录不提交 Git，包括其中的说明、索引和归档源码；`datalake/` 拼写也已忽略。本地数据库、抓取文件、BMK 数据和实验策略记录继续保存在本地。克隆源码不会自动取得这些内容，运行依赖的数据、来源目录和需求定义需另行准备。已有未提交开发改动随对应文件迁移保留。

Macro News 使用与 Local News 相同的列表、信源筛选、分页和正文抽屉。`macro_news_search` 以英文关键词与发布时间区间检索本地新闻全文，并检查时间边界及答案泄漏；数值序列使用 `macro_factors_search`。
