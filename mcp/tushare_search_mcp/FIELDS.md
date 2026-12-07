# 模型可检索的数据字段

由官方文档生成的快照；账户权限及历史覆盖仍按实际响应判断。

优先调用目录和 describe 工具分页发现字段，不把整份文档一次塞入模型上下文。

## doc_14 · 股票数据

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## doc_24 · 基础数据

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## stock_basic · 股票列表

可查询：True；字段数：17。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `symbol` | str | 股票代码 |
| `name` | str | 股票名称 |
| `area` | str | 地域 |
| `industry` | str | 所属行业 |
| `fullname` | str | 股票全称 |
| `enname` | str | 英文全称 |
| `cnspell` | str | 拼音缩写 |
| `market` | str | 市场类型（主板/创业板/科创板/CDR） |
| `exchange` | str | 交易所代码 |
| `curr_type` | str | 交易货币 |
| `list_status` | str | 上市状态 L上市 D退市 G过会未交易 P暂停上市 UN未上市 |
| `list_date` | str | 上市日期 |
| `delist_date` | str | 退市日期 |
| `is_hs` | str | 是否沪深港通标的，N否 H沪股通 S深股通 |
| `act_name` | str | 实控人名称 |
| `act_ent_type` | str | 实控人企业性质 |

## stk_premarket · 每日股本（盘前）

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | TS股票代码 |
| `total_share` | float | 总股本（万股） |
| `float_share` | float | 流通股本（万股） |
| `pre_close` | float | 昨日收盘价 |
| `up_limit` | float | 今日涨停价 |
| `down_limit` | float | 今日跌停价 |

## trade_cal · 交易日历

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `exchange` | str | 交易所 SSE上交所 SZSE深交所 |
| `cal_date` | str | 日历日期 |
| `is_open` | str | 是否交易 0休市 1交易 |
| `pretrade_date` | str | 上一个交易日 |

## stock_st · ST股票列表

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `name` | str | 股票名称 |
| `trade_date` | str | 交易日期 |
| `type` | str | 类型 |
| `type_name` | str | 类型名称 |

## st · ST风险警示板股票

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `name` | str | 股票名称 |
| `pub_date` | str | 发布日期 |
| `imp_date` | str | 实施日期 |
| `st_type` | str | 类型 |
| `st_reason` | str | st变更原因 |
| `st_explain` | str | st变更详细原因 |

## stock_hsgt · 沪深港通股票列表

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `type` | str | 类型 |
| `name` | str | 股票名称 |
| `type_name` | str | 类型名称 |

## namechange · 股票曾用名

可查询：True；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `name` | str | 证券名称 |
| `start_date` | str | 开始日期 |
| `end_date` | str | 结束日期 |
| `ann_date` | str | 公告日期 |
| `change_reason` | str | 变更原因 |

## stock_company · 上市公司基本信息

可查询：True；字段数：18。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `com_name` | str | 公司全称 |
| `com_id` | str | 统一社会信用代码 |
| `exchange` | str | 交易所代码 |
| `chairman` | str | 法人代表 |
| `manager` | str | 总经理 |
| `secretary` | str | 董秘 |
| `reg_capital` | float | 注册资本(万元) |
| `setup_date` | str | 注册日期 |
| `province` | str | 所在省份 |
| `city` | str | 所在城市 |
| `introduction` | str | 公司介绍 |
| `website` | str | 公司主页 |
| `email` | str | 电子邮件 |
| `office` | str | 办公室 |
| `employees` | int | 员工人数 |
| `main_business` | str | 主要业务及产品 |
| `business_scope` | str | 经营范围 |

## stk_managers · 上市公司管理层

可查询：True；字段数：12。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS股票代码 |
| `ann_date` | str | 公告日期 |
| `name` | str | 姓名 |
| `gender` | str | 性别 |
| `lev` | str | 岗位类别 |
| `title` | str | 岗位 |
| `edu` | str | 学历 |
| `national` | str | 国籍 |
| `birthday` | str | 出生年月 |
| `begin_date` | str | 上任日期 |
| `end_date` | str | 离任日期 |
| `resume` | str | 个人简历 |

## stk_rewards · 管理层薪酬和持股

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS股票代码 |
| `ann_date` | str | 公告日期 |
| `end_date` | str | 截止日期 |
| `name` | str | 姓名 |
| `title` | str | 职务 |
| `reward` | float | 报酬（元） |
| `hold_vol` | float | 持股数（股） |

## bse_mapping · 北交所新旧代码对照

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `name` | str | 股票名称 |
| `o_code` | str | 原代码 |
| `n_code` | str | 新代码 |
| `list_date` | str | 上市日期 |

## new_share · IPO新股上市

可查询：True；字段数：12。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS股票代码 |
| `sub_code` | str | 申购代码 |
| `name` | str | 名称 |
| `ipo_date` | str | 上网发行日期 |
| `issue_date` | str | 上市日期 |
| `amount` | float | 发行总量（万股） |
| `market_amount` | float | 上网发行总量（万股） |
| `price` | float | 发行价格 |
| `pe` | float | 市盈率 |
| `limit_amount` | float | 个人申购上限（万股） |
| `funds` | float | 募集资金（亿元） |
| `ballot` | float | 中签率 |

## bak_basic · 股票历史列表

可查询：True；字段数：24。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | TS股票代码 |
| `name` | str | 股票名称 |
| `industry` | str | 行业 |
| `area` | str | 地域 |
| `pe` | float | 市盈率（动） |
| `float_share` | float | 流通股本（亿） |
| `total_share` | float | 总股本（亿） |
| `total_assets` | float | 总资产（亿） |
| `liquid_assets` | float | 流动资产（亿） |
| `fixed_assets` | float | 固定资产（亿） |
| `reserved` | float | 公积金 |
| `reserved_pershare` | float | 每股公积金 |
| `eps` | float | 每股收益 |
| `bvps` | float | 每股净资产 |
| `pb` | float | 市净率 |
| `list_date` | str | 上市日期 |
| `undp` | float | 未分配利润 |
| `per_undp` | float | 每股未分配利润 |
| `rev_yoy` | float | 收入同比（%） |
| `profit_yoy` | float | 利润同比（%） |
| `gpr` | float | 毛利率（%） |
| `npr` | float | 净利润率（%） |
| `holder_num` | int | 股东人数 |

## doc_15 · 行情数据

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## daily · 历史日线

可查询：True；字段数：13。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `close` | float | 收盘价 |
| `pre_close` | float | 昨收价【除权价】 |
| `change` | float | 涨跌额 |
| `pct_chg` | float | 涨跌幅（%） 【基于除权后的昨收计算的涨跌幅：（今收-除权昨收）/除权昨收 】 |
| `vol` | float | 成交量 （手，不包含盘后的成交量） |
| `amount` | float | 成交额 （千元，不包含盘后成交额） |
| `ah_vol` | float | 盘后成交量 （手） |
| `ah_amount` | float | 盘后成交额 （千元） |

## rt_k · 实时日线

可查询：True；字段数：15。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `name` | None | 股票名称 |
| `pre_close` | float | 昨收价 |
| `high` | float | 最高价 |
| `open` | float | 开盘价 |
| `low` | float | 最低价 |
| `close` | float | 收盘价（最新价） |
| `vol` | int | 成交量（股） |
| `amount` | int | 成交金额（元） |
| `num` | int | 开盘以来成交笔数 |
| `ask_price1` | float | 委托卖价（元） |
| `ask_volume1` | int | 委托卖量（股） |
| `bid_price1` | float | 委托买价（元） |
| `bid_volume1` | int | 委托买量（股） |
| `trade_time` | str | 交易时间 |

