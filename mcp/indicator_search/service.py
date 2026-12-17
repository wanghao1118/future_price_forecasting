"""Indicator Search: contract-specific OHLCV with a two-stage time gate."""

import argparse
from collections import Counter
from datetime import date, datetime, timezone
import json
import math
from pathlib import Path
import re
import sys
import uuid

from front_end.indicator_archive import canonical, digest, timestamp, utc_now, write_json
from front_end.market_data import CONTRACTS, PERIODS, MarketData, MarketDataError
from front_end.paths import MACRO_SOURCES_ROOT, OPS_RUNTIME_ROOT
from .agents.time_gate import audit, MODEL, temporal_reason, validate_interval

FIELDS = ('open', 'high', 'low', 'close', 'volume', 'open_interest')
SUPPORTED_PROTOCOLS = ('2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05')
TOOL = dict(name='indicator_search', title='Indicator Search',
    description=('按具体月份合约名称或代码查询区间 K 线、成交量和持仓量。必填 contract_name、start_date、end_date、'
                 'data_cutoff（含时区，严格早于该时间）。日期按来源交易日且包含两端；period 默认 1d。'
                 '先调用 list_indicator_contracts 查看精确合约。仅返回完整周期且经独立 Time Gate Agent 放行的指标值列表；'
                 '缺值保持 null，非法区间或审核失败无数值。历史行情可在截止后回溯获取，不保证历史原始版本或严格 PIT。'),
    inputSchema=dict(type='object', additionalProperties=False,
        properties=dict(contract_name=dict(type='string', minLength=1, maxLength=160),
                        start_date=dict(type='string', format='date'), end_date=dict(type='string', format='date'),
                        data_cutoff=dict(type='string', format='date-time', description='信息获取截止时间，必须明确时区；严格早于此时间'),
                        period=dict(type='string', enum=list(PERIODS), default='1d'),
                        indicators=dict(type='array', items=dict(type='string', enum=list(FIELDS)), minItems=1, maxItems=6, uniqueItems=True),
                        limit=dict(type='integer', minimum=1, maximum=240, default=100),
                        offset=dict(type='integer', minimum=0, maximum=100000, default=0)),
        required=['contract_name', 'start_date', 'end_date', 'data_cutoff']),
    annotations=dict(readOnlyHint=True, destructiveHint=False, openWorldHint=True))
LIST_TOOL = dict(name='list_indicator_contracts', title='Indicator Search 合约目录',
    description='列出可查询的具体月份合约名称、代码、ID、周期及指标；不返回行情数值。',
    inputSchema=dict(type='object', additionalProperties=False, properties={}),
    annotations=dict(readOnlyHint=True, destructiveHint=False, openWorldHint=False))


def _key(value):
    return re.sub(r'[\s_\-/（）()]', '', value).casefold()


def resolve_contract(name):
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 160:
        raise ValueError('contract_name_required')
    wanted, matches = _key(name), []
    for spec in CONTRACTS.values():
        names = [spec['id'], spec['code'], spec['name'], spec['familyId'],
                 spec['name'] + spec['label'], spec['name'] + spec['month'],
                 spec['familyId'] + spec['month'], spec['name'] + spec['code']]
        if wanted in {_key(value) for value in names}:
            matches.append(spec)
    if len(matches) != 1:
        raise ValueError('ambiguous_contract_name' if matches else 'unknown_contract_name')
    return dict(matches[0])


def parse_request(arguments):
    schema = TOOL['inputSchema']
    if (not isinstance(arguments, dict) or set(arguments) - set(schema['properties'])
            or not set(schema['required']).issubset(arguments)):
        raise ValueError('invalid_arguments')
    contract = resolve_contract(arguments['contract_name'])
    for field in ('start_date', 'end_date'):
        value = arguments[field]
        if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
            raise ValueError('invalid_date_range')
        date.fromisoformat(value)
    cutoff = timestamp(arguments['data_cutoff'])
    period = arguments.get('period', '1d')
    if not isinstance(period, str) or period not in PERIODS:
        raise ValueError('invalid_period')
    fields = arguments.get('indicators', list(FIELDS))
    if (not isinstance(fields, list) or not 1 <= len(fields) <= len(FIELDS)
            or any(not isinstance(field, str) or field not in FIELDS for field in fields)
            or len(set(fields)) != len(fields)):
        raise ValueError('invalid_indicators')
    limit, offset = arguments.get('limit', 100), arguments.get('offset', 0)
    if type(limit) is not int or not 1 <= limit <= 240 or type(offset) is not int or not 0 <= offset <= 100000:
        raise ValueError('invalid_pagination')
    return dict(contract_id=contract['id'], contract_code=contract['code'],
                start_date=arguments['start_date'], end_date=arguments['end_date'],
                cutoff_utc=cutoff.isoformat(), period=period, indicators=fields, limit=limit, offset=offset)


