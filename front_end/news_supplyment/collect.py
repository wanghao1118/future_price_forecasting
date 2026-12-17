"""Independent, versioned oil-data collection. Writes directly into the data_lake domains."""

import argparse
import base64
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import fcntl
import hashlib
from html.parser import HTMLParser
import io
import json
import os
from pathlib import Path
import re
import signal
import shutil
import subprocess
import sys
import threading
import time
from urllib.error import HTTPError
from urllib.parse import urlencode, urljoin, urlparse
from zoneinfo import ZoneInfo

from front_end.neodata import token

CODE_ROOT = Path(__file__).resolve().parent
from front_end.paths import OIL_ROOT
ROOT = OIL_ROOT
TZ = ZoneInfo('Asia/Shanghai')
USER_AGENT = 'FutureSignal-Independent-Supplyment/1.0'
MAX_BYTES = 12 * 1024 * 1024


def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def sha(value):
    if not isinstance(value, bytes):
        value = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    return hashlib.sha256(value).hexdigest()


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    os.chmod(temp, 0o600)
    temp.replace(path)


def transport(url, *, method='GET', headers=None, body=None, max_bytes=MAX_BYTES):
    executable = shutil.which('node')
    if executable is None:
        raise RuntimeError('node_https_transport_required')
    if not 0 < max_bytes <= 32 * 1024 * 1024:
        raise ValueError('invalid_response_size_limit')
    request = dict(url=url, method=method, headers=headers or {'User-Agent': USER_AGENT}, timeout_ms=25000, max_bytes=max_bytes)
    if body is not None:
        request['body'] = body
    response = subprocess.run([executable, str(CODE_ROOT/'https_transport.mjs')], input=json.dumps(request),
                              capture_output=True, text=True, timeout=32)
    data = json.loads(response.stdout)
    if response.returncode or data.get('error'):
        raise RuntimeError('verified_https_transport_failed')
    if not 200 <= data['status'] < 300:
        raise HTTPError(url, data['status'], 'source_http_error', None, None)
    return base64.b64decode(data['body_base64']), data['headers']


def http(url, kind=None, *, max_bytes=MAX_BYTES):
    raw, headers = transport(url, max_bytes=max_bytes)
    headers = {key: value for key, value in headers.items() if key in ['Content-Type', 'Last-Modified', 'ETag']}
    if not raw or len(raw) > max_bytes:
        raise ValueError('empty_or_oversized_source')
    if any(marker in raw[:100000] for marker in [b'Access Denied', '人机识别'.encode(), '向右滑动'.encode()]):
        raise ValueError('source_access_challenge')
    if kind == 'pdf' and not raw.startswith(b'%PDF'):
        raise ValueError('not_a_pdf')
    if kind == 'json':
        json.loads(raw)
    return {'url': url, 'body': raw, 'headers': headers}


class DataClient:
    def __init__(self):
        self.key, self.session, self.serial = token(), None, 0

    def _rpc(self, method, params, notification=False):
        self.serial += 1
        payload = {'jsonrpc': '2.0', 'method': method, 'params': params}
        if not notification:
            payload['id'] = self.serial
        headers = {'Authorization': 'Bearer ' + self.key, 'Content-Type': 'application/json',
                   'Accept': 'application/json, text/event-stream'}
        if self.session:
            headers['Mcp-Session-Id'] = self.session
        raw, response_headers = transport('https://neodata.tencent.com/proxy/mcp', method='POST',
                                          headers=headers, body=json.dumps(payload, ensure_ascii=False))
        self.session = response_headers.get('Mcp-Session-Id', self.session)
        if notification:
            return {}
        text = raw.decode('utf-8')
        try:
            data = json.loads(text)
        except ValueError:
            data = next(json.loads(line[5:].strip()) for line in text.splitlines()
                        if line.startswith('data:') and line[5:].strip().startswith('{'))
        if data.get('id') != self.serial or 'error' in data or not isinstance(data.get('result'), dict):
            raise ValueError('invalid_provider_rpc_response')
        return data['result']


def client():
    c = DataClient()
    c._rpc('initialize', {'protocolVersion': '2025-03-26', 'capabilities': {},
                         'clientInfo': {'name': 'future-signal-independent-supplyment', 'version': '1.0'}})
    c._rpc('notifications/initialized', {}, notification=True)
    return c


