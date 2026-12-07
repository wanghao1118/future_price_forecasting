"""Monthly and quarterly AU strategy inputs, preserving their native grain."""

import calendar
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
import json
from zoneinfo import ZoneInfo


START = '2020-01-01'
SOURCES = {
    'cn_gold': dict(name='黄金储备:月', type=3, frequency='monthly', unit='万盎司', kind='level',
        units={'盎司': '0.0001', '万盎司': '1'}, label='中国央行黄金储备', minimum=0),
    'epu': dict(name='经济政策不确定指数:新闻指数:美国:月', type=2, frequency='monthly', unit='点', kind='index',
        units={'-': '1'}, label='美国 EPU 新闻指数', minimum=0),
    'housing': dict(name='70个大中城市新建商品住宅价格指数:当期同比:月(%)', type=1, frequency='monthly', unit='%', kind='percentage',
        units={'%': '1'}, label='70城新建商品住宅价格同比'),
    'cofer': dict(name='COFER_USD_SHARE', type=None, frequency='quarterly', unit='%', kind='percentage',
        units={'%': '1'}, label='美元外储占比（COFER）', minimum=0, maximum=100),
    'gold_share': dict(name='官方黄金储备(以百万美元计)占总储备比重:全球:季(%)', type=1, frequency='quarterly', unit='%', kind='percentage',
        units={'%': '1'}, label='全球央行黄金占总储备比重', minimum=0, maximum=100),
    'm2': dict(name='广义货币供应量M2:美国:季调:月', type=2, frequency='monthly', unit='十亿美元', kind='level',
        units={'十亿美元': '1'}, label='美国 M2（季调月值）', minimum=0),
    'gdp': dict(name='GDP:现价:美国:按年率季调:当期值:季', type=2, frequency='quarterly', unit='十亿美元', kind='level',
        units={'十亿美元': '1'}, label='美国名义 GDP（季调年率）', minimum=0),
    'central_banks': dict(name='需求量:黄金:各国央行和其他机构:全球:当期值:季(吨)', type=1, frequency='quarterly', unit='吨', kind='level',
        units={'吨': '1'}, label='全球央行及其他机构净需求'),
    'etf': dict(name='需求量:黄金:投资:黄金ETFs及类似产品:全球:当期值:季(吨)', type=1, frequency='quarterly', unit='吨', kind='level',
        units={'吨': '1'}, label='全球黄金 ETF 净需求'),
    'bars_coins': dict(name='需求量:黄金:投资:金条和金币:全球:当期值:季(吨)', type=1, frequency='quarterly', unit='吨', kind='level',
        units={'吨': '1'}, label='全球金条和金币需求', minimum=0),
    'mine': dict(name='供应量:黄金:金矿产量:全球:当期值:季(吨)', type=1, frequency='quarterly', unit='吨', kind='level',
        units={'吨': '1'}, label='全球矿产金供应', minimum=0),
}
CONFIG = {
    'cn_gold_reserves': dict(name='B5 中国央行黄金储备', code='PBOC GOLD', factor='B5', frequency='monthly', unit='万盎司', kind='level',
        sources=['cn_gold'], role='背景', rule='月度持仓增加记 +1；减少记 −1；不变记 0。有效期按来源发布日算 45 天。'),
    'us_epu': dict(name='B8 美国经济政策不确定性', code='US EPU', factor='B8', frequency='monthly', unit='点', kind='index',
        sources=['epu'], role='背景', rule='高于近 12 月均值 + 1 个样本标准差记 +1；低于均值记 −1，否则记 0。窗口含本月，须有连续 12 月观测。'),
    'cn_house_yoy': dict(name='R6 70城新建商品住宅价格同比', code='CN HOUSE YOY', factor='R6', frequency='monthly', unit='%', kind='percentage',
        sources=['housing'], role='格局', rule='同比下跌记 +1；同比上涨且比上月上升记 −1，其余记 0。使用供应商明确标为同比增速的 % 序列。'),
    'usd_reserve_share': dict(name='R1 美元外储占比（COFER）', code='COFER USD', factor='R1', frequency='quarterly', unit='%', kind='percentage',
        sources=['cofer'], role='格局', rule='美元外储占比较上一季度下降记 +1；上升记 −1；不变记 0。采用 IMF 当前统一口径，不拼接旧版已分配储备序列。'),
    'gold_reserve_share': dict(name='R2 全球央行黄金储备占比', code='WORLD GOLD SHARE', factor='R2', frequency='quarterly', unit='%', kind='percentage',
        sources=['gold_share'], role='格局', rule='全球官方黄金储备占总储备比重上升记 +1；下降记 −1；不变记 0。使用全球合计，不取国家比重的平均。'),
    'marshall_k': dict(name='R3 马歇尔 K 值', code='MARSHALL K', factor='R3', frequency='quarterly', unit='百分点', kind='value',
        sources=['m2', 'gdp'], role='格局', rule='K = 季度 M2 同比增速 − 同季度名义 GDP 同比增速。M2 取该季度三个月季调水平的均值；K 大于 0 且上升记 +1，小于 0 且下降记 −1，其余记 0。'),
    'gold_physical_ratio': dict(name='R4 全球黄金实物供需比', code='PHYSICAL / MINE', factor='R4', frequency='quarterly', unit='倍', kind='value',
        sources=['central_banks', 'etf', 'bars_coins', 'mine'], role='格局', rule='比值 =（全球央行及其他机构净需求 + 黄金 ETF 净需求 + 金条金币需求）÷ 矿产金供应。高于前 8 个完整季度均值记 +1，低于记 −1，相等记 0。'),
}
SPECS = {key: dict(id=key, **{k: c[k] for k in ('name', 'code', 'factor', 'frequency', 'unit', 'kind', 'role')},
                   calculation_version=1) for key, c in CONFIG.items()}


