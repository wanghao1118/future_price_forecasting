# 模型可检索的数据字段

由官方文档生成的快照；账户权限及历史覆盖仍按实际响应判断。

优先调用目录和 describe 工具分页发现字段，不把整份文档一次塞入模型上下文。

## options_market_data · 期权行情

可查询：False；字段数：111。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.available` | boolean | 当前子模式是否可交付。 |
| `data.contract` | unspecified | 本端点的 contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `data.coverage.status` | string | 所属数据、任务或交付对象的状态。 |
| `data.coverage.complete` | boolean | 该字段所属范围的完整性；不与分页结束混同。 |
| `data.coverage.requested_contracts` | integer | 本端点的 requested_contracts 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.coverage.returned_contracts` | integer | 本端点的 returned_contracts 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.coverage.missing_codes` | array | 本端点的 missing_codes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.data_charge_status` | string | 本次数据计费状态。 |
| `data.error_code` | string | 稳定错误分类。 |
| `data.external_data_request_made` | boolean | 本端点的 external_data_request_made 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.field_metadata` | object | 字段单位、定义与可用状态。 |
| `data.field_metadata.strike_price` | object | 本端点的 strike_price 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.field_metadata.strike_price.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.strike_price.currency` | string | 本端点的 currency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.field_metadata.latest` | object | 本端点的 latest 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.field_metadata.latest.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.latest.currency` | string | 本端点的 currency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.field_metadata.close` | object | 该观察周期收盘价。 |
| `data.field_metadata.close.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.close.currency` | string | 本端点的 currency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.field_metadata.close.alias_of` | string | 本端点的 alias_of 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.field_metadata.volume` | object | 该合同定义的成交数量；股、手、张或份由字段单位给出。 |
| `data.field_metadata.volume.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.volume.scale` | integer | 本端点的 scale 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.field_metadata.open_interest` | object | 本端点的 open_interest 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.field_metadata.open_interest.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.open_interest.scale` | integer | 本端点的 scale 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.field_metadata.observation_time` | object | 本端点的 observation_time 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.field_metadata.observation_time.timezone` | string | 本端点的 timezone 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.field_metadata.observation_time.semantic_type` | string | 本端点的 semantic_type 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.market` | string | 本端点的 market 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.message` | string | 说明文字。 |
| `data.operation` | unspecified | 本端点的 operation 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].close` | unspecified | 该观察周期收盘价。 |
| `data.rows[].contract_code` | string | 本端点的 contract_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].contract_month` | unspecified | 本端点的 contract_month 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].contract_multiplier` | unspecified | 本端点的 contract_multiplier 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].contract_name` | unspecified | 本端点的 contract_name 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].days_to_expiry` | unspecified | 本端点的 days_to_expiry 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].exercise_style` | unspecified | 本端点的 exercise_style 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].first_trade_date` | unspecified | 本端点的 first_trade_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].last_trade_date` | unspecified | 本端点的 last_trade_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].observation_date` | unspecified | 本次观察日期；不是公布时间。 |
| `data.rows[].observation_time` | unspecified | 本端点的 observation_time 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].option_type` | unspecified | 本端点的 option_type 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].option_type_label` | unspecified | 本端点的 option_type_label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].option_variety_code` | unspecified | 本端点的 option_variety_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.rows[].settlement_method` | unspecified | 本端点的 settlement_method 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].strike_price` | unspecified | 本端点的 strike_price 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].underlying_code` | unspecified | 本端点的 underlying_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].underlying_name` | unspecified | 本端点的 underlying_name 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.contract` | string | 本端点的 contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.date` | unspecified | 观察日期，具体频率依合同。 |
| `data.summary.end_date` | unspecified | 本端点的 end_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.greeks_date_span_policy` | unspecified | 本端点的 greeks_date_span_policy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.greeks_model_parity_status` | unspecified | 本端点的 greeks_model_parity_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.market` | string | 本端点的 market 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.minute_time_contract` | unspecified | 本端点的 minute_time_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.operation` | string | 本端点的 operation 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.option_type` | string | 本端点的 option_type 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.pit_guard` | unspecified | 本端点的 pit_guard 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.pit_guard.definition_id` | string | 稳定定义标识。 |
| `data.summary.pit_guard.definition_version` | string | 本端点的 definition_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.pit_guard.pit_certified` | boolean | 本端点的 pit_certified 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.pit_mode` | unspecified | 本端点的 pit_mode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.point_in_time_ready` | unspecified | 本端点的 point_in_time_ready 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.summary.production_ready_scope` | string | 本端点的 production_ready_scope 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.returned_contracts` | integer | 本端点的 returned_contracts 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.returned_rows` | integer | 本端点的 returned_rows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.snapshot_batch_limit` | integer | 本端点的 snapshot_batch_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.snapshot_complete` | unspecified | 本端点的 snapshot_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.snapshot_fields` | array | 本端点的 snapshot_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.snapshot_requested` | boolean | 本端点的 snapshot_requested 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.start_date` | unspecified | 本端点的 start_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.strike` | number | 本端点的 strike 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.underlying` | string | 本端点的 underlying 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.underlying` | unspecified | 本端点的 underlying 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `error_code` | string | 稳定错误分类。 |
| `message` | string | 说明文字。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `warnings` | array | 缺口或使用限制说明。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].volume` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].is_eod` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].is_realtime` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].feed_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].delay_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## us_options_capability_gate · 美股期权能力边界

可查询：False；字段数：22。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.operation` | unspecified | 本端点的 operation 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.underlying` | unspecified | 本端点的 underlying 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.contract` | unspecified | 本端点的 contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.available` | boolean | 当前子模式是否可交付。 |
| `data.error_code` | string | 稳定错误分类。 |
| `data.message` | string | 说明文字。 |
| `data.required_contract_fields` | array | 本端点的 required_contract_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.required_quote_fields` | array | 本端点的 required_quote_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.required_greek_fields` | array | 本端点的 required_greek_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.capability_evidence` | object | 本端点的 capability_evidence 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.capability_evidence.tested_channels` | integer | 本端点的 tested_channels 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.capability_evidence.result` | string | 本端点的 result 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.capability_evidence.validation_scope` | string | 本端点的 validation_scope 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.external_data_request_made` | boolean | 本端点的 external_data_request_made 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.data_charge_status` | string | 本次数据计费状态。 |
| `data.quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.next_action` | string | 本端点的 next_action 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `error_code` | string | 稳定错误分类。 |
| `message` | string | 说明文字。 |

## market_microstructure_call_auction · 集合竞价

可查询：True；字段数：247。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.raw_rows` | array | 本端点的 raw_rows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row` | unspecified | 单条观察记录。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.warnings` | unspecified | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.rows[].dde` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].pre_close` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].auctionDde` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].updated_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].asset_as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].auction_dde` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].data_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.dde` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.dde.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.dde.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.dde.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.dde.formula` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.dde.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.dde.unavailable_reason` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_dde` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_dde.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_dde.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_dde.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_dde.formula` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_dde.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_dde.unavailable_reason` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_price` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_price.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_price.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_price.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_price.formula` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_price.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_price.unavailable_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_amount` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_amount.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_amount.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_amount.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_amount.formula` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_amount.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_amount.unavailable_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_volume` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_volume.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_volume.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_volume.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_volume.formula` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_volume.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_volume.unavailable_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_gain_pct` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_gain_pct.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_gain_pct.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_gain_pct.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_gain_pct.formula` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_gain_pct.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_gain_pct.unavailable_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_net_inflow` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_net_inflow.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_net_inflow.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_net_inflow.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_net_inflow.formula` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_net_inflow.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_net_inflow.unavailable_reason` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_volume_ratio` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_volume_ratio.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_volume_ratio.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_volume_ratio.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_volume_ratio.formula` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_volume_ratio.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_volume_ratio.unavailable_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_turnover_rate` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_turnover_rate.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_turnover_rate.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_turnover_rate.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_turnover_rate.formula` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_turnover_rate.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_status.auction_turnover_rate.unavailable_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].is_suspended` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].auction_price` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].auction_stage` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].analysis_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].auctionGainPct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].auction_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].auction_volume` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_coverage` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_coverage.ratio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_coverage.total` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].field_coverage.available` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].matched_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].matched_volume` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].coverage_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].auctionNetInflow` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].auction_gain_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].daily_dde_amount` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].daily_net_inflow` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].indicative_price` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].free_float_shares` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].auctionVolumeRatio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].auction_net_inflow` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].auctionTurnoverRate` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].no_auction_expected` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].auction_volume_ratio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].requested_trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].auction_turnover_rate` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].indicative_change_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].auction_volume_ratio_sample_size` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.symbol` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.coverage` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.asset_as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.data_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.is_suspended` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.auction_stage` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.analysis_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.field_coverage` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.field_coverage.ratio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.field_coverage.total` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.field_coverage.available` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.coverage_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.no_auction_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.no_auction_expected` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.requested_trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.billing_unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.reserved_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.billable_symbol_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.settled_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.refunded_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.non_billable_statuses` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.dde` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.pre_close` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.auctionDde` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.updated_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.asset_as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.auction_dde` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.data_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.dde` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.dde.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.dde.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.dde.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.dde.formula` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.dde.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.dde.unavailable_reason` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_dde` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_dde.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_dde.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_dde.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_dde.formula` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_dde.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_dde.unavailable_reason` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_price` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_price.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_price.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_price.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_price.formula` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_price.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_price.unavailable_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_amount` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_amount.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_amount.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_amount.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_amount.formula` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_amount.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_amount.unavailable_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_volume` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_volume.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_volume.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_volume.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_volume.formula` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_volume.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_volume.unavailable_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_gain_pct` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_gain_pct.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_gain_pct.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_gain_pct.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_gain_pct.formula` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_gain_pct.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_gain_pct.unavailable_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_net_inflow` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_net_inflow.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_net_inflow.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_net_inflow.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_net_inflow.formula` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_net_inflow.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_net_inflow.unavailable_reason` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_volume_ratio` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_volume_ratio.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_volume_ratio.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_volume_ratio.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_volume_ratio.formula` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_volume_ratio.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_volume_ratio.unavailable_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_turnover_rate` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_turnover_rate.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_turnover_rate.as_of` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_turnover_rate.basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_turnover_rate.formula` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_turnover_rate.available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_status.auction_turnover_rate.unavailable_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.is_suspended` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.auction_price` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.auction_stage` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.analysis_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.auctionGainPct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.auction_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.auction_volume` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_coverage` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_coverage.ratio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_coverage.total` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.field_coverage.available` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.matched_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.matched_volume` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.coverage_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.auctionNetInflow` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.auction_gain_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.daily_dde_amount` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.daily_net_inflow` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.indicative_price` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.free_float_shares` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.auctionVolumeRatio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.auction_net_inflow` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.auctionTurnoverRate` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.no_auction_expected` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.auction_volume_ratio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.requested_trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.auction_turnover_rate` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.indicative_change_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.auction_volume_ratio_sample_size` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## market_microstructure_convertible_bonds · 可转债行情

可查询：True；字段数：67。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].bond_code` | string | 本端点的 bond_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].bond_name` | unspecified | 本端点的 bond_name 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].stock_code` | string | 完整证券代码。 |
| `data.rows[].rating` | unspecified | 本端点的 rating 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].issue_scale` | unspecified | 本端点的 issue_scale 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].issue_price` | unspecified | 本端点的 issue_price 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].par_value` | unspecified | 本端点的 par_value 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].bond_expire_years` | unspecified | 本端点的 bond_expire_years 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].listing_date` | unspecified | 本端点的 listing_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].value_date` | unspecified | 本端点的 value_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].expire_date` | unspecified | 本端点的 expire_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].cease_date` | unspecified | 本端点的 cease_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].delist_date` | unspecified | 本端点的 delist_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].interest_rate_explain` | unspecified | 本端点的 interest_rate_explain 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].issue_object` | unspecified | 本端点的 issue_object 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].remark` | unspecified | 本端点的 remark 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.symbol` | unspecified | 完整证券或合约标识。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.active_only` | boolean | 本端点的 active_only 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.coverage` | string | 请求范围覆盖、完整性和缺口。 |
| `data.raw_rows` | array | 本端点的 raw_rows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `data.rows[].resale_clause_text` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].redemption_clause_text` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].resale_trigger_ratio_pct` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].resale_window_trading_days` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].redemption_trigger_ratio_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].holder_resale_price_condition` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].redemption_window_trading_days` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].redemption_required_trading_days` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.warnings` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.rating` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.remark` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bond_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bond_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.par_value` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.cease_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.stock_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.value_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.delist_date` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.expire_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.issue_price` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.issue_scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.issue_object` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.listing_date` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bond_expire_years` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.resale_clause_text` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.interest_rate_explain` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.redemption_clause_text` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.resale_trigger_ratio_pct` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.resale_window_trading_days` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.redemption_trigger_ratio_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.holder_resale_price_condition` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.redemption_window_trading_days` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.redemption_required_trading_days` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## market_microstructure_dragon_tiger · 龙虎榜

可查询：True；字段数：75。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.raw_rows` | array | 本端点的 raw_rows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row` | unspecified | 单条观察记录。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.warnings` | unspecified | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.rows[].code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].brief` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].close` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].reason` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].buy_ratio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].buy_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].change_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].net_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].seat_hints` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].sell_ratio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].sell_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].trade_market` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].turnover_rate` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].billboard_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].deal_amount_ratio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.page` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.symbol` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.coverage` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.has_more` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.last_page` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.page_size` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.publisher` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.total_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.next_cursor` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.total_pages` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.published_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.raw_included` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.returned_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.coverage_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.completeness_checks` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.completeness_checks.source_complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.completeness_checks.required_fields_present` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.completeness_checks.stored_row_guard_passed` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.completeness_checks.reported_rows_equal_returned_rows` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.external_data_request_made_by_customer` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.requested_trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.matched_row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.external_data_request_made` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.brief` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.close` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.reason` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.buy_ratio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.buy_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.change_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.net_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.seat_hints` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.sell_ratio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.sell_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.trade_market` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.turnover_rate` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.billboard_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.deal_amount_ratio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## market_microstructure_dragon_tiger_seats · 龙虎榜营业部席位

可查询：True；字段数：49。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.raw_rows` | array | 本端点的 raw_rows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].trade_date` | unspecified | 交易日期。 |
| `data.rows[].code` | string | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data.rows[].seat_name` | unspecified | 本端点的 seat_name 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].direction` | unspecified | 本端点的 direction 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].side_rank` | unspecified | 本端点的 side_rank 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].buy_amount` | unspecified | 买入金额。 |
| `data.rows[].sell_amount` | unspecified | 卖出金额。 |
| `data.rows[].net_amount` | unspecified | 买卖金额净差；正负方向依当前合同。 |
| `data.rows[].institution_flag` | boolean | 本端点的 institution_flag 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].northbound_flag` | boolean | 本端点的 northbound_flag 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].lhasa_flag` | boolean | 本端点的 lhasa_flag 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].hot_money_tags` | array | 本端点的 hot_money_tags 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].reason` | unspecified | 本端点的 reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].close` | unspecified | 该观察周期收盘价。 |
| `data.rows[].change_pct` | unspecified | 价格相对前值变动；百分数或小数尺度以字段定义为准。 |
| `data.rows[].trade_id` | unspecified | 本端点的 trade_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.amount_unit` | string | 本端点的 amount_unit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.buy_row_count` | unspecified | 本端点的 buy_row_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.coverage` | string | 请求范围覆盖、完整性和缺口。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.sell_row_count` | unspecified | 本端点的 sell_row_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.side` | string | 本端点的 side 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.symbol` | string | 完整证券或合约标识。 |
| `data.summary.tag_method` | string | 本端点的 tag_method 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.trade_date` | unspecified | 交易日期。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `data.warnings` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.public_reason` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.recommended_action` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## market_microstructure_l2_radar · 逐笔深度与雷达

可查询：False；字段数：154。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.row` | object | 单条观察记录。 |
| `data.row.code` | unspecified | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data.row.time` | unspecified | 观察时间，具体时区依合同。 |
| `data.row.coverage` | string | 请求范围覆盖、完整性和缺口。 |
| `data.row.l2_status` | string | 深度行情权限及交付状态。 |
| `data.row.bid_total_size` | unspecified | 买方盘口委托量合计。 |
| `data.row.ask_total_size` | unspecified | 卖方盘口委托量合计。 |
| `data.row.bid_ask_imbalance` | unspecified | 买卖委托量不平衡指标，公式依深度合同。 |
| `data.row.best_bid` | unspecified | 本端点的 best_bid 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.best_ask` | unspecified | 本端点的 best_ask 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.spread` | unspecified | 最优卖价与买价差。 |
| `data.row.liquidity_score` | unspecified | 本端点的 liquidity_score 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.pressure_score` | unspecified | 本端点的 pressure_score 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.absorption_score` | unspecified | 本端点的 absorption_score 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.depth_levels` | array | 可交付盘口档位；档位完整性另见 coverage。 |
| `data.row.depth_levels[].level` | unspecified | 分类层级。 |
| `data.row.depth_levels[].bid_price` | unspecified | 本端点的 bid_price 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.depth_levels[].bid_size` | unspecified | 本端点的 bid_size 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.depth_levels[].ask_price` | unspecified | 本端点的 ask_price 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.depth_levels[].ask_size` | unspecified | 本端点的 ask_size 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.notes` | array | 本端点的 notes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].code` | unspecified | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data.rows[].time` | unspecified | 观察时间，具体时区依合同。 |
| `data.rows[].coverage` | string | 请求范围覆盖、完整性和缺口。 |
| `data.rows[].l2_status` | string | 深度行情权限及交付状态。 |
| `data.rows[].bid_total_size` | unspecified | 买方盘口委托量合计。 |
| `data.rows[].ask_total_size` | unspecified | 卖方盘口委托量合计。 |
| `data.rows[].bid_ask_imbalance` | unspecified | 买卖委托量不平衡指标，公式依深度合同。 |
| `data.rows[].best_bid` | unspecified | 本端点的 best_bid 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].best_ask` | unspecified | 本端点的 best_ask 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].spread` | unspecified | 最优卖价与买价差。 |
| `data.rows[].liquidity_score` | unspecified | 本端点的 liquidity_score 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].pressure_score` | unspecified | 本端点的 pressure_score 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].absorption_score` | unspecified | 本端点的 absorption_score 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].depth_levels` | array | 可交付盘口档位；档位完整性另见 coverage。 |
| `data.rows[].depth_levels[].level` | unspecified | 分类层级。 |
| `data.rows[].depth_levels[].bid_price` | unspecified | 本端点的 bid_price 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].depth_levels[].bid_size` | unspecified | 本端点的 bid_size 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].depth_levels[].ask_price` | unspecified | 本端点的 ask_price 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].depth_levels[].ask_size` | unspecified | 本端点的 ask_size 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].notes` | array | 本端点的 notes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.symbol` | unspecified | 完整证券或合约标识。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.coverage` | string | 请求范围覆盖、完整性和缺口。 |
| `data.summary.l2_status` | string | 深度行情权限及交付状态。 |
| `data.summary.quote_time` | unspecified | 行情观察时间。 |
| `data.summary.bid_total_size` | unspecified | 买方盘口委托量合计。 |
| `data.summary.ask_total_size` | unspecified | 卖方盘口委托量合计。 |
| `data.summary.bid_ask_imbalance` | unspecified | 买卖委托量不平衡指标，公式依深度合同。 |
| `data.summary.spread` | unspecified | 最优卖价与买价差。 |
| `data.summary.liquidity_score` | unspecified | 本端点的 liquidity_score 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.pressure_score` | unspecified | 本端点的 pressure_score 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.absorption_score` | unspecified | 本端点的 absorption_score 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.raw_rows` | object | 本端点的 raw_rows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.raw_rows.l2_depth` | unspecified | 本端点的 l2_depth 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `data.rows[].bid1` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ask1` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bidSize1` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].askSize1` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bid2` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ask2` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bidSize2` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].askSize2` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bid3` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ask3` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bidSize3` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].askSize3` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bid4` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ask4` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bidSize4` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].askSize4` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bid5` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ask5` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bidSize5` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].askSize5` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bid6` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ask6` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bidSize6` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].askSize6` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bid7` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ask7` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bidSize7` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].askSize7` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bid8` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ask8` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bidSize8` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].askSize8` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bid9` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ask9` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bidSize9` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].askSize9` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bid10` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ask10` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bidSize10` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].askSize10` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.warnings` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bid1` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ask1` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bidSize1` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.askSize1` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bid2` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ask2` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bidSize2` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.askSize2` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bid3` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ask3` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bidSize3` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.askSize3` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bid4` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ask4` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bidSize4` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.askSize4` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bid5` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ask5` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bidSize5` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.askSize5` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bid6` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ask6` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bidSize6` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.askSize6` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bid7` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ask7` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bidSize7` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.askSize7` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bid8` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ask8` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bidSize8` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.askSize8` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bid9` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ask9` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bidSize9` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.askSize9` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bid10` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ask10` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bidSize10` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.askSize10` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.quota_preflight` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.quota_preflight.policy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.quota_preflight.upper_bound_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.quota_preflight.reserved_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.quota_preflight.settled_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.quota_preflight.released_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## market_microstructure_margin · 融资融券

可查询：True；字段数：89。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].trade_date` | unspecified | 交易日期。 |
| `data.rows[].code` | string | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data.rows[].name` | unspecified | 条目名称。 |
| `data.rows[].market` | unspecified | 本端点的 market 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].close` | unspecified | 该观察周期收盘价。 |
| `data.rows[].change_pct` | unspecified | 价格相对前值变动；百分数或小数尺度以字段定义为准。 |
| `data.rows[].margin_balance` | unspecified | 融资余额。 |
| `data.rows[].short_balance` | unspecified | 融券余额。 |
| `data.rows[].margin_short_balance` | unspecified | 本端点的 margin_short_balance 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].margin_buy_amount` | unspecified | 融资买入额。 |
| `data.rows[].margin_repay_amount` | unspecified | 本端点的 margin_repay_amount 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].margin_net_buy_amount` | unspecified | 本端点的 margin_net_buy_amount 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].margin_net_buy_3d` | unspecified | 本端点的 margin_net_buy_3d 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].margin_net_buy_5d` | unspecified | 本端点的 margin_net_buy_5d 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].margin_net_buy_10d` | unspecified | 本端点的 margin_net_buy_10d 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].short_sell_volume` | unspecified | 融券卖出数量。 |
| `data.rows[].short_repay_volume` | unspecified | 本端点的 short_repay_volume 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].short_net_volume` | unspecified | 本端点的 short_net_volume 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].margin_balance_ratio` | unspecified | 本端点的 margin_balance_ratio 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].fin_balance_growth_pct` | unspecified | 本端点的 fin_balance_growth_pct 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.actual_stock_count` | integer | 本端点的 actual_stock_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.coverage_status` | string | 当前请求范围覆盖状态。 |
| `data.summary.covered_exchanges` | array | 本端点的 covered_exchanges 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.derivation_basis` | string | 本端点的 derivation_basis 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.expected_stock_count` | integer | 本端点的 expected_stock_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.external_data_request_made` | boolean | 本端点的 external_data_request_made 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.is_complete` | boolean | 本端点的 is_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.matched_stock_count` | integer | 本端点的 matched_stock_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.missing_exchanges` | array | 本端点的 missing_exchanges 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.mode` | string | 本端点的 mode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.not_in_margin_universe` | unspecified | 本端点的 not_in_margin_universe 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.sort_by` | string | 本端点的 sort_by 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.sort_order` | string | 本端点的 sort_order 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.source_universe_count` | integer | 本端点的 source_universe_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.source_updated_at` | unspecified | 本端点的 source_updated_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.symbol` | unspecified | 完整证券或合约标识。 |
| `data.summary.trade_date` | string | 交易日期。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `data.warnings` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.close` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.market` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.change_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.short_balance` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.margin_balance` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.short_net_volume` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.margin_buy_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.margin_net_buy_3d` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.margin_net_buy_5d` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.short_sell_volume` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.margin_net_buy_10d` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.short_repay_volume` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.margin_repay_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.margin_balance_ratio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.margin_short_balance` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.margin_net_buy_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.fin_balance_growth_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.requested_trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.latest_available_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.latest_asset_cached_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.event_type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.data_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.is_complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.external_data_request_made` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.data_charge_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.recommended_action` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## market_microstructure_moneyflow_continuity · 资金流连续性

可查询：True；字段数：70。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].date` | unspecified | 观察日期，具体频率依合同。 |
| `data.rows[].code` | string | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data.rows[].name` | unspecified | 条目名称。 |
| `data.rows[].main_net_inflow` | unspecified | 本端点的 main_net_inflow 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].small_net_inflow` | unspecified | 本端点的 small_net_inflow 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].medium_net_inflow` | unspecified | 本端点的 medium_net_inflow 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].large_net_inflow` | unspecified | 本端点的 large_net_inflow 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].super_large_net_inflow` | unspecified | 本端点的 super_large_net_inflow 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].main_net_inflow_pct` | unspecified | 本端点的 main_net_inflow_pct 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].small_net_inflow_pct` | unspecified | 本端点的 small_net_inflow_pct 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].medium_net_inflow_pct` | unspecified | 本端点的 medium_net_inflow_pct 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].large_net_inflow_pct` | unspecified | 本端点的 large_net_inflow_pct 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].super_large_net_inflow_pct` | unspecified | 本端点的 super_large_net_inflow_pct 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].close` | unspecified | 该观察周期收盘价。 |
| `data.rows[].change_pct` | unspecified | 价格相对前值变动；百分数或小数尺度以字段定义为准。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.all_returned_dates_complete` | boolean | 本端点的 all_returned_dates_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.analysis_basis` | string | 本端点的 analysis_basis 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.asset_updated_at` | unspecified | 本端点的 asset_updated_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.available_days` | integer | 本端点的 available_days 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.continuity_score` | unspecified | 本端点的 continuity_score 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.coverage` | string | 请求范围覆盖、完整性和缺口。 |
| `data.summary.coverage_status` | string | 当前请求范围覆盖状态。 |
| `data.summary.current_streak_days` | integer | 本端点的 current_streak_days 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.data_status` | string | 本端点的 data_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.divergence_hint` | string | 本端点的 divergence_hint 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.end_date` | unspecified | 本端点的 end_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.external_data_request_made` | boolean | 本端点的 external_data_request_made 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.is_complete` | boolean | 本端点的 is_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.main_net_inflow_10d` | number | 本端点的 main_net_inflow_10d 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.main_net_inflow_3d` | number | 本端点的 main_net_inflow_3d 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.main_net_inflow_5d` | number | 本端点的 main_net_inflow_5d 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.minimum_market_coverage_ratio` | unspecified | 本端点的 minimum_market_coverage_ratio 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.name` | unspecified | 条目名称。 |
| `data.summary.net_inflow_pct_formula` | string | 本端点的 net_inflow_pct_formula 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.net_inflow_pct_unit` | string | 本端点的 net_inflow_pct_unit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.requested_days` | unspecified | 本端点的 requested_days 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.small_net_inflow_5d` | number | 本端点的 small_net_inflow_5d 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.start_date` | unspecified | 本端点的 start_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.streak_direction` | string | 本端点的 streak_direction 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.symbol` | string | 完整证券或合约标识。 |
| `data.raw_rows` | array | 本端点的 raw_rows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.raw_rows[].date` | unspecified | 观察日期，具体频率依合同。 |
| `data.raw_rows[].code` | string | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data.raw_rows[].name` | unspecified | 条目名称。 |
| `data.raw_rows[].main_net_inflow` | unspecified | 本端点的 main_net_inflow 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.raw_rows[].small_net_inflow` | unspecified | 本端点的 small_net_inflow 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.raw_rows[].medium_net_inflow` | unspecified | 本端点的 medium_net_inflow 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.raw_rows[].large_net_inflow` | unspecified | 本端点的 large_net_inflow 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.raw_rows[].super_large_net_inflow` | unspecified | 本端点的 super_large_net_inflow 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.raw_rows[].main_net_inflow_pct` | unspecified | 本端点的 main_net_inflow_pct 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.raw_rows[].small_net_inflow_pct` | unspecified | 本端点的 small_net_inflow_pct 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.raw_rows[].medium_net_inflow_pct` | unspecified | 本端点的 medium_net_inflow_pct 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.raw_rows[].large_net_inflow_pct` | unspecified | 本端点的 large_net_inflow_pct 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.raw_rows[].super_large_net_inflow_pct` | unspecified | 本端点的 super_large_net_inflow_pct 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.raw_rows[].close` | unspecified | 该观察周期收盘价。 |
| `data.raw_rows[].change_pct` | unspecified | 价格相对前值变动；百分数或小数尺度以字段定义为准。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `data.warnings` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## crypto_market_history · 加密资产历史

可查询：True；字段数：41。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].symbol` | unspecified | 完整证券或合约标识。 |
| `data.rows[].vs_currency` | unspecified | 本端点的 vs_currency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.end_date` | string | 本端点的 end_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.granularity` | string | 本端点的 granularity 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.id` | unspecified | 本端点的 id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.summary.retrieved_at` | unspecified | 本端点的 retrieved_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.source_usage_unit` | string | 本端点的 source_usage_unit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.start_date` | string | 本端点的 start_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.vs_currency` | unspecified | 本端点的 vs_currency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.rows[].date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].time` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].open` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].high` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].low` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].close` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].price` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].market_cap` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].volume` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].snapshot_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].aggregation_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.aggregation_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.expected_calendar_days` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.returned_calendar_days` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.missing_dates` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.completeness_ratio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.volume_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## crypto_market_price · 加密资产现价