def rpc(c, tool, arguments):
    result = c._rpc('tools/call', {'name': tool, 'arguments': arguments})
    for block in result.get('content', []):
        if block.get('type') != 'text':
            continue
        try:
            data = json.loads(block['text'])
        except (ValueError, KeyError):
            continue
        if data.get('status') != 'success' or not isinstance(data.get('result'), list):
            raise ValueError('provider_did_not_return_successful_rows')
        if len(data['result']) >= 100:
            raise ValueError('possible_provider_100_row_truncation')
        return data['result'], {'url': 'https://neodata.tencent.com/proxy/mcp',
                                'tool': tool, 'arguments': arguments, 'body': json.dumps(data, ensure_ascii=False).encode()}
    raise ValueError('invalid_provider_response')


def number(value):
    if value is None or isinstance(value, bool):
        raise ValueError('missing_numeric_value')
    try:
        result = Decimal(str(value).replace(',', '').strip())
    except InvalidOperation:
        raise ValueError('invalid_numeric_value') from None
    if not result.is_finite():
        raise ValueError('nonfinite_numeric_value')
    return result


def artifact(job, metric, folder, period, data, raw, **meta):
    return dict(family=job['family'], metric=metric, folder=folder, period=period,
                source_label=job['source_label'], data=data, raw=raw, **meta)


def collect_eia(job):
    from .time_audit import publisher_eia_time
    metadata = http('https://ir.eia.gov/wpsr/psw00.json', 'json')
    table2 = http('https://ir.eia.gov/wpsr/table2.csv')
    table4 = http('https://ir.eia.gov/wpsr/table4.csv')
    info = json.loads(metadata['body'])['metadata']
    tables = []
    for item in [table2, table4]:
        try:
            text = item['body'].decode('utf-8-sig')
        except UnicodeDecodeError:
            text = item['body'].decode('cp1252')
        tables.append(list(csv.reader(io.StringIO(text))))
    periods = []
    for rows, offset in zip(tables, [2, 1]):
        periods.append([datetime.strptime(rows[0][offset + i], '%m/%d/%y').date().isoformat() for i in [0, 1]])
    if periods[0] != periods[1] or periods[0][0] != info['time_period']['end_date']:
        raise ValueError('eia_report_tables_are_from_different_releases')
    specifications = [
        ('commercial_crude_ex_spr', '商业原油库存', tables[1], 'Commercial (Excluding SPR)', 1, 1000, 'thousand_barrels'),
        ('cushing_crude_stocks', '库欣原油库存', tables[1], 'Cushing', 1, 1000, 'thousand_barrels'),
        ('refinery_crude_inputs', '炼厂原油投入', tables[0], 'Crude Oil Inputs', 2, 1, 'thousand_barrels_per_day'),
    ]
    output = []
    for metric, folder, rows, label, offset, scale, unit in specifications:
        matches = [row for row in rows if len(row) > offset + 2 and row[offset - 1].strip() == label]
        if len(matches) != 1:
            raise ValueError('eia_metric_missing_or_ambiguous')
        row = matches[0]
        values = [number(row[offset + i]) * scale for i in [0, 1]]
        if any(value < 0 for value in values):
            raise ValueError('negative_eia_level')
        data = {'unit': unit, 'records': [{'period_end': day, 'value': str(value),
                'role': 'current_report_week' if i == 0 else 'comparison_value_in_current_report'}
                for i, (day, value) in enumerate(zip(periods[0], values))],
                'source_reported_change': str(number(row[offset + 2]) * scale),
                'difference_of_rounded_levels': str(values[0] - values[1]),
                'rounding_note': 'Preserve the EIA reported change; independent rounding can differ from subtracting displayed levels.'}
        if metric == 'commercial_crude_ex_spr':
            us = json.loads(metadata['body'])['data']['U.S.']
            latest = next(row for row in us['time_series'] if row['date'] == periods[0][0])
            if us['units'] != 'thousand barrels' or abs(number(latest['value']) - values[0]) > 1:
                raise ValueError('eia_stock_unit_cross_check_failed')
        output.append(artifact(job, metric, folder, periods[0][0], data, [metadata, table2, table4],
                               source_release_date=info['release_date'], source_release_time=info.get('release_time'),
                               publisher_reported_release_at=publisher_eia_time(info),
                               source_timezone='America/New_York', first_release_vintage_verified=False))
    return output


