# 黄金数据适配器（旧独立前端已撤下）

工作台统一为 **Future Signal**：<http://127.0.0.1:8765/>。`golddesk/static` 已移入 `archive/golddesk-frontend-retired-20261125/`，不再提供独立黄金界面。

原 `golddesk/data/gold.sqlite3` 保留为历史来源，新闻已合并到 `newsdesk/data/news.sqlite3`；备份与迁移回执保存在 `outputs/future_signal_migration_20261125/`。同文去重，保留原始时间、证据、审核及旧 ID 别名。统一库是页面、MCP、新实验与后续采集的共同数据源。

`python3 -m newsdesk.service` 启动统一工作台；旧 `python3 -m golddesk.service` 转用相同服务入口。`python3 -m golddesk.server --port 8785` 只提供跳转兼容，旧静态资源返回 404。

黄金行情与历史采集适配器继续保留。`python3 -m golddesk.ingest run` 默认写入统一新闻库，按来源去重并保留已有跨品种关联；`--database` 可显式指定离线目标。已有原始来源和历史冻结实验保持原样。规则初筛仍不是事实核验，原有待核验状态继续保留。
