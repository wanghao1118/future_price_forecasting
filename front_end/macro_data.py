"""Auditable, cached macro series; credentials remain inside the host client."""

from front_end.paths import MACRO_FACTORS_ROOT

import copy
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile
import threading
from zoneinfo import ZoneInfo

from front_end.market_data import MarketDataError
from front_end.neodata import NeoDataClient
from front_end.g8_indicator import SPEC as G8_SPEC, fetch as fetch_g8, normalize as normalize_g8
from front_end.daily_factors import SPECS as P1_SPECS, fetch as fetch_p1, normalize as normalize_p1
from front_end.acm_source import fetch as fetch_acm
from front_end.slow_factors import SPECS as SLOW_SPECS, fetch as fetch_slow, normalize as normalize_slow
from front_end.remaining_factors import SPECS as REMAINING_SPECS, fetch as fetch_remaining, normalize as normalize_remaining
from front_end.policy_calendar import SPEC as CALENDAR_SPEC, fetch_calendar, normalize_calendar


SPEC = dict(id='dxy', name='美元指数', code='DINIW.FX', unit='点', frequency='daily')
SPECS = {
    'dxy': SPEC,
    'us10y_real': dict(id='us10y_real', name='美国 10 年 TIPS 实际收益率', code='10Y TIPS',
                       unit='%', frequency='daily', kind='yield'),
    'us10y': dict(id='us10y', name='美国 10 年名义收益率', code='US 10Y',
                  unit='%', frequency='daily', kind='yield'),
    'g8': G8_SPEC,
    **P1_SPECS,
    **SLOW_SPECS,
    **REMAINING_SPECS,
    'economic_calendar': CALENDAR_SPEC,
}
RATE_NAMES = {
    'us10y_real': '国债收益率:通胀指数国债(TIPS):10年:美国:日',
    'us10y': '国债收益率:10年:美国:日',
}
TOOL = 'get_fx_quote_v2'
HISTORY_START = '2026-01-01'


def now():
    return datetime.now(timezone.utc)


def checksum(value):
    data = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()


def positive(value):
    if isinstance(value, bool):
        return None
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) and value > 0 else None