def valid_values(row):
    for field in FIELDS:
        value = row.get(field)
        if value is None and field in ('volume', 'open_interest'):
            continue
        if type(value) not in (int, float) or not math.isfinite(value):
            return False
        if field in ('volume', 'open_interest') and value < 0:
            return False
    return row['high'] >= max(row['open'], row['close'], row['low']) and row['low'] <= min(row['open'], row['close'])


class IndicatorSearch:
    def __init__(self, provider=None, directory=None, reviewer=None, max_cutoff=None):
        self.provider = provider if provider is not None else MarketData()
        self.directory = Path(directory) if directory is not None else OPS_RUNTIME_ROOT / 'indicator-search'
        self.reviewer = reviewer
        self.max_cutoff = timestamp(max_cutoff).isoformat() if max_cutoff is not None else None

    def list(self):
        contracts = [dict(id=c['id'], code=c['code'], name=c['name'] + c['label'],
                          family=c['familyId'], month=c['month'], exchange=c['exchange'], price_unit=c['unit'])
                     for c in CONTRACTS.values()]
        return dict(status='ok', name='Indicator Search', contracts=contracts, total=len(contracts),
                    periods=list(PERIODS), indicators=list(FIELDS))

    def call(self, arguments):
        request_id = uuid.uuid4().hex
        work = self.directory / 'requests' / request_id
        result = dict(status='unavailable', request_id=request_id, rows=[], returned_count=0)
        request = None
        try:
            request = parse_request(arguments)
            spec = CONTRACTS[request['contract_id']]
            zone = 'Asia/Shanghai' if spec['familyId'] in {'SC', 'AU'} else 'America/New_York'
            interval = validate_interval(request, zone, self.max_cutoff)
            write_json(work / 'request.json', request)
            payload = self.provider.get(spec['id'], request['period'])
            if (not isinstance(payload, dict) or payload.get('contract', {}).get('id') != spec['id']
                    or payload['contract'].get('code') != spec['code'] or payload.get('period') != request['period']
                    or payload.get('source', {}).get('timezone') != zone or not isinstance(payload.get('bars'), list)):
                raise ValueError('source_identity_mismatch')
            fetched_at = timestamp(payload['fetched_at']).isoformat()
            if timestamp(fetched_at) > utc_now():
                raise ValueError('future_source_capture')
            source_hash = digest(payload)
            # Full source response remains private: it may contain post-cutoff bars.
            write_json(work / 'source.json', payload)
            candidates, rejected = [], Counter()
            seen = set()
            for row in payload['bars']:
                if not isinstance(row, dict) or not valid_values(row):
                    rejected['invalid_values'] += 1
                    continue
                reason, bound = temporal_reason(row, request, fetched_at, zone)
                if reason:
                    rejected[reason] += 1
                    continue
                observation = dict(date=row['trading_date'], **{field: row.get(field) for field in request['indicators']})
                if request['period'] == '1h':
                    observation['time_utc'] = datetime.fromtimestamp(row['time'] / 1000, timezone.utc).isoformat()
                identity = observation.get('time_utc', observation['date'])
                if identity in seen:
                    raise ValueError('duplicate_bar_identity')
                seen.add(identity)
                candidate = dict(contract_id=spec['id'], contract_code=spec['code'], period=request['period'],
                    observation=observation, temporal_evidence=dict(completion_bound_utc=bound, fetched_at=fetched_at,
                        timezone=zone, source_capture_sha256=source_hash, historical_vintage_verified=False))
                candidates.append(dict(row_id=digest(candidate), **candidate))
            candidates.sort(key=lambda row: row['observation'].get('time_utc', row['observation']['date']))
            selected = candidates[request['offset']:request['offset'] + request['limit']]
            write_json(work / 'retrieval.json', dict(interval=interval, candidates=selected, rejected=dict(rejected)))
            review = audit(request, selected, work / 'agent', self.reviewer)
            decisions = {row['row_id']: row for row in review['decisions']}
            approved = [] if review['status'] == 'failed_closed' else [row for row in selected if decisions[row['row_id']]['safe']]
            rows = [dict(row_id=row['row_id'], **row['observation'],
                         completion_bound_utc=row['temporal_evidence']['completion_bound_utc']) for row in approved]
            following = request['offset'] + len(selected)
            result.update(status='unavailable' if review['status'] == 'failed_closed' else 'ok' if rows else 'no_results',
                contract=dict(id=spec['id'], code=spec['code'], name=spec['name'] + spec['label'], exchange=spec['exchange']),
                period=request['period'], indicators=request['indicators'], cutoff_utc=request['cutoff_utc'],
                interval=dict(start_date=request['start_date'], end_date=request['end_date'], timezone=zone),
                rows=rows, returned_count=len(rows),
                units=dict(price=spec['unit'], volume='provider_native_quantity', open_interest='provider_native_quantity'),
                source=dict(name=payload['source'].get('name'), url=payload['source'].get('url'),
                            fetched_at=fetched_at, capture_sha256=source_hash, stale=bool(payload.get('cache', {}).get('stale'))),
                availability_policy='completed_historical_bars; retrospective_provider_values; original_vintage_unverified',
                point_in_time_certified=False, coverage_complete=False,
                time_gate=dict(agent=review['agent'], model=MODEL, status=review['status'], checked=review['checked'],
                               accepted=len(rows), request_sha256=review['request_sha256']),
                pagination=dict(eligible_count=len(candidates), offset=request['offset'], examined_count=len(selected),
                                next_offset=following if following < len(candidates) else None),
                rejected=dict(hard=dict(rejected), agent=len(selected) - len(rows)))
            if review['status'] == 'failed_closed':
                result['reason'] = 'independent_agent_failed_closed'
        except ValueError as error:
            result['reason'] = str(error)
        except MarketDataError:
            result['reason'] = 'market_data_unavailable'
        except Exception:
            result['reason'] = 'service_failed_closed'
        write_json(work / 'response.json', result)
        write_json(work / 'receipt.json', dict(request_sha256=digest(request), response_sha256=digest(result)))
        return result