可查询：True；字段数：24。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].change_24h_pct` | unspecified | 本端点的 change_24h_pct 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].id` | unspecified | 本端点的 id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].last_updated_at` | string | 本端点的 last_updated_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].market_cap` | unspecified | 本端点的 market_cap 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].price` | unspecified | 本端点的 price 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].volume_24h` | unspecified | 本端点的 volume_24h 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].vs_currency` | string | 本端点的 vs_currency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.ids` | array | 本端点的 ids 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.quote_basis` | string | 本端点的 quote_basis 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.vs_currencies` | array | 本端点的 vs_currencies 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## global_equity_data · 港美股综合数据

可查询：True；字段数：68。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.market` | string | 本端点的 market 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.datasets` | unspecified | 本端点的 datasets 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows` | unspecified | 逐条观察记录。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.market` | string | 本端点的 market 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.requested_datasets` | array | 本端点的 requested_datasets 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.succeeded_datasets` | array | 本端点的 succeeded_datasets 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.partial_datasets` | array | 本端点的 partial_datasets 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.failed_datasets` | array | 本端点的 failed_datasets 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.section_count` | unspecified | 本端点的 section_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.summary.partial` | boolean | 本端点的 partial 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `field_metadata` | object | 字段单位、定义与可用状态。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.datasets[].dataset` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].section` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].rows` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].rows[].code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].rows[].name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].rows[].company_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].rows[].trade_currency` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].rows[].requested_observation_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].rows[].observation_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].rows[].market_cap` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].rows[].market_cap_currency` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].rows[].pe_ttm` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].rows[].pe_forecast` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].rows[].pe_forecast_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].rows[].pb_mrq` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].rows[].total_shares` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].sections[].row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].quality` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].quality.production_ready` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].quality.checks` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].quality.failed_checks` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].quality.currency_metadata_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].quality.profile_point_in_time` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].quality.market_cap_currency_verified` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].quality.observation_date_policy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.datasets[].quality.missing_optional_fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].company_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].trade_currency` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].requested_observation_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].observation_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].market_cap` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].market_cap_currency` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].pe_ttm` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].pe_forecast` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].pe_forecast_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].pb_mrq` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].total_shares` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## global_index_data · 全球指数数据

可查询：True；字段数：31。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].symbol` | unspecified | 完整证券或合约标识。 |
| `data.rows[].name` | unspecified | 条目名称。 |
| `data.rows[].trade_date` | string | 交易日期。 |
| `data.rows[].close` | unspecified | 该观察周期收盘价。 |
| `data.rows[].change_pct` | unspecified | 价格相对前值变动；百分数或小数尺度以字段定义为准。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.coverage_manifest` | array | 本端点的 coverage_manifest 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.date_range` | object | 本端点的 date_range 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.date_range.start` | unspecified | 本端点的 start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.date_range.end` | unspecified | 本端点的 end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.fallback_mode` | string | 本端点的 fallback_mode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.fallback_used` | boolean | 本端点的 fallback_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.symbol_count` | integer | 本端点的 symbol_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_after` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## global_macro_series · 宏观序列

可查询：True；字段数：44。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.series` | array | 本端点的 series 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].series_id` | unspecified | 本端点的 series_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].row_count` | integer | 当前返回记录数。 |
| `data.series[].transform` | string | 本端点的 transform 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].unit` | unspecified | 当前字段或序列单位。 |
| `data.series[].latest_observation_date` | unspecified | 本端点的 latest_observation_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].window_completeness_evaluated` | boolean | 本端点的 window_completeness_evaluated 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].expected_observation_count` | unspecified | 本端点的 expected_observation_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].returned_observation_count` | unspecified | 本端点的 returned_observation_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].completeness_ratio` | unspecified | 本端点的 completeness_ratio 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].missing_observation_months` | unspecified | 本端点的 missing_observation_months 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.series[].partial` | boolean | 本端点的 partial 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].status` | string | 所属数据、任务或交付对象的状态。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.series_ids` | unspecified | 本端点的 series_ids 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.requested_series` | integer | 本端点的 requested_series 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.succeeded_series` | integer | 本端点的 succeeded_series 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.failed_series` | integer | 本端点的 failed_series 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.transform` | string | 本端点的 transform 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.transforms` | unspecified | 本端点的 transforms 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.summary.partial` | boolean | 本端点的 partial 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.failures` | array | 本端点的 failures 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.failures[].series_id` | unspecified | 本端点的 series_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.failures[].error_code` | unspecified | 稳定错误分类。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.rows[].date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].value` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].value_raw` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].series_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.transforms.CPIAUCSL` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## global_market_bars · 历史 K 线

可查询：True；字段数：32。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.adjusted` | unspecified | 本端点的 adjusted 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.coverage_status` | string | 当前请求范围覆盖状态。 |
| `data.summary.end_date` | string | 本端点的 end_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.multiplier` | integer | 本端点的 multiplier 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.source_route` | string | 本端点的 source_route 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.start_date` | string | 本端点的 start_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.symbol` | string | 完整证券或合约标识。 |
| `data.summary.timespan` | unspecified | 本端点的 timespan 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.rows[].date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].datetime` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].symbol` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].open` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].high` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].low` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].close` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].volume` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].transactions` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].vwap` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## global_market_quote · 当前行情

可查询：True；字段数：78。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.row` | object | 单条观察记录。 |
| `data.row.asset_enrichment` | string | 本端点的 asset_enrichment 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.change` | unspecified | 本端点的 change 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.change_percent` | unspecified | 本端点的 change_percent 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.coverage_status` | string | 当前请求范围覆盖状态。 |
| `data.row.field_missing_reason` | unspecified | 本端点的 field_missing_reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.high` | unspecified | 该观察周期最高价。 |
| `data.row.latest_trading_day` | unspecified | 本端点的 latest_trading_day 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.low` | unspecified | 该观察周期最低价。 |
| `data.row.missing_fields` | array | 本次缺失字段。 |
| `data.row.open` | unspecified | 该观察周期开盘价。 |
| `data.row.previous_close` | unspecified | 本端点的 previous_close 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.price` | unspecified | 本端点的 price 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.production_ready` | unspecified | 是否达到当前合同的正式交付条件。 |
| `data.row.symbol` | string | 完整证券或合约标识。 |
| `data.row.volume` | unspecified | 该合同定义的成交数量；股、手、张或份由字段单位给出。 |
| `data.row.vwap` | unspecified | 本端点的 vwap 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].asset_enrichment` | string | 本端点的 asset_enrichment 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].change` | unspecified | 本端点的 change 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].change_percent` | unspecified | 本端点的 change_percent 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].coverage_status` | string | 当前请求范围覆盖状态。 |
| `data.rows[].field_missing_reason` | unspecified | 本端点的 field_missing_reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].high` | unspecified | 该观察周期最高价。 |
| `data.rows[].latest_trading_day` | unspecified | 本端点的 latest_trading_day 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].low` | unspecified | 该观察周期最低价。 |
| `data.rows[].missing_fields` | array | 本次缺失字段。 |
| `data.rows[].open` | unspecified | 该观察周期开盘价。 |
| `data.rows[].previous_close` | unspecified | 本端点的 previous_close 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].price` | unspecified | 本端点的 price 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].production_ready` | unspecified | 是否达到当前合同的正式交付条件。 |
| `data.rows[].symbol` | string | 完整证券或合约标识。 |
| `data.rows[].volume` | unspecified | 该合同定义的成交数量；股、手、张或份由字段单位给出。 |
| `data.rows[].vwap` | unspecified | 本端点的 vwap 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.asset_type` | string | 本端点的 asset_type 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.index_code` | unspecified | 对应指数代码。 |
| `data.summary.missing_fields` | array | 本次缺失字段。 |
| `data.summary.observation_date` | unspecified | 本次观察日期；不是公布时间。 |
| `data.summary.partial` | boolean | 本端点的 partial 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.summary.quote_basis` | string | 本端点的 quote_basis 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.requested_observation_date` | string | 本端点的 requested_observation_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.symbol` | string | 完整证券或合约标识。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.row.code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.name` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.observation_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.close` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.market_cap_usd` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.pe_ttm` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.pe_last_year` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.pb_mrq` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.currency` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.quote_type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].name` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].observation_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].close` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].market_cap_usd` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].pe_ttm` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].pe_last_year` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].pb_mrq` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].currency` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].quote_type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## global_stock_fundamentals · 证券财务

可查询：True；字段数：74。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.row` | object | 单条观察记录。 |
| `data.row.code` | unspecified | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data.row.symbol` | unspecified | 完整证券或合约标识。 |
| `data.row.name` | unspecified | 条目名称。 |
| `data.row.sector` | unspecified | 本端点的 sector 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.industry` | unspecified | 本端点的 industry 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.currency` | string | 本端点的 currency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.latest` | unspecified | 本端点的 latest 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.prev_close` | unspecified | 本端点的 prev_close 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.change` | unspecified | 本端点的 change 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.change_pct` | unspecified | 价格相对前值变动；百分数或小数尺度以字段定义为准。 |
| `data.row.quote_date` | unspecified | 本端点的 quote_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.volume` | unspecified | 该合同定义的成交数量；股、手、张或份由字段单位给出。 |
| `data.row.amount` | unspecified | 该合同定义的成交金额；币种和倍数由字段单位给出。 |
| `data.row.shares_outstanding` | unspecified | 本端点的 shares_outstanding 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.shares_outstanding_date` | unspecified | 本端点的 shares_outstanding_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.adr_ratio` | unspecified | 本端点的 adr_ratio 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.market_cap_shares_used` | unspecified | 本端点的 market_cap_shares_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.market_cap_usd` | unspecified | 本端点的 market_cap_usd 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.pe_approx` | unspecified | 本端点的 pe_approx 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].code` | unspecified | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data.rows[].symbol` | unspecified | 完整证券或合约标识。 |
| `data.rows[].name` | unspecified | 条目名称。 |
| `data.rows[].sector` | unspecified | 本端点的 sector 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].industry` | unspecified | 本端点的 industry 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].currency` | string | 本端点的 currency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].latest` | unspecified | 本端点的 latest 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].prev_close` | unspecified | 本端点的 prev_close 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].change` | unspecified | 本端点的 change 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].change_pct` | unspecified | 价格相对前值变动；百分数或小数尺度以字段定义为准。 |
| `data.rows[].quote_date` | unspecified | 本端点的 quote_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].volume` | unspecified | 该合同定义的成交数量；股、手、张或份由字段单位给出。 |
| `data.rows[].amount` | unspecified | 该合同定义的成交金额；币种和倍数由字段单位给出。 |
| `data.rows[].shares_outstanding` | unspecified | 本端点的 shares_outstanding 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].shares_outstanding_date` | unspecified | 本端点的 shares_outstanding_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].adr_ratio` | unspecified | 本端点的 adr_ratio 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].market_cap_shares_used` | unspecified | 本端点的 market_cap_shares_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].market_cap_usd` | unspecified | 本端点的 market_cap_usd 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].pe_approx` | unspecified | 本端点的 pe_approx 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.market` | string | 本端点的 market 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.fiscal_year` | unspecified | 本端点的 fiscal_year 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.row.revenue` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.revenue_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.revenue_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.net_income` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.net_income_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.shareholders_equity` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.shareholders_equity_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.total_assets` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.total_assets_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.roe_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].revenue` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].revenue_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].revenue_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].net_income` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].net_income_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].shareholders_equity` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].shareholders_equity_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].total_assets` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].total_assets_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].roe_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## global_stock_profile · 证券基本资料

可查询：True；字段数：114。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.row` | object | 单条观察记录。 |
| `data.row.code` | unspecified | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data.row.symbol` | unspecified | 完整证券或合约标识。 |
| `data.row.name` | unspecified | 条目名称。 |
| `data.row.cik` | unspecified | 本端点的 cik 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.tickers` | unspecified | 本端点的 tickers 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.exchanges` | unspecified | 本端点的 exchanges 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.sector` | unspecified | 本端点的 sector 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.industry` | unspecified | 本端点的 industry 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.sic` | unspecified | 本端点的 sic 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.sic_description` | unspecified | 本端点的 sic_description 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.fiscal_year_end` | unspecified | 本端点的 fiscal_year_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.state_of_incorporation` | unspecified | 本端点的 state_of_incorporation 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.phone` | unspecified | 本端点的 phone 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.business_address` | unspecified | 本端点的 business_address 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.mailing_address` | unspecified | 本端点的 mailing_address 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.latest` | unspecified | 本端点的 latest 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.prev_close` | unspecified | 本端点的 prev_close 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.change_pct` | unspecified | 价格相对前值变动；百分数或小数尺度以字段定义为准。 |
| `data.row.quote_date` | unspecified | 本端点的 quote_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.shares_outstanding` | unspecified | 本端点的 shares_outstanding 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.shares_outstanding_date` | unspecified | 本端点的 shares_outstanding_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.adr_ratio` | unspecified | 本端点的 adr_ratio 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.market_cap_shares_used` | unspecified | 本端点的 market_cap_shares_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.market_cap_usd` | unspecified | 本端点的 market_cap_usd 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.latest_revenue` | unspecified | 本端点的 latest_revenue 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.latest_revenue_year` | unspecified | 本端点的 latest_revenue_year 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.latest_net_income` | unspecified | 本端点的 latest_net_income 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.latest_net_income_year` | unspecified | 本端点的 latest_net_income_year 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.roe_pct` | unspecified | 本端点的 roe_pct 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].code` | unspecified | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data.rows[].symbol` | unspecified | 完整证券或合约标识。 |
| `data.rows[].name` | unspecified | 条目名称。 |
| `data.rows[].cik` | unspecified | 本端点的 cik 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].tickers` | unspecified | 本端点的 tickers 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].exchanges` | unspecified | 本端点的 exchanges 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].sector` | unspecified | 本端点的 sector 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].industry` | unspecified | 本端点的 industry 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].sic` | unspecified | 本端点的 sic 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].sic_description` | unspecified | 本端点的 sic_description 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].fiscal_year_end` | unspecified | 本端点的 fiscal_year_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].state_of_incorporation` | unspecified | 本端点的 state_of_incorporation 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].phone` | unspecified | 本端点的 phone 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].business_address` | unspecified | 本端点的 business_address 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].mailing_address` | unspecified | 本端点的 mailing_address 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].latest` | unspecified | 本端点的 latest 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].prev_close` | unspecified | 本端点的 prev_close 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].change_pct` | unspecified | 价格相对前值变动；百分数或小数尺度以字段定义为准。 |
| `data.rows[].quote_date` | unspecified | 本端点的 quote_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].shares_outstanding` | unspecified | 本端点的 shares_outstanding 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].shares_outstanding_date` | unspecified | 本端点的 shares_outstanding_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].adr_ratio` | unspecified | 本端点的 adr_ratio 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].market_cap_shares_used` | unspecified | 本端点的 market_cap_shares_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].market_cap_usd` | unspecified | 本端点的 market_cap_usd 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].latest_revenue` | unspecified | 本端点的 latest_revenue 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].latest_revenue_year` | unspecified | 本端点的 latest_revenue_year 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].latest_net_income` | unspecified | 本端点的 latest_net_income 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].latest_net_income_year` | unspecified | 本端点的 latest_net_income_year 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].roe_pct` | unspecified | 本端点的 roe_pct 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.market` | string | 本端点的 market 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.profile_basis` | string | 本端点的 profile_basis 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.row.business_address.street1` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.business_address.street2` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.business_address.city` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.business_address.stateOrCountry` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.business_address.zipCode` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.business_address.stateOrCountryDescription` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.business_address.isForeignLocation` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.business_address.foreignStateTerritory` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.business_address.country` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.business_address.countryCode` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.mailing_address.street1` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.mailing_address.street2` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.mailing_address.city` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.mailing_address.stateOrCountry` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.mailing_address.zipCode` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.mailing_address.stateOrCountryDescription` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.mailing_address.isForeignLocation` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.mailing_address.foreignStateTerritory` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.mailing_address.country` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.mailing_address.countryCode` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].business_address.street1` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].business_address.street2` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].business_address.city` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].business_address.stateOrCountry` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].business_address.zipCode` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].business_address.stateOrCountryDescription` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].business_address.isForeignLocation` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].business_address.foreignStateTerritory` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].business_address.country` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].business_address.countryCode` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].mailing_address.street1` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].mailing_address.street2` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].mailing_address.city` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].mailing_address.stateOrCountry` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].mailing_address.zipCode` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].mailing_address.stateOrCountryDescription` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].mailing_address.isForeignLocation` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].mailing_address.foreignStateTerritory` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].mailing_address.country` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].mailing_address.countryCode` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## global_stock_screen · 证券筛选

可查询：True；字段数：45。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.market` | string | 本端点的 market 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.observation_date` | string | 本次观察日期；不是公布时间。 |
| `data.summary.universe` | string | 本端点的 universe 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.universe_size` | integer | 本端点的 universe_size 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.returned` | integer | 本端点的 returned 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.min_market_cap_usd` | unspecified | 本端点的 min_market_cap_usd 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.summary.partial` | boolean | 本端点的 partial 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.rows[].symbol` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].observation_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].close` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].market_cap_usd` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].pe_ttm` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].pe_last_year` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].pb_mrq` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].rank` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.compiled_filters` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.compiled_filters.trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.compiled_filters.sector_scope` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.compiled_filters.market_cap_min_usd` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.compiled_filters.pe_ttm_min` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.compiled_filters.pe_ttm_max` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.compiled_filters.price_min` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.compiled_filters.price_max` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.compiled_filters.candidate_limit` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.requested_limit` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.candidate_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.filtered_out_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.filtered_out_reasons` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.complete_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## global_stock_snapshot · 证券快照

可查询：True；字段数：54。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.row` | object | 单条观察记录。 |
| `data.row.code` | unspecified | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data.row.symbol` | unspecified | 完整证券或合约标识。 |
| `data.row.name` | unspecified | 条目名称。 |
| `data.row.sector` | unspecified | 本端点的 sector 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.industry` | unspecified | 本端点的 industry 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.currency` | string | 本端点的 currency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.latest` | unspecified | 本端点的 latest 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.prev_close` | unspecified | 本端点的 prev_close 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.change` | unspecified | 本端点的 change 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.change_pct` | unspecified | 价格相对前值变动；百分数或小数尺度以字段定义为准。 |
| `data.row.quote_date` | unspecified | 本端点的 quote_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.volume` | unspecified | 该合同定义的成交数量；股、手、张或份由字段单位给出。 |
| `data.row.amount` | unspecified | 该合同定义的成交金额；币种和倍数由字段单位给出。 |
| `data.row.shares_outstanding` | unspecified | 本端点的 shares_outstanding 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.shares_outstanding_date` | unspecified | 本端点的 shares_outstanding_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.adr_ratio` | unspecified | 本端点的 adr_ratio 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.market_cap_shares_used` | unspecified | 本端点的 market_cap_shares_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.market_cap_usd` | unspecified | 本端点的 market_cap_usd 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.pe_approx` | unspecified | 本端点的 pe_approx 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].code` | unspecified | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data.rows[].symbol` | unspecified | 完整证券或合约标识。 |
| `data.rows[].name` | unspecified | 条目名称。 |
| `data.rows[].sector` | unspecified | 本端点的 sector 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].industry` | unspecified | 本端点的 industry 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].currency` | string | 本端点的 currency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].latest` | unspecified | 本端点的 latest 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].prev_close` | unspecified | 本端点的 prev_close 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].change` | unspecified | 本端点的 change 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].change_pct` | unspecified | 价格相对前值变动；百分数或小数尺度以字段定义为准。 |
| `data.rows[].quote_date` | unspecified | 本端点的 quote_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].volume` | unspecified | 该合同定义的成交数量；股、手、张或份由字段单位给出。 |
| `data.rows[].amount` | unspecified | 该合同定义的成交金额；币种和倍数由字段单位给出。 |
| `data.rows[].shares_outstanding` | unspecified | 本端点的 shares_outstanding 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].shares_outstanding_date` | unspecified | 本端点的 shares_outstanding_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].adr_ratio` | unspecified | 本端点的 adr_ratio 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].market_cap_shares_used` | unspecified | 本端点的 market_cap_shares_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].market_cap_usd` | unspecified | 本端点的 market_cap_usd 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].pe_approx` | unspecified | 本端点的 pe_approx 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.market` | string | 本端点的 market 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.quote_basis` | string | 本端点的 quote_basis 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## global_stock_valuation_sample · 估值样本

可查询：True；字段数：72。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.error_code` | string | 稳定错误分类。 |
| `data.message` | string | 说明文字。 |
| `data.production_gate` | object | 本端点的 production_gate 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.valuation` | object | 本端点的 valuation 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.valuation.production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.production_gate.valuation.observed` | integer | 本端点的 observed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.valuation.required` | integer | 本端点的 required 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.valuation.metric` | string | 本端点的 metric 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.market_sentiment` | object | 本端点的 market_sentiment 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.market_sentiment.production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.production_gate.market_sentiment.policy_version` | string | 本端点的 policy_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.market_sentiment.required_inputs` | array | 本端点的 required_inputs 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.market_sentiment.score_formula` | string | 本端点的 score_formula 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.market_sentiment.labels` | object | 本端点的 labels 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.market_sentiment.labels.positive` | string | 本端点的 positive 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.market_sentiment.labels.neutral` | string | 本端点的 neutral 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.market_sentiment.labels.negative` | string | 本端点的 negative 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.market_sentiment.observation_date` | string | 本次观察日期；不是公布时间。 |
| `data.production_gate.market_sentiment.breadth` | object | 本端点的 breadth 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.market_sentiment.score` | unspecified | 本端点的 score 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.market_sentiment.label` | unspecified | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.market_sentiment.blocked_reason` | unspecified | 本端点的 blocked_reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.industry_scoring` | object | 本端点的 industry_scoring 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.industry_scoring.production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.production_gate.industry_scoring.policy_version` | string | 本端点的 policy_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.industry_scoring.taxonomy` | string | 本端点的 taxonomy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.industry_scoring.industry_coverage` | unspecified | 本端点的 industry_coverage 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.industry_scoring.required_coverage` | number | 本端点的 required_coverage 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.industry_scoring.eligible_peer_coverage` | unspecified | 本端点的 eligible_peer_coverage 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.industry_scoring.required_eligible_peer_coverage` | number | 本端点的 required_eligible_peer_coverage 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.industry_scoring.minimum_positive_pe_peers` | integer | 本端点的 minimum_positive_pe_peers 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.industry_scoring.peer_counts` | array | 本端点的 peer_counts 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.industry_scoring.peer_counts[].industry_code` | string | 行业目录代码。 |
| `data.production_gate.industry_scoring.peer_counts[].industry_name` | unspecified | 行业名称。 |
| `data.production_gate.industry_scoring.peer_counts[].positive_pe_peers` | integer | 本端点的 positive_pe_peers 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.industry_scoring.method` | string | 本端点的 method 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.industry_scoring.blocked_reason` | unspecified | 本端点的 blocked_reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_gate.full_report_production_ready` | boolean | 本端点的 full_report_production_ready 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].observation_date` | string | 本次观察日期；不是公布时间。 |
| `data.rows[].code` | unspecified | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data.rows[].name` | unspecified | 条目名称。 |
| `data.rows[].pe_ttm` | unspecified | 本端点的 pe_ttm 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].pe_lyr` | unspecified | 本端点的 pe_lyr 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].close` | unspecified | 该观察周期收盘价。 |
| `data.rows[].industry_code` | unspecified | 行业目录代码。 |
| `data.rows[].industry_name` | unspecified | 行业名称。 |
| `data.rows[].industry_taxonomy` | unspecified | 本端点的 industry_taxonomy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].industry_level` | unspecified | 本端点的 industry_level 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].industry_as_of_date` | unspecified | 本端点的 industry_as_of_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].is_positive_pe` | boolean | 本端点的 is_positive_pe 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].is_pit` | boolean | 本端点的 is_pit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.observation_date` | string | 本次观察日期；不是公布时间。 |
| `data.summary.universe` | string | 本端点的 universe 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.positive_pe_observation_count` | integer | 本端点的 positive_pe_observation_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.required_positive_pe_observations` | integer | 本端点的 required_positive_pe_observations 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.returned_rows` | integer | 本端点的 returned_rows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.is_pit` | boolean | 本端点的 is_pit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `error_code` | string | 稳定错误分类。 |
| `message` | string | 说明文字。 |
| `data.production_gate.market_sentiment.blocked_reason.NYSE` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.production_gate.market_sentiment.blocked_reason.NYSE.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.production_gate.market_sentiment.blocked_reason.NYSE.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.production_gate.market_sentiment.blocked_reason.NASDAQ` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.production_gate.market_sentiment.blocked_reason.NASDAQ.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.production_gate.market_sentiment.blocked_reason.NASDAQ.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## pit_catalog · 分类与覆盖目录

可查询：True；字段数：80。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `auditableDelivery` | object | 本端点的 auditableDelivery 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `auditableDelivery.catalog` | string | 本端点的 catalog 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `auditableDelivery.exports` | string | 本端点的 exports 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `auditableDelivery.documentation` | string | 本端点的 documentation 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `auditableDelivery.decisionEligibility` | string | 本端点的 decisionEligibility 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `datasets` | array | 本端点的 datasets 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].announcedRows` | integer | 本端点的 announcedRows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].coverageEnd` | unspecified | 本端点的 coverageEnd 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].coverageStart` | unspecified | 本端点的 coverageStart 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].coverageStatus` | string | 本端点的 coverageStatus 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].datasetKey` | string | 本端点的 datasetKey 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].datasetVersion` | unspecified | 数据集版本。 |
| `datasets[].decisionEligibility` | string | 本端点的 decisionEligibility 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].decisionEligible` | boolean | 本端点的 decisionEligible 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].decisionEligibleRows` | integer | 本端点的 decisionEligibleRows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].factNames` | unspecified | 本端点的 factNames 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].factRows` | integer | 本端点的 factRows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].factRowsApproximate` | boolean | 本端点的 factRowsApproximate 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].factRowsCountMethod` | string | 本端点的 factRowsCountMethod 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].formalFields` | unspecified | 本端点的 formalFields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].missingProof` | array | 本端点的 missingProof 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].provenanceRows` | integer | 本端点的 provenanceRows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].publishedRows` | integer | 本端点的 publishedRows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].revisionRelationRows` | integer | 本端点的 revisionRelationRows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].securities` | integer | 本端点的 securities 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].sourceDocumentRows` | integer | 本端点的 sourceDocumentRows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].state` | string | 本端点的 state 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets[].supports` | array | 本端点的 supports 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `generatedAt` | string | 本端点的 generatedAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `policies` | object | 本端点的 policies 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `policies.noFill` | boolean | 本端点的 noFill 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `policies.noAdjacentDateSubstitution` | boolean | 本端点的 noAdjacentDateSubstitution 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `policies.noCurrentValueFallback` | boolean | 本端点的 noCurrentValueFallback 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `policies.unknownIsNotCompleteNoEvent` | boolean | 本端点的 unknownIsNotCompleteNoEvent 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `policies.candidateIsNotDecisionEligible` | boolean | 本端点的 candidateIsNotDecisionEligible 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `registeredVersions` | array | 本端点的 registeredVersions 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `schemaVersion` | string | 数据结构版本。 |
| `registeredVersions[].dataset_key` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].dataset_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].asset_domain` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].market` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].frequency` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].coverage_start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].coverage_end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].state` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].accepted_at` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.factNames` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.pitComplete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.additiveOnly` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.reportPeriod` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.coveragePolicy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.fieldSemantics` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.fieldSemantics.revenue_yoy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.fieldSemantics.gross_margin` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.fieldSemantics.net_profit_yoy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.contractVersion` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.formalFactCount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.coverageComplete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.availabilityBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.publishScopeSha256` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.availabilityPrecision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.coverageExpectedCount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.revisionChainComplete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.automaticRevisionSelection` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.historicalFFDDeliveryClaimed` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.firstPublicationProvenPerFact` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].contract.originalPublicationInstantVerified` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].expected_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].valid_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].verified_no_event_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].inapplicable_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].missing_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].unknown_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].coverage_ratio` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].manifest_state` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `registeredVersions[].generated_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## pit_company_events · 公司事件

可查询：True；字段数：104。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].eventId` | unspecified | 本端点的 eventId 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].stockCode` | unspecified | 本端点的 stockCode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].companyName` | unspecified | 本端点的 companyName 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].eventType` | unspecified | 本端点的 eventType 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].eventDate` | unspecified | 本端点的 eventDate 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].title` | unspecified | 本端点的 title 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].announcementId` | unspecified | 本端点的 announcementId 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].sourceUrl` | unspecified | 本端点的 sourceUrl 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].source` | unspecified | 公开来源类别或发布机构，含义依子模式。 |
| `items[].details` | object | 本端点的 details 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].relationStatus` | string | 本端点的 relationStatus 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].supersedesEventId` | unspecified | 本端点的 supersedesEventId 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].ffdAvailableAt` | unspecified | 本端点的 ffdAvailableAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].datasetKey` | unspecified | 本端点的 datasetKey 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].datasetVersion` | unspecified | 数据集版本。 |
| `items[].schemaVersion` | string | 数据结构版本。 |
| `items[].publishedAt` | unspecified | 本端点的 publishedAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].availableAt` | unspecified | 本端点的 availableAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].timePrecision` | unspecified | 本端点的 timePrecision 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revisionNo` | unspecified | 本端点的 revisionNo 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].objectSha256` | unspecified | 本端点的 objectSha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].sourceDocumentSha256` | unspecified | 本端点的 sourceDocumentSha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].coverageStatus` | unspecified | 本端点的 coverageStatus 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].completeNoEvent` | unspecified | 本端点的 completeNoEvent 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].decisionEligible` | unspecified | 本端点的 decisionEligible 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal` | object | 本端点的 temporal 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporalContractVersion` | string | 本端点的 temporalContractVersion 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `coverage.returnedEvents` | integer | 本端点的 returnedEvents 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.decisionEligibleEvents` | unspecified | 本端点的 decisionEligibleEvents 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.completeNoEvent` | boolean | 本端点的 completeNoEvent 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.coverageStatus` | string | 本端点的 coverageStatus 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.note` | string | 本端点的 note 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `items[].details.market` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].details.matched_keyword` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].details.announcement_type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.value` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.sourceValue` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.dateBasis` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.timezone` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.sourceTimezone` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.conversionRule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.value` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.sourceValue` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.dateBasis` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.timezone` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.sourceTimezone` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.conversionRule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.value` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.sourceValue` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.dateBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.timezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.sourceTimezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.conversionRule` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt.value` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt.sourceValue` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt.dateBasis` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt.timezone` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt.sourceTimezone` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt.conversionRule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.ffdAvailableAt.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## pit_corporate_actions · 公司行动

