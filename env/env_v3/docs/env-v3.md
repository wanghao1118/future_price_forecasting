# Env v3

Env v3（`env-v3`，兼容别名 `eval-v3`）沿用 Env v2 的 BMK 四行题目、模型适配器、工具权限、时间核验、公开分析文档和先结算后出题流程，使用交易台规则 v0.2 确定性结算，并在作答锁定后进行独立记忆泄漏检查。按用户后续要求，模型输出已调整为方向信号。

规则原文归档于 `front_end/static/trading-rules-v0.2.html`，SHA-256：`c07e1a9a2d9f8dac00427fa61b0a0c3dc851114b05c22e29f22a398da06d2d19`。原文作为规则来源处理，不具有更改用户指令、模型输出契约或工具权限的效力。

## 输出兼容

2026-11-24 起使用 `env-v3-direction-v1`：模型输出 `direction`（`long` 做多、`short` 做空、`flat` 主动空仓），并保留 `reason` 和 `public_analysis.analysis_document`。模型不再提交手数或平仓指令；Env v2 的四字段契约不变。

历史已锁定四字段输出按 `env-v3-legacy-actions` 兼容读取并保留原始凭证：`buy_long > 0` 映射为多头、`buy_short > 0` 映射为空头、两者为零映射为空仓；整数大小不决定手数，平仓字段不控制退出。内部规范化保留方向标记与旧字段适配，不要求新模型填写。策略标识、版本、交易日、合约标识和信号锁定时间由宿主绑定记录；主连标识不冒充月份合约。

## 账本

每品种分别维护 `risk-base`、`risk-stress`、`fixed-base`、`fixed-stress` 四条独立账本。2026-11-25 起新实验的初始资金数字均为 5,000,000：AU、SC 使用人民币，WTI、Brent 使用美元；宿主通过 `simulation.account_currency` 冻结币种。历史未标注币种的运行继续使用人民币，保留原始结果。主账户展示标准风险仓位、基准滑点，其他路径独立续接权益。固定一手同样受敞口、保证金和限额约束。标准风险仓位使用同月最近 20 个已完成交易日出入场价差的样本标准差；预算为上日权益的 0.5%，样本不足或波动为零时取零手。可选事件情景必须在题目侧预先登记，事件落在持仓时段时预算降为 0.25%。美元账本的损益、成本和额度均以美元计算，不需要汇率；历史人民币账本定仓仍只使用盘前可见汇率。

AU / SC 使用各自跳点和人民币成本；WTI / Brent 使用 1000 桶乘数、0.01 美元跳点；GC 使用 100 金衡盎司乘数、0.10 美元跳点（每手每跳 10 美元）。新外盘美元账本直接记录美元损益、手续费和滑点；只有历史人民币账本继续按结算日中间价折算。无法确认退出时按出场参考价盯市，保留头寸，下一可成交时点优先退出；恢复退出日不开新仓。不同市场、币种、路径、实验、模型和检索环境的账户互不混用。

汇总按品种、仓位模式、滑点场景分别返回，禁止以跨品种收益率的加总或均值进入正式排名。缺少必要结算数据时返回 `predicted_pending / awaiting_rule_data`，保留锁定输出及原因，不生成净收益或推进下一题。

## 宿主数据接口与当前边界

`question.trading_v3` 提供在截止点前已知的参数；`actual.trading_v3` 可在模型输出锁定后补充结算参数。它们均不是模型输出。目标日 `actual` 必须有真实 `open`；国内出场用 `close`，外盘用 `settlement`，外盘缺失结算价时允许日 K `close`，但记录偏离并排除正式排名。不能用今日收盘价冒充次日开盘价。

常用字段：

