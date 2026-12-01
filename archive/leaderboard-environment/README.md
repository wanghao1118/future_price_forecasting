# Leaderboard 与 Environment 前端归档

归档日期：2026-11-23（Asia/Shanghai）。范围为原油工作台原先的两个顶层模块：Leaderboard 和 Environment。

## 归档内容

- `leaderboard.html`：原 Leaderboard 侧边栏，包含 Overview、Experiment Setup 和模型家族入口。
- `environment.html`：原 Environment 侧边栏，包含 env00-extend、env01、env00、env02。
- `sidebar.css`：已从活动样式表移出的原 Leaderboard 菜单专用样式。
- `frontend/`：修改前的 `index.html`、`app.js`、`benchmark.js`、`styles.css` 完整工作区快照，保留原页面、交互、渲染逻辑和样式。
- `manifest.json`：归档时间、当时的 Git HEAD、源文件路径及快照 SHA-256。快照来自当时的实际工作区，可能包含此前尚未提交的修改。

## 当前工作台

活动页面已移除两个顶层菜单，以及它们在 `app.js` 中的导航、标题、模型家族及折叠状态逻辑。共享研究控制器不再通过公开 `show()` 入口打开这两个模块。

`benchmark.js` 和 `styles.css` 同时支持仍在使用的 Benchmark 页面，因此活动目录中保留共享文件及其中尚未拆分的历史渲染函数；这里的完整快照用于后续恢复或拆分，不会被工作台加载。该归档不是独立运行的工作台。

Trading Return 下的 Experiment → Leaderboard、Env Server，以及 Benchmark、新闻因子挖掘、石油合约、全球新闻继续使用。此次归档未迁移后端接口、实验结果、行情或新闻数据库。

## 恢复参考

从两个 HTML 片段恢复所需菜单，并对照 `frontend/` 中的原始文件合并导航与渲染逻辑，再开放共享研究控制器中的对应入口。避免直接覆盖活动文件，以免覆盖归档后的修改。