def finite(value):
    if isinstance(value, bool):
        return None
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def history_windows(end):
    """Calendar quarters stay below the provider's 100-row daily limit."""
    start = date.fromisoformat(HISTORY_START)
    while start <= end:
        month = ((start.month - 1) // 3 + 1) * 3 + 1
        following = date(start.year + 1, 1, 1) if month > 12 else date(start.year, month, 1)
        stop = min(end, following - timedelta(days=1))
        yield start.strftime('%Y%m%d'), stop.strftime('%Y%m%d')
        start = following


def rate_day(value):
    if not isinstance(value, str):
        raise ValueError('missing_date')
    if len(value) == 8 and value.isdigit():
        value = '{}-{}-{}'.format(value[:4], value[4:6], value[6:])
    return date.fromisoformat(value).isoformat()


def normalize_yield(response, fetched_at, identifier):
    spec = SPECS[identifier]
    expected = RATE_NAMES[identifier]
    if not isinstance(response, dict) or response.get('indicator_name') != expected:
        raise ValueError('yield_identity_unverified')
    today = fetched_at.astimezone(ZoneInfo('Asia/Shanghai')).date().isoformat()
    values, conflicts, providers, skipped = {}, set(), set(), 0
    for batch in response.get('batches', []):
        result = batch.get('response', {})
        if result.get('isError'):
            raise ValueError('rate_query_failed')
        rows = None
        for part in result.get('content', []):
            try:
                body = json.loads(part.get('text', ''))
            except (TypeError, ValueError):
                continue
            if isinstance(body, dict) and body.get('status') == 'success' and isinstance(body.get('result'), list):
                rows = body['result']
                break
        if rows is None or len(rows) >= 100:
            raise ValueError('rate_response_incomplete')
        bounds = batch.get('arguments', {})
        start = rate_day(bounds.get('start_date', HISTORY_START))
        end = rate_day(bounds.get('end_date', today))
        for row in rows:
            if not isinstance(row, dict) or row.get('indicator_name') != expected:
                raise ValueError('wrong_rate_series')
            try:
                day = rate_day(row.get('end_date'))
                published = rate_day(row['publish_date']) if row.get('publish_date') else None
                if not max(start, HISTORY_START) <= day <= min(end, today) or published and published > today:
                    raise ValueError('outside_requested_period')
            except ValueError:
                skipped += 1
                continue
            value = finite(row.get('value'))
            if value is None or row.get('unit') not in {'%', '％'}:
                skipped += 1
                continue
            bar = dict(date=day, close=value, published_date=published, is_current_date=day == today)
            if day in values and values[day]['close'] != value:
                conflicts.add(day)
            values[day] = bar
            if row.get('info_source'):
                providers.add(row['info_source'])
    bars = [values[day] for day in sorted(values) if day not in conflicts]
    if not bars:
        raise ValueError('no_valid_yield_observations')
    for index, bar in enumerate(bars):
        previous = bars[index - 1]['close'] if index else None
        bar.update(prev_close=previous, change=bar['close'] - previous if previous is not None else None,
                   change_bp=(bar['close'] - previous) * 100 if previous is not None else None,
                   change_pct=None)
    notes = ['收益率单位为 %，变化以基点 bp 表示（1 bp = 0.01 个百分点）。',
             '只保留来源实际观测日期；发布日期缺失或仅到日，精确发布时间未核验。']
    if skipped or conflicts:
        notes.append('已剔除 {} 条无效记录及 {} 个数据冲突日期，未补造缺失值。'.format(skipped, len(conflicts)))
    return dict(indicator=dict(spec), period='1d', bars=bars, data_as_of=bars[-1]['date'],
                fetched_at=fetched_at.isoformat(),
                source=dict(name='NeoData', tool='macro_indicator_data', code=expected,
                            original_sources=sorted(providers), url='https://neodata.tencent.com/'),
                history_coverage=dict(requested_start=HISTORY_START, available_start=bars[0]['date'],
                                      available_end=bars[-1]['date'], bar_count=len(bars)),
                availability=dict(historical_publication_times_verified=False, observed_at=fetched_at.isoformat()),
                notes=notes)


def normalize(response, fetched_at):
    """Validate the exact symbol, daily grain and OHLC before retaining values."""
    if not isinstance(response, dict) or response.get('isError'):
        raise ValueError('provider_error')
    candidates = []
    for part in response.get('content', []):
        if not isinstance(part, dict) or part.get('type') != 'text':
            continue
        try:
            body = json.loads(part.get('text', ''))
        except (TypeError, ValueError):
            continue
        if isinstance(body, dict) and body.get('status') == 'success':
            candidates.extend(row for row in body.get('result', []) if isinstance(row, dict)
                              and row.get('currency_pair_id') == SPEC['code'])
    if len(candidates) != 1:
        raise ValueError('dxy_identity_unverified')
    quote = candidates[0]
    today = fetched_at.astimezone(ZoneInfo('Asia/Shanghai')).date().isoformat()
    bars, conflicts, skipped = {}, set(), 0
    for row in quote.get('kline_list', []):
        if not isinstance(row, dict):
            skipped += 1
            continue
        day = row.get('trade_date')
        try:
            if date.fromisoformat(day).isoformat() != day or not HISTORY_START <= day <= today:
                raise ValueError('invalid_date')
        except (TypeError, ValueError):
            skipped += 1
            continue
        values = {key: positive(row.get(key)) for key in ('open', 'high', 'low', 'close')}
        if (None in values.values() or values['high'] < max(values['open'], values['close'])
                or values['low'] > min(values['open'], values['close']) or values['low'] > values['high']):
            skipped += 1
            continue
        bar = dict(values, date=day, prev_close=positive(row.get('prev_close')),
                   is_current_date=day == today)
        if day in bars and bars[day] != bar:
            conflicts.add(day)
        bars[day] = bar
    result = [bars[day] for day in sorted(bars) if day not in conflicts]
    if not result:
        raise ValueError('no_valid_dxy_history')
    for index, bar in enumerate(result):
        # The quote snapshot can use a different previous close. Retain the
        # daily series' own value, without bridging an unverified missing day.
        previous = bar['prev_close']
        bar.update(prev_close=previous, change=bar['close'] - previous if previous else None,
                   change_pct=(bar['close'] / previous - 1) * 100 if previous else None)
    notes = ['当日日线仍会变化；日线日期不代表精确发布时间。']
    if skipped or conflicts:
        notes.append('已剔除 {} 条无效记录及 {} 个数据冲突日期，未补造缺失值。'.format(skipped, len(conflicts)))
    return dict(indicator=dict(SPEC), period='1d', bars=result,
                latest_quote=dict(value=positive(quote.get('latest_price')),
                                  previous_close=positive(quote.get('prev_close')),
                                  source_time=quote.get('quote_time'), source_timezone=None),
                data_as_of=result[-1]['date'], fetched_at=fetched_at.isoformat(),
                source=dict(name='NeoData', tool=TOOL, code=SPEC['code'], url='https://neodata.tencent.com/'),
                history_coverage=dict(requested_start=HISTORY_START, available_start=result[0]['date'],
                                      available_end=result[-1]['date'], bar_count=len(result)),
                availability=dict(historical_publication_times_verified=False,
                                  quote_timezone_verified=False, observed_at=fetched_at.isoformat()),
                notes=notes)


class MacroData:
    def __init__(self, cache_dir=None, ttl_seconds=900):
        self.cache_dir = Path(cache_dir) if cache_dir else MACRO_FACTORS_ROOT / 'indicators'
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.ttl_seconds = ttl_seconds
        self._locks = {identifier: threading.Lock() for identifier in SPECS}
        self._failures = {}

    def catalog(self):
        return dict(items=[dict(spec) for spec in SPECS.values()])

    def _fetch(self, identifier='dxy'):
        if identifier in ('gvz','fed_cycle','gold_ratios'):
            return fetch_remaining(None,identifier,now())
        if identifier == 'usd_reserve_share':
            return fetch_slow(None, identifier, now())
        if identifier == 'acm_tp10':
            return fetch_acm()
        client = NeoDataClient(timeout=25)
        client._rpc('initialize', {'protocolVersion': '2025-03-26', 'capabilities': {},
                    'clientInfo': {'name': 'future-signal-indicators', 'version': '1.0'}})
        client._rpc('notifications/initialized', {}, notification=True)
        tools = client._rpc('tools/list', {}).get('tools', [])
        if identifier=='economic_calendar':
            if not any(row.get('name')=='get_macro_economic_calendar' for row in tools):
                raise RuntimeError('calendar_tool_unavailable')
            return fetch_calendar(client,now())
        if identifier in REMAINING_SPECS:
            if not any(row.get('name')=='macro_indicator_data' for row in tools):
                raise RuntimeError('remaining_factor_tool_unavailable')
            return fetch_remaining(client,identifier,now())
        if identifier in SLOW_SPECS:
            if not any(isinstance(row, dict) and row.get('name') == 'macro_indicator_data' for row in tools):
                raise RuntimeError('neodata_slow_factor_tool_unavailable')
            return fetch_slow(client, identifier, now())
        if identifier in P1_SPECS:
            if not any(isinstance(row, dict) and row.get('name') == 'macro_indicator_data' for row in tools):
                raise RuntimeError('neodata_daily_factor_tool_unavailable')
            return fetch_p1(client, identifier, now())
        if identifier == 'g8':
            required = {'get_fx_quote_v2', 'get_commodity_precious_metal_quote_v2', 'macro_indicator_data'}
            if not required <= {row.get('name') for row in tools if isinstance(row, dict)}:
                raise RuntimeError('neodata_g8_tools_unavailable')
            return fetch_g8(client, now())
        tool = TOOL if identifier == 'dxy' else 'macro_indicator_data'
        if not any(isinstance(row, dict) and row.get('name') == tool for row in tools):
            raise RuntimeError('neodata_indicator_tool_unavailable')
        if identifier in RATE_NAMES:
            batches = []
            today = now().astimezone(ZoneInfo('Asia/Shanghai')).date()
            for start, end in history_windows(today):
                arguments = dict(indicator_name=RATE_NAMES[identifier], indicator_type=2,
                                 start_date=start, end_date=end)
                response = client._rpc('tools/call', dict(name=tool, arguments=arguments))
                batches.append(dict(arguments=arguments, response=response))
            return dict(indicator_name=RATE_NAMES[identifier], batches=batches)
        return client._rpc('tools/call', {'name': TOOL, 'arguments': {
            'currency_pairs': SPEC['code'], 'kline_type': 'day',
            'start_date': HISTORY_START.replace('-', ''),
            'end_date': now().astimezone(ZoneInfo('Asia/Shanghai')).strftime('%Y%m%d'), 'limit': 600}})

    def _read(self, identifier='dxy'):
        try:
            entry = json.loads((self.cache_dir / (identifier + '.json')).read_text())
            payload = entry['normalized']
            if (entry.get('kind') != 'real_macro_indicator_response'
                    or payload['indicator'] != SPECS[identifier]
                    or not (payload['bars'] or identifier=='economic_calendar' and payload.get('events')
                            or identifier in {*SLOW_SPECS,*REMAINING_SPECS} and any(view.get('bars') for view in payload.get('views', [])))
                    or checksum(entry['raw_response']) != entry['raw_sha256']
                    or checksum(payload) != entry['normalized_sha256']):
                return None
            age = (now() - datetime.fromisoformat(payload['fetched_at'])).total_seconds()
            return (payload, age) if age >= 0 else None
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def _write(self, raw, payload, identifier='dxy'):
        from front_end.indicator_archive import IndicatorArchive
        archive = IndicatorArchive(self.cache_dir.parent / 'macro-factors-search' / 'snapshots')
        previous = self.cache_dir / (identifier + '.json')
        if previous.exists():
            try:
                archive.capture(previous, SPECS[identifier])
            except (OSError, ValueError, KeyError, TypeError):
                pass  # An invalid previous cache is never imported as history.
        entry = dict(kind='real_macro_indicator_response', raw_response=raw, normalized=payload,
                     raw_sha256=checksum(raw), normalized_sha256=checksum(payload))
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=self.cache_dir, delete=False) as handle:
            json.dump(entry, handle, ensure_ascii=False, allow_nan=False)
            temporary = handle.name
        os.replace(temporary, self.cache_dir / (identifier + '.json'))
        archive.capture(self.cache_dir / (identifier + '.json'), SPECS[identifier])

    def get(self, identifier, refresh=False):
        if identifier not in SPECS:
            raise MarketDataError('未知指标。', status=404)
        name = SPECS[identifier]['name']
        with self._locks[identifier]:
            cached = self._read(identifier)
            failure = self._failures.get(identifier)
            if cached and not refresh and cached[1] < self.ttl_seconds:
                result = copy.deepcopy(cached[0])
                result['cache'] = dict(hit=True, stale=failure is not None, age_seconds=round(cached[1]))
                if failure:
                    result['notes'].append('来源刷新失败，当前显示上次成功抓取的数据。')
                return result
            try:
                if failure and (now() - failure).total_seconds() < 30:
                    raise RuntimeError('recent_provider_failure')
                raw = self._fetch(identifier)
                result = (normalize_calendar(raw,now()) if identifier=='economic_calendar' else
                          normalize_remaining(raw,now(),identifier) if identifier in REMAINING_SPECS else
                          normalize_slow(raw, now(), identifier) if identifier in SLOW_SPECS else
                          normalize_p1(raw, now(), identifier) if identifier in P1_SPECS else
                          normalize_g8(raw, now()) if identifier == 'g8' else
                          normalize(raw, now()) if identifier == 'dxy' else normalize_yield(raw, now(), identifier))
                self._write(raw, result, identifier)
                self._failures.pop(identifier, None)
                return dict(result, cache=dict(hit=False, stale=False))
            except (RuntimeError, ValueError, OSError, KeyError, TypeError):
                self._failures[identifier] = now()
                if not cached:
                    raise MarketDataError(name + '数据获取失败，请稍后重试。', status=502) from None
                result = copy.deepcopy(cached[0])
                result['cache'] = dict(hit=True, stale=True, age_seconds=round(cached[1]))
                result['notes'].append('来源刷新失败，当前显示上次成功抓取的数据。')
                return result