def collect_macro(job):
    today = datetime.now(TZ).date()
    arguments = {'indicator_name': job['indicator_name'], 'indicator_type': job['indicator_type'],
                 'start_date': job.get('start_date', (today - timedelta(days=job.get('lookback_days', 90))).isoformat()).replace('-', ''), 'end_date': today.strftime('%Y%m%d')}
    rows, raw = rpc(client(), 'macro_indicator_data', arguments)
    if not rows:
        raise ValueError('indicator_has_no_data')
    records = []
    for row in rows:
        if row.get('indicator_name') != job['indicator_name'] or row.get('info_source') != job['provider'] or row.get('unit') != job['unit']:
            raise ValueError('indicator_identity_source_or_unit_changed')
        day = datetime.strptime(row['end_date'], '%Y%m%d').date().isoformat()
        published = datetime.strptime(row['publish_date'], '%Y%m%d').date().isoformat()
        records.append(dict(period_end=day, source_publish_date=published, value=str(number(row['value'])), unit=row['unit']))
    records.sort(key=lambda row: (row['period_end'], row['source_publish_date']))
    sample = (dict(sample_policy=job['sample_policy']) if 'sample_policy' in job else
              dict(sample_methodology_verified=job.get('sample_methodology_verified', False)))
    return [artifact(job, job.get('metric',job['id']), job['folder'], records[-1]['period_end'], {'indicator_name': job['indicator_name'],
                'provider': job['provider'], 'records': records, 'scope': job['scope']}, [raw],
                geography_verified=job.get('geography_verified', True),
                first_release_vintage_verified=False, **sample)]


def collect_meti_history(job):
    from .meti_history import collect
    return collect(job, sys.modules[__name__])


def completed_china_day():
    current = datetime.now(TZ)
    return current.date() if current.hour >= 16 else current.date() - timedelta(days=1)


def collect_sc_settlements(job):
    latest = completed_china_day()
    by_contract, raws, days, missing = defaultdict(list), [], [], []
    for offset in range(28):
        day = latest - timedelta(days=offset)
        if day.weekday() > 4:
            continue
        text = day.strftime('%Y%m%d')
        url = 'https://www.ine.cn/data/tradedata/future/dailydata/kx' + text + '.dat'
        try:
            raw = http(url, 'json')
        except HTTPError as error:
            if error.code == 404:
                missing.append(day.isoformat()); continue
            raise
        data = json.loads(raw['body'])
        if str(data.get('report_date', '')).replace('-', '') != text:
            raise ValueError('exchange_report_date_mismatch')
        rows = [row for row in data.get('o_curinstrument', []) if row.get('PRODUCTID') == 'sc_f'
                and re.fullmatch(r'\d{2}(?:0[1-9]|1[0-2])', str(row.get('DELIVERYMONTH', '')).strip())]
        if not rows:
            missing.append(day.isoformat()); continue
        identifiers = set()
        for row in rows:
            code = 'SC' + row['DELIVERYMONTH'] + '.INE'
            if code in identifiers:
                raise ValueError('duplicate_month_contract')
            identifiers.add(code)
            price = number(row['SETTLEMENTPRICE'])
            if price <= 0:
                raise ValueError('invalid_settlement')
            by_contract[code].append(dict(trading_day=day.isoformat(), settlement=str(price), unit='CNY_per_barrel',
                                          contract=code, price_field='SETTLEMENTPRICE'))
        raws.append(raw); days.append(day.isoformat())
        if len(days) == 6:
            break
    if len(days) < 6:
        raise ValueError('fewer_than_six_observed_sc_settlement_days')
    return [artifact(job, code + '_settlements', job['folder'], days[-1] + '_to_' + days[0],
                {'contract': code, 'records': sorted(rows, key=lambda row: row['trading_day']),
                 'observation_count': len(rows), 'six_observations_available': len(rows) == 6,
                 'unverified_calendar_gaps': missing, 'continuous_contract': False,
                 'contract_selection': 'No host contract selected; retain each exact monthly contract separately.'}, raws)
            for code, rows in sorted(by_contract.items())]


def warehouse_total(rows, expected_day):
    selected = [row for row in rows if row.get('variety_code') == 'SC.INE'
                and row.get('wr_stat_type_name') == '按仓库统计']
    if not selected:
        raise ValueError('no_warehouse_level_rows')
    identifiers = [row.get('warehouse_code') for row in selected]
    if any(not value for value in identifiers) or len(identifiers) != len(set(identifiers)):
        raise ValueError('missing_or_duplicate_warehouse_identity')
    for row in selected:
        if row.get('trading_day') != expected_day or row.get('wr_unit_name') != '桶' or number(row['wrq']) < 0:
            raise ValueError('warehouse_date_or_unit_mismatch')
    return dict(trading_day=datetime.strptime(expected_day, '%Y%m%d').date().isoformat(),
                total_registered_warrants=str(sum((number(row['wrq']) for row in selected), Decimal(0))),
                unit='barrels', warehouse_count=len(selected), aggregation='warehouse rows only; region rows excluded',
                warehouses=selected)


