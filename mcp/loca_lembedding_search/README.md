# Local Embedding Search

MCP ID 为 `loca_lembedding_search`。在 Trading Return 的 MCP Server 中选择 Local Embedding Search 可以试查段落。在实验创建页选择该服务会冻结当前索引版本。模型工具保留 Env 的 `search_news` 名称，参数改为英文 `query` 和可选的 `limit`。

## 构建与更新

在 yitianyi 的 `/root/autodl-tmp/wh/forecast/model` 放置 BAAI/bge-m3 的六个模型文件，具体文件及 SHA256 见 `encoder.py`。使用该主机已有的 PyTorch、Transformers 和 NumPy。编码器只读取本地权重，不执行模型仓库代码。将 `encoder.py` 部署到模型目录上一级。

```sh
scp -o BatchMode=yes mcp/loca_lembedding_search/encoder.py yitianyi:/root/autodl-tmp/wh/forecast/
python3 -m mcp.loca_lembedding_search.build
```

构建读取与实验一致的 Local News 英文搜索快照。待翻译新闻的原文另标记在 `pending_translation`，相应的 `pending.json` 不进入检索快照。只有 `news.json` 中的新闻可以通过宿主时间门参与召回。按换行分段，超过 960 个字符时优先按句末、空格切分，记录原文的左闭右开偏移。每段独立产生 1,024 维归一化 CLS 向量，重复文本复用同一向量，新闻 ID、时间和段落位置独立保存。SSH 仅传输待编码的正文或查询，查询服务使用私有 Unix socket，空闲一小时自动释放，后续请求按需启动。

本机 `data_lake/local_news/bge-m3/<快照 SHA256>/` 保存 `news.json`、`index.sqlite3` 和 `manifest.json`。重复构建会复用已编码文本。校验通过后原子更新 `current.json`。已有回测固定在各自版本，保留其索引以便重放。macOS 通过 Accelerate 运算，其余平台可安装 NumPy。

## 查询

```sh
python3 -m mcp.loca_lembedding_search --context /absolute/path/context.json --audit-dir /absolute/path/search
```

详见 [API](docs/API.md)。索引或编码器不可用时停止该次检索，避免向量组误用关键词结果。