def decimal(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        value = Decimal(str(value))
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def source_date(value):
    if not isinstance(value, str):
        raise ValueError('missing_source_date')
    if value.isdigit() and len(value) in (8, 14):
        parsed = datetime.strptime(value, '%Y%m%d%H%M%S' if len(value) == 14 else '%Y%m%d')
        return parsed.date().isoformat()
    return date.fromisoformat(value).isoformat()


def period_index(stamp, frequency):
    d = date.fromisoformat(stamp)
    return d.year * 12 + d.month - 1 if frequency == 'monthly' else d.year * 4 + (d.month - 1) // 3


def period_end(index, frequency):
    size = 12 if frequency == 'monthly' else 4
    year, offset = divmod(index, size)
    month = offset + 1 if size == 12 else (offset + 1) * 3
    return date(year, month, calendar.monthrange(year, month)[1]).isoformat()


def label(stamp, frequency):
    return stamp[:7] if frequency == 'monthly' else '{}Q{}'.format(stamp[:4], (int(stamp[5:7]) - 1) // 3 + 1)


def response_rows(response):
    if not isinstance(response, dict) or response.get('isError'):
        raise ValueError('source_response_error')
    for part in response.get('content', []):
        try:
            body = json.loads(part.get('text', ''))
        except (TypeError, ValueError):
            continue
        if isinstance(body, dict) and body.get('status') == 'success' and isinstance(body.get('result'), list):
            return body['result']
    raise ValueError('invalid_source_response')


def fetch(client, identifier, at):
    config = CONFIG[identifier]
    if identifier == 'usd_reserve_share':
        from front_end.imf_cofer import fetch as fetch_cofer
        return dict(sources={'cofer': fetch_cofer()})
    today = at.astimezone(ZoneInfo('Asia/Shanghai')).date()
    result = {}
    for key in config['sources']:
        source = SOURCES[key]
        batches = []
        try:
            # At most 24 monthly observations per query, below the 100-row cap.
            for year in range(2018, today.year + 1, 2):
                stop = min(today, date(year + 1, 12, 31))
                arguments = dict(indicator_name=source['name'], indicator_type=source['type'],
                    start_date='{}0101'.format(year), end_date=stop.strftime('%Y%m%d'))
                response = client._rpc('tools/call', dict(name='macro_indicator_data', arguments=arguments))
                batches.append(dict(arguments=arguments, response=response))
            result[key] = dict(indicator_name=source['name'], batches=batches)
        except RuntimeError:
            result[key] = dict(error='source_unavailable')
    return dict(sources=result)


def deltas(bars, frequency):
    indexed = {period_index(b['date'], frequency): b for b in bars}
    for index, bar in indexed.items():
        previous = indexed.get(index - 1)
        current = decimal(bar['close'])
        prior = decimal(previous['close']) if previous else None
        change = current - prior if prior is not None else None
        bar.update(prev_close=float(prior) if prior is not None else None,
            previous_date=previous['date'] if previous else None,
            change=float(change) if change is not None else None,
            change_pct=float((current / prior - 1) * 100) if prior is not None and prior > 0 else None,
            period=label(bar['date'], frequency))
    return bars


def normalize_source(raw, key, today):
    config = SOURCES[key]
    if raw.get('error'):
        raise ValueError('source_unavailable')
    providers, rows = set(), []
    if key == 'cofer':
        from front_end.imf_cofer import observations
        rows = observations(raw)
    else:
        if raw.get('indicator_name') != config['name']:
            raise ValueError('wrong_source_identity')
        for batch in raw.get('batches', []):
            observations = response_rows(batch['response'])
            if len(observations) >= 100:
                raise ValueError('source_history_truncated')
            start, end = source_date(batch['arguments']['start_date']), source_date(batch['arguments']['end_date'])
            for row in observations:
                if start <= source_date(row.get('end_date')) <= end:
                    rows.append(row)
    values, conflicts, skipped, invalid_publications = {}, set(), 0, 0
    for row in rows:
        if row.get('indicator_name') != config['name'] or row.get('unit') not in config['units']:
            raise ValueError('wrong_source_series_or_unit')
        try:
            observation_date = source_date(row.get('end_date'))
            stamp = period_end(period_index(observation_date, config['frequency']), config['frequency'])
            if not '2018-01-01' <= stamp <= today:
                continue
            published = source_date(row['publish_date']) if row.get('publish_date') else None
            if published and published > today:
                skipped += 1
                continue
        except (TypeError, ValueError):
            skipped += 1
            continue
        value = decimal(row.get('value'))
        if value is None:
            skipped += 1
            continue
        value *= Decimal(config['units'][row['unit']])
        if 'minimum' in config and value < config['minimum'] or 'maximum' in config and value > config['maximum']:
            skipped += 1
            continue
        original_publication = published
        if published and published < stamp:
            published = None
            invalid_publications += 1
        bar = dict(date=stamp, close=float(value), published_date=published,
            source_observation_date=observation_date, source_published_at=row.get('publish_date'),
            is_current_date=False)
        if original_publication and original_publication < stamp:
            bar['publication_date_status'] = 'precedes_period_end_unverified'
        if stamp in values and values[stamp] != bar:
            conflicts.add(stamp)
        values[stamp] = bar
        if row.get('info_source'):
            providers.add(row['info_source'])
    bars = deltas([values[stamp] for stamp in sorted(values) if stamp not in conflicts], config['frequency'])
    if not bars:
        raise ValueError('no_valid_native_observations')
    return dict(name=config['label'], frequency=config['frequency'], unit=config['unit'], kind=config['kind'],
        bars=bars, source_name=config['name'], providers=sorted(providers), skipped=skipped,
        conflicts=sorted(conflicts), invalid_publications=invalid_publications)


def combined_publication(bars):
    dates = [bar.get('published_date') for bar in bars]
    return max(dates) if dates and all(dates) else None


def calculate_marshall(components):
    monthly = {period_index(b['date'], 'monthly'): b for b in components['m2']['bars']}
    gdp = {period_index(b['date'], 'quarterly'): b for b in components['gdp']['bars']}
    quarter_m2 = {}
    for quarter in sorted(gdp):
        year, offset = divmod(quarter, 4)
        months = [monthly.get(year * 12 + offset * 3 + m) for m in range(3)]
        if all(months):
            quarter_m2[quarter] = dict(close=sum(decimal(b['close']) for b in months) / 3, months=months)
    result = []
    for quarter in sorted(set(quarter_m2) & set(gdp)):
        if quarter - 4 not in quarter_m2 or quarter - 4 not in gdp:
            continue
        m2_now, m2_then = quarter_m2[quarter], quarter_m2[quarter - 4]
        gdp_now, gdp_then = gdp[quarter], gdp[quarter - 4]
        if m2_then['close'] <= 0 or decimal(gdp_then['close']) <= 0:
            continue
        m2_growth = (m2_now['close'] / m2_then['close'] - 1) * 100
        gdp_growth = (decimal(gdp_now['close']) / decimal(gdp_then['close']) - 1) * 100
        result.append(dict(date=period_end(quarter, 'quarterly'), close=float(m2_growth - gdp_growth),
            published_date=combined_publication(m2_now['months'] + m2_then['months'] + [gdp_now, gdp_then]),
            is_current_date=False, inputs=dict(m2_quarter_average=float(m2_now['close']),
                m2_yoy=float(m2_growth), nominal_gdp=gdp_now['close'], gdp_yoy=float(gdp_growth)),
            details=[['M2 季度均值', float(m2_now['close']), '十亿美元'], ['M2 同比', float(m2_growth), '%'],
                     ['名义 GDP 同比', float(gdp_growth), '%'], ['名义 GDP 水平', gdp_now['close'], '十亿美元']]))
    deltas(result, 'quarterly')
    for bar in result:
        bar['reference_score'] = (None if bar['change'] is None else 1 if bar['close'] > 0 and bar['change'] > 0
                                  else -1 if bar['close'] < 0 and bar['change'] < 0 else 0)
    return result


def calculate_physical(components):
    indexed = {key: {period_index(b['date'], 'quarterly'): b for b in value['bars']} for key, value in components.items()}
    common = set.intersection(*(set(indexed[key]) for key in ('central_banks', 'etf', 'bars_coins', 'mine')))
    result = []
    for quarter in sorted(common):
        inputs = {key: indexed[key][quarter] for key in indexed}
        denominator = decimal(inputs['mine']['close'])
        if denominator <= 0:
            continue
        numerator = sum(decimal(inputs[key]['close']) for key in ('central_banks', 'etf', 'bars_coins'))
        result.append(dict(date=period_end(quarter, 'quarterly'), close=float(numerator / denominator),
            published_date=combined_publication(list(inputs.values())), is_current_date=False,
            inputs={key: value['close'] for key, value in inputs.items()},
            details=[[SOURCES[key]['label'], inputs[key]['close'], '吨'] for key in ('central_banks', 'etf', 'bars_coins', 'mine')]))
    deltas(result, 'quarterly')
    indexed_result = {period_index(b['date'], 'quarterly'): b for b in result}
    for quarter, bar in indexed_result.items():
        previous = [indexed_result.get(quarter - step) for step in range(1, 9)]
        bar['reference_score'] = None
        if all(previous):
            mean = sum(decimal(b['close']) for b in previous) / 8
            value = decimal(bar['close'])
            bar.update(mean_previous8=float(mean), reference_score=1 if value > mean else -1 if value < mean else 0)
            bar['details'].append(['前 8 季均值', float(mean), '倍'])
    return result


def normalize(raw, at, identifier):
    config, spec = CONFIG[identifier], SPECS[identifier]
    today = at.astimezone(ZoneInfo('Asia/Shanghai')).date().isoformat()
    components, missing = {}, []
    for key in config['sources']:
        try:
            components[key] = normalize_source(raw.get('sources', {}).get(key, {}), key, today)
        except (ValueError, TypeError, KeyError):
            missing.append(key)
    if not components:
        raise ValueError('all_native_sources_unavailable')
    if identifier in ('marshall_k', 'gold_physical_ratio'):
        primary = [] if missing else calculate_marshall(components) if identifier == 'marshall_k' else calculate_physical(components)
    else:
        primary = components[config['sources'][0]]['bars'] if not missing else []
        indexed = {period_index(b['date'], config['frequency']): b for b in primary}
        for index, bar in indexed.items():
            change = decimal(bar['change'])
            score = None
            if identifier == 'cn_gold_reserves':
                score = None if change is None else 1 if change > 0 else -1 if change < 0 else 0
            elif identifier in ('usd_reserve_share', 'gold_reserve_share'):
                direction = -1 if identifier == 'usd_reserve_share' else 1
                score = None if change is None else direction if change > 0 else -direction if change < 0 else 0
            elif identifier == 'cn_house_yoy':
                score = 1 if bar['close'] < 0 else 0 if bar['close'] == 0 else None if change is None else -1 if change > 0 else 0
            elif identifier == 'us_epu':
                window = [indexed.get(index - step) for step in range(12)]
                if all(window):
                    values = [decimal(b['close']) for b in window]
                    mean = sum(values) / 12
                    std = (sum((v - mean) ** 2 for v in values) / 11).sqrt()
                    bar.update(mean12=float(mean), std12=float(std), details=[['12 月均值', float(mean), '点'], ['样本标准差', float(std), '点']])
                    score = 1 if decimal(bar['close']) > mean + std else -1 if decimal(bar['close']) < mean else 0
            bar['reference_score'] = score
    primary = [bar for bar in primary if bar['date'] >= START]
    views = [dict(id='value', name=config['name'], frequency=config['frequency'], unit=config['unit'], kind=config['kind'],
                  digits=3 if config['unit'] == '倍' else 2, bars=primary)]
    if len(config['sources']) > 1:
        views.extend(dict(id=key, **{name: component[name] for name in ('name', 'frequency', 'unit', 'kind')},
                          bars=[b for b in component['bars'] if b['date'] >= START]) for key, component in components.items())
    valid_views = [view for view in views if view['bars']]
    if not valid_views:
        raise ValueError('no_native_history_in_display_period')
    latest = primary[-1] if primary else None
    validity = 45 if config['frequency'] == 'monthly' else 120
    reference = dict(factor=config['factor'], role=config['role'], date=latest['date'], period=latest['period'],
                     score=latest.get('reference_score'), published_date=latest.get('published_date'), validity_days=validity) if latest else None
    if reference and reference['published_date']:
        reference['valid_until'] = (date.fromisoformat(reference['published_date']) + timedelta(days=validity)).isoformat()
    notes = ['按月或季度统计期展示原始观测，统计期末标签不是公开时间；不填补缺失期，不生成日线或 OHLC。',
             '发布日期保留来源标注；精确发布时间和历史修订版本未核验，参考分尚未接入冻结回测。',
             '变化、滚动窗口和组合计算要求相邻完整统计期；缺少输入或分母为零时保留空值。']
    if identifier == 'usd_reserve_share':
        notes.append('采用 IMF 2025Q3 起回溯修订的新版 COFER 全球美元份额；新版已无未分配部分，与旧文档的已分配储备标签不同。')
    if identifier == 'cn_gold_reserves':
        notes.append('来源盎司按 10000 盎司 = 1 万盎司换算；未用美元估值替代实物持仓量。')
    if identifier == 'marshall_k':
        notes.append('文档未指定增速基期，这里统一采用同季度同比；M2 取三个月季调水平的均值，GDP 采用现价、季调年率水平计算同比，不混用实际 GDP 或环比折年率。')
    if identifier == 'gold_physical_ratio':
        notes.append('四项均为全球当季流量（吨），ETF 净流出及央行净出售保留负数；前 8 季均值不含本季度。')
    bad_dates = sum(value['invalid_publications'] for value in components.values())
    if bad_dates:
        notes.append('{} 条来源发布日期早于统计期末，保留原标注但不采信该日期，也未推算替代发布日期。'.format(bad_dates))
    if missing:
        notes.append('来源缺失：{}；仅展示已有输入，主指标及参考分保留为空。'.format('、'.join(SOURCES[key]['label'] for key in missing)))
    source = dict(name='IMF' if identifier == 'usd_reserve_share' else 'NeoData',
        url='https://data.imf.org/en/datasets/IMF.STA:COFER' if identifier == 'usd_reserve_share' else 'https://neodata.tencent.com/',
        code=config['code'], original_sources=sorted({name for component in components.values() for name in component['providers']}))
    return dict(indicator=dict(spec), bars=primary, views=views, components=components, reference=reference,
        period='1m' if config['frequency'] == 'monthly' else '1q', rule=config['rule'],
        data_as_of=latest['date'] if latest else valid_views[0]['bars'][-1]['date'], fetched_at=at.isoformat(), source=source,
        history_coverage=dict(requested_start=START, available_start=primary[0]['date'] if primary else None,
                              available_end=latest['date'] if latest else None, bar_count=len(primary)),
        availability=dict(time_gate_eligible=False, historical_publication_times_verified=False, native_frequency=config['frequency'],
                          observed_at=at.isoformat(), missing_components=missing), notes=notes)