def collect_sc_warehouse(job):
    c, records, raws, missing = client(), [], [], []
    latest = completed_china_day()
    for offset in range(28):
        day = latest - timedelta(days=offset)
        if day.weekday() > 4:
            continue
        text = day.strftime('%Y%m%d')
        rows, raw = rpc(c, 'get_futures_warehouse_delivery', {'variety_codes': 'SC.INE', 'view': 'warehouse',
                         'start_date': (day - timedelta(days=1)).strftime('%Y%m%d'),
                         'end_date': (day + timedelta(days=1)).strftime('%Y%m%d'), 'limit': 100})
        # Same-day queries returned empty; expand by one day on each side and
        # enforce the requested statistical day ourselves. Broad queries cap at 100 rows.
        rows = [row for row in rows if row.get('trading_day') == text]
        if not rows:
            missing.append(day.isoformat()); continue
        records.append(warehouse_total(rows, text)); raws.append(raw)
        if len(records) == 6:
            break
    if len(records) < 6:
        raise ValueError('fewer_than_six_observed_warehouse_days')
    records.reverse()
    return [artifact(job, job['id'], job['folder'], records[0]['trading_day'] + '_to_' + records[-1]['trading_day'],
                      {'records': records, 'unverified_calendar_gaps': missing,
                       'change_over_five_observed_intervals': str(number(records[-1]['total_registered_warrants']) - number(records[0]['total_registered_warrants']))}, raws)]


def collect_document(job):
    raw = http(job['url'], job.get('format'))
    return [artifact(job, job['id'], job['folder'], datetime.now(TZ).date().isoformat(),
                      {'document_url': job['url'], 'manual_review_required': True,
                       'numeric_or_event_signal_extracted': False, 'purpose': job['purpose']}, [raw])]


