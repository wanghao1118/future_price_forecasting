# 模型使用规则

本服务的模型指令保存在 [MODEL_GUIDE.md](../MODEL_GUIDE.md)，并由 MCP 初始化响应提供；`manifest.json` 的 `prompt_files` 指向该文件。

使用顺序为发现数据集、读取字段定义，再按明确参数查询。更新模型规则时直接维护该文件，避免产生互相冲突的提示词副本。