可查询：True；字段数：126。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `coverage.requestedCodes` | integer | 本端点的 requestedCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.returnedCodes` | integer | 本端点的 returnedCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.missingCodes` | array | 本端点的 missingCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.returnedFacts` | integer | 本端点的 returnedFacts 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.totalMatchingFacts` | integer | 本端点的 totalMatchingFacts 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.truncated` | boolean | 本端点的 truncated 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.requestedFactNames` | unspecified | 本端点的 requestedFactNames 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.observedFactNamesByCode` | unspecified | 本端点的 observedFactNamesByCode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.missingFactNamesByCode` | unspecified | 本端点的 missingFactNamesByCode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.observedPairsComplete` | unspecified | 本端点的 observedPairsComplete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.complete` | boolean | 该字段所属范围的完整性；不与分页结束混同。 |
| `coverage.decisionEligible` | boolean | 本端点的 decisionEligible 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.completeNoEvent` | unspecified | 本端点的 completeNoEvent 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.coverageStatus` | string | 本端点的 coverageStatus 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.missingProof` | array | 本端点的 missingProof 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].stockCode` | unspecified | 本端点的 stockCode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].reportPeriod` | unspecified | 本端点的 reportPeriod 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].eventDate` | unspecified | 本端点的 eventDate 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].factName` | unspecified | 本端点的 factName 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].value` | unspecified | 本端点的 value 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].unit` | unspecified | 当前字段或序列单位。 |
| `items[].revisionId` | unspecified | 本端点的 revisionId 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].supersedesRevisionId` | unspecified | 本端点的 supersedesRevisionId 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revisionRelationStatus` | string | 本端点的 revisionRelationStatus 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].candidateIngestedAt` | unspecified | 本端点的 candidateIngestedAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].candidateSourceManifestSha256` | unspecified | 本端点的 candidateSourceManifestSha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].datasetKey` | unspecified | 本端点的 datasetKey 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].datasetVersion` | unspecified | 数据集版本。 |
| `items[].schemaVersion` | string | 数据结构版本。 |
| `items[].publishedAt` | unspecified | 本端点的 publishedAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].availableAt` | unspecified | 本端点的 availableAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].timePrecision` | unspecified | 本端点的 timePrecision 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revisionNo` | unspecified | 本端点的 revisionNo 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].objectSha256` | unspecified | 本端点的 objectSha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].sourceDocumentSha256` | unspecified | 本端点的 sourceDocumentSha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].coverageStatus` | unspecified | 本端点的 coverageStatus 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].completeNoEvent` | unspecified | 本端点的 completeNoEvent 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].decisionEligible` | unspecified | 本端点的 decisionEligible 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal` | object | 本端点的 temporal 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporalContractVersion` | string | 本端点的 temporalContractVersion 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `items[].temporal.publishedAt` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.value` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.sourceValue` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.dateBasis` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.timezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.sourceTimezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.conversionRule` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.value` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.sourceValue` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.dateBasis` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.timezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.sourceTimezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.conversionRule` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod.value` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod.sourceValue` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod.dateBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod.timezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod.sourceTimezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod.conversionRule` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.reportPeriod.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.value` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.sourceValue` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.dateBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.timezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.sourceTimezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.conversionRule` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.eventDate.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt.value` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt.sourceValue` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt.dateBasis` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt.timezone` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt.sourceTimezone` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt.conversionRule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.candidateIngestedAt.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.observedFactNamesByCode.600519.SH` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## pit_financials · 历史时点财务

可查询：True；字段数：116。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `billing` | object | 当前计量合同及计费结果。 |
| `billing.billedCoverageRecords` | integer | 本端点的 billedCoverageRecords 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.chargedPoints` | integer | 本次客户计费点数。 |
| `billing.deliveryMode` | string | 本端点的 deliveryMode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.pool` | string | 本端点的 pool 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.requestedRecords` | unspecified | 本端点的 requestedRecords 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.returnedRecords` | integer | 本端点的 returnedRecords 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.unit` | string | 当前字段或序列单位。 |
| `billing.upstreamActualPoints` | integer | 本端点的 upstreamActualPoints 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `coverage.expectedPairs` | unspecified | 本端点的 expectedPairs 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.returnedPairs` | integer | 本端点的 returnedPairs 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.completePairs` | unspecified | 本端点的 completePairs 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.missing` | array | 本端点的 missing 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.missing[].stockCode` | unspecified | 本端点的 stockCode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.missing[].reportPeriod` | string | 本端点的 reportPeriod 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.missing[].reason` | string | 本端点的 reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.missing[].fields` | array | 本端点的 fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.missing[].fieldReasons` | object | 本端点的 fieldReasons 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.missing[].coverageEvidence` | object | 本端点的 coverageEvidence 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.coverageRatio` | integer | 本端点的 coverageRatio 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `coverage.asOf` | unspecified | 本端点的 asOf 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.recordedBefore` | unspecified | 本端点的 recordedBefore 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.deliveryMode` | string | 本端点的 deliveryMode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.validationGeneration` | unspecified | 本端点的 validationGeneration 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.breakdown` | array | 本端点的 breakdown 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.breakdown[].year` | string | 本端点的 year 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.breakdown[].quarter` | string | 本端点的 quarter 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.breakdown[].field` | unspecified | 本端点的 field 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.breakdown[].validationGeneration` | unspecified | 本端点的 validationGeneration 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.breakdown[].status` | string | 所属数据、任务或交付对象的状态。 |
| `coverage.breakdown[].count` | unspecified | 当前子模式定义的数量；单位随子模式合同。 |
| `coverage.fieldSemantics` | unspecified | 本端点的 fieldSemantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `fieldSemantics` | unspecified | 本端点的 fieldSemantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].stockCode` | unspecified | 本端点的 stockCode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].reportPeriod` | string | 本端点的 reportPeriod 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].values` | object | 本端点的 values 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].fieldMetadata` | object | 本端点的 fieldMetadata 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].missingFields` | array | 本端点的 missingFields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].missingFieldReasons` | object | 本端点的 missingFieldReasons 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].coverageEvidence` | object | 本端点的 coverageEvidence 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].datasetVersions` | unspecified | 本端点的 datasetVersions 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].sourceDocumentSha256s` | unspecified | 本端点的 sourceDocumentSha256s 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].ffdIngestedAt` | unspecified | 本端点的 ffdIngestedAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].datasetKey` | unspecified | 本端点的 datasetKey 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].datasetVersion` | unspecified | 数据集版本。 |
| `items[].schemaVersion` | string | 数据结构版本。 |
| `items[].publishedAt` | unspecified | 本端点的 publishedAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].availableAt` | unspecified | 本端点的 availableAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].timePrecision` | unspecified | 本端点的 timePrecision 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revisionNo` | unspecified | 本端点的 revisionNo 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].objectSha256` | unspecified | 本端点的 objectSha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].sourceDocumentSha256` | unspecified | 本端点的 sourceDocumentSha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].coverageStatus` | unspecified | 本端点的 coverageStatus 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].completeNoEvent` | unspecified | 本端点的 completeNoEvent 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].decisionEligible` | unspecified | 本端点的 decisionEligible 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal` | object | 本端点的 temporal 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporalContractVersion` | string | 本端点的 temporalContractVersion 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].publishedDate` | string | 本端点的 publishedDate 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].availabilityBasis` | string | 本端点的 availabilityBasis 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].availabilityPrecision` | string | 本端点的 availabilityPrecision 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].historicalFFDDeliveryClaimed` | unspecified | 本端点的 historicalFFDDeliveryClaimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt` | object | 本端点的 publishedAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.authority` | string | 本端点的 authority 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.conversionRule` | unspecified | 本端点的 conversionRule 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.dateBasis` | unspecified | 本端点的 dateBasis 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.evidenceRef` | unspecified | 本端点的 evidenceRef 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.evidenceStatus` | string | 本端点的 evidenceStatus 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.legacySourceValue` | string | 本端点的 legacySourceValue 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.precision` | string | 本端点的 precision 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.role` | unspecified | 本端点的 role 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.sourceField` | unspecified | 本端点的 sourceField 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.sourceTimezone` | unspecified | 本端点的 sourceTimezone 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.sourceValue` | string | 本端点的 sourceValue 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.syntheticTimeSuppressed` | boolean | 本端点的 syntheticTimeSuppressed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.timezone` | unspecified | 本端点的 timezone 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.timezoneBasis` | string | 本端点的 timezoneBasis 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.type` | string | 本端点的 type 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.usableAsInstant` | boolean | 本端点的 usableAsInstant 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.publishedAt.value` | unspecified | 本端点的 value 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt` | object | 本端点的 availableAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.authority` | string | 本端点的 authority 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.boundaryInstant` | unspecified | 本端点的 boundaryInstant 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.boundaryOperator` | string | 本端点的 boundaryOperator 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.conversionRule` | unspecified | 本端点的 conversionRule 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.dateBasis` | unspecified | 本端点的 dateBasis 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.evidenceRef` | unspecified | 本端点的 evidenceRef 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.evidenceStatus` | string | 本端点的 evidenceStatus 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.observedPublicationInstant` | boolean | 本端点的 observedPublicationInstant 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.precision` | string | 本端点的 precision 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.role` | unspecified | 本端点的 role 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.sourceField` | unspecified | 本端点的 sourceField 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.sourceTimezone` | unspecified | 本端点的 sourceTimezone 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.sourceValue` | string | 本端点的 sourceValue 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.timezone` | unspecified | 本端点的 timezone 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.timezoneBasis` | string | 本端点的 timezoneBasis 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.type` | string | 本端点的 type 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.usableAsInstant` | boolean | 本端点的 usableAsInstant 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal.availableAt.value` | unspecified | 本端点的 value 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `validationGeneration` | unspecified | 本端点的 validationGeneration 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.missing[].fieldReasons.gross_margin` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.missing[].coverageEvidence.gross_margin` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.missing[].coverageEvidence.gross_margin.status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.missing[].coverageEvidence.gross_margin.reasonCode` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.missing[].coverageEvidence.gross_margin.details` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.missing[].coverageEvidence.gross_margin.details.publish_scope_sha256` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.missing[].coverageEvidence.gross_margin.details.whitelist_scope_sha256` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.missing[].coverageEvidence.gross_margin.details.automatic_revision_selection` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.missing[].coverageEvidence.gross_margin.datasetVersion` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.fieldSemantics.gross_margin` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `fieldSemantics.gross_margin` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## pit_industry_memberships · 行业归属历史

可查询：True；字段数：111。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `coverage.requestedCodes` | integer | 本端点的 requestedCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.returnedCodes` | integer | 本端点的 returnedCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.missingCodes` | array | 本端点的 missingCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `coverage.decisionEligible` | boolean | 本端点的 decisionEligible 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.reason` | string | 本端点的 reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].stockCode` | unspecified | 本端点的 stockCode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].stockName` | unspecified | 本端点的 stockName 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].taxonomySystem` | unspecified | 本端点的 taxonomySystem 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].taxonomyVersion` | unspecified | 本端点的 taxonomyVersion 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].effectiveFrom` | unspecified | 本端点的 effectiveFrom 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].effectiveTo` | unspecified | 本端点的 effectiveTo 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].classification` | object | 本端点的 classification 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].classification.l1` | object | 本端点的 l1 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].classification.l1.code` | unspecified | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `items[].classification.l1.indexCode` | unspecified | 本端点的 indexCode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].classification.l1.name` | unspecified | 条目名称。 |
| `items[].classification.l2` | object | 本端点的 l2 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].classification.l2.code` | unspecified | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `items[].classification.l2.indexCode` | unspecified | 本端点的 indexCode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].classification.l2.name` | unspecified | 条目名称。 |
| `items[].classification.l3` | object | 本端点的 l3 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].classification.l3.code` | unspecified | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `items[].classification.l3.indexCode` | unspecified | 本端点的 indexCode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].classification.l3.name` | unspecified | 条目名称。 |
| `items[].source` | unspecified | 公开来源类别或发布机构，含义依子模式。 |
| `items[].ffdFirstObservedAt` | unspecified | 本端点的 ffdFirstObservedAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].ffdLastObservedAt` | unspecified | 本端点的 ffdLastObservedAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].datasetKey` | unspecified | 本端点的 datasetKey 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].datasetVersion` | unspecified | 数据集版本。 |
| `items[].schemaVersion` | string | 数据结构版本。 |
| `items[].publishedAt` | unspecified | 本端点的 publishedAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].availableAt` | unspecified | 本端点的 availableAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].timePrecision` | unspecified | 本端点的 timePrecision 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revisionNo` | unspecified | 本端点的 revisionNo 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].objectSha256` | unspecified | 本端点的 objectSha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].sourceDocumentSha256` | unspecified | 本端点的 sourceDocumentSha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].coverageStatus` | unspecified | 本端点的 coverageStatus 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].completeNoEvent` | unspecified | 本端点的 completeNoEvent 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].decisionEligible` | unspecified | 本端点的 decisionEligible 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal` | object | 本端点的 temporal 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporalContractVersion` | string | 本端点的 temporalContractVersion 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `items[].temporal.publishedAt` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.value` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.sourceValue` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.dateBasis` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.timezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.sourceTimezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.conversionRule` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.publishedAt.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.value` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.sourceValue` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.dateBasis` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.timezone` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.sourceTimezone` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.conversionRule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.availableAt.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom.value` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom.sourceValue` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom.dateBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom.timezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom.sourceTimezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom.conversionRule` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveFrom.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo.value` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo.sourceValue` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo.dateBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo.timezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo.sourceTimezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo.conversionRule` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.effectiveTo.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## pit_security_name_status_history · 证券名称状态沿革

可查询：True；字段数：80。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `requestId` | string | 本端点的 requestId 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `dataset` | object | 数据集版本、定义和发布状态。 |
| `dataset.id` | string | 本端点的 id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `dataset.version` | unspecified | 分类体系或目录版本。 |
| `dataset.status` | string | 所属数据、任务或交付对象的状态。 |
| `dataset.productionReady` | boolean | 本端点的 productionReady 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `dataset.retrospectiveProductionReady` | boolean | 本端点的 retrospectiveProductionReady 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `dataset.decisionEligible` | boolean | 本端点的 decisionEligible 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `dataset.deliveryMode` | string | 本端点的 deliveryMode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `dataset.upstreamCalled` | boolean | 本端点的 upstreamCalled 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query` | object | 本端点的 query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query.codes` | array | 本端点的 codes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query.startDate` | string | 本端点的 startDate 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query.endDate` | string | 本端点的 endDate 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query.component` | unspecified | 本端点的 component 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query.coveragePolicy` | unspecified | 本端点的 coveragePolicy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `coverage.complete` | boolean | 该字段所属范围的完整性；不与分页结束混同。 |
| `coverage.requestedCodes` | integer | 本端点的 requestedCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.availableCodes` | integer | 本端点的 availableCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.statusCompleteCodes` | integer | 本端点的 statusCompleteCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.nameIntervalCompleteCodes` | integer | 本端点的 nameIntervalCompleteCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.missingCodes` | array | 本端点的 missingCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.verifiedCoverageStart` | unspecified | 本端点的 verifiedCoverageStart 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.completeThrough` | unspecified | 本端点的 completeThrough 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `contract` | object | 本端点的 contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `contract.statusEventSemantics` | string | 本端点的 statusEventSemantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `contract.intervalSemantics` | string | 本端点的 intervalSemantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `contract.formerNamesSemantics` | string | 本端点的 formerNamesSemantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `contract.historicalShortNameRule` | string | 本端点的 historicalShortNameRule 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `contract.blankRule` | string | 本端点的 blankRule 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `contract.completeNoEventRule` | string | 本端点的 completeNoEventRule 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `contract.knowledgeTimeRule` | string | 本端点的 knowledgeTimeRule 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `contract.decisionEligible` | boolean | 本端点的 decisionEligible 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items` | array | 逐条记录或目录条目。 |
| `billing` | object | 当前计量合同及计费结果。 |
| `billing.pool` | string | 本端点的 pool 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.reservedPoints` | integer | 本端点的 reservedPoints 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.actualPoints` | integer | 本端点的 actualPoints 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.refundedPoints` | integer | 本端点的 refundedPoints 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.chargedPoints` | integer | 本次客户计费点数。 |
| `items[].stockCode` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].formerNames` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].nameIntervals` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].statusEvents` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].statusIntervals` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].statusComplete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].nameDatesComplete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].completeNoEvent` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].completeNoChange` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].retrospectiveComplete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].knowledgeTimeComplete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].decisionEligible` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].coverageStart` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].completeThrough` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].missingReason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].normalizationWarning` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].sourceObservationCount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].sourceRequestIds` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].sourceEvidenceSha256` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporalContractVersion` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough.value` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough.sourceValue` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough.dateBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough.timezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough.sourceTimezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough.conversionRule` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.completeThrough.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## pit_security_status · 证券状态

可查询：True；字段数：47。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `coverage.requestedCodes` | integer | 本端点的 requestedCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.returnedCodes` | integer | 本端点的 returnedCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.missingCodes` | array | 本端点的 missingCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `coverage.decisionEligible` | boolean | 本端点的 decisionEligible 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.reason` | string | 本端点的 reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].tradeDate` | string | 本端点的 tradeDate 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].stockCode` | unspecified | 本端点的 stockCode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].stockName` | unspecified | 本端点的 stockName 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].marketType` | unspecified | 本端点的 marketType 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].listDate` | unspecified | 本端点的 listDate 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].delistDate` | unspecified | 本端点的 delistDate 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].expectedActiveByMaster` | unspecified | 本端点的 expectedActiveByMaster 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].observedRiskWarning` | unspecified | 本端点的 observedRiskWarning 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].observedDelistingName` | unspecified | 本端点的 observedDelistingName 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].tradingStatus` | unspecified | 本端点的 tradingStatus 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].tradingStatusRaw` | unspecified | 本端点的 tradingStatusRaw 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].suspensionReason` | unspecified | 本端点的 suspensionReason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].sourceRequestIds` | array | 本端点的 sourceRequestIds 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].sourceEvidenceSha256` | object | 本端点的 sourceEvidenceSha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].boardRuleFamily` | unspecified | 本端点的 boardRuleFamily 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].isNewListingCandidate` | unspecified | 本端点的 isNewListingCandidate 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].upLimit` | unspecified | 本端点的 upLimit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].downLimit` | unspecified | 本端点的 downLimit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].hasExactLimitPair` | unspecified | 本端点的 hasExactLimitPair 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].sourceRequestId` | unspecified | 本端点的 sourceRequestId 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].sourceIngestedAt` | unspecified | 本端点的 sourceIngestedAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].knowledgeTimeStatus` | unspecified | 本端点的 knowledgeTimeStatus 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].datasetKey` | unspecified | 本端点的 datasetKey 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].datasetVersion` | unspecified | 数据集版本。 |
| `items[].schemaVersion` | string | 数据结构版本。 |
| `items[].publishedAt` | unspecified | 本端点的 publishedAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].availableAt` | unspecified | 本端点的 availableAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].timePrecision` | unspecified | 本端点的 timePrecision 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revisionNo` | unspecified | 本端点的 revisionNo 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].objectSha256` | unspecified | 本端点的 objectSha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].sourceDocumentSha256` | unspecified | 本端点的 sourceDocumentSha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].coverageStatus` | unspecified | 本端点的 coverageStatus 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].completeNoEvent` | unspecified | 本端点的 completeNoEvent 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].decisionEligible` | unspecified | 本端点的 decisionEligible 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporal` | object | 本端点的 temporal 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].temporalContractVersion` | string | 本端点的 temporalContractVersion 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |

## company_events · 公司事件