MONTHS = {month: index for index, month in enumerate(
    ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'], 1)}
MONTH_CODES = 'FGHJKMNQUVXZ'


def parse_cme_settlements(data, requested_day):
    """Reject stale dates, preliminary data, wrong products and truncated pages."""
    if data.get('tradeDate') != requested_day.strftime('%m/%d/%Y') or data.get('dsHeader') != 'Crude Oil Future':
        raise ValueError('cme_product_or_trade_date_mismatch')
    if data.get('reportType') != 'Final':
        raise ValueError('cme_report_not_final')
    rows = data.get('settlements')
    if data.get('empty') is True and rows == []:
        return {}
    if not isinstance(rows, list) or not rows or rows[-1].get('month') != 'Total':
        raise ValueError('cme_missing_total_possible_truncation')
    output = {}
    for row in rows[:-1]:
        match = re.fullmatch(r'([A-Z]{3}) (\d{2})', row.get('month', ''))
        if not match or match[1] not in MONTHS:
            raise ValueError('cme_unknown_month_label')
        month, year = MONTHS[match[1]], 2000 + int(match[2])
        contract = 'CL' + MONTH_CODES[month-1] + match[2] + '.NYMEX'
        if contract in output:
            raise ValueError('cme_duplicate_month_contract')
        output[contract] = dict(contract=contract, delivery_month=f'{year:04}-{month:02}',
            trading_day=requested_day.isoformat(), settlement=str(number(row['settle'])),
            unit='USD_per_barrel', price_field='settle', report_type='Final',
            source_update_time=data.get('updateTime'), source_update_timezone='America/Chicago')
    return output


def collect_cme_settlements(job):
    latest = datetime.now(ZoneInfo('America/Chicago')).date() - timedelta(days=1)
    by_contract, raws, missing, official_reports = defaultdict(dict), [], [], {}
    # Reuse retained records when CME's public rolling window no longer returns them.
    manifest_path = ROOT / 'latest_manifest.json'
    if manifest_path.exists():
        previous_files = json.loads(manifest_path.read_text()).get('jobs', {}).get(job['id'], {}).get('files', [])
        for relative in previous_files:
            entry = json.loads((ROOT/relative).read_text())
            for row in entry['data']['records']:
                retained = dict(row)
                retained.setdefault('retained_source_capture', relative)
                by_contract[row['contract']][row['trading_day']] = retained
    observed_at = now()
    for offset in range(14):
        day = latest - timedelta(days=offset)
        if day.weekday() > 4:
            continue
        url = 'https://www.cmegroup.com/CmeWS/mvc/Settlements/Futures/Settlements/425/FUT?' + urlencode(
            {'tradeDate': day.strftime('%m/%d/%Y'), 'pageSize': 500})
        raw = http(url, 'json')
        parsed = parse_cme_settlements(json.loads(raw['body']), day)
        if not parsed:
            missing.append(day.isoformat()); continue
        raws.append(raw)
        official_reports[day.isoformat()] = raw
        for contract, row in parsed.items():
            previous = by_contract[contract].get(row['trading_day'])
            row['first_observed_at'] = (previous.get('first_observed_at', observed_at)
                if previous and previous['settlement'] == row['settlement'] else observed_at)
            by_contract[contract][row['trading_day']] = row
    if not raws:
        raise ValueError('cme_no_recent_final_settlements')
    from .exchange_fixes import verified_wti_backfills
    backfill_raws, backfill_failures = [], []
    if job.get('verified_news_backfills'):
        try:
            backfills, backfill_raws = verified_wti_backfills(job, official_reports, sys.modules[__name__])
            for row in backfills:
                previous = by_contract[row['contract']].get(row['trading_day'])
                if previous and previous['settlement'] != row['settlement']:
                    raise ValueError('wti_backfill_conflicts_with_retained_settlement')
                if previous:
                    row['first_observed_at'] = previous.get('first_observed_at', row['first_observed_at'])
                by_contract[row['contract']][row['trading_day']] = row
        except Exception as error:
            backfill_failures.append(type(error).__name__)
    output = []
    for contract, mapping in sorted(by_contract.items()):
        records = sorted(mapping.values(), key=lambda row: row['trading_day'])[-6:]
        output.append(artifact(job, contract + '_settlements', job['folder'],
            records[0]['trading_day'] + '_to_' + records[-1]['trading_day'],
            {'contract': contract, 'records': records, 'observation_count': len(records),
             'six_observations_available': len(records) == 6, 'continuous_contract': False,
             'unavailable_public_report_dates': missing,
             'six_direct_CME_rows_available': len(records)==6 and all(row.get('record_origin') is None for row in records),
             'crosschecked_news_rows': sum(row.get('record_origin')=='FinancialJuice_crosschecked_to_CME' for row in records),
             'backfill_refresh_errors': backfill_failures,
             'calendar_verified': False, 'contract_selection': 'Each exact month is stored separately; no automatic front-month roll.'},
             raws + (backfill_raws if any(row.get('record_origin')=='FinancialJuice_crosschecked_to_CME' for row in records) else [])))
    return output


def ice_contract_month(label):
    match = re.fullmatch(r'([A-Za-z]{3})(\d{2})', label)
    if not match or match[1].upper() not in MONTHS:
        raise ValueError('ice_unknown_contract_month')
    return f'20{match[2]}-{MONTHS[match[1].upper()]:02}'


def parse_ice_history(data, market_id, completed_before):
    if str(data.get('marketId')) != str(market_id) or not isinstance(data.get('bars'), list):
        raise ValueError('ice_market_identity_mismatch')
    records, seen = [], set()
    for bar in data['bars']:
        if not isinstance(bar, list) or len(bar) != 2:
            raise ValueError('ice_unknown_history_schema')
        day = datetime.strptime(bar[0], '%a %b %d %H:%M:%S %Y').date()
        if day in seen:
            raise ValueError('ice_duplicate_history_day')
        seen.add(day)
        if day >= completed_before:
            continue
        records.append(dict(trading_day=day.isoformat(), historical_price=str(number(bar[1])), unit='USD_per_barrel'))
    if not records:
        raise ValueError('ice_no_completed_daily_prices')
    return sorted(records, key=lambda row: row['trading_day'])


def fixed_ice_spread(near, far, near_month, far_month):
    year, month = map(int, near_month.split('-'))
    expected = f'{year + (month == 12):04}-{1 if month == 12 else month + 1:02}'
    if expected != far_month:
        raise ValueError('ice_pair_is_not_adjacent')
    near_map = {row['trading_day']: row for row in near}
    far_map = {row['trading_day']: row for row in far}
    days = sorted(near_map.keys() & far_map.keys())[-6:]
    return [{'trading_day': day, 'near_delivery_month': near_month, 'far_delivery_month': far_month,
             'near_price': near_map[day]['historical_price'], 'far_price': far_map[day]['historical_price'],
             'near_minus_far': str(number(near_map[day]['historical_price']) - number(far_map[day]['historical_price'])),
             'unit': 'USD_per_barrel'} for day in days]


def collect_ice_history(job):
    contracts_raw = http('https://www.ice.com/marketdata/api/productguide/charting/contract-data?productId=254&hubId=403', 'json')
    contracts = json.loads(contracts_raw['body'])
    if not isinstance(contracts, list) or not contracts:
        raise ValueError('ice_no_monthly_contracts')
    selected, ids = {}, set()
    for row in contracts:
        month = ice_contract_month(row['marketStrip'])
        market_id = row['marketId']
        if month in selected or market_id in ids:
            raise ValueError('ice_duplicate_contract_identity')
        selected[month] = market_id; ids.add(market_id)
    selected = dict(sorted(selected.items())[:job.get('max_months', 24)])
    today = datetime.now(ZoneInfo('Europe/London')).date()
    history, raw_by_month = {}, {}
    for month, market_id in selected.items():
        raw = http('https://www.ice.com/marketdata/api/productguide/charting/data/historical?' + urlencode(
                   {'marketId': market_id, 'historicalSpan': 1}), 'json')
        history[month] = parse_ice_history(json.loads(raw['body']), market_id, today)
        raw_by_month[month] = raw
    output = []
    for month, records in history.items():
        code = 'BRN' + month.replace('-', '') + '.ICE'
        output.append(artifact(job, code + '_historical_price_candidate', job['folder'], records[-1]['trading_day'],
            {'contract': code, 'delivery_month': month, 'market_id': selected[month], 'records': records,
             'six_observations_available': len(records) >= 6, 'continuous_contract': False,
             'source_price_field': 'bars[][1]', 'settlement_semantics_verified': False,
             'strategy_ready': False,
             'limitation': 'Official ICE monthly history; API labels values as chart prices, not settlement. Do not relabel or substitute for required settlements until semantics are verified.'},
            [contracts_raw, raw_by_month[month]]))
    near_month, far_month = job['fixed_pair']
    if near_month not in history or far_month not in history:
        raise ValueError('ice_fixed_month_pair_unavailable_no_auto_roll')
    records = fixed_ice_spread(history[near_month], history[far_month], near_month, far_month)
    if len(records) != 6:
        raise ValueError('ice_fewer_than_six_common_pair_days')
    output.append(artifact(job, 'BRN' + near_month.replace('-', '') + '_' + far_month.replace('-', '') + '_spread_candidate',
        '固定月份月差_待核验结算口径', records[0]['trading_day'] + '_to_' + records[-1]['trading_day'],
        {'fixed_pair': [near_month, far_month], 'records': records, 'formula': 'near historical price minus far historical price',
         'change_over_five_observed_intervals': str(number(records[-1]['near_minus_far']) - number(records[0]['near_minus_far'])),
         'settlement_semantics_verified': False, 'strategy_ready': False, 'automatic_roll': False},
        [contracts_raw, raw_by_month[near_month], raw_by_month[far_month]]))
    return output


class PublicArticleParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.skip = 0; self.parts = []; self.links = []; self.title = None; self.json_ld = []
        self.in_ld = False; self.ld_parts = []

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if tag in ['script', 'style', 'svg']:
            self.skip += 1
        if tag == 'script' and attributes.get('type') == 'application/ld+json':
            self.in_ld = True; self.ld_parts = []
        if tag == 'a' and attributes.get('href'):
            self.links.append(attributes['href'])
        if tag == 'meta' and attributes.get('property') == 'og:title':
            self.title = attributes.get('content')

    def handle_endtag(self, tag):
        if tag == 'script' and self.in_ld:
            try:
                self.json_ld.append(json.loads(''.join(self.ld_parts)))
            except ValueError:
                pass
            self.in_ld = False
        if tag in ['script', 'style', 'svg']:
            self.skip = max(0, self.skip - 1)

    def handle_data(self, value):
        if self.in_ld:
            self.ld_parts.append(value)
        if not self.skip and value.strip():
            self.parts.append(value.strip())


def collect_public_briefings(job):
    index = http(job['index_url'])
    parser = PublicArticleParser(); parser.feed(index['body'].decode('utf-8'))
    candidates = list(job.get('seed_urls', []))
    for href in parser.links:
        url = urljoin(job['index_url'], href).split('?')[0].split('#')[0]
        parsed = urlparse(url)
        if parsed.hostname == 'www.kpler.com' and parsed.path.startswith('/blog/') and any(
            word in parsed.path.lower() for word in job['url_keywords']):
            candidates.append(url)
    # Keep seeded historical evidence and add the latest index discoveries.
    candidates = list(dict.fromkeys(candidates))[:job.get('max_articles', 6)]
    if not candidates:
        raise ValueError('public_briefing_no_matching_articles')
    output = []
    for url in candidates:
        if urlparse(url).hostname not in ['www.kpler.com', 'cn.kpler.com']:
            raise ValueError('unexpected_public_briefing_host')
        raw = http(url)
        article = PublicArticleParser(); article.feed(raw['body'].decode('utf-8'))
        if not article.title:
            raise ValueError('public_article_missing_title')
        body = '\n'.join(article.parts)
        # Store visible evidence for review; never infer a numerical series from prose.
        dates = []
        def visit(value):
            if isinstance(value, dict):
                if value.get('@type') in ['Article', 'BlogPosting']:
                    dates.append({key: value.get(key) for key in ['datePublished', 'dateModified']})
                for item in value.values():
                    visit(item)
            elif isinstance(value, list):
                for item in value:
                    visit(item)
        for value in article.json_ld:
            visit(value)
        slug = urlparse(url).path.rsplit('/', 1)[-1][:110]
        output.append(artifact(job, slug, job['folder'], datetime.now(TZ).date().isoformat(),
            {'title': article.title, 'url': url, 'visible_text_for_review': body,
             'source_date_claims': dates, 'language': 'en', 'manual_review_required': True,
             'numeric_series_extracted': False, 'strategy_ready': False,
             'limitation': job['scope']}, [index, raw]))
    return output


def collect_multiple_sources(job):
    from .multi_source import collect
    return collect(job, sys.modules[__name__])


def collect_exchange_official(job):
    from .exchange_fixes import collect_ice_official
    return collect_ice_official(job, sys.modules[__name__])


def collect_release_calendar(job):
    from .time_audit import collect_calendar
    return collect_calendar(job, sys.modules[__name__])


def collect_fact_evidence(job):
    from .time_audit import collect_news_evidence
    return collect_news_evidence(job, sys.modules[__name__])


def collect_maritime_documents(job):
    from .maritime_documents import collect
    return collect(job, sys.modules[__name__])


def collect_year_history(job):
    from .year_history import collect_sc_year
    return collect_sc_year(job)


HANDLERS = {'eia_weekly': collect_eia, 'macro': collect_macro, 'meti_history': collect_meti_history, 'sc_settlements': collect_sc_settlements,
            'sc_warehouse': collect_sc_warehouse, 'document': collect_document,
            'cme_settlements': collect_cme_settlements, 'ice_history': collect_ice_history,
            'public_briefings': collect_public_briefings, 'multi_source': collect_multiple_sources,
            'ice_official_settlements': collect_exchange_official,
            'eia_release_calendar': collect_release_calendar, 'eia_fact_evidence': collect_fact_evidence,
            'official_maritime_documents': collect_maritime_documents, 'sc_year_history': collect_year_history}


def store_capture(root, entry, state):
    family, metric, period = entry['family'], entry['metric'], entry['period']
    signature = sha({key: value for key, value in entry.items() if key != 'raw'})
    # Raw byte digests also catch revisions of a document or an underlying table.
    signature = sha([signature, [sha(raw['body']) for raw in entry['raw']]])
    key = family + '/' + metric + '/' + period + '/' + signature
    if key in state.setdefault('captures', {}):
        return state['captures'][key], False
    captured = now(); stamp = datetime.fromisoformat(captured).strftime('%Y%m%dT%H%M%SZ')
    raw_files = []
    for raw in entry['raw']:
        content_sha = sha(raw['body'])
        raw_key = family + '/' + content_sha
        relative = state.setdefault('raw_files', {}).get(raw_key)
        if relative is None:
            suffix = 'pdf' if raw['body'].startswith(b'%PDF') else 'json' if raw['body'].lstrip()[:1] in [b'{', b'['] else 'txt'
            relative = family + '/raw/' + entry['source_label'] + '_' + stamp + '_' + content_sha[:12] + '.' + suffix
            path = root / relative; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(raw['body'])
            os.chmod(path, 0o600); state['raw_files'][raw_key] = relative
        raw_files.append(dict(path=relative, sha256=content_sha, url=raw['url'],
                              **{k: raw[k] for k in ['tool', 'arguments', 'headers'] if k in raw}))
    envelope = {key: value for key, value in entry.items() if key != 'raw'}
    envelope.update(captured_at=captured, first_observed_at=captured, available_at=captured,
                    availability_basis='first_observed_at_this_collector', historical_first_release_verified=False,
                    content_sha256=signature, raw_sources=raw_files,
                    isolation='Independent Macro News archive; not merged into main news or technical indicator tables.')
    relative = family + '/data/' + entry['folder'] + '/' + entry['source_label'] + '_' + metric + '_' + period + '_' + stamp + '_' + signature[:8] + '.json'
    from front_end.data_requirements import annotation
    envelope.update(annotation(metric, family, relative))
    data=entry.get('data',{})
    event=bool(data.get('document_url') or data.get('url') or metric in ('eia_release_schedule','eia_fact_news_evidence'))
    envelope['storage_domain']='macro_news' if event else 'macro_factors'
    if Path(root).resolve() == OIL_ROOT.resolve() and event:
        from front_end.paths import MACRO_NEWS_ROOT, news_source_name
        relative = os.path.relpath(MACRO_NEWS_ROOT / 'sources' / 'data' / news_source_name(entry['folder'],Path(relative).name), root)
    atomic_json(root / relative, envelope)
    state['captures'][key] = relative
    return relative, True


def run_once(root=ROOT, force=False):
    root = Path(root)
    config_root = CODE_ROOT if root.resolve() == OIL_ROOT.resolve() else root
    config = json.loads((config_root / 'sources.json').read_text())
    state_dir = root / '_state'; state_dir.mkdir(parents=True, exist_ok=True)
    path = state_dir / 'state.json'
    state = json.loads(path.read_text()) if path.exists() else {'jobs': {}, 'captures': {}, 'raw_files': {}}
    started = time.time()
    jobs = [job for job in config['jobs'] if job.get('enabled', True)
            and (force or started - state['jobs'].get(job['id'], {}).get('last_attempt_epoch', 0) >= job['interval_seconds'])]
    results = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        active = {pool.submit(HANDLERS[job['kind']], job): job for job in jobs}
        for future in as_completed(active):
            job = active[future]
            previous = state['jobs'].get(job['id'], {})
            record = dict(previous, job_id=job['id'], family=job['family'], last_attempt_at=now(), last_attempt_epoch=started)
            try:
                artifacts = future.result()
                files, changed = [], 0
                for entry in artifacts:
                    relative, fresh = store_capture(root, entry, state); files.append(relative); changed += fresh
                record.update(status='ok', last_success_at=now(), files=files, new_captures=changed,
                              error=None, http_status=None, validation_error=None, previous_success_preserved=False)
            except Exception as error:
                # Keep prior good files; no provider bodies, credentials or request headers in logs.
                record.update(status='retry_pending', error=type(error).__name__, http_status=getattr(error, 'code', None),
                              validation_error=str(error) if isinstance(error, ValueError) and re.fullmatch(r'[a-z0-9_]{1,80}', str(error)) else None,
                              previous_success_preserved=bool(previous.get('last_success_at')))
            state['jobs'][job['id']] = record; results.append(record)
            atomic_json(path, state)
    manifest = {'updated_at': now(), 'mode': 'independent_macro_news', 'registered_with_frontend': True, 'imports_into_news': False,
                'jobs': state['jobs'], 'last_run_jobs': len(jobs), 'unique_capture_count': len(state['captures']),
                'last_collector_pid': os.getpid()}
    atomic_json(root / 'latest_manifest.json', manifest)
    if root.resolve() == OIL_ROOT.resolve() and any(r.get('new_captures') for r in results):
        from front_end.macro_news_content import crawl_documents
        crawl_documents()
    return manifest


def main():
    from front_end.paths import ensure_workspace_layout
    ensure_workspace_layout()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--watch', action='store_true', help='Check configured source schedules every five minutes')
    parser.add_argument('--force', action='store_true', help='Fetch all enabled sources, ignoring polling intervals')
    args = parser.parse_args()
    state_dir = ROOT / '_state'; state_dir.mkdir(exist_ok=True)
    stop = threading.Event()
    for sig in [signal.SIGTERM, signal.SIGINT]:
        signal.signal(sig, lambda *_: stop.set())
    with (state_dir / 'collector.lock').open('a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        lock.seek(0); lock.truncate(); lock.write(str(os.getpid())); lock.flush()
        if args.watch:
            atomic_json(state_dir / 'worker.json', {'pid': os.getpid(), 'started_at': now(),
                        'check_interval_seconds': 300, 'mode': 'independent_periodic_collection'})
        try:
            while not stop.is_set():
                try:
                    result = run_once(force=args.force)
                except Exception as error:
                    # A broken response/configuration must not permanently stop periodic collection.
                    print(json.dumps({'at': now(), 'run_error': type(error).__name__}), flush=True)
                    if not args.watch:
                        raise
                    stop.wait(60)
                    continue
                print(json.dumps({'updated_at': result['updated_at'], 'jobs_checked': result['last_run_jobs'],
                                  'ok': sum(x['status'] == 'ok' for x in result['jobs'].values()),
                                  'retry_pending': sum(x['status'] != 'ok' for x in result['jobs'].values())}), flush=True)
                if not args.watch:
                    break
                args.force = False
                stop.wait(300)
        finally:
            lock.seek(0); lock.truncate(); lock.flush()


if __name__ == '__main__':
    main()
