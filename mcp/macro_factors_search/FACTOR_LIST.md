# Macro Factors 可请求因子清单

生成时间：2026-12-16T22:47:03+08:00。共 103 个独立因子。

模型先调用 `list_macro_factors` 获取实时目录，再以 `factor_name` 传入下表 ID 或英文名称；此文件是生成时的目录快照。

每次列出或解析因子均同步前端的独立因子索引。`coverage` 只描述当前存档；已登记不代表已有数值、历史完整或通过特定截止时间。来源口径、合约及国家等维度保留。

| 类别 | 数量 |
| --- | --- |
| WTI | 12 |
| SC | 27 |
| Brent | 19 |
| 金融与宏观 | 45 |

必填参数：`factor_name`、`start_date`、`end_date`；可选参数包括 `data_cutoff`、`limit`、`offset`。WTI 分月查询还可用 `contract` 指定合约。见 [CL 合约日历](factors/cl_calendar.csv) 和 [请求规则](docs/API.md#cl)。日期范围包括两端，截止时间及独立审核规则保持不变。

每个因子声明 `observation_value_field` 和 `observation_date_field`。石油独立因子的数值通常在 `rows[].observation.value`；金融数值在 `rows[].observation.close`；经济日历只返回截止前已知日程。单位在 `rows[].unit`。

| 类别 | Factor ID | 可请求英文名称 | 单位 | 频率 | 当前存档状态 |
| --- | --- | --- | --- | --- | --- |
| WTI | `commercial_crude_ex_spr` | US commercial crude oil stocks excluding SPR | thousand barrels | 周 | 有观测值 |
| WTI | `cushing_crude_stocks` | Cushing commercial crude oil stocks | thousand barrels | 周 | 有观测值 |
| WTI | `eia_wti_fob` | EIA WTI Cushing Spot Price FOB | USD/barrel | 日 | 部分 / 有缺口 |
| WTI | `refinery_crude_inputs` | US refinery net crude oil inputs | thousand barrels/day | 周 | 有观测值 |
| WTI | `wti_close` | WTI Close Price | USD/barrel | 日 | 部分 / 有缺口 |
| WTI | `wti_high` | WTI High Price | USD/barrel | 日 | 部分 / 有缺口 |
| WTI | `wti_last_trading_date` | WTI Last Trading Date | date | 日 | 部分 / 有缺口 |
| WTI | `wti_low` | WTI Low Price | USD/barrel | 日 | 部分 / 有缺口 |
| WTI | `wti_open` | WTI Open Price | USD/barrel | 日 | 部分 / 有缺口 |
| WTI | `wti_settlement` | WTI Settlement Price | USD/barrel | 日 | 部分 / 有缺口 |
| WTI | `wti_volume` | WTI Trading Volume | contracts | 日 | 部分 / 有缺口 |
| WTI | `wti_volume_rank_all_months` | WTI All Month Volume Rank | rank | 日 | 无有效数值 |
| SC | `asian_naphtha_imports_monthly_all_origins` | Asian naphtha imports from all origins - monthly control | thousand tonnes | 月 | 有观测值 |
| SC | `china_major_refinery_cdu_oilchem63_candidate` | China major refinery CDU utilization - Oilchem reported 63-refinery sample, vendor crosswalk unverified | percent | 周 | 有观测值 |
| SC | `japan_naphtha_import_bahrain` | Japan naphtha imports from Bahrain | kilolitres | 月 | 有观测值 |
| SC | `japan_naphtha_import_iraq` | Japan naphtha imports from Iraq | kilolitres | 月 | 有观测值 |
| SC | `japan_naphtha_import_kuwait` | Japan naphtha imports from Kuwait | kilolitres | 月 | 有观测值 |
| SC | `japan_naphtha_import_middle_east` | Japan naphtha imports from the Middle East | kilolitres | 月 | 有观测值 |
| SC | `japan_naphtha_import_oman` | Japan naphtha imports from Oman | kilolitres | 月 | 有观测值 |
| SC | `japan_naphtha_import_qatar` | Japan naphtha imports from Qatar | kilolitres | 月 | 有观测值 |
| SC | `japan_naphtha_import_saudi` | Japan naphtha imports from Saudi Arabia | kilolitres | 月 | 有观测值 |
| SC | `japan_naphtha_import_uae` | Japan naphtha imports from the UAE | kilolitres | 月 | 有观测值 |
| SC | `middle_east_asia_naphtha_loadings` | Middle East to Asia actual naphtha loadings | tonnes | 周 | 无有效数值 |
| SC | `naphtha_cracker` | Naphtha-to-ethylene cracker utilization - regional sample unverified | percent | 周 | 有观测值 |
| SC | `sc_account_type` | SC Account Type | category | 日 | 无有效数值 |
| SC | `sc_actual_selected_contract` | SC Actual Selected Contract | category | 日 | 无有效数值 |
| SC | `sc_close` | SC Close Price | CNY/barrel | 日 | 有观测值 |
| SC | `sc_high` | SC High Price | CNY/barrel | 日 | 部分 / 有缺口 |
| SC | `sc_last_trading_date` | SC Last Trading Date | date | 日 | 部分 / 有缺口 |
| SC | `sc_low` | SC Low Price | CNY/barrel | 日 | 部分 / 有缺口 |
| SC | `sc_open` | SC Open Price | CNY/barrel | 日 | 部分 / 有缺口 |
| SC | `sc_open_interest` | SC Open Interest | contracts | 日 | 有观测值 |
| SC | `sc_port_stocks` | China port commercial crude oil stocks | 10,000 tonnes | 周 | 有观测值 |
| SC | `sc_reduction_deadline` | SC Account Reduction Deadline | date | 日 | 无有效数值 |
| SC | `sc_refinery_major` | China major refinery crude distillation utilization | percent | 周 | 部分 / 有缺口 |
| SC | `sc_settlement` | SC Settlement Price | CNY/barrel | 日 | 有观测值 |
| SC | `sc_volume` | SC Trading Volume | contracts | 日 | 有观测值 |
| SC | `sc_volume_rank_all_months` | SC All Month Volume Rank | rank | 日 | 有观测值 |
| SC | `sc_warehouse` | INE registered crude oil warehouse warrants | barrels | 日 | 有观测值 |
| Brent | `brent_calendar_spread` | Brent Fixed Month Settlement Spread | USD/barrel | 日 | 有观测值 |
| Brent | `brent_chart_price_candidate` | Brent Chart Price Candidate | USD/barrel | 日 | 有观测值 |
| Brent | `brent_chart_spread_candidate` | Brent Chart Spread Candidate | USD/barrel | 日 | 有观测值 |
| Brent | `brent_last_trading_date` | Brent Last Trading Date | date | 日 | 部分 / 有缺口 |
| Brent | `brent_open` | Brent Open Price | USD/barrel | 日 | 无有效数值 |
| Brent | `brent_settlement` | Brent Settlement Price | USD/barrel | 日 | 有观测值 |
| Brent | `brent_volume` | Brent Trading Volume | contracts | 日 | 无有效数值 |
| Brent | `brent_volume_rank_all_months` | Brent All Month Volume Rank | rank | 日 | 无有效数值 |
| Brent | `country_crude_closing_stocks_monthly` | National crude oil closing stocks - includes reserve boundaries | thousand barrels | 月 | 有观测值 |
| Brent | `eia_brent_fob` | EIA Europe Brent Spot Price FOB | USD/barrel | 日 | 部分 / 有缺口 |
| Brent | `europe_commercial_crude_monthly` | Europe including Norway commercial crude oil stocks | million barrels | 月 | 有观测值 |
| Brent | `global_onshore_commercial_crude` | Global onshore commercial crude stocks - excludes SPR, transit and floating | barrels | 周 | 无有效数值 |
| Brent | `japan_commercial_crude_monthly` | Japan commercial crude oil stocks | million barrels | 月 | 有观测值 |
| Brent | `middle_east_actual_crude_loadings` | Middle East actual crude loadings - fixed countries, including bypass exports | barrels/day | 周 | 无有效数值 |
| Brent | `middle_east_actual_daily_loadings` | Middle East actual daily crude loadings with fixed scope | barrels/day | 日 | 无有效数值 |
| Brent | `middle_east_crude_exports_monthly` | Middle East national crude oil exports - monthly control | thousand barrels/day | 月 | 有观测值 |
| Brent | `middle_east_tanker_activity_proxy` | Middle East port tanker export activity - estimate, all tanker cargoes | tonnes | 日 | 有观测值 |
| Brent | `oil_floating` | Global floating crude oil stocks | 100 million barrels | 周 | 有观测值 |
| Brent | `oil_in_transit` | Global crude oil in transit | 100 million barrels | 周 | 有观测值 |
| 金融与宏观 | `acm_tp10` | US 10 Year ACM Term Premium | % | 日 | 有观测值 |
| 金融与宏观 | `breakeven10y` | US 10 Year Breakeven Inflation Rate | % | 日 | 有观测值 |
| 金融与宏观 | `cftc_gold_net` | CFTC Gold Non Commercial Net Positions | contracts | 周 | 有观测值 |
| 金融与宏观 | `cftc_gold_net_long` | CFTC Gold Non Commercial Long Positions | contracts | 周 | 有观测值 |
| 金融与宏观 | `cftc_gold_net_short` | CFTC Gold Non Commercial Short Positions | contracts | 周 | 有观测值 |
| 金融与宏观 | `cn_gold_reserves` | China Central Bank Gold Reserves | 万盎司 | 月 | 有观测值 |
| 金融与宏观 | `cn_house_yoy` | China 70 City New Home Prices Year on Year | % | 月 | 有观测值 |
| 金融与宏观 | `comex_basis` | COMEX Gold Futures Spot Basis | USD/troy ounce | 日 | 有观测值 |
| 金融与宏观 | `comex_basis_futures` | COMEX Gold Front Month Price | USD/troy ounce | 日 | 有观测值 |
| 金融与宏观 | `comex_basis_spot` | London Spot Gold Price | USD/troy ounce | 日 | 有观测值 |
| 金融与宏观 | `comex_gold_stock` | COMEX Gold Inventory | 吨 | 日 | 有观测值 |
| 金融与宏观 | `dxy` | US Dollar Index | 点 | 日 | 有观测值 |
| 金融与宏观 | `economic_calendar` | US Economic Release Calendar | 事件 | 日程 | 有观测值 |
| 金融与宏观 | `fed_cycle` | Federal Funds Target Midpoint | % | 日程 | 有观测值 |
| 金融与宏观 | `fed_cycle_projections` | Federal Reserve Current Year End Median Projection | % | 日程 | 有观测值 |
| 金融与宏观 | `fed_total_assets` | Federal Reserve Total Assets | 十亿美元 | 周 | 有观测值 |
| 金融与宏观 | `g8_fx` | Chinese Yuan Exchange Rate | CNY/USD | 日 | 有观测值 |
| 金融与宏观 | `g8_premium` | Shanghai London Gold Premium | CNY/gram | 日 | 有观测值 |
| 金融与宏观 | `gold_physical_ratio` | Global Physical Gold Demand to Mine Supply Ratio | ratio | 季 | 有观测值 |
| 金融与宏观 | `gold_physical_ratio_bars_coins` | Global Gold Bar and Coin Demand | tonnes | 季 | 有观测值 |
| 金融与宏观 | `gold_physical_ratio_central_banks` | Central Bank Gold Net Demand | tonnes | 季 | 有观测值 |
| 金融与宏观 | `gold_physical_ratio_etf` | Global Gold ETF Net Demand | tonnes | 季 | 有观测值 |
| 金融与宏观 | `gold_physical_ratio_mine` | Global Gold Mine Supply | tonnes | 季 | 有观测值 |
| 金融与宏观 | `gold_ratios` | Gold Relative Value Signal Count | count | 日 | 有观测值 |
| 金融与宏观 | `gold_ratios_copper` | Gold Copper Ratio | ratio | 日 | 有观测值 |
| 金融与宏观 | `gold_ratios_oil` | Gold Oil Ratio | ratio | 日 | 有观测值 |
| 金融与宏观 | `gold_ratios_silver` | Gold Silver Ratio | ratio | 日 | 有观测值 |
| 金融与宏观 | `gold_reserve_share` | Global Central Bank Gold Reserve Share | % | 季 | 有观测值 |
| 金融与宏观 | `gpr` | Geopolitical Risk Index | 点 | 日 | 有观测值 |
| 金融与宏观 | `gvz` | CBOE Gold Volatility Index | 点 | 日 | 有观测值 |
| 金融与宏观 | `marshall_k` | Marshall K Ratio | percentage points | 季 | 有观测值 |
| 金融与宏观 | `marshall_k_gdp` | US Nominal GDP Annual Rate | USD billion | 季 | 有观测值 |
| 金融与宏观 | `marshall_k_m2` | US M2 Monthly Level | USD billion | 月 | 有观测值 |
| 金融与宏观 | `ofr_fsi` | OFR Financial Stress Index | 点 | 日 | 有观测值 |
| 金融与宏观 | `shfe_au_warrant` | SHFE Gold Warehouse Warrants | 吨 | 日 | 有观测值 |
| 金融与宏观 | `sofr_iorb` | SOFR IORB Liquidity Spread | bp | 日 | 有观测值 |
| 金融与宏观 | `sofr_iorb_iorb` | IORB Rate | % | 日 | 有观测值 |
| 金融与宏观 | `sofr_iorb_sofr` | SOFR Rate | % | 日 | 有观测值 |
| 金融与宏观 | `spdr` | SPDR Gold Holdings | 吨 | 日 | 有观测值 |
| 金融与宏观 | `us10y` | US 10 Year Treasury Yield | % | 日 | 有观测值 |
| 金融与宏观 | `us10y_real` | US 10 Year TIPS Real Yield | % | 日 | 有观测值 |
| 金融与宏观 | `us30y` | US 30 Year Treasury Yield | % | 日 | 有观测值 |
| 金融与宏观 | `us_epu` | US Economic Policy Uncertainty Index | 点 | 月 | 有观测值 |
| 金融与宏观 | `usd_reserve_share` | US Dollar Share of Foreign Exchange Reserves | % | 季 | 有观测值 |
| 金融与宏观 | `vix` | CBOE VIX Volatility Index | 点 | 日 | 有观测值 |

完整机器目录：[available_factors.json](factors/available_factors.json)。保留逐因子的来源绑定、数据区间、有效/缺失计数、缺口和检索函数。重新生成：`python3 ops/export_macro_factor_catalog.py`。