可查询：True；字段数：107。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].decision_eligibility_reason` | string | 本端点的 decision_eligibility_reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].decision_eligibility_scope` | string | 本端点的 decision_eligibility_scope 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].decision_eligible` | boolean | 本端点的 decision_eligible 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].official_source_status` | string | 本端点的 official_source_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revision` | object | 本端点的 revision 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revision.sequence` | unspecified | 本端点的 sequence 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revision.operation` | unspecified | 本端点的 operation 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revision.record_sha256` | unspecified | 本端点的 record_sha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revision.supersedes_record_sha256` | unspecified | 本端点的 supersedes_record_sha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revision.source_published_at` | unspecified | 本端点的 source_published_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revision.source_uri` | unspecified | 本端点的 source_uri 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revision.source_document_external_id` | unspecified | 本端点的 source_document_external_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revision.observed_at` | unspecified | 本端点的 observed_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revision.source_content_sha256` | unspecified | 本端点的 source_content_sha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].source_content_hash_status` | string | 本端点的 source_content_hash_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].source_content_sha256` | unspecified | 本端点的 source_content_sha256 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `page` | object | 当前结果分页状态。 |
| `page.has_more` | boolean | 当前筛选结果是否还有后续页；不证明数据资产覆盖完整。 |
| `page.next_cursor` | unspecified | 后续页的服务端游标；按原值传回。 |
| `page.limit` | unspecified | 当前页返回上限。 |
| `page.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `meta.stable_order` | string | 本端点的 stable_order 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.first_public_field` | string | 本端点的 first_public_field 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.published_after_semantics` | string | 本端点的 published_after_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.requested_published_after` | unspecified | 本端点的 requested_published_after 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.next_published_after` | string | 本端点的 next_published_after 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.watermark_advance_safe` | unspecified | 本端点的 watermark_advance_safe 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.coverage_status` | string | 当前请求范围覆盖状态。 |
| `meta.complete` | boolean | 该字段所属范围的完整性；不与分页结束混同。 |
| `meta.asset_watermark` | unspecified | 本端点的 asset_watermark 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.asset_latest_published_at` | unspecified | 本端点的 asset_latest_published_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.asset_row_count` | integer | 本端点的 asset_row_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.requested_window` | object | 本端点的 requested_window 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.requested_window.start` | unspecified | 本端点的 start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.requested_window.end` | string | 本端点的 end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.empty_reason` | unspecified | 本端点的 empty_reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.source_contract` | string | 本端点的 source_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.decision_eligibility_scope` | string | 本端点的 decision_eligibility_scope 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.complete_no_event` | unspecified | 本端点的 complete_no_event 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.revision_contract` | object | 本端点的 revision_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.revision_contract.record_revision_available` | boolean | 本端点的 record_revision_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.revision_contract.fields` | array | 本端点的 fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.revision_contract.source_content_sha256_available` | boolean | 本端点的 source_content_sha256_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.revision_contract.official_revision_relation_coverage` | string | 本端点的 official_revision_relation_coverage 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.revision_contract.no_event_proof_available` | boolean | 本端点的 no_event_proof_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.stock_filter_coverage` | object | 本端点的 stock_filter_coverage 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.stock_filter_coverage.requested_stock_count` | integer | 本端点的 requested_stock_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.stock_filter_coverage.stocks_with_matching_events` | array | 本端点的 stocks_with_matching_events 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.stock_filter_coverage.stocks_without_matching_events` | array | 本端点的 stocks_without_matching_events 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.stock_filter_coverage.per_stock_monitoring_coverage_proven` | boolean | 本端点的 per_stock_monitoring_coverage_proven 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.stock_filter_coverage.interpretation` | unspecified | 本端点的 interpretation 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].event_id` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].stock_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].company_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].event_type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].event_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].first_published_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].time_precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].title` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].announcement_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].source_url` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporalContractVersion` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date.value` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date.sourceValue` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date.dateBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date.timezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date.sourceTimezone` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date.conversionRule` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.event_date.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at.role` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at.value` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at.sourceValue` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at.dateBasis` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at.timezone` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at.sourceTimezone` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at.evidenceRef` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at.sourceField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at.conversionRule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].temporal.first_published_at.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].revision_seq` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].operation` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].record_sha256` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].supersedes_record_sha256` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].source_published_at` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].source_uri` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].source_document_external_id` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].observed_at` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## concept_catalog · 分类与覆盖目录

可查询：True；字段数：21。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `coverage.complete` | boolean | 该字段所属范围的完整性；不与分页结束混同。 |
| `coverage.status` | unspecified | 所属数据、任务或交付对象的状态。 |
| `coverage.empty_reason` | unspecified | 本端点的 empty_reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].aliases` | unspecified | 当前条目的可检索别名。 |
| `items[].concept_code` | unspecified | 概念目录代码。 |
| `items[].concept_id` | unspecified | 概念目录记录标识。 |
| `items[].concept_name` | unspecified | 概念名称。 |
| `items[].first_seen_date` | unspecified | FFD 首次观测日期，不等同官方首次公布日。 |
| `items[].index_code` | unspecified | 对应指数代码。 |
| `items[].last_seen_date` | unspecified | FFD 最近观测日期。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `meta.delivery_strategy` | string | 本端点的 delivery_strategy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.stable_order` | string | 本端点的 stable_order 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `page` | object | 当前结果分页状态。 |
| `page.has_more` | boolean | 当前筛选结果是否还有后续页；不证明数据资产覆盖完整。 |
| `page.next_cursor` | unspecified | 后续页的服务端游标；按原值传回。 |
| `page.limit` | unspecified | 当前页返回上限。 |

## concept_changes · 成分变更

可查询：True；字段数：21。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `coverage.complete` | boolean | 该字段所属范围的完整性；不与分页结束混同。 |
| `coverage.scope_complete` | boolean | 本端点的 scope_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.global_asset_complete` | boolean | 本端点的 global_asset_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].change_date` | unspecified | 调入或调出日期。 |
| `items[].change_type` | unspecified | 变更类型；本端点保留实际枚举，不合并不同目录的命名。 |
| `items[].concept_code` | unspecified | 概念目录代码。 |
| `items[].concept_name` | unspecified | 概念名称。 |
| `items[].membership_id` | unspecified | 成分区间记录标识。 |
| `items[].stock_code` | unspecified | 完整证券代码。 |
| `items[].stock_name` | unspecified | 证券名称。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `meta.job_key` | unspecified | 本端点的 job_key 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.stable_order` | string | 本端点的 stable_order 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `page` | object | 当前结果分页状态。 |
| `page.has_more` | boolean | 当前筛选结果是否还有后续页；不证明数据资产覆盖完整。 |
| `page.next_cursor` | unspecified | 后续页的服务端游标；按原值传回。 |
| `page.limit` | unspecified | 当前页返回上限。 |

## concept_coverage · 数据覆盖

可查询：True；字段数：21。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `complete` | boolean | 该字段所属范围的完整性；不与分页结束混同。 |
| `version` | string | 分类体系或目录版本。 |
| `supports_as_of` | boolean | 本端点的 supports_as_of 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `supports_changes` | boolean | 本端点的 supports_changes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `supports_demand_materialization` | boolean | 本端点的 supports_demand_materialization 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `delivery_strategy` | string | 本端点的 delivery_strategy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `sync` | object | 本端点的 sync 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `sync.status` | unspecified | 所属数据、任务或交付对象的状态。 |
| `sync.window_start` | string | 本端点的 window_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `sync.window_end` | string | 本端点的 window_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `sync.updated_at` | string | 此记录最近更新时间。 |
| `sync.full_universe` | boolean | 本端点的 full_universe 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.catalog_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.membership_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.current_membership_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.earliest` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.latest` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.completed_demand_jobs` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.demand_snapshot_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## concept_members · 分类成分

可查询：True；字段数：32。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `coverage.complete` | boolean | 该字段所属范围的完整性；不与分页结束混同。 |
| `coverage.complete_no_membership` | boolean | 本端点的 complete_no_membership 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.empty_reason` | unspecified | 本端点的 empty_reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.expected_security_count` | unspecified | 本端点的 expected_security_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.global_asset_complete` | boolean | 本端点的 global_asset_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.missing_codes` | array | 本端点的 missing_codes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.observed_security_count` | unspecified | 本端点的 observed_security_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.pit_universe_complete` | boolean | 本端点的 pit_universe_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.scope_complete` | boolean | 本端点的 scope_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].concept_code` | unspecified | 概念目录代码。 |
| `items[].concept_name` | unspecified | 概念名称。 |
| `items[].in_date` | unspecified | 成分区间开始日。 |
| `items[].is_current` | unspecified | 当前成分标志。 |
| `items[].membership_id` | unspecified | 成分区间记录标识。 |
| `items[].out_date` | unspecified | 成分区间结束日；空值表示尚未记录退出。 |
| `items[].stock_code` | unspecified | 完整证券代码。 |
| `items[].stock_name` | unspecified | 证券名称。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.as_of` | unspecified | 本端点的 as_of 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.asset_version` | unspecified | 本端点的 asset_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `meta.delivery_strategy` | string | 本端点的 delivery_strategy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.job_key` | unspecified | 本端点的 job_key 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.stable_order` | string | 本端点的 stable_order 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `page` | object | 当前结果分页状态。 |
| `page.has_more` | boolean | 当前筛选结果是否还有后续页；不证明数据资产覆盖完整。 |
| `page.next_cursor` | unspecified | 后续页的服务端游标；按原值传回。 |
| `page.limit` | unspecified | 当前页返回上限。 |
| `items[].active_as_of` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## historical_coverage · 数据覆盖

可查询：True；字段数：53。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `datasets` | object | 本端点的 datasets 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.industry` | object | 本端点的 industry 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.industry.schemes` | array | 本端点的 schemes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.industry.versions` | object | 本端点的 versions 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.industry.versions.SW` | array | 本端点的 SW 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.industry.versions.THS` | array | 本端点的 THS 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.industry.versions.FFD` | array | 本端点的 FFD 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.industry.by_scheme` | array | 本端点的 by_scheme 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.industry.supports_as_of` | boolean | 本端点的 supports_as_of 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.industry.supports_complete_csv` | boolean | 本端点的 supports_complete_csv 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.industry.ffd_sync` | object | 本端点的 ffd_sync 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.industry.ffd_sync.full_universe` | boolean | 本端点的 full_universe 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.industry.ffd_sync.status` | string | 所属数据、任务或交付对象的状态。 |
| `datasets.company_events` | object | 本端点的 company_events 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.company_events.types` | array | 本端点的 types 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.company_events.supports_first_published_at` | boolean | 本端点的 supports_first_published_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.company_events.supports_stable_cursor` | boolean | 本端点的 supports_stable_cursor 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.news` | object | 本端点的 news 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.news.supports_arbitrary_range` | boolean | 本端点的 supports_arbitrary_range 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.news.supports_stable_cursor` | boolean | 本端点的 supports_stable_cursor 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `datasets.news.time_precision_field` | string | 本端点的 time_precision_field 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.industry_catalog_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.industry_membership_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.industry_earliest_in` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.industry_latest` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.company_event_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.company_event_earliest_public` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.company_event_latest_public` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.by_scheme[].scheme` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.by_scheme[].version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.by_scheme[].catalog_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.by_scheme[].membership_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.by_scheme[].earliest_in` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.by_scheme[].latest` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.window_start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.window_end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.stats` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.stats.mode` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.stats.window_end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.stats.total_codes` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.stats.window_start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.stats.full_universe` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.stats.membership_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.stats.processed_codes` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.stats.total_memberships` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.stats.classification_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.stats.current_memberships` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.started_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.finished_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `datasets.industry.ffd_sync.updated_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## industry_catalog · 分类与覆盖目录

可查询：True；字段数：19。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].aliases` | unspecified | 当前条目的可检索别名。 |
| `items[].classification_id` | unspecified | 分类记录标识。 |
| `items[].index_code` | unspecified | 对应指数代码。 |
| `items[].industry_code` | unspecified | 行业目录代码。 |
| `items[].industry_name` | unspecified | 行业名称。 |
| `items[].is_public` | unspecified | 目录条目是否公开。 |
| `items[].level` | unspecified | 分类层级。 |
| `items[].parent_code` | unspecified | 上级分类代码。 |
| `items[].scheme` | unspecified | 分类体系。 |
| `items[].version` | unspecified | 分类体系或目录版本。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `meta.stable_order` | string | 本端点的 stable_order 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `page` | object | 当前结果分页状态。 |
| `page.has_more` | boolean | 当前筛选结果是否还有后续页；不证明数据资产覆盖完整。 |
| `page.next_cursor` | unspecified | 后续页的服务端游标；按原值传回。 |
| `page.limit` | unspecified | 当前页返回上限。 |

## industry_changes · 成分变更

可查询：True；字段数：25。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].change_date` | unspecified | 调入或调出日期。 |
| `items[].change_type` | unspecified | 变更类型；本端点保留实际枚举，不合并不同目录的命名。 |
| `items[].l1_code` | unspecified | 本端点的 l1_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l1_index_code` | unspecified | 本端点的 l1_index_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l1_name` | unspecified | 本端点的 l1_name 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l2_code` | unspecified | 本端点的 l2_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l2_index_code` | unspecified | 本端点的 l2_index_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l2_name` | unspecified | 本端点的 l2_name 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l3_code` | unspecified | 本端点的 l3_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l3_index_code` | unspecified | 本端点的 l3_index_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l3_name` | unspecified | 本端点的 l3_name 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].membership_id` | unspecified | 成分区间记录标识。 |
| `items[].scheme` | unspecified | 分类体系。 |
| `items[].stock_code` | unspecified | 完整证券代码。 |
| `items[].stock_name` | unspecified | 证券名称。 |
| `items[].version` | unspecified | 分类体系或目录版本。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `meta.stable_order` | string | 本端点的 stable_order 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `page` | object | 当前结果分页状态。 |
| `page.has_more` | boolean | 当前筛选结果是否还有后续页；不证明数据资产覆盖完整。 |
| `page.next_cursor` | unspecified | 后续页的服务端游标；按原值传回。 |
| `page.limit` | unspecified | 当前页返回上限。 |

## industry_members · 分类成分

可查询：True；字段数：27。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].in_date` | unspecified | 成分区间开始日。 |
| `items[].is_current` | unspecified | 当前成分标志。 |
| `items[].l1_code` | unspecified | 本端点的 l1_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l1_index_code` | unspecified | 本端点的 l1_index_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l1_name` | unspecified | 本端点的 l1_name 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l2_code` | unspecified | 本端点的 l2_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l2_index_code` | unspecified | 本端点的 l2_index_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l2_name` | unspecified | 本端点的 l2_name 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l3_code` | unspecified | 本端点的 l3_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l3_index_code` | unspecified | 本端点的 l3_index_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].l3_name` | unspecified | 本端点的 l3_name 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].membership_id` | unspecified | 成分区间记录标识。 |
| `items[].out_date` | unspecified | 成分区间结束日；空值表示尚未记录退出。 |
| `items[].scheme` | unspecified | 分类体系。 |
| `items[].stock_code` | unspecified | 完整证券代码。 |
| `items[].stock_name` | unspecified | 证券名称。 |
| `items[].version` | unspecified | 分类体系或目录版本。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `meta.as_of` | unspecified | 本端点的 as_of 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.stable_order` | string | 本端点的 stable_order 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `page` | object | 当前结果分页状态。 |
| `page.has_more` | boolean | 当前筛选结果是否还有后续页；不证明数据资产覆盖完整。 |
| `page.next_cursor` | unspecified | 后续页的服务端游标；按原值传回。 |
| `page.limit` | unspecified | 当前页返回上限。 |

## news_history · 历史新闻

可查询：True；字段数：34。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].news_id` | unspecified | 本端点的 news_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].headline` | unspecified | 本端点的 headline 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].summary` | unspecified | 本次数据范围与观察口径摘要。 |
| `items[].sector` | unspecified | 本端点的 sector 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].market_tags` | array | 本端点的 market_tags 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].sector_tags` | array | 本端点的 sector_tags 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].score` | unspecified | 本端点的 score 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].sentiment` | unspecified | 本端点的 sentiment 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].first_published_at` | unspecified | 首次公开时间，用于判断历史时点可知性。 |
| `items[].time_precision` | string | 本端点的 time_precision 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].source_label` | unspecified | 本端点的 source_label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].source_url` | unspecified | 本端点的 source_url 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `page` | object | 当前结果分页状态。 |
| `range` | object | 本端点的 range 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `total` | integer | 当前筛选口径的数量；不代表全市场覆盖。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `meta.stable_order` | string | 本端点的 stable_order 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.time_precision_field` | string | 本端点的 time_precision_field 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.access_budget` | object | 本端点的 access_budget 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.access_budget.plan_tier` | string | 本端点的 plan_tier 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.access_budget.page_limit` | unspecified | 本端点的 page_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.access_budget.minute_limit` | integer | 本端点的 minute_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.access_budget.daily_row_limit` | integer | 本端点的 daily_row_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.access_budget.daily_rows_before_call` | integer | 本端点的 daily_rows_before_call 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.access_budget.daily_rows_remaining` | unspecified | 本端点的 daily_rows_remaining 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `page.limit` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `page.has_more` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `page.next_cursor` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `page.sort` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `range.start_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `range.end_at_exclusive` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## template_bond_detail_codes · 债券明细报表：以 params 限定范围，不将 query/codes 作为过滤条件

可查询：True；字段数：52。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.template` | string | 本端点的 template 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_query` | string | 本端点的 template_query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_params` | object | 本端点的 template_params 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.jydm` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.slug` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.title` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.report_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.params` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.jydm` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.jydm_mc` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f002` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f003` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f004` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f005` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f006` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f007` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f008` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f010` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f011` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f013` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f017` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f018` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f019` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f021` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f022` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f023` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f024` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f025` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f026` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f027` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f028` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f029` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p04664_f030` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## template_bond_valuation · 债券估值

可查询：True；字段数：17。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.template` | string | 本端点的 template 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_query` | string | 本端点的 template_query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_params` | object | 本端点的 template_params 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## template_convertible_bond_issuance · 可转债发行报表：以 params 限定范围，不将 query/codes 作为过滤条件

可查询：True；字段数：67。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.template` | string | 本端点的 template 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_query` | string | 本端点的 template_query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_params` | object | 本端点的 template_params 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.jydm` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.p03155_f001` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.slug` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.title` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.report_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.params` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.jydm` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.jydm_mc` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f001` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f002` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f003` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f004` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f005` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f006` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f007` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f008` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f009` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f010` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f011` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f012` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f013` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f014` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f015` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f016` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f017` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f018` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f019` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f020` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f021` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f022` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f023` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f024` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f025` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f026` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f027` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f028` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f033` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f034` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f035` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f036` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f037` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f038` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f039` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f040` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_map.p03155_f041` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## template_etf_intraday_bars · ETF 分钟行情

可查询：True；字段数：88。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.template` | string | 本端点的 template 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_query` | string | 本端点的 template_query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_params` | object | 本端点的 template_params 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.code` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.time` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.close` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.volume` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range.start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range.end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.510300.SH` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.510300.SH.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.510300.SH.date_range` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.510300.SH.date_range.start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.510300.SH.date_range.end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.510300.SH.close_change` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.510300.SH.close_change.start` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.510300.SH.close_change.end` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.510300.SH.close_change.pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.close_change` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.close_change.start` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.close_change.end` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.close_change.pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.schema` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.alignment_verified` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.alignment_key` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.requested_code_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.returned_code_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.missing_code_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.missing_codes` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.physical_shard_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.missing_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.zero_fill_applied` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.suspension_inferred` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.time_coverage_complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.requested_start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.requested_end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.delivery_contract_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.etf` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.start_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.end_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.interval` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.limit_hint` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].confidence` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].route_bucket` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].next_step` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].source` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].suggested_function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].retry_payload` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].retry_payload.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].retry_payload.codes` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].retry_payload.indicators` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].retry_payload.start_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].retry_payload.end_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].retry_payload.params_str` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].retry_payload.options` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.route_suggestions[].retry_payload.market` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## template_etf_intraday_snapshot · ETF 快照

可查询：True；字段数：31。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.template` | string | 本端点的 template 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_query` | string | 本端点的 template_query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_params` | object | 本端点的 template_params 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.code` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.latest` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.time` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range.start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range.end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.510300.SH` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.510300.SH.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.510300.SH.date_range` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.510300.SH.date_range.start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.510300.SH.date_range.end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `warnings` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.etf` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## template_etf_money_flow · ETF 资金流

可查询：True；字段数：70。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.template` | string | 本端点的 template 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_query` | string | 本端点的 template_query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_params` | object | 本端点的 template_params 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.基金代码` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金简称` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260902]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260903]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260904]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260905]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260906]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260907]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260908]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260909]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260910]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260911]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260912]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260913]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260914]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260915]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260916]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260917]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260918]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260919]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260920]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260921]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260922]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260923]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260924]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260925]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260926]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260927]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260928]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260929]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额[20260930]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金份额变化[20260701-20260930]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@成交额[20260930]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@折溢价[20260930]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.ffd_verified_share_series` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.ffd_verified_share_series[].date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.ffd_verified_share_series[].total_fund_shares` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.ffd_verified_share_series[].share_change` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.ffd_verified_share_series[].share_change_derivation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.field_contract` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.net_fund_flow_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.verified_share_observations` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.etf` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.requested_fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.verified_fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.unproven_fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.net_fund_flow_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.limit` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `warnings` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## template_etf_premium_discount · ETF 折溢价

可查询：True；字段数：31。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.template` | string | 本端点的 template 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_query` | string | 本端点的 template_query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_params` | object | 本端点的 template_params 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.基金代码` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金简称` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@基金市场类型` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@折溢价[20260924]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@折溢价[20260930]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@单位净值[20260930]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@收盘价[20260930]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.基金@成交额[20260930]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.etf` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.limit` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## template_etf_share_redemption · ETF 份额申赎

可查询：True；字段数：84。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.row` | object | 单条观察记录。 |
| `data.row.net_share_change` | unspecified | 净份额变化；未可交付时保持空值。 |
| `data.row.redemption_shares` | unspecified | 赎回份额；不由持有人结构反推。 |
| `data.row.subscription_redemption_status` | string | 本端点的 subscription_redemption_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.subscription_shares` | unspecified | 申购份额；不由持有人结构反推。 |
| `data.row.total_fund_shares` | unspecified | 本端点的 total_fund_shares 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.total_fund_shares_derivation` | string | 本端点的 total_fund_shares_derivation 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].net_share_change` | unspecified | 净份额变化；未可交付时保持空值。 |
| `data.rows[].redemption_shares` | unspecified | 赎回份额；不由持有人结构反推。 |
| `data.rows[].subscription_redemption_status` | string | 本端点的 subscription_redemption_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].subscription_shares` | unspecified | 申购份额；不由持有人结构反推。 |
| `data.rows[].total_fund_shares` | unspecified | 本端点的 total_fund_shares 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].total_fund_shares_derivation` | string | 本端点的 total_fund_shares_derivation 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.fund_code` | unspecified | 本端点的 fund_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.production_ready_fields` | array | 本端点的 production_ready_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.pending_fields` | array | 本端点的 pending_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.field_metadata` | object | 字段单位、定义与可用状态。 |
| `data.field_metadata.holder_accounts` | object | 基金持有人账户数。 |
| `data.field_metadata.holder_accounts.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.holder_accounts.status` | string | 所属数据、任务或交付对象的状态。 |
| `data.field_metadata.institutional_shares` | object | 机构持有基金份额。 |
| `data.field_metadata.institutional_shares.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.institutional_shares.status` | string | 所属数据、任务或交付对象的状态。 |
| `data.field_metadata.institutional_ratio_pct` | object | 机构持有比例，字段定义为百分比口径。 |
| `data.field_metadata.institutional_ratio_pct.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.institutional_ratio_pct.status` | string | 所属数据、任务或交付对象的状态。 |
| `data.field_metadata.individual_shares` | object | 个人持有基金份额。 |
| `data.field_metadata.individual_shares.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.individual_shares.status` | string | 所属数据、任务或交付对象的状态。 |
| `data.field_metadata.individual_ratio_pct` | object | 个人持有比例，字段定义为百分比口径。 |
| `data.field_metadata.individual_ratio_pct.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.individual_ratio_pct.status` | string | 所属数据、任务或交付对象的状态。 |
| `data.field_metadata.total_fund_shares` | object | 本端点的 total_fund_shares 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.field_metadata.total_fund_shares.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.total_fund_shares.status` | string | 所属数据、任务或交付对象的状态。 |
| `data.field_metadata.total_fund_shares.formula` | string | 本端点的 formula 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.field_metadata.subscription_shares` | object | 申购份额；不由持有人结构反推。 |
| `data.field_metadata.subscription_shares.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.subscription_shares.status` | string | 所属数据、任务或交付对象的状态。 |
| `data.field_metadata.redemption_shares` | object | 赎回份额；不由持有人结构反推。 |
| `data.field_metadata.redemption_shares.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.redemption_shares.status` | string | 所属数据、任务或交付对象的状态。 |
| `data.field_metadata.net_share_change` | object | 净份额变化；未可交付时保持空值。 |
| `data.field_metadata.net_share_change.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.net_share_change.status` | string | 所属数据、任务或交付对象的状态。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `status` | string | 所属数据、任务或交付对象的状态。 |
| `data.row.fund_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.report_date` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.report_period_contract` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.report_period_semantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.holder_accounts` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.institutional_shares` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.institutional_ratio_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.individual_shares` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.individual_ratio_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ownership_ratio_total_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ratio_input_unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ratio_balance_valid` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].fund_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].report_date` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].report_period_contract` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].report_period_semantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].holder_accounts` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].institutional_shares` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].institutional_ratio_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].individual_shares` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].individual_ratio_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ownership_ratio_total_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ratio_input_unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ratio_balance_valid` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## template_index_constituents_valuation · 指数成分估值

可查询：True；字段数：25。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.template` | string | 本端点的 template 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_query` | string | 本端点的 template_query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_params` | object | 本端点的 template_params 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.股票代码` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.股票简称` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.所属指数类` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.市盈率(pe)[20260930]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.index` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## template_sector_concept_fund_flow_rank · 行业概念资金流排序

可查询：True；字段数：76。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.template` | string | 本端点的 template 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_query` | string | 本端点的 template_query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_params` | object | 本端点的 template_params 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.板块代码` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.板块名称` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.主力资金流向[20260924]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.涨跌幅:前复权[20260924]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.成分股数量` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.资金流有效样本数` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.涨跌幅有效样本数` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.资金流覆盖率` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.覆盖状态` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.主力净流入家数` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.主力净流出家数` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.主力净额为零家数` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.主力净流入家数占比[%]` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.上涨家数` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.下跌家数` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.涨停家数` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.领涨股` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.applied` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.board_type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.classification` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.input_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.output_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.billing_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.coverage_threshold` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.money_flow_definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.money_flow_definition_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.money_flow_source_family` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.money_flow_source_dataset` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.money_flow_value_origin` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.money_flow_unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.money_flow_scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.mixed_source` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.selected_fact_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_flow_aggregation.requested_trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.definition_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.source_family` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.source_dataset` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.value_origin` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.mixed_source` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.coverage_threshold` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.selected_fact_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.requested_trade_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.category` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.direction` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.keyword` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.limit` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.catalog_only` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.market` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.max_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.aggregation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.route_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## template_security_classification · 证券分类

可查询：True；字段数：26。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.template` | string | 本端点的 template 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_query` | string | 本端点的 template_query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_params` | object | 本端点的 template_params 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.股票代码` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.股票简称` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.所属行业` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.所属概念` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.codes` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.field_codes` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## template_single_security_fundamentals · 单证券基本面

可查询：True；字段数：86。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.row` | object | 单条观察记录。 |
| `data.row.code` | unspecified | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data.row.symbol` | unspecified | 完整证券或合约标识。 |
| `data.row.name` | unspecified | 条目名称。 |
| `data.row.sector` | unspecified | 本端点的 sector 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.industry` | unspecified | 本端点的 industry 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.currency` | string | 本端点的 currency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.latest` | unspecified | 本端点的 latest 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.prev_close` | unspecified | 本端点的 prev_close 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.change` | unspecified | 本端点的 change 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.change_pct` | unspecified | 价格相对前值变动；百分数或小数尺度以字段定义为准。 |
| `data.row.quote_date` | unspecified | 本端点的 quote_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.volume` | unspecified | 该合同定义的成交数量；股、手、张或份由字段单位给出。 |
| `data.row.amount` | unspecified | 该合同定义的成交金额；币种和倍数由字段单位给出。 |
| `data.row.shares_outstanding` | unspecified | 本端点的 shares_outstanding 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.shares_outstanding_date` | unspecified | 本端点的 shares_outstanding_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.adr_ratio` | unspecified | 本端点的 adr_ratio 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.market_cap_shares_used` | unspecified | 本端点的 market_cap_shares_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.market_cap_usd` | unspecified | 本端点的 market_cap_usd 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.row.pe_approx` | unspecified | 本端点的 pe_approx 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].code` | unspecified | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data.rows[].symbol` | unspecified | 完整证券或合约标识。 |
| `data.rows[].name` | unspecified | 条目名称。 |
| `data.rows[].sector` | unspecified | 本端点的 sector 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].industry` | unspecified | 本端点的 industry 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].currency` | string | 本端点的 currency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].latest` | unspecified | 本端点的 latest 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].prev_close` | unspecified | 本端点的 prev_close 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].change` | unspecified | 本端点的 change 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].change_pct` | unspecified | 价格相对前值变动；百分数或小数尺度以字段定义为准。 |
| `data.rows[].quote_date` | unspecified | 本端点的 quote_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].volume` | unspecified | 该合同定义的成交数量；股、手、张或份由字段单位给出。 |
| `data.rows[].amount` | unspecified | 该合同定义的成交金额；币种和倍数由字段单位给出。 |
| `data.rows[].shares_outstanding` | unspecified | 本端点的 shares_outstanding 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].shares_outstanding_date` | unspecified | 本端点的 shares_outstanding_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].adr_ratio` | unspecified | 本端点的 adr_ratio 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].market_cap_shares_used` | unspecified | 本端点的 market_cap_shares_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].market_cap_usd` | unspecified | 本端点的 market_cap_usd 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].pe_approx` | unspecified | 本端点的 pe_approx 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.market` | string | 本端点的 market 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.fiscal_year` | unspecified | 本端点的 fiscal_year 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.row.revenue` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.revenue_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.revenue_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.net_income` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.net_income_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.shareholders_equity` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.shareholders_equity_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.total_assets` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.total_assets_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.roe_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].revenue` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].revenue_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].revenue_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].net_income` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].net_income_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].shareholders_equity` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].shareholders_equity_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].total_assets` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].total_assets_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].roe_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_query` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.symbol` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.fiscal_year` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## bond_basic · 债券资料