## stk_mins · 历史分钟

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_time` | str | 交易时间 |
| `open` | float | 开盘价 |
| `close` | float | 收盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `vol` | int | 成交量(股) |
| `amount` | float | 成交金额（元） |

## rt_min · 实时分钟

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `time` | str | 交易时间 |
| `open` | float | 开盘价 |
| `close` | float | 收盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `vol` | float | 成交量(股） |
| `amount` | float | 成交额（元） |

## rt_min_daily · A股实时分钟-日累计

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `freq` | None | 频次 |
| `time` | None | 交易时间 |
| `open` | float | 开盘价 |
| `close` | float | 收盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `vol` | float | 成交量(股） |
| `amount` | float | 成交额（元） |

## weekly · 周线行情

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `close` | float | 周收盘价 |
| `open` | float | 周开盘价 |
| `high` | float | 周最高价 |
| `low` | float | 周最低价 |
| `pre_close` | float | 上一周收盘价 |
| `change` | float | 周涨跌额 |
| `pct_chg` | float | 周涨跌 （未复权，未100，如果是复权请用 通用行情接口，如需%单位请100 ） |
| `vol` | float | 周成交量 |
| `amount` | float | 周成交额 |

## monthly · 月线行情

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `close` | float | 月收盘价 |
| `open` | float | 月开盘价 |
| `high` | float | 月最高价 |
| `low` | float | 月最低价 |
| `pre_close` | float | 上月收盘价 |
| `change` | float | 月涨跌额 |
| `pct_chg` | float | 月涨跌幅 （未复权，如果是复权请用 通用行情接口 ） |
| `vol` | float | 月成交量 |
| `amount` | float | 月成交额 |

## doc_146 · 复权行情

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## stk_weekly_monthly · 周/月线行情(每日更新)

可查询：True；字段数：13。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `end_date` | str | 计算截至日期 |
| `freq` | str | 频率(周week,月month) |
| `open` | float | (周/月)开盘价 |
| `high` | float | (周/月)最高价 |
| `low` | float | (周/月)最低价 |
| `close` | float | (周/月)收盘价 |
| `pre_close` | float | 上一(周/月)收盘价 |
| `vol` | float | (周/月)成交量 |
| `amount` | float | (周/月)成交额 |
| `change` | float | (周/月)涨跌额 |
| `pct_chg` | float | (周/月)涨跌幅(未复权,如果是复权请用 通用行情接口) |

## stk_week_month_adj · 周/月线复权行情(每日更新)

可查询：True；字段数：21。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期（每周五或者月末日期） |
| `end_date` | str | 计算截至日期 |
| `freq` | str | 频率(周week,月month) |
| `open` | float | (周/月)开盘价 |
| `high` | float | (周/月)最高价 |
| `low` | float | (周/月)最低价 |
| `close` | float | (周/月)收盘价 |
| `pre_close` | float | 上一(周/月)收盘价【除权价，前复权】 |
| `open_qfq` | float | 前复权(周/月)开盘价 |
| `high_qfq` | float | 前复权(周/月)最高价 |
| `low_qfq` | float | 前复权(周/月)最低价 |
| `close_qfq` | float | 前复权(周/月)收盘价 |
| `open_hfq` | float | 后复权(周/月)开盘价 |
| `high_hfq` | float | 后复权(周/月)最高价 |
| `low_hfq` | float | 后复权(周/月)最低价 |
| `close_hfq` | float | 后复权(周/月)收盘价 |
| `vol` | float | (周/月)成交量 |
| `amount` | float | (周/月)成交额 |
| `change` | float | (周/月)涨跌额 |
| `pct_chg` | float | (周/月)涨跌幅 【基于除权后的昨收计算的涨跌幅：（今收-除权昨收）/除权昨收 】 |

## adj_factor · 复权因子

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## daily_basic · 每日指标

可查询：True；字段数：19。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS股票代码 |
| `trade_date` | str | 交易日期 |
| `close` | float | 当日收盘价 |
| `turnover_rate` | float | 换手率（%） (成交量/无限售流通股数) |
| `turnover_rate_f` | float | 换手率（%）（自由流通股）(成交量/自由流通股数) |
| `volume_ratio` | float | 量比 VOL/MA |
| `pe` | float | 市盈率（总市值/净利润， 亏损的PE为空） |
| `pe_ttm` | float | 市盈率（ 总市值/净利润TTM，亏损的PE为空） |
| `pb` | float | 市净率（总市值/(净资产-其他权益工具)） |
| `ps` | float | 市销率 (总市值/营业收入(最新年报)) |
| `ps_ttm` | float | 市销率（TTM）(总市值/营业收入TTM) |
| `dv_ratio` | float | 股息率 （%），除息日发生在去年期间的派现 |
| `dv_ttm` | float | 股息率（TTM）（%），除息日在近12个月且分红报告期在12个月以内的派现 |
| `total_share` | float | 总股本 （万股） |
| `float_share` | float | 流通股本 （万股） |
| `free_share` | float | 自由流通股本 （万股） |
| `total_mv` | float | 总市值 （万元） |
| `circ_mv` | float | 流通市值（万元） |
| `limit_status` | int | 收盘涨跌状态：0-平盘，1-上涨(不含涨停)，2-涨停(不含一字涨停)，3-一字涨停，4-下跌(不含跌停)，5-跌停(不含一字跌停)，6-一字跌停 |

## doc_109 · 通用行情接口

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## stk_limit · 每日涨跌停价格

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | TS股票代码 |
| `pre_close` | float | 昨日收盘价 |
| `up_limit` | float | 涨停价 |
| `down_limit` | float | 跌停价 |
| `asset_type` | str | 类型 STK |
| `exchange` | str | 交易所：SSE/SZSE/BSE |

## suspend_d · 每日停复牌信息

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `trade_date` | str | 停复牌日期（覆盖从停牌到覆盖期间的连续日期） |
| `suspend_timing` | str | 日内停牌时间段（日内停牌才有值，否则为空值） |
| `suspend_type` | str | 停复牌类型：S-停牌，R-复牌 |

## hsgt_top10 · 沪深股通十大成交股

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## bak_daily · 备用行情

可查询：True；字段数：31。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `name` | str | 股票名称 |
| `pct_change` | float | 涨跌幅 |
| `close` | float | 收盘价 |
| `change` | float | 涨跌额 |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `pre_close` | float | 昨收价 |
| `vol_ratio` | float | 量比 |
| `turn_over` | float | 换手率 |
| `swing` | float | 振幅 |
| `vol` | float | 成交量 |
| `amount` | float | 成交额 |
| `selling` | float | 内盘（主动卖，手） |
| `buying` | float | 外盘（主动买， 手） |
| `total_share` | float | 总股本(亿) |
| `float_share` | float | 流通股本(亿) |
| `pe` | float | 市盈(动) |
| `industry` | str | 所属行业 |
| `area` | str | 所属地域 |
| `float_mv` | float | 流通市值 |
| `total_mv` | float | 总市值 |
| `avg_price` | float | 平均价 |
| `strength` | float | 强弱度(%) |
| `activity` | float | 活跃度(%) |
| `avg_turnover` | float | 笔换手 |
| `attack` | float | 攻击波(%) |
| `interval_3` | float | 近3月涨幅 |
| `interval_6` | float | 近6月涨幅 |

## doc_16 · 财务数据

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## income · 利润表

可查询：True；字段数：94。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `ann_date` | str | 公告日期 |
| `f_ann_date` | str | 实际公告日期 |
| `end_date` | str | 报告期 |
| `report_type` | str | 报告类型 见底部表 |
| `comp_type` | str | 公司类型(1一般工商业2银行3保险4证券7多元金融) |
| `end_type` | str | 报告期类型 |
| `basic_eps` | float | 基本每股收益 |
| `diluted_eps` | float | 稀释每股收益 |
| `total_revenue` | float | 营业总收入 |
| `revenue` | float | 营业收入 |
| `int_income` | float | 利息收入 |
| `prem_earned` | float | 已赚保费 |
| `comm_income` | float | 手续费及佣金收入 |
| `n_commis_income` | float | 手续费及佣金净收入 |
| `n_oth_income` | float | 其他经营净收益 |
| `n_oth_b_income` | float | 加:其他业务净收益 |
| `prem_income` | float | 保险业务收入 |
| `out_prem` | float | 减:分出保费 |
| `une_prem_reser` | float | 提取未到期责任准备金 |
| `reins_income` | float | 其中:分保费收入 |
| `n_sec_tb_income` | float | 代理买卖证券业务净收入 |
| `n_sec_uw_income` | float | 证券承销业务净收入 |
| `n_asset_mg_income` | float | 受托客户资产管理业务净收入 |
| `oth_b_income` | float | 其他业务收入 |
| `fv_value_chg_gain` | float | 加:公允价值变动净收益 |
| `invest_income` | float | 加:投资净收益 |
| `ass_invest_income` | float | 其中:对联营企业和合营企业的投资收益 |
| `forex_gain` | float | 加:汇兑净收益 |
| `total_cogs` | float | 营业总成本 |
| `oper_cost` | float | 减:营业成本 |
| `int_exp` | float | 减:利息支出 |
| `comm_exp` | float | 减:手续费及佣金支出 |
| `biz_tax_surchg` | float | 减:营业税金及附加 |
| `sell_exp` | float | 减:销售费用 |
| `admin_exp` | float | 减:管理费用 |
| `fin_exp` | float | 减:财务费用 |
| `assets_impair_loss` | float | 减:资产减值损失 |
| `prem_refund` | float | 退保金 |
| `compens_payout` | float | 赔付总支出 |
| `reser_insur_liab` | float | 提取保险责任准备金 |
| `div_payt` | float | 保户红利支出 |
| `reins_exp` | float | 分保费用 |
| `oper_exp` | float | 营业支出 |
| `compens_payout_refu` | float | 减:摊回赔付支出 |
| `insur_reser_refu` | float | 减:摊回保险责任准备金 |
| `reins_cost_refund` | float | 减:摊回分保费用 |
| `other_bus_cost` | float | 其他业务成本 |
| `operate_profit` | float | 营业利润 |
| `non_oper_income` | float | 加:营业外收入 |
| `non_oper_exp` | float | 减:营业外支出 |
| `nca_disploss` | float | 其中:减:非流动资产处置净损失 |
| `total_profit` | float | 利润总额 |
| `income_tax` | float | 所得税费用 |
| `n_income` | float | 净利润(含少数股东损益) |
| `n_income_attr_p` | float | 净利润(不含少数股东损益) |
| `minority_gain` | float | 少数股东损益 |
| `oth_compr_income` | float | 其他综合收益 |
| `t_compr_income` | float | 综合收益总额 |
| `compr_inc_attr_p` | float | 归属于母公司(或股东)的综合收益总额 |
| `compr_inc_attr_m_s` | float | 归属于少数股东的综合收益总额 |
| `ebit` | float | 息税前利润 |
| `ebitda` | float | 息税折旧摊销前利润 |
| `insurance_exp` | float | 保险业务支出 |
| `undist_profit` | float | 年初未分配利润 |
| `distable_profit` | float | 可分配利润 |
| `rd_exp` | float | 研发费用 |
| `fin_exp_int_exp` | float | 财务费用:利息费用 |
| `fin_exp_int_inc` | float | 财务费用:利息收入 |
| `transfer_surplus_rese` | float | 盈余公积转入 |
| `transfer_housing_imprest` | float | 住房周转金转入 |
| `transfer_oth` | float | 其他转入 |
| `adj_lossgain` | float | 调整以前年度损益 |
| `withdra_legal_surplus` | float | 提取法定盈余公积 |
| `withdra_legal_pubfund` | float | 提取法定公益金 |
| `withdra_biz_devfund` | float | 提取企业发展基金 |
| `withdra_rese_fund` | float | 提取储备基金 |
| `withdra_oth_ersu` | float | 提取任意盈余公积金 |
| `workers_welfare` | float | 职工奖金福利 |
| `distr_profit_shrhder` | float | 可供股东分配的利润 |
| `prfshare_payable_dvd` | float | 应付优先股股利 |
| `comshare_payable_dvd` | float | 应付普通股股利 |
| `capit_comstock_div` | float | 转作股本的普通股股利 |
| `net_after_nr_lp_correct` | float | 扣除非经常性损益后的净利润（更正前） |
| `credit_impa_loss` | float | 信用减值损失 |
| `net_expo_hedging_benefits` | float | 净敞口套期收益 |
| `oth_impair_loss_assets` | float | 其他资产减值损失 |
| `total_opcost` | float | 营业总成本（二） |
| `amodcost_fin_assets` | float | 以摊余成本计量的金融资产终止确认收益 |
| `oth_income` | float | 其他收益 |
| `asset_disp_income` | float | 资产处置收益 |
| `continued_net_profit` | float | 持续经营净利润 |
| `end_net_profit` | float | 终止经营净利润 |
| `update_flag` | str | 更新标识 |

## balancesheet · 资产负债表

可查询：True；字段数：158。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS股票代码 |
| `ann_date` | str | 公告日期 |
| `f_ann_date` | str | 实际公告日期 |
| `end_date` | str | 报告期 |
| `report_type` | str | 报表类型 |
| `comp_type` | str | 公司类型(1一般工商业2银行3保险4证券7多元金融) |
| `end_type` | str | 报告期类型 |
| `total_share` | float | 期末总股本（股） |
| `cap_rese` | float | 资本公积金 |
| `undistr_porfit` | float | 未分配利润 |
| `surplus_rese` | float | 盈余公积金 |
| `special_rese` | float | 专项储备 |
| `money_cap` | float | 货币资金 |
| `trad_asset` | float | 交易性金融资产 |
| `notes_receiv` | float | 应收票据 |
| `accounts_receiv` | float | 应收账款 |
| `oth_receiv` | float | 其他应收款 |
| `prepayment` | float | 预付款项 |
| `div_receiv` | float | 应收股利 |
| `int_receiv` | float | 应收利息 |
| `inventories` | float | 存货 |
| `amor_exp` | float | 待摊费用 |
| `nca_within_1y` | float | 一年内到期的非流动资产 |
| `sett_rsrv` | float | 结算备付金 |
| `loanto_oth_bank_fi` | float | 拆出资金 |
| `premium_receiv` | float | 应收保费 |
| `reinsur_receiv` | float | 应收分保账款 |
| `reinsur_res_receiv` | float | 应收分保合同准备金 |
| `pur_resale_fa` | float | 买入返售金融资产 |
| `oth_cur_assets` | float | 其他流动资产 |
| `total_cur_assets` | float | 流动资产合计 |
| `fa_avail_for_sale` | float | 可供出售金融资产 |
| `htm_invest` | float | 持有至到期投资 |
| `lt_eqt_invest` | float | 长期股权投资 |
| `invest_real_estate` | float | 投资性房地产 |
| `time_deposits` | float | 定期存款 |
| `oth_assets` | float | 其他资产 |
| `lt_rec` | float | 长期应收款 |
| `fix_assets` | float | 固定资产 |
| `cip` | float | 在建工程 |
| `const_materials` | float | 工程物资 |
| `fixed_assets_disp` | float | 固定资产清理 |
| `produc_bio_assets` | float | 生产性生物资产 |
| `oil_and_gas_assets` | float | 油气资产 |
| `intan_assets` | float | 无形资产 |
| `r_and_d` | float | 研发支出 |
| `goodwill` | float | 商誉 |
| `lt_amor_exp` | float | 长期待摊费用 |
| `defer_tax_assets` | float | 递延所得税资产 |
| `decr_in_disbur` | float | 发放贷款及垫款 |
| `oth_nca` | float | 其他非流动资产 |
| `total_nca` | float | 非流动资产合计 |
| `cash_reser_cb` | float | 现金及存放中央银行款项 |
| `depos_in_oth_bfi` | float | 存放同业和其它金融机构款项 |
| `prec_metals` | float | 贵金属 |
| `deriv_assets` | float | 衍生金融资产 |
| `rr_reins_une_prem` | float | 应收分保未到期责任准备金 |
| `rr_reins_outstd_cla` | float | 应收分保未决赔款准备金 |
| `rr_reins_lins_liab` | float | 应收分保寿险责任准备金 |
| `rr_reins_lthins_liab` | float | 应收分保长期健康险责任准备金 |
| `refund_depos` | float | 存出保证金 |
| `ph_pledge_loans` | float | 保户质押贷款 |
| `refund_cap_depos` | float | 存出资本保证金 |
| `indep_acct_assets` | float | 独立账户资产 |
| `client_depos` | float | 其中：客户资金存款 |
| `client_prov` | float | 其中：客户备付金 |
| `transac_seat_fee` | float | 其中:交易席位费 |
| `invest_as_receiv` | float | 应收款项类投资 |
| `total_assets` | float | 资产总计 |
| `lt_borr` | float | 长期借款 |
| `st_borr` | float | 短期借款 |
| `cb_borr` | float | 向中央银行借款 |
| `depos_ib_deposits` | float | 吸收存款及同业存放 |
| `loan_oth_bank` | float | 拆入资金 |
| `trading_fl` | float | 交易性金融负债 |
| `notes_payable` | float | 应付票据 |
| `acct_payable` | float | 应付账款 |
| `adv_receipts` | float | 预收款项 |
| `sold_for_repur_fa` | float | 卖出回购金融资产款 |
| `comm_payable` | float | 应付手续费及佣金 |
| `payroll_payable` | float | 应付职工薪酬 |
| `taxes_payable` | float | 应交税费 |
| `int_payable` | float | 应付利息 |
| `div_payable` | float | 应付股利 |
| `oth_payable` | float | 其他应付款 |
| `acc_exp` | float | 预提费用 |
| `deferred_inc` | float | 递延收益 |
| `st_bonds_payable` | float | 应付短期债券 |
| `payable_to_reinsurer` | float | 应付分保账款 |
| `rsrv_insur_cont` | float | 保险合同准备金 |
| `acting_trading_sec` | float | 代理买卖证券款 |
| `acting_uw_sec` | float | 代理承销证券款 |
| `non_cur_liab_due_1y` | float | 一年内到期的非流动负债 |
| `oth_cur_liab` | float | 其他流动负债 |
| `total_cur_liab` | float | 流动负债合计 |
| `bond_payable` | float | 应付债券 |
| `lt_payable` | float | 长期应付款 |
| `specific_payables` | float | 专项应付款 |
| `estimated_liab` | float | 预计负债 |
| `defer_tax_liab` | float | 递延所得税负债 |
| `defer_inc_non_cur_liab` | float | 递延收益-非流动负债 |
| `oth_ncl` | float | 其他非流动负债 |
| `total_ncl` | float | 非流动负债合计 |
| `depos_oth_bfi` | float | 同业和其它金融机构存放款项 |
| `deriv_liab` | float | 衍生金融负债 |
| `depos` | float | 吸收存款 |
| `agency_bus_liab` | float | 代理业务负债 |
| `oth_liab` | float | 其他负债 |
| `prem_receiv_adva` | float | 预收保费 |
| `depos_received` | float | 存入保证金 |
| `ph_invest` | float | 保户储金及投资款 |
| `reser_une_prem` | float | 未到期责任准备金 |
| `reser_outstd_claims` | float | 未决赔款准备金 |
| `reser_lins_liab` | float | 寿险责任准备金 |
| `reser_lthins_liab` | float | 长期健康险责任准备金 |
| `indept_acc_liab` | float | 独立账户负债 |
| `pledge_borr` | float | 其中:质押借款 |
| `indem_payable` | float | 应付赔付款 |
| `policy_div_payable` | float | 应付保单红利 |
| `total_liab` | float | 负债合计 |
| `treasury_share` | float | 减:库存股 |
| `ordin_risk_reser` | float | 一般风险准备 |
| `forex_differ` | float | 外币报表折算差额 |
| `invest_loss_unconf` | float | 未确认的投资损失 |
| `minority_int` | float | 少数股东权益 |
| `total_hldr_eqy_exc_min_int` | float | 股东权益合计(不含少数股东权益) |
| `total_hldr_eqy_inc_min_int` | float | 股东权益合计(含少数股东权益) |
| `total_liab_hldr_eqy` | float | 负债及股东权益总计 |
| `lt_payroll_payable` | float | 长期应付职工薪酬 |
| `oth_comp_income` | float | 其他综合收益 |
| `oth_eqt_tools` | float | 其他权益工具 |
| `oth_eqt_tools_p_shr` | float | 其他权益工具(优先股) |
| `lending_funds` | float | 融出资金 |
| `acc_receivable` | float | 应收款项 |
| `st_fin_payable` | float | 应付短期融资款 |
| `payables` | float | 应付款项 |
| `hfs_assets` | float | 持有待售的资产 |
| `hfs_sales` | float | 持有待售的负债 |
| `cost_fin_assets` | float | 以摊余成本计量的金融资产 |
| `fair_value_fin_assets` | float | 以公允价值计量且其变动计入其他综合收益的金融资产 |
| `cip_total` | float | 在建工程(合计)(元) |
| `oth_pay_total` | float | 其他应付款(合计)(元) |
| `long_pay_total` | float | 长期应付款(合计)(元) |
| `debt_invest` | float | 债权投资(元) |
| `oth_debt_invest` | float | 其他债权投资(元) |
| `oth_eq_invest` | float | 其他权益工具投资(元) |
| `oth_illiq_fin_assets` | float | 其他非流动金融资产(元) |
| `oth_eq_ppbond` | float | 其他权益工具:永续债(元) |
| `receiv_financing` | float | 应收款项融资 |
| `use_right_assets` | float | 使用权资产 |
| `lease_liab` | float | 租赁负债 |
| `contract_assets` | float | 合同资产 |
| `contract_liab` | float | 合同负债 |
| `accounts_receiv_bill` | float | 应收票据及应收账款 |
| `accounts_pay` | float | 应付票据及应付账款 |
| `oth_rcv_total` | float | 其他应收款(合计)（元） |
| `fix_assets_total` | float | 固定资产(合计)(元) |
| `update_flag` | str | 更新标识 |

## cashflow · 现金流量表

可查询：True；字段数：97。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS股票代码 |
| `ann_date` | str | 公告日期 |
| `f_ann_date` | str | 实际公告日期 |
| `end_date` | str | 报告期 |
| `comp_type` | str | 公司类型(1一般工商业2银行3保险4证券7多元金融) |
| `report_type` | str | 报表类型 |
| `end_type` | str | 报告期类型 |
| `net_profit` | float | 净利润 |
| `finan_exp` | float | 财务费用 |
| `c_fr_sale_sg` | float | 销售商品、提供劳务收到的现金 |
| `recp_tax_rends` | float | 收到的税费返还 |
| `n_depos_incr_fi` | float | 客户存款和同业存放款项净增加额 |
| `n_incr_loans_cb` | float | 向中央银行借款净增加额 |
| `n_inc_borr_oth_fi` | float | 向其他金融机构拆入资金净增加额 |
| `prem_fr_orig_contr` | float | 收到原保险合同保费取得的现金 |
| `n_incr_insured_dep` | float | 保户储金净增加额 |
| `n_reinsur_prem` | float | 收到再保业务现金净额 |
| `n_incr_disp_tfa` | float | 处置交易性金融资产净增加额 |
| `ifc_cash_incr` | float | 收取利息和手续费净增加额 |
| `n_incr_disp_faas` | float | 处置可供出售金融资产净增加额 |
| `n_incr_loans_oth_bank` | float | 拆入资金净增加额 |
| `n_cap_incr_repur` | float | 回购业务资金净增加额 |
| `c_fr_oth_operate_a` | float | 收到其他与经营活动有关的现金 |
| `c_inf_fr_operate_a` | float | 经营活动现金流入小计 |
| `c_paid_goods_s` | float | 购买商品、接受劳务支付的现金 |
| `c_paid_to_for_empl` | float | 支付给职工以及为职工支付的现金 |
| `c_paid_for_taxes` | float | 支付的各项税费 |
| `n_incr_clt_loan_adv` | float | 客户贷款及垫款净增加额 |
| `n_incr_dep_cbob` | float | 存放央行和同业款项净增加额 |
| `c_pay_claims_orig_inco` | float | 支付原保险合同赔付款项的现金 |
| `pay_handling_chrg` | float | 支付手续费的现金 |
| `pay_comm_insur_plcy` | float | 支付保单红利的现金 |
| `oth_cash_pay_oper_act` | float | 支付其他与经营活动有关的现金 |
| `st_cash_out_act` | float | 经营活动现金流出小计 |
| `n_cashflow_act` | float | 经营活动产生的现金流量净额 |
| `oth_recp_ral_inv_act` | float | 收到其他与投资活动有关的现金 |
| `c_disp_withdrwl_invest` | float | 收回投资收到的现金 |
| `c_recp_return_invest` | float | 取得投资收益收到的现金 |
| `n_recp_disp_fiolta` | float | 处置固定资产、无形资产和其他长期资产收回的现金净额 |
| `n_recp_disp_sobu` | float | 处置子公司及其他营业单位收到的现金净额 |
| `stot_inflows_inv_act` | float | 投资活动现金流入小计 |
| `c_pay_acq_const_fiolta` | float | 购建固定资产、无形资产和其他长期资产支付的现金 |
| `c_paid_invest` | float | 投资支付的现金 |
| `n_disp_subs_oth_biz` | float | 取得子公司及其他营业单位支付的现金净额 |
| `oth_pay_ral_inv_act` | float | 支付其他与投资活动有关的现金 |
| `n_incr_pledge_loan` | float | 质押贷款净增加额 |
| `stot_out_inv_act` | float | 投资活动现金流出小计 |
| `n_cashflow_inv_act` | float | 投资活动产生的现金流量净额 |
| `c_recp_borrow` | float | 取得借款收到的现金 |
| `proc_issue_bonds` | float | 发行债券收到的现金 |
| `oth_cash_recp_ral_fnc_act` | float | 收到其他与筹资活动有关的现金 |
| `stot_cash_in_fnc_act` | float | 筹资活动现金流入小计 |
| `free_cashflow` | float | 企业自由现金流量 |
| `c_prepay_amt_borr` | float | 偿还债务支付的现金 |
| `c_pay_dist_dpcp_int_exp` | float | 分配股利、利润或偿付利息支付的现金 |
| `incl_dvd_profit_paid_sc_ms` | float | 其中:子公司支付给少数股东的股利、利润 |
| `oth_cashpay_ral_fnc_act` | float | 支付其他与筹资活动有关的现金 |
| `stot_cashout_fnc_act` | float | 筹资活动现金流出小计 |
| `n_cash_flows_fnc_act` | float | 筹资活动产生的现金流量净额 |
| `eff_fx_flu_cash` | float | 汇率变动对现金的影响 |
| `n_incr_cash_cash_equ` | float | 现金及现金等价物净增加额 |
| `c_cash_equ_beg_period` | float | 期初现金及现金等价物余额 |
| `c_cash_equ_end_period` | float | 期末现金及现金等价物余额 |
| `c_recp_cap_contrib` | float | 吸收投资收到的现金 |
| `incl_cash_rec_saims` | float | 其中:子公司吸收少数股东投资收到的现金 |
| `uncon_invest_loss` | float | 未确认投资损失 |
| `prov_depr_assets` | float | 加:资产减值准备 |
| `depr_fa_coga_dpba` | float | 固定资产折旧、油气资产折耗、生产性生物资产折旧 |
| `amort_intang_assets` | float | 无形资产摊销 |
| `lt_amort_deferred_exp` | float | 长期待摊费用摊销 |
| `decr_deferred_exp` | float | 待摊费用减少 |
| `incr_acc_exp` | float | 预提费用增加 |
| `loss_disp_fiolta` | float | 处置固定、无形资产和其他长期资产的损失 |
| `loss_scr_fa` | float | 固定资产报废损失 |
| `loss_fv_chg` | float | 公允价值变动损失 |
| `invest_loss` | float | 投资损失 |
| `decr_def_inc_tax_assets` | float | 递延所得税资产减少 |
| `incr_def_inc_tax_liab` | float | 递延所得税负债增加 |
| `decr_inventories` | float | 存货的减少 |
| `decr_oper_payable` | float | 经营性应收项目的减少 |
| `incr_oper_payable` | float | 经营性应付项目的增加 |
| `others` | float | 其他 |
| `im_net_cashflow_oper_act` | float | 经营活动产生的现金流量净额(间接法) |
| `conv_debt_into_cap` | float | 债务转为资本 |
| `conv_copbonds_due_within_1y` | float | 一年内到期的可转换公司债券 |
| `fa_fnc_leases` | float | 融资租入固定资产 |
| `im_n_incr_cash_equ` | float | 现金及现金等价物净增加额(间接法) |
| `net_dism_capital_add` | float | 拆出资金净增加额 |
| `net_cash_rece_sec` | float | 代理买卖证券收到的现金净额(元) |
| `credit_impa_loss` | float | 信用减值损失 |
| `use_right_asset_dep` | float | 使用权资产折旧 |
| `oth_loss_asset` | float | 其他资产减值损失 |
| `end_bal_cash` | float | 现金的期末余额 |
| `beg_bal_cash` | float | 减:现金的期初余额 |
| `end_bal_cash_equ` | float | 加:现金等价物的期末余额 |
| `beg_bal_cash_equ` | float | 减:现金等价物的期初余额 |
| `update_flag` | str | 更新标志(1最新） |

## forecast · 业绩预告

可查询：True；字段数：12。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS股票代码 |
| `ann_date` | str | 公告日期 |
| `end_date` | str | 报告期 |
| `type` | str | 业绩预告类型(预增/预减/扭亏/首亏/续亏/续盈/略增/略减) |
| `p_change_min` | float | 预告净利润变动幅度下限（%） |
| `p_change_max` | float | 预告净利润变动幅度上限（%） |
| `net_profit_min` | float | 预告净利润下限（万元） |
| `net_profit_max` | float | 预告净利润上限（万元） |
| `last_parent_net` | float | 上年同期归属母公司净利润 |
| `first_ann_date` | str | 首次公告日 |
| `summary` | str | 业绩预告摘要 |
| `change_reason` | str | 业绩变动原因 |

## express · 业绩快报

可查询：True；字段数：32。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS股票代码 |
| `ann_date` | str | 公告日期 |
| `end_date` | str | 报告期 |
| `revenue` | float | 营业收入(元) |
| `operate_profit` | float | 营业利润(元) |
| `total_profit` | float | 利润总额(元) |
| `n_income` | float | 净利润(元) |
| `total_assets` | float | 总资产(元) |
| `total_hldr_eqy_exc_min_int` | float | 股东权益合计(不含少数股东权益)(元) |
| `diluted_eps` | float | 每股收益(摊薄)(元) |
| `diluted_roe` | float | 净资产收益率(摊薄)(%) |
| `yoy_net_profit` | float | 去年同期修正后净利润 |
| `bps` | float | 每股净资产 |
| `yoy_sales` | float | 同比增长率:营业收入 |
| `yoy_op` | float | 同比增长率:营业利润 |
| `yoy_tp` | float | 同比增长率:利润总额 |
| `yoy_dedu_np` | float | 同比增长率:归属母公司股东的净利润 |
| `yoy_eps` | float | 同比增长率:基本每股收益 |
| `yoy_roe` | float | 同比增减:加权平均净资产收益率 |
| `growth_assets` | float | 比年初增长率:总资产 |
| `yoy_equity` | float | 比年初增长率:归属母公司的股东权益 |
| `growth_bps` | float | 比年初增长率:归属于母公司股东的每股净资产 |
| `or_last_year` | float | 去年同期营业收入 |
| `op_last_year` | float | 去年同期营业利润 |
| `tp_last_year` | float | 去年同期利润总额 |
| `np_last_year` | float | 去年同期净利润 |
| `eps_last_year` | float | 去年同期每股收益 |
| `open_net_assets` | float | 期初净资产 |
| `open_bps` | float | 期初每股净资产 |
| `perf_summary` | str | 业绩简要说明 |
| `is_audit` | int | 是否审计： 1是 0否 |
| `remark` | str | 备注 |

## dividend · 分红送股数据

可查询：True；字段数：16。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `end_date` | str | 分红年度 |
| `ann_date` | str | 公告日(预案，决案) |
| `div_proc` | str | 实施进度 |
| `stk_div` | float | 每股送转 |
| `stk_bo_rate` | float | 每股送股比例（股） |
| `stk_co_rate` | float | 每股转增比例（股） |
| `cash_div` | float | 每股分红（税后）（元） |
| `cash_div_tax` | float | 每股分红（税前）（元） |
| `record_date` | str | 股权登记日 |
| `ex_date` | str | 除权除息日 |
| `pay_date` | str | 派息日 |
| `div_listdate` | str | 红股上市日 |
| `imp_ann_date` | str | 实施公告日 |
| `base_date` | str | 基准日 |
| `base_share` | float | 基准股本（万） |

## fina_indicator · 财务指标数据

可查询：True；字段数：167。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `ann_date` | str | 公告日期 |
| `end_date` | str | 报告期 |
| `eps` | float | 基本每股收益 |
| `dt_eps` | float | 稀释每股收益 |
| `total_revenue_ps` | float | 每股营业总收入 |
| `revenue_ps` | float | 每股营业收入 |
| `capital_rese_ps` | float | 每股资本公积 |
| `surplus_rese_ps` | float | 每股盈余公积 |
| `undist_profit_ps` | float | 每股未分配利润 |
| `extra_item` | float | 非经常性损益 |
| `profit_dedt` | float | 扣除非经常性损益后的净利润（扣非净利润） |
| `gross_margin` | float | 毛利 |
| `current_ratio` | float | 流动比率 |
| `quick_ratio` | float | 速动比率 |
| `cash_ratio` | float | 保守速动比率 |
| `invturn_days` | float | 存货周转天数 |
| `arturn_days` | float | 应收账款周转天数 |
| `inv_turn` | float | 存货周转率 |
| `ar_turn` | float | 应收账款周转率 |
| `ca_turn` | float | 流动资产周转率 |
| `fa_turn` | float | 固定资产周转率 |
| `assets_turn` | float | 总资产周转率 |
| `op_income` | float | 经营活动净收益 |
| `valuechange_income` | float | 价值变动净收益 |
| `interst_income` | float | 利息费用 |
| `daa` | float | 折旧与摊销 |
| `ebit` | float | 息税前利润 |
| `ebitda` | float | 息税折旧摊销前利润 |
| `fcff` | float | 企业自由现金流量 |
| `fcfe` | float | 股权自由现金流量 |
| `current_exint` | float | 无息流动负债 |
| `noncurrent_exint` | float | 无息非流动负债 |
| `interestdebt` | float | 带息债务 |
| `netdebt` | float | 净债务 |
| `tangible_asset` | float | 有形资产 |
| `working_capital` | float | 营运资金 |
| `networking_capital` | float | 营运流动资本 |
| `invest_capital` | float | 全部投入资本 |
| `retained_earnings` | float | 留存收益 |
| `diluted2_eps` | float | 期末摊薄每股收益 |
| `bps` | float | 每股净资产 |
| `ocfps` | float | 每股经营活动产生的现金流量净额 |
| `retainedps` | float | 每股留存收益 |
| `cfps` | float | 每股现金流量净额 |
| `ebit_ps` | float | 每股息税前利润 |
| `fcff_ps` | float | 每股企业自由现金流量 |
| `fcfe_ps` | float | 每股股东自由现金流量 |
| `netprofit_margin` | float | 销售净利率 |
| `grossprofit_margin` | float | 销售毛利率 |
| `cogs_of_sales` | float | 销售成本率 |
| `expense_of_sales` | float | 销售期间费用率 |
| `profit_to_gr` | float | 净利润/营业总收入 |
| `saleexp_to_gr` | float | 销售费用/营业总收入 |
| `adminexp_of_gr` | float | 管理费用/营业总收入 |
| `finaexp_of_gr` | float | 财务费用/营业总收入 |
| `impai_ttm` | float | 资产减值损失/营业总收入 |
| `gc_of_gr` | float | 营业总成本/营业总收入 |
| `op_of_gr` | float | 营业利润/营业总收入 |
| `ebit_of_gr` | float | 息税前利润/营业总收入 |
| `roe` | float | 净资产收益率 |
| `roe_waa` | float | 加权平均净资产收益率 |
| `roe_dt` | float | 净资产收益率(扣除非经常损益) |
| `roa` | float | 总资产报酬率 |
| `npta` | float | 总资产净利润 |
| `roic` | float | 投入资本回报率 |
| `roe_yearly` | float | 年化净资产收益率 |
| `roa2_yearly` | float | 年化总资产报酬率 |
| `roe_avg` | float | 平均净资产收益率(增发条件) |
| `opincome_of_ebt` | float | 经营活动净收益/利润总额 |
| `investincome_of_ebt` | float | 价值变动净收益/利润总额 |
| `n_op_profit_of_ebt` | float | 营业外收支净额/利润总额 |
| `tax_to_ebt` | float | 所得税/利润总额 |
| `dtprofit_to_profit` | float | 扣除非经常损益后的净利润/净利润 |
| `salescash_to_or` | float | 销售商品提供劳务收到的现金/营业收入 |
| `ocf_to_or` | float | 经营活动产生的现金流量净额/营业收入 |
| `ocf_to_opincome` | float | 经营活动产生的现金流量净额/经营活动净收益 |
| `capitalized_to_da` | float | 资本支出/折旧和摊销 |
| `debt_to_assets` | float | 资产负债率 |
| `assets_to_eqt` | float | 权益乘数 |
| `dp_assets_to_eqt` | float | 权益乘数(杜邦分析) |
| `ca_to_assets` | float | 流动资产/总资产 |
| `nca_to_assets` | float | 非流动资产/总资产 |
| `tbassets_to_totalassets` | float | 有形资产/总资产 |
| `int_to_talcap` | float | 带息债务/全部投入资本 |
| `eqt_to_talcapital` | float | 归属于母公司的股东权益/全部投入资本 |
| `currentdebt_to_debt` | float | 流动负债/负债合计 |
| `longdeb_to_debt` | float | 非流动负债/负债合计 |
| `ocf_to_shortdebt` | float | 经营活动产生的现金流量净额/流动负债 |
| `debt_to_eqt` | float | 产权比率 |
| `eqt_to_debt` | float | 归属于母公司的股东权益/负债合计 |
| `eqt_to_interestdebt` | float | 归属于母公司的股东权益/带息债务 |
| `tangibleasset_to_debt` | float | 有形资产/负债合计 |
| `tangasset_to_intdebt` | float | 有形资产/带息债务 |
| `tangibleasset_to_netdebt` | float | 有形资产/净债务 |
| `ocf_to_debt` | float | 经营活动产生的现金流量净额/负债合计 |
| `ocf_to_interestdebt` | float | 经营活动产生的现金流量净额/带息债务 |
| `ocf_to_netdebt` | float | 经营活动产生的现金流量净额/净债务 |
| `ebit_to_interest` | float | 已获利息倍数(EBIT/利息费用) |
| `longdebt_to_workingcapital` | float | 长期债务与营运资金比率 |
| `ebitda_to_debt` | float | 息税折旧摊销前利润/负债合计 |
| `turn_days` | float | 营业周期 |
| `roa_yearly` | float | 年化总资产净利率 |
| `roa_dp` | float | 总资产净利率(杜邦分析) |
| `fixed_assets` | float | 固定资产合计 |
| `profit_prefin_exp` | float | 扣除财务费用前营业利润 |
| `non_op_profit` | float | 非营业利润 |
| `op_to_ebt` | float | 营业利润／利润总额 |
| `nop_to_ebt` | float | 非营业利润／利润总额 |
| `ocf_to_profit` | float | 经营活动产生的现金流量净额／营业利润 |
| `cash_to_liqdebt` | float | 货币资金／流动负债 |
| `cash_to_liqdebt_withinterest` | float | 货币资金／带息流动负债 |
| `op_to_liqdebt` | float | 营业利润／流动负债 |
| `op_to_debt` | float | 营业利润／负债合计 |
| `roic_yearly` | float | 年化投入资本回报率 |
| `total_fa_trun` | float | 固定资产合计周转率 |
| `profit_to_op` | float | 利润总额／营业收入 |
| `q_opincome` | float | 经营活动单季度净收益 |
| `q_investincome` | float | 价值变动单季度净收益 |
| `q_dtprofit` | float | 扣除非经常损益后的单季度净利润 |
| `q_eps` | float | 每股收益(单季度) |
| `q_netprofit_margin` | float | 销售净利率(单季度) |
| `q_gsprofit_margin` | float | 销售毛利率(单季度) |
| `q_exp_to_sales` | float | 销售期间费用率(单季度) |
| `q_profit_to_gr` | float | 净利润／营业总收入(单季度) |
| `q_saleexp_to_gr` | float | 销售费用／营业总收入 (单季度) |
| `q_adminexp_to_gr` | float | 管理费用／营业总收入 (单季度) |
| `q_finaexp_to_gr` | float | 财务费用／营业总收入 (单季度) |
| `q_impair_to_gr_ttm` | float | 资产减值损失／营业总收入(单季度) |
| `q_gc_to_gr` | float | 营业总成本／营业总收入 (单季度) |
| `q_op_to_gr` | float | 营业利润／营业总收入(单季度) |
| `q_roe` | float | 净资产收益率(单季度) |
| `q_dt_roe` | float | 净资产单季度收益率(扣除非经常损益) |
| `q_npta` | float | 总资产净利润(单季度) |
| `q_opincome_to_ebt` | float | 经营活动净收益／利润总额(单季度) |
| `q_investincome_to_ebt` | float | 价值变动净收益／利润总额(单季度) |
| `q_dtprofit_to_profit` | float | 扣除非经常损益后的净利润／净利润(单季度) |
| `q_salescash_to_or` | float | 销售商品提供劳务收到的现金／营业收入(单季度) |
| `q_ocf_to_sales` | float | 经营活动产生的现金流量净额／营业收入(单季度) |
| `q_ocf_to_or` | float | 经营活动产生的现金流量净额／经营活动净收益(单季度) |
| `basic_eps_yoy` | float | 基本每股收益同比增长率(%) |
| `dt_eps_yoy` | float | 稀释每股收益同比增长率(%) |
| `cfps_yoy` | float | 每股经营活动产生的现金流量净额同比增长率(%) |
| `op_yoy` | float | 营业利润同比增长率(%) |
| `ebt_yoy` | float | 利润总额同比增长率(%) |
| `netprofit_yoy` | float | 归属母公司股东的净利润同比增长率(%) |
| `dt_netprofit_yoy` | float | 归属母公司股东的净利润-扣除非经常损益同比增长率(%) |
| `ocf_yoy` | float | 经营活动产生的现金流量净额同比增长率(%) |
| `roe_yoy` | float | 净资产收益率(摊薄)同比增长率(%) |
| `bps_yoy` | float | 每股净资产相对年初增长率(%) |
| `assets_yoy` | float | 资产总计相对年初增长率(%) |
| `eqt_yoy` | float | 归属母公司的股东权益相对年初增长率(%) |
| `tr_yoy` | float | 营业总收入同比增长率(%) |
| `or_yoy` | float | 营业收入同比增长率(%) |
| `q_gr_yoy` | float | 营业总收入同比增长率(%)(单季度) |
| `q_gr_qoq` | float | 营业总收入环比增长率(%)(单季度) |
| `q_sales_yoy` | float | 营业收入同比增长率(%)(单季度) |
| `q_sales_qoq` | float | 营业收入环比增长率(%)(单季度) |
| `q_op_yoy` | float | 营业利润同比增长率(%)(单季度) |
| `q_op_qoq` | float | 营业利润环比增长率(%)(单季度) |
| `q_profit_yoy` | float | 净利润同比增长率(%)(单季度) |
| `q_profit_qoq` | float | 净利润环比增长率(%)(单季度) |
| `q_netprofit_yoy` | float | 归属母公司股东的净利润同比增长率(%)(单季度) |
| `q_netprofit_qoq` | float | 归属母公司股东的净利润环比增长率(%)(单季度) |
| `equity_yoy` | float | 净资产同比增长率 |
| `rd_exp` | float | 研发投入合计 |
| `update_flag` | str | 更新标识 |

## fina_audit · 财务审计意见

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS股票代码 |
| `ann_date` | str | 公告日期 |
| `end_date` | str | 报告期 |
| `audit_result` | str | 审计结果 |
| `audit_fees` | float | 审计总费用（元） |
| `audit_agency` | str | 会计事务所 |
| `audit_sign` | str | 签字会计师 |

## fina_mainbz · 主营业务构成

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `end_date` | str | 报告期 |
| `bz_item` | str | 主营业务来源 |
| `bz_code` | str | 主营业务来源类型（P-按产品 D-按地区 I-按行业） |
| `bz_sales` | float | 主营业务收入(元) |
| `bz_profit` | float | 主营业务利润(元) |
| `bz_cost` | float | 主营业务成本(元) |
| `curr_type` | str | 货币代码（CNY） |
| `update_flag` | str | 是否更新 |

## disclosure_date · 财报披露日期表

可查询：True；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `ann_date` | str | 最新披露公告日 |
| `end_date` | str | 报告期 |
| `pre_date` | str | 预计披露日期 |
| `actual_date` | str | 实际披露日期 |
| `modify_date` | str | 披露日期修正记录 |

## doc_17 · 参考数据

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## stk_shock · 个股异常波动

可查询：True；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 公告日期 |
| `name` | str | 股票名称 |
| `trade_market` | str | 交易所 |
| `reason` | str | 异常说明 |
| `period` | str | 异常期间 |

## stk_high_shock · 个股严重异常波动

可查询：True；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 公告日期 |
| `name` | str | 股票名称 |
| `trade_market` | str | 交易所 |
| `reason` | str | 异常说明 |
| `period` | str | 异常期间 |

## stk_alert · 交易所重点提示证券

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `name` | str | 股票名称 |
| `start_date` | str | 交易所重点提示起始日期 |
| `end_date` | str | 交易所重点提示参考截至日期 |
| `type` | str | 提示类型 |

## top10_holders · 前十大股东

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS股票代码 |
| `ann_date` | str | 公告日期 |
| `end_date` | str | 报告期 |
| `holder_name` | str | 股东名称 |
| `hold_amount` | float | 持有数量（股） |
| `hold_ratio` | float | 占总股本比例(%) |
| `hold_float_ratio` | float | 占流通股本比例(%) |
| `hold_change` | float | 持股变动 |
| `holder_type` | str | 股东类型 |

## top10_floatholders · 前十大流通股东

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS股票代码 |
| `ann_date` | str | 公告日期 |
| `end_date` | str | 报告期 |
| `holder_name` | str | 股东名称 |
| `hold_amount` | float | 持有数量（股） |
| `hold_ratio` | float | 占总股本比例(%) |
| `hold_float_ratio` | float | 占流通股本比例(%) |
| `hold_change` | float | 持股变动（0表示不变，空值表示 新进） |
| `holder_type` | str | 股东类型 |

## pledge_stat · 股权质押统计数据

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `end_date` | str | 截止日期 |
| `pledge_count` | int | 质押次数 |
| `unrest_pledge` | float | 无限售股质押数量（万） |
| `rest_pledge` | float | 限售股份质押数量（万） |
| `total_share` | float | 总股本（万股） |
| `pledge_ratio` | float | 质押比例（%） |

## pledge_detail · 股权质押明细数据

可查询：True；字段数：14。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS股票代码 |
| `ann_date` | str | 公告日期 |
| `holder_name` | str | 股东名称 |
| `pledge_amount` | float | 质押数量（万股） |
| `start_date` | str | 质押开始日期 |
| `end_date` | str | 质押结束日期 |
| `is_release` | str | 是否已解押 |
| `release_date` | str | 解押日期 |
| `pledgor` | str | 质押方 |
| `holding_amount` | float | 持股总数（万股） |
| `pledged_amount` | float | 质押总数（万股） |
| `p_total_ratio` | float | 本次质押占总股本比例 |
| `h_total_ratio` | float | 持股总数占总股本比例 |
| `is_buyback` | str | 是否回购（0否 1是） |

## repurchase · 股票回购

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `ann_date` | str | 公告日期 |
| `end_date` | str | 截止日期 |
| `proc` | str | 进度 |
| `exp_date` | str | 过期日期 |
| `vol` | float | 回购数量 |
| `amount` | float | 回购金额 |
| `high_limit` | float | 回购最高价 |
| `low_limit` | float | 回购最低价 |

## share_float · 限售股解禁

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `ann_date` | str | 公告日期 |
| `float_date` | str | 解禁日期 |
| `float_share` | float | 流通股份(股) |
| `float_ratio` | float | 流通股份占总股本比率(%) |
| `holder_name` | str | 股东名称 |
| `share_type` | str | 股份类型 |

## block_trade · 大宗交易

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `trade_date` | str | 交易日历 |
| `price` | float | 成交价 |
| `vol` | float | 成交量（万股） |
| `amount` | float | 成交金额 |
| `buyer` | str | 买方营业部 |
| `seller` | str | 卖方营业部 |

## stk_account · 股票开户数据（停）

可查询：False；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 统计周期 |
| `weekly_new` | float | 本周新增（万） |
| `total` | float | 期末总账户数（万） |
| `weekly_hold` | float | 本周持仓账户数（万） |
| `weekly_trade` | float | 本周参与交易账户数（万） |

## stk_account_old · 股票开户数据（旧）

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 统计周期 |
| `new_sh` | int | 本周新增（上海，户） |
| `new_sz` | int | 本周新增（深圳，户） |
| `active_sh` | float | 期末有效账户（上海，万户） |
| `active_sz` | float | 期末有效账户（深圳，万户） |
| `total_sh` | float | 期末账户数（上海，万户） |
| `total_sz` | float | 期末账户数（深圳，万户） |
| `trade_sh` | float | 参与交易账户数（上海，万户） |
| `trade_sz` | float | 参与交易账户数（深圳，万户） |

## stk_holdernumber · 股东人数

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS股票代码 |
| `ann_date` | str | 公告日期 |
| `end_date` | str | 截止日期 |
| `holder_num` | int | 股东户数 |

## stk_holdertrade · 股东增减持

可查询：True；字段数：14。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `ann_date` | str | 公告日期 |
| `holder_name` | str | 股东名称 |
| `holder_type` | str | 股东类型G高管P个人C公司 |
| `in_de` | str | 类型IN增持DE减持 |
| `change_vol` | float | 变动数量 |
| `change_ratio` | float | 占流通比例（%） |
| `after_share` | float | 变动后持股 |
| `after_ratio` | float | 变动后占流通比例（%） |
| `avg_price` | float | 平均价格 |
| `total_share` | float | 持股总数 |
| `begin_date` | str | 增减持开始日期 |
| `close_date` | str | 增减持结束日期 |
| `cur_stage` | str | 进程(预案) |

## stk_seasoned · 股票增发

可查询：True；字段数：69。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `ann_date` | str | 公告日期 |
| `first_ann_date` | str | 首次发布公告日期 |
| `proj_info_source` | str | 信息来源 |
| `board_approval_dt` | str | 董事会审议通过并公告日期 |
| `sh_approval_dt` | str | 股东大会决议公告日期 |
| `sasac_approval_dt` | str | 国资委通过公告日 |
| `csrc_approval_dt` | str | 证监会批准公告日 |
| `fo_type` | str | 增发类别:公开;非公开 |
| `fo_stock_type` | str | 增发A股类型 |
| `cur_stage` | str | 进程:意向;董事会预案;监管审批;实施;终止 |
| `valid_st_dt` | str | 预案有效期起始日期 |
| `valid_end_dt` | str | 预案有效期截止日期 |
| `plan_chg_type` | str | 方案变动类型 方案调整 增发变更 推迟 终止 |
| `plan_chg_ann_dt` | str | 方案变动公告日期 |
| `pricing_method` | str | 定价方式 估值定价 协商定价 市价参考 询价方式投 限价约束 |
| `pricing_base_dt` | str | 定价基准日 |
| `price_basis` | str | 价格制定依据 |
| `fo_vol_high` | str | 预计发行量上限（股） |
| `fo_vol_low` | str | 预计发行量下限（股） |
| `fo_price_high` | float | 预计发行价上限（元） |
| `fo_price_low` | float | 预计发行价下限（元） |
| `fo_price_ratio` | float | 预计价格相对基准价格比例（%） |
| `fo_raise_total` | float | 预计募集资金总额（元） |
| `fo_purpose` | str | 增发目的 |
| `fo_investor` | str | 预计发行对象 |
| `sub_method` | str | 认购方式 纯现金 资产类 其他 |
| `fo_price_act` | float | 发行价（元） |
| `fo_vol_act` | str | 发行量（股） |
| `fo_raise_total_act` | float | 募集资金总额（元） |
| `fo_raise_net_act` | float | 募集资金净额（元） |
| `fo_exp_total` | float | 发行费用总额（元） |
| `uw_fee` | float | 承销保荐费（元） |
| `fo_exp_audit` | float | 审计费（元） |
| `fo_exp_legal` | float | 律师费（元） |
| `fo_exp_inst` | float | 中介机构费（元） |
| `fo_exp_pub` | float | 上网发行费（元） |
| `fo_exp_reg` | float | 股票登记费（元） |
| `fo_exp_other` | float | 其他费用（元） |
| `fo_exp_per_share` | float | 每股发行费（元） |
| `issue_obj_type` | str | 发行对象类型 全体投资者 大股东及大股东关联方 机构投资者 自然人 |
| `pe_issue` | float | 增发市盈率（按增发前总股本） |
| `pub_plac_qty` | str | 网上发行股数(股） |
| `onl_pch_vol` | str | 网上发行有效申购数量（股） |
| `onl_pch_num` | str | 网上发行有效申购户数（户） |
| `onl_pch_excess` | float | 网上发行超额认购倍数 |
| `onl_winning_rate` | float | 网上发行中签率（%） |
| `inst_plac_qty` | str | 专业机构配售股数（股） |
| `inst_sub_eff_total` | str | 专业机构有效申购总量（股） |
| `inst_sub_eff_cnt` | str | 专业机构有效申购户数（户） |
| `inst_oversub_times` | float | 专业机构超额认购倍数（倍） |
| `a_inv_plac_qty` | str | A类投资者配售股数（股） |
| `b_inv_plac_qty` | str | B类投资者配售股数（股） |
| `old_sh_pre_plac_qty` | str | 老股东优先配售股数（股） |
| `old_sh_pre_plac_ratio` | float | 老股东优先配售比例 % |
| `clw_between_inst_pub` | str | 网上网下回拨股数(股) |
| `prospectus_pub_dt` | str | 募集说明书对外披露日期 |
| `offer_intent_pub_dt` | str | 发行意向文件披露日期 |
| `apply_date` | str | 申购日 |
| `old_sh_pre_plac_dt` | str | 老股东优先配售日期 |
| `onl_issue_date` | str | 网上发行日期 |
| `uw_start_dt` | str | 承销期起始日 |
| `uw_end_dt` | str | 承销期截止日 |
| `uw_mode` | str | 承销方式 券商包销 非包销代销 上市公司自销 |
| `new_share_list_dt` | str | 新增股份上市日期 |
| `list_circ_qty` | str | 本次上市流通股数（股） |
| `right_reg_dt` | str | 股权登记日 |
| `ex_right_dt` | str | 除权日 |
| `update_flag` | str | 更新标识 默认为0 有更新时为1 |

## doc_291 · 特色数据

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## report_rc · 券商盈利预测数据

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `name` | str | 股票名称 |
| `report_date` | str | 研报日期 |
| `report_title` | str | 报告标题 |
| `report_type` | str | 报告类型 |
| `classify` | str | 报告分类 |
| `org_name` | str | 机构名称 |
| `author_name` | str | 作者 |
| `quarter` | str | 预测报告期 |
| `op_rt` | float | 预测营业收入（万元） |
| `op_pr` | float | 预测营业利润（万元） |
| `tp` | float | 预测利润总额（万元） |
| `np` | float | 预测净利润（万元） |
| `eps` | float | 预测每股收益（元） |
| `pe` | float | 预测市盈率 |
| `rd` | float | 预测股息率 |
| `roe` | float | 预测净资产收益率 |
| `ev_ebitda` | float | 预测EV/EBITDA |
| `rating` | str | 卖方评级 |
| `max_price` | float | 预测最高目标价 |
| `min_price` | float | 预测最低目标价 |
| `imp_dg` | str | 机构关注度 |
| `create_time` | datetime | TS数据更新时间 |

## cyq_perf · 每日筹码及胜率

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `his_low` | float | 历史最低价 |
| `his_high` | float | 历史最高价 |
| `cost_5pct` | float | 5分位成本 |
| `cost_15pct` | float | 15分位成本 |
| `cost_50pct` | float | 50分位成本 |
| `cost_85pct` | float | 85分位成本 |
| `cost_95pct` | float | 95分位成本 |
| `weight_avg` | float | 加权平均成本 |
| `winner_rate` | float | 胜率 |

## cyq_chips · 每日筹码分布

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `price` | float | 成本价格 |
| `percent` | float | 价格占比（%） |

## stk_factor · 股票技术面因子

可查询：True；字段数：35。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `close` | float | 收盘价 |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `pre_close` | float | 昨收价 |
| `change` | float | 涨跌额 |
| `pct_change` | float | 涨跌幅 |
| `vol` | float | 成交量 （手） |
| `amount` | float | 成交额 （千元） |
| `adj_factor` | float | 复权因子 |
| `open_hfq` | float | 开盘价后复权 |
| `open_qfq` | float | 开盘价前复权 |
| `close_hfq` | float | 收盘价后复权 |
| `close_qfq` | float | 收盘价前复权 |
| `high_hfq` | float | 最高价后复权 |
| `high_qfq` | float | 最高价前复权 |
| `low_hfq` | float | 最低价后复权 |
| `low_qfq` | float | 最低价前复权 |
| `pre_close_hfq` | float | 昨收价后复权 |
| `pre_close_qfq` | float | 昨收价前复权 |
| `macd_dif` | float | MACD_DIF (基于前复权价格计算，下同) |
| `macd_dea` | float | MACD_DEA |
| `macd` | float | MACD |
| `kdj_k` | float | KDJ_K |
| `kdj_d` | float | KDJ_D |
| `kdj_j` | float | KDJ_J |
| `rsi_6` | float | RSI_6 |
| `rsi_12` | float | RSI_12 |
| `rsi_24` | float | RSI_24 |
| `boll_upper` | float | BOLL_UPPER |
| `boll_mid` | float | BOLL_MID |
| `boll_lower` | float | BOLL_LOWER |
| `cci` | float | CCI |

## stk_factor_pro · 股票技术面因子(专业版）

可查询：True；字段数：261。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `open` | float | 开盘价 |
| `open_hfq` | float | 开盘价（后复权） |
| `open_qfq` | float | 开盘价（前复权） |
| `high` | float | 最高价 |
| `high_hfq` | float | 最高价（后复权） |
| `high_qfq` | float | 最高价（前复权） |
| `low` | float | 最低价 |
| `low_hfq` | float | 最低价（后复权） |
| `low_qfq` | float | 最低价（前复权） |
| `close` | float | 收盘价 |
| `close_hfq` | float | 收盘价（后复权） |
| `close_qfq` | float | 收盘价（前复权） |
| `pre_close` | float | 昨收价(前复权)--为daily接口的pre_close,以当时复权因子计算值跟前一日close_qfq对不上，可不用 |
| `change` | float | 涨跌额 |
| `pct_chg` | float | 涨跌幅 （除权后的涨跌幅） |
| `vol` | float | 成交量 （手） |
| `amount` | float | 成交额 （千元） |
| `turnover_rate` | float | 换手率（%） |
| `turnover_rate_f` | float | 换手率（自由流通股） |
| `volume_ratio` | float | 量比 |
| `pe` | float | 市盈率（总市值/净利润， 亏损的PE为空） |
| `pe_ttm` | float | 市盈率（TTM，亏损的PE为空） |
| `pb` | float | 市净率（总市值/净资产） |
| `ps` | float | 市销率 |
| `ps_ttm` | float | 市销率（TTM） |
| `dv_ratio` | float | 股息率 （%） |
| `dv_ttm` | float | 股息率（TTM）（%） |
| `total_share` | float | 总股本 （万股） |
| `float_share` | float | 流通股本 （万股） |
| `free_share` | float | 自由流通股本 （万） |
| `total_mv` | float | 总市值 （万元） |
| `circ_mv` | float | 流通市值（万元） |
| `adj_factor` | float | 复权因子 |
| `asi_bfq` | float | 振动升降指标-OPEN, CLOSE, HIGH, LOW, M1=26, M2=10 |
| `asi_hfq` | float | 振动升降指标-OPEN, CLOSE, HIGH, LOW, M1=26, M2=10 |
| `asi_qfq` | float | 振动升降指标-OPEN, CLOSE, HIGH, LOW, M1=26, M2=10 |
| `asit_bfq` | float | 振动升降指标-OPEN, CLOSE, HIGH, LOW, M1=26, M2=10 |
| `asit_hfq` | float | 振动升降指标-OPEN, CLOSE, HIGH, LOW, M1=26, M2=10 |
| `asit_qfq` | float | 振动升降指标-OPEN, CLOSE, HIGH, LOW, M1=26, M2=10 |
| `atr_bfq` | float | 真实波动N日平均值-CLOSE, HIGH, LOW, N=20 |
| `atr_hfq` | float | 真实波动N日平均值-CLOSE, HIGH, LOW, N=20 |
| `atr_qfq` | float | 真实波动N日平均值-CLOSE, HIGH, LOW, N=20 |
| `bbi_bfq` | float | BBI多空指标-CLOSE, M1=3, M2=6, M3=12, M4=20 |
| `bbi_hfq` | float | BBI多空指标-CLOSE, M1=3, M2=6, M3=12, M4=21 |
| `bbi_qfq` | float | BBI多空指标-CLOSE, M1=3, M2=6, M3=12, M4=22 |
| `bias1_bfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `bias1_hfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `bias1_qfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `bias2_bfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `bias2_hfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `bias2_qfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `bias3_bfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `bias3_hfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `bias3_qfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `boll_lower_bfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `boll_lower_hfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `boll_lower_qfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `boll_mid_bfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `boll_mid_hfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `boll_mid_qfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `boll_upper_bfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `boll_upper_hfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `boll_upper_qfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `brar_ar_bfq` | float | BRAR情绪指标-OPEN, CLOSE, HIGH, LOW, M1=26 |
| `brar_ar_hfq` | float | BRAR情绪指标-OPEN, CLOSE, HIGH, LOW, M1=26 |
| `brar_ar_qfq` | float | BRAR情绪指标-OPEN, CLOSE, HIGH, LOW, M1=26 |
| `brar_br_bfq` | float | BRAR情绪指标-OPEN, CLOSE, HIGH, LOW, M1=26 |
| `brar_br_hfq` | float | BRAR情绪指标-OPEN, CLOSE, HIGH, LOW, M1=26 |
| `brar_br_qfq` | float | BRAR情绪指标-OPEN, CLOSE, HIGH, LOW, M1=26 |
| `cci_bfq` | float | 顺势指标又叫CCI指标-CLOSE, HIGH, LOW, N=14 |
| `cci_hfq` | float | 顺势指标又叫CCI指标-CLOSE, HIGH, LOW, N=14 |
| `cci_qfq` | float | 顺势指标又叫CCI指标-CLOSE, HIGH, LOW, N=14 |
| `cr_bfq` | float | CR价格动量指标-CLOSE, HIGH, LOW, N=20 |
| `cr_hfq` | float | CR价格动量指标-CLOSE, HIGH, LOW, N=20 |
| `cr_qfq` | float | CR价格动量指标-CLOSE, HIGH, LOW, N=20 |
| `dfma_dif_bfq` | float | 平行线差指标-CLOSE, N1=10, N2=50, M=10 |
| `dfma_dif_hfq` | float | 平行线差指标-CLOSE, N1=10, N2=50, M=10 |
| `dfma_dif_qfq` | float | 平行线差指标-CLOSE, N1=10, N2=50, M=10 |
| `dfma_difma_bfq` | float | 平行线差指标-CLOSE, N1=10, N2=50, M=10 |
| `dfma_difma_hfq` | float | 平行线差指标-CLOSE, N1=10, N2=50, M=10 |
| `dfma_difma_qfq` | float | 平行线差指标-CLOSE, N1=10, N2=50, M=10 |
| `dmi_adx_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_adx_hfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_adx_qfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_adxr_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_adxr_hfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_adxr_qfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_mdi_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_mdi_hfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_mdi_qfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_pdi_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_pdi_hfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_pdi_qfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `downdays` | float | 连跌天数 |
| `updays` | float | 连涨天数 |
| `dpo_bfq` | float | 区间震荡线-CLOSE, M1=20, M2=10, M3=6 |
| `dpo_hfq` | float | 区间震荡线-CLOSE, M1=20, M2=10, M3=6 |
| `dpo_qfq` | float | 区间震荡线-CLOSE, M1=20, M2=10, M3=6 |
| `madpo_bfq` | float | 区间震荡线-CLOSE, M1=20, M2=10, M3=6 |
| `madpo_hfq` | float | 区间震荡线-CLOSE, M1=20, M2=10, M3=6 |
| `madpo_qfq` | float | 区间震荡线-CLOSE, M1=20, M2=10, M3=6 |
| `ema_bfq_10` | float | 指数移动平均-N=10 |
| `ema_bfq_20` | float | 指数移动平均-N=20 |
| `ema_bfq_250` | float | 指数移动平均-N=250 |
| `ema_bfq_30` | float | 指数移动平均-N=30 |
| `ema_bfq_5` | float | 指数移动平均-N=5 |
| `ema_bfq_60` | float | 指数移动平均-N=60 |
| `ema_bfq_90` | float | 指数移动平均-N=90 |
| `ema_hfq_10` | float | 指数移动平均-N=10 |
| `ema_hfq_20` | float | 指数移动平均-N=20 |
| `ema_hfq_250` | float | 指数移动平均-N=250 |
| `ema_hfq_30` | float | 指数移动平均-N=30 |
| `ema_hfq_5` | float | 指数移动平均-N=5 |
| `ema_hfq_60` | float | 指数移动平均-N=60 |
| `ema_hfq_90` | float | 指数移动平均-N=90 |
| `ema_qfq_10` | float | 指数移动平均-N=10 |
| `ema_qfq_20` | float | 指数移动平均-N=20 |
| `ema_qfq_250` | float | 指数移动平均-N=250 |
| `ema_qfq_30` | float | 指数移动平均-N=30 |
| `ema_qfq_5` | float | 指数移动平均-N=5 |
| `ema_qfq_60` | float | 指数移动平均-N=60 |
| `ema_qfq_90` | float | 指数移动平均-N=90 |
| `emv_bfq` | float | 简易波动指标-HIGH, LOW, VOL, N=14, M=9 |
| `emv_hfq` | float | 简易波动指标-HIGH, LOW, VOL, N=14, M=9 |
| `emv_qfq` | float | 简易波动指标-HIGH, LOW, VOL, N=14, M=9 |
| `maemv_bfq` | float | 简易波动指标-HIGH, LOW, VOL, N=14, M=9 |
| `maemv_hfq` | float | 简易波动指标-HIGH, LOW, VOL, N=14, M=9 |
| `maemv_qfq` | float | 简易波动指标-HIGH, LOW, VOL, N=14, M=9 |
| `expma_12_bfq` | float | EMA指数平均数指标-CLOSE, N1=12, N2=50 |
| `expma_12_hfq` | float | EMA指数平均数指标-CLOSE, N1=12, N2=50 |
| `expma_12_qfq` | float | EMA指数平均数指标-CLOSE, N1=12, N2=50 |
| `expma_50_bfq` | float | EMA指数平均数指标-CLOSE, N1=12, N2=50 |
| `expma_50_hfq` | float | EMA指数平均数指标-CLOSE, N1=12, N2=50 |
| `expma_50_qfq` | float | EMA指数平均数指标-CLOSE, N1=12, N2=50 |
| `kdj_bfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `kdj_hfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `kdj_qfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `kdj_d_bfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `kdj_d_hfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `kdj_d_qfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `kdj_k_bfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `kdj_k_hfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `kdj_k_qfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `ktn_down_bfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `ktn_down_hfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `ktn_down_qfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `ktn_mid_bfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `ktn_mid_hfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `ktn_mid_qfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `ktn_upper_bfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `ktn_upper_hfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `ktn_upper_qfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `lowdays` | float | LOWRANGE(LOW)表示当前最低价是近多少周期内最低价的最小值 |
| `topdays` | float | TOPRANGE(HIGH)表示当前最高价是近多少周期内最高价的最大值 |
| `ma_bfq_10` | float | 简单移动平均-N=10 |
| `ma_bfq_20` | float | 简单移动平均-N=20 |
| `ma_bfq_250` | float | 简单移动平均-N=250 |
| `ma_bfq_30` | float | 简单移动平均-N=30 |
| `ma_bfq_5` | float | 简单移动平均-N=5 |
| `ma_bfq_60` | float | 简单移动平均-N=60 |
| `ma_bfq_90` | float | 简单移动平均-N=90 |
| `ma_hfq_10` | float | 简单移动平均-N=10 |
| `ma_hfq_20` | float | 简单移动平均-N=20 |
| `ma_hfq_250` | float | 简单移动平均-N=250 |
| `ma_hfq_30` | float | 简单移动平均-N=30 |
| `ma_hfq_5` | float | 简单移动平均-N=5 |
| `ma_hfq_60` | float | 简单移动平均-N=60 |
| `ma_hfq_90` | float | 简单移动平均-N=90 |
| `ma_qfq_10` | float | 简单移动平均-N=10 |
| `ma_qfq_20` | float | 简单移动平均-N=20 |
| `ma_qfq_250` | float | 简单移动平均-N=250 |
| `ma_qfq_30` | float | 简单移动平均-N=30 |
| `ma_qfq_5` | float | 简单移动平均-N=5 |
| `ma_qfq_60` | float | 简单移动平均-N=60 |
| `ma_qfq_90` | float | 简单移动平均-N=90 |
| `macd_bfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `macd_hfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `macd_qfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `macd_dea_bfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `macd_dea_hfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `macd_dea_qfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `macd_dif_bfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `macd_dif_hfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `macd_dif_qfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `mass_bfq` | float | 梅斯线-HIGH, LOW, N1=9, N2=25, M=6 |
| `mass_hfq` | float | 梅斯线-HIGH, LOW, N1=9, N2=25, M=6 |
| `mass_qfq` | float | 梅斯线-HIGH, LOW, N1=9, N2=25, M=6 |
| `ma_mass_bfq` | float | 梅斯线-HIGH, LOW, N1=9, N2=25, M=6 |
| `ma_mass_hfq` | float | 梅斯线-HIGH, LOW, N1=9, N2=25, M=6 |
| `ma_mass_qfq` | float | 梅斯线-HIGH, LOW, N1=9, N2=25, M=6 |
| `mfi_bfq` | float | MFI指标是成交量的RSI指标-CLOSE, HIGH, LOW, VOL, N=14 |
| `mfi_hfq` | float | MFI指标是成交量的RSI指标-CLOSE, HIGH, LOW, VOL, N=14 |
| `mfi_qfq` | float | MFI指标是成交量的RSI指标-CLOSE, HIGH, LOW, VOL, N=14 |
| `mtm_bfq` | float | 动量指标-CLOSE, N=12, M=6 |
| `mtm_hfq` | float | 动量指标-CLOSE, N=12, M=6 |
| `mtm_qfq` | float | 动量指标-CLOSE, N=12, M=6 |
| `mtmma_bfq` | float | 动量指标-CLOSE, N=12, M=6 |
| `mtmma_hfq` | float | 动量指标-CLOSE, N=12, M=6 |
| `mtmma_qfq` | float | 动量指标-CLOSE, N=12, M=6 |
| `obv_bfq` | float | 能量潮指标-CLOSE, VOL |
| `obv_hfq` | float | 能量潮指标-CLOSE, VOL |
| `obv_qfq` | float | 能量潮指标-CLOSE, VOL |
| `psy_bfq` | float | 投资者对股市涨跌产生心理波动的情绪指标-CLOSE, N=12, M=6 |
| `psy_hfq` | float | 投资者对股市涨跌产生心理波动的情绪指标-CLOSE, N=12, M=6 |
| `psy_qfq` | float | 投资者对股市涨跌产生心理波动的情绪指标-CLOSE, N=12, M=6 |
| `psyma_bfq` | float | 投资者对股市涨跌产生心理波动的情绪指标-CLOSE, N=12, M=6 |
| `psyma_hfq` | float | 投资者对股市涨跌产生心理波动的情绪指标-CLOSE, N=12, M=6 |
| `psyma_qfq` | float | 投资者对股市涨跌产生心理波动的情绪指标-CLOSE, N=12, M=6 |
| `roc_bfq` | float | 变动率指标-CLOSE, N=12, M=6 |
| `roc_hfq` | float | 变动率指标-CLOSE, N=12, M=6 |
| `roc_qfq` | float | 变动率指标-CLOSE, N=12, M=6 |
| `maroc_bfq` | float | 变动率指标-CLOSE, N=12, M=6 |
| `maroc_hfq` | float | 变动率指标-CLOSE, N=12, M=6 |
| `maroc_qfq` | float | 变动率指标-CLOSE, N=12, M=6 |
| `rsi_bfq_12` | float | RSI指标-CLOSE, N=12 |
| `rsi_bfq_24` | float | RSI指标-CLOSE, N=24 |
| `rsi_bfq_6` | float | RSI指标-CLOSE, N=6 |
| `rsi_hfq_12` | float | RSI指标-CLOSE, N=12 |
| `rsi_hfq_24` | float | RSI指标-CLOSE, N=24 |
| `rsi_hfq_6` | float | RSI指标-CLOSE, N=6 |
| `rsi_qfq_12` | float | RSI指标-CLOSE, N=12 |
| `rsi_qfq_24` | float | RSI指标-CLOSE, N=24 |
| `rsi_qfq_6` | float | RSI指标-CLOSE, N=6 |
| `taq_down_bfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `taq_down_hfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `taq_down_qfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `taq_mid_bfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `taq_mid_hfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `taq_mid_qfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `taq_up_bfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `taq_up_hfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `taq_up_qfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `trix_bfq` | float | 三重指数平滑平均线-CLOSE, M1=12, M2=20 |
| `trix_hfq` | float | 三重指数平滑平均线-CLOSE, M1=12, M2=20 |
| `trix_qfq` | float | 三重指数平滑平均线-CLOSE, M1=12, M2=20 |
| `trma_bfq` | float | 三重指数平滑平均线-CLOSE, M1=12, M2=20 |
| `trma_hfq` | float | 三重指数平滑平均线-CLOSE, M1=12, M2=20 |
| `trma_qfq` | float | 三重指数平滑平均线-CLOSE, M1=12, M2=20 |
| `vr_bfq` | float | VR容量比率-CLOSE, VOL, M1=26 |
| `vr_hfq` | float | VR容量比率-CLOSE, VOL, M1=26 |
| `vr_qfq` | float | VR容量比率-CLOSE, VOL, M1=26 |
| `wr_bfq` | float | W&R 威廉指标-CLOSE, HIGH, LOW, N=10, N1=6 |
| `wr_hfq` | float | W&R 威廉指标-CLOSE, HIGH, LOW, N=10, N1=6 |
| `wr_qfq` | float | W&R 威廉指标-CLOSE, HIGH, LOW, N=10, N1=6 |
| `wr1_bfq` | float | W&R 威廉指标-CLOSE, HIGH, LOW, N=10, N1=6 |
| `wr1_hfq` | float | W&R 威廉指标-CLOSE, HIGH, LOW, N=10, N1=6 |
| `wr1_qfq` | float | W&R 威廉指标-CLOSE, HIGH, LOW, N=10, N1=6 |
| `xsii_td1_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td1_hfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td1_qfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td2_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td2_hfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td2_qfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td3_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td3_hfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td3_qfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td4_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td4_hfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td4_qfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |

## stk_auction_o · 股票开盘集合竞价数据

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `close` | float | 开盘集合竞价收盘价 |
| `open` | float | 开盘集合竞价开盘价 |
| `high` | float | 开盘集合竞价最高价 |
| `low` | float | 开盘集合竞价最低价 |
| `vol` | float | 开盘集合竞价成交量（股） |
| `amount` | float | 开盘集合竞价成交额（元） |
| `vwap` | float | 开盘集合竞价均价 |

## stk_auction_c · 股票收盘集合竞价数据

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `close` | float | 收盘集合竞价收盘价 |
| `open` | float | 收盘集合竞价开盘价 |
| `high` | float | 收盘集合竞价最高价 |
| `low` | float | 收盘集合竞价最低价 |
| `vol` | float | 收盘集合竞价成交量（股） |
| `amount` | float | 收盘集合竞价成交额（元 ） |
| `vwap` | float | 收盘集合竞价均价 |

## stk_nineturn · 神奇九转指标

可查询：True；字段数：13。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | datetime | 交易日期 |
| `freq` | str | 频率(日daily) |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `close` | float | 收盘价 |
| `vol` | float | 成交量 |
| `amount` | float | 成交额 |
| `up_count` | float | 上九转计数 |
| `down_count` | float | 下九转计数 |
| `nine_up_turn` | str | 是否上九转)+9表示上九转 |
| `nine_down_turn` | str | 是否下九转-9表示下九转 |

## stk_ah_comparison · AH股比价

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `hk_code` | str | 港股股票代码 |
| `ts_code` | str | A股股票代码 |
| `trade_date` | str | 交易日期 |
| `hk_name` | str | 港股股票名称 |
| `hk_pct_chg` | float | 港股股票涨跌幅 |
| `hk_close` | float | 港股股票收盘价 |
| `name` | str | A股股票名称 |
| `close` | float | A股股票收盘价 |
| `pct_chg` | float | A股股票涨跌幅 |
| `ah_comparison` | float | 比价(A/H) |
| `ah_premium` | float | 溢价(A/H)% |

## stk_surv · 机构调研数据

可查询：True；字段数：10。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `name` | str | 股票名称 |
| `surv_date` | str | 调研日期 |
| `fund_visitors` | str | 机构参与人员 |
| `rece_place` | str | 接待地点 |
| `rece_mode` | str | 接待方式 |
| `rece_org` | str | 接待的公司 |
| `org_type` | str | 接待公司类型 |
| `comp_rece` | str | 上市公司接待人员 |
| `content` | None | 调研内容 |

## broker_recommend · 券商月度金股

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `month` | str | 月度 |
| `broker` | str | 券商 |
| `ts_code` | str | 股票代码 |
| `name` | str | 股票简称 |

## doc_330 · 两融及转融通

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## margin · 融资融券交易汇总

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `exchange_id` | str | 交易所代码（SSE上交所SZSE深交所BSE北交所） |
| `rzye` | float | 融资余额(元) |
| `rzmre` | float | 融资买入额(元) |
| `rzche` | float | 融资偿还额(元) |
| `rqye` | float | 融券余额(元) |
| `rqmcl` | float | 融券卖出量(股,份,手) |
| `rzrqye` | float | 融资融券余额(元) |
| `rqyl` | float | 融券余量(股,份,手) |

## margin_detail · 融资融券交易明细

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | TS股票代码 |
| `name` | str | 股票名称 （20190910后有数据） |
| `rzye` | float | 融资余额(元) |
| `rqye` | float | 融券余额(元) |
| `rzmre` | float | 融资买入额(元) |
| `rqyl` | float | 融券余量（股） |
| `rzche` | float | 融资偿还额(元) |
| `rqchl` | float | 融券偿还量(股) |
| `rqmcl` | float | 融券卖出量(股,份,手) |
| `rzrqye` | float | 融资融券余额(元) |

## margin_secs · 融资融券标的（盘前）

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | 标的代码 |
| `name` | str | 标的名称 |
| `exchange` | str | 交易所 |

## slb_sec · 转融券交易汇总(停）

可查询：False；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期（YYYYMMDD） |
| `ts_code` | str | 股票代码 |
| `name` | str | 股票名称 |
| `ope_inv` | float | 期初余量(万股) |
| `lent_qnt` | float | 转融券融出数量(万股) |
| `cls_inv` | float | 期末余量(万股) |
| `end_bal` | float | 期末余额(万元) |

## slb_len · 转融资交易汇总

可查询：True；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ob` | float | 期初余额(亿元) |
| `auc_amount` | float | 竞价成交金额(亿元) |
| `repo_amount` | float | 再借成交金额(亿元) |
| `repay_amount` | float | 偿还金额(亿元) |
| `cb` | float | 期末余额(亿元) |