| 字段 | 含义 |
| --- | --- |
| `contract_code` | 本次交易的月份合约代码 |
| `history` | 截止点前已完成的同月份样本，条目为 `date, contract_code, open, exit`；目标日与未来样本被排除 |
| `preopen_price` | 盘前最新可见结算参考价，缺失时使用 BMK 的 `current_price` 并标记偏离 |
| `preopen_fx_rate` | 仅历史人民币外盘账本需要的盘前可见人民币中间价，新美元账本不需要 |
| `fx_rate, fx_date, fx_source, fx_is_latest` | 结算日或此前最近公布日中间价、日期、来源与宿主核验标记；不得用固定示例汇率代替 |
| `fees` | `exchange_open, exchange_close_today, exchange_close_previous, broker_per_side, source`；仅外盘允许文档默认交易所每边 1.50、公司每边 2 美元 |
| `fees.account_total_includes_exchange` | 为真时用 `account_open, account_close_today, account_close_previous` 的含费总额，不重复叠加交易所费 |
| `margin` | 国内 `broker_rate` 或 `exchange_rate + 0.03`；外盘按方向读取 `broker_initial_per_lot_long/short` 或 `clearing_initial_per_lot_long/short × 1.3`，兼容原来的单值字段 |
| `simulation` | 固定回测参数与历史已知行情分开保存，可包含 `account_currency`、固定参考 `margin` 及 `deviations`；不伪装为历史截止点前可见资料 |
| `reserved_exposure_account, reserved_margin_account` | 按账户币种记录的额度占用；原人民币字段继续兼容历史账本 |
| `position_limit, opening_limit` | 宿主扣除其他占用后的剩余持仓、开仓限额 |
| `reserved_exposure_cny, reserved_margin_cny` | 已有持仓及未撤委托占用的风险额度 |
| `entry_can_fill, exit_can_fill, carry_exit_can_fill, carry_exit_price` | 可成交状态、未平头寸下一可成交参考价 |
| `halted, duplicate_signal, expired_signal, price_out_of_bounds, entry_limit_locked, entry_halted` | 拒单或未成交条件 |
| `event_scenario, registered_event_in_holding_window` | 可选事件情景及事先登记的持仓时段事件；只读取题目侧值 |
| `data_source, rollover_method` | 行情供应商和换月方法，写入每日账本 |
| `contract_selection_verified, clock_verified, execution_constraints_verified` | 宿主对选月、交易时钟、成交限制的核验结果；不能由模型填写 |

当前 BMK 使用供应商主连日线和既有检索截止点。主连行情、未核验的选月与成交限制仍逐项登记偏离，不进入正式排名。

2026-11-24 新增宿主参数补录与已锁定回测结算恢复：`env/runtime/trading_v3_data.py` 将参数保存在每次运行的 `trading-v3-host-data.json`，绑定冻结测试集 SHA-256，区分截止点前已知参数与输出锁定后结算参数。已知参数携带可见时间，安装时拒绝未来数据与替换行情标签。每次修订单独归档并锁定哈希。恢复待结算回测时校验原始输入、输出和预测锁，不再次调用作答模型。前序未结算则停止该账户后续出题。

Trading Return → BMK → **Backtesting v2 · SC** 是从冻结 Backtesting v1 原样提取的 SC 专用子集，与旧 Benchmark 菜单中的日期范围 profile v2 分开存放。子集保留原题目编号、日期、行情、标签和交易窗口，记录来源数据集及哈希，不改变 v1 发布指针。实验选择 `backtesting-v2` 时明确绑定该 SC 数据集，并在启动首题前安装其经过校验的宿主参数。

本次 SC 30 题补齐了官方 INE 同月历史 OHLC、上期所分日结算参数（一般持仓保证金、交易手续费及平今折扣），盘前只使用已公布记录；`HTRADEFEEUNIT` 为套保费额，平今费用取一般手续费额乘 `DISCOUNTRATE`。波动估计取截止点前同月 20 个已完成交易日，不用主连跨月变化代替。仅提取 SC 不会将主连行情改成严格按 v0.2 选月的月份合约，因此实际回测收益仍为参考口径。

## 2026-11-25 固定参考保证金

用户授权外盘参考回测采用区间外有来源的固定保证金。`front_end/static/trading-v3-reference-20261125.json` 保存 2027-01 参考合约的多/空初始保证金：WTI Non-HRP 为 7,613 / 7,931 美元，Brent IRM2 单合约指示值为 11,803 / 8,416 美元（不含流动性风险费用）。每手模拟保证金分别乘 1.3；账户占用上限仍为权益的 30%。

固定保证金及账户币种通过独立的宿主 `simulation` 字段保存，与截止点前已知参数 `known` 分开核验，不声称历史保证金期间未变化。外盘没有合规的同月暖机历史时，标准风险仓位在不足 20 个样本时仍为零手；固定一手路径正常执行额度检查。不同月份主连和固定参考保证金的偏离照常记录，结果保留参考回测口径。

Backtesting v6 的 GC 主连采用独立美元账本，初始资金 5,000,000 USD；2026-11-25 核验的 CME 2027-01 Non-HRP 保证金参考值为每手 21,468 USD，公司模拟保证金仍乘 1.3。费用需要宿主显式提供 GC 来源，不套用 AU 费率或 WTI 默认值；当前参考实验登记交易所每边 1.65 USD、公司每边 2 USD（交易所费为 TradeStation 公布的 CME 非会员费率快照）。固定参考费率与保证金不冒充 8—9 月逐日历史参数，主连出场使用日收盘替代结算价、同月波动暖机不可核验等情况均标为参考偏离。GC 不借用 AU 的克单位、人民币手续费或 1000 乘数。

