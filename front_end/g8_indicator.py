"""G8 RMB factor from the supplied AU strategy, with inspectable daily inputs."""

from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
import json
from zoneinfo import ZoneInfo


SPEC = dict(id='g8', name='G8 人民币', code='G8', unit='人民币/美元',
            frequency='daily', kind='factor', calculation_version=2)
START = '2026-01-01'
LONDON = '伦敦市场:现货收盘价:黄金:日(美元/金衡盎司)'
LONDON_SPOT = '伦敦金现货:IDC:日(美元/盎司)'
OUNCE_GRAMS = Decimal('31.1035')
FX_THRESHOLD = Decimal('0.15')
PREMIUM_THRESHOLD = Decimal('1')
SGE_REFERENCE = 'https://www.sge.com.cn/cpfw/Au9999'


def number(value):
    if isinstance(value, bool) or value is None:
        return None
    try:
        value = Decimal(str(value))
    except InvalidOperation:
        return None
    return value if value.is_finite() and value > 0 else None


def day(value):
    if not isinstance(value, str):
        raise ValueError('invalid_observation_date')
    if len(value) == 8 and value.isdigit():
        value = '{}-{}-{}'.format(value[:4], value[4:6], value[6:])
    return date.fromisoformat(value).isoformat()


def rows(response):
    if not isinstance(response, dict) or response.get('isError'):
        raise ValueError('source_query_failed')
    for part in response.get('content', []):
        if not isinstance(part, dict) or part.get('type') != 'text':
            continue
        try:
            body = json.loads(part.get('text', ''))
        except (TypeError, ValueError):
            continue
        if isinstance(body, dict) and body.get('status') == 'success' and isinstance(body.get('result'), list):
            return body['result']
    raise ValueError('invalid_source_response')