## slb_sec_detail · 转融券交易明细(停）

可查询：False；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期（YYYYMMDD） |
| `ts_code` | str | 股票代码 |
| `name` | str | 股票名称 |
| `tenor` | str | 期 限(天) |
| `fee_rate` | float | 融出费率(%) |
| `lent_qnt` | float | 转融券融出数量(万股) |

## slb_len_mm · 做市借券交易汇总(停）

可查询：False；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期（YYYYMMDD） |
| `ts_code` | str | 股票代码 |
| `name` | str | 股票名称 |
| `ope_inv` | float | 期初余量(万股) |
| `lent_qnt` | float | 融出数量(万股) |
| `cls_inv` | float | 期末余量(万股) |
| `end_bal` | float | 期末余额(万元) |

## margin_mkt_d · 融资融券市场每日统计

可查询：True；字段数：19。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `fin_balance` | float | 融资余额（亿） |
| `sec_balance` | float | 融券余额（亿） |
| `total_balance` | float | 融资融券余额（亿） |
| `balance_ratio` | float | 两融余额占A股流通市值比重(%) |
| `fin_buy_amt` | float | 融资买入额（亿） |
| `sec_sell_amt` | float | 融券卖出额（亿） |
| `total_trade_amt` | float | 融资融券交易额（亿） |
| `trade_amt_ratio` | float | 两融交易额占A股交易额比重（原值，小数） |
| `broker_num` | str | 证券公司数量（家） |
| `branch_num` | str | 营业部数量（家） |
| `individual_investor_num` | str | 个人投资者数量（万名） |
| `institution_investor_num` | str | 机构投资者数量（家） |
| `trading_investor_num` | str | 参与交易的投资者数量（名） |
| `debt_investor_num` | str | 有融资融券负债的投资者数量（名） |
| `collateral_sec_mcap` | float | 可充抵保证金证券市值（亿元） |
| `collateral_cash` | float | 担保资金（亿元） |
| `collateral_total` | float | 担保物总价值（亿元） |
| `maintenance_ratio` | float | 平均维持担保比例（原值，小数） |