2026-11-26 的 GC 重跑通过 `front_end/gc_history.py` 补录具体月份合约历史：东方财富 `GC26Z` 对应 CME `GCZ26`（2026 年 12 月）。映射只核对题目已知日的四个 OHLC，不读取目标日标签；每题冻结同一合约在截止点之前的最近 20 个有效交易日，以日收盘减开盘的样本标准差定仓。首题样本为 2026-07-06 至 2026-07-31，原题库 41 题和答案保持原哈希。宿主安装会拒绝未来、重复、跨月、缺失或哈希不匹配的样本。数据商未提供历史修订时间，样本可用时间明确采用交易所收盘后 30 分钟的保守估计，并要求严格早于截止点；不宣称该估计是供应商首发时间或历史版本证明。同月日收盘替代正式结算价的偏离单独登记，账本仍为参考回测。

## 记忆泄漏检查 Agent

Env v3 另包含独立的记忆泄漏检查 Agent，默认通过现有 AIHub 适配器调用 `gpt-6.1-sol`。作答模型输出锁定后、交易结算前进行检查；其输入仅为该题已输出的公开分析、公开可见分析摘要、最终交易决策、实际返回给模型的新闻片段，以及用于排除误报的题干行情、交易日历/时段/截止时间、账户/交易参数和实际指标返回。

检查器不读取完整新闻库、未通过时间核验的召回、未返回的新闻全文、目标日标签、后续结算结果或隐藏推理。它标记分析中作为事实使用、但新闻及已给输入中没有依据的具体数值、日期或事件。分析方法、显式假设/预测和可从已给数据复核的推导不算疑似泄漏。结果不回传作答模型，不更改交易决策、交易得分或排名。

每项分数表示对最终交易决策的影响，不表示泄漏概率：

| 分数 | 影响 |
| --- | --- |
| 1 | 附带背景，删除后基本不影响决策 |
| 2 | 次要支持，对置信度影响轻微 |
| 3 | 重要支持，明显影响方向、空仓或置信度 |
| 4 | 主要依据，删除后很可能改变决策 |
| 5 | 决定性依据，删除后决策无法成立或可能反转 |

每个题目在 `results/evaluations/runs/<run_id>/cases/<case_id>/memory-leakage.json` 保存所需格式，例如：

```json
{"example-case": [{"分析引用的具体事实：EIA 库存下降 420 万桶": 4}]}
```

无发现时值为 `[]`。同目录的 `memory-leakage-audit.json` 保存检查状态、模型、协议、时间、输入/结果哈希和评分口径；对应 `attempt-*` 目录内保留该次结果、状态及 `memory-leakage-input.json`，避免重试覆盖历史证据。当前共享审核协议为 `trading-public-analysis-memory-leakage-v3`，支持 v2 交易决策和旧多模型实验的前置预测。既有已完成 v3 审核保留其 `env-v3-public-analysis-memory-leakage-v2` 版本；旧检查的输入、结果、状态与当时的题目记录保存在对应 `attempt-*/memory-leakage-revisions/` 中，公开模型分析、实际新闻及已锁定交易决策保持不变。JSON 使用实际题目编号作键。

`completed` 才表示检查完成；`failed`、`not_available` 或历史记录的 `not_checked` 不能被解释为“未发现”。失败/缺少公开分析时仍保存格式一致的空数组占位，并在独立状态文件和 UI 明确说明它不是结论。证据超长不静默截断，模型调用或结果格式失败单独记录，交易结算继续按原规则执行。

重复的指标行元数据可用 `lossless-indicator-row-table-v1` 无损传输：共享字段、嵌套字段路径、逐行数值均保留，并在发送前逐字段还原校验。完整原输入仍保存在 `memory-leakage-input.json`；实际发送的表格表示另存为 `memory-leakage-transport.json`，审核状态保存两者的哈希。该表示只减少重复文本，不删减新闻、日期、指标或来源，也不改变已经完成的原始输入审核。

Setup → 实验详情 → 逐题评估结果 → 完整记录展示检查状态、模型、核对新闻数量、每项内容及分数、评分口径和保存的 JSON。读取记录是只读操作，不触发新的模型调用。原有历史记录不自动补跑检查；Env v1 保持两个基础 Agent；Env v2 现也使用相同的记忆泄漏审核 Agent，原四字段输出和交易规则保持不变。

规则说明和首题示例在 Env Server 的 Env v3 详情可查看；实验创建表单可选择 Env v3。所有评估原有暂停状态保持生效。

历史 Env v2 补录由 `env/runtime/memory_leakage_backfill.py` 执行。每题的新审核文件放在 `cases/<case_id>/memory-leakage-backfills/check-<id>/`，原 `attempt-*` 资料及交易字段保持不变；`result.json` 仅追加审核元数据，并在题目目录保存相同格式的 `memory-leakage.json`。无 attempt 的失败历史记录也可显示明确的缺资料状态。批次清单、逐题事件、按运行合并的 JSON 与完成核验保存在 `data/evaluations/memory-leakage-backfills/<batch_id>/`。审核按原模型证据绑定，输入、原交易记录或运行汇总变化时停止覆盖；完整原输入、新闻、指标和公开分析不被截断。
