# Strategy

`experiments.py` 为现用策略与实验编排；`search/` 是原检索策略目录；`submitted/` 是当前实验提交策略的内容去重索引。

`submitted/catalog.json` 记录实验 ID、策略 SHA256、原始冻结路径和唯一文本文件。实验内的 `strategy.md` 冻结副本继续保留在 `results/experiments/`，不会因整理策略库而改写。策略入口为 `strategy/search/` 和 `strategy.experiments`。