## margin_mkt_m · 融资融券市场月度统计

可查询：True；字段数：19。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `month` | str | 统计月份：YYYYMM |
| `tgt_sec_cnt` | str | 标的证券数量（只） |
| `rzmre` | float | 融资买入金额（亿元） |
| `rq_mre_amt` | float | 融券卖出金额（亿元） |
| `rzrq_mre_amt` | float | 融资融券交易金额（亿元） |
| `rzye` | float | 融资余额（亿元） |
| `rqye` | float | 融券余额（亿元） |
| `rzrqye` | float | 融资融券余额合计（亿元） |
| `broker_cnt` | str | 证券公司家数（家） |
| `dept_cnt` | str | 营业部数量（家） |
| `end_acct_cnt` | float | 期末账户数（户） |
| `new_acct_cnt` | float | 本期新开户数（户） |
| `margin_stk_val` | float | 可充抵保证金证券市值-股票（亿元） |
| `margin_bond_fund` | float | 可充抵保证金证券市值-债券基金及其他（亿元） |
| `margin_sec_val` | float | 可充抵保证金证券市值-小计（亿元） |
| `margin_cash` | float | 担保资金（亿元） |
| `margin_other_val` | float | 其他担保物价值（亿元） |
| `margin_total_val` | float | 担保物合计（亿元） |
| `avg_maint_ratio` | float | 全市场平均维持担保比例（%） |

## margin_coll · 融资融券担保券统计

可查询：True；字段数：10。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 统计日期，YYYYMMDD |
| `ts_code` | str | 股票代码 |
| `seq_no` | int | 序号 |
| `name` | str | 股票名称 |
| `pre_qty` | float | 上一交易日担保证券数量（万股） |
| `change_qty` | float | 当日担保证券数量变动（万股） |
| `qty` | float | 当日担保证券数量（万股） |
| `guar_mcap` | float | 担保证券市值（亿元） |
| `total_mcap` | float | 证券总市值（亿元） |
| `guar_ratio` | float | 担保证券市值占该证券总市值比重（%） |

## doc_342 · 资金流向数据

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## moneyflow · 个股资金流向

可查询：True；字段数：20。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `trade_date` | str | 交易日期 |
| `buy_sm_vol` | int | 小单买入量（手） |
| `buy_sm_amount` | float | 小单买入金额（万元） |
| `sell_sm_vol` | int | 小单卖出量（手） |
| `sell_sm_amount` | float | 小单卖出金额（万元） |
| `buy_md_vol` | int | 中单买入量（手） |
| `buy_md_amount` | float | 中单买入金额（万元） |
| `sell_md_vol` | int | 中单卖出量（手） |
| `sell_md_amount` | float | 中单卖出金额（万元） |
| `buy_lg_vol` | int | 大单买入量（手） |
| `buy_lg_amount` | float | 大单买入金额（万元） |
| `sell_lg_vol` | int | 大单卖出量（手） |
| `sell_lg_amount` | float | 大单卖出金额（万元） |
| `buy_elg_vol` | int | 特大单买入量（手） |
| `buy_elg_amount` | float | 特大单买入金额（万元） |
| `sell_elg_vol` | int | 特大单卖出量（手） |
| `sell_elg_amount` | float | 特大单卖出金额（万元） |
| `net_mf_vol` | int | 净流入量（手） |
| `net_mf_amount` | float | 净流入额（万元） |

## moneyflow_ths · 个股资金流向（THS）

可查询：True；字段数：13。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | 股票代码 |
| `name` | str | 股票名称 |
| `pct_change` | float | 涨跌幅 |
| `latest` | float | 最新价 |
| `net_amount` | float | 资金净流入(万元) |
| `net_d5_amount` | float | 5日主力净额(万元) |
| `buy_lg_amount` | float | 今日大单净流入额(万元) |
| `buy_lg_amount_rate` | float | 今日大单净流入占比(%) |
| `buy_md_amount` | float | 今日中单净流入额(万元) |
| `buy_md_amount_rate` | float | 今日中单净流入占比(%) |
| `buy_sm_amount` | float | 今日小单净流入额(万元) |
| `buy_sm_amount_rate` | float | 今日小单净流入占比(%) |

## moneyflow_dc · 个股资金流向（DC）

可查询：True；字段数：15。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | 股票代码 |
| `name` | str | 股票名称 |
| `pct_change` | float | 涨跌幅 |
| `close` | float | 最新价 |
| `net_amount` | float | 今日主力净流入额（万元） |
| `net_amount_rate` | float | 今日主力净流入净占比（%） |
| `buy_elg_amount` | float | 今日超大单净流入额（万元） |
| `buy_elg_amount_rate` | float | 今日超大单净流入占比（%） |
| `buy_lg_amount` | float | 今日大单净流入额（万元） |
| `buy_lg_amount_rate` | float | 今日大单净流入占比（%） |
| `buy_md_amount` | float | 今日中单净流入额（万元） |
| `buy_md_amount_rate` | float | 今日中单净流入占比（%） |
| `buy_sm_amount` | float | 今日小单净流入额（万元） |
| `buy_sm_amount_rate` | float | 今日小单净流入占比（%） |

## moneyflow_cnt_ths · 板块资金流向（THS)

可查询：True；字段数：12。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | 板块代码 |
| `name` | str | 板块名称 |
| `lead_stock` | str | 领涨股票名称 |
| `close_price` | float | 最新价 |
| `pct_change` | float | 行业涨跌幅 |
| `industry_index` | float | 板块指数点位 |
| `company_num` | int | 公司数量 |
| `pct_change_stock` | float | 领涨股涨跌幅 |
| `net_buy_amount` | float | 流入资金(亿元) |
| `net_sell_amount` | float | 流出资金(亿元) |
| `net_amount` | float | 净额(亿元) |

## moneyflow_ind_ths · 行业资金流向（THS）

可查询：True；字段数：12。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | 板块代码 |
| `industry` | str | 板块名称 |
| `lead_stock` | str | 领涨股票名称 |
| `close` | float | 收盘指数 |
| `pct_change` | float | 指数涨跌幅 |
| `company_num` | int | 公司数量 |
| `pct_change_stock` | float | 领涨股涨跌幅 |
| `close_price` | float | 领涨股最新价 |
| `net_buy_amount` | float | 流入资金(亿元) |
| `net_sell_amount` | float | 流出资金(亿元) |
| `net_amount` | float | 净额(亿元) |

## moneyflow_ind_dc · 板块资金流向（DC）

可查询：True；字段数：18。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `content_type` | str | 数据类型 |
| `ts_code` | str | DC板块代码（行业、概念、地域） |
| `name` | str | 板块名称 |
| `pct_change` | float | 板块涨跌幅（%） |
| `close` | float | 板块最新指数 |
| `net_amount` | float | 今日主力净流入 净额（元） |
| `net_amount_rate` | float | 今日主力净流入净占比% |
| `buy_elg_amount` | float | 今日超大单净流入 净额（元） |
| `buy_elg_amount_rate` | float | 今日超大单净流入 净占比% |
| `buy_lg_amount` | float | 今日大单净流入 净额（元） |
| `buy_lg_amount_rate` | float | 今日大单净流入 净占比% |
| `buy_md_amount` | float | 今日中单净流入 净额（元） |
| `buy_md_amount_rate` | float | 今日中单净流入 净占比% |
| `buy_sm_amount` | float | 今日小单净流入 净额（元） |
| `buy_sm_amount_rate` | float | 今日小单净流入 净占比% |
| `buy_sm_amount_stock` | str | 今日主力净流入最大股 |
| `rank` | int | 序号 |

## moneyflow_mkt_dc · 大盘资金流向（DC）

可查询：True；字段数：15。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `close_sh` | float | 上证收盘价（点） |
| `pct_change_sh` | float | 上证涨跌幅(%) |
| `close_sz` | float | 深证收盘价（点） |
| `pct_change_sz` | float | 深证涨跌幅(%) |
| `net_amount` | float | 今日主力净流入 净额（元） |
| `net_amount_rate` | float | 今日主力净流入净占比% |
| `buy_elg_amount` | float | 今日超大单净流入 净额（元） |
| `buy_elg_amount_rate` | float | 今日超大单净流入 净占比% |
| `buy_lg_amount` | float | 今日大单净流入 净额（元） |
| `buy_lg_amount_rate` | float | 今日大单净流入 净占比% |
| `buy_md_amount` | float | 今日中单净流入 净额（元） |
| `buy_md_amount_rate` | float | 今日中单净流入 净占比% |
| `buy_sm_amount` | float | 今日小单净流入 净额（元） |
| `buy_sm_amount_rate` | float | 今日小单净流入 净占比% |

## doc_346 · 打板专题数据

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## top_list · 龙虎榜每日统计单

可查询：True；字段数：15。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | TS代码 |
| `name` | str | 名称 |
| `close` | float | 收盘价 |
| `pct_change` | float | 涨跌幅 |
| `turnover_rate` | float | 换手率 |
| `amount` | float | 总成交额 |
| `l_sell` | float | 龙虎榜卖出额 |
| `l_buy` | float | 龙虎榜买入额 |
| `l_amount` | float | 龙虎榜成交额 |
| `net_amount` | float | 龙虎榜净买入额 |
| `net_rate` | float | 龙虎榜净买额占比 |
| `amount_rate` | float | 龙虎榜成交额占比 |
| `float_values` | float | 当日流通市值 |
| `reason` | str | 上榜理由 |

## top_inst · 龙虎榜机构交易单

可查询：True；字段数：10。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | TS代码 |
| `exalter` | str | 营业部名称 |
| `side` | str | 买卖类型0：买入金额最大的前5名， 1：卖出金额最大的前5名 |
| `buy` | float | 买入额（元） |
| `buy_rate` | float | 买入占总成交比例 |
| `sell` | float | 卖出额（元） |
| `sell_rate` | float | 卖出占总成交比例 |
| `net_buy` | float | 净成交额（元） |
| `reason` | str | 上榜理由 |

## limit_list_ths · THS涨跌停榜单

可查询：True；字段数：24。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | 股票代码 |
| `name` | str | 股票名称 |
| `price` | float | 收盘价(元) |
| `pct_chg` | float | 涨跌幅% |
| `open_num` | int | 打开次数 |
| `lu_desc` | str | 涨停原因 |
| `limit_type` | str | 板单类别 |
| `tag` | str | 涨停标签 |
| `status` | str | 涨停状态（N连板、一字板） |
| `first_lu_time` | str | 首次涨停时间 |
| `last_lu_time` | str | 最后涨停时间 |
| `first_ld_time` | str | 首次跌停时间 |
| `last_ld_time` | str | 最后跌停时间 |
| `limit_order` | float | 封单量(元/个) |
| `limit_amount` | float | 封单额(元/个) |
| `turnover_rate` | float | 换手率% |
| `free_float` | float | 实际流通(元/个) |
| `lu_limit_order` | float | 最大封单(元/个) |
| `limit_up_suc_rate` | float | 近一年涨停封板率 |
| `turnover` | float | 成交额 |
| `rise_rate` | float | 涨速 |
| `sum_float` | float | 总市值（亿元） |
| `market_type` | str | 股票类型：HS沪深主板、GEM创业板、STAR科创板 |

## limit_list_d · 涨跌停和炸板数据

可查询：True；字段数：18。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | 股票代码 |
| `industry` | str | 所属行业 |
| `name` | str | 股票名称 |
| `close` | float | 收盘价 |
| `pct_chg` | float | 涨跌幅 |
| `amount` | float | 成交额 |
| `limit_amount` | float | 板上成交金额(成交价格为该股票跌停价的所有成交额的总和，涨停无此数据) |
| `float_mv` | float | 流通市值 |
| `total_mv` | float | 总市值 |
| `turnover_ratio` | float | 换手率 |
| `fd_amount` | float | 封单金额（以涨停价买入挂单的资金总量） |
| `first_time` | str | 首次封板时间（跌停无此数据-个股第一次触及涨停的时间） |
| `last_time` | str | 最后封板时间（个股最后一次触及涨跌停的时间） |
| `open_times` | int | 炸板次数(跌停为开板次数) |
| `up_stat` | str | 涨停统计（N/T T天有N次涨停） |
| `limit_times` | int | 连板数（个股连续封板数量） |
| `limit` | str | D跌停U涨停Z炸板 |

## limit_step · 涨停股票连板天梯

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 代码 |
| `name` | str | 名称 |
| `trade_date` | str | 交易日期 |
| `nums` | str | 连板次数 |

## limit_cpt_list · 涨停最强板块统计

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 板块代码 |
| `name` | str | 板块名称 |
| `trade_date` | str | 交易日期 |
| `days` | int | 上榜天数 |
| `up_stat` | str | 连板高度 |
| `cons_nums` | int | 连板家数 |
| `up_nums` | int | 涨停家数 |
| `pct_chg` | float | 涨跌幅% |
| `rank` | str | 板块热点排名 |

## ths_index · THS概念板块分类

可查询：True；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 代码 |
| `name` | str | 名称 |
| `count` | int | 成分个数 |
| `exchange` | str | 交易所 |
| `list_date` | str | 上市日期 |
| `type` | str | N概念指数S特色指数 |

## ths_daily · THS概念板块行情

可查询：True；字段数：14。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS指数代码 |
| `trade_date` | str | 交易日 |
| `close` | float | 收盘点位 |
| `open` | float | 开盘点位 |
| `high` | float | 最高点位 |
| `low` | float | 最低点位 |
| `pre_close` | float | 昨日收盘点 |
| `avg_price` | float | 平均价 |
| `change` | float | 涨跌点位 |
| `pct_change` | float | 涨跌幅 |
| `vol` | float | 成交量（手） |
| `turnover_rate` | float | 换手率（%） |
| `total_mv` | float | 总市值（元） |
| `float_mv` | float | 流通市值（元） |

## ths_member · THS概念板块成分

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 指数代码 |
| `con_code` | str | 股票代码 |
| `con_name` | str | 股票名称 |
| `weight` | float | 权重(暂无) |
| `in_date` | str | 纳入日期(暂无) |
| `out_date` | str | 剔除日期(暂无) |
| `is_new` | str | 是否最新Y是N否 |

## dc_index · DC概念板块分类

可查询：True；字段数：13。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 概念代码 |
| `trade_date` | str | 交易日期 |
| `name` | str | 概念名称 |
| `leading` | str | 领涨股票名称 |
| `leading_code` | str | 领涨股票代码 |
| `pct_change` | float | 涨跌幅 |
| `leading_pct` | float | 领涨股票涨跌幅 |
| `total_mv` | float | 总市值（万元） |
| `turnover_rate` | float | 换手率 |
| `up_num` | int | 上涨家数 |
| `down_num` | int | 下降家数 |
| `idx_type` | str | 板块类型(行业板块、概念板块、地域板块) |
| `level` | str | 行业层级 |

## dc_member · DC概念板块成分

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | 概念代码 |
| `con_code` | str | 成分代码 |
| `name` | str | 成分股名称 |

## dc_daily · DC概念板块行情

可查询：True；字段数：13。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 板块代码 |
| `trade_date` | str | 交易日 |
| `close` | float | 收盘点位 |
| `open` | float | 开盘点位 |
| `high` | float | 最高点位 |
| `low` | float | 最低点位 |
| `change` | float | 涨跌点位 |
| `pct_change` | float | 涨跌幅 |
| `vol` | float | 成交量(股) |
| `amount` | float | 成交额(元) |
| `swing` | float | 振幅 |
| `turnover_rate` | float | 换手率 |
| `category` | str | 分类板块 |

## stk_auction · 开盘竞价成交（当日）

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 数据日期 |
| `vol` | int | 成交量（股） |
| `price` | int | 成交均价（元） |
| `amount` | float | 成交金额（元） |
| `pre_close` | float | 昨收价（元） |
| `turnover_rate` | float | 换手率（%） |
| `volume_ratio` | float | 量比 |
| `float_share` | float | 流通股本（万股） |

## hm_list · 市场游资最全名录

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `name` | str | 游资名称 |
| `desc` | str | 说明 |
| `orgs` | None | 关联机构 |
| `zhouyu1933` |  | 长城证券股份有限公司仙桃钱沟路证券营业部 |
| `T王` | 此类席位每天做T，其乐无穷。 | 国金证券股份有限公司上海奉贤区金碧路证券营业部、国金证券股份有限公司上海互联网证券分公司、东方财富证券股份有限公司拉萨团结路第二证券营业部、东方财富证券股份有限公司拉萨团结路第一证券营业部、东方财富证券股份有限公司拉萨东环路第二证券营业部、东方财富证券股份有限公司拉萨东环路第一证券营业部、东方财富证券股份有限公司拉萨东城区江苏大道证券营业部、东方财富证券股份有限公司山南香曲东路证券营业部 |
| `N周二` | 擅长低吸和打板，短线趋势交易 | 中信证券股份有限公司杭州凤起路证券营业部 |
| `bike770` | 论坛知名短线选手，小资金做大的典范，曾完成四年一千倍的超级战绩。 | 国泰君安证券股份有限公司南宁民族大道证券营业部 |
| `Asking` |  | 兴业证券股份有限公司福州湖东路证券营业部 |
| `92科比` | 淘股吧知名选手，理解力惊人，完全理解投机本质，真正为交易而生。低吸、追涨、打板样样精通，是典型的打板高手，根据市场所处阶段切换手法。 | 兴业证券股份有限公司南京天元东路证券营业部 |

## hm_detail · 游资交易每日明细

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | 股票代码 |
| `ts_name` | str | 股票名称 |
| `buy_amount` | float | 买入金额（元） |
| `sell_amount` | float | 卖出金额（元） |
| `net_amount` | float | 净买卖（元） |
| `hm_name` | str | 游资名称 |
| `hm_orgs` | str | 关联机构（一般为营业部或机构专用） |
| `tag` | str | 标签 |

## ths_hot · THS热榜

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `data_type` | str | 数据类型 |
| `ts_code` | str | 股票代码 |
| `ts_name` | str | 股票名称 |
| `rank` | int | 排行 |
| `pct_change` | float | 涨跌幅% |
| `current_price` | float | 当前价格 |
| `concept` | str | 标签 |
| `rank_reason` | str | 上榜解读 |
| `hot` | float | 热度值 |
| `rank_time` | str | 排行榜获取时间 |

## dc_hot · DC热榜

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `data_type` | str | 数据类型 |
| `ts_code` | str | 股票代码 |
| `ts_name` | str | 股票名称 |
| `rank` | int | 排行或者热度 |
| `pct_change` | float | 涨跌幅% |
| `current_price` | float | 当前价 |
| `rank_time` | str | 排行榜获取时间 |

## tdx_index · TDX概念板块分类

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 板块代码 |
| `trade_date` | str | 交易日期 |
| `name` | str | 板块名称 |
| `idx_type` | str | 板块类型 |
| `idx_count` | int | 成分个数 |
| `total_share` | float | 总股本(亿) |
| `float_share` | float | 流通股(亿) |
| `total_mv` | float | 总市值(亿) |
| `float_mv` | float | 流通市值(亿) |

## tdx_member · TDX概念板块成分

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 板块代码 |
| `trade_date` | str | 交易日期 |
| `con_code` | str | 成分股票代码 |
| `con_name` | str | 成分股票名称 |

## tdx_daily · TDX概念板块行情

可查询：True；字段数：38。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 板块代码 |
| `trade_date` | str | 交易日期 |
| `close` | float | 收盘点位 |
| `open` | float | 开盘点位 |
| `high` | float | 最高点位 |
| `low` | float | 最低点位 |
| `pre_close` | float | 昨日收盘点 |
| `change` | float | 涨跌点位 |
| `pct_change` | float | 涨跌幅% |
| `vol` | float | 成交量（手） |
| `amount` | float | 成交额（万元）, 对于期货指数，该字段存储持仓量 |
| `rise` | str | 收盘涨速% |
| `vol_ratio` | float | 量比 |
| `turnover_rate` | float | 换手% |
| `swing` | float | 振幅% |
| `up_num` | int | 上涨家数 |
| `down_num` | int | 下跌家数 |
| `limit_up_num` | int | 涨停家数 |
| `limit_down_num` | int | 跌停家数 |
| `lu_days` | int | 连涨天数 |
| `3day` | float | 3日涨幅% |
| `5day` | float | 5日涨幅% |
| `10day` | float | 10日涨幅% |
| `20day` | float | 20日涨幅% |
| `60day` | float | 60日涨幅% |
| `mtd` | float | 月初至今% |
| `ytd` | float | 年初至今% |
| `1year` | float | 一年涨幅% |
| `pe` | str | 市盈率 |
| `pb` | str | 市净率 |
| `float_mv` | float | 流通市值(亿) |
| `ab_total_mv` | float | AB股总市值（亿） |
| `float_share` | float | 流通股(亿) |
| `total_share` | float | 总股本(亿) |
| `bm_buy_net` | float | 主买净额(元) |
| `bm_buy_ratio` | float | 主买占比% |
| `bm_net` | float | 主力净额 |
| `bm_ratio` | float | 主力占比% |

## kpl_list · 榜单数据（KP）

可查询：True；字段数：24。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 代码 |
| `name` | str | 名称 |
| `trade_date` | str | 交易时间 |
| `lu_time` | str | 涨停时间 |
| `ld_time` | str | 跌停时间 |
| `open_time` | str | 开板时间 |
| `last_time` | str | 最后涨停时间 |
| `lu_desc` | str | 涨停原因 |
| `tag` | str | 标签 |
| `theme` | str | 板块 |
| `net_change` | float | 主力净额(元) |
| `bid_amount` | float | 竞价成交额(元) |
| `status` | str | 状态（N连板） |
| `bid_change` | float | 竞价净额 |
| `bid_turnover` | float | 竞价换手% |
| `lu_bid_vol` | float | 涨停委买额 |
| `pct_chg` | float | 涨跌幅% |
| `bid_pct_chg` | float | 竞价涨幅% |
| `rt_pct_chg` | float | 实时涨幅% |
| `limit_order` | float | 封单 |
| `amount` | float | 成交额 |
| `turnover_rate` | float | 换手率% |
| `free_float` | float | 实际流通 |
| `lu_limit_order` | float | 最大封单 |

