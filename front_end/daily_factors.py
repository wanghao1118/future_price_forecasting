"""Daily P1 sources and reference calculations from the supplied AU strategy."""

from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
import json
from zoneinfo import ZoneInfo

import front_end.acm_source as acm_source


START = '2026-01-01'
CONFIG = {
    'acm_tp10': dict(name='G3 美国 10 年 ACM 期限溢价', code='ACMTP10', unit='%', kind='yield',
        factor='G3', role='首选', source_name='ACMTP10', source_type=None, source_unit='%',
        warmup='2025-12-01', rule='日变化下行 ≥ 3 bp 记 +1；上行 ≥ 3 bp 记 −1，其余记 0。'),
    'us30y': dict(name='G3 美国 30 年国债收益率', code='US 30Y', unit='%', kind='yield',
        factor='G3', role='替代', source_name='国债收益率:30年:美国:日', source_type=2, source_unit='%',
        warmup='2025-12-01', rule='G3 首选缺失时使用：日变化下行 ≥ 3 bp 记 +1；上行 ≥ 3 bp 记 −1。'),
    'breakeven10y': dict(name='G4 美国 10 年盈亏平衡通胀率', code='T10YIE', unit='%', kind='yield',
        factor='G4', role='首选', source_name='10年期盈亏平衡通胀率:美国:非季调:日', source_type=2, source_unit='%',
        warmup='2025-12-01', rule='日变化上行 ≥ 2 bp 记 +1；下行 ≥ 2 bp 记 −1。替代口径为 Brent 或 WTI 日涨跌幅 ±3%，原油日线复用合约分区。'),
    'gpr': dict(name='G5 地缘政治风险指数', code='GPR', unit='点', kind='index',
        factor='G5', role='首选', source_name='地缘政治风险指数:日', source_type=2, source_unit='-',
        warmup='2025-10-01', rule='高于近 60 日均值 + 1 个样本标准差且较前日上升记 +1；低于均值且下降记 −1。滚动窗口含当日，满 60 条才计算。'),
    'ofr_fsi': dict(name='G6 OFR 金融压力指数', code='OFR FSI', unit='点', kind='value',
        factor='G6', role='首选', source_name='OFR金融压力指数:全球:日', source_type=2, source_unit='-',
        warmup='2025-12-01', rule='全球 OFR FSI 日变化上升 ≥ 0.2 记 +1；下降 ≥ 0.2 记 −1，其余记 0。'),
    'vix': dict(name='G6 VIX 波动率指数', code='VIX', unit='点', kind='index',
        factor='G6', role='替代', source_name='VIX:波动率指数:美国:日', source_type=2, source_unit='-',
        warmup='2025-12-01', rule='G6 首选缺失时使用：VIX 日涨幅 ≥ 15% 记 +1；日跌幅 ≥ 15% 记 −1，其余记 0。'),
    'spdr': dict(name='B1 SPDR 黄金持仓', code='SPDR GOLD', unit='吨', kind='holding',
        factor='B1', role='背景分', source_name='SPDR:持有量(吨):黄金ETF:日(吨)', source_type=1, source_unit='吨',
        warmup='2025-12-01', rule='相对 5 个观测间隔前的持仓增加 ≥ 1% 记 +1；减少 ≥ 1% 记 −1，其余记 0。作为 B 背景分，有效期按策略为 5 天。'),
}
SPECS = {key: dict(id=key, **{name: value[name] for name in ('name', 'code', 'unit', 'kind', 'factor', 'role')},
                    frequency='daily', calculation_version=1) for key, value in CONFIG.items()}
SPECS['gpr']['calculation_version'] = 2


def finite(value):
    if isinstance(value, bool) or value is None:
        return None
    try:
        value = Decimal(str(value))
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def day(value):
    if not isinstance(value, str):
        raise ValueError('missing_date')
    if len(value) == 8 and value.isdigit():
        value = '{}-{}-{}'.format(value[:4], value[4:6], value[6:])
    return date.fromisoformat(value).isoformat()


def rows(response):
    if not isinstance(response, dict) or response.get('isError'):
        raise ValueError('provider_error')
    for part in response.get('content', []):
        try:
            body = json.loads(part.get('text', ''))
        except (TypeError, ValueError):
            continue
        if isinstance(body, dict) and body.get('status') == 'success' and isinstance(body.get('result'), list):
            return body['result']
    raise ValueError('invalid_macro_response')