def windows(end):
    start = date.fromisoformat(START)
    while start <= end:
        month = ((start.month - 1) // 3 + 1) * 3 + 1
        following = date(start.year + 1, 1, 1) if month > 12 else date(start.year, month, 1)
        stop = min(end, following - timedelta(days=1))
        yield start.strftime('%Y%m%d'), stop.strftime('%Y%m%d')
        start = following


def fetch(client, at):
    end = at.astimezone(ZoneInfo('Asia/Shanghai')).date()
    common = dict(kline_type='day', start_date=START.replace('-', ''), end_date=end.strftime('%Y%m%d'), limit=600)
    result = {}
    for key, tool, arguments in [
        ('fx', 'get_fx_quote_v2', dict(common, currency_pairs='USDCNY.FX')),
        ('shanghai', 'get_commodity_precious_metal_quote_v2', dict(common, codes='Au99.99.SGE')),
    ]:
        try:
            result[key] = dict(tool=tool, arguments=arguments,
                               response=client._rpc('tools/call', dict(name=tool, arguments=arguments)))
        except RuntimeError:
            result[key] = dict(tool=tool, error='source_unavailable')
    for key, name in (('london', LONDON_SPOT), ('london_legacy', LONDON)):
        batches = []
        try:
            for start, stop in windows(end):
                arguments = dict(indicator_name=name, indicator_type=1, start_date=start, end_date=stop)
                batches.append(dict(arguments=arguments, response=client._rpc('tools/call',
                    dict(name='macro_indicator_data', arguments=arguments))))
            result[key] = dict(tool='macro_indicator_data', indicator_name=name, batches=batches)
        except RuntimeError:
            # A failed batch cannot publish an apparently complete history.
            result[key] = dict(tool='macro_indicator_data', indicator_name=name, error='source_unavailable')
    return result


def _component(raw, key, today):
    spec = {
        'fx': dict(name='美元兑人民币', code='USDCNY.FX', unit='人民币/美元'),
        'shanghai': dict(name='上金所 Au99.99', code='Au99.99.SGE', unit='元/克', unit_reference=SGE_REFERENCE),
        'london': dict(name='伦敦现货金', code=LONDON, unit='美元/金衡盎司'),
    }[key]
    source = raw.get(key, {})
    if source.get('error'):
        raise ValueError('source_unavailable')
    if key == 'london':
        identity = source.get('indicator_name', LONDON)
        if identity == LONDON_SPOT:
            spec.update(name='伦敦金现货（IDC 日值）', code=LONDON_SPOT, source_unit='美元/盎司',
                        quotation='daily_spot', publication_times_verified=False)
        elif identity == LONDON:
            spec.update(name='伦敦现货收盘金（原来源）', source_unit=spec['unit'], quotation='daily_close')
        else:
            raise ValueError('wrong_london_series')
        if not source.get('batches'):
            raise ValueError('missing_london_batches')
        observations = []
        for batch in source['batches']:
            batch_rows = rows(batch['response'])
            if len(batch_rows) >= 100:
                raise ValueError('source_history_truncated')
            bounds = batch['arguments']
            first, last = day(bounds['start_date']), day(bounds['end_date'])
            for record in batch_rows:
                if record.get('indicator_name') != identity or record.get('unit') != spec['source_unit']:
                    raise ValueError('wrong_london_series_or_unit')
                observation_day = day(record.get('end_date'))
                if first <= observation_day <= last:
                    observations.append(dict(date=observation_day, close=record.get('value'),
                                             published_date=record.get('publish_date')))
    else:
        identity = 'currency_pair_id' if key == 'fx' else 'futures_code'
        candidates = [record for record in rows(source.get('response')) if isinstance(record, dict)
                      and record.get(identity) == spec['code']]
        if len(candidates) != 1:
            raise ValueError('source_identity_unverified')
        quote = candidates[0]
        if key == 'shanghai' and (quote.get('currency') != 'CNY' or quote.get('market_type') != '上金所'):
            raise ValueError('wrong_shanghai_market_or_currency')
        observations = quote.get('kline_list', [])
        if not isinstance(observations, list) or len(observations) >= 600:
            raise ValueError('source_history_truncated')
        observations = [dict(record, date=record.get('trade_date')) for record in observations if isinstance(record, dict)]
    values, dates, conflicts, rejected = {}, set(), set(), 0
    for record in observations:
        try:
            stamp = day(record.get('date'))
            if not START <= stamp <= today:
                raise ValueError('outside_period')
        except (TypeError, ValueError):
            rejected += 1
            continue
        dates.add(stamp)
        close = number(record.get('close'))
        try:
            published = day(record['published_date']) if record.get('published_date') else None
        except (TypeError, ValueError):
            rejected += 1
            continue
        if close is None or published and published > today:
            rejected += 1
            continue
        previous = number(record.get('prev_close'))
        bar = dict(date=stamp, close=float(close), prev_close=float(previous) if previous else None,
                   published_date=published, is_current_date=stamp == today)
        if stamp in values and values[stamp] != bar:
            conflicts.add(stamp)
        values[stamp] = bar
    bars = [values[stamp] for stamp in sorted(values) if stamp not in conflicts]
    if not bars:
        raise ValueError('no_valid_source_observations')
    calendar = sorted(dates)
    predecessors = {stamp: calendar[index - 1] if index else None for index, stamp in enumerate(calendar)}
    return dict(spec, status='available', bars=bars, observation_dates=calendar, predecessors=predecessors,
                rejected_rows=rejected, conflicting_dates=sorted(conflicts),
                available_start=bars[0]['date'], data_as_of=bars[-1]['date'])


def threshold_score(value, threshold):
    if value is None:
        return None
    return 1 if value >= threshold else -1 if value <= -threshold else 0


def normalize(raw, at):
    today = at.astimezone(ZoneInfo('Asia/Shanghai')).date().isoformat()
    components = {}
    for key in ('fx', 'shanghai', 'london'):
        try:
            components[key] = _component(raw, key, today)
        except (ValueError, KeyError, TypeError):
            components[key] = dict(status='unavailable', bars=[])
    # Switch the entire London history on failure; never splice different daily
    # quotations or forward-fill their values to manufacture a newer premium.
    if components['london']['status'] != 'available' and raw.get('london_legacy'):
        try:
            components['london'] = _component(dict(london=raw['london_legacy']), 'london', today)
            components['london']['fallback'] = True
        except (ValueError, KeyError, TypeError):
            pass
    fx = components['fx']['bars']
    if not fx:
        raise ValueError('no_valid_g8_fx_history')
    for bar in fx:
        previous = number(bar['prev_close'])
        change = (number(bar['close']) / previous - 1) * 100 if previous else None
        bar.update(change=bar['close'] - float(previous) if previous else None,
                   change_pct=float(change) if change is not None else None,
                   reference_score=threshold_score(change, FX_THRESHOLD))
    indexed = {key: {bar['date']: bar for bar in value['bars']} for key, value in components.items()}
    premiums, premium_values = [], {}
    for stamp in sorted(set(indexed['fx']) & set(indexed['shanghai']) & set(indexed['london'])):
        fx_bar, sh_bar, ln_bar = [indexed[key][stamp] for key in ('fx', 'shanghai', 'london')]
        converted = number(ln_bar['close']) * number(fx_bar['close']) / OUNCE_GRAMS
        value = number(sh_bar['close']) - converted
        premium_values[stamp] = value
        predecessors = [components[key]['predecessors'][stamp] for key in ('fx', 'shanghai', 'london')]
        previous_day = predecessors[0] if predecessors[0] and len(set(predecessors)) == 1 else None
        previous = premium_values.get(previous_day)
        if previous is not None:
            # Also refuse a delta when source previous closes contradict the aligned inputs.
            for key in ('fx', 'shanghai'):
                source_previous = number(indexed[key][stamp].get('prev_close'))
                if source_previous is not None and source_previous != number(indexed[key][previous_day]['close']):
                    previous = None
        change = value - previous if previous is not None else None
        premiums.append(dict(date=stamp, close=float(value), prev_close=float(previous) if previous is not None else None,
            previous_date=previous_day if previous is not None else None,
            change=float(change) if change is not None else None, change_pct=None,
            reference_score=threshold_score(change, PREMIUM_THRESHOLD), is_current_date=stamp == today,
            london_published_date=ln_bar['published_date'],
            london_source_code=components['london']['code'],
            inputs=dict(shanghai=sh_bar['close'], london=ln_bar['close'], usdcny=fx_bar['close'],
                        converted_london=float(converted))))
    premium_by_date = {bar['date']: bar for bar in premiums}
    factors = []
    for bar in fx:
        alternate = premium_by_date.get(bar['date'], {}).get('reference_score')
        primary = bar['reference_score']
        score = primary if primary is not None else alternate
        factors.append(dict(date=bar['date'], score=score if not bar['is_current_date'] else None,
            provisional_score=score if bar['is_current_date'] else None, weight=1,
            basis='fx' if primary is not None else 'premium' if alternate is not None else 'missing',
            fx_change_pct=bar['change_pct'], premium_change=premium_by_date.get(bar['date'], {}).get('change'),
            is_current_date=bar['is_current_date']))
    completed = [factor for factor in factors if not factor['is_current_date']]
    notes = ['沪金口径为上金所 Au99.99（元/克），伦敦金为现货日值（美元/金衡盎司），汇率为在岸美元兑人民币。',
             '溢价仅连接同一观测日的三项数据，不填补缺失值；各市场日值并非同一时刻的报价。',
             '溢价变化只比较三项数据具有相同上一观测日的记录，日期中断时不计分。',
             '日频参考分优先使用汇率，只有该日汇率变化缺失时才使用溢价，不重复计分；当日未完成数据不计入参考分。',
             '伦敦金日值存在发布滞后；精确发布时间及北京时间 20:30 前可用性未核验，参考分未接入历史回测。']
    london = components['london']
    if london.get('code') == LONDON_SPOT:
        notes.append('伦敦金采用聚源 IDC 现货日序列；与原伦敦现货收盘序列的报价口径不同，整段历史统一使用 IDC，不混接或当作 LBMA 定盘价。来源未提供精确发布时间，亦未声明日内报价时刻。')
    if london.get('fallback'):
        notes.append('IDC 来源暂不可用，整段伦敦金历史回退至原现货收盘来源；原来源可能滞后。')
    missing = [key for key, value in components.items() if value['status'] != 'available']
    if missing:
        notes.append('部分来源暂不可用：{}；缺失项及溢价保留为空。'.format('、'.join(missing)))
    if not premiums:
        notes.append('没有三项共同观测日期，沪金溢价暂无数据。')
    input_dates = {key: value.get('data_as_of') for key, value in components.items()}
    target_dates = sorted(set(indexed['fx']) & set(indexed['shanghai']))
    waiting = [stamp for stamp in target_dates if stamp not in indexed['london']]
    latest_premium_date = premiums[-1]['date'] if premiums else None
    pending = [stamp for stamp in waiting if latest_premium_date is None or stamp > latest_premium_date]
    freshness = dict(status='awaiting_london' if pending else 'aligned' if premiums else 'missing_inputs',
                     component_dates=input_dates, premium_as_of=latest_premium_date,
                     pending_dates=pending, london_source=london.get('code'))
    if pending:
        notes.append('伦敦金尚缺 {} 的同日数据，溢价停留于 {}；最近抓取成功不表示各项来源已同步更新。'.format(
            '、'.join(pending), latest_premium_date or '缺失'))
    return dict(indicator=dict(SPEC), period='1d', bars=fx, series=dict(fx=fx, premium=premiums),
        components=components, factors=factors, latest_factor=completed[-1] if completed else None,
        freshness=freshness,
        formula=dict(premium='沪金 − 伦敦金 × 美元兑人民币 ÷ 31.1035', ounce_grams=float(OUNCE_GRAMS),
                     fx_change='(美元兑人民币 / 前收 − 1) × 100', fx_threshold_pct=float(FX_THRESHOLD),
                     premium_change_threshold=float(PREMIUM_THRESHOLD), priority=['fx', 'premium']),
        data_as_of=fx[-1]['date'], fetched_at=at.isoformat(),
        source=dict(name='NeoData', tool='get_fx_quote_v2 + get_commodity_precious_metal_quote_v2 + macro_indicator_data',
                    code='USDCNY.FX / Au99.99.SGE / ' + london.get('code', LONDON_SPOT),
                    original_sources=['上金所行情、聚源数据'],
                    url='https://neodata.tencent.com/', unit_reference=SGE_REFERENCE),
        history_coverage=dict(requested_start=START, available_start=fx[0]['date'], available_end=fx[-1]['date'],
                              bar_count=len(fx), premium_count=len(premiums),
                              premium_available_end=premiums[-1]['date'] if premiums else None),
        availability=dict(historical_publication_times_verified=False, intraday_synchronized=False,
                          time_gate_eligible=False, observed_at=at.isoformat()), notes=notes)