## kpl_concept_cons · 题材成分（KP）

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 题材ID |
| `name` | str | 题材名称 |
| `con_name` | str | 股票名称 |
| `con_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `desc` | str | 描述 |
| `hot_num` | int | 人气值 |

## doc_384 · ETF专题

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## etf_basic · ETF基本信息

可查询：True；字段数：14。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 基金交易代码 |
| `csname` | str | ETF中文简称 |
| `extname` | str | ETF扩位简称(对应交易所简称) |
| `cname` | str | 基金中文全称 |
| `index_code` | str | ETF基准指数代码 |
| `index_name` | str | ETF基准指数中文全称 |
| `setup_date` | str | 设立日期（格式：YYYYMMDD） |
| `list_date` | str | 上市日期（格式：YYYYMMDD） |
| `list_status` | str | 存续状态（L上市 D退市 P待上市） |
| `exchange` | str | 交易所（上交所SH 深交所SZ） |
| `mgr_name` | str | 基金管理人简称 |
| `custod_name` | str | 基金托管人名称 |
| `mgt_fee` | float | 基金管理人收取的费用 |
| `etf_type` | str | 基金投资通道类型（境内、QDII） |

## etf_index · ETF跟踪指数

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 指数代码 |
| `indx_name` | str | 指数全称 |
| `indx_csname` | str | 指数简称 |
| `pub_party_name` | str | 指数发布机构 |
| `pub_date` | str | 指数发布日期 |
| `base_date` | str | 指数基日 |
| `bp` | float | 指数基点(点) |
| `adj_circle` | str | 指数成份证券调整周期 |

## rt_etf_min · ETF实时分钟

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `time` | None | 交易时间 |
| `open` | float | 开盘价 |
| `close` | float | 收盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `vol` | float | 成交量(股） |
| `amount` | float | 成交额（元） |

## rt_etf_min_daily · ETF实时分钟-日累计

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `time` | None | 交易时间 |
| `open` | float | 开盘价 |
| `close` | float | 收盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `vol` | float | 成交量(股） |
| `amount` | float | 成交额（元） |

## etf_mins · ETF历史分钟

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | ETF代码 |
| `trade_time` | str | 交易时间 |
| `open` | float | 开盘价 |
| `close` | float | 收盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `vol` | int | 成交量（股） |
| `amount` | float | 成交金额（元） |

## rt_etf_k · ETF实时日线

可查询：True；字段数：15。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | ETF代码 |
| `name` | None | ETF名称 |
| `pre_close` | float | 昨收价（元） |
| `high` | float | 最高价（元） |
| `open` | float | 开盘价（元） |
| `low` | float | 最低价（元） |
| `close` | float | 收盘价（最新价） |
| `vol` | int | 成交量（股） |
| `amount` | int | 成交金额（元） |
| `num` | int | 开盘以来成交笔数 |
| `ask_price1` | float | 委托卖价（元） |
| `ask_volume1` | int | 委托卖量（股） |
| `bid_price1` | float | 委托买价（元） |
| `bid_volume1` | int | 委托买量（股） |
| `trade_time` | str | 交易时间 |

## fund_daily · ETF日线行情

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `trade_date` | str | 交易日期 |
| `open` | float | 开盘价(元) |
| `high` | float | 最高价(元) |
| `low` | float | 最低价(元) |
| `close` | float | 收盘价(元) |
| `pre_close` | float | 昨收盘价(元) |
| `change` | float | 涨跌额(元) |
| `pct_chg` | float | 涨跌幅(%) |
| `vol` | float | 成交量(手) |
| `amount` | float | 成交额(千元) |

## etf_auction · ETF当日集合竞价

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `vol` | int | 成交量 |
| `price` | float | 成交均价（元） |
| `amount` | float | 成交金额（元） |
| `pre_close` | float | 昨收价 |
| `volume_ratio` | float | 量比 |

## fund_adj · ETF复权因子

可查询：True；字段数：3。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | ts基金代码 |
| `trade_date` | str | 交易日期 |
| `adj_factor` | float | 复权因子 |

## etf_limit · ETF每日涨跌停价格

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | 合约代码 |
| `pre_close` | float | 昨日收盘价 |
| `up_limit` | float | 涨停价 |
| `down_limit` | float | 跌停价 |
| `asset_type` | str | 类型 ETF |
| `exchange` | str | 交易所：SSE/SZSE |

## fund_factor_pro · 技术面因子(专业版)

可查询：True；字段数：90。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 基金代码 |
| `trade_date` | str | 交易日期 |
| `trade_date_doris` | None | 日期 |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `close` | float | 收盘价 |
| `pre_close` | float | 昨收价 |
| `change` | float | 涨跌额 |
| `pct_change` | float | 涨跌幅 （未复权，如果是复权请用 通用行情接口 ） |
| `vol` | float | 成交量 （手） |
| `amount` | float | 成交额 （千元） |
| `asi_bfq` | float | 振动升降指标-OPEN, CLOSE, HIGH, LOW, M1=26, M2=10 |
| `asit_bfq` | float | 振动升降指标-OPEN, CLOSE, HIGH, LOW, M1=26, M2=10 |
| `atr_bfq` | float | 真实波动N日平均值-CLOSE, HIGH, LOW, N=20 |
| `bbi_bfq` | float | BBI多空指标-CLOSE, M1=3, M2=6, M3=12, M4=20 |
| `bias1_bfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `bias2_bfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `bias3_bfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `boll_lower_bfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `boll_mid_bfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `boll_upper_bfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `brar_ar_bfq` | float | BRAR情绪指标-OPEN, CLOSE, HIGH, LOW, M1=26 |
| `brar_br_bfq` | float | BRAR情绪指标-OPEN, CLOSE, HIGH, LOW, M1=26 |
| `cci_bfq` | float | 顺势指标又叫CCI指标-CLOSE, HIGH, LOW, N=14 |
| `cr_bfq` | float | CR价格动量指标-CLOSE, HIGH, LOW, N=20 |
| `dfma_dif_bfq` | float | 平行线差指标-CLOSE, N1=10, N2=50, M=10 |
| `dfma_difma_bfq` | float | 平行线差指标-CLOSE, N1=10, N2=50, M=10 |
| `dmi_adx_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_adxr_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_mdi_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_pdi_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `downdays` | float | 连跌天数 |
| `updays` | float | 连涨天数 |
| `dpo_bfq` | float | 区间震荡线-CLOSE, M1=20, M2=10, M3=6 |
| `madpo_bfq` | float | 区间震荡线-CLOSE, M1=20, M2=10, M3=6 |
| `ema_bfq_10` | float | 指数移动平均-N=10 |
| `ema_bfq_20` | float | 指数移动平均-N=20 |
| `ema_bfq_250` | float | 指数移动平均-N=250 |
| `ema_bfq_30` | float | 指数移动平均-N=30 |
| `ema_bfq_5` | float | 指数移动平均-N=5 |
| `ema_bfq_60` | float | 指数移动平均-N=60 |
| `ema_bfq_90` | float | 指数移动平均-N=90 |
| `emv_bfq` | float | 简易波动指标-HIGH, LOW, VOL, N=14, M=9 |
| `maemv_bfq` | float | 简易波动指标-HIGH, LOW, VOL, N=14, M=9 |
| `expma_12_bfq` | float | EMA指数平均数指标-CLOSE, N1=12, N2=50 |
| `expma_50_bfq` | float | EMA指数平均数指标-CLOSE, N1=12, N2=50 |
| `kdj_bfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `kdj_d_bfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `kdj_k_bfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `ktn_down_bfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `ktn_mid_bfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `ktn_upper_bfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `lowdays` | float | LOWRANGE(LOW)表示当前最低价是近多少周期内最低价的最小值 |
| `topdays` | float | TOPRANGE(HIGH)表示当前最高价是近多少周期内最高价的最大值 |
| `ma_bfq_10` | float | 简单移动平均-N=10 |
| `ma_bfq_20` | float | 简单移动平均-N=20 |
| `ma_bfq_250` | float | 简单移动平均-N=250 |
| `ma_bfq_30` | float | 简单移动平均-N=30 |
| `ma_bfq_5` | float | 简单移动平均-N=5 |
| `ma_bfq_60` | float | 简单移动平均-N=60 |
| `ma_bfq_90` | float | 简单移动平均-N=90 |
| `macd_bfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `macd_dea_bfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `macd_dif_bfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `mass_bfq` | float | 梅斯线-HIGH, LOW, N1=9, N2=25, M=6 |
| `ma_mass_bfq` | float | 梅斯线-HIGH, LOW, N1=9, N2=25, M=6 |
| `mfi_bfq` | float | MFI指标是成交量的RSI指标-CLOSE, HIGH, LOW, VOL, N=14 |
| `mtm_bfq` | float | 动量指标-CLOSE, N=12, M=6 |
| `mtmma_bfq` | float | 动量指标-CLOSE, N=12, M=6 |
| `obv_bfq` | float | 能量潮指标-CLOSE, VOL |
| `psy_bfq` | float | 投资者对股市涨跌产生心理波动的情绪指标-CLOSE, N=12, M=6 |
| `psyma_bfq` | float | 投资者对股市涨跌产生心理波动的情绪指标-CLOSE, N=12, M=6 |
| `roc_bfq` | float | 变动率指标-CLOSE, N=12, M=6 |
| `maroc_bfq` | float | 变动率指标-CLOSE, N=12, M=6 |
| `rsi_bfq_12` | float | RSI指标-CLOSE, N=12 |
| `rsi_bfq_24` | float | RSI指标-CLOSE, N=24 |
| `rsi_bfq_6` | float | RSI指标-CLOSE, N=6 |
| `taq_down_bfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `taq_mid_bfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `taq_up_bfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `trix_bfq` | float | 三重指数平滑平均线-CLOSE, M1=12, M2=20 |
| `trma_bfq` | float | 三重指数平滑平均线-CLOSE, M1=12, M2=20 |
| `vr_bfq` | float | VR容量比率-CLOSE, VOL, M1=26 |
| `wr_bfq` | float | W&R 威廉指标-CLOSE, HIGH, LOW, N=10, N1=6 |
| `wr1_bfq` | float | W&R 威廉指标-CLOSE, HIGH, LOW, N=10, N1=6 |
| `xsii_td1_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td2_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td3_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td4_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |

## etf_share_size · ETF份额规模

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | ETF代码 |
| `etf_name` | str | 基金名称 |
| `total_share` | float | 总份额（万份） |
| `total_size` | float | 总规模（万元） |
| `nav` | float | 基金份额净值(元) |
| `close` | float | 收盘价（元） |
| `exchange` | str | 交易所（SSE上交所 SZSE深交所 BSE北交所） |

## rt_etf_sz_iopv · ETF实时参考

可查询：True；字段数：12。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_time` | datetime | 交易时间 |
| `ts_code` | str | ETF代码 |
| `vol` | float | 成交量（份） |
| `num` | int | 成交笔数 |
| `amount` | float | 成交金额（元） |
| `price` | float | 最新价（元） |
| `iopv` | float | 最近参考净值 |
| `pre_iopv` | float | 前一日参考净值 |
| `buy_num` | int | 申购笔数 |
| `buy_vol` | float | 申购买量(份) |
| `sell_num` | int | 赎回笔数 |
| `sell_vol` | float | 赎回买量（份） |

## etf_sh_cons · 每日篮子组合(沪市PCF）

可查询：True；字段数：10。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | ETF代码 |
| `con_code` | str | 成分代码 |
| `con_name` | str | 成分名称 |
| `qty` | int | 股票数量(股) |
| `sub_flag` | str | 现金替代标志：允许;必须 |
| `cpr` | float | 申购现金替代溢价比率（%） |
| `rdr` | float | 赎回现金替代折价比率（%） |
| `sca` | float | 替代金额(人民币元) |
| `exchange` | str | 交易所代码 HK港交所 SH上交所 SZ深交所 OTH其他 BJ北交所 IB银行间 SGEX上海黄金交易所 |

## etf_sz_cons · 每日篮子组合(深市PCF）

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | ETF代码 |
| `con_code` | str | 成分代码 |
| `con_name` | str | 成分名称 |
| `qty` | int | 股票数量(股) |
| `sub_flag` | str | 现金替代标志：允许;必须 |
| `cpr` | float | 申购现金替代保证金率（%） |
| `rdr` | float | 赎回现金替代保证金率（%） |
| `sub_cc` | float | 申购替代金额(人民币元) |
| `red_cc` | float | 赎回替代金额(人民币元) |
| `exchange` | str | 交易所代码 HK港交所 SH上交所 SZ深交所 OTH其他 BJ北交所 IB银行间 SGEX上海黄金交易所 |

## etf_bs_sh_detail · ETF申赎清单明细(沪市)

可查询：True；字段数：16。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ann_date` | str | 披露日期（格式：YYYYMMDD） |
| `trade_date` | str | 交易日日期（格式：YYYYMMDD） |
| `ts_code` | str | ETF代码 |
| `etf_name` | str | 基金名称 |
| `comp_name` | str | 基金管理公司名称 |
| `pre_cash_component` | str | 现金差额(元) |
| `navpercu` | str | 最小申购、赎回单位净值(元) |
| `nav` | float | 基金份额净值(元) |
| `estimated_cash_component` | float | 预估现金差额 |
| `max_cash_ratio` | float | 现金替代比例上限(%) |
| `creation_limit` | str | 申购上限 |
| `redemption_limit` | str | 赎回上限 |
| `publish_iopv` | str | 是否需要公布IOPV |
| `creation_redemption_unit` | int | 最小申购、赎回单位(份) |
| `creation_redemption` | str | 申购赎回的允许情况 |
| `etf_class` | str | ETF分类：01沪市单市场股票ETF、02债券ETF、03跨市场股票ETF、05货币ETF、06黄金ETF、08沪港深ETF、09科创板ETF、31科创创业ETF、32科创债ETF、33港股通ETF、37其他债券/可转债ETF |

## etf_bs_sz_detail · ETF申赎清单明细(深市)

可查询：True；字段数：15。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ann_date` | str | 披露日期（格式：YYYYMMDD） |
| `trade_date` | str | 交易日日期（格式：YYYYMMDD） |
| `ts_code` | str | ETF代码 |
| `etf_name` | str | 基金名称 |
| `comp_name` | str | 基金管理公司名称 |
| `pre_cash_component` | str | 现金差额(元) |
| `navpercu` | str | 最小申购、赎回单位净值(元) |
| `nav` | float | 基金份额净值(元) |
| `estimated_cash_component` | float | 预估现金差额 |
| `max_cash_ratio` | float | 现金替代比例上限(%) |
| `creation_limit` | str | 申购上限 |
| `redemption_limit` | str | 赎回上限 |
| `publish_iopv` | str | 是否需要公布IOPV |
| `creation_redemption_unit` | int | 最小申购、赎回单位(份) |
| `creation_redemption` | str | 申购赎回的允许情况 |

## doc_93 · 指数专题

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## index_basic · 指数基本信息

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## index_daily · 指数日线行情

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## rt_idx_k · 指数实时日线

可查询：True；字段数：10。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 指数代码 |
| `name` | str | 指数名称 |
| `trade_time` | str | 交易时间 |
| `close` | float | 现价 |
| `pre_close` | float | 昨收 |
| `high` | float | 最高价 |
| `open` | float | 开盘价 |
| `low` | float | 最低价 |
| `vol` | float | 成交量 |
| `amount` | float | 成交金额（元） |

