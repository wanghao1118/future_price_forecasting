# Web 服务与前端

`static/` 为前端资源，`server.py` 为本地 Web 服务，`service.py` 监管 Web、指标检索和新闻翻译。现用测试位于 `tests/`，共享领域实现由 `bmk/`、`env/`、`strategy/`、`mcp/` 提供。

在仓库根目录运行 `python3 -m front_end.service`，访问 <http://127.0.0.1:8765/>。原 `newsdesk` 目录是指向本目录的兼容链接，历史客户端和冻结记录仍可解析。

新闻来源、分类和采集说明统一位于 [Local News](../data_lake/local_news/README.md)，机器可读来源定义位于 `data_lake/local_news/catalog/`。