可查询：True；字段数：48。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.row` | unspecified | 单条观察记录。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.bond_code` | unspecified | 本端点的 bond_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.profile_contract_complete` | boolean | 本端点的 profile_contract_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.supported_fields` | array | 本端点的 supported_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.missing_optional_fields` | array | 本端点的 missing_optional_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.row.bond_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bond_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.credit_rating` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.issue_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.issue_amount_unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.issue_amount_source_unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.coupon_rate_issue_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.coupon_rate_reference_pct` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.interest_start_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.issuer_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bond_name_en` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.bond_full_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.observation_date` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.profile_contract_complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bond_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bond_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].credit_rating` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].issue_amount` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].issue_amount_unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].issue_amount_source_unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].coupon_rate_issue_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].coupon_rate_reference_pct` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].interest_start_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].issuer_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bond_name_en` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].bond_full_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].observation_date` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].profile_contract_complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## bond_valuation_analytics · 债券估值分析

可查询：True；字段数：110。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.rows[].bond_code` | unspecified | 本端点的 bond_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].bond_name` | unspecified | 本端点的 bond_name 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.rows[].trade_date` | string | 交易日期。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.bond_code` | unspecified | 本端点的 bond_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.requested_date` | string | 本端点的 requested_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.requested_fields` | unspecified | 本端点的 requested_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.returned_fields` | array | 本端点的 returned_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.missing_fields` | array | 本次缺失字段。 |
| `data.summary.coverage_status` | string | 当前请求范围覆盖状态。 |
| `data.summary.complete` | boolean | 该字段所属范围的完整性；不与分页结束混同。 |
| `data.summary.request_id` | unspecified | 请求追踪标识。 |
| `data.summary.historical_value_substituted` | boolean | 本端点的 historical_value_substituted 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `field_metadata` | object | 字段单位、定义与可用状态。 |
| `authorization` | object | 本端点的 authorization 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `authorization.feature_code` | string | 本端点的 feature_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `authorization.status` | string | 所属数据、任务或交付对象的状态。 |
| `authorization.key_refresh_required` | boolean | 本端点的 key_refresh_required 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `provenance` | object | 本端点的 provenance 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `provenance.definition_id` | string | 稳定定义标识。 |
| `provenance.definition_version` | string | 本端点的 definition_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `provenance.source_family` | string | 本端点的 source_family 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `provenance.source_dataset` | string | 本端点的 source_dataset 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `provenance.value_origin` | string | 本端点的 value_origin 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `provenance.licensed_vendor_valuation` | boolean | 本端点的 licensed_vendor_valuation 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `provenance.third_party_licensed_value_substituted` | boolean | 本端点的 third_party_licensed_value_substituted 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `provenance.input_manifest_id` | unspecified | 本端点的 input_manifest_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `provenance.input_raw_asset_id` | unspecified | 本端点的 input_raw_asset_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `provenance.input_request_id` | unspecified | 本端点的 input_request_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `provenance.observed_at` | unspecified | 本端点的 observed_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `provenance.published_at` | unspecified | 本端点的 published_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `cache` | object | 本端点的 cache 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `cache.mode` | string | 本端点的 mode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `cache.cache_hit` | boolean | 本端点的 cache_hit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `cache.upstream_request_made` | boolean | 本端点的 upstream_request_made 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `cache.upstream_lease_id` | unspecified | 本端点的 upstream_lease_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing` | object | 当前计量合同及计费结果。 |
| `billing.gross_points` | integer | 本端点的 gross_points 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.refund_points` | integer | 本端点的 refund_points 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.net_points` | integer | 本端点的 net_points 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.repeated_read_charge` | boolean | 本端点的 repeated_read_charge 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `warnings` | array | 缺口或使用限制说明。 |
| `data.rows[].valuation_clean_price` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].valuation_dirty_price` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].yield_to_maturity` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].duration` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].convexity` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_clean_price` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_clean_price.label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_clean_price.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_clean_price.date_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_clean_price.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_clean_price.definition_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_clean_price.value_origin` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_clean_price.licensed_vendor_valuation` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_clean_price.availability` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_clean_price.missing_reason` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_dirty_price` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_dirty_price.label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_dirty_price.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_dirty_price.date_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_dirty_price.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_dirty_price.definition_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_dirty_price.value_origin` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_dirty_price.licensed_vendor_valuation` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_dirty_price.availability` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.valuation_dirty_price.missing_reason` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.yield_to_maturity` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.yield_to_maturity.label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.yield_to_maturity.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.yield_to_maturity.date_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.yield_to_maturity.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.yield_to_maturity.definition_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.yield_to_maturity.value_origin` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.yield_to_maturity.licensed_vendor_valuation` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.yield_to_maturity.availability` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.yield_to_maturity.missing_reason` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.duration` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.duration.label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.duration.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.duration.date_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.duration.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.duration.definition_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.duration.value_origin` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.duration.licensed_vendor_valuation` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.duration.availability` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.duration.missing_reason` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.convexity` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.convexity.label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.convexity.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.convexity.date_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.convexity.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.convexity.definition_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.convexity.value_origin` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.convexity.licensed_vendor_valuation` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.convexity.availability` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.convexity.missing_reason` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## fund_ownership · 基金持有人

可查询：True；字段数：62。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.row` | unspecified | 单条观察记录。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.fund_code` | unspecified | 本端点的 fund_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.report_date` | unspecified | 报告期末。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.field_metadata` | object | 字段单位、定义与可用状态。 |
| `data.field_metadata.holder_accounts` | object | 基金持有人账户数。 |
| `data.field_metadata.holder_accounts.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.institutional_shares` | object | 机构持有基金份额。 |
| `data.field_metadata.institutional_shares.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.institutional_ratio_pct` | object | 机构持有比例，字段定义为百分比口径。 |
| `data.field_metadata.institutional_ratio_pct.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.individual_shares` | object | 个人持有基金份额。 |
| `data.field_metadata.individual_shares.unit` | string | 当前字段或序列单位。 |
| `data.field_metadata.individual_ratio_pct` | object | 个人持有比例，字段定义为百分比口径。 |
| `data.field_metadata.individual_ratio_pct.unit` | string | 当前字段或序列单位。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_after` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.fund_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.report_date` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.report_period_contract` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.report_period_semantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.holder_accounts` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.institutional_shares` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.institutional_ratio_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.individual_shares` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.individual_ratio_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ownership_ratio_total_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ratio_input_unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.row.ratio_balance_valid` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].fund_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].report_date` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].report_period_contract` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].report_period_semantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].holder_accounts` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].institutional_shares` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].institutional_ratio_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].individual_shares` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].individual_ratio_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ownership_ratio_total_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ratio_input_unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].ratio_balance_valid` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## stock_shareholders · 股东资料

可查询：True；字段数：86。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.rows` | unspecified | 逐条观察记录。 |
| `data.summary` | unspecified | 本次数据范围与观察口径摘要。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_after` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].report_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].rank` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].holder_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].shares` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].holding_ratio_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].share_nature` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].holder_type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].announcement_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].report_type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.report_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.holder_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.top10_holding_ratio_pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.top10_shares` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.production_ready` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.units` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.units.shares` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.units.holding_ratio_pct` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.requested_scope_complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.full_history_complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.date_semantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.summary.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.report_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.title` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.variant_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.dictionary_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.requested_params` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.requested_fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_selection` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.SECUCODE` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.ENDDATE` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.RANK` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.HOLDERNAME` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.HOLDNUM` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.HOLDRATIO` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.SHARESTYPE` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.HOLDERNATURE` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.REPORTTYPE` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.NOTICEDATE` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.native_units_preserved` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.date_semantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.returned_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.completeness_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.client_side_truncated` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_query` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.template_params.report_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## international_commodity_spot · 国际商品现货

可查询：True；字段数：69。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.rows` | array | 逐条观察记录。 |
| `data.series` | array | 本端点的 series 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].series_id` | unspecified | 本端点的 series_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].commodity_code` | unspecified | 本端点的 commodity_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].commodity` | unspecified | 本端点的 commodity 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].row_count` | integer | 当前返回记录数。 |
| `data.series[].latest_observation_date` | unspecified | 本端点的 latest_observation_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].frequency` | unspecified | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].unit` | unspecified | 当前字段或序列单位。 |
| `data.series[].price_type` | unspecified | 本端点的 price_type 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].definition_id` | unspecified | 稳定定义标识。 |
| `data.series[].production_ready` | boolean | 是否达到当前合同的正式交付条件。 |
| `data.series[].cache_hit` | boolean | 本端点的 cache_hit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].source_window` | unspecified | 本端点的 source_window 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].source_observation_count` | unspecified | 本端点的 source_observation_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.series[].truncated` | boolean | 本端点的 truncated 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.requested_series` | integer | 本端点的 requested_series 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.succeeded_series` | integer | 本端点的 succeeded_series 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.failed_series` | integer | 本端点的 failed_series 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.row_count` | integer | 当前返回记录数。 |
| `data.summary.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.production_ready` | unspecified | 是否达到当前合同的正式交付条件。 |
| `data.summary.partial` | boolean | 本端点的 partial 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.coverage_complete` | unspecified | 本端点的 coverage_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.coverage_basis` | string | 本端点的 coverage_basis 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.missing_value_fill` | boolean | 本端点的 missing_value_fill 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.billing_rule` | string | 本端点的 billing_rule 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.failures` | array | 本端点的 failures 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.failures[].series_id` | unspecified | 本端点的 series_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.failures[].commodity_code` | unspecified | 本端点的 commodity_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.failures[].error_code` | unspecified | 稳定错误分类。 |
| `data.warnings` | array | 缺口或使用限制说明。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `data.rows[].series_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].commodity_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].commodity` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].price` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].currency` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].frequency` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].market` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].price_type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.rows[].definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.series[].source_window.series_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.series[].source_window.start_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.series[].source_window.end_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.series[].source_window.fetched_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.series[].source_window.observation_dates` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.series[].source_window.calendar_completeness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.response_time_ms` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.mcp_server_min_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `meta.trace_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.supported_series` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## commodity_spot · 商品现货

可查询：True；字段数：53。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `catalogs` | array | 本端点的 catalogs 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `catalogs[].commodity_code` | unspecified | 本端点的 commodity_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `catalogs[].name` | unspecified | 条目名称。 |
| `catalogs[].english_name` | unspecified | 本端点的 english_name 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `catalogs[].aliases` | unspecified | 当前条目的可检索别名。 |
| `catalogs[].group` | unspecified | 本端点的 group 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `catalogs[].priority` | unspecified | 本端点的 priority 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `catalogs[].default_region` | unspecified | 本端点的 default_region 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `catalogs[].default_spec` | unspecified | 本端点的 default_spec 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `catalogs[].unit` | unspecified | 当前字段或序列单位。 |
| `catalogs[].frequency` | unspecified | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `catalogs[].status` | unspecified | 所属数据、任务或交付对象的状态。 |
| `catalogs[].note` | unspecified | 本端点的 note 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `entitlement` | object | 当前 Key 的有效权益。 |
| `entitlement.plan` | string | 本端点的 plan 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entitlement.expires_at` | unspecified | 本端点的 expires_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `feed` | string | 本端点的 feed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].commodity_code` | unspecified | 本端点的 commodity_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].name` | unspecified | 条目名称。 |
| `items[].date` | unspecified | 观察日期，具体频率依合同。 |
| `items[].frequency` | unspecified | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].region` | unspecified | 本端点的 region 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].spec` | unspecified | 本端点的 spec 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].unit` | unspecified | 当前字段或序列单位。 |
| `items[].price` | unspecified | 本端点的 price 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].currency` | unspecified | 本端点的 currency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].change_value` | unspecified | 本端点的 change_value 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].change_pct` | unspecified | 价格相对前值变动；百分数或小数尺度以字段定义为准。 |
| `items[].percentile` | unspecified | 本端点的 percentile 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].quality_flag` | unspecified | 本端点的 quality_flag 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].data_scope` | string | 本端点的 data_scope 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.catalog_count` | integer | 本端点的 catalog_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `meta.data_status` | string | 本端点的 data_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.match_status` | unspecified | 本端点的 match_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.response_time_ms` | integer | 本端点的 response_time_ms 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats` | array | 本端点的 stats 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats[].commodity_code` | unspecified | 本端点的 commodity_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats[].region` | unspecified | 本端点的 region 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats[].spec` | unspecified | 本端点的 spec 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats[].unit` | unspecified | 当前字段或序列单位。 |
| `stats[].latest_date` | unspecified | 本端点的 latest_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats[].latest_price` | unspecified | 本端点的 latest_price 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats[].count` | integer | 当前子模式定义的数量；单位随子模式合同。 |
| `stats[].min` | unspecified | 本端点的 min 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats[].max` | unspecified | 本端点的 max 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats[].avg` | unspecified | 本端点的 avg 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats[].percentile` | unspecified | 本端点的 percentile 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `status` | string | 所属数据、任务或交付对象的状态。 |
| `warnings` | array | 缺口或使用限制说明。 |

## library_detail · FFD {file_id} 查询

可查询：True；字段数：16。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `item` | object | 本端点的 item 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `item.file_id` | unspecified | 本端点的 file_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `item.file_name` | unspecified | 文件名称。 |
| `item.publish_date` | unspecified | 本端点的 publish_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `item.uploaded_at` | unspecified | 本端点的 uploaded_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `item.organization` | unspecified | 本端点的 organization 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `item.industry` | unspecified | 本端点的 industry 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `item.category` | unspecified | 本端点的 category 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `item.tags` | unspecified | 本端点的 tags 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `item.summary` | unspecified | 本次数据范围与观察口径摘要。 |
| `item.size_bytes` | unspecified | 本端点的 size_bytes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `item.file_format` | string | 本端点的 file_format 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `item.description` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `item.en_title` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `item.note` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## library_download · 研报下载

可查询：False；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `url` | unspecified | 已授权的临时资源地址。 |
| `download_url` | unspecified | 已授权的临时下载地址。 |
| `link` | unspecified | 本端点的 link 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `ttl_seconds` | integer | 临时地址有效秒数。 |
| `file_name` | unspecified | 文件名称。 |
| `quota_charged` | integer | 此次扣除的下载次数。 |
| `already_downloaded` | boolean | 该用户是否已有有效下载记录。 |
| `remaining_quota` | unspecified | 对应下载权益的剩余次数。 |

## search_library · 目录检索

可查询：True；字段数：29。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `entitlement` | object | 当前 Key 的有效权益。 |
| `entitlement.plan` | unspecified | 本端点的 plan 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entitlement.expires_at` | unspecified | 本端点的 expires_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entitlement.download_remaining` | unspecified | 本端点的 download_remaining 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `total` | unspecified | 当前筛选口径的数量；不代表全市场覆盖。 |
| `limit` | unspecified | 当前页返回上限。 |
| `offset` | unspecified | 从 0 开始的记录偏移。 |
| `next_offset` | unspecified | 后续页记录偏移。 |
| `has_more` | boolean | 当前筛选结果是否还有后续页；不证明数据资产覆盖完整。 |
| `filters` | object | 本端点的 filters 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `filters.q` | unspecified | 本端点的 q 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `filters.organization` | unspecified | 本端点的 organization 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `filters.industry` | unspecified | 本端点的 industry 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `filters.publish_date` | unspecified | 本端点的 publish_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `filters.start_date` | unspecified | 本端点的 start_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `filters.end_date` | unspecified | 本端点的 end_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].file_id` | unspecified | 本端点的 file_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].file_name` | unspecified | 文件名称。 |
| `items[].publish_date` | unspecified | 本端点的 publish_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].uploaded_at` | unspecified | 本端点的 uploaded_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].organization` | unspecified | 本端点的 organization 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].industry` | unspecified | 本端点的 industry 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].category` | unspecified | 本端点的 category 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].tags` | unspecified | 本端点的 tags 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].summary` | unspecified | 本次数据范围与观察口径摘要。 |
| `items[].size_bytes` | unspecified | 本端点的 size_bytes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].file_format` | string | 本端点的 file_format 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |

## latest_news · 最新新闻

可查询：True；字段数：136。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `contract_version` | string | 本端点的 contract_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `deduplication` | unspecified | 本端点的 deduplication 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason` | object | 本端点的 empty_reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason.code` | string | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `empty_reason.message` | string | 说明文字。 |
| `empty_reason.retryable` | boolean | 本端点的 retryable 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason.immediate_retryable` | boolean | 本端点的 immediate_retryable 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason.retry_strategy` | string | 本端点的 retry_strategy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason.recommended_retry_after_seconds` | integer | 本端点的 recommended_retry_after_seconds 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason.missing_entities` | unspecified | 本端点的 missing_entities 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason.suggestions` | array | 本端点的 suggestions 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason.next_best_query` | unspecified | 本端点的 next_best_query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entitlement` | object | 当前 Key 的有效权益。 |
| `entitlement.product` | string | 本端点的 product 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entitlement.active` | boolean | 本端点的 active 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entitlement.plan` | unspecified | 本端点的 plan 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entitlement.status` | unspecified | 所属数据、任务或交付对象的状态。 |
| `entitlement.expires_at` | unspecified | 本端点的 expires_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entitlement.reason` | unspecified | 本端点的 reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `feed` | string | 本端点的 feed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items` | unspecified | 逐条记录或目录条目。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `meta.response_time_ms` | integer | 本端点的 response_time_ms 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan` | object | 本端点的 query_plan 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.contract_version` | string | 本端点的 contract_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.mode` | unspecified | 本端点的 mode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query` | object | 本端点的 query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query.original` | unspecified | 本端点的 original 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query.effective` | unspecified | 本端点的 effective 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query.entities` | unspecified | 本端点的 entities 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query.resolved_entities` | unspecified | 本端点的 resolved_entities 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query.searched_aliases` | unspecified | 本端点的 searched_aliases 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query.intent` | string | 本端点的 intent 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query.event_terms` | unspecified | 本端点的 event_terms 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.filters` | object | 本端点的 filters 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.filters.sector` | unspecified | 本端点的 sector 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.filters.min_score` | unspecified | 本端点的 min_score 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.filters.limit` | unspecified | 当前页返回上限。 |
| `query_plan.filters.sort` | string | 本端点的 sort 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.time_scope` | object | 本端点的 time_scope 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.time_scope.requested_days` | unspecified | 本端点的 requested_days 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.time_scope.effective_days` | unspecified | 本端点的 effective_days 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.time_scope.date_start` | unspecified | 本端点的 date_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.time_scope.date_end` | unspecified | 本端点的 date_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.time_scope.explicit` | boolean | 本端点的 explicit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.time_scope.auto_expanded` | boolean | 本端点的 auto_expanded 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.retrieval` | object | 本端点的 retrieval 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.retrieval.fallback_routes` | unspecified | 本端点的 fallback_routes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.retrieval.coverage_status` | string | 当前请求范围覆盖状态。 |
| `query_plan.retrieval.next_best_query` | unspecified | 本端点的 next_best_query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract` | object | 本端点的 result_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.contract_version` | string | 本端点的 contract_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.status` | string | 所属数据、任务或交付对象的状态。 |
| `result_contract.retrieval_status` | unspecified | 本端点的 retrieval_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.source_fetch_failed` | boolean | 本端点的 source_fetch_failed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.empty_result_proven` | boolean | 本端点的 empty_result_proven 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.coverage_complete` | boolean | 本端点的 coverage_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.mode` | unspecified | 本端点的 mode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.returned_items` | unspecified | 本端点的 returned_items 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.total_matches` | unspecified | 本端点的 total_matches 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.time_scope_days` | unspecified | 本端点的 time_scope_days 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.effective_time_scope_days` | unspecified | 本端点的 effective_time_scope_days 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.coverage_status` | unspecified | 当前请求范围覆盖状态。 |
| `result_contract.deduplication` | unspecified | 本端点的 deduplication 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.billing` | object | 当前计量合同及计费结果。 |
| `result_contract.billing.unit` | string | 当前字段或序列单位。 |
| `result_contract.billing.charged_points` | unspecified | 本次客户计费点数。 |
| `result_contract.billing.empty_result_charged` | boolean | 本端点的 empty_result_charged 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.stable_item_fields` | array | 本端点的 stable_item_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `search` | object | 本端点的 search 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `total` | integer | 当前筛选口径的数量；不代表全市场覆盖。 |
| `warnings` | unspecified | 缺口或使用限制说明。 |
| `items[].news_id` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].fingerprint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].sector` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].headline` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].facts` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].insight` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].score` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].sentiment` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.risk` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.primary` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.summary` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.secondary` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.timeframe` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.transmission_chain` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.transmission_chain[].type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.transmission_chain[].label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.transmission_chain[].direction` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].market_tags` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].sector_tags` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].pub_dt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].created_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].source_label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].source` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].source_url` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].feed` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].origin` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].source_tier` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].fallback_used` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].matched_entities` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].event_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].cluster_size` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `result_contract.deduplication.strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `result_contract.deduplication.input_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `result_contract.deduplication.returned_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `result_contract.deduplication.collapsed_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `result_contract.deduplication.fuzzy_merge` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `deduplication.strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `deduplication.input_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `deduplication.returned_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `deduplication.collapsed_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `deduplication.fuzzy_merge` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.query` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.cleaned_query` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.mode` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.terms` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.minimum_group_matches` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.entities` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.intent_terms` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.date_start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.date_end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.explicit_date` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.sector` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.sector_terms` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.result_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.suggestions` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.entity_coverage` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.missing_entities` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.intent_relaxed` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.date_filter_applied` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.effective_days` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## search_news · 目录检索

可查询：True；字段数：165。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `contract_version` | string | 本端点的 contract_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `deduplication` | unspecified | 本端点的 deduplication 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason` | object | 本端点的 empty_reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason.code` | string | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `empty_reason.message` | string | 说明文字。 |
| `empty_reason.retryable` | boolean | 本端点的 retryable 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason.immediate_retryable` | boolean | 本端点的 immediate_retryable 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason.retry_strategy` | string | 本端点的 retry_strategy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason.recommended_retry_after_seconds` | integer | 本端点的 recommended_retry_after_seconds 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason.missing_entities` | unspecified | 本端点的 missing_entities 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason.suggestions` | array | 本端点的 suggestions 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `empty_reason.next_best_query` | unspecified | 本端点的 next_best_query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entitlement` | object | 当前 Key 的有效权益。 |
| `entitlement.product` | string | 本端点的 product 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entitlement.active` | boolean | 本端点的 active 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entitlement.plan` | unspecified | 本端点的 plan 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entitlement.status` | unspecified | 所属数据、任务或交付对象的状态。 |
| `entitlement.expires_at` | unspecified | 本端点的 expires_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entitlement.reason` | unspecified | 本端点的 reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `fallback` | unspecified | 本端点的 fallback 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `feed` | string | 本端点的 feed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items` | unspecified | 逐条记录或目录条目。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `meta.response_time_ms` | integer | 本端点的 response_time_ms 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.query_cache` | object | 本端点的 query_cache 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.query_cache.status` | unspecified | 所属数据、任务或交付对象的状态。 |
| `meta.query_cache.ttl_seconds` | unspecified | 临时地址有效秒数。 |
| `query_plan` | object | 本端点的 query_plan 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.contract_version` | string | 本端点的 contract_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.mode` | unspecified | 本端点的 mode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query` | object | 本端点的 query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query.original` | unspecified | 本端点的 original 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query.effective` | unspecified | 本端点的 effective 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query.entities` | unspecified | 本端点的 entities 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query.resolved_entities` | unspecified | 本端点的 resolved_entities 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query.searched_aliases` | unspecified | 本端点的 searched_aliases 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query.intent` | string | 本端点的 intent 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.query.event_terms` | unspecified | 本端点的 event_terms 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.filters` | object | 本端点的 filters 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.filters.sector` | unspecified | 本端点的 sector 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.filters.min_score` | unspecified | 本端点的 min_score 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.filters.limit` | unspecified | 当前页返回上限。 |
| `query_plan.filters.sort` | string | 本端点的 sort 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.time_scope` | object | 本端点的 time_scope 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.time_scope.requested_days` | unspecified | 本端点的 requested_days 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.time_scope.effective_days` | unspecified | 本端点的 effective_days 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.time_scope.date_start` | unspecified | 本端点的 date_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.time_scope.date_end` | unspecified | 本端点的 date_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.time_scope.explicit` | boolean | 本端点的 explicit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.time_scope.auto_expanded` | boolean | 本端点的 auto_expanded 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.retrieval` | object | 本端点的 retrieval 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.retrieval.fallback_routes` | unspecified | 本端点的 fallback_routes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query_plan.retrieval.coverage_status` | string | 当前请求范围覆盖状态。 |
| `query_plan.retrieval.next_best_query` | unspecified | 本端点的 next_best_query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract` | object | 本端点的 result_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.contract_version` | string | 本端点的 contract_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.status` | string | 所属数据、任务或交付对象的状态。 |
| `result_contract.retrieval_status` | unspecified | 本端点的 retrieval_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.source_fetch_failed` | boolean | 本端点的 source_fetch_failed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.empty_result_proven` | boolean | 本端点的 empty_result_proven 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.coverage_complete` | boolean | 本端点的 coverage_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.mode` | unspecified | 本端点的 mode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.returned_items` | unspecified | 本端点的 returned_items 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.total_matches` | unspecified | 本端点的 total_matches 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.time_scope_days` | unspecified | 本端点的 time_scope_days 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.effective_time_scope_days` | unspecified | 本端点的 effective_time_scope_days 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.coverage_status` | unspecified | 当前请求范围覆盖状态。 |
| `result_contract.deduplication` | unspecified | 本端点的 deduplication 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.billing` | object | 当前计量合同及计费结果。 |
| `result_contract.billing.unit` | string | 当前字段或序列单位。 |
| `result_contract.billing.charged_points` | unspecified | 本次客户计费点数。 |
| `result_contract.billing.empty_result_charged` | boolean | 本端点的 empty_result_charged 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `result_contract.stable_item_fields` | array | 本端点的 stable_item_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `search` | object | 本端点的 search 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `total` | integer | 当前筛选口径的数量；不代表全市场覆盖。 |
| `warnings` | unspecified | 缺口或使用限制说明。 |
| `items[].news_id` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].fingerprint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].sector` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].headline` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].facts` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].insight` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].score` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].sentiment` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.risk` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.primary` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.summary` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.secondary` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.timeframe` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.transmission_chain` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.transmission_chain[].type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.transmission_chain[].label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].trade_signal.transmission_chain[].direction` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].market_tags` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].sector_tags` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].pub_dt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].created_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].source_label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].source` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].source_url` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].feed` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].origin` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].source_tier` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].fallback_used` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].matched_entities` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].event_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `items[].cluster_size` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `result_contract.deduplication.strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `result_contract.deduplication.input_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `result_contract.deduplication.returned_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `result_contract.deduplication.collapsed_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `result_contract.deduplication.fuzzy_merge` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `deduplication.strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `deduplication.input_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `deduplication.returned_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `deduplication.collapsed_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `deduplication.fuzzy_merge` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.query` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.cleaned_query` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.mode` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.terms` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.minimum_group_matches` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.entities` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.intent_terms` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.date_start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.date_end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.explicit_date` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.sector` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.sector_terms` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.result_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.suggestions` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.entity_coverage` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.missing_entities` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.intent_relaxed` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.date_filter_applied` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.effective_days` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.effective_query` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.resolved_entities` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.searched_aliases` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.query_intent` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.requested_days` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.explicit_time` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.fallback_routes` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.coverage_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.retrieval_contract_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.retrieval_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.source_failure_entities` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.source_fetch_failed` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.empty_result_proven` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.coverage_complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `search.next_best_query` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `fallback.used` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `fallback.mode` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `fallback.route_trace` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `fallback.route_trace[].stage` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `fallback.route_trace[].days` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `fallback.route_trace[].result_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `fallback.route_trace[].explicit_date` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `fallback.route_trace[].intent_relaxed` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `fallback.announcement_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `fallback.missing_entities` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## news_sector_catalog · 新闻分类目录

