# env00-extend

记忆泄漏题库的独立闭卷环境，仅提供题干；time gate agent 禁止全部联网、新闻及技术检索，Codex CLI evaluator 独立判分。

这是历史检索／闭卷环境，不是 Trading Return 的 Env v1–v7。`environment.json` 保存原目录信息，`policy.py` 是本版本独立保存的工具权限规则；通用执行基础设施继续在 `env/runtime/`。历史原记录和已有调用入口保持兼容。