def fetch(client, identifier, at):
    config = CONFIG[identifier]
    end = at.astimezone(ZoneInfo('Asia/Shanghai')).date()
    start = date.fromisoformat(config['warmup'])
    batches = []
    while start <= end:
        month = ((start.month - 1) // 3 + 1) * 3 + 1
        following = date(start.year + 1, 1, 1) if month > 12 else date(start.year, month, 1)
        stop = min(end, following - timedelta(days=1))
        arguments = dict(indicator_name=config['source_name'], indicator_type=config['source_type'],
                         start_date=start.strftime('%Y%m%d'), end_date=stop.strftime('%Y%m%d'))
        batches.append(dict(arguments=arguments, response=client._rpc('tools/call',
            dict(name='macro_indicator_data', arguments=arguments))))
        start = following
    return dict(indicator_name=config['source_name'], batches=batches)


def signed_score(value, threshold, direction=1):
    if value is None:
        return None
    return direction if value >= threshold else -direction if value <= -threshold else 0


def normalize(raw, at, identifier):
    config, spec = CONFIG[identifier], SPECS[identifier]
    today = at.astimezone(ZoneInfo('Asia/Shanghai')).date().isoformat()
    if identifier == 'acm_tp10':
        source_rows = acm_source.observations(raw)
    else:
        if raw.get('indicator_name') != config['source_name'] or not raw.get('batches'):
            raise ValueError('wrong_daily_factor_identity')
        source_rows = []
        for batch in raw['batches']:
            records = rows(batch['response'])
            if len(records) >= 100:
                raise ValueError('daily_factor_history_truncated')
            first, last = day(batch['arguments']['start_date']), day(batch['arguments']['end_date'])
            for record in records:
                if not isinstance(record, dict) or record.get('indicator_name') != config['source_name']:
                    raise ValueError('wrong_daily_factor_series')
                if first <= day(record.get('end_date')) <= last:
                    source_rows.append(record)
    values, calendar, conflicts, providers, rejected = {}, set(), set(), set(), 0
    invalid_publications = 0
    for record in source_rows:
        if record.get('indicator_name') != config['source_name'] or record.get('unit') != config['source_unit']:
            raise ValueError('wrong_daily_factor_series_or_unit')
        try:
            stamp = day(record.get('end_date'))
            if not config['warmup'] <= stamp <= today:
                continue
            calendar.add(stamp)
            published = day(record['publish_date']) if record.get('publish_date') else None
            original_publication = published
            if published and published > today:
                raise ValueError('publication_outside_available_period')
            if published and published < stamp:
                # Keep the observed level, but never invent a replacement release date.
                published = None
                invalid_publications += 1
        except (TypeError, ValueError):
            rejected += 1
            continue
        value = finite(record.get('value'))
        if value is None or config['kind'] in ('index', 'holding') and value < 0:
            rejected += 1
            continue
        bar = dict(date=stamp, close=float(value), published_date=published, is_current_date=stamp == today)
        if original_publication and original_publication < stamp:
            bar.update(source_published_date_original=original_publication,
                       publication_date_status='precedes_observation_unverified')
        if stamp in values and values[stamp] != bar:
            conflicts.add(stamp)
        values[stamp] = bar
        if record.get('info_source'):
            providers.add(record['info_source'])
    for stamp in conflicts:
        values.pop(stamp, None)
    dates = sorted(calendar)
    all_bars = []
    for index, stamp in enumerate(dates):
        if stamp not in values:
            continue
        bar, value = values[stamp], finite(values[stamp]['close'])
        previous_day = dates[index - 1] if index else None
        previous = finite(values.get(previous_day, {}).get('close'))
        change = value - previous if previous is not None else None
        change_pct = (value / previous - 1) * 100 if previous is not None and previous > 0 else None
        change_bp = change * 100 if change is not None and spec['kind'] == 'yield' else None
        bar.update(prev_close=float(previous) if previous is not None else None,
                   previous_date=previous_day if previous is not None else None,
                   change=float(change) if change is not None else None,
                   change_pct=float(change_pct) if change_pct is not None and spec['kind'] in ('index', 'holding') else None,
                   change_bp=float(change_bp) if change_bp is not None else None)
        score = None
        if identifier in ('acm_tp10', 'us30y'):
            score = signed_score(change_bp, Decimal('3'), -1)
        elif identifier == 'breakeven10y':
            score = signed_score(change_bp, Decimal('2'))
        elif identifier == 'ofr_fsi':
            score = signed_score(change, Decimal('0.2'))
        elif identifier == 'vix':
            score = signed_score(change_pct, Decimal('15'))
        elif identifier == 'gpr' and index >= 59:
            window = [finite(values.get(d, {}).get('close')) for d in dates[index - 59:index + 1]]
            if None not in window and change is not None:
                mean = sum(window) / 60
                std = (sum((v - mean) ** 2 for v in window) / 59).sqrt()
                bar.update(mean60=float(mean), std60=float(std), upper60=float(mean + std))
                score = 1 if value > mean + std and change > 0 else -1 if value < mean and change < 0 else 0
        elif identifier == 'spdr' and index >= 5:
            window = [finite(values.get(d, {}).get('close')) for d in dates[index - 5:index + 1]]
            if None not in window and window[0] > 0:
                change5 = (value / window[0] - 1) * 100
                bar.update(change_5d_pct=float(change5), baseline_5d_date=dates[index - 5])
                score = signed_score(change5, Decimal('1'))
        bar['reference_score'] = score
        all_bars.append(bar)
    bars = [bar for bar in all_bars if bar['date'] >= START]
    if not bars:
        raise ValueError('no_valid_daily_factor_observations')
    completed = [bar for bar in bars if not bar['is_current_date']]
    latest = completed[-1] if completed else None
    notes = ['只保留实际观测日期，不填补缺失值；日变化及滚动计算遇到无效前序观测时保留空值。',
             '发布日期为来源标注的日期，精确发布时间及历史时点可用性未核验；当日更新中的记录不计入日频参考分。',
             '参考分仅展示本指标规则，不与同因子的首选或替代数据叠加，尚未接入冻结回测。']
    if identifier == 'acm_tp10':
        notes.append('纽约联储 ACM Daily 表的 ACMTP10 列，单位 %；这是本次下载的模型估计快照，历史值可能修订，不代表历史可见版本。')
    elif identifier == 'gpr':
        notes.append('GPR 为日值、发布方按周更新；来源发布日期尚未逐一对照历史发布版本，不能按观测日假定可见。60 日均值与样本标准差包含当前观测。')
    elif identifier == 'ofr_fsi':
        notes.append('采用全球 OFR FSI 总指数，保留负值；官方说明通常发布两个工作日前的数据，不使用美国分项替代全球总值。')
    elif identifier == 'spdr':
        notes.append('持仓单位为吨，5 日变化使用当前值相对 5 个观测间隔前的值，不使用成交量或持有总价值。')
    if rejected or conflicts:
        notes.append('已剔除 {} 条无效记录及 {} 个冲突日期。'.format(rejected, len(conflicts)))
    if invalid_publications:
        notes.append('{} 条来源发布日期早于观测日：保留原数值及原标注，不采信该发布日期，也未推算替代发布日期。'.format(invalid_publications))
    source = dict(name='纽约联储' if identifier == 'acm_tp10' else 'NeoData',
                  url=acm_source.PAGE if identifier == 'acm_tp10' else 'https://neodata.tencent.com/',
                  tool='ACM Daily / ACMTP10' if identifier == 'acm_tp10' else 'macro_indicator_data',
                  code=config['source_name'], original_sources=sorted(providers))
    if identifier == 'acm_tp10':
        source.update(download_url=acm_source.URL, file_sha256=raw['file_sha256'])
    return dict(indicator=dict(spec), period='1d', bars=bars, data_as_of=bars[-1]['date'],
        fetched_at=at.isoformat(), source=source, rule=config['rule'],
        reference=dict(date=latest['date'], score=latest['reference_score'], role=config['role'], factor=config['factor']) if latest else None,
        history_coverage=dict(requested_start=START, available_start=bars[0]['date'], available_end=bars[-1]['date'],
                              bar_count=len(bars), warmup_start=config['warmup'], warmup_bars=sum(b['date'] < START for b in all_bars)),
        availability=dict(historical_publication_times_verified=False, time_gate_eligible=False,
                          observed_at=at.isoformat(), source_publication_dates_verified=False), notes=notes)