可查询：True；字段数：47。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `contract_version` | string | 本端点的 contract_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `meta.billing` | string | 当前计量合同及计费结果。 |
| `presets` | array | 本端点的 presets 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `presets[].arguments` | object | 本端点的 arguments 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `presets[].arguments.days` | integer | 本端点的 days 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `presets[].arguments.limit` | integer | 当前页返回上限。 |
| `presets[].arguments.min_score` | integer | 本端点的 min_score 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `presets[].arguments.mode` | string | 本端点的 mode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `presets[].arguments.output_mode` | string | 本端点的 output_mode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `presets[].arguments.sentiment` | boolean | 本端点的 sentiment 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `presets[].id` | string | 本端点的 id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `presets[].label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `presets[].purpose` | string | 本端点的 purpose 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `presets[].tool` | string | 本端点的 tool 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `usage` | object | 本端点的 usage 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `usage.max_days` | integer | 本端点的 max_days 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `usage.max_limit` | integer | 本端点的 max_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `usage.billing` | string | 当前计量合同及计费结果。 |
| `usage.preset_note` | string | 本端点的 preset_note 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `ok` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `product` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `mode` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dynamic` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `complete_catalog` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `generated_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `recent_days` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sector_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `database_distinct_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `standard_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `observed_only_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `total_articles` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `recent_articles` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sectors` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sectors[].sector` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sectors[].en_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sectors[].aliases` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sectors[].tier` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sectors[].description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sectors[].total_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sectors[].recent_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sectors[].last_seen` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `sectors[].active_recently` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `usage_note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## catalog_indicators · 指标目录

可查询：True；字段数：11。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `query` | unspecified | 本端点的 query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `channel` | unspecified | 本端点的 channel 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `total` | integer | 当前筛选口径的数量；不代表全市场覆盖。 |
| `limit` | unspecified | 当前页返回上限。 |
| `offset` | unspecified | 从 0 开始的记录偏移。 |
| `has_more` | boolean | 当前筛选结果是否还有后续页；不证明数据资产覆盖完整。 |
| `results` | array | 匹配的目录条目。 |
| `results[].frequency` | unspecified | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `results[].semantic_contract` | object | 本端点的 semantic_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `results[].unit` | unspecified | 当前字段或序列单位。 |
| `detail` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## get_market_money_flow_contract · 资金流数据定义

可查询：True；字段数：100。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `catalog_url` | string | 本端点的 catalog_url 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `contract_id` | string | 本端点的 contract_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data_endpoints` | array | 本端点的 data_endpoints 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `document_version` | string | 本端点的 document_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `effective_from` | string | 本端点的 effective_from 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure` | object | 本端点的 failure 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.error_code` | string | 稳定错误分类。 |
| `failure.failure_scope` | string | 本端点的 failure_scope 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.reason` | string | 本端点的 reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.http_status` | integer | 本端点的 http_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.retryable` | boolean | 本端点的 retryable 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.retry_strategy` | string | 本端点的 retry_strategy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.customer_net_charge` | integer | 本端点的 customer_net_charge 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness` | object | 本端点的 freshness 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.complete_close` | string | 本端点的 complete_close 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.complete_history` | string | 本端点的 complete_history 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.admission` | string | 本端点的 admission 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `functions` | array | 本端点的 functions 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition` | object | 本端点的 historical_market_definition 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.definition_id` | string | 稳定定义标识。 |
| `historical_market_definition.definition_version` | string | 本端点的 definition_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.source_family` | string | 本端点的 source_family 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.source_dataset` | string | 本端点的 source_dataset 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.unit` | string | 当前字段或序列单位。 |
| `historical_market_definition.scale` | integer | 本端点的 scale 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.net_inflow_formula` | string | 本端点的 net_inflow_formula 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.ratio_formula` | string | 本端点的 ratio_formula 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.ratio_unit` | string | 本端点的 ratio_unit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.denominator` | string | 本端点的 denominator 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.value_origin` | string | 本端点的 value_origin 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.ratio_value_origin` | string | 本端点的 ratio_value_origin 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `identity` | object | 本端点的 identity 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `identity.dataset_coverage_definition_and_asset_versions_must_match` | boolean | 本端点的 dataset_coverage_definition_and_asset_versions_must_match 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `identity.asset_version_kind` | string | 本端点的 asset_version_kind 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `identity.immutable_version_available` | boolean | 本端点的 immutable_version_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `identity.meaning` | string | 本端点的 meaning 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incident_20260917` | object | 本端点的 incident_20260917 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incident_20260917.state` | string | 本端点的 state 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incident_20260917.restored_historical_identity` | boolean | 本端点的 restored_historical_identity 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incident_20260917.formal_complete_market_data_restored` | boolean | 本端点的 formal_complete_market_data_restored 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incident_20260917.synthetic_no_trade_rows_are_not_coverage_proof` | boolean | 本端点的 synthetic_no_trade_rows_are_not_coverage_proof 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition` | object | 本端点的 independent_observed_definition 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.definition_id` | string | 稳定定义标识。 |
| `independent_observed_definition.definition_version` | string | 本端点的 definition_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.source_family` | string | 本端点的 source_family 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.source_dataset` | string | 本端点的 source_dataset 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.numerator_semantic` | string | 本端点的 numerator_semantic 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.denominator_semantic` | string | 本端点的 denominator_semantic 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.formula` | string | 本端点的 formula 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.component_unit` | string | 本端点的 component_unit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.component_scale` | integer | 本端点的 component_scale 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.ratio_unit` | string | 本端点的 ratio_unit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.explicit_definition_required` | boolean | 本端点的 explicit_definition_required 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.default_coverage_policy` | string | 本端点的 default_coverage_policy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.partial_delivery_policy` | string | 本端点的 partial_delivery_policy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.customer_net_charge_for_partial_research_delivery` | integer | 本端点的 customer_net_charge_for_partial_research_delivery 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.zero_fill` | boolean | 本端点的 zero_fill 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.cross_definition_compatible` | boolean | 本端点的 cross_definition_compatible 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.equivalent_to_historical_market_definition` | boolean | 本端点的 equivalent_to_historical_market_definition 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.full_exchange_universe_verified` | boolean | 本端点的 full_exchange_universe_verified 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.pit_verified` | boolean | 本端点的 pit_verified 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.historical_coverage_start` | string | 本端点的 historical_coverage_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.historical_coverage_end` | string | 本端点的 historical_coverage_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.immutable_version_available` | boolean | 本端点的 immutable_version_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `mcp_tools` | array | 本端点的 mcp_tools 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `order_size_contract_revision` | string | 本端点的 order_size_contract_revision 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `order_size_definition` | object | 本端点的 order_size_definition 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `order_size_definition.definition_id` | string | 稳定定义标识。 |
| `order_size_definition.definition_version` | string | 本端点的 definition_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `order_size_definition.equivalent_to_historical_market_definition` | boolean | 本端点的 equivalent_to_historical_market_definition 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `routing` | array | 本端点的 routing 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `order_size_definition.current_published_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.default_version_when_omitted` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.definition_locked` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.fallback_to_other_definition` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.source_family` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.source_dataset` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.value_origin` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.required_fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.availability` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.published_manifest_required` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.expected_equals_available_required` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.all_required_fields_finite` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.success_complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.success_coverage_complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.success_snapshot_final` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.success_freshness_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.observed_at_rule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `failure.available_alternative_definition` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `failure.available_alternative_definition.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `failure.available_alternative_definition.definition_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `failure.available_alternative_definition.requires_explicit_selection` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `failure.available_alternative_definition.not_equivalent_to_requested_definition` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `incident_20260917.legacy_flags_apply_to_historical_market_definition_only` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `incident_20260917.independent_observed_definition_published` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `incident_20260917.old_historical_contract_restored` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `independent_observed_definition.available_trade_dates` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## get_market_money_flow_contract_20260918_1 · FFD 20260918.1 查询

可查询：True；字段数：47。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `contract_id` | string | 本端点的 contract_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `document_version` | string | 本端点的 document_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `effective_from` | string | 本端点的 effective_from 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `catalog_url` | string | 本端点的 catalog_url 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data_endpoints` | array | 本端点的 data_endpoints 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `functions` | array | 本端点的 functions 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `mcp_tools` | array | 本端点的 mcp_tools 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition` | object | 本端点的 historical_market_definition 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.definition_id` | string | 稳定定义标识。 |
| `historical_market_definition.definition_version` | string | 本端点的 definition_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.source_family` | string | 本端点的 source_family 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.source_dataset` | string | 本端点的 source_dataset 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.unit` | string | 当前字段或序列单位。 |
| `historical_market_definition.scale` | integer | 本端点的 scale 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.net_inflow_formula` | string | 本端点的 net_inflow_formula 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.ratio_formula` | string | 本端点的 ratio_formula 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.ratio_unit` | string | 本端点的 ratio_unit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.denominator` | string | 本端点的 denominator 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.value_origin` | string | 本端点的 value_origin 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.ratio_value_origin` | string | 本端点的 ratio_value_origin 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `order_size_definition` | object | 本端点的 order_size_definition 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `order_size_definition.definition_id` | string | 稳定定义标识。 |
| `order_size_definition.definition_version` | string | 本端点的 definition_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `order_size_definition.equivalent_to_historical_market_definition` | boolean | 本端点的 equivalent_to_historical_market_definition 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `routing` | array | 本端点的 routing 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness` | object | 本端点的 freshness 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.complete_close` | string | 本端点的 complete_close 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.complete_history` | string | 本端点的 complete_history 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.admission` | string | 本端点的 admission 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `identity` | object | 本端点的 identity 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `identity.dataset_coverage_definition_and_asset_versions_must_match` | boolean | 本端点的 dataset_coverage_definition_and_asset_versions_must_match 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `identity.asset_version_kind` | string | 本端点的 asset_version_kind 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `identity.immutable_version_available` | boolean | 本端点的 immutable_version_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `identity.meaning` | string | 本端点的 meaning 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure` | object | 本端点的 failure 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.error_code` | string | 稳定错误分类。 |
| `failure.failure_scope` | string | 本端点的 failure_scope 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.reason` | string | 本端点的 reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.http_status` | integer | 本端点的 http_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.retryable` | boolean | 本端点的 retryable 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.retry_strategy` | string | 本端点的 retry_strategy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.customer_net_charge` | integer | 本端点的 customer_net_charge 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incident_20260917` | object | 本端点的 incident_20260917 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incident_20260917.state` | string | 本端点的 state 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incident_20260917.restored_historical_identity` | boolean | 本端点的 restored_historical_identity 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incident_20260917.formal_complete_market_data_restored` | boolean | 本端点的 formal_complete_market_data_restored 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incident_20260917.synthetic_no_trade_rows_are_not_coverage_proof` | boolean | 本端点的 synthetic_no_trade_rows_are_not_coverage_proof 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |

## rest_get_market_money_flow_contract · FFD 20260918.2 查询

可查询：True；字段数：100。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `catalog_url` | string | 本端点的 catalog_url 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `contract_id` | string | 本端点的 contract_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data_endpoints` | array | 本端点的 data_endpoints 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `document_version` | string | 本端点的 document_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `effective_from` | string | 本端点的 effective_from 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure` | object | 本端点的 failure 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.error_code` | string | 稳定错误分类。 |
| `failure.failure_scope` | string | 本端点的 failure_scope 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.reason` | string | 本端点的 reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.http_status` | integer | 本端点的 http_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.retryable` | boolean | 本端点的 retryable 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.retry_strategy` | string | 本端点的 retry_strategy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `failure.customer_net_charge` | integer | 本端点的 customer_net_charge 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness` | object | 本端点的 freshness 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.complete_close` | string | 本端点的 complete_close 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.complete_history` | string | 本端点的 complete_history 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.admission` | string | 本端点的 admission 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `functions` | array | 本端点的 functions 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition` | object | 本端点的 historical_market_definition 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.definition_id` | string | 稳定定义标识。 |
| `historical_market_definition.definition_version` | string | 本端点的 definition_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.source_family` | string | 本端点的 source_family 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.source_dataset` | string | 本端点的 source_dataset 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.unit` | string | 当前字段或序列单位。 |
| `historical_market_definition.scale` | integer | 本端点的 scale 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.net_inflow_formula` | string | 本端点的 net_inflow_formula 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.ratio_formula` | string | 本端点的 ratio_formula 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.ratio_unit` | string | 本端点的 ratio_unit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.denominator` | string | 本端点的 denominator 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.value_origin` | string | 本端点的 value_origin 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `historical_market_definition.ratio_value_origin` | string | 本端点的 ratio_value_origin 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `identity` | object | 本端点的 identity 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `identity.dataset_coverage_definition_and_asset_versions_must_match` | boolean | 本端点的 dataset_coverage_definition_and_asset_versions_must_match 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `identity.asset_version_kind` | string | 本端点的 asset_version_kind 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `identity.immutable_version_available` | boolean | 本端点的 immutable_version_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `identity.meaning` | string | 本端点的 meaning 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incident_20260917` | object | 本端点的 incident_20260917 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incident_20260917.state` | string | 本端点的 state 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incident_20260917.restored_historical_identity` | boolean | 本端点的 restored_historical_identity 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incident_20260917.formal_complete_market_data_restored` | boolean | 本端点的 formal_complete_market_data_restored 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incident_20260917.synthetic_no_trade_rows_are_not_coverage_proof` | boolean | 本端点的 synthetic_no_trade_rows_are_not_coverage_proof 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition` | object | 本端点的 independent_observed_definition 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.definition_id` | string | 稳定定义标识。 |
| `independent_observed_definition.definition_version` | string | 本端点的 definition_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.source_family` | string | 本端点的 source_family 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.source_dataset` | string | 本端点的 source_dataset 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.numerator_semantic` | string | 本端点的 numerator_semantic 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.denominator_semantic` | string | 本端点的 denominator_semantic 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.formula` | string | 本端点的 formula 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.component_unit` | string | 本端点的 component_unit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.component_scale` | integer | 本端点的 component_scale 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.ratio_unit` | string | 本端点的 ratio_unit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.explicit_definition_required` | boolean | 本端点的 explicit_definition_required 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.default_coverage_policy` | string | 本端点的 default_coverage_policy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.partial_delivery_policy` | string | 本端点的 partial_delivery_policy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.customer_net_charge_for_partial_research_delivery` | integer | 本端点的 customer_net_charge_for_partial_research_delivery 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.zero_fill` | boolean | 本端点的 zero_fill 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.cross_definition_compatible` | boolean | 本端点的 cross_definition_compatible 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.equivalent_to_historical_market_definition` | boolean | 本端点的 equivalent_to_historical_market_definition 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.full_exchange_universe_verified` | boolean | 本端点的 full_exchange_universe_verified 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.pit_verified` | boolean | 本端点的 pit_verified 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.historical_coverage_start` | string | 本端点的 historical_coverage_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.historical_coverage_end` | string | 本端点的 historical_coverage_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `independent_observed_definition.immutable_version_available` | boolean | 本端点的 immutable_version_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `mcp_tools` | array | 本端点的 mcp_tools 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `order_size_contract_revision` | string | 本端点的 order_size_contract_revision 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `order_size_definition` | object | 本端点的 order_size_definition 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `order_size_definition.definition_id` | string | 稳定定义标识。 |
| `order_size_definition.definition_version` | string | 本端点的 definition_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `order_size_definition.equivalent_to_historical_market_definition` | boolean | 本端点的 equivalent_to_historical_market_definition 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `routing` | array | 本端点的 routing 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `order_size_definition.current_published_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.default_version_when_omitted` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.definition_locked` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.fallback_to_other_definition` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.source_family` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.source_dataset` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.value_origin` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.required_fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.availability` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.published_manifest_required` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.expected_equals_available_required` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.all_required_fields_finite` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.success_complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.success_coverage_complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.success_snapshot_final` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.success_freshness_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `order_size_definition.full_market_admission.observed_at_rule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `failure.available_alternative_definition` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `failure.available_alternative_definition.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `failure.available_alternative_definition.definition_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `failure.available_alternative_definition.requires_explicit_selection` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `failure.available_alternative_definition.not_equivalent_to_requested_definition` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `incident_20260917.legacy_flags_apply_to_historical_market_definition_only` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `incident_20260917.independent_observed_definition_published` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `incident_20260917.old_historical_contract_restored` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `independent_observed_definition.available_trade_dates` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## public_catalog_capabilities · 统一能力目录

