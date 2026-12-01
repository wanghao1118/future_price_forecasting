"""indicator search: macro/factor/calendar MCP with pre-return leakage audit."""

import argparse
from collections import Counter
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import sys
import uuid
from zoneinfo import ZoneInfo

from newsdesk.indicator_archive import (IndicatorArchive, canonical, digest, timestamp, utc_now, write_json)
from newsdesk.indicator_time_gate_agent import audit, MODEL
from newsdesk.macro_data import MacroData, SPECS

ROOT = Path(__file__).resolve().parent
SUPPORTED_PROTOCOLS = ('2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05')
ALIASES = {
    'dxy': ['G1', 'G1 美元指数', 'DXY', '美元'],
    'us10y_real': ['G2', 'G2 美国 10 年 TIPS 实际收益率', '10年TIPS实际收益率'],
    'us10y': ['G2', 'G2 美国 10 年 TIPS 名义收益率', '美国10年TIPS名义收益率', '10年名义收益率'],
    'g8': ['G8', '人民币', 'USDCNY'],
    'economic_calendar': ['事件日历', '经济日历'],
}


def catalog():
    """Static identity metadata is discoverable without accessing any values."""
    return [dict(spec, aliases=ALIASES.get(key, [])) for key, spec in SPECS.items()]


def key(value):
    return re.sub(r'[\s_\-/（）()·]+', '', value).casefold()


def resolve(name, payloads=None):
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 160:
        raise ValueError('indicator_name_required')
    target = key(name)
    matches = set()
    for identifier, spec in SPECS.items():
        names = [identifier, spec['name'], spec['code'], spec.get('factor', ''), *ALIASES.get(identifier, [])]
        # Factor codes shared by multiple series intentionally remain ambiguous.
        prefix = re.match(r'^[GBR]\d+', spec['name'])
        if prefix:
            names.append(prefix.group())
        if target in {key(item) for item in names if item}:
            matches.add((identifier, None))
    if payloads:
        for identifier, payload in payloads.items():
            for view in streams(payload):
                if target in {key(view.get('name', '')), key(identifier + ':' + view.get('id', ''))}:
                    matches.add((identifier, None if view.get('id') in {'value', 'schedule'} else view['id']))
        if target == key('沪伦金价差'):
            matches.add(('g8', 'premium'))
    if len(matches) != 1:
        raise ValueError('ambiguous_indicator_name' if matches else 'unknown_indicator_name')
    return next(iter(matches))


TOOL = dict(name='indicator_search', title='indicator search',
    description=('查询宏观、黄金策略因子及事件日历。输入完整指标名称或ID、统计日期区间、带时区的可用截止时间。'
                 '仅返回截止前本机已抓取并存档、且经独立时间泄漏审核 agent 放行的数据；不可用或审核失败时无数值。'
                 '日期区间包括两端，月季数据按期末日期查询，事件按北京时间的发生日期查询。'
                 '不等同于原始发布版本数据库。完整名称列表见 list_indicators。'),
    inputSchema=dict(type='object', additionalProperties=False,
        properties=dict(indicator_name=dict(type='string', minLength=1, maxLength=160),
                        start_date=dict(type='string', format='date'), end_date=dict(type='string', format='date'),
                        data_cutoff=dict(type='string', format='date-time', description='精确截止时间，需明确时区；严格早于此时间'),
                        limit=dict(type='integer', minimum=1, maximum=240, default=100),
                        offset=dict(type='integer', minimum=0, maximum=100000, default=0)),
        required=['indicator_name', 'start_date', 'end_date', 'data_cutoff']),
    annotations=dict(readOnlyHint=True, destructiveHint=False, openWorldHint=True))
LIST_TOOL = dict(name='list_indicators', title='指标目录',
    description='列出 indicator search 支持的28组指标名称、ID、别名及缓存中子序列名称，不返回指标数值。',
    inputSchema=dict(type='object', additionalProperties=False, properties={}),
    annotations=dict(readOnlyHint=True, destructiveHint=False, openWorldHint=False))