def service_row():
    return dict(id='indicator-search', name='Indicator Search', kind='audited-contract-indicator-search',
        transport='stdio', experiment_selectable=True,
        description='按具体合约和时间区间查询 K 线、成交量、持仓量；独立 Time Gate Agent 审核后返回指标值列表。',
        prompt=TOOL['description'], input_schema={key: value.get('description', value['type'])
                                                for key, value in TOOL['inputSchema']['properties'].items()},
        tools=[dict(name=tool['name'], description=tool['description']) for tool in (TOOL, LIST_TOOL)],
        client_config=dict(command='python3', args=[str(Path(__file__).resolve().with_name('main.py'))]),
        experiment_note='实验冻结具体月份行情缓存，逐题绑定宿主截止时间并保留独立 Time Gate 审核；与内置 search_indicators 分开调用。')


def serve(service, input_stream=None, output_stream=None):
    input_stream, output_stream = input_stream or sys.stdin, output_stream or sys.stdout
    initialized = False
    for line in input_stream:
        try:
            message = json.loads(line)
        except (ValueError, TypeError):
            output_stream.write(canonical(dict(jsonrpc='2.0', id=None, error=dict(code=-32700, message='Parse error'))) + '\n')
            output_stream.flush()
            continue
        reply = dict(jsonrpc='2.0', id=message.get('id') if isinstance(message, dict) else None)
        if (not isinstance(message, dict) or message.get('jsonrpc') != '2.0'
                or not isinstance(message.get('params', {}), dict)):
            reply['error'] = dict(code=-32600, message='Invalid request')
        elif 'id' not in message:
            continue
        else:
            method, params = message.get('method'), message.get('params', {})
            if method == 'initialize':
                protocol = params.get('protocolVersion')
                initialized = True
                reply['result'] = dict(protocolVersion=protocol if protocol in SUPPORTED_PROTOCOLS else SUPPORTED_PROTOCOLS[0],
                    capabilities=dict(tools=dict(listChanged=False)),
                    serverInfo=dict(name='Indicator Search', title='Indicator Search', version='1.0.0'),
                    instructions=TOOL['description'])
            elif method == 'ping':
                reply['result'] = {}
            elif not initialized:
                reply['error'] = dict(code=-32002, message='Initialize first')
            elif method == 'tools/list':
                reply['result'] = dict(tools=[TOOL, LIST_TOOL])
            elif method == 'tools/call':
                name, arguments = params.get('name'), params.get('arguments', {})
                if set(params) - {'name', 'arguments', '_meta'} or not isinstance(arguments, dict):
                    reply['error'] = dict(code=-32602, message='Invalid tool arguments')
                elif name not in {TOOL['name'], LIST_TOOL['name']}:
                    reply['error'] = dict(code=-32602, message='Unknown tool')
                elif name == LIST_TOOL['name'] and arguments:
                    reply['error'] = dict(code=-32602, message='No arguments allowed')
                else:
                    try:
                        result = service.list() if name == LIST_TOOL['name'] else service.call(arguments)
                    except Exception:
                        result = dict(status='unavailable', rows=[], returned_count=0, reason='service_failed_closed')
                    reply['result'] = dict(content=[dict(type='text', text=canonical(result))], structuredContent=result,
                                           isError=result['status'] == 'unavailable')
            else:
                reply['error'] = dict(code=-32601, message='Method not found')
        output_stream.write(canonical(reply) + '\n')
        output_stream.flush()


def main(argv=None):
    parser = argparse.ArgumentParser(description='Indicator Search stdio MCP')
    parser.add_argument('--cache-dir', default=str(MACRO_SOURCES_ROOT / 'market'))
    parser.add_argument('--audit-dir', default=str(OPS_RUNTIME_ROOT / 'indicator-search'))
    parser.add_argument('--max-cutoff', help='Optional immutable host cutoff; tool calls cannot widen it')
    args = parser.parse_args(argv)
    serve(IndicatorSearch(MarketData(args.cache_dir), args.audit_dir, max_cutoff=args.max_cutoff))


if __name__ == '__main__':
    main()