可查询：True；字段数：692。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `capability_families` | unspecified | 本端点的 capability_families 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `catalog_updated_at` | unspecified | 本端点的 catalog_updated_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `contract_version` | string | 本端点的 contract_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `groups` | array | 本端点的 groups 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `groups[].covered_markets` | unspecified | 本端点的 covered_markets 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `groups[].applicable_markets` | unspecified | 本端点的 applicable_markets 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `interfaces` | unspecified | 本端点的 interfaces 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `macro_series_mapping` | unspecified | 本端点的 macro_series_mapping 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `markets` | array | 本端点的 markets 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `mcp_server_version` | unspecified | 本端点的 mcp_server_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `publication_policy` | string | 本端点的 publication_policy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract` | object | 本端点的 realtime_field_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.contract_id` | string | 本端点的 contract_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.endpoint` | string | 本端点的 endpoint 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.field_reference_url` | string | 本端点的 field_reference_url 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.verified_native_fields` | unspecified | 本端点的 verified_native_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.runtime_native_admission` | object | 本端点的 runtime_native_admission 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.runtime_native_admission.fields` | array | 本端点的 fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.runtime_native_admission.admission_requirement` | string | 本端点的 admission_requirement 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.aliases` | unspecified | 当前条目的可检索别名。 |
| `realtime_field_contract.name` | object | 条目名称。 |
| `realtime_field_contract.name.semantics` | string | 本端点的 semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.name.delivery` | string | 本端点的 delivery 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.index_not_applicable` | unspecified | 本端点的 index_not_applicable 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `realtime_field_contract.coverage.complete` | string | 该字段所属范围的完整性；不与分页结束混同。 |
| `realtime_field_contract.coverage.missing_cells` | string | 本端点的 missing_cells 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.coverage.not_applicable` | string | 本端点的 not_applicable 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.coverage.unknown_fields` | string | 本端点的 unknown_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.billing` | string | 当前计量合同及计费结果。 |
| `realtime_field_contract.boundaries` | array | 本端点的 boundaries 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.example` | object | 本端点的 example 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.example.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.example.codes` | string | 本端点的 codes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_field_contract.example.indicators` | string | 本端点的 indicators 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning` | object | 本端点的 request_planning 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.active_routing_unchanged` | boolean | 本端点的 active_routing_unchanged 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.discovery_exported_at` | unspecified | 本端点的 discovery_exported_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.discovery_is_runtime_proof` | boolean | 本端点的 discovery_is_runtime_proof 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.discovery_record_count` | integer | 本端点的 discovery_record_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.discovery_unique_fields` | integer | 本端点的 discovery_unique_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.existing_asset_precedence` | boolean | 本端点的 existing_asset_precedence 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.mode` | unspecified | 本端点的 mode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.native_execution_enabled` | boolean | 本端点的 native_execution_enabled 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.paid_probe_budget_points` | integer | 本端点的 paid_probe_budget_points 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.published_tool_count` | integer | 本端点的 published_tool_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.realtime_contract_id` | string | 本端点的 realtime_contract_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.reference_url` | string | 本端点的 reference_url 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.registry_version` | string | 本端点的 registry_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.rules` | object | 本端点的 rules 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.rules.catalog_membership` | string | 本端点的 catalog_membership 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.rules.unregistered_field` | string | 本端点的 unregistered_field 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.rules.field_identity` | string | 本端点的 field_identity 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.rules.charging` | string | 本端点的 charging 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.rules.asset` | string | 本端点的 asset 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.rules.compatibility` | string | 本端点的 compatibility 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.rules.admission` | string | 本端点的 admission 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.rules.fallback` | string | 本端点的 fallback 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.runtime_admission_registry` | unspecified | 本端点的 runtime_admission_registry 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.runtime_verified_native_fields` | integer | 本端点的 runtime_verified_native_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.stage` | string | 本端点的 stage 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `request_planning.tool_contract_version` | unspecified | 本端点的 tool_contract_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rest_endpoints` | array | 本端点的 rest_endpoints 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rest_endpoints[].group` | string | 本端点的 group 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rest_endpoints[].method` | unspecified | 本端点的 method 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rest_endpoints[].name` | unspecified | 条目名称。 |
| `rest_endpoints[].parameter_contract` | object | 本端点的 parameter_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rest_endpoints[].path` | unspecified | 本端点的 path 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rest_endpoints[].requires_auth` | boolean | 本端点的 requires_auth 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rest_endpoints[].status` | string | 所属数据、任务或交付对象的状态。 |
| `rest_endpoints[].status_label` | string | 本端点的 status_label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rest_endpoints[].summary` | string | 本次数据范围与观察口径摘要。 |
| `schema_version` | string | 本端点的 schema_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats` | object | 本端点的 stats 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats.interfaces` | integer | 本端点的 interfaces 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats.verified_interfaces` | integer | 本端点的 verified_interfaces 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats.mcp_tools` | integer | 本端点的 mcp_tools 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats.conditional_tools` | integer | 本端点的 conditional_tools 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats.market_scopes` | unspecified | 本端点的 market_scopes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats.capability_groups` | integer | 本端点的 capability_groups 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats.paginated_interfaces` | unspecified | 本端点的 paginated_interfaces 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `tool_groups` | array | 本端点的 tool_groups 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `tool_groups[].id` | string | 本端点的 id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `tool_groups[].label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `tool_markets` | array | 本端点的 tool_markets 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `tool_markets[].id` | unspecified | 本端点的 id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `tool_markets[].label` | unspecified | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `tools` | unspecified | 本端点的 tools 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `updated_at` | unspecified | 此记录最近更新时间。 |
| `verified_at` | unspecified | 本端点的 verified_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `macro_series_mapping.version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].query_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].metadata_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].frequency` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].native_unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].unit_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].publisher` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].metadata_start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].metadata_end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].metadata_verified_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].series_current_run_verified` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].revision_history_available` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].pit_claimed` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].entry` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].entry.mcp_tool` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].entry.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].entry.codes` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].params` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].max_span_days` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.series[].mapping_note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.metadata_not_series_acceptance` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `macro_series_mapping.billing` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `capability_families[].id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `capability_families[].label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `capability_families[].status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `capability_families[].status_label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `capability_families[].entries` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `capability_families[].description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `capability_families[].implementation_note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `stats.rest_endpoints` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `groups[].id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `groups[].label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].markets` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].group` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].summary` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].granularity` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].delivery` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].status_label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].availability_dimensions` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].availability_dimensions.markets` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].availability_dimensions.granularity` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].availability_dimensions.freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].availability_dimensions.coverage_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].availability_dimensions.coverage_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].availability_dimensions.runtime_note` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].availability_dimensions.entitlement` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].availability_dimensions.entitlement.conditional` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].availability_dimensions.entitlement.requirements` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].items[].availability_dimensions.partial_by_function` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].groups[].count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].interface_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage.market` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage.fundamental` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage.flow` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage.events` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage.analysis` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.market` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.market.status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.market.label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.market.count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.fundamental` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.fundamental.status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.fundamental.label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.fundamental.count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.flow` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.flow.status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.flow.label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.flow.count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.events` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.events.status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.events.label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.events.count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.analysis` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.analysis.status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.analysis.label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `markets[].coverage_status.analysis.count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `interfaces[].name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `interfaces[].label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `interfaces[].markets` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `interfaces[].group` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `interfaces[].summary` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `interfaces[].granularity` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `interfaces[].freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `interfaces[].delivery` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `interfaces[].status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `interfaces[].status_label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `interfaces[].access_methods` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `interfaces[].rest_endpoints` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].group` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].markets` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].summary` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].granularity` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].delivery` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].status_label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].availability_dimensions` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].availability_dimensions.markets` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].availability_dimensions.granularity` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].availability_dimensions.freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].availability_dimensions.coverage_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].availability_dimensions.coverage_reason` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].availability_dimensions.runtime_note` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].availability_dimensions.entitlement` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].availability_dimensions.entitlement.conditional` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].availability_dimensions.entitlement.requirements` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].availability_dimensions.partial_by_function` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].public_stable_interface` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].access_methods` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.etf` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.etf.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.etf.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.code` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.code.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.code.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.scope` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.scope.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.scope.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.fields` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.fields.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.fields.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.limit` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.limit.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.limit.default` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.limit.minimum` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.limit.maximum` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.limit.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.format` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.format.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.format.enum` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.format.default` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.properties.format.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].input_schema.required` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].parameters` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].parameters[].name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].parameters[].type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].parameters[].description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].parameters[].required` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].example_arguments` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `tools[].example_arguments.etf` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.runtime_native_admission.enabled` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.runtime_native_admission.registry_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.runtime_native_admission.field_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.runtime_native_admission.existing_asset_precedence` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.runtime_native_admission.fields[].field` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.runtime_native_admission.fields[].title` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.runtime_native_admission.fields[].asset_type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.runtime_native_admission.fields[].unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.runtime_native_admission.fields[].scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.runtime_native_admission.fields[].semantic_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.runtime_native_admission.fields[].evidence_class` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.runtime_native_admission.fields[].observed_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.price` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.close` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.pre_close` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.prev_close` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.preclose` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.prevclose` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.previous_close` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.previousclose` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.last_close` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.lastclose` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.chg` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.price_change` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.pct_chg` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.pctchg` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.pct_change` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.change_pct` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.vol` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.amt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.turn` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.turnover` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.turnoverrate` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.turnoverratio` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.turnover_rate` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.turnover_ratio` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.volume_ratio` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.volumeratio` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.换手率` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.证券简称` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.股票简称` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.简称` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.名称` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.最新价` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.昨收` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.昨收价` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.涨跌额` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.涨跌幅` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.成交量` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.成交额` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.今开` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.开盘价` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.最高` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.最高价` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.最低` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.最低价` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.activebuylargeamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.activebuysmallamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.pe_ttm` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.activesell_amt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.time` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.suspensionflag` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.totalcapital` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.iopv` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.upperlimit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.activebuymiddleamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.activebuy_amt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.pbr_lf` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.pb` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.tradetime` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.totalshares` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.vol_ratio` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.mv` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.activesellmainamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.activesellmiddleamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.activebuymainamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.activeselllargeamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.tradedate` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.downlimit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.tradestatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.activesellsmallamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.security_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.sec_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.secname` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.limit_up_price` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.limitup` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.limit_down_price` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.limitdown` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.lower_limit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.isst` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.is_st` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.board` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.market_cap` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.total_market_cap` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.total_mv` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.circ_mv` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.total_share` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.amount` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.amplitude` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.change` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.changeratio` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.high` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.latest` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.low` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.open` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.aliases.volume` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.temporal_contract_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.a_share_stock` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.a_share_stock.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.a_share_stock.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.a_share_stock.sharesPerUnit` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.a_share_stock.aggregation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.a_share_stock.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.a_share_stock.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.cn_etf` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.cn_etf.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.cn_etf.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.cn_etf.sharesPerUnit` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.cn_etf.aggregation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.cn_etf.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.cn_etf.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.index` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.index.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.index.scale` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.index.aggregation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.index.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.volume.byAssetType.index.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.a_share_stock` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.a_share_stock.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.a_share_stock.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.a_share_stock.aggregation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.a_share_stock.sameObservationSetAsVolume` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.a_share_stock.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.a_share_stock.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.cn_etf` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.cn_etf.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.cn_etf.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.cn_etf.aggregation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.cn_etf.sameObservationSetAsVolume` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.cn_etf.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.cn_etf.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.index` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.index.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.index.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.index.aggregation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.index.wholeMarketTurnover` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.index.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amount.byAssetType.index.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.changeRatio` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.changeRatio.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.changeRatio.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.changeRatio.example` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.changeRatio.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.changeRatio.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.turnoverRatio` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.turnoverRatio.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.turnoverRatio.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.turnoverRatio.example` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.turnoverRatio.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.turnoverRatio.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amplitude` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amplitude.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amplitude.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amplitude.example` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amplitude.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.amplitude.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.preClose` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.preClose.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.preClose.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.preClose.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.preClose.exchangeLimitReferencePriceGuaranteed` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.preClose.corporateActionTreatment` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.preClose.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.preClose.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeDate` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeDate.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeDate.temporal` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeDate.temporal.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeDate.temporal.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeDate.temporal.dateBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeDate.temporal.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeDate.temporal.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeDate.temporal.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeDate.temporal.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeTime` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeTime.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeTime.temporal` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeTime.temporal.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeTime.temporal.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeTime.temporal.dateBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeTime.temporal.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeTime.temporal.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeTime.temporal.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeTime.temporal.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.time` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.time.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.time.notSemantics` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.time.temporal` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.time.temporal.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.time.temporal.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.time.temporal.dateBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.time.temporal.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.time.temporal.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.time.temporal.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.time.temporal.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeStatus` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeStatus.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeStatus.enumContract` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeStatus.nullMeaning` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeStatus.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.tradeStatus.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.suspensionFlag` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.suspensionFlag.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.suspensionFlag.enumContract` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.suspensionFlag.booleanMappingAllowed` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.suspensionFlag.nullMeaning` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.suspensionFlag.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.suspensionFlag.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.upperLimit` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.upperLimit.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.upperLimit.applicability` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.upperLimit.updateRule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.upperLimit.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.upperLimit.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.downLimit` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.downLimit.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.downLimit.applicability` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.downLimit.updateRule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.downLimit.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_metadata.downLimit.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.maxCodesPerRequest` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.limitScope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.recommendedBatching` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.recommendedBatching.starterOrSingleLane` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.recommendedBatching.otherPlans` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.cache` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.cache.activeMainlandAshareSeconds` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.cache.closedSessionSeconds` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.cache.meaning` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.refreshCommitment` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.retry` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.retry.retryableHeader` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.retry.retryAfterHeader` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.retry.bodyField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.retry.rule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.heavyTask180Seconds` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.crossBatchSnapshot` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.crossBatchSnapshot.sharedSnapshotId` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.crossBatchSnapshot.sharedAsOf` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.operational_contract.crossBatchSnapshot.rule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.recommendedCapability` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.routeMode` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.exactDateParameters` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.exactDateParameters.as_of_policy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.exactDateParameters.strict_as_of` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.filter` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.filter.field` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.filter.op` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.pageLimit` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.markets` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.suspendedIncludedWhenNotFiltered` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.newListings` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.failureRule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.security_universe.marketDailyMissingRowMeaning` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.mcpLargeResults` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.mcpLargeResults.outputModeRaw` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.mcpLargeResults.artifactDownloadUrl` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.mcpLargeResults.machineConsumerRecommendation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.missingValues` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.missingValues.value_not_delivered` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.missingValues.null` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.missingValues.zero` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.index` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.index.priceUnit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.index.volumeScope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.index.amountUnit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.index.amountScope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.minuteBars` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.minuteBars.timezone` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.minuteBars.barLabel` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.minuteBars.intervalEndpointRule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.minuteBars.finality` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.minuteBars.moneyFlowMinuteContractIsNotReusable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.l2Depth` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.l2Depth.quantityUnit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.l2Depth.timestampSemantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.l2Depth.zeroOrMissingLevelSemantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.l2Depth.cache` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.l2Depth.batchAndFrequency` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.marketDaily` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.marketDaily.omittedTradeDate` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.marketDaily.missingRow` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.financials` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.financials.latestMarket` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.financials.exactReportPeriod` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.financials.statements` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.financials.timeFields` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.shareCapital` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.shareCapital.strictHistoricalTurnover` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.shareCapital.currentSnapshotTotalShares` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.extended_boundaries.shareCapital.dailyHistoricalShareCapitalContract` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_resolution` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_resolution.phase` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_resolution.naming_rule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_resolution.native_passthrough_enabled` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_resolution.native_admission_registry` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_resolution.unregistered_means` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_resolution.diagnostic_fields` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_resolution.identity_fields` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_resolution.ambiguous_fields` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.field_resolution.field_reference_url` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `realtime_field_contract.supported_canonical_fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].contract_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].parameter_contract.parameters` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].parameter_contract.parameters[].name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].parameter_contract.parameters[].in` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].parameter_contract.parameters[].type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].parameter_contract.parameters[].description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].parameter_contract.parameters[].required` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].parameter_contract.required_semantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].parameter_contract.unknown_fields` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].example_request` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].example_request.method` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].example_request.path` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].example_request.body` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].example_request.body.market` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].example_request.body.operation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].example_request.body.contract` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].example_request.body.start_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].example_request.body.end_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].example_request.body.indicators` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].example_request.body.interval` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].example_request.body.pit_mode` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].example_request.verification` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].mcp_tools` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].sdk_access` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].sdk_access.mode` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].sdk_access.note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.envelope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.fields[].name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.fields[].type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.fields[].meaning` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.shape_policy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.empty` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.$schema` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.code` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.code.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.code.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.market` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.market.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.market.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.operation` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.operation.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.underlying` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.underlying.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.contract` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.contract.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.production_ready` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.production_ready.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.production_ready.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.available` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.available.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.available.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.error_code` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.error_code.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.error_code.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.message` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.message.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.message.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.external_data_request_made` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.external_data_request_made.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.external_data_request_made.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.data_charge_status` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.data_charge_status.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.data_charge_status.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.quota_used` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.quota_used.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.properties.quota_used.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.additionalProperties` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].properties.data.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.anyOf[].additionalProperties` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.json_schema.description` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.field_dictionary_links` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.field_dictionary_links[].tools` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.field_dictionary_links[].scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.unit_policy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.declared_fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.example_kind` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.empty` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.empty.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.empty.data` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.empty.coverage` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.empty.coverage.status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.empty.coverage.complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.empty.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.restricted` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.restricted.error` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.restricted.error.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.restricted.error.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.restricted.error.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.restricted.error.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.invalid_parameters` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.invalid_parameters.error` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.invalid_parameters.error.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.invalid_parameters.error.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.invalid_parameters.error.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].response_contract.example_responses.invalid_parameters.error.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].billing` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].billing.policy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].billing.entitlement_endpoint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].errors` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].errors[].status` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].errors[].meaning` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].coverage_notes` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].documentation_url` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `rest_endpoints[].request_example_text` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## realtime_field_contract · 实时行情字段字典

可查询：True；字段数：349。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `contract_id` | string | 本端点的 contract_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `endpoint` | string | 本端点的 endpoint 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `field_reference_url` | string | 本端点的 field_reference_url 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `verified_native_fields` | unspecified | 本端点的 verified_native_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `runtime_native_admission` | object | 本端点的 runtime_native_admission 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `runtime_native_admission.fields` | array | 本端点的 fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `runtime_native_admission.admission_requirement` | string | 本端点的 admission_requirement 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `aliases` | unspecified | 当前条目的可检索别名。 |
| `name` | object | 条目名称。 |
| `name.semantics` | string | 本端点的 semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `name.delivery` | string | 本端点的 delivery 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `index_not_applicable` | unspecified | 本端点的 index_not_applicable 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `coverage.complete` | string | 该字段所属范围的完整性；不与分页结束混同。 |
| `coverage.missing_cells` | string | 本端点的 missing_cells 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.not_applicable` | string | 本端点的 not_applicable 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.unknown_fields` | string | 本端点的 unknown_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing` | string | 当前计量合同及计费结果。 |
| `boundaries` | array | 本端点的 boundaries 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `example` | object | 本端点的 example 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `example.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `example.codes` | string | 本端点的 codes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `example.indicators` | string | 本端点的 indicators 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `runtime_native_admission.enabled` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `runtime_native_admission.registry_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `runtime_native_admission.field_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `runtime_native_admission.existing_asset_precedence` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `runtime_native_admission.fields[].field` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `runtime_native_admission.fields[].title` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `runtime_native_admission.fields[].asset_type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `runtime_native_admission.fields[].unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `runtime_native_admission.fields[].scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `runtime_native_admission.fields[].semantic_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `runtime_native_admission.fields[].evidence_class` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `runtime_native_admission.fields[].observed_at` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.price` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.close` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.pre_close` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.prev_close` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.preclose` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.prevclose` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.previous_close` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.previousclose` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.last_close` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.lastclose` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.chg` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.price_change` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.pct_chg` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.pctchg` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.pct_change` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.change_pct` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.vol` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.amt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.turn` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.turnover` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.turnoverrate` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.turnoverratio` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.turnover_rate` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.turnover_ratio` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.volume_ratio` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.volumeratio` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.换手率` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.证券简称` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.股票简称` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.简称` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.名称` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.最新价` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.昨收` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.昨收价` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.涨跌额` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.涨跌幅` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.成交量` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.成交额` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.今开` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.开盘价` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.最高` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.最高价` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.最低` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.最低价` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.activebuylargeamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.activebuysmallamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.pe_ttm` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.activesell_amt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.time` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.suspensionflag` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.totalcapital` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.iopv` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.upperlimit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.activebuymiddleamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.activebuy_amt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.pbr_lf` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.pb` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.tradetime` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.totalshares` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.vol_ratio` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.mv` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.activesellmainamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.activesellmiddleamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.activebuymainamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.activeselllargeamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.tradedate` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.downlimit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.tradestatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.activesellsmallamt` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.security_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.sec_name` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.secname` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.limit_up_price` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.limitup` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.limit_down_price` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.limitdown` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.lower_limit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.isst` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.is_st` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.board` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.market_cap` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.total_market_cap` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.total_mv` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.circ_mv` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.total_share` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.amount` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.amplitude` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.change` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.changeratio` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.high` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.latest` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.low` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.open` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `aliases.volume` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `temporal_contract_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.a_share_stock` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.a_share_stock.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.a_share_stock.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.a_share_stock.sharesPerUnit` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.a_share_stock.aggregation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.a_share_stock.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.a_share_stock.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.cn_etf` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.cn_etf.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.cn_etf.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.cn_etf.sharesPerUnit` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.cn_etf.aggregation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.cn_etf.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.cn_etf.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.index` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.index.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.index.scale` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.index.aggregation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.index.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.volume.byAssetType.index.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.a_share_stock` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.a_share_stock.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.a_share_stock.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.a_share_stock.aggregation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.a_share_stock.sameObservationSetAsVolume` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.a_share_stock.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.a_share_stock.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.cn_etf` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.cn_etf.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.cn_etf.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.cn_etf.aggregation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.cn_etf.sameObservationSetAsVolume` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.cn_etf.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.cn_etf.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.index` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.index.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.index.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.index.aggregation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.index.wholeMarketTurnover` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.index.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amount.byAssetType.index.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.changeRatio` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.changeRatio.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.changeRatio.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.changeRatio.example` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.changeRatio.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.changeRatio.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.turnoverRatio` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.turnoverRatio.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.turnoverRatio.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.turnoverRatio.example` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.turnoverRatio.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.turnoverRatio.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amplitude` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amplitude.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amplitude.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amplitude.example` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amplitude.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.amplitude.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.preClose` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.preClose.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.preClose.scale` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.preClose.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.preClose.exchangeLimitReferencePriceGuaranteed` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.preClose.corporateActionTreatment` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.preClose.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.preClose.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeDate` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeDate.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeDate.temporal` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeDate.temporal.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeDate.temporal.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeDate.temporal.dateBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeDate.temporal.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeDate.temporal.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeDate.temporal.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeDate.temporal.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeTime` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeTime.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeTime.temporal` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeTime.temporal.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeTime.temporal.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeTime.temporal.dateBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeTime.temporal.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeTime.temporal.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeTime.temporal.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeTime.temporal.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.time` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.time.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.time.notSemantics` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.time.temporal` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.time.temporal.type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.time.temporal.precision` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.time.temporal.dateBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.time.temporal.timezoneBasis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.time.temporal.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.time.temporal.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.time.temporal.usableAsInstant` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeStatus` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeStatus.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeStatus.enumContract` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeStatus.nullMeaning` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeStatus.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.tradeStatus.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.suspensionFlag` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.suspensionFlag.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.suspensionFlag.enumContract` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.suspensionFlag.booleanMappingAllowed` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.suspensionFlag.nullMeaning` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.suspensionFlag.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.suspensionFlag.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.upperLimit` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.upperLimit.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.upperLimit.applicability` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.upperLimit.updateRule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.upperLimit.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.upperLimit.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.downLimit` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.downLimit.semanticType` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.downLimit.applicability` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.downLimit.updateRule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.downLimit.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_metadata.downLimit.evidenceStatus` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.maxCodesPerRequest` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.limitScope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.recommendedBatching` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.recommendedBatching.starterOrSingleLane` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.recommendedBatching.otherPlans` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.cache` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.cache.activeMainlandAshareSeconds` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.cache.closedSessionSeconds` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.cache.meaning` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.refreshCommitment` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.retry` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.retry.retryableHeader` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.retry.retryAfterHeader` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.retry.bodyField` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.retry.rule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.heavyTask180Seconds` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.crossBatchSnapshot` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.crossBatchSnapshot.sharedSnapshotId` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.crossBatchSnapshot.sharedAsOf` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `operational_contract.crossBatchSnapshot.rule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.recommendedCapability` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.routeMode` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.exactDateParameters` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.exactDateParameters.as_of_policy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.exactDateParameters.strict_as_of` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.filter` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.filter.field` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.filter.op` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.pageLimit` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.markets` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.suspendedIncludedWhenNotFiltered` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.newListings` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.authority` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.failureRule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `security_universe.marketDailyMissingRowMeaning` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.mcpLargeResults` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.mcpLargeResults.outputModeRaw` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.mcpLargeResults.artifactDownloadUrl` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.mcpLargeResults.machineConsumerRecommendation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.missingValues` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.missingValues.value_not_delivered` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.missingValues.null` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.missingValues.zero` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.index` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.index.priceUnit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.index.volumeScope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.index.amountUnit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.index.amountScope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.minuteBars` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.minuteBars.timezone` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.minuteBars.barLabel` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.minuteBars.intervalEndpointRule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.minuteBars.finality` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.minuteBars.moneyFlowMinuteContractIsNotReusable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.l2Depth` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.l2Depth.quantityUnit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.l2Depth.timestampSemantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.l2Depth.zeroOrMissingLevelSemantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.l2Depth.cache` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.l2Depth.batchAndFrequency` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.marketDaily` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.marketDaily.omittedTradeDate` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.marketDaily.missingRow` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.financials` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.financials.latestMarket` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.financials.exactReportPeriod` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.financials.statements` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.financials.timeFields` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.shareCapital` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.shareCapital.strictHistoricalTurnover` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.shareCapital.currentSnapshotTotalShares` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `extended_boundaries.shareCapital.dailyHistoricalShareCapitalContract` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_resolution` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_resolution.phase` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_resolution.naming_rule` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_resolution.native_passthrough_enabled` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_resolution.native_admission_registry` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_resolution.unregistered_means` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_resolution.diagnostic_fields` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_resolution.identity_fields` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_resolution.ambiguous_fields` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `field_resolution.field_reference_url` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `supported_canonical_fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## request_planning_contract · 请求规划约束

可查询：True；字段数：26。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `active_routing_unchanged` | boolean | 本端点的 active_routing_unchanged 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `discovery_exported_at` | unspecified | 本端点的 discovery_exported_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `discovery_is_runtime_proof` | boolean | 本端点的 discovery_is_runtime_proof 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `discovery_record_count` | integer | 本端点的 discovery_record_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `discovery_unique_fields` | integer | 本端点的 discovery_unique_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `existing_asset_precedence` | boolean | 本端点的 existing_asset_precedence 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `mode` | unspecified | 本端点的 mode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `native_execution_enabled` | boolean | 本端点的 native_execution_enabled 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `paid_probe_budget_points` | integer | 本端点的 paid_probe_budget_points 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `published_tool_count` | integer | 本端点的 published_tool_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `realtime_contract_id` | string | 本端点的 realtime_contract_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `reference_url` | string | 本端点的 reference_url 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `registry_version` | string | 本端点的 registry_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rules` | object | 本端点的 rules 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rules.catalog_membership` | string | 本端点的 catalog_membership 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rules.unregistered_field` | string | 本端点的 unregistered_field 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rules.field_identity` | string | 本端点的 field_identity 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rules.charging` | string | 本端点的 charging 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rules.asset` | string | 本端点的 asset 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rules.compatibility` | string | 本端点的 compatibility 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rules.admission` | string | 本端点的 admission 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rules.fallback` | string | 本端点的 fallback 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `runtime_admission_registry` | unspecified | 本端点的 runtime_admission_registry 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `runtime_verified_native_fields` | integer | 本端点的 runtime_verified_native_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stage` | string | 本端点的 stage 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `tool_contract_version` | unspecified | 本端点的 tool_contract_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |

## catalog_topic_fields · 专题字段目录

可查询：True；字段数：13。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `has_more` | boolean | 当前筛选结果是否还有后续页；不证明数据资产覆盖完整。 |
| `limit` | unspecified | 当前页返回上限。 |
| `offset` | unspecified | 从 0 开始的记录偏移。 |
| `query` | unspecified | 本端点的 query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `results` | array | 匹配的目录条目。 |
| `results[].field_code` | unspecified | 字段字典中的精确字段标识。 |
| `results[].field_name` | unspecified | 字段中文名称。 |
| `results[].is_code_field` | unspecified | 是否为身份代码字段。 |
| `results[].ordinal` | unspecified | 字段展示顺序。 |
| `results[].template_slug` | unspecified | 专题模板稳定标识。 |
| `results[].updated_at` | unspecified | 此记录最近更新时间。 |
| `total` | integer | 当前筛选口径的数量；不代表全市场覆盖。 |
| `detail` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## catalog_tree · 分类目录树

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `channel` | unspecified | 本端点的 channel 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats` | object | 本端点的 stats 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats.indicator_rows` | integer | 本端点的 indicator_rows 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats.indicator_fields` | integer | 本端点的 indicator_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats.topic_fields` | integer | 本端点的 topic_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats.stock_codes` | integer | 本端点的 stock_codes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stats.curated_codegen` | integer | 本端点的 curated_codegen 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `groups` | array | 本端点的 groups 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `detail` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## indicators_search · 目录检索

可查询：True；字段数：34。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `query` | unspecified | 本端点的 query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `channel` | unspecified | 本端点的 channel 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `total` | integer | 当前筛选口径的数量；不代表全市场覆盖。 |
| `results` | unspecified | 匹配的目录条目。 |
| `results[].field_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].title_cn` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].title_en` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].modules` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].asset_types` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].param_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].cache_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].keywords` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.module` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.asset_type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.title_cn` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.title_en` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.abbreviation` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.idx_path` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.idx_frequency` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.data_type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.index_type` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.level` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.param_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.param_list` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.cache_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.cached_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.last_cached_at` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.usage` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.usage.macro` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.usage.macro.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.usage.macro.query` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.usage.macro.codes` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].entry.usage.note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## indicator_detail · FFD {field_code} 查询

可查询：True；字段数：8。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `field_code` | unspecified | 字段字典中的精确字段标识。 |
| `channel` | string | 本端点的 channel 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `total` | integer | 当前筛选口径的数量；不代表全市场覆盖。 |
| `entries` | array | 本端点的 entries 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entries[].frequency` | unspecified | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entries[].semantic_contract` | object | 本端点的 semantic_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `entries[].unit` | unspecified | 当前字段或序列单位。 |
| `detail` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## indicator_preview · FFD preview 查询

可查询：True；字段数：19。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `field_code` | unspecified | 字段字典中的精确字段标识。 |
| `resolved_field_code` | unspecified | 本端点的 resolved_field_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `stock_code` | unspecified | 完整证券代码。 |
| `interval` | unspecified | 本端点的 interval 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `window` | unspecified | 本端点的 window 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `unit` | string | 当前字段或序列单位。 |
| `columns` | array | 本次输出的列定义。 |
| `rows` | array | 逐条观察记录。 |
| `rows[].time` | string | 观察时间，具体时区依合同。 |
| `rows[].ts_code` | unspecified | 本端点的 ts_code 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rows[].interval` | unspecified | 本端点的 interval 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rows[].window` | unspecified | 本端点的 window 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rows[].value` | unspecified | 本端点的 value 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `rows[].unit` | unspecified | 当前字段或序列单位。 |
| `row_count` | integer | 当前返回记录数。 |
| `source` | string | 公开来源类别或发布机构，含义依子模式。 |
| `billable` | boolean | 本端点的 billable 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `note` | string | 本端点的 note 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `detail` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## stocks_search · 目录检索

可查询：True；字段数：9。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `match_type` | string | 本端点的 match_type 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `query` | unspecified | 本端点的 query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `results` | array | 匹配的目录条目。 |
| `results[].stock_code` | unspecified | 完整证券代码。 |
| `total` | integer | 当前筛选口径的数量；不代表全市场覆盖。 |
| `results[].code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].exchange` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].name_cn` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `results[].pinyin_abbr` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## get_api_entitlement · 查询当前 API Key 的套餐、额度池与有效加量权益