def parse_request(arguments):
    schema = TOOL['inputSchema']
    if (not isinstance(arguments, dict) or set(arguments) - set(schema['properties'])
            or not set(schema['required']).issubset(arguments)):
        raise ValueError('invalid_arguments')
    for field in ('start_date', 'end_date'):
        value = arguments[field]
        if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
            raise ValueError('invalid_date_range')
        date.fromisoformat(value)
    if arguments['start_date'] > arguments['end_date']:
        raise ValueError('invalid_date_range')
    cutoff = timestamp(arguments['data_cutoff'])
    if cutoff > utc_now():
        raise ValueError('future_cutoff_not_supported')
    limit, offset = arguments.get('limit', 100), arguments.get('offset', 0)
    if type(limit) is not int or not 1 <= limit <= 240 or type(offset) is not int or not 0 <= offset <= 100000:
        raise ValueError('invalid_pagination')
    return dict(indicator_name=arguments['indicator_name'], start_date=arguments['start_date'],
                end_date=arguments['end_date'], cutoff_utc=cutoff.isoformat(), limit=limit, offset=offset)


def streams(payload):
    if payload['indicator']['id'] == 'economic_calendar':
        return [dict(id='schedule', name='美国事件日历', unit='事件', bars=payload.get('events', []))]
    if payload.get('views'):
        return [dict(v, unit=v.get('unit', payload['indicator']['unit'])) for v in payload['views']]
    if payload['indicator']['id'] == 'g8':
        return [dict(id='fx', name='G8 人民币汇率', unit='人民币/美元', bars=payload['series']['fx']),
                dict(id='premium', name='G8 沪伦金价差', unit='元/克', bars=payload['series']['premium'])]
    return [dict(id='value', name=payload['indicator']['name'], unit=payload['indicator']['unit'], bars=payload['bars'])]


def temporal_reason(row, snapshot, request, calendar=False):
    cutoff = timestamp(request['cutoff_utc'])
    captured = timestamp(snapshot['captured_at'])
    if captured >= cutoff:
        return 'capture_not_before_cutoff'
    if calendar:
        if row.get('time_verified') is not True or not row.get('source_url'):
            return 'unverified_schedule'
        try:
            observed = timestamp(row['schedule_observed_at'])
            timestamp(row['scheduled_at'])
        except (ValueError, KeyError, TypeError):
            return 'unknown_schedule_availability'
        if observed >= cutoff or observed > captured:
            return 'schedule_not_known_at_capture'
        if any(row.get(k) is not None for k in ('actual', 'actual_value', 'forecast', 'previous')):
            return 'unverified_calendar_values'
        return None
    try:
        day = date.fromisoformat(row['date'])
    except (ValueError, TypeError, KeyError):
        return 'unknown_observation_date'
    if row.get('is_current_date') is not False or row.get('provisional') is True:
        return 'incomplete_observation'
    # A date label never authorizes a realized observation in the future.
    if day > captured.astimezone(ZoneInfo('Asia/Shanghai')).date() or day > cutoff.astimezone(ZoneInfo('Asia/Shanghai')).date():
        return 'future_observation'
    for name, value in row.items():
        if not value or not ('publish' in name or name == 'available_at'):
            continue
        if not isinstance(value, str):
            return 'invalid_publication_evidence'
        try:
            if 'T' in value:
                published = timestamp(value)
                if published >= cutoff or published > captured:
                    return 'publication_not_known_at_capture'
            elif re.fullmatch(r'\d{8}', value):
                if datetime.strptime(value, '%Y%m%d').date() > captured.date():
                    return 'publication_not_known_at_capture'
            elif date.fromisoformat(value) > captured.date():
                return 'publication_not_known_at_capture'
        except ValueError:
            return 'invalid_publication_evidence'
    return None