## rt_idx_min · 指数实时分钟

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `time` | None | 交易时间 |
| `open` | float | 开盘价 |
| `close` | float | 收盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `vol` | float | 成交量(股） |
| `amount` | float | 成交额（元） |

## index_weekly · 指数周线行情

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS指数代码 |
| `trade_date` | str | 交易日 |
| `close` | float | 收盘点位 |
| `open` | float | 开盘点位 |
| `high` | float | 最高点位 |
| `low` | float | 最低点位 |
| `pre_close` | float | 昨日收盘点 |
| `change` | float | 涨跌点位 |
| `pct_chg` | float | 涨跌幅 |
| `vol` | float | 成交量（手） |
| `amount` | float | 成交额（千元） |

## idx_mins · 指数历史分钟

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 指数代码 |
| `trade_time` | str | 交易时间 |
| `open` | float | 开盘价 |
| `close` | float | 收盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `vol` | int | 成交量(股) |
| `amount` | float | 成交金额（元） |

## index_monthly · 指数月线行情

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS指数代码 |
| `trade_date` | str | 交易日 |
| `close` | float | 收盘点位 |
| `open` | float | 开盘点位 |
| `high` | float | 最高点位 |
| `low` | float | 最低点位 |
| `pre_close` | float | 昨日收盘点 |
| `change` | float | 涨跌点位 |
| `pct_chg` | float | 涨跌幅 |
| `vol` | float | 成交量（手） |
| `amount` | float | 成交额（千元） |

## index_weight · 指数成分和权重

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## index_dailybasic · 大盘指数每日指标

可查询：True；字段数：12。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `trade_date` | str | 交易日期 |
| `total_mv` | float | 当日总市值（元） |
| `float_mv` | float | 当日流通市值（元） |
| `total_share` | float | 当日总股本（股） |
| `float_share` | float | 当日流通股本（股） |
| `free_share` | float | 当日自由流通股本（股） |
| `turnover_rate` | float | 换手率 |
| `turnover_rate_f` | float | 换手率(基于自由流通股本) |
| `pe` | float | 市盈率（MV_TOTALV/∑最新年报归母普通股东净利润） |
| `pe_ttm` | float | 市盈率TTM（最新价除以最近4个季度的每股收益） |
| `pb` | float | 市净率（MV_TOTALV/∑最新归母普通股东权益） |

## index_classify · 申万行业分类

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `index_code` | str | 指数代码 |
| `industry_name` | str | 行业名称 |
| `parent_code` | str | 父级代码 |
| `level` | str | 行业层级 |
| `industry_code` | str | 行业代码 |
| `is_pub` | str | 是否发布了指数 |
| `src` | str | 行业分类（SW申万） |

## index_member_all · 申万行业成分（分级）

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `l1_code` | str | 一级行业代码 |
| `l1_name` | str | 一级行业名称 |
| `l2_code` | str | 二级行业代码 |
| `l2_name` | str | 二级行业名称 |
| `l3_code` | str | 三级行业代码 |
| `l3_name` | str | 三级行业名称 |
| `ts_code` | str | 成分股票代码 |
| `name` | str | 成分股票名称 |
| `in_date` | str | 纳入日期 |
| `out_date` | str | 剔除日期 |
| `is_new` | str | 是否最新Y是N否 |

## sw_daily · 申万日线行情

可查询：True；字段数：15。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 指数代码 |
| `trade_date` | str | 交易日期 |
| `name` | str | 指数名称 |
| `open` | float | 开盘点位 |
| `low` | float | 最低点位 |
| `high` | float | 最高点位 |
| `close` | float | 收盘点位 |
| `change` | float | 涨跌点位 |
| `pct_change` | float | 涨跌幅 |
| `vol` | float | 成交量（万股） |
| `amount` | float | 成交额（万元） |
| `pe` | float | 市盈率 |
| `pb` | float | 市净率 |
| `float_mv` | float | 流通市值（万元） |
| `total_mv` | float | 总市值（万元） |

## rt_sw_k · 申万实时行情

可查询：True；字段数：10。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 指数代码 |
| `name` | str | 指数名称 |
| `trade_time` | str | 交易时间 |
| `close` | float | 现价 |
| `pre_close` | float | 昨收 |
| `high` | float | 最高价 |
| `open` | float | 开盘价 |
| `low` | float | 最低价 |
| `vol` | float | 成交量（股） |
| `amount` | float | 成交金额（元） |

## sw_mins · SW历史分钟

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 指数代码 |
| `trade_time` | str | 交易时间 |
| `open` | float | 开盘点数 |
| `close` | float | 收盘点数 |
| `high` | float | 最高点数 |
| `low` | float | 最低点数 |
| `amount` | float | 成交金额（元） |
| `vol` | float | 成交量（股） |

## ci_index_member · 中信行业成分

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `l1_code` | str | 一级行业代码 |
| `l1_name` | str | 一级行业名称 |
| `l2_code` | str | 二级行业代码 |
| `l2_name` | str | 二级行业名称 |
| `l3_code` | str | 三级行业代码 |
| `l3_name` | str | 三级行业名称 |
| `ts_code` | str | 成分股票代码 |
| `name` | str | 成分股票名称 |
| `in_date` | str | 纳入日期 |
| `out_date` | str | 剔除日期 |
| `is_new` | str | 是否最新Y是N否 |

## ci_daily · 中信行业指数日行情

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 指数代码 |
| `trade_date` | str | 交易日期 |
| `open` | float | 开盘点位 |
| `low` | float | 最低点位 |
| `high` | float | 最高点位 |
| `close` | float | 收盘点位 |
| `pre_close` | float | 昨日收盘点位 |
| `change` | float | 涨跌点位 |
| `pct_change` | float | 涨跌幅 |
| `vol` | float | 成交量（万股） |
| `amount` | float | 成交额（万元） |

## ci_index_weight_d · 中信指数日度成分权重

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 指数代码 |
| `con_code` | str | 成分代码 |
| `trade_date` | str | 交易日期（YYYYMMDD格式） |
| `index_type` | str | 指数类别：l1:一级行业指数;l2:二级行业指数;l3:三级行业指数; |
| `weight` | float | 权重 |

## index_global · 国际主要指数

可查询：True；字段数：12。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS指数代码 |
| `trade_date` | str | 交易日 |
| `open` | float | 开盘点位 |
| `close` | float | 收盘点位 |
| `high` | float | 最高点位 |
| `low` | float | 最低点位 |
| `pre_close` | float | 昨日收盘点 |
| `change` | float | 涨跌点位 |
| `pct_chg` | float | 涨跌幅 |
| `swing` | float | 振幅 |
| `vol` | float | 成交量 （大部分无此项数据） |
| `amount` | float | 成交额 （大部分无此项数据） |

## idx_factor_pro · 指数技术面因子(专业版)

可查询：True；字段数：89。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 指数代码 |
| `trade_date` | str | 交易日期 |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `close` | float | 收盘价 |
| `pre_close` | float | 昨收价 |
| `change` | float | 涨跌额 |
| `pct_change` | float | 涨跌幅 （未复权，如果是复权请用 通用行情接口 ） |
| `vol` | float | 成交量 （手） |
| `amount` | float | 成交额 （千元） |
| `asi_bfq` | float | 振动升降指标-OPEN, CLOSE, HIGH, LOW, M1=26, M2=10 |
| `asit_bfq` | float | 振动升降指标-OPEN, CLOSE, HIGH, LOW, M1=26, M2=10 |
| `atr_bfq` | float | 真实波动N日平均值-CLOSE, HIGH, LOW, N=20 |
| `bbi_bfq` | float | BBI多空指标-CLOSE, M1=3, M2=6, M3=12, M4=20 |
| `bias1_bfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `bias2_bfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `bias3_bfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `boll_lower_bfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `boll_mid_bfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `boll_upper_bfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `brar_ar_bfq` | float | BRAR情绪指标-OPEN, CLOSE, HIGH, LOW, M1=26 |
| `brar_br_bfq` | float | BRAR情绪指标-OPEN, CLOSE, HIGH, LOW, M1=26 |
| `cci_bfq` | float | 顺势指标又叫CCI指标-CLOSE, HIGH, LOW, N=14 |
| `cr_bfq` | float | CR价格动量指标-CLOSE, HIGH, LOW, N=20 |
| `dfma_dif_bfq` | float | 平行线差指标-CLOSE, N1=10, N2=50, M=10 |
| `dfma_difma_bfq` | float | 平行线差指标-CLOSE, N1=10, N2=50, M=10 |
| `dmi_adx_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_adxr_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_mdi_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_pdi_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `downdays` | float | 连跌天数 |
| `updays` | float | 连涨天数 |
| `dpo_bfq` | float | 区间震荡线-CLOSE, M1=20, M2=10, M3=6 |
| `madpo_bfq` | float | 区间震荡线-CLOSE, M1=20, M2=10, M3=6 |
| `ema_bfq_10` | float | 指数移动平均-N=10 |
| `ema_bfq_20` | float | 指数移动平均-N=20 |
| `ema_bfq_250` | float | 指数移动平均-N=250 |
| `ema_bfq_30` | float | 指数移动平均-N=30 |
| `ema_bfq_5` | float | 指数移动平均-N=5 |
| `ema_bfq_60` | float | 指数移动平均-N=60 |
| `ema_bfq_90` | float | 指数移动平均-N=90 |
| `emv_bfq` | float | 简易波动指标-HIGH, LOW, VOL, N=14, M=9 |
| `maemv_bfq` | float | 简易波动指标-HIGH, LOW, VOL, N=14, M=9 |
| `expma_12_bfq` | float | EMA指数平均数指标-CLOSE, N1=12, N2=50 |
| `expma_50_bfq` | float | EMA指数平均数指标-CLOSE, N1=12, N2=50 |
| `kdj_bfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `kdj_d_bfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `kdj_k_bfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `ktn_down_bfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `ktn_mid_bfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `ktn_upper_bfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `lowdays` | float | LOWRANGE(LOW)表示当前最低价是近多少周期内最低价的最小值 |
| `topdays` | float | TOPRANGE(HIGH)表示当前最高价是近多少周期内最高价的最大值 |
| `ma_bfq_10` | float | 简单移动平均-N=10 |
| `ma_bfq_20` | float | 简单移动平均-N=20 |
| `ma_bfq_250` | float | 简单移动平均-N=250 |
| `ma_bfq_30` | float | 简单移动平均-N=30 |
| `ma_bfq_5` | float | 简单移动平均-N=5 |
| `ma_bfq_60` | float | 简单移动平均-N=60 |
| `ma_bfq_90` | float | 简单移动平均-N=90 |
| `macd_bfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `macd_dea_bfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `macd_dif_bfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `mass_bfq` | float | 梅斯线-HIGH, LOW, N1=9, N2=25, M=6 |
| `ma_mass_bfq` | float | 梅斯线-HIGH, LOW, N1=9, N2=25, M=6 |
| `mfi_bfq` | float | MFI指标是成交量的RSI指标-CLOSE, HIGH, LOW, VOL, N=14 |
| `mtm_bfq` | float | 动量指标-CLOSE, N=12, M=6 |
| `mtmma_bfq` | float | 动量指标-CLOSE, N=12, M=6 |
| `obv_bfq` | float | 能量潮指标-CLOSE, VOL |
| `psy_bfq` | float | 投资者对股市涨跌产生心理波动的情绪指标-CLOSE, N=12, M=6 |
| `psyma_bfq` | float | 投资者对股市涨跌产生心理波动的情绪指标-CLOSE, N=12, M=6 |
| `roc_bfq` | float | 变动率指标-CLOSE, N=12, M=6 |
| `maroc_bfq` | float | 变动率指标-CLOSE, N=12, M=6 |
| `rsi_bfq_12` | float | RSI指标-CLOSE, N=12 |
| `rsi_bfq_24` | float | RSI指标-CLOSE, N=24 |
| `rsi_bfq_6` | float | RSI指标-CLOSE, N=6 |
| `taq_down_bfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `taq_mid_bfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `taq_up_bfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `trix_bfq` | float | 三重指数平滑平均线-CLOSE, M1=12, M2=20 |
| `trma_bfq` | float | 三重指数平滑平均线-CLOSE, M1=12, M2=20 |
| `vr_bfq` | float | VR容量比率-CLOSE, VOL, M1=26 |
| `wr_bfq` | float | W&R 威廉指标-CLOSE, HIGH, LOW, N=10, N1=6 |
| `wr1_bfq` | float | W&R 威廉指标-CLOSE, HIGH, LOW, N=10, N1=6 |
| `xsii_td1_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td2_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td3_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td4_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |

## daily_info · 沪深市场每日交易统计

可查询：True；字段数：14。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | 市场代码 |
| `ts_name` | str | 市场名称 |
| `com_count` | int | 挂牌数 |
| `total_share` | float | 总股本（亿股） |
| `float_share` | float | 流通股本（亿股） |
| `total_mv` | float | 总市值（亿元） |
| `float_mv` | float | 流通市值（亿元） |
| `amount` | float | 交易金额（亿元） |
| `vol` | float | 成交量（亿股） |
| `trans_count` | int | 成交笔数（万笔） |
| `pe` | float | 平均市盈率 |
| `tr` | float | 换手率（％），注：深交所暂无此列 |
| `exchange` | str | 交易所（SH上交所 SZ深交所） |

## sz_daily_info · 深圳市场每日交易情况

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str |  |
| `ts_code` | str | 市场类型 |
| `count` | int | 股票个数 |
| `amount` | float | 成交金额 |
| `vol` | int | 成交量 |
| `total_share` | float | 总股本 |
| `total_mv` | float | 总市值 |
| `float_share` | float | 流通股票 |
| `float_mv` | float | 流通市值 |

## vix_index · 美股恐慌指数行情

可查询：True；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `high` | str | 最高价 |
| `low` | str | 最低价 |
| `open` | str | 开盘价 |
| `close` | str | 收盘价 |
| `pct_change` | str | 涨跌幅 |

## idx_anns · 指数公司公告

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ann_date` | str | 公告日期 |
| `title` | str | 标题 |
| `url` | str | 链接 |
| `source` | str | 来源 |
| `type` | str | 类型(指数发布、指数修订、指数更名、其他） |

## doc_18 · 公募基金

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## fund_basic · 基金列表

可查询：True；字段数：25。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 基金代码 |
| `name` | str | 简称 |
| `management` | str | 管理人 |
| `custodian` | str | 托管人 |
| `fund_type` | str | 投资类型 |
| `found_date` | str | 成立日期 |
| `due_date` | str | 到期日期 |
| `list_date` | str | 上市时间 |
| `issue_date` | str | 发行日期 |
| `delist_date` | str | 退市日期 |
| `issue_amount` | float | 发行份额(亿) |
| `m_fee` | float | 管理费 |
| `c_fee` | float | 托管费 |
| `duration_year` | float | 存续期 |
| `p_value` | float | 面值 |
| `min_amount` | float | 起点金额(万元) |
| `exp_return` | float | 预期收益率 |
| `benchmark` | str | 业绩比较基准 |
| `status` | str | 存续状态D摘牌/已到期 I发行 L已上市/存续中 |
| `invest_type` | str | 投资风格 |
| `type` | str | 基金类型 |
| `trustee` | str | 受托人 |
| `purc_startdate` | str | 日常申购起始日 |
| `redm_startdate` | str | 日常赎回起始日 |
| `market` | str | E场内O场外 |

## fund_company · 基金管理人

可查询：True；字段数：18。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `name` | str | 基金公司名称 |
| `shortname` | str | 简称 |
| `short_enname` | str | 英文缩写 |
| `province` | str | 省份 |
| `city` | str | 城市 |
| `address` | str | 注册地址 |
| `phone` | str | 电话 |
| `office` | str | 办公地址 |
| `website` | str | 公司网址 |
| `chairman` | str | 法人代表 |
| `manager` | str | 总经理 |
| `reg_capital` | float | 注册资本 |
| `setup_date` | str | 成立日期 |
| `end_date` | str | 公司终止日期 |
| `employees` | float | 员工总数 |
| `main_business` | str | 主要产品及业务 |
| `org_code` | str | 组织机构代码 |
| `credit_code` | str | 统一社会信用代码 |

## fund_manager · 基金经理

可查询：True；字段数：10。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 基金代码 |
| `ann_date` | str | 公告日期 |
| `name` | str | 基金经理姓名 |
| `gender` | str | 性别 F:女 M:男 |
| `birth_year` | str | 出生年份 |
| `edu` | str | 学历 |
| `nationality` | str | 国籍 |
| `begin_date` | str | 任职日期 |
| `end_date` | str | 离任日期 |
| `resume` | str | 简历 |

## mkt_idx_bmk · 基金业绩基准

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `symbol` | str | 代码 |
| `name` | str | 指数简称 |
| `fullname` | str | 指数名称 |
| `bmk_level` | str | 基准库分层 一类库、二类库 |
| `bmk_type` | str | 基准类型 策略、宽基、行业主题 |
| `bmk_src` | str | 指数编制机构 |
| `idx_type` | str | 指数类型 策略类指数；规模类指数；主题类指数；综合类指数；行业类指数；风格类指数 |

## fund_share · 基金规模

可查询：True；字段数：3。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 基金代码，支持多只基金同时提取，用逗号分隔 |
| `trade_date` | str | 交易（变动）日期，格式YYYYMMDD |
| `fd_share` | float | 基金份额（万） |

## fund_nav · 基金净值

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `ann_date` | str | 公告日期 |
| `nav_date` | str | 净值日期 |
| `unit_nav` | float | 单位净值 |
| `accum_nav` | float | 累计净值 |
| `accum_div` | float | 累计分红 |
| `net_asset` | float | 资产净值 |
| `total_netasset` | float | 合计资产净值 |
| `adj_nav` | float | 复权单位净值 |

## fund_div · 基金分红

可查询：True；字段数：16。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `ann_date` | str | 公告日期 |
| `imp_anndate` | str | 分红实施公告日 |
| `base_date` | str | 分配收益基准日 |
| `div_proc` | str | 方案进度 |
| `record_date` | str | 权益登记日 |
| `ex_date` | str | 除息日 |
| `pay_date` | str | 派息日 |
| `earpay_date` | str | 收益支付日 |
| `net_ex_date` | str | 净值除权日 |
| `div_cash` | float | 每份基金份额派息(元) |
| `base_unit` | float | 基准基金份额(万份) |
| `ear_distr` | float | 可分配收益(元) |
| `ear_amount` | float | 收益分配金额(元) |
| `account_date` | str | 红利再投资到账日 |
| `base_year` | str | 份额基准年度 |

## fund_portfolio · 基金持仓

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS基金代码 |
| `ann_date` | str | 公告日期 |
| `end_date` | str | 截止日期 |
| `symbol` | str | 股票代码 |
| `mkv` | float | 持有股票市值(元) |
| `amount` | float | 持有股票数量（股） |
| `stk_mkv_ratio` | float | 占股票市值比 |
| `stk_float_ratio` | float | 占流通股本比例 |

## csrc_fund_new · 新发基金申报数据

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `title` | str | 基金申报标题 |
| `company` | str | 基金公司名称 |
| `fund_name` | str | 基金申报名称 |
| `type` | str | 基金类型(ETF,FOF,指数增强,债券型,混合型,股票型,货币型,普通指数,QDII,ETF联接,REITs) |
| `report_date` | str | 上报日期 |
| `status` | str | 状态(一次中止审查通知,一次书面反馈,一次恢复审查通知三次书面反馈,二次书面反馈,受理通知,接收书面回复,接收材料,接收补正材料,申请人主动撤销,行政许可决定书,补正通知) |
| `status_date` | str | 状态日期 |
| `report_category` | str | 分类(变更注册,申请注册) |
| `has_license` | None | 是否持证 |

## doc_134 · 期货数据

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## fut_basic · 合约信息

可查询：True；字段数：16。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 合约代码 |
| `symbol` | str | 交易标识 |
| `exchange` | str | 交易市场 |
| `name` | str | 中文简称 |
| `fut_code` | str | 合约产品代码 |
| `multiplier` | float | 合约乘数(只适用于国债期货、指数期货) |
| `trade_unit` | str | 交易计量单位 |
| `per_unit` | float | 交易单位(每手) |
| `quote_unit` | str | 报价单位 |
| `quote_unit_desc` | str | 最小报价单位说明 |
| `d_mode_desc` | str | 交割方式说明 |
| `list_date` | str | 上市日期 |
| `delist_date` | str | 最后交易日期 |
| `d_month` | str | 交割月份 |
| `last_ddate` | str | 最后交割日 |
| `trade_time_desc` | str | 交易时间说明 |

## fut_trade_cal · 期货交易日历

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `exchange` | str | 交易所 同参数部分描述 |
| `cal_date` | str | 日历日期 |
| `is_open` | int | 是否交易 0休市 1交易 |
| `pretrade_date` | str | 上一个交易日 |

## fut_daily · 期货日线行情

可查询：True；字段数：16。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS合约代码 |
| `trade_date` | str | 交易日期 |
| `pre_close` | float | 昨收盘价 |
| `pre_settle` | float | 昨结算价 |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `close` | float | 收盘价 |
| `settle` | float | 结算价 |
| `change1` | float | 涨跌1 收盘价-昨结算价 |
| `change2` | float | 涨跌2 结算价-昨结算价 |
| `vol` | float | 成交量(手) |
| `amount` | float | 成交金额(万元) |
| `oi` | float | 持仓量(手) |
| `oi_chg` | float | 持仓量变化 |
| `delv_settle` | float | 交割结算价 |

## fut_daily_adj · 期货复权行情

可查询：True；字段数：17。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `trade_date` | str | 交易代码 |
| `pre_close` | float | 昨收盘价 |
| `pre_settle` | float | 昨结算价 |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `close` | float | 收盘价 |
| `settle` | float | 结算价 |
| `change1` | float | 涨跌1,收盘价-昨结算价 |
| `change2` | float | 涨跌2,结算价-昨结算价 |
| `vol` | float | 成交量(手) |
| `amount` | float | 成交金额(万元) |
| `oi` | float | 持仓量(手) |
| `oi_chg` | float | 持仓量变化 |
| `delv_settle` | float | 交割结算价 |
| `exchange` | str | 交易所 |

## fut_adjfactor · 期货复权因子

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `exchange` | str | 交易所 |
| `trade_date` | str | 交易日（YYYYMMDD） |
| `adj_factor` | float | 累计复权因子 |

## fut_weekly_monthly · 期货周/月线行情(每日更新)

可查询：True；字段数：18。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 期货代码 |
| `trade_date` | str | 交易日期（每周五或者月末日期） |
| `end_date` | str | 计算截至日期 |
| `freq` | str | 频率(周week,月month) |
| `open` | float | (周/月)开盘价 |
| `high` | float | (周/月)最高价 |
| `low` | float | (周/月)最低价 |
| `close` | float | (周/月)收盘价 |
| `pre_close` | float | 前一(周/月)收盘价 |
| `settle` | float | (周/月)结算价 |
| `pre_settle` | float | 前一(周/月)结算价 |
| `vol` | float | (周/月)成交量(手) |
| `amount` | float | (周/月)成交金额(万元) |
| `oi` | float | (周/月)持仓量(手) |
| `oi_chg` | float | (周/月)持仓量变化 |
| `exchange` | str | 交易所 |
| `change1` | float | (周/月)涨跌1 收盘价-昨结算价 |
| `change2` | float | (周/月)涨跌2 结算价-昨结算价 |

## rt_fut_min · 实时分钟行情

可查询：True；字段数：10。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | str | 股票代码 |
| `freq` | str | 频度 |
| `time` | str | 交易时间 |
| `open` | float | 开盘价 |
| `close` | float | 收盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `vol` | int | 成交量 |
| `amount` | float | 成交金额 |
| `oi` | float | 持仓量 |

## fut_wsr · 仓单日报

可查询：True；字段数：18。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `symbol` | str | 产品代码 |
| `fut_name` | str | 产品名称 |
| `warehouse` | str | 仓库名称 |
| `wh_id` | str | 仓库编号 |
| `pre_vol` | int | 昨日仓单量 |
| `vol` | int | 今日仓单量 |
| `vol_chg` | int | 增减量 |
| `area` | str | 地区 |
| `year` | str | 年度 |
| `grade` | str | 等级 |
| `brand` | str | 品牌 |
| `place` | str | 产地 |
| `pd` | int | 升贴水 |
| `is_ct` | str | 是否折算仓单 |
| `unit` | str | 单位 |
| `exchange` | str | 交易所 |
| `fore_vol` | str | 有效预报 |

## fut_settle · 每日结算参数

可查询：True；字段数：14。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 合约代码 |
| `trade_date` | str | 交易日期 |
| `settle` | float | 结算价 |
| `trading_fee_rate` | float | 交易手续费率(%) |
| `trading_fee` | float | 交易手续费 |
| `delivery_fee` | float | 交割手续费 |
| `b_hedging_margin_rate` | float | 买套保交易保证金率(%) |
| `s_hedging_margin_rate` | float | 卖套保交易保证金率(%) |
| `long_margin_rate` | float | 买投机交易保证金率(%) |
| `short_margin_rate` | float | 卖投机交易保证金率(%) |
| `offset_today_fee` | float | 平今仓手续率(%) |
| `exchange` | str | 交易所 |
| `fee_unit` | str | 手续费单位 |
| `fee_type` | str | 手续费收取方式（绝对值、比例值） |

## ft_mins · 历史分钟行情

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_time` | str | 交易时间 |
| `open` | float | 开盘价（元） |
| `close` | float | 收盘价（元） |
| `high` | float | 最高价（元） |
| `low` | float | 最低价（元） |
| `vol` | int | 成交量（手） |
| `amount` | float | 成交金额（元） |
| `oi` | float | 持仓量（手） |

## doc_314 · 历史Tick行情

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## fut_holding · 每日持仓排名

可查询：True；字段数：10。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `symbol` | str | 合约代码或类型 |
| `broker` | str | 期货公司会员简称 |
| `vol` | int | 成交量 |
| `vol_chg` | int | 成交量变化 |
| `long_hld` | int | 持买仓量 |
| `long_chg` | int | 持买仓量变化 |
| `short_hld` | int | 持卖仓量 |
| `short_chg` | int | 持卖仓量变化 |
| `exchange` | str | 交易所 |

## fut_index_daily · 南华期货指数日线行情

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## fut_inv_weekly · 期货交易所库存周报

可查询：True；字段数：17。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 期货代码 |
| `trade_date` | str | 交易日期（YYYYMMDD） |
| `fut_name` | str | 品种名称 |
| `exchange` | str | 交易所 |
| `area` | str | 地区 |
| `warehouse` | str | 仓库名称 |
| `grade` | str | 品级/油种 |
| `pre_total` | float | 上周库存小计 |
| `pre_futures` | float | 上周库存期货 |
| `cur_total` | float | 本周库存小计 |
| `cur_futures` | float | 本周库存期货 |
| `chg_total` | float | 库存增减小计 |
| `chg_futures` | float | 库存增减期货 |
| `pre_capacity` | float | 可用库容量上周 |
| `cur_capacity` | float | 可用库容量本周 |
| `chg_capacity` | float | 可用库容量增减 |
| `unit` | str | 单位 |

## fut_rcpt_mat · 标准仓单到期数量

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期（YYYYMMDD） |
| `exchange` | str | 交易所 |
| `fut_code` | str | 期货代码 |
| `fut_name` | str | 品种名称 |
| `unit` | str | 单位 |
| `cur_month` | float | 当月到期数量 |
| `next_month` | float | 一个月到期数量 |
| `next_two_month` | float | 两个月到期数量 |

## fut_trade_param · 郑商所期货交易参数

可查询：True；字段数：12。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 合约代码或类型 |
| `trade_date` | str | 交易日期（YYYYMMDD） |
| `exchange` | str | 期货公司会员简称 |
| `trade_unit` | str | 交易单位 |
| `tick_size` | str | 最小变动价位 |
| `pre_settle_price` | str | 上日结算价 |
| `price_limit` | str | 涨跌停板幅度(%) |
| `position_limit` | str | 日持仓限额 |
| `trade_limit` | str | 交易限额 |
| `min_order_qty` | str | 最小开仓量下单量 |
| `max_limit_order_qty` | str | 限价单最大下单量 |
| `max_market_order_qty` | str | 市价单最大下单量 |

## fut_trade_param_cfx · 中金期货交易参数

可查询：True；字段数：14。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 合约代码或类型 |
| `trade_date` | str | 交易日期（YYYYMMDD） |
| `exchange` | str | 期货公司会员简称 |
| `trade_type` | str | 交易类型 |
| `trade_month` | str | 交易月份 |
| `listing_date` | str | 上市日期 |
| `product_id` | str | 产品id |
| `upper_limit` | str | 涨停板幅度(%) |
| `lower_limit` | str | 跌停板幅度(%) |
| `end_trade_date` | str | 最后交易日 |
| `basis_price` | str | 挂盘基准价 |
| `long_limit` | str | 持仓限额 |
| `upper_limit_price` | str | 涨停板价位 |
| `lower_limit_price` | str | 跌停板价位 |

## fut_trade_param_gfe · 广州期货交易参数

可查询：True；字段数：17。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 合约代码或类型 |
| `trade_date` | str | 交易日期（YYYYMMDD） |
| `exchange` | str | 期货公司会员简称 |
| `trade_type` | str | 交易类型 |
| `type` | str | 限仓模式 |
| `spec_buy_rate` | float | 投机买保证金率(%) |
| `spec_buy` | float | 投机买保证金金额(元/手) |
| `hedge_buy_rate` | float | 套保买保证金率(%) |
| `hedge_buy` | float | 套保买保证金金额(元/手) |
| `rise_limit_rate` | float | 涨停板比例(%) |
| `rise_limit` | float | 涨停板价格(元) |
| `fall_limit` | float | 跌停板价格(元) |
| `agent_tot_buy_posi_quota` | float | 经纪会员总买持仓限额(手) |
| `self_tot_buy_posi_quota` | float | 自营总买持仓限额(手) |
| `client_buy_posi_quota` | float | 客户买持仓限额(手) |
| `self_tot_buy_ser_limit` | float | 自营总买限仓(手) |
| `client_buy_ser_limit` | float | 客户买限仓(手) |

## fut_trade_param_dce · 大连商品交易所交易参数

可查询：True；字段数：18。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 合约代码或类型 |
| `trade_date` | str | 交易日期（YYYYMMDD） |
| `exchange` | str | 期货公司会员简称 |
| `trade_type` | str | 交易类型 |
| `type` | str | 限仓模式 |
| `spec_buy_rate` | float | 投机买保证金率(%) |
| `spec_buy` | float | 投机买保证金金额(元/手) |
| `hedge_buy_rate` | float | 套保买保证金率(%) |
| `hedge_buy` | float | 套保买保证金金额(元/手) |
| `rise_limit_rate` | float | 涨跌停板比例(%) |
| `rise_limit` | float | 涨停板价格(元) |
| `fall_limit` | float | 跌停板价格(元) |
| `self_tot_buy_posi_quota` | float | 非期货公司会员-期货 |
| `client_buy_posi_quota` | float | 客户-持仓限额(手)-期货 |
| `self_tot_buy_posi_quota_ser_limit` | float | 非期货公司会员-期权 |
| `client_buy_posi_quota_ser_limit` | float | 客户-持仓限额(手)-期权 |
| `fut_code_limit` | str | 合约限额 |
| `variety_limit` | str | 品种限额 |

## fut_mapping · 期货主力与连续合约

可查询：True；字段数：3。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 连续合约代码 |
| `trade_date` | str | 起始日期 |
| `mapping_ts_code` | str | 期货合约代码 |

## fut_weekly_detail · 期货主要品种交易周报

可查询：True；字段数：17。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `exchange` | str | 交易所代码 |
| `prd` | str | 期货品种代码 |
| `name` | str | 品种名称 |
| `vol` | int | 成交量（手） |
| `vol_yoy` | float | 同比增减（%） |
| `amount` | float | 成交金额（亿元） |
| `amout_yoy` | float | 同比增减（%） |
| `cumvol` | int | 年累计成交总量（手） |
| `cumvol_yoy` | float | 同比增减（%） |
| `cumamt` | float | 年累计成交金额（亿元） |
| `cumamt_yoy` | float | 同比增减（%） |
| `open_interest` | int | 持仓量（手） |
| `interest_wow` | float | 环比增减（%） |
| `mc_close` | float | 本周主力合约收盘价 |
| `close_wow` | float | 环比涨跌（%） |
| `week` | str | 周期 |
| `week_date` | str | 周日期 |

## ft_limit · 期货合约涨跌停价格

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | TS股票代码 |
| `name` | str | 合约名称 |
| `up_limit` | float | 涨停价 |
| `down_limit` | float | 跌停价 |
| `m_ratio` | float | 最低交易保证金率（%） |
| `cont` | str | 合约代码 |
| `exchange` | str | 交易所代码 |

## doc_283 · 现货数据

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## sge_basic · 上海黄金基础信息

可查询：True；字段数：14。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 品种代码 |
| `ts_name` | str | 品种名称 |
| `trade_type` | str | 交易类型 |
| `t_unit` | float | 交易单位(克/手) |
| `p_unit` | float | 报价单位 |
| `min_change` | float | 最小变动价位 |
| `price_limit` | float | 每日价格最大波动限制 |
| `min_vol` | int | 最小单笔报价量(手) |
| `max_vol` | int | 最大单笔报价量(手) |
| `trade_mode` | str | 交易期限 |
| `margin_rate` | float | 保证金比例 |
| `liq_rate` | float | 违约金比例(%) |
| `trade_time` | str | 交易时间 |
| `list_date` | str | 上市日期 |

## sge_daily · 上海黄金现货日行情

可查询：True；字段数：14。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 现货合约代码 |
| `trade_date` | str | 交易日 |
| `close` | float | 收盘点(元/克) |
| `open` | float | 开盘点(元/克) |
| `high` | float | 最高点(元/克) |
| `low` | float | 最低点(元/克) |
| `price_avg` | float | 加权平均价(元/克) |
| `change` | float | 涨跌点位(元/克) |
| `pct_change` | float | 涨跌幅 |
| `vol` | float | 成交量(千克) |
| `amount` | float | 成交金额(元) |
| `oi` | float | 市场持仓 |
| `settle_vol` | float | 交收量 |
| `settle_dire` | str | 持仓方向 |

## doc_157 · 期权数据

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## opt_undl · 期权品种

可查询：True；字段数：22。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 期权品种 |
| `undl_code` | str | 标的代码 |
| `ulacode` | str | 原始品种码 |
| `undl_name` | str | 标的名称 |
| `opt_name` | str | 期权名称 |
| `effect_date` | str | 生效日期 YYYYMMDD |
| `out_date` | str | 剔除日期 YYYYMMDD |
| `exchange` | str | 交易所 |
| `call_put` | str | 合约类型：认购和认沽 认购 认沽 |
| `opt_type` | str | 品种类型：股票期权 ETF期权 商品期货期权 股指期权 |
| `contract_size` | float | 合约单位 (股指:元/点，ETF:份) |
| `order_unit` | str | 申报单位 报价单位 |
| `expire_month_rule` | str | 到期月份规则 |
| `strike_rule` | str | 行权价规则 |
| `exercise_type` | str | 行权方式：欧式 美式 百慕大式 |
| `settle_type` | str | 交割方式：实物交割 现金结算 |
| `exercise_date_desc` | str | 行权日描述 |
| `trade_time_desc` | str | 交易时间描述 |
| `tick` | float | 最小报价单位 |
| `price_limit_rule` | str | 涨跌幅限制规则 |
| `opt_status` | str | 状态：L正常 P暂停 D终止 |
| `contract_size_unit` | str | 合约单位：千克 吨 份 桶 克 |

## opt_basic · 期权合约信息

可查询：True；字段数：20。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `symbol` | str | 交易代码 |
| `exchange` | str | 交易市场 |
| `name` | str | 合约名称 |
| `per_unit` | str | 合约单位 |
| `opt_code` | str | 标的合约代码 |
| `opt_type` | str | 合约类型 |
| `call_put` | str | 期权类型 |
| `exercise_type` | str | 行权方式 |
| `exercise_price` | float | 行权价格，经过除权除息调整 |
| `opt_multiplier` | float | 合约单位，经过除权除息调整 |
| `s_month` | str | 结算月 |
| `maturity_date` | str | 到期日 |
| `list_price` | float | 挂牌基准价 |
| `list_date` | str | 开始交易日期 |
| `delist_date` | str | 最后交易日期 |
| `last_edate` | str | 最后行权日期 |
| `last_ddate` | str | 最后交割日期 |
| `quote_unit` | str | 报价单位 |
| `min_price_chg` | str | 最小价格波幅 |

## opt_daily · 期权日线行情

可查询：True；字段数：13。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `trade_date` | str | 交易日期 |
| `exchange` | str | 交易市场 |
| `pre_settle` | float | 昨结算价 |
| `pre_close` | float | 前收盘价 |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `close` | float | 收盘价 |
| `settle` | float | 结算价 |
| `vol` | float | 成交量(手) |
| `amount` | float | 成交金额(万元) |
| `oi` | float | 持仓量(手) |

## opt_mins · 期权分钟行情

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_time` | str | 交易时间 |
| `open` | float | 开盘价 |
| `close` | float | 收盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `vol` | int | 成交量 |
| `amount` | float | 成交金额 |
| `oi` | float | 持仓量 |

## doc_184 · 债券专题

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## cb_daily · 可转债历史日线

可查询：True；字段数：15。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 转债代码 |
| `trade_date` | str | 交易日期 |
| `pre_close` | float | 昨收盘价(元) |
| `open` | float | 开盘价(元) |
| `high` | float | 最高价(元) |
| `low` | float | 最低价(元) |
| `close` | float | 收盘价(元) |
| `change` | float | 涨跌(元) |
| `pct_chg` | float | 涨跌幅(%) |
| `vol` | float | 成交量(手) |
| `amount` | float | 成交金额(万元) |
| `bond_value` | float | 纯债价值 |
| `bond_over_rate` | float | 纯债溢价率(%) |
| `cb_value` | float | 转股价值 |
| `cb_over_rate` | float | 转股溢价率(%) |

## rt_cb_k · 可转债实时日线

可查询：True；字段数：15。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 转债代码 |
| `name` | str | 转债名称 |
| `pre_close` | float | 昨收价（元） |
| `high` | float | 最高价（元） |
| `open` | float | 开盘价（元） |
| `low` | float | 最低价（元） |
| `close` | float | 收盘价（元） |
| `vol` | int | 成交量（股） |
| `amount` | int | 成交金额（元） |
| `num` | int | 开盘以来成交笔数 |
| `ask_price1` | float | 委托卖价（元） |
| `ask_volume1` | int | 委托卖量（股） |
| `bid_price1` | float | 委托买价（元） |
| `bid_volume1` | int | 委托买量（股） |
| `trade_time` | str | 交易时间 |

## cb_basic · 可转债基础信息

可查询：True；字段数：38。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 转债代码 |
| `bond_full_name` | str | 转债名称 |
| `bond_short_name` | str | 转债简称 |
| `cb_code` | str | 转股申报代码 |
| `cb_type` | str | 转债类型: CB-可转债,EB-可交换债 |
| `stk_code` | str | 正股代码 |
| `stk_short_name` | str | 正股简称 |
| `maturity` | float | 发行期限（年） |
| `par` | float | 面值 |
| `issue_price` | float | 发行价格 |
| `issue_size` | float | 发行总额（元） |
| `remain_size` | float | 债券余额（元） |
| `value_date` | str | 起息日期 |
| `maturity_date` | str | 到期日期 |
| `rate_type` | str | 利率类型 |
| `coupon_rate` | float | 票面利率（%） |
| `add_rate` | float | 补偿利率（%） |
| `pay_per_year` | int | 年付息次数 |
| `list_date` | str | 上市日期 |
| `delist_date` | str | 摘牌日 |
| `exchange` | str | 上市交易所 |
| `conv_start_date` | str | 转股起始日 |
| `conv_end_date` | str | 转股截止日 |
| `conv_stop_date` | str | 停止转股日(提前到期) |
| `first_conv_price` | float | 初始转股价 |
| `conv_price` | float | 最新转股价 |
| `rate_clause` | str | 利率说明 |
| `put_clause` | str | 回售条款 |
| `maturity_call_price` | float | 到期赎回价格(含税) |
| `maturity_put_price` | float | 到期赎回价格(含税)[更名停用，请使用maturity_call_price] |
| `call_clause` | str | 赎回条款 |
| `reset_clause` | str | 特别向下修正条款 |
| `conv_clause` | str | 转股条款 |
| `guarantor` | str | 担保人 |
| `guarantee_type` | str | 担保方式 |
| `issue_rating` | str | 发行信用等级 |
| `newest_rating` | str | 最新信用等级 |
| `rating_comp` | str | 最新评级机构 |

## cb_issue · 可转债发行

可查询：True；字段数：35。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 转债代码 |
| `ann_date` | str | 发行公告日 |
| `res_ann_date` | str | 发行结果公告日 |
| `plan_issue_size` | float | 计划发行总额（元） |
| `issue_size` | float | 发行总额（元） |
| `issue_price` | float | 发行价格 |
| `issue_type` | str | 发行方式 |
| `issue_cost` | float | 发行费用（元） |
| `onl_code` | str | 网上申购代码 |
| `onl_name` | str | 网上申购简称 |
| `onl_date` | str | 网上发行日期 |
| `onl_size` | float | 网上发行总额（张） |
| `onl_pch_vol` | float | 网上发行有效申购数量（张） |
| `onl_pch_num` | int | 网上发行有效申购户数 |
| `onl_pch_excess` | float | 网上发行超额认购倍数 |
| `onl_winning_rate` | float | 网上发行中签率（%） |
| `shd_ration_code` | str | 老股东配售代码 |
| `shd_ration_name` | str | 老股东配售简称 |
| `shd_ration_date` | str | 老股东配售日 |
| `shd_ration_record_date` | str | 老股东配售股权登记日 |
| `shd_ration_pay_date` | str | 老股东配售缴款日 |
| `shd_ration_price` | float | 老股东配售价格 |
| `shd_ration_ratio` | float | 老股东配售比例 |
| `shd_ration_size` | float | 老股东配售数量（张） |
| `shd_ration_vol` | float | 老股东配售有效申购数量（张） |
| `shd_ration_num` | int | 老股东配售有效申购户数 |
| `shd_ration_excess` | float | 老股东配售超额认购倍数 |
| `offl_size` | float | 网下发行总额（张） |
| `offl_deposit` | float | 网下发行定金比例（%） |
| `offl_pch_vol` | float | 网下发行有效申购数量（张） |
| `offl_pch_num` | int | 网下发行有效申购户数 |
| `offl_pch_excess` | float | 网下发行超额认购倍数 |
| `offl_winning_rate` | float | 网下发行中签率 |
| `lead_underwriter` | str | 主承销商 |
| `lead_underwriter_vol` | float | 主承销商包销数量（张） |

## cb_call · 可转债赎回信息

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 转债代码 |
| `call_type` | str | 赎回类型：到赎、强赎 |
| `is_call` | str | 是否赎回：已满足强赎条件、公告提示强赎、公告实施强赎、公告到期赎回、公告不强赎 |
| `ann_date` | str | 公告/提示日期 |
| `call_date` | str | 赎回日期 |
| `call_price` | float | 赎回价格(含税，元/张) |
| `call_price_tax` | float | 赎回价格(扣税，元/张) |
| `call_vol` | float | 赎回债券数量(张) |
| `call_amount` | float | 赎回金额(万元) |
| `payment_date` | str | 行权后款项到账日 |
| `call_reg_date` | str | 赎回登记日 |

## cb_rate · 可转债票面利率

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 转债代码 |
| `rate_freq` | int | 付息频率(次/年) |
| `rate_start_date` | str | 付息开始日期 |
| `rate_end_date` | str | 付息结束日期 |
| `coupon_rate` | float | 票面利率(%) |

## top10_cb_holders · 可转债十大持有人

可查询：True；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 转债代码 |
| `end_date` | str | 报告期 |
| `holder_rank` | int | 持有排名 |
| `holder_name` | str | 持有人名称 |
| `hold_amount` | float | 持有数量(万张) |
| `hold_ratio` | float | 持有比例(%) |

## cb_factor_pro · 可转债技术面因子(专业版)

可查询：True；字段数：89。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 转债代码 |
| `trade_date` | str | 交易日期 |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `close` | float | 收盘价 |
| `pre_close` | float | 昨收价 |
| `change` | float | 涨跌额 |
| `pct_change` | float | 涨跌幅 （未复权，如果是复权请用 通用行情接口 ） |
| `vol` | float | 成交量 （手） |
| `amount` | float | 成交金额(万元) |
| `asi_bfq` | float | 振动升降指标-OPEN, CLOSE, HIGH, LOW, M1=26, M2=10 |
| `asit_bfq` | float | 振动升降指标-OPEN, CLOSE, HIGH, LOW, M1=26, M2=10 |
| `atr_bfq` | float | 真实波动N日平均值-CLOSE, HIGH, LOW, N=20 |
| `bbi_bfq` | float | BBI多空指标-CLOSE, M1=3, M2=6, M3=12, M4=20 |
| `bias1_bfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `bias2_bfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `bias3_bfq` | float | BIAS乖离率-CLOSE, L1=6, L2=12, L3=24 |
| `boll_lower_bfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `boll_mid_bfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `boll_upper_bfq` | float | BOLL指标，布林带-CLOSE, N=20, P=2 |
| `brar_ar_bfq` | float | BRAR情绪指标-OPEN, CLOSE, HIGH, LOW, M1=26 |
| `brar_br_bfq` | float | BRAR情绪指标-OPEN, CLOSE, HIGH, LOW, M1=26 |
| `cci_bfq` | float | 顺势指标又叫CCI指标-CLOSE, HIGH, LOW, N=14 |
| `cr_bfq` | float | CR价格动量指标-CLOSE, HIGH, LOW, N=20 |
| `dfma_dif_bfq` | float | 平行线差指标-CLOSE, N1=10, N2=50, M=10 |
| `dfma_difma_bfq` | float | 平行线差指标-CLOSE, N1=10, N2=50, M=10 |
| `dmi_adx_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_adxr_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_mdi_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `dmi_pdi_bfq` | float | 动向指标-CLOSE, HIGH, LOW, M1=14, M2=6 |
| `downdays` | float | 连跌天数 |
| `updays` | float | 连涨天数 |
| `dpo_bfq` | float | 区间震荡线-CLOSE, M1=20, M2=10, M3=6 |
| `madpo_bfq` | float | 区间震荡线-CLOSE, M1=20, M2=10, M3=6 |
| `ema_bfq_10` | float | 指数移动平均-N=10 |
| `ema_bfq_20` | float | 指数移动平均-N=20 |
| `ema_bfq_250` | float | 指数移动平均-N=250 |
| `ema_bfq_30` | float | 指数移动平均-N=30 |
| `ema_bfq_5` | float | 指数移动平均-N=5 |
| `ema_bfq_60` | float | 指数移动平均-N=60 |
| `ema_bfq_90` | float | 指数移动平均-N=90 |
| `emv_bfq` | float | 简易波动指标-HIGH, LOW, VOL, N=14, M=9 |
| `maemv_bfq` | float | 简易波动指标-HIGH, LOW, VOL, N=14, M=9 |
| `expma_12_bfq` | float | EMA指数平均数指标-CLOSE, N1=12, N2=50 |
| `expma_50_bfq` | float | EMA指数平均数指标-CLOSE, N1=12, N2=50 |
| `kdj_bfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `kdj_d_bfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `kdj_k_bfq` | float | KDJ指标-CLOSE, HIGH, LOW, N=9, M1=3, M2=3 |
| `ktn_down_bfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `ktn_mid_bfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `ktn_upper_bfq` | float | 肯特纳交易通道, N选20日，ATR选10日-CLOSE, HIGH, LOW, N=20, M=10 |
| `lowdays` | float | LOWRANGE(LOW)表示当前最低价是近多少周期内最低价的最小值 |
| `topdays` | float | TOPRANGE(HIGH)表示当前最高价是近多少周期内最高价的最大值 |
| `ma_bfq_10` | float | 简单移动平均-N=10 |
| `ma_bfq_20` | float | 简单移动平均-N=20 |
| `ma_bfq_250` | float | 简单移动平均-N=250 |
| `ma_bfq_30` | float | 简单移动平均-N=30 |
| `ma_bfq_5` | float | 简单移动平均-N=5 |
| `ma_bfq_60` | float | 简单移动平均-N=60 |
| `ma_bfq_90` | float | 简单移动平均-N=90 |
| `macd_bfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `macd_dea_bfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `macd_dif_bfq` | float | MACD指标-CLOSE, SHORT=12, LONG=26, M=9 |
| `mass_bfq` | float | 梅斯线-HIGH, LOW, N1=9, N2=25, M=6 |
| `ma_mass_bfq` | float | 梅斯线-HIGH, LOW, N1=9, N2=25, M=6 |
| `mfi_bfq` | float | MFI指标是成交量的RSI指标-CLOSE, HIGH, LOW, VOL, N=14 |
| `mtm_bfq` | float | 动量指标-CLOSE, N=12, M=6 |
| `mtmma_bfq` | float | 动量指标-CLOSE, N=12, M=6 |
| `obv_bfq` | float | 能量潮指标-CLOSE, VOL |
| `psy_bfq` | float | 投资者对股市涨跌产生心理波动的情绪指标-CLOSE, N=12, M=6 |
| `psyma_bfq` | float | 投资者对股市涨跌产生心理波动的情绪指标-CLOSE, N=12, M=6 |
| `roc_bfq` | float | 变动率指标-CLOSE, N=12, M=6 |
| `maroc_bfq` | float | 变动率指标-CLOSE, N=12, M=6 |
| `rsi_bfq_12` | float | RSI指标-CLOSE, N=12 |
| `rsi_bfq_24` | float | RSI指标-CLOSE, N=24 |
| `rsi_bfq_6` | float | RSI指标-CLOSE, N=6 |
| `taq_down_bfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `taq_mid_bfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `taq_up_bfq` | float | 唐安奇通道(海龟)交易指标-HIGH, LOW, 20 |
| `trix_bfq` | float | 三重指数平滑平均线-CLOSE, M1=12, M2=20 |
| `trma_bfq` | float | 三重指数平滑平均线-CLOSE, M1=12, M2=20 |
| `vr_bfq` | float | VR容量比率-CLOSE, VOL, M1=26 |
| `wr_bfq` | float | W&R 威廉指标-CLOSE, HIGH, LOW, N=10, N1=6 |
| `wr1_bfq` | float | W&R 威廉指标-CLOSE, HIGH, LOW, N=10, N1=6 |
| `xsii_td1_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td2_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td3_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |
| `xsii_td4_bfq` | float | 薛斯通道II-CLOSE, HIGH, LOW, N=102, M=7 |

## cb_price_chg · 可转债转股价变动

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 转债代码 |
| `bond_short_name` | str | 转债简称 |
| `publish_date` | str | 公告日期 |
| `change_date` | str | 变动日期 |
| `convert_price_initial` | float | 初始转股价格 |
| `convertprice_bef` | float | 修正前转股价格 |
| `convertprice_aft` | float | 修正后转股价格 |

## cb_share · 可转债转股结果

可查询：True；字段数：15。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 债券代码 |
| `bond_short_name` | str | 债券简称 |
| `publish_date` | str | 公告日期 |
| `end_date` | str | 统计截止日期 |
| `issue_size` | float | 可转债发行总额 |
| `convert_price_initial` | float | 初始转换价格 |
| `convert_price` | float | 本次转换价格 |
| `convert_val` | float | 本次转股金额 |
| `convert_vol` | float | 本次转股数量 |
| `convert_ratio` | float | 本次转股比例 |
| `acc_convert_val` | float | 累计转股金额 |
| `acc_convert_vol` | float | 累计转股数量 |
| `acc_convert_ratio` | float | 累计转股比例 |
| `remain_size` | float | 可转债剩余金额 |
| `total_shares` | float | 转股后总股本 |

## cb_rating · 可转债债券评级

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 转债代码 |
| `ann_date` | str | 评级发布日期 |
| `rating_date` | str | 评级日期 |
| `rating_com_name` | str | 评级机构 |
| `rating_way` | str | 评级方式 |
| `rating_type` | str | 评级类别 |
| `rating` | str | 信用等级 |
| `rating_outlook` | str | 评级展望 |

## repo_daily · 债券回购日行情

可查询：True；字段数：12。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `trade_date` | str | 交易日期 |
| `repo_maturity` | str | 期限品种 |
| `pre_close` | float | 前收盘(%) |
| `open` | float | 开盘价(%) |
| `high` | float | 最高价(%) |
| `low` | float | 最低价(%) |
| `close` | float | 收盘价(%) |
| `weight` | float | 加权价(%) |
| `weight_r` | float | 加权价(利率债)(%) |
| `amount` | float | 成交金额(万元) |
| `num` | int | 成交笔数(笔) |

## bc_otcqt · 柜台流通式债券报价

可查询：True；字段数：13。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 报价日期 |
| `qt_time` | str | 报价时间 |
| `bank` | str | 报价机构 |
| `ts_code` | str | 债券编码 |
| `name` | str | 债券简称 |
| `maturity` | str | 期限 |
| `remain_maturity` | str | 剩余期限 |
| `bond_type` | str | 债券类型 |
| `coupon_rate` | float | 票面利率（%） |
| `buy_price` | float | 投资者买入全价 |
| `sell_price` | float | 投资者卖出全价 |
| `buy_yield` | float | 投资者买入到期收益率（%） |
| `sell_yield` | float | 投资者卖出到期收益率（%） |

## bc_bestotcqt · 柜台流通式债券最优报价

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 报价日期 |
| `ts_code` | str | 债券编码 |
| `name` | str | 债券简称 |
| `remain_maturity` | str | 剩余期限 |
| `bond_type` | str | 债券类型 |
| `best_buy_bank` | str | 最优报买价方 |
| `best_buy_yield` | float | 投资者最优买入价到期收益率（%） |
| `best_buy_price` | float | 投资者最优买入全价 |
| `best_sell_bank` | str | 最优卖报价方 |
| `best_sell_yield` | float | 投资者最优卖出价到期收益率（%） |
| `best_sell_price` | float | 投资者最优卖出全价 |

## bond_blk · 大宗交易

可查询：True；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | 债券代码 |
| `name` | str | 债券名称 |
| `price` | float | 成交价（元） |
| `vol` | float | 累计成交数量（万股/万份/万张/万手） |
| `amount` | float | 累计成交金额（万元） |

## bond_blk_detail · 大宗交易明细

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | 债券代码 |
| `name` | str | 债券名称 |
| `price` | float | 成交价（元） |
| `vol` | float | 成交数量（万股/万份/万张/万手） |
| `amount` | float | 成交金额（万元） |
| `buy_dp` | str | 买方营业部 |
| `sell_dp` | str | 卖方营业部 |

## yc_cb · 国债收益率曲线

可查询：True；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `ts_code` | str | 曲线编码 |
| `curve_name` | str | 曲线名称 |
| `curve_type` | str | 曲线类型：0-到期，1-即期 |
| `curve_term` | float | 期限(年) |
| `yield` | float | 收益率(%) |

## eco_cal · 全球财经事件

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 日期 |
| `time` | str | 时间 |
| `currency` | str | 货币代码 |
| `country` | str | 国家 |
| `event` | str | 经济事件 |
| `value` | str | 今值 |
| `pre_value` | str | 前值 |
| `fore_value` | str | 预测值 |

## doc_177 · 外汇数据

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## fx_midrate · 人民币汇率中间价

可查询：True；字段数：3。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 日期，YYYYMMDD，对应官网「日期」 |
| `ts_code` | str | 币对：直接标价为外币+CNY（如USDCNY，单位：人民币/100外币）；间接标价为CNY+外币（如CNYMYR，单位：外币/100人民币） |
| `mid_rate` | float | 汇率中间价，官网原值；单位随TS_CODE标价规则 |

## fx_obasic · 外汇基础信息（海外）

可查询：True；字段数：12。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 外汇代码 |
| `name` | str | 名称 |
| `classify` | str | 分类 |
| `exchange` | str | 交易商 |
| `min_unit` | float | 最小交易单位 |
| `max_unit` | float | 最大交易单位 |
| `pip` | float | 点 |
| `pip_cost` | float | 点值 |
| `traget_spread` | float | 目标差价 |
| `min_stop_distance` | float | 最小止损距离（点子） |
| `trading_hours` | str | 交易时间 |
| `break_time` | str | 休市时间 |

## fx_daily · 外汇日线行情

可查询：True；字段数：12。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 外汇代码 |
| `trade_date` | str | 交易日期 |
| `bid_open` | float | 买入开盘价 |
| `bid_close` | float | 买入收盘价 |
| `bid_high` | float | 买入最高价 |
| `bid_low` | float | 买入最低价 |
| `ask_open` | float | 卖出开盘价 |
| `ask_close` | float | 卖出收盘价 |
| `ask_high` | float | 卖出最高价 |
| `ask_low` | float | 卖出最低价 |
| `tick_qty` | int | 报价笔数 |
| `exchange` | str | 交易商 |

## doc_519 · 官方储备资产

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## fx_reserves · 外汇储备

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `month` | str | 统计月份，YYYYMM，如202601 |
| `ann_date` | str | 公告/发布日期，YYYYMMDD |
| `fc_res_usd` | float | 外汇储备，单位：亿美元 |
| `fc_res_sdr` | float | 外汇储备，单位：亿SDR |
| `usd_sdr` | float | 当月USD/SDR折算汇率，来源IMF |

## gold_reserves · 黄金储备

可查询：True；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `month` | str | 统计月份，YYYYMM，如202601 |
| `ann_date` | str | 公告/发布日期，YYYYMMDD，取页面PubDate |
| `gold_usd` | float | 黄金储备市值，单位：亿美元 |
| `gold_sdr` | float | 黄金储备市值，单位：亿SDR |
| `usd_sdr` | float | 当月USD/SDR折算汇率，来源IMF |
| `gold_oz` | float | 黄金持有量，单位：万盎司 |

## sdr_reserves · 特别提款权

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `month` | str | 统计月份，YYYYMM，如202601 |
| `ann_date` | str | 公告/发布日期，YYYYMMDD，取页面PubDate |
| `sdr_usd` | float | 特别提款权，单位：亿美元 |
| `sdr_sdr` | float | 特别提款权，单位：亿SDR |
| `usd_sdr` | float | 当月USD/SDR折算汇率，来源IMF |

## doc_190 · 港股数据

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## hk_basic · 港股基础信息

可查询：True；字段数：12。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | TS代码 |
| `name` | str | 股票简称 |
| `fullname` | str | 公司全称 |
| `enname` | str | 英文名称 |
| `cn_spell` | str | 拼音 |
| `market` | str | 市场类别 |
| `list_status` | str | 上市状态 |
| `list_date` | str | 上市日期 |
| `delist_date` | str | 退市日期 |
| `trade_unit` | float | 交易单位 |
| `isin` | str | ISIN代码 |
| `curr_type` | str | 货币代码 |

## hk_tradecal · 港股交易日历

可查询：True；字段数：3。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `cal_date` | str | 日历日期 |
| `is_open` | int | 是否交易 '0'休市 '1'交易 |
| `pretrade_date` | str | 上一个交易日 |

## hk_daily · 港股日线行情

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `close` | float | 收盘价 |
| `pre_close` | float | 昨收价 |
| `change` | float | 涨跌额 |
| `pct_chg` | float | 涨跌幅(%) |
| `vol` | float | 成交量(股) |
| `amount` | float | 成交额(元) |

## hk_daily_adj · 港股复权行情

可查询：True；字段数：18。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `close` | float | 收盘价 |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `pre_close` | float | 昨收价 |
| `change` | float | 涨跌额 |
| `pct_change` | float | 涨跌幅 |
| `vol` | int | 成交量 |
| `amount` | float | 成交额 |
| `vwap` | float | 平均价 |
| `adj_factor` | float | 复权因子 |
| `turnover_ratio` | float | 换手率(基于总股本) |
| `free_share` | int | 流通股本(港股股本) |
| `total_share` | int | 总股本 |
| `free_mv` | float | 流通市值（港股市值） |
| `total_mv` | float | 总市值 |

## hk_adjfactor · 港股复权因子

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `cum_adjfactor` | float | 累计复权因子 |
| `close_price` | float | 收盘价 |

## hk_mins · 港股分钟行情

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_time` | str | 交易时间 |
| `open` | float | 开盘价 |
| `close` | float | 收盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `vol` | int | 成交量 |
| `amount` | float | 成交金额 |

## rt_hk_k · 港股实时日线

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `pre_close` | float | 昨收价 |
| `close` | float | 收盘价 |
| `high` | float | 最高价 |
| `open` | float | 开盘价 |
| `low` | float | 最低价 |
| `vol` | float | 成交量（股） |
| `amount` | float | 成交额(元) |

## hk_income · 港股利润表

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `end_date` | str | 报告期 |
| `name` | str | 股票名称 |
| `ind_name` | str | 财务科目名称 |
| `ind_value` | float | 财务科目值 |

## hk_balancesheet · 港股资产负债表

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `name` | str | 股票名称 |
| `end_date` | str | 报告期 |
| `ind_name` | str | 财务科目名称 |
| `ind_value` | float | 财务科目值 |

## hk_cashflow · 港股现金流量表

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `end_date` | str | 报告期 |
| `name` | str | 股票名称 |
| `ind_name` | str | 财务科目名称 |
| `ind_value` | float | 财务科目值 |

## hk_fina_indicator · 港股财务指标数据

可查询：True；字段数：87。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `name` | str | 股票名称 |
| `end_date` | str | 报告期 |
| `ind_type` | str | 报告类型,Q-按报告期(季度),Y-按年度 |
| `report_type` | str | 报告期类型 |
| `std_report_date` | str | 标准报告期 |
| `per_netcash_operate` | float | 每股经营现金流(元) |
| `per_oi` | float | 每股营业收入(元) |
| `bps` | float | 每股净资产(元) |
| `basic_eps` | float | 基本每股收益(元) |
| `diluted_eps` | float | 稀释每股收益(元) |
| `operate_income` | float | 营业总收入(元) |
| `operate_income_yoy` | float | 营业总收入同比增长(%) |
| `gross_profit` | float | 毛利润(元) |
| `gross_profit_yoy` | float | 毛利润同比增长(%) |
| `holder_profit` | float | 归母净利润(元) |
| `holder_profit_yoy` | float | 归母净利润同比增长(%) |
| `gross_profit_ratio` | float | 毛利率(%) |
| `eps_ttm` | float | ttm每股收益(元) |
| `operate_income_qoq` | float | 营业总收入滚动环比增长(%) |
| `net_profit_ratio` | float | 净利率(%) |
| `roe_avg` | float | 平均净资产收益率(%) |
| `gross_profit_qoq` | float | 毛利润滚动环比增长(%) |
| `roa` | float | 总资产净利率(%) |
| `holder_profit_qoq` | float | 归母净利润滚动环比增长(%) |
| `roe_yearly` | float | 年化净资产收益率(%) |
| `roic_yearly` | float | 年化投资回报率(%) |
| `total_assets` | float | 资产总额 |
| `total_liabilities` | float | 负债总额 |
| `tax_ebt` | float | 所得税/利润总额(%) |
| `ocf_sales` | float | 经营现金流/营业收入(%) |
| `total_parent_equity` | float | 本公司权益持有人应占权益 |
| `debt_asset_ratio` | float | 资产负债率(%) |
| `operate_profit` | float | 经营盈利 |
| `pretax_profit` | float | 除税前盈利 |
| `netcash_operate` | float | 经营活动所得现金流量净额 |
| `netcash_invest` | float | 投资活动耗用现金流量净额 |
| `netcash_finance` | float | 融资活动耗用现金流量净额 |
| `end_cash` | float | 期末的现金及现金等价物 |
| `divi_ratio` | float | 分红比例 |
| `dividend_rate` | float | 股息率 |
| `current_ratio` | float | 流动比率(倍) |
| `common_acs` | float | 普通股应计股息 |
| `currentdebt_debt` | float | 流动负债/总负债(%) |
| `issued_common_shares` | float | 已发行普通股 |
| `hk_common_shares` | float | 港股本(不建议使用数据源有误) |
| `per_shares` | float | 每手股数 |
| `total_market_cap` | float | 总市值 |
| `hksk_market_cap` | float | 港股市值 |
| `pe_ttm` | float | 滚动市盈率 |
| `pb_ttm` | float | 滚动市净率 |
| `report_date_sq` | str | 季报日期 |
| `report_type_sq` | str | 报告类型 |
| `operate_income_sq` | float | 营业收入 |
| `dps_hkd` | float | 每股股息（港元） |
| `operate_income_qoq_sq` | float | 营业收入环比 |
| `net_profit_ratio_sq` | float | 净利润率 |
| `holder_profit_sq` | float | 归属于股东净利润 |
| `holder_profit_qoq_sq` | float | 归母净利润环比 |
| `roe_avg_sq` | float | 平均净资产收益率 |
| `pe_ttm_sq` | float | 季报滚动市盈率 |
| `pb_ttm_sq` | float | 季报滚动市净率 |
| `roa_sq` | float | 总资产收益率 |
| `start_date` | float | 会计年度起始日 |
| `fiscal_year` | float | 会计年度截止日 |
| `currency` | str | 币种 港元（hkd） |
| `is_cny_code` | float | 是否人民币代码 |
| `dps_hkd_ly` | float | 上一年每股股息 |
| `org_type` | str | 企业类型 |
| `premium_income` | float | 保费收入 |
| `premium_income_yoy` | float | 保费收入同比 |
| `net_interest_income` | float | 净利息收入 |
| `net_interest_income_yoy` | float | 净利息收入同比 |
| `fee_commission_income` | float | 手续费及佣金收入 |
| `fee_commission_income_yoy` | float | 手续费及佣金收入同比 |
| `accounts_rece_tdays` | float | 应收账款周转率(次) |
| `inventory_tdays` | float | 存货周转率(次) |
| `current_assets_tdays` | float | 流动资产周转率(次) |
| `total_assets_tdays` | float | 总资产周转率(次) |
| `premium_expense` | float | 保险赔付支出 |
| `loan_deposit` | float | 贷款/存款 |
| `loan_equity` | float | 贷款/股东权益 |
| `loan_assets` | float | 贷款/总资产 |
| `deposit_equity` | float | 存款/股东权益 |
| `deposit_assets` | float | 存款/总资产 |
| `equity_multiplier` | float | 权益乘数 |
| `equity_ratio` | float | 产权比率 |

## doc_251 · 美股数据

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## us_basic · 美股基础信息

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 美股代码 |
| `name` | str | 中文名称 |
| `enname` | str | 英文名称 |
| `classify` | str | 分类:ADR-美国存托凭证；GDR-全球存托凭证；EQ-普通股；PF-优先股 |
| `list_status` | str | 上市状态 L上市 D退市 G过会未交易 P暂停上市 UN未上市 |
| `list_date` | str | 上市日期 |
| `delist_date` | str | 退市日期 |
| `exchange` | str | 交易所 |

## us_tradecal · 美股交易日历

可查询：True；字段数：3。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `cal_date` | str | 日历日期 |
| `is_open` | int | 是否交易 '0'休市 '1'交易 |
| `pretrade_date` | str | 上一个交易日 |

## us_daily · 美股日线行情

可查询：True；字段数：16。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `close` | float | 收盘价 |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `pre_close` | float | 昨收价 |
| `change` | float | 涨跌额 |
| `pct_change` | float | 涨跌幅 |
| `vol` | float | 成交量 |
| `amount` | float | 成交额 |
| `vwap` | float | 平均价 |
| `turnover_ratio` | float | 换手率 |
| `total_mv` | float | 总市值 |
| `pe` | float | PE |
| `pb` | float | PB |

## us_daily_adj · 美股复权行情

可查询：True；字段数：19。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `close` | float | 收盘价 |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `pre_close` | float | 昨收价 |
| `change` | float | 涨跌额 |
| `pct_change` | float | 涨跌幅 |
| `vol` | int | 成交量 |
| `amount` | float | 成交额 |
| `vwap` | float | 平均价 |
| `adj_factor` | float | 复权因子 |
| `turnover_ratio` | float | 换手率 |
| `free_share` | int | 流通股本 |
| `total_share` | int | 总股本 |
| `free_mv` | float | 流通市值 |
| `total_mv` | float | 总市值 |
| `exchange` | str | 交易所代码 |

## us_adjfactor · 美股复权因子

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `exchange` | str | 交易所 |
| `cum_adjfactor` | float | 累计复权因子 |
| `close_price` | float | 收盘价 |

## us_etf_basic · 美股ETF列表

可查询：True；字段数：27。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 代码 |
| `name` | str | 中文名称 |
| `enname` | str | 英文名称 |
| `exchange` | str | 交易所 NASDAQ:纳斯达克交易所;NYSE:纽交所;NYSEARCA:纽交所(群岛);BZX:芝加哥期权;OTC。 |
| `list_date` | str | 上市日期 |
| `delist_date` | str | 退市日期 |
| `list_status` | str | 上市状态 L上市 D退市 P待上市 |
| `type` | str | 基金类型 ETF |
| `setup_country` | str | 注册国家 |
| `mgr_name` | str | 基金管理人名称 |
| `custod_name` | str | 基金托管人名称 |
| `invest_goal` | str | 投资目标 |
| `fund_class_oper` | str | 基金运作模 一般开放式 |
| `fund_type` | str | 基金投资类型 |
| `invest_field` | str | 基金投资范围 |
| `invest_strat` | str | 投资策略 |
| `divi_type` | str | 基金分红方式 现金分红；红利再投资 |
| `divi_freq` | str | 基金分红频率 |
| `index_code` | str | ETF基准指数代码 |
| `index_name` | str | ETF基准指数中文全称 |
| `curr_type` | str | 交易货币 |
| `is_lever` | str | 是否日内杠杆 |
| `lever_mult` | str | 杠杆倍数 |
| `lever_adjust_freq` | str | 杠杆调整频率 |
| `min_pur_redem_unit` | str | 最小申赎单位 份 |
| `min_pur_redem_cost` | str | 最小申赎单位费用 元 |
| `fund_desc` | str | 基金简介 |

## us_etf_daily · 美股ETF日行情表

可查询：True；字段数：14。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `trade_date` | str | 交易日期 |
| `close` | float | 收盘价 |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `pre_close` | float | 昨收价 |
| `change` | float | 涨跌额 |
| `pct_change` | float | 涨跌幅 |
| `vol` | None | 成交量 |
| `amount` | float | 成交额 |
| `vwap` | float | 平均价 |
| `turnover_ratio` | float | 换手率 |
| `total_mv` | float | 总市值 |

## us_income · 美股利润表

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `end_date` | str | 报告期 |
| `ind_type` | str | 报告期类型(Q1一季报Q2半年报Q3三季报Q4年报) |
| `name` | str | 股票名称 |
| `ind_name` | str | 财务科目名称 |
| `ind_value` | float | 财务科目值 |
| `report_type` | str | 报告类型 |

## us_balancesheet · 美股资产负债表

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `end_date` | str | 报告期 |
| `ind_type` | str | 报告期类型(Q1一季报Q2半年报Q3三季报Q4年报) |
| `name` | str | 股票名称 |
| `ind_name` | str | 财务科目名称 |
| `ind_value` | float | 财务科目值 |
| `report_type` | str | 报告类型 |

## us_cashflow · 美股现金流量表

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `end_date` | str | 报告期 |
| `ind_type` | str | 报告期类型(Q1一季报Q2半年报Q3三季报Q4年报) |
| `name` | str | 股票名称 |
| `ind_name` | str | 财务科目名称 |
| `ind_value` | float | 财务科目值 |
| `report_type` | str | 报告类型 |

## us_fina_indicator · 美股财务指标数据

可查询：True；字段数：69。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `end_date` | str | 报告期 |
| `ind_type` | str | 报告类型,Q1一季报,Q2中报,Q3三季报,Q4年报 |
| `security_name_abbr` | str | 股票名称 |
| `accounting_standards` | str | 会计准则 |
| `notice_date` | str | 公告日期 |
| `start_date` | str | 报告期开始时间 |
| `std_report_date` | str | 标准报告期 |
| `financial_date` | str | 年结日 |
| `currency` | str | 币种 |
| `date_type` | str | 报告期类型 |
| `report_type` | str | 报告类型 |
| `operate_income` | float | 收入 |
| `operate_income_yoy` | float | 收入增长 |
| `gross_profit` | float | 毛利 |
| `gross_profit_yoy` | float | 毛利增长 |
| `parent_holder_netprofit` | float | 归母净利润 |
| `parent_holder_netprofit_yoy` | float | 归母净利润增长 |
| `basic_eps` | float | 基本每股收益 |
| `diluted_eps` | float | 稀释每股收益 |
| `gross_profit_ratio` | float | 销售毛利率 |
| `net_profit_ratio` | float | 销售净利率 |
| `accounts_rece_tr` | float | 应收账款周转率(次) |
| `inventory_tr` | float | 存货周转率(次) |
| `total_assets_tr` | float | 总资产周转率(次) |
| `accounts_rece_tdays` | float | 应收账款周转天数 |
| `inventory_tdays` | float | 存货周转天数 |
| `total_assets_tdays` | float | 总资产周转天数 |
| `roe_avg` | float | 净资产收益率 |
| `roa` | float | 总资产净利率 |
| `current_ratio` | float | 流动比率(倍) |
| `speed_ratio` | float | 速动比率(倍) |
| `ocf_liqdebt` | float | 经营业务现金净额/流动负债 |
| `debt_asset_ratio` | float | 资产负债率 |
| `equity_ratio` | float | 产权比率 |
| `basic_eps_yoy` | float | 基本每股收益同比增长 |
| `gross_profit_ratio_yoy` | float | 毛利率同比增长(%) |
| `net_profit_ratio_yoy` | float | 净利率同比增长(%) |
| `roe_avg_yoy` | float | 平均净资产收益率同比增长(%) |
| `roa_yoy` | float | 净资产收益率同比增长(%) |
| `debt_asset_ratio_yoy` | float | 资产负债率同比增长(%) |
| `current_ratio_yoy` | float | 流动比率同比增长(%) |
| `speed_ratio_yoy` | float | 速动比率同比增长(%) |
| `currency_abbr` | str | 币种 |
| `total_income` | float | 收入总额 |
| `total_income_yoy` | float | 收入总额同比增长 |
| `premium_income` | float | 保费收入 |
| `premium_income_yoy` | float | 保费收入同比 |
| `basic_eps_cs` | float | 基本每股收益 |
| `basic_eps_cs_yoy` | float | 基本每股收益同比增长 |
| `diluted_eps_cs` | float | 稀释每股收益 |
| `payout_ratio` | float | 保费收入/赔付支出 |
| `capitial_ratio` | float | 总资产周转率 |
| `roe` | float | 净资产收益率 |
| `roe_yoy` | float | 净资产收益率同比增长 |
| `debt_ratio` | float | 资产负债率 |
| `debt_ratio_yoy` | float | 资产负债率同比增长 |
| `net_interest_income` | float | 净利息收入 |
| `net_interest_income_yoy` | float | 净利息收入增长 |
| `diluted_eps_cs_yoy` | float | 稀释每股收益增长 |
| `loan_loss_provision` | float | 贷款损失准备 |
| `loan_loss_provision_yoy` | float | 贷款损失准备增长 |
| `loan_deposit` | float | 贷款/存款 |
| `loan_equity` | float | 贷款/股东权益(倍) |
| `loan_assets` | float | 贷款/总资产 |
| `deposit_equity` | float | 存款/股东权益(倍) |
| `deposit_assets` | float | 存款/总资产 |
| `rol` | float | 贷款回报率 |
| `rod` | float | 存款回报率 |

## doc_147 · 宏观经济

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## doc_224 · 国内宏观

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## cn_schedule · 中国经济数据发布日程

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `month` | str | 月份YYYYMM |
| `publish_date` | str | 发布日期 |
| `title` | str | 发布数据 |
| `issuing_org` | str | 发布单位 |
| `data_api` | str | tushare对应接口 |

## doc_148 · 利率数据

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## shibor · Shibor利率

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 日期 |
| `on` | float | 隔夜 |
| `1w` | float | 1周 |
| `2w` | float | 2周 |
| `1m` | float | 1个月 |
| `3m` | float | 3个月 |
| `6m` | float | 6个月 |
| `9m` | float | 9个月 |
| `1y` | float | 1年 |

## shibor_quote · Shibor报价数据

可查询：True；字段数：18。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 日期 |
| `bank` | str | 报价银行 |
| `on_b` | float | 隔夜_Bid |
| `on_a` | float | 隔夜_Ask |
| `1w_b` | float | 1周_Bid |
| `1w_a` | float | 1周_Ask |
| `2w_b` | float | 2周_Bid |
| `2w_a` | float | 2周_Ask |
| `1m_b` | float | 1月_Bid |
| `1m_a` | float | 1月_Ask |
| `3m_b` | float | 3月_Bid |
| `3m_a` | float | 3月_Ask |
| `6m_b` | float | 6月_Bid |
| `6m_a` | float | 6月_Ask |
| `9m_b` | float | 9月_Bid |
| `9m_a` | float | 9月_Ask |
| `1y_b` | float | 1年_Bid |
| `1y_a` | float | 1年_Ask |

## shibor_lpr · LPR贷款基础利率

可查询：True；字段数：3。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 日期 |
| `1y` | float | 1年贷款利率 |
| `5y` | float | 5年贷款利率 |

## libor · Libor利率

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 日期 |
| `curr_type` | str | 货币 |
| `on` | float | 隔夜 |
| `1w` | float | 1周 |
| `1m` | float | 1个月 |
| `2m` | float | 2个月 |
| `3m` | float | 3个月 |
| `6m` | float | 6个月 |
| `12m` | float | 12个月 |

## hibor · Hibor利率

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 日期 |
| `on` | float | 隔夜 |
| `1w` | float | 1周 |
| `2w` | float | 2周 |
| `1m` | float | 1个月 |
| `2m` | float | 2个月 |
| `3m` | float | 3个月 |
| `6m` | float | 6个月 |
| `12m` | float | 12个月 |

## wz_index · 温州民间借贷利率

可查询：True；字段数：13。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 日期 |
| `comp_rate` | float | 温州民间融资综合利率指数 (%，下同) |
| `center_rate` | float | 民间借贷服务中心利率 |
| `micro_rate` | float | 小额贷款公司放款利率 |
| `cm_rate` | float | 民间资本管理公司融资价格 |
| `sdb_rate` | float | 社会直接借贷利率 |
| `om_rate` | float | 其他市场主体利率 |
| `aa_rate` | float | 农村互助会互助金费率 |
| `m1_rate` | float | 温州地区民间借贷分期限利率（一月期） |
| `m3_rate` | float | 温州地区民间借贷分期限利率（三月期） |
| `m6_rate` | float | 温州地区民间借贷分期限利率（六月期） |
| `m12_rate` | float | 温州地区民间借贷分期限利率（一年期） |
| `long_rate` | float | 温州地区民间借贷分期限利率（长期） |

## gz_index · 广州民间借贷利率

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 日期 |
| `d10_rate` | float | 小额贷市场平均利率（十天） （单位：%，下同） |
| `m1_rate` | float | 小额贷市场平均利率（一月期） |
| `m3_rate` | float | 小额贷市场平均利率（三月期） |
| `m6_rate` | float | 小额贷市场平均利率（六月期） |
| `m12_rate` | float | 小额贷市场平均利率（一年期） |
| `long_rate` | float | 小额贷市场平均利率（长期） |

## doc_225 · 国民经济

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## cn_gdp · 国内生产总值（GDP）

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `quarter` | str | 季度 |
| `gdp` | float | GDP累计值（亿元） |
| `gdp_yoy` | float | 当季同比增速（%） |
| `pi` | float | 第一产业累计值（亿元） |
| `pi_yoy` | float | 第一产业同比增速（%） |
| `si` | float | 第二产业累计值（亿元） |
| `si_yoy` | float | 第二产业同比增速（%） |
| `ti` | float | 第三产业累计值（亿元） |
| `ti_yoy` | float | 第三产业同比增速（%） |

## doc_226 · 价格指数

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## cn_cpi · 居民消费价格指数（CPI）

可查询：True；字段数：13。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `month` | str | 月份YYYYMM |
| `nt_val` | float | 全国当月值 |
| `nt_yoy` | float | 全国同比（%） |
| `nt_mom` | float | 全国环比（%） |
| `nt_accu` | float | 全国累计值 |
| `town_val` | float | 城市当月值 |
| `town_yoy` | float | 城市同比（%） |
| `town_mom` | float | 城市环比（%） |
| `town_accu` | float | 城市累计值 |
| `cnt_val` | float | 农村当月值 |
| `cnt_yoy` | float | 农村同比（%） |
| `cnt_mom` | float | 农村环比（%） |
| `cnt_accu` | float | 农村累计值 |

## cn_ppi · 工业生产者出厂价格指数（PPI）

可查询：True；字段数：31。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `month` | str | 月份YYYYMM |
| `ppi_yoy` | float | PPI：全部工业品：当月同比 |
| `ppi_mp_yoy` | float | PPI：生产资料：当月同比 |
| `ppi_mp_qm_yoy` | float | PPI：生产资料：采掘业：当月同比 |
| `ppi_mp_rm_yoy` | float | PPI：生产资料：原料业：当月同比 |
| `ppi_mp_p_yoy` | float | PPI：生产资料：加工业：当月同比 |
| `ppi_cg_yoy` | float | PPI：生活资料：当月同比 |
| `ppi_cg_f_yoy` | float | PPI：生活资料：食品类：当月同比 |
| `ppi_cg_c_yoy` | float | PPI：生活资料：衣着类：当月同比 |
| `ppi_cg_adu_yoy` | float | PPI：生活资料：一般日用品类：当月同比 |
| `ppi_cg_dcg_yoy` | float | PPI：生活资料：耐用消费品类：当月同比 |
| `ppi_mom` | float | PPI：全部工业品：环比 |
| `ppi_mp_mom` | float | PPI：生产资料：环比 |
| `ppi_mp_qm_mom` | float | PPI：生产资料：采掘业：环比 |
| `ppi_mp_rm_mom` | float | PPI：生产资料：原料业：环比 |
| `ppi_mp_p_mom` | float | PPI：生产资料：加工业：环比 |
| `ppi_cg_mom` | float | PPI：生活资料：环比 |
| `ppi_cg_f_mom` | float | PPI：生活资料：食品类：环比 |
| `ppi_cg_c_mom` | float | PPI：生活资料：衣着类：环比 |
| `ppi_cg_adu_mom` | float | PPI：生活资料：一般日用品类：环比 |
| `ppi_cg_dcg_mom` | float | PPI：生活资料：耐用消费品类：环比 |
| `ppi_accu` | float | PPI：全部工业品：累计同比 |
| `ppi_mp_accu` | float | PPI：生产资料：累计同比 |
| `ppi_mp_qm_accu` | float | PPI：生产资料：采掘业：累计同比 |
| `ppi_mp_rm_accu` | float | PPI：生产资料：原料业：累计同比 |
| `ppi_mp_p_accu` | float | PPI：生产资料：加工业：累计同比 |
| `ppi_cg_accu` | float | PPI：生活资料：累计同比 |
| `ppi_cg_f_accu` | float | PPI：生活资料：食品类：累计同比 |
| `ppi_cg_c_accu` | float | PPI：生活资料：衣着类：累计同比 |
| `ppi_cg_adu_accu` | float | PPI：生活资料：一般日用品类：累计同比 |
| `ppi_cg_dcg_accu` | float | PPI：生活资料：耐用消费品类：累计同比 |

## doc_240 · 金融

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## doc_241 · 货币供应量

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## cn_m · 货币供应量（月）

可查询：True；字段数：10。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `month` | str | 月份YYYYMM |
| `m0` | float | M0（亿元） |
| `m0_yoy` | float | M0同比（%） |
| `m0_mom` | float | M0环比（%） |
| `m1` | float | M1（亿元） |
| `m1_yoy` | float | M1同比（%） |
| `m1_mom` | float | M1环比（%） |
| `m2` | float | M2（亿元） |
| `m2_yoy` | float | M2同比（%） |
| `m2_mom` | float | M2环比（%） |

## doc_309 · 社会融资

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## sf_month · 社融增量（月度）

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `month` | str | 月度 |
| `inc_month` | float | 社融增量当月值（亿元） |
| `inc_cumval` | float | 社融增量累计值（亿元） |
| `stk_endval` | float | 社融存量期末值（万亿元） |

## doc_324 · 景气度

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## cn_pmi · 采购经理指数（PMI）

可查询：True；字段数：60。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `month` | str | 月份YYYYMM |
| `pmi010000` | float | 制造业PMI |
| `pmi010100` | float | 制造业PMI:企业规模/大型企业 |
| `pmi010200` | float | 制造业PMI:企业规模/中型企业 |
| `pmi010300` | float | 制造业PMI:企业规模/小型企业 |
| `pmi010400` | float | 制造业PMI:构成指数/生产指数 |
| `pmi010401` | float | 制造业PMI:构成指数/生产指数:企业规模/大型企业 |
| `pmi010402` | float | 制造业PMI:构成指数/生产指数:企业规模/中型企业 |
| `pmi010403` | float | 制造业PMI:构成指数/生产指数:企业规模/小型企业 |
| `pmi010500` | float | 制造业PMI:构成指数/新订单指数 |
| `pmi010501` | float | 制造业PMI:构成指数/新订单指数:企业规模/大型企业 |
| `pmi010502` | float | 制造业PMI:构成指数/新订单指数:企业规模/中型企业 |
| `pmi010503` | float | 制造业PMI:构成指数/新订单指数:企业规模/小型企业 |
| `pmi010600` | float | 制造业PMI:构成指数/供应商配送时间指数 |
| `pmi010601` | float | 制造业PMI:构成指数/供应商配送时间指数:企业规模/大型企业 |
| `pmi010602` | float | 制造业PMI:构成指数/供应商配送时间指数:企业规模/中型企业 |
| `pmi010603` | float | 制造业PMI:构成指数/供应商配送时间指数:企业规模/小型企业 |
| `pmi010700` | float | 制造业PMI:构成指数/原材料库存指数 |
| `pmi010701` | float | 制造业PMI:构成指数/原材料库存指数:企业规模/大型企业 |
| `pmi010702` | float | 制造业PMI:构成指数/原材料库存指数:企业规模/中型企业 |
| `pmi010703` | float | 制造业PMI:构成指数/原材料库存指数:企业规模/小型企业 |
| `pmi010800` | float | 制造业PMI:构成指数/从业人员指数 |
| `pmi010801` | float | 制造业PMI:构成指数/从业人员指数:企业规模/大型企业 |
| `pmi010802` | float | 制造业PMI:构成指数/从业人员指数:企业规模/中型企业 |
| `pmi010803` | float | 制造业PMI:构成指数/从业人员指数:企业规模/小型企业 |
| `pmi010900` | float | 制造业PMI:其他/新出口订单 |
| `pmi011000` | float | 制造业PMI:其他/进口 |
| `pmi011100` | float | 制造业PMI:其他/采购量 |
| `pmi011200` | float | 制造业PMI:其他/主要原材料购进价格 |
| `pmi011300` | float | 制造业PMI:其他/出厂价格 |
| `pmi011400` | float | 制造业PMI:其他/产成品库存 |
| `pmi011500` | float | 制造业PMI:其他/在手订单 |
| `pmi011600` | float | 制造业PMI:其他/生产经营活动预期 |
| `pmi011700` | float | 制造业PMI:分行业/装备制造业 |
| `pmi011800` | float | 制造业PMI:分行业/高技术制造业 |
| `pmi011900` | float | 制造业PMI:分行业/基础原材料制造业 |
| `pmi012000` | float | 制造业PMI:分行业/消费品制造业 |
| `pmi020100` | float | 非制造业PMI:商务活动 |
| `pmi020101` | float | 非制造业PMI:商务活动:分行业/建筑业 |
| `pmi020102` | float | 非制造业PMI:商务活动:分行业/服务业业 |
| `pmi020200` | float | 非制造业PMI:新订单指数 |
| `pmi020201` | float | 非制造业PMI:新订单指数:分行业/建筑业 |
| `pmi020202` | float | 非制造业PMI:新订单指数:分行业/服务业 |
| `pmi020300` | float | 非制造业PMI:投入品价格指数 |
| `pmi020301` | float | 非制造业PMI:投入品价格指数:分行业/建筑业 |
| `pmi020302` | float | 非制造业PMI:投入品价格指数:分行业/服务业 |
| `pmi020400` | float | 非制造业PMI:销售价格指数 |
| `pmi020401` | float | 非制造业PMI:销售价格指数:分行业/建筑业 |
| `pmi020402` | float | 非制造业PMI:销售价格指数:分行业/服务业 |
| `pmi020500` | float | 非制造业PMI:从业人员指数 |
| `pmi020501` | float | 非制造业PMI:从业人员指数:分行业/建筑业 |
| `pmi020502` | float | 非制造业PMI:从业人员指数:分行业/服务业 |
| `pmi020600` | float | 非制造业PMI:业务活动预期指数 |
| `pmi020601` | float | 非制造业PMI:业务活动预期指数:分行业/建筑业 |
| `pmi020602` | float | 非制造业PMI:业务活动预期指数:分行业/服务业 |
| `pmi020700` | float | 非制造业PMI:新出口订单 |
| `pmi020800` | float | 非制造业PMI:在手订单 |
| `pmi020900` | float | 非制造业PMI:存货 |
| `pmi021000` | float | 非制造业PMI:供应商配送时间 |
| `pmi030000` | float | 中国综合PMI:产出指数 |

## doc_217 · 国际宏观

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## doc_218 · 美国利率

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## us_tycr · 国债收益率曲线利率

可查询：True；字段数：14。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 日期 |
| `m1` | float | 1月期 |
| `m2` | float | 2月期 |
| `m3` | float | 3月期 |
| `m4` | float | 4月期（数据从20221019开始） |
| `m6` | float | 6月期 |
| `y1` | float | 1年期 |
| `y2` | float | 2年期 |
| `y3` | float | 3年期 |
| `y5` | float | 5年期 |
| `y7` | float | 7年期 |
| `y10` | float | 10年期 |
| `y20` | float | 20年期 |
| `y30` | float | 30年期 |

## us_trycr · 国债实际收益率曲线利率

可查询：True；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 日期 |
| `y5` | float | 5年期 |
| `y7` | float | 7年期 |
| `y10` | float | 10年期 |
| `y20` | float | 20年期 |
| `y30` | float | 30年期 |

## us_tbr · 短期国债利率

可查询：True；字段数：13。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 日期 |
| `w4_bd` | float | 4周银行折现收益率 |
| `w4_ce` | float | 4周票面利率 |
| `w8_bd` | float | 8周银行折现收益率 |
| `w8_ce` | float | 8周票面利率 |
| `w13_bd` | float | 13周银行折现收益率 |
| `w13_ce` | float | 13周票面利率 |
| `w17_bd` | float | 17周银行折现收益率（数据从20221019开始） |
| `w17_ce` | float | 17周票面利率（数据从20221019开始） |
| `w26_bd` | float | 26周银行折现收益率 |
| `w26_ce` | float | 26周票面利率 |
| `w52_bd` | float | 52周银行折现收益率 |
| `w52_ce` | float | 52周票面利率 |

## us_tltr · 国债长期利率

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 日期 |
| `ltc` | float | 收益率 LT COMPOSITE (>10 Yrs) |
| `cmt` | float | 20年期CMT利率(TREASURY 20-Yr CMT) |
| `e_factor` | float | 外推因子EXTRAPOLATION FACTOR |

## us_trltr · 国债长期利率平均值

可查询：True；字段数：2。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 日期 |
| `ltr_avg` | float | 实际平均利率LT Real Average (10> Yrs) |

## doc_523 · 美国景气度

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## us_pmi · 采购经理人指数

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 日期（YYYYMMDD） |
| `category` | str | 数据分类 |
| `unit` | str | 单位 |
| `value` | float | 值 |

## doc_525 · 美国国民经济

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## us_unemployment · 美国劳工统计局BLS

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 日期 |
| `category` | str | 数据分类 |
| `frequency` | str | 更新频率 |
| `unit` | str | 单位 |
| `value` | float | 值 |

## us_rs · 美国零售销售月度变化

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 日期 |
| `category` | str | 数据分类 |
| `unit` | str | 单位 |
| `value` | float | 值 |

## us_hs · 美国新房开工数量

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 日期 |
| `category` | str | 数据分类 |
| `unit` | str | 单位 |
| `value` | float | 值 |

## us_bp · 美国新发建筑许可

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 日期 |
| `category` | str | 数据分类 |
| `unit` | str | 单位 |
| `value` | float | 值 |

## us_job_offers · 美国职位空缺与劳动力流动调查

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_date` | str | 日期 |
| `category` | str | 数据分类 |
| `unit` | str | 单位 |
| `value` | float | 值 |

## doc_529 · 美国价格指数

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## us_pce · 美国核心 PCE 物价指数

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 日期 |
| `category` | str | 数据分类 |
| `unit` | str | 单位 |
| `value` | float | 值 |

## us_ppi · 美国生产者价格指数

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 日期 |
| `category` | str | 数据分类 |
| `unit` | str | 单位 |
| `value` | float | 值 |

## doc_508 · 韩国市场

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## stk_trend_kofia · 韩国股票市场趋势

可查询：True；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期(快照日,YYYYMMDD) |
| `category` | str | 项目大类:Stock Price Index：股票价格指数/Trading Size：交易规模/Market Cap.：市值 |
| `metric` | str | 指标 |
| `kospi` | float | 韩国综合股价指数(KOSPI) |
| `kosdaq` | float | 韩国创业板指数(KOSDAQ) |
| `k_otc` | float | K-OTC指数 |

## stk_funding_kofia · 韩国股票市场资金详情

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 日期（交易日）（YYYYMMDD） |
| `investor_deposits` | float | 投资者保证金存款（不含衍生品交易保证金） |
| `investor_deposits_deriv` | float | 交易所交易衍生品客户保证金 |
| `rp_sales_balance` | float | 回购协议（RP）卖出余额 |
| `brokerage_receivables` | float | 券商经纪应收款项 |
| `liquidated_amount` | float | 经纪应收款项回收（Covering）金额 |
| `liq_to_recv_ratio` | float | 回收金额/应收款项比率（%） |

## fund_aum_amc_kofia · 韩国资产管理公司的AUM

可查询：True；字段数：22。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期(YYYYMMDD; 区间报表=行日期, 快照报表=快照日) |
| `value_type` | str | 指标类型(AUM/NAV/FUND_COUNT/SALES/ACCOUNTS) |
| `investment_region` | str | 投资区域(Investment Region)ALL：全部,Domestic：本土,Overseas：海外 Overseas (30% or more)：境外资产占比 ≥ 30% Overseas (60% or more)：境外资产占比 ≥ 60% |
| `cis_type` | str | CIS类型(CIS Type)ALL：全部 Investment Company：投资公司 Investment Limited Company：投资有限责任公司 Investment Trust：投资信托 |
| `public_private` | str | 公募/私募(Public/Private) |
| `company_name` | str | 公司名称 |
| `securities_equity` | float | 证券-股票型 |
| `securities_hybrid_equity` | float | 证券-混合股票型 |
| `securities_hybrid_bond` | float | 证券-混合债券型 |
| `securities_bond` | float | 证券-债券型 |
| `securities_fund_of_funds` | float | 证券-母基金 |
| `short_term_finance` | float | 短期金融 |
| `derivatives` | float | 衍生品 |
| `real_estate` | float | 房地产 |
| `special_asset` | float | 特殊资产 |
| `hybrid_asset` | float | 混合资产 |
| `pef` | float | 私募股权基金 |
| `other_discretionary` | float | 其他全权委托投资资产 |
| `total` | float | 合计 |
| `under_fiduciary_mgmt` | float | 受托管理 |
| `change_prev_day` | float | 较前一日变动 |
| `change_prev_year` | float | 较上年变动 |

## fund_aum_type_kofia · 韩国投资资产类型的基金AUM

可查询：True；字段数：12。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期(YYYYMMDD) |
| `equity` | float | 股票型 |
| `hybrid_equity` | float | 混合-股票型 |
| `hybrid_bond` | float | 混合-债券型 |
| `bond` | float | 债券型 |
| `fund_of_funds` | float | 母基金 |
| `short_term_finance` | float | 短期金融 |
| `derivatives` | float | 衍生品 |
| `real_estate` | float | 房地产 |
| `special_asset` | float | 特殊资产 |
| `hybrid_asset` | float | 混合资产 |
| `total` | float | 合计 |

## fund_flow_kofia · 韩国基金资金流

可查询：True；字段数：14。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期(YYYYMMDD) |
| `cis_type` | str | CIS类型 |
| `public_private` | str | 公募/私募(Public/Private) |
| `fund_category` | str | 基金类别 |
| `etf_included` | str | 是否包含ETF(1-是 0-否) |
| `total_establishment` | float | 设立(存入)-合计 |
| `total_termination` | float | 终止(赎回)-合计 |
| `total_change` | float | 变动-合计 |
| `domestic_establishment` | float | 设立(存入)-境内投资 |
| `domestic_termination` | float | 终止(赎回)-境内投资 |
| `domestic_change` | float | 变动-境内投资 |
| `overseas_establishment` | float | 设立(存入)-境外投资 |
| `overseas_termination` | float | 终止(赎回)-境外投资 |
| `overseas_change` | float | 变动-境外投资 |

## fund_mmf_kofia · 韩国货币市场基金MMF

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期(YYYYMMDD) |
| `value_type` | str | 指标类型(AUM/NAV/FUND_COUNT/SALES/ACCOUNTS) |
| `asset_management_firm` | str | 资产管理公司(Asset Management Firm) |
| `mmf_total` | float | MMF-合计 |
| `mmf_individual` | float | MMF-个人 |
| `mmf_corporate` | float | MMF-企业 |
| `mmf_under_former_law` | float | 旧法下MMF |
| `change_prev_day` | float | 较前一日变动 |
| `change_prev_month` | float | 较上月变动 |

## fund_overseas_kofia · 韩国海外投资基金规模

可查询：True；字段数：10。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期 |
| `cis_type` | str | CIS类型(CIS Type) |
| `public_private` | str | 公募/私募(Public/Private) |
| `fund_type` | str | 基金类型 |
| `overseas_fund_count` | float | 基金数量-境外投资基金 |
| `overseas_aum` | float | 资产规模-境外投资基金 |
| `overseas_nav` | float | 净值-境外投资基金 |
| `mixed_fund_count` | float | 基金数量-混合(境内外)资产基金 |
| `mixed_aum` | float | 资产规模-混合(境内外)资产基金 |
| `mixed_nav` | float | 净值-混合(境内外)资产基金 |

## fund_sales_kofia · 韩国分销渠道划分的销售余额

可查询：True；字段数：15。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 交易日期(YYYYMMDD) |
| `value_type` | str | 指标类型(AUM/NAV/FUND_COUNT/SALES/ACCOUNTS) |
| `investment_region` | str | 投资区域 |
| `cis_type` | str | CIS类型(CIS Type) |
| `public_private` | str | 公募/私募(Public/Private) |
| `fund_type` | str | 基金类型(Fund Type) |
| `securities_data` | float | 数据-证券 |
| `securities_ratio` | float | 占比-证券 |
| `bank_data` | float | 数据-银行 |
| `bank_ratio` | float | 占比-银行 |
| `insurance_data` | float | 数据-保险 |
| `insurance_ratio` | float | 占比-保险 |
| `others_data` | float | 数据-其他 |
| `others_ratio` | float | 占比-其他 |
| `total` | float | 合计(Total) |

## doc_142 · 大模型语料

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## npr · 国家政策库

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `pubtime` | datetime | 发布时间 |
| `title` | str | 标题 |
| `url` | str | 政策文件url |
| `content_html` | str | 正文内容 |
| `pcode` | str | 发文字号 |
| `puborg` | str | 发文机关 |
| `ptype` | str | 主题分类 |

## research_report · 券商研究报告

可查询：True；字段数：10。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `trade_date` | str | 研报发布时间 |
| `abstr` | str | 研报摘要 |
| `title` | str | 研报标题 |
| `report_type` | str | 研报类别 |
| `author` | str | 作者 |
| `name` | str | 股票名称 |
| `ts_code` | str | 股票代码 |
| `inst_csname` | str | 机构简称 |
| `ind_name` | str | 行业名称 |
| `url` | str | 下载链接 |

## monetary_policy · 央行货币政策执行报告

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `pub_date` | str | 发布日期 |
| `title` | str | 标题 |
| `url` | str | 原文链接 |
| `pdf_url` | str | pdf链接 |
| `content_html` | str | 带标签的正文内容 |

## news · 新闻快讯（短讯）

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `datetime` | str | 新闻发布时间 |
| `content` | str | 内容 |
| `title` | str | 标题 |
| `channels` | str | 分类 |

## major_news · 新闻通讯（长篇）

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `title` | str | 标题 |
| `content` | str | 内容 (默认不显示，需要在fields里指定) |
| `pub_time` | str | 发布时间 |
| `src` | str | 来源网站 |

## cctv_news · 新闻联播文字稿

可查询：True；字段数：3。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `date` | str | 日期 |
| `title` | str | 标题 |
| `content` | str | 内容 |

## anns_d · 上市公司公告

可查询：True；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ann_date` | str | 公告日期 |
| `ts_code` | str | 股票代码 |
| `name` | str | 股票名称 |
| `title` | str | 标题 |
| `url` | str | URL，原文下载链接 |
| `rec_time` | datetime | 发布时间 |

## irm_qa_sh · 上证e互动问答

可查询：True；字段数：6。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `name` | str | 公司名称 |
| `trade_date` | str | 日期 |
| `q` | str | 问题 |
| `a` | str | 回复 |
| `pub_time` | datetime | 回复时间 |

## irm_qa_sz · 深证易互动问答

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `ts_code` | str | 股票代码 |
| `name` | str | 公司名称 |
| `trade_date` | str | 发布时间 |
| `q` | str | 问题 |
| `a` | str | 回复 |
| `pub_time` | str | 答复时间 |
| `industry` | str | 涉及行业 |

## fintech_award · 金融科技发展奖获奖

可查询：True；字段数：7。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `year` | None | 公示标题中的年度； |
| `seq_no` | int | 源表序号；专项奖小节从 1 重新编号 |
| `project_name` | str | 获奖项目名称 |
| `lead_org` | str | 完成单位中的第一家（牵头单位） |
| `participant_org` | str | 完成单位中除第一家以外的其余单位，顿号分隔；无则空 |
| `contributors` | str | 主要完成人（员），顿号分隔 |
| `award_grade` | str | 特等奖、一等奖、二等奖、三等奖或微创新奖 |

## doc_485 · 量化因子库

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## factor_list · 因子列表

可查询：True；字段数：13。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `factor_name` | str | 因子名称 |
| `asset_type` | str | 证券类型：STK股票，IDX指数，ETF，CB可转债 【当前只提供STK股票】 |
| `factor_type` | str | 因子分类 |
| `factor_desc` | str | 因子描述及算法逻辑 |
| `Alpha101` | Alpha101 量价因子 | 基于 WorldQuant 公式计算的量价 Alpha 因子 |
| `Growth` | 成长因子 | 衡量企业盈利和资产增长能力 |
| `Liquidity` | 流动性因子 | 衡量股票交易活跃度和流动性特征 |
| `Momentum` | 动量因子 | 衡量价格趋势延续性 |
| `Quality` | 质量因子 | 衡量企业财务质量和经营效率 |
| `Reversal` | 反转因子 | 捕捉短期价格反转信号 |
| `Risk` | 风险因子 | 衡量股票风险特征（波动率、Beta 等） |
| `Size` | 规模因子 | 衡量市值规模大小 |
| `Value` | 价值因子 | 衡量股票估值水平 |

## factor_value · 因子数据

可查询：True；字段数：4。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `factor_name` | str | 因子名称 |
| `ts_code` | str | 证券代码 |
| `trade_date` | str | 交易日期，格式YYYYMMDD |
| `factor_value` | float | 因子值 |

## doc_474 · 自选组合

可查询：False；字段数：0。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |

## p_list · 组合列表

可查询：True；字段数：5。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `id` | int | 主键 |
| `name` | str | 名称 |
| `desc` | str | 描述 |
| `create_time` | datetime | 创建时间 |
| `update_time` | datetime | 修改时间 |

## p_get · 成分查询

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `id` | int | 编号 |
| `ts_code` | str | 成分代码 |
| `ts_type` | str | 成份类型（用户自定义类型，比如按行业、按概念板块或其他） |
| `name` | str | 名称 |
| `desc` | str | 描述 |
| `weight` | float | 权重 |
| `create_time` | datetime | 创建时间 |
| `update_time` | datetime | 修改时间 |

## p_save · 组合保存

可查询：False；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `id` | int | 主键 |
| `ts_code` | str | 成分代码 |
| `ts_type` | str | 成份类型 |
| `name` | str | 名称 |
| `desc` | str | 描述 |
| `weight` | float | 权重 |
| `create_time` | datetime | 创建时间 |
| `update_time` | datetime | 修改时间 |

## p_delete · 组合删除

可查询：False；字段数：1。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `status` | bool | 是否执行成功 |