可查询：True；字段数：125。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.active_grant_tiers` | array | 本端点的 active_grant_tiers 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.balance` | integer | 本端点的 balance 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `data.base_plan_tier` | string | 本端点的 base_plan_tier 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.billing` | object | 当前计量合同及计费结果。 |
| `data.billing.charged` | boolean | 本端点的 charged 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.billing.charged_points` | integer | 本次客户计费点数。 |
| `data.billing.data_request_issued` | boolean | 本端点的 data_request_issued 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.effective_plan_tier` | string | 本端点的 effective_plan_tier 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.entitlement_batches` | array | 本端点的 entitlement_batches 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.entitlement_batches[].expires_at` | unspecified | 本端点的 expires_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.entitlement_batches[].label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.entitlement_batches[].plan_tier` | unspecified | 本端点的 plan_tier 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.entitlement_batches[].pools` | object | 本端点的 pools 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.entitlement_batches[].pools.research_download` | object | 本端点的 research_download 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.entitlement_batches[].pools.research_download.limit` | integer | 当前页返回上限。 |
| `data.entitlement_batches[].pools.research_download.used` | integer | 本端点的 used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.entitlement_batches[].pools.research_download.remaining` | unspecified | 本端点的 remaining 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.entitlement_batches[].product` | string | 本端点的 product 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.entitlement_batches[].source` | unspecified | 公开来源类别或发布机构，含义依子模式。 |
| `data.entitlement_batches[].starts_at` | unspecified | 本端点的 starts_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.entitlement_batches[].type` | string | 本端点的 type 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.expire_date` | unspecified | 本端点的 expire_date 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.grant_expires_at` | unspecified | 本端点的 grant_expires_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.is_active` | boolean | 本端点的 is_active 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.legacy_balance_scope` | string | 本端点的 legacy_balance_scope 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.plan` | string | 本端点的 plan 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.plan_name` | string | 本端点的 plan_name 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.plan_tier` | string | 本端点的 plan_tier 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools` | object | 本端点的 pools 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.edb` | object | 本端点的 edb 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.edb.label` | unspecified | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.edb.limit` | unspecified | 当前页返回上限。 |
| `data.pools.edb.used` | unspecified | 本端点的 used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.edb.base_limit` | integer | 本端点的 base_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.edb.base_used` | integer | 本端点的 base_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.edb.grant_limit` | integer | 本端点的 grant_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.edb.grant_used` | integer | 本端点的 grant_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.fundamental` | object | 本端点的 fundamental 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.fundamental.label` | unspecified | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.fundamental.limit` | unspecified | 当前页返回上限。 |
| `data.pools.fundamental.used` | unspecified | 本端点的 used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.fundamental.base_limit` | integer | 本端点的 base_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.fundamental.base_used` | integer | 本端点的 base_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.fundamental.grant_limit` | integer | 本端点的 grant_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.fundamental.grant_used` | integer | 本端点的 grant_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.market` | object | 本端点的 market 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.market.label` | unspecified | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.market.limit` | unspecified | 当前页返回上限。 |
| `data.pools.market.used` | unspecified | 本端点的 used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.market.base_limit` | integer | 本端点的 base_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.market.base_used` | integer | 本端点的 base_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.market.grant_limit` | integer | 本端点的 grant_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.market.grant_used` | integer | 本端点的 grant_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.notice` | object | 本端点的 notice 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.notice.label` | unspecified | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.notice.limit` | unspecified | 当前页返回上限。 |
| `data.pools.notice.used` | unspecified | 本端点的 used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.notice.base_limit` | integer | 本端点的 base_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.notice.base_used` | integer | 本端点的 base_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.notice.grant_limit` | integer | 本端点的 grant_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.notice.grant_used` | integer | 本端点的 grant_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.notice_download` | object | 本端点的 notice_download 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.notice_download.label` | unspecified | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.notice_download.limit` | unspecified | 当前页返回上限。 |
| `data.pools.notice_download.used` | unspecified | 本端点的 used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.notice_download.base_limit` | integer | 本端点的 base_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.notice_download.base_used` | integer | 本端点的 base_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.notice_download.grant_limit` | integer | 本端点的 grant_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.notice_download.grant_used` | integer | 本端点的 grant_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download` | object | 本端点的 research_download 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.addon_limit` | integer | 本端点的 addon_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.addon_remaining` | unspecified | 本端点的 addon_remaining 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.addon_used` | integer | 本端点的 addon_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.base_limit` | integer | 本端点的 base_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.base_used` | integer | 本端点的 base_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.daily_limit` | unspecified | 本端点的 daily_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.daily_remaining` | unspecified | 本端点的 daily_remaining 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.daily_used` | integer | 本端点的 daily_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.display_order` | integer | 本端点的 display_order 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.group` | unspecified | 本端点的 group 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.label` | unspecified | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.limit` | unspecified | 当前页返回上限。 |
| `data.pools.research_download.pct` | integer | 本端点的 pct 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.period_end` | unspecified | 本端点的 period_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.period_start` | unspecified | 本端点的 period_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.plan_label` | unspecified | 本端点的 plan_label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.plan_tier` | unspecified | 本端点的 plan_tier 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.provisioned` | boolean | 本端点的 provisioned 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.remaining` | unspecified | 本端点的 remaining 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.subscription_expire` | unspecified | 本端点的 subscription_expire 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.research_download.unit` | unspecified | 当前字段或序列单位。 |
| `data.pools.research_download.used` | unspecified | 本端点的 used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.special` | object | 本端点的 special 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.special.label` | unspecified | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.special.limit` | unspecified | 当前页返回上限。 |
| `data.pools.special.used` | unspecified | 本端点的 used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.special.base_limit` | integer | 本端点的 base_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.special.base_used` | integer | 本端点的 base_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.special.grant_limit` | integer | 本端点的 grant_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.pools.special.grant_used` | integer | 本端点的 grant_used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.queried_at` | string | 本端点的 queried_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.schema_version` | string | 本端点的 schema_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.scope` | string | 本端点的 scope 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.source` | unspecified | 公开来源类别或发布机构，含义依子模式。 |
| `data.source_label` | string | 本端点的 source_label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.subscription` | object | 本端点的 subscription 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.subscription.base_plan_tier` | string | 本端点的 base_plan_tier 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.subscription.effective_plan_tier` | string | 本端点的 effective_plan_tier 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.subscription.active_grant_tiers` | array | 本端点的 active_grant_tiers 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.subscription.concurrent_limit` | unspecified | 本端点的 concurrent_limit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.subscription.period_start` | unspecified | 本端点的 period_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.subscription.period_end` | unspecified | 本端点的 period_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.subscription.expires_at` | unspecified | 本端点的 expires_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.subscription_expire` | unspecified | 本端点的 subscription_expire 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary` | object | 本次数据范围与观察口径摘要。 |
| `data.summary.has_usable_data_api_quota` | unspecified | 本端点的 has_usable_data_api_quota 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.has_usable_research_quota` | boolean | 本端点的 has_usable_research_quota 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.pool_count` | integer | 本端点的 pool_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.active_addon_batch_count` | integer | 本端点的 active_addon_batch_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.summary.by_unit` | object | 本端点的 by_unit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data.total` | integer | 当前筛选口径的数量；不代表全市场覆盖。 |
| `data.used` | unspecified | 本端点的 used 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |

## ffd_adjustment_factor_events · A股累计复权因子变更事件

可查询：True；字段数：64。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `items` | array | 逐条记录或目录条目。 |
| `items[].securityCode` | unspecified | 本端点的 securityCode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].effectiveDate` | unspecified | 本端点的 effectiveDate 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].cumulativeFactor` | unspecified | 本端点的 cumulativeFactor 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].cumulativeFactorText` | unspecified | 本端点的 cumulativeFactorText 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].recordType` | unspecified | 本端点的 recordType 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revisionId` | string | 本端点的 revisionId 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revisionNo` | integer | 本端点的 revisionNo 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].supersedesRevisionId` | unspecified | 本端点的 supersedesRevisionId 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].revisionKind` | unspecified | 本端点的 revisionKind 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].observedAt` | unspecified | 本端点的 observedAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].sourceUpdatedAt` | unspecified | 本端点的 sourceUpdatedAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `items[].datasetVersion` | unspecified | 数据集版本。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `coverage.status` | string | 所属数据、任务或交付对象的状态。 |
| `coverage.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `coverage.requestedCodes` | integer | 本端点的 requestedCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.coveredCodes` | unspecified | 本端点的 coveredCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.completeCodes` | unspecified | 本端点的 completeCodes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.perSecurity` | array | 本端点的 perSecurity 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.perSecurity[].anchorAvailable` | boolean | 本端点的 anchorAvailable 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.perSecurity[].complete` | boolean | 该字段所属范围的完整性；不与分页结束混同。 |
| `coverage.perSecurity[].completeNoChange` | unspecified | 本端点的 completeNoChange 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.perSecurity[].completeThrough` | unspecified | 本端点的 completeThrough 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.perSecurity[].eventCountInDataset` | integer | 本端点的 eventCountInDataset 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.perSecurity[].missingReason` | unspecified | 本端点的 missingReason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.perSecurity[].securityCode` | unspecified | 本端点的 securityCode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.perSecurity[].sourceCoverageEnd` | unspecified | 本端点的 sourceCoverageEnd 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.perSecurity[].sourceCoverageStart` | unspecified | 本端点的 sourceCoverageStart 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.perSecurity[].sourceObservationCount` | integer | 本端点的 sourceObservationCount 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.perSecurity[].status` | string | 所属数据、任务或交付对象的状态。 |
| `coverage.perSecurity[].verifiedCoverageStart` | unspecified | 本端点的 verifiedCoverageStart 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.emptyResultMeaning` | string | 本端点的 emptyResultMeaning 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `dataset` | object | 数据集版本、定义和发布状态。 |
| `dataset.datasetVersion` | string | 数据集版本。 |
| `dataset.schemaVersion` | unspecified | 数据结构版本。 |
| `dataset.definitionVersion` | unspecified | 数据定义版本。 |
| `dataset.status` | unspecified | 所属数据、任务或交付对象的状态。 |
| `dataset.complete` | boolean | 该字段所属范围的完整性；不与分页结束混同。 |
| `dataset.coverageStart` | unspecified | 本端点的 coverageStart 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `dataset.coverageEnd` | unspecified | 本端点的 coverageEnd 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `dataset.createdAt` | unspecified | 本端点的 createdAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `dataset.publishedAt` | unspecified | 本端点的 publishedAt 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `calculation` | object | 本端点的 calculation 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `calculation.formula` | unspecified | 本端点的 formula 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `calculation.baselinePolicy` | unspecified | 本端点的 baselinePolicy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `calculation.factorInvariantWithinDatasetVersion` | boolean | 本端点的 factorInvariantWithinDatasetVersion 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `calculation.queryEndDateDoesNotRebaseFactor` | boolean | 本端点的 queryEndDateDoesNotRebaseFactor 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incremental` | object | 本端点的 incremental 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incremental.changedAfter` | unspecified | 本端点的 changedAfter 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `incremental.tracksNewAndRevisedRecords` | boolean | 本端点的 tracksNewAndRevisedRecords 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.charged_points` | integer | 本次客户计费点数。 |
| `meta.charge_unit` | string | 本端点的 charge_unit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.charge_pool` | string | 本端点的 charge_pool 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.charge_pool_label` | string | 本端点的 charge_pool_label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.delivered_records` | integer | 本端点的 delivered_records 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.billable_records` | integer | 本端点的 billable_records 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.partial_response_free` | boolean | 本端点的 partial_response_free 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.partial_billing_accepted` | boolean | 本端点的 partial_billing_accepted 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.factor_text_encoding` | string | 本端点的 factor_text_encoding 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.upstream_called` | boolean | 是否发生当次外部数据请求。 |
| `meta.delivery_mode` | string | 本端点的 delivery_mode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |

## ffd_money_flow_minute · 分钟分档资金流

可查询：True；字段数：103。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `access` | object | 本端点的 access 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `access.rest` | unspecified | 本端点的 rest 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `access.catalog` | unspecified | 本端点的 catalog 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `access.mcp` | string | 本端点的 mcp 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `access.sdk` | array | 本端点的 sdk 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `access.sdk_version` | string | 本端点的 sdk_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `amount_unit` | unspecified | 本端点的 amount_unit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `billing` | object | 当前计量合同及计费结果。 |
| `billing.basis` | string | 本端点的 basis 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.cache_delivery_not_automatically_free` | boolean | 本端点的 cache_delivery_not_automatically_free 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.catalog_points` | integer | 本端点的 catalog_points 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.charged_points` | integer | 本次客户计费点数。 |
| `billing.derived_additional_points` | integer | 本端点的 derived_additional_points 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.native_fields_per_bucket` | integer | 本端点的 native_fields_per_bucket 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.partial_billing_requires` | string | 本端点的 partial_billing_requires 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.pool` | string | 本端点的 pool 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.requested_native_fields` | integer | 本端点的 requested_native_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.strict_incomplete_points` | integer | 本端点的 strict_incomplete_points 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `classification_threshold_status` | string | 本端点的 classification_threshold_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `contract` | unspecified | 本端点的 contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `coverage.complete` | boolean | 该字段所属范围的完整性；不与分页结束混同。 |
| `coverage.policy` | unspecified | 本端点的 policy 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.codes` | array | 本端点的 codes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.codes[].code` | unspecified | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `coverage.codes[].expected_bar_count` | integer | 本端点的 expected_bar_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.codes[].returned_bar_count` | unspecified | 本端点的 returned_bar_count 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.codes[].complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `coverage.codes[].missing_times` | unspecified | 本端点的 missing_times 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.codes[].missing_fields` | array | 本次缺失字段。 |
| `coverage.codes[].missing_reason` | unspecified | 本端点的 missing_reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.four_bucket_complete` | boolean | 本端点的 four_bucket_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.small_status` | string | 本端点的 small_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.no_trade_proof` | boolean | 本端点的 no_trade_proof 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `coverage.historical_coverage_guaranteed` | boolean | 本端点的 historical_coverage_guaranteed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `currency` | unspecified | 本端点的 currency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data` | object | 该请求子模式的业务数据。 |
| `data.rows` | unspecified | 逐条观察记录。 |
| `definition_id` | string | 稳定定义标识。 |
| `fields` | array | 本端点的 fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `fields[].bucket` | unspecified | 本端点的 bucket 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `fields[].bucket_label` | unspecified | 本端点的 bucket_label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `fields[].kind` | string | 本端点的 kind 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `fields[].name` | string | 条目名称。 |
| `fields[].side` | unspecified | 本端点的 side 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `fields[].type` | string | 本端点的 type 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `four_bucket_complete` | boolean | 本端点的 four_bucket_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness` | object | 本端点的 freshness 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.timezone` | string | 本端点的 timezone 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.requested_mode` | unspecified | 本端点的 requested_mode 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.effective_start` | unspecified | 本端点的 effective_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.effective_end` | unspecified | 本端点的 effective_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.complete_bar_cutoff` | string | 本端点的 complete_bar_cutoff 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.latest_observation` | unspecified | 本端点的 latest_observation 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.fetched_at` | string | 本端点的 fetched_at 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.latency_sla_verified` | boolean | 本端点的 latency_sla_verified 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.revision_locked` | boolean | 本端点的 revision_locked 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `freshness.polling_interval_seconds` | integer | 本端点的 polling_interval_seconds 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `intervals` | array | 本端点的 intervals 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `max_codes` | integer | 本端点的 max_codes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `max_points` | integer | 本端点的 max_points 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta` | object | 请求、计费、时效与执行元信息。 |
| `meta.template` | string | 本端点的 template 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_query` | string | 本端点的 template_query 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `meta.template_params` | object | 本端点的 template_params 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `request_id` | string | 请求追踪标识。 |
| `scale` | integer | 本端点的 scale 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `schema_version` | string | 本端点的 schema_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `status` | string | 所属数据、任务或交付对象的状态。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `summary.buckets` | unspecified | 本端点的 buckets 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `summary.function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `summary.interval` | unspecified | 本端点的 interval 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `summary.not_cumulative` | boolean | 本端点的 not_cumulative 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `summary.row_count` | integer | 当前返回记录数。 |
| `summary.value_type` | string | 本端点的 value_type 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `supported_markets` | array | 本端点的 supported_markets 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract` | object | 本端点的 time_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.timezone` | string | 本端点的 timezone 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.timestamp` | string | 本端点的 timestamp 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.range_bounds` | string | 本端点的 range_bounds 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.continuous_sessions` | array | 本端点的 continuous_sessions 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.latest_settlement_delay_seconds` | integer | 本端点的 latest_settlement_delay_seconds 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.polling_interval_seconds` | integer | 本端点的 polling_interval_seconds 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.revision_locked` | boolean | 本端点的 revision_locked 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.latency_sla_verified` | boolean | 本端点的 latency_sla_verified 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `unavailable_fields` | array | 本端点的 unavailable_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `unavailable_fields[].bucket` | string | 本端点的 bucket 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `unavailable_fields[].reason` | string | 本端点的 reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `unavailable_fields[].fallback_allowed` | boolean | 本端点的 fallback_allowed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `warnings` | array | 缺口或使用限制说明。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.charged_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.unavailable_fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.upstream_called` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## rest_ffd_money_flow_minute · 分钟分档资金流

可查询：True；字段数：50。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `definition_id` | string | 稳定定义标识。 |
| `schema_version` | string | 本端点的 schema_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `status` | string | 所属数据、任务或交付对象的状态。 |
| `supported_markets` | array | 本端点的 supported_markets 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `intervals` | array | 本端点的 intervals 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `max_codes` | integer | 本端点的 max_codes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `max_points` | integer | 本端点的 max_points 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `amount_unit` | unspecified | 本端点的 amount_unit 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `currency` | unspecified | 本端点的 currency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `scale` | integer | 本端点的 scale 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `classification_threshold_status` | string | 本端点的 classification_threshold_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `four_bucket_complete` | boolean | 本端点的 four_bucket_complete 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `unavailable_fields` | array | 本端点的 unavailable_fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `unavailable_fields[].bucket` | string | 本端点的 bucket 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `unavailable_fields[].reason` | string | 本端点的 reason 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `unavailable_fields[].fallback_allowed` | boolean | 本端点的 fallback_allowed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `fields` | array | 本端点的 fields 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `fields[].bucket` | unspecified | 本端点的 bucket 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `fields[].bucket_label` | unspecified | 本端点的 bucket_label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `fields[].kind` | string | 本端点的 kind 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `fields[].name` | string | 条目名称。 |
| `fields[].side` | unspecified | 本端点的 side 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `fields[].type` | string | 本端点的 type 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `warnings` | array | 缺口或使用限制说明。 |
| `time_contract` | object | 本端点的 time_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.timezone` | string | 本端点的 timezone 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.timestamp` | string | 本端点的 timestamp 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.range_bounds` | string | 本端点的 range_bounds 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.continuous_sessions` | array | 本端点的 continuous_sessions 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.latest_settlement_delay_seconds` | integer | 本端点的 latest_settlement_delay_seconds 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.polling_interval_seconds` | integer | 本端点的 polling_interval_seconds 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.revision_locked` | boolean | 本端点的 revision_locked 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `time_contract.latency_sla_verified` | boolean | 本端点的 latency_sla_verified 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing` | object | 当前计量合同及计费结果。 |
| `billing.pool` | string | 本端点的 pool 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.basis` | string | 本端点的 basis 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.native_fields_per_bucket` | integer | 本端点的 native_fields_per_bucket 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.derived_additional_points` | integer | 本端点的 derived_additional_points 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.catalog_points` | integer | 本端点的 catalog_points 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.strict_incomplete_points` | integer | 本端点的 strict_incomplete_points 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.partial_billing_requires` | string | 本端点的 partial_billing_requires 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `billing.cache_delivery_not_automatically_free` | boolean | 本端点的 cache_delivery_not_automatically_free 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `access` | object | 本端点的 access 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `access.rest` | unspecified | 本端点的 rest 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `access.catalog` | unspecified | 本端点的 catalog 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `access.mcp` | string | 本端点的 mcp 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `access.sdk` | array | 本端点的 sdk 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `access.sdk_version` | string | 本端点的 sdk_version 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |

## ffd_topic_dictionary · 专题参数字典

可查询：True；字段数：31。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `status` | string | 所属数据、任务或交付对象的状态。 |
| `version` | unspecified | 分类体系或目录版本。 |
| `total` | integer | 当前筛选口径的数量；不代表全市场覆盖。 |
| `offset` | unspecified | 从 0 开始的记录偏移。 |
| `limit` | unspecified | 当前页返回上限。 |
| `has_more` | boolean | 当前筛选结果是否还有后续页；不证明数据资产覆盖完整。 |
| `report_count` | unspecified | 报表数量。 |
| `variant_count` | unspecified | 参数模板数量。 |
| `reports` | array | 专题报表目录。 |
| `reports[].report_id` | unspecified | 本端点的 report_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `reports[].native_report_id` | unspecified | 本端点的 native_report_id 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `reports[].title` | unspecified | 本端点的 title 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `reports[].variant_count` | integer | 参数模板数量。 |
| `reports[].execution_contract` | unspecified | 本端点的 execution_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `reports[].dictionary_url` | unspecified | 本端点的 dictionary_url 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `reports[].access_methods` | array | 本端点的 access_methods 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `reports[].mcp_tool` | string | 本端点的 mcp_tool 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `reports[].rest_endpoint` | string | 本端点的 rest_endpoint 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `reports[].function` | string | 本端点的 function 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `data_charge_status` | string | 本次数据计费状态。 |
| `upstream_called` | boolean | 是否发生当次外部数据请求。 |
| `contract_notes` | unspecified | 本端点的 contract_notes 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `reports[].execution_contract.mapping_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reports[].execution_contract.status_label` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reports[].execution_contract.official_grant_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reports[].execution_contract.quota_scope_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reports[].execution_contract.availability_note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reports[].execution_contract.uniform_gateway_entry` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reports[].execution_contract.all_parameters_live_verified` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reports[].execution_contract.not_callable_reason` | null | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## a_share_daily · 统一查询 / a_share_daily

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## a_share_valuation · 统一查询 / a_share_valuation

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## announcement · 统一查询 / announcement

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## basic · 统一查询 / basic

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## basic_data · 统一查询 / basic_data

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## breadth · 统一查询 / breadth

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## date_offset · 统一查询 / date_offset

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## date_query · 统一查询 / date_query

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## date_series · 统一查询 / date_series

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## edb · 统一查询 / edb

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## ffd_code_convert · 统一查询 / ffd_code_convert

可查询：True；字段数：49。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |
| `data.seccode` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.code` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.600000.SH` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.600000.SH.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.300033.SZ` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.300033.SZ.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.aggregation_policy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.reference_data` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.billing_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.coverage_note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## ffd_date_count · 统一查询 / ffd_date_count

可查询：True；字段数：47。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |
| `data.count` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.reference_data` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.billing_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.coverage_note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.result_semantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## ffd_field_validate · 统一查询 / ffd_field_validate

可查询：True；字段数：50。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |
| `data.CODE` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.INDEX` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.INDICATOR` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.reference_data` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.billing_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.coverage_note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.result_semantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.validity_confirmed` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## ffd_fund_realtime_valuation · 统一查询 / ffd_fund_realtime_valuation

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## ffd_index_valuation · 统一查询 / ffd_index_valuation

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## ffd_macro_dictionary · 统一查询 / ffd_macro_dictionary

可查询：True；字段数：69。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |
| `data.NAME` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.UNIT` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.time` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.code` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.source_name` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range.start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range.end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.EMM00087117` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.EMM00087117.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.EMM00087117.date_range` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.EMM00087117.date_range.start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.EMM00087117.date_range.end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.reference_data` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.billing_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.coverage_note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.result_semantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.field_aliases` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.field_aliases.SOURCE` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.frequency_codes` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.frequency_codes.1` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.frequency_codes.2` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.frequency_codes.3` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.frequency_codes.4` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.frequency_codes.5` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.frequency_codes.6` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.frequency_codes.7` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.frequency_codes.8` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.frequency_codes.9` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## ffd_market_anomalies · 统一查询 / ffd_market_anomalies

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## ffd_market_breadth · 统一查询 / ffd_market_breadth

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## ffd_market_daily · 统一查询 / ffd_market_daily

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## ffd_market_valuation · 统一查询 / ffd_market_valuation

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## ffd_sector_snapshot · 统一查询 / ffd_sector_snapshot

可查询：True；字段数：57。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |
| `data.time` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.code` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.SECTORCOUNT` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range.start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range.end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.B_001004` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.B_001004.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.B_001004.date_range` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.B_001004.date_range.start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.B_001004.date_range.end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.reference_data` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.billing_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.coverage_note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.requested_date` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.native_observation_dates` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.historical_coverage_confirmed` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## ffd_security_validate · 统一查询 / ffd_security_validate

可查询：True；字段数：50。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |
| `data.T/F` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.CODE` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.INDEX` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.FULLCODES` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.reference_data` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.billing_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.coverage_note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.result_semantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## ffd_structured_stock_screen · 统一查询 / ffd_structured_stock_screen

可查询：True；字段数：48。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |
| `data.data` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.definition_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.reference_data` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.billing_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.coverage_note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.result_semantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.unit` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `reference_contract.note` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## full_a_valuation · 统一查询 / full_a_valuation

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## full_market_daily · 统一查询 / full_market_daily

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## fundamentals · 统一查询 / fundamentals

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## historical_data · 统一查询 / historical_data

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## historical_quote · 统一查询 / historical_quote

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## historical_security_master · 统一查询 / historical_security_master

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## history · 统一查询 / history

可查询：True；字段数：99。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |
| `data.time` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.code` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.close` | array | 收盘价；具体证券/市场是否提供、单位及价格定义按字典与响应，不补缺失。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range.start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range.end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.600519.SH` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.600519.SH.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.600519.SH.date_range` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.600519.SH.date_range.start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.600519.SH.date_range.end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.600519.SH.close_change` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.600519.SH.close_change.start` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.600519.SH.close_change.end` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.600519.SH.close_change.pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.close_change` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.close_change.start` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.close_change.end` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.close_change.pct` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `adjustment_execution` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `adjustment_execution.requested` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `adjustment_execution.requested_raw` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `adjustment_execution.effective` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `adjustment_execution.supported_standard_modes` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `adjustment_execution.market_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `adjustment_execution.conversion_or_recalculation_by_ffd` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `adjustment_execution.verification_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.coverage_policy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.partial` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.requested_codes` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.accepted_codes` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.excluded_codes` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.requested_fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.returned_row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.complete_row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.available_row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.excluded_row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.missing_cell_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.missing_cells` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.missing_cells_truncated` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.shard_errors` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.available_cell_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.delivered_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.discarded_valid_cells` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.billing_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.identity_proof` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.parent_request_single_settlement` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.upstream_lease_ids` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.cache_status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.customer_billed_points` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.customer_multiplier` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.open` | array | 开盘价；具体证券/市场是否提供、单位及价格定义按字典与响应，不补缺失。 |
| `data.high` | array | 最高价；具体证券/市场是否提供、单位及价格定义按字典与响应，不补缺失。 |
| `data.low` | array | 最低价；具体证券/市场是否提供、单位及价格定义按字典与响应，不补缺失。 |
| `data.volume` | array | 成交量；具体证券/市场是否提供、单位及价格定义按字典与响应，不补缺失。 |
| `data.amt` | array | 成交额；具体证券/市场是否提供、单位及价格定义按字典与响应，不补缺失。 |
| `data.pct_chg` | array | 涨跌幅；具体证券/市场是否提供、单位及价格定义按字典与响应，不补缺失。 |
| `data.open_interest` | array | 期货持仓量；具体证券/市场是否提供、单位及价格定义按字典与响应，不补缺失。 |

## history_data · 统一查询 / history_data

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## index_pepb · 统一查询 / index_pepb

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## index_valuation · 统一查询 / index_valuation

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## intraday · 统一查询 / intraday

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## intraday_snapshot · 统一查询 / intraday_snapshot

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## macro · 统一查询 / macro

可查询：True；字段数：41。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |
| `data.id` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.time` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.value` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range.start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.date_range.end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.date_range` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.date_range.start` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.date_range.end` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## market_anomalies · 统一查询 / market_anomalies

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## market_breadth · 统一查询 / market_breadth

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## market_daily · 统一查询 / market_daily

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## market_valuation · 统一查询 / market_valuation

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## market_width · 统一查询 / market_width

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## minute · 统一查询 / minute

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## quote · 统一查询 / quote

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## realtime · 统一查询 / realtime

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## realtime_quote · 统一查询 / realtime_quote

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## report · 统一查询 / report

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## screen · 统一查询 / screen

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## sector_anomalies · 统一查询 / sector_anomalies

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## selection · 统一查询 / selection

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## series · 统一查询 / series

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## snapshot · 统一查询 / snapshot

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## snapshot_intraday · 统一查询 / snapshot_intraday

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## special · 统一查询 / special

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## special_data · 统一查询 / special_data

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## stock_anomalies · 统一查询 / stock_anomalies

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## stock_list · 统一查询 / stock_list

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## thematic_report · 统一查询 / thematic_report

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## theme_anomalies · 统一查询 / theme_anomalies

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |

## topic_report · 统一查询 / topic_report

可查询：True；字段数：80。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |
| `data.REPORTDATE` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.MONETARYFUND` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.columns` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.data_freshness` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.quota_used` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.function` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `summary.series_summaries.series.row_count` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.report_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.title` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.variant_id` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.dictionary_version` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.requested_params` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.requested_fields` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_selection` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.REPORTDATE` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.MONETARYFUND` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.native_units_preserved` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.date_semantics` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.status` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.complete` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.returned_rows` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.completeness_basis` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `coverage.client_side_truncated` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail` | object | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.code` | number | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.message` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.error_code` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.action_hint` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retryable` | boolean | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.retry_strategy` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `detail.failure_scope` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.SECUCODE` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.ENDDATE` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.RANK` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.HOLDERNAME` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.HOLDNUM` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.HOLDRATIO` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.SHARESTYPE` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.HOLDERNATURE` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.REPORTTYPE` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `data.NOTICEDATE` | array | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.SECUCODE` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.ENDDATE` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.RANK` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.HOLDERNAME` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.HOLDNUM` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.HOLDRATIO` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.SHARESTYPE` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.HOLDERNATURE` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.REPORTTYPE` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |
| `dataset.field_definitions.NOTICEDATE` | string | 该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。 |

## trade_calendar · 统一查询 / trade_calendar

可查询：True；字段数：23。

| 字段 | 类型 | 含义 / 单位 |
| --- | --- | --- |
| `code` | integer | FFD 结果代码；还须检查交付状态及覆盖，不能只判断等于 200。 |
| `data` | unspecified | 该请求子模式的业务数据。 |
| `summary` | object | 本次数据范围与观察口径摘要。 |
| `coverage` | object | 请求范围覆盖、完整性和缺口。 |
| `quota_used` | integer | 本次客户数据额度计量，不代表账号累计消耗。 |
| `balance_remaining` | integer | 对应客户额度余额，单位随额度池。 |
| `reference_contract` | object | 参考数据子模式定义。 |
| `series_contract` | object | 本端点的 series_contract 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.definition_id` | string | 稳定定义标识。 |
| `series_contract.version` | string | 分类体系或目录版本。 |
| `series_contract.label` | string | 本端点的 label 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.frequency` | string | 本端点的 frequency 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.unit` | ['string', 'null'] | 当前字段或序列单位。 |
| `series_contract.unit_status` | string | 本端点的 unit_status 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.publisher` | string | 本端点的 publisher 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_start` | unspecified | 本端点的 requested_start 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.requested_end` | unspecified | 本端点的 requested_end 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.date_semantics` | string | 本端点的 date_semantics 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.revision_history_available` | unspecified | 本端点的 revision_history_available 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.pit_claimed` | unspecified | 本端点的 pit_claimed 业务字段；枚举、单位或动态列依字段字典，不推定跨能力同义。 |
| `series_contract.complete` | unspecified | 该字段所属范围的完整性；不与分页结束混同。 |
| `series_contract.coverage_note` | string | 参考结果适用范围与限制。 |
| `data_freshness` | string | 本次交付时效。 |