class IndicatorSearch:
    def __init__(self, provider=None, directory=None, reviewer=None, max_cutoff=None, archive_directory=None, offline=False):
        self.provider = provider or MacroData()
        self.directory = Path(directory) if directory else self.provider.cache_dir.parent / 'indicator-search'
        # Provider refreshes and every MCP/audit directory share the same
        # durable source-version store. Moving request logs must not lose history.
        self.archive = IndicatorArchive(archive_directory or self.provider.cache_dir.parent / 'indicator-search' / 'snapshots')
        self.offline = offline
        self.reviewer = reviewer
        self.max_cutoff = timestamp(max_cutoff) if max_cutoff else None

    def payloads(self):
        result = {}
        for identifier in SPECS:
            cached = self.provider._read(identifier)
            if cached:
                result[identifier] = cached[0]
        return result

    def list(self):
        payloads = self.payloads()
        return dict(status='ok', indicators=[dict(row, series=[{k: v[k] for k in ('id', 'name', 'unit')}
                    for v in streams(payloads[row['id']])] if row['id'] in payloads else []) for row in catalog()])

    def call(self, arguments):
        request_id = uuid.uuid4().hex
        directory = self.directory / 'requests' / request_id
        result = dict(status='unavailable', request_id=request_id, rows=[], returned_count=0)
        try:
            request = parse_request(arguments)
            if self.max_cutoff is not None and timestamp(request['cutoff_utc']) > self.max_cutoff:
                raise ValueError('host_cutoff_exceeded')
            identifier, view_id = resolve(request['indicator_name'], self.payloads())
        except (ValueError, TypeError):
            # Identity choices are static metadata, never values from a rejected capture.
            result['error'] = dict(code='invalid_request', message='请使用目录中的完整指标名称、有效日期区间及带时区的历史截止时间。')
            return result
        result.update(request=request, indicator=SPECS[identifier])
        write_json(directory / 'request.json', request)
        source_state = 'cached'
        try:
            cache_path = self.provider.cache_dir / (identifier + '.json')
            if self.offline:
                source_state = 'frozen_archive_only'
            elif cache_path.exists():
                self.archive.capture(cache_path, SPECS[identifier])
            # Recent as-of requests also refresh the existing provider. A capture
            # made after the caller's cutoff cannot enter this response, but is
            # preserved for subsequent requests. Historical requests stay offline.
            if not self.offline and ((utc_now() - timestamp(request['cutoff_utc'])).total_seconds() < 300 or not cache_path.exists()):
                fresh = self.provider.get(identifier)
                source_state = 'stale_fallback' if fresh.get('cache', {}).get('stale') else 'provider_checked'
            if not self.offline:
                self.archive.capture(cache_path, SPECS[identifier])
        except Exception:
            source_state = 'current_source_unavailable'
        snapshot = self.archive.select(SPECS[identifier], timestamp(request['cutoff_utc']))
        result['source_status'] = source_state
        result['time_gate'] = dict(model=MODEL, checked=0, accepted=0, status='not_needed_no_candidates')
        result['limitations'] = ['本机抓取版本证明截止前可用，不证明原始首发时刻或历史未修订版本。',
                                '未完成观测不返回；历史截止前无存档则无数据。',
                                '未核实具体时刻的待定日历不返回；空列表不代表没有事件。']
        if snapshot is None:
            result.update(status='no_results', reason='no_verified_capture_before_cutoff')
            write_json(directory / 'response.json', result)
            return result
        payload = snapshot['entry']['normalized']
        result['snapshot'] = {k: snapshot[k] for k in ('snapshot_id', 'captured_at', 'availability_basis')}
        result['snapshot'].update(raw_sha256=snapshot['entry']['raw_sha256'],
                                  normalized_sha256=snapshot['entry']['normalized_sha256'], source=payload.get('source', {}))
        candidates, checks = [], []
        calendar = identifier == 'economic_calendar'
        for stream in streams(payload):
            if view_id and stream['id'] != view_id:
                continue
            for original in stream['bars']:
                row = dict(original)
                try:
                    day = (timestamp(row['scheduled_at']).astimezone(ZoneInfo('Asia/Shanghai')).date().isoformat()
                           if calendar else row.get('date', ''))
                except (ValueError, KeyError, TypeError):
                    continue
                if not request['start_date'] <= day <= request['end_date']:
                    continue
                reason = temporal_reason(row, snapshot, request, calendar)
                if len(canonical(row)) > 16000:
                    reason = 'row_too_large_to_audit'
                row_id = digest(dict(snapshot=snapshot['snapshot_id'], series=stream['id'], observation=row))
                checks.append(dict(row_id=row_id, reason=reason))
                if reason:
                    continue
                if calendar:
                    # Only schedule evidence; never derived "current" status or actual values.
                    row = {k: row[k] for k in ('id', 'kind', 'name', 'scheduled_at', 'beijing_time',
                           'eastern_time', 'source_url', 'schedule_observed_at', 'time_verified') if k in row}
                candidates.append(dict(row_id=row_id, indicator_id=identifier, series_id=stream['id'],
                    series_name=stream['name'], unit=stream['unit'], observation=row,
                    evidence=dict(captured_at=snapshot['captured_at'], snapshot_id=snapshot['snapshot_id'],
                                  availability_basis=snapshot['availability_basis'],
                                  all_returned_fields_bound_to_same_capture=True,
                                  historical_publication_times_verified=False,
                                  kind='known_event_schedule' if calendar else 'realized_observation')))
        candidates.sort(key=lambda row: (row['observation'].get('scheduled_at', row['observation'].get('date', '')), row['series_id']))
        total = len(candidates)
        selected = candidates[request['offset']:request['offset'] + request['limit']]
        write_json(directory / 'retrieval.json', dict(snapshot_id=snapshot['snapshot_id'], hard_checks=checks, candidates=selected))
        review = audit(request, selected, directory / 'agent', self.reviewer)
        result['time_gate'] = {k: review[k] for k in ('model', 'status', 'checked', 'request_sha256')}
        decisions = {row['row_id']: row for row in review['decisions']}
        approved = [] if review['status'] == 'failed_closed' else [r for r in selected if decisions[r['row_id']]['safe']]
        result.update(status='unavailable' if review['status'] == 'failed_closed' else 'ok' if approved else 'no_results',
                      rows=approved, returned_count=len(approved),
                      pagination=dict(eligible_count=total, offset=request['offset'], examined_count=len(selected),
                          next_offset=request['offset'] + len(selected) if request['offset'] + len(selected) < total else None),
                      rejected=dict(hard=dict(Counter(row['reason'] for row in checks if row['reason'])),
                                    agent=len(selected) - len(approved)))
        result['time_gate']['accepted'] = len(approved)
        if review['status'] == 'failed_closed':
            result['reason'] = 'independent_agent_failed_closed'
        write_json(directory / 'response.json', result)
        write_json(directory / 'receipt.json', dict(request_sha256=digest(request), response_sha256=digest(result),
                    snapshot_id=snapshot['snapshot_id'], agent_request_sha256=review['request_sha256']))
        return result


def service_row():
    return dict(id='indicator-search', name='indicator search', kind='audited-indicator-search',
        experiment_selectable=True, experiment_provider='AIHub',
        description='统一查询宏观、黄金策略因子与事件日历；按可用截止时间选择存档，由独立 agent 审核后返回。',
        prompt=TOOL['description'], input_schema={k: v.get('description', v.get('type'))
                                                for k, v in TOOL['inputSchema']['properties'].items()})


def serve(service, input_stream=None, output_stream=None):
    input_stream, output_stream = input_stream or sys.stdin, output_stream or sys.stdout
    initialized = False
    for line in input_stream:
        parse_error = False
        try:
            message = json.loads(line)
        except (ValueError, TypeError):
            message = None
            parse_error = True
        reply = dict(jsonrpc='2.0', id=message.get('id') if isinstance(message, dict) else None)
        if parse_error:
            reply['error'] = dict(code=-32700, message='Parse error')
        elif not isinstance(message, dict) or message.get('jsonrpc') != '2.0' or not isinstance(message.get('params', {}), dict):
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
                    serverInfo=dict(name='indicator search', title='indicator search', version='1.0.0'),
                    instructions='Call list_indicators for exact identities; indicator_search releases only independently audited as-of captures.')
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
                    reply['result'] = dict(content=[dict(type='text', text=canonical(result))],
                                           structuredContent=result, isError=result['status'] == 'unavailable')
            else:
                reply['error'] = dict(code=-32601, message='Method not found')
        output_stream.write(canonical(reply) + '\n')
        output_stream.flush()


def main(argv=None):
    parser = argparse.ArgumentParser(description='indicator search stdio MCP')
    parser.add_argument('--cache-dir', default=str(ROOT / 'data' / 'indicators'))
    parser.add_argument('--audit-dir', default=str(ROOT / 'data' / 'indicator-search'))
    parser.add_argument('--max-cutoff', help='Optional immutable host-owned cutoff for a frozen task')
    args = parser.parse_args(argv)
    serve(IndicatorSearch(MacroData(args.cache_dir), args.audit_dir, max_cutoff=args.max_cutoff))


if __name__ == '__main__':
    main()
