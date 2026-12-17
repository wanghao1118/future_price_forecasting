"""Macro Factors Search: macro/factor/calendar MCP with pre-return leakage audit."""

from front_end.paths import MACRO_SOURCES_ROOT, OPS_RUNTIME_ROOT

from front_end.paths import APP_ROOT, PROJECT_ROOT

import argparse
from collections import Counter
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import sys
import uuid
from zoneinfo import ZoneInfo

from front_end.indicator_archive import (canonical, digest, timestamp, utc_now, write_json)
from front_end.publication_fields import publication_record
from .agents.time_gate import audit, MODEL, VERSION as GATE_VERSION, validate_interval, petroleum_temporal_reason, publication_temporal_reason
from .publication import PublicationTimes, PUBLIC_FIELDS, financial_publication, petroleum_publication, factor_observation, evidence_fields, result_fields
from front_end.factor_publications import value_key
from .factors.registry import catalog as factor_catalog, resolve as resolve_factor, HANDLERS, PETROLEUM_SPECS
from . import cl_calendar
from front_end.macro_data import MacroData, SPECS

ROOT = APP_ROOT
SUPPORTED_PROTOCOLS = ('2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05')
ALIASES = {
    'dxy': ['G1', 'G1 美元指数', 'DXY', '美元'],
    'us10y_real': ['G2', 'G2 美国 10 年 TIPS 实际收益率', '10年TIPS实际收益率'],
    'us10y': ['G2', 'G2 美国 10 年 TIPS 名义收益率', '美国10年TIPS名义收益率', '10年名义收益率'],
    'g8': ['G8', '人民币', 'USDCNY'],
    'economic_calendar': ['事件日历', '经济日历'],
}


def catalog():
    """Discover English factor identities and their individual retrieval functions."""
    return factor_catalog()


def key(value):
    return re.sub(r'[\s_\-/（）()·]+', '', value).casefold()


def resolve(name, payloads=None):
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 160:
        raise ValueError('factor_name_required')
    try:
        spec=resolve_factor(name)
        return spec['id'],None
    except ValueError:
        pass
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
        raise ValueError('ambiguous_factor_name' if matches else 'unknown_factor_name')
    return next(iter(matches))


TOOL = dict(name='macro_factors_search', title='Macro Factors Search',
    description=('查询全部 Macro Factors。输入英文 factor_name、start_date 和 end_date。宿主默认使用当前截止时间；实验使用冻结截止时间。可选 data_cutoff 只能收紧边界。'
                 '仅返回 published_at 不晚于截止时间（包含相等）、且经独立时间泄漏审核 agent 放行的数据；不可用或审核失败时无数值。'
                 '日期区间包括两端，月季数据按期末日期查询，事件按北京时间的发生日期查询。'
                 'published_at 使用正式因子登记的 UTC+8 发布时间，推定与补值保留标记；缺失发布时间不返回，2099 空值占位在审核前排除。'
                 '不等同于原始发布版本数据库。完整名称列表见 list_macro_factors。' + cl_calendar.RULE),
    inputSchema=dict(type='object', additionalProperties=False,
        properties=dict(factor_name=dict(type='string', minLength=1, maxLength=240),
                        contract=dict(type='string', description='可选，WTI 具名月份合约，例 CLZ26 或 CLZ26.NYMEX；不接受主连。'),
                        start_date=dict(type='string', format='date'), end_date=dict(type='string', format='date'),
                        data_cutoff=dict(type='string', format='date-time', description='精确截止时间，需明确时区；不晚于此时间，包含相等'),
                        limit=dict(type='integer', minimum=1, maximum=240, default=100),
                        offset=dict(type='integer', minimum=0, maximum=100000, default=0)),
        required=['factor_name', 'start_date', 'end_date']),
    annotations=dict(readOnlyHint=True, destructiveHint=False, openWorldHint=True))
LIST_TOOL = dict(name='list_macro_factors', title='指标目录',
    description='列出因子的英文名称、ID、单位、频率、来源绑定、覆盖状态、缺口和独立检索函数，以及 CL 具名合约挂牌区间 cl_calendar。已登记不代表已有数值。不返回指标数值。',
    inputSchema=dict(type='object', additionalProperties=False, properties={}),
    annotations=dict(readOnlyHint=True, destructiveHint=False, openWorldHint=False))


def parse_request(arguments):
    schema = TOOL['inputSchema']
    if (not isinstance(arguments, dict) or set(arguments) - set(schema['properties'])
            or not set(schema['required']).issubset(arguments)):
        raise ValueError('invalid_arguments')
    if not isinstance(arguments['factor_name'],str) or not 1<=len(arguments['factor_name'].strip())<=240 or not arguments['factor_name'].isascii():
        raise ValueError('english_factor_name_required')
    for field in ('start_date', 'end_date'):
        value = arguments[field]
        if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
            raise ValueError('invalid_date_range')
        date.fromisoformat(value)
    if arguments['start_date'] > arguments['end_date']:
        raise ValueError('invalid_date_range')
    cutoff = timestamp(arguments['data_cutoff']) if arguments.get('data_cutoff') else utc_now()
    if cutoff > utc_now():
        raise ValueError('future_cutoff_not_supported')
    limit, offset = arguments.get('limit', 100), arguments.get('offset', 0)
    if type(limit) is not int or not 1 <= limit <= 240 or type(offset) is not int or not 0 <= offset <= 100000:
        raise ValueError('invalid_pagination')
    return dict(factor_name=arguments['factor_name'], start_date=arguments['start_date'],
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
    publication_reason=publication_temporal_reason(row,request)
    if publication_reason:return publication_reason
    cutoff = timestamp(request['cutoff_utc'])
    if calendar:
        if row.get('time_verified') is not True or not row.get('source_url'):
            return 'unverified_schedule'
        try:
            timestamp(row['scheduled_at'])
        except (ValueError, KeyError, TypeError):
            return 'unknown_schedule_availability'
        if any(row.get(k) is not None for k in ('actual', 'actual_value', 'forecast', 'previous')):
            return 'unverified_calendar_values'
        return None
    try:
        day = date.fromisoformat(row['date'])
    except (ValueError, TypeError, KeyError):
        return 'unknown_observation_date'
    if row.get('is_current_date') is not False or row.get('provisional') is True:
        return 'incomplete_observation'
    if row.get('close') is None:
        return 'incomplete_observation'
    if day > cutoff.astimezone(ZoneInfo('Asia/Shanghai')).date():
        return 'future_observation'
    return None


class MacroFactorsSearch:
    def __init__(self, provider=None, directory=None, reviewer=None, max_cutoff=None, archive_directory=None, offline=False, petroleum_bundle=None):
        self.provider = provider or MacroData()
        self.directory = Path(directory) if directory else OPS_RUNTIME_ROOT / 'macro-factors-search'
        # archive_directory remains an accepted legacy argument; publication-only
        # queries read verified source data and do not select an as-of snapshot.
        self.petroleum_bundle = petroleum_bundle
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

    def factor_metadata(self,spec,explicit_cutoff=False):
        if self.max_cutoff is None and not self.offline and not explicit_cutoff:
            return publication_record(spec)
        # Current completeness can change after a frozen experiment cutoff.
        # Only identity/field metadata is safe to reuse in that context.
        hidden={'coverage','period_coverage','versioned_observation_count','available_value_count',
                'missing_value_count','gap_detail','source','publication_coverage',
                'latest_source_date','source_release_date','source_next_release_date',
                'requested_date_start','requested_date_end'}
        return publication_record(dict({k:v for k,v in spec.items() if k not in hidden},
                    coverage='not_evaluated_for_frozen_request'))

    def list(self):
        factors=[self.factor_metadata(row) for row in catalog() if row.get('canonical_factor')]
        return dict(status='ok',name='Macro Factors Search',factors=factors,indicators=factors,
                    cl_calendar=list(cl_calendar.CALENDAR.values()),cl_rule=cl_calendar.RULE,
                    total=len(factors),groups=dict(Counter(row['family'] for row in factors)),
                    catalog_policy='Refresh from the canonical frontend factor index on every list or resolve; registration does not imply populated or complete history.',
                    response_row_fields=['indicator_id','series_id','series_name','unit','published_at','observation','evidence'],
                    publication_timestamp_field='published_at',
                    publication_time_policy='UTC+8; date-only clocks use source-local 23:59:59 before conversion; null placeholders use 2099-12-31T23:59:59+08:00.',
                    time_filter='published_at <= data_cutoff',
                    value_contract='Each factor declares observation_value_field and observation_date_field; evidence retains publication clocks and source hashes. Numeric financial observations use close; economic_calendar returns known schedules only.',
                    input=dict(factor_name='English factor name or ID',start_date='YYYY-MM-DD',end_date='YYYY-MM-DD',
                        contract='Optional exact WTI month, e.g. CLZ26 or CLZ26.NYMEX',
                        data_cutoff='Optional timezone-aware as-of timestamp',limit='Optional page size: 1-240',offset='Optional offset: 0-100000'))

    def call(self, arguments):
        request_id = uuid.uuid4().hex
        directory = self.directory / 'requests' / request_id
        result = dict(status='unavailable', request_id=request_id, rows=[], returned_count=0)
        try:
            request = parse_request(arguments)
            if self.max_cutoff is not None and timestamp(request['cutoff_utc']) > self.max_cutoff:
                raise ValueError('host_cutoff_exceeded')
            if not request['factor_name'].isascii():raise ValueError('english_factor_name_required')
            try:
                spec=resolve_factor(request['factor_name']);identifier=spec.get('source_indicator',spec['id']);view_id=spec.get('series_id')
            except ValueError:
                identifier,view_id=resolve(request['factor_name'],self.payloads())
                spec=next(row for row in catalog() if row['id']==identifier)
            interval=validate_interval(request, calendar=identifier=='economic_calendar')
            window=cl_calendar.bind(spec['id'],request,arguments)
            if window:
                interval['cl_contract']=window
        except (ValueError, TypeError) as error:
            # Identity choices are static metadata, never values from a rejected capture.
            result['error'] = dict(code=str(error), message='Use an English factor name, valid start_date/end_date, and an optional as-of data_cutoff that does not exceed the host boundary.')
            return result
        spec=self.factor_metadata(spec,explicit_cutoff='data_cutoff' in arguments)
        result.update(request=request, factor=spec, indicator=spec, interval_gate=interval)
        if spec['domain']=='petroleum':
            return self._petroleum_call(request, spec, result, directory)
        write_json(directory / 'request.json', request)
        source_state = 'local_source_data'
        entry=None
        try:
            cache_path = self.provider.cache_dir / (identifier + '.json')
            if self.offline:
                source_state = 'frozen_source_data'
            if not self.offline and ((utc_now() - timestamp(request['cutoff_utc'])).total_seconds() < 300 or not cache_path.exists()):
                fresh = self.provider.get(identifier)
                source_state = 'stale_fallback' if fresh.get('cache', {}).get('stale') else 'provider_checked'
            entry=json.loads(cache_path.read_text())
            if (entry.get('kind')!='real_macro_indicator_response' or entry['normalized']['indicator']!=SPECS[identifier]
                    or digest(entry['raw_response'])!=entry['raw_sha256'] or digest(entry['normalized'])!=entry['normalized_sha256']):
                raise ValueError('invalid_source_hash_binding')
        except Exception:
            source_state = 'current_source_unavailable';entry=None
        snapshot=dict(entry=entry,snapshot_id=digest(entry)) if entry else None
        result['source_status'] = source_state
        result['time_gate'] = dict(model=MODEL, version=GATE_VERSION, checked=0, accepted=0, status='not_needed_no_candidates')
        result['limitations'] = ['仅依据 published_at 判断历史可用性；推定时点和日末补值保留标记，不认证原始首发或未修订版本。',
                                '未完成观测、未知发布时间及2099空值占位不返回。',
                                '未核实具体时刻的待定日历不返回；空列表不代表没有事件。']
        if snapshot is None:
            result.update(status='no_results', reason='no_verified_source_data')
            write_json(directory / 'response.json', result)
            return result
        payload = snapshot['entry']['normalized']
        result['snapshot'] = dict(snapshot_id=snapshot['snapshot_id'])
        result['snapshot'].update(raw_sha256=snapshot['entry']['raw_sha256'],
                                  normalized_sha256=snapshot['entry']['normalized_sha256'], source=publication_record(payload.get('source', {})))
        candidates, checks = [], []
        publications=PublicationTimes()
        calendar = identifier == 'economic_calendar'
        for stream in HANDLERS[identifier](payload):
            if view_id and stream['id'] != view_id:
                continue
            for original in stream['bars']:
                row = factor_observation(financial_publication(publications,spec,dict(original),snapshot,payload,identifier,stream['id'],calendar))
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
                    publication_fields={k:row[k] for k in PUBLIC_FIELDS if k in row}
                    row = {k: row[k] for k in ('id', 'kind', 'name', 'scheduled_at', 'beijing_time',
                           'eastern_time', 'source_url', 'time_verified') if k in row}
                    row.update(publication_fields)
                candidates.append(dict(row_id=row_id, indicator_id=identifier, series_id=stream['id'],
                    series_name=stream['name'], unit=stream['unit'], observation=row, **result_fields(row),
                    evidence=dict(snapshot_id=snapshot['snapshot_id'], source_version_sha256=digest(entry),
                                  source_hashes_verified=True,
                                  historical_publication_times_verified=False,
                                  kind='known_event_schedule' if calendar else 'realized_observation', **evidence_fields(row))))
        candidates.sort(key=lambda row: (row['observation'].get('scheduled_at', row['observation'].get('date', '')), row['series_id']))
        total = len(candidates)
        selected = candidates[request['offset']:request['offset'] + request['limit']]
        write_json(directory / 'retrieval.json', dict(snapshot_id=snapshot['snapshot_id'], hard_checks=checks, candidates=selected))
        review = audit(request, selected, directory / 'agent', self.reviewer)
        result['time_gate'] = {k: review[k] for k in ('model', 'status', 'checked', 'request_sha256')}
        result['time_gate']['version']=GATE_VERSION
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


    def _petroleum_call(self, request, spec, result, directory):
        from front_end.macro_news import load
        window=result['interval_gate'].get('cl_contract')
        if window and window.get('reason'):
            result.update(status='no_results',reason=window['reason'],
                          time_gate=dict(model=MODEL,version=GATE_VERSION,checked=0,accepted=0,
                                         status='not_needed_no_candidates'))
            write_json(directory/'request.json',request)
            write_json(directory/'response.json',result)
            return result
        bundle=self.petroleum_bundle
        if bundle is None:
            bundle={'rows':[]} if self.offline else load()
        start=window['effective_start'] if window else request['start_date']
        end=window['effective_end'] if window else request['end_date']
        rows=HANDLERS[spec['id']](bundle,start,end)
        candidates=[];checks=[];latest={};conflicts=set();publications=PublicationTimes()
        for row in rows:
            if not cl_calendar.eligible(spec['id'],request,row):
                continue
            row=factor_observation(petroleum_publication(publications,spec,row))
            reason=petroleum_temporal_reason(row,request)
            row_id=digest(row);checks.append(dict(row_id=row_id,reason=reason))
            if reason:continue
            identity=(row['period_end'],canonical(row.get('dimensions',{})),row.get('source',''))
            if identity not in latest or timestamp(row['published_at'])>timestamp(latest[identity]['published_at']):
                latest[identity]=row;conflicts.discard(identity)
            elif timestamp(row['published_at'])==timestamp(latest[identity]['published_at']):
                if value_key(row.get('value'))!=value_key(latest[identity].get('value')):
                    conflicts.add(identity)
                elif row['source_version_sha256']<latest[identity]['source_version_sha256']:
                    latest[identity]=row
        for identity in conflicts:
            row=latest.pop(identity)
            checks.append(dict(row_id=digest(row),reason='conflicting_publication_versions'))
        for row in latest.values():
            observation=dict(row)
            candidates.append(dict(row_id=digest(row),indicator_id=spec['id'],factor_id=spec['id'],
                series_id=spec['id'],series_name=spec['name'],unit=row['unit'],observation=observation, **result_fields(row),
                evidence=dict(source_version_sha256=row['source_version_sha256'],kind='realized_observation',
                    source_hashes_verified=True,
                    historical_publication_times_verified=row.get('historical_first_release_verified',False),
                    **evidence_fields(row))))
        candidates.sort(key=lambda r:(r['observation']['date'],canonical(r['observation'].get('dimensions',{})),r['observation'].get('source','')))
        selected=candidates[request['offset']:request['offset']+request['limit']]
        write_json(directory/'request.json',request)
        write_json(directory/'retrieval.json',dict(hard_checks=checks,candidates=selected))
        review=audit(request,selected,directory/'agent',self.reviewer)
        decisions={r['row_id']:r for r in review['decisions']}
        approved=[] if review['status']=='failed_closed' else [r for r in selected if decisions[r['row_id']]['safe']]
        result.update(status='unavailable' if review['status']=='failed_closed' else 'ok' if approved else 'no_results',
            rows=approved,returned_count=len(approved),source_status='frozen_source_data' if self.offline else 'local_versioned_data',
            time_gate={k:review[k] for k in ('model','status','checked','request_sha256')},
            pagination=dict(eligible_count=len(candidates),offset=request['offset'],examined_count=len(selected),
                next_offset=request['offset']+len(selected) if request['offset']+len(selected)<len(candidates) else None),
            rejected=dict(hard=dict(Counter(c['reason'] for c in checks if c['reason'])),agent=len(selected)-len(approved)))
        result['time_gate']['accepted']=len(approved)
        result['time_gate']['version']=GATE_VERSION
        if review['status']=='failed_closed':result['reason']='independent_agent_failed_closed'
        elif not approved:result['reason']='no_verified_observations_in_requested_interval'
        write_json(directory/'response.json',result)
        write_json(directory/'receipt.json',dict(request_sha256=digest(request),response_sha256=digest(result),
            agent_request_sha256=review['request_sha256']))
        return result


def service_row():
    return dict(id='macro-factors-search', name='Macro Factors Search', kind='audited-macro-factors-search',
        experiment_selectable=True, experiment_provider='AIHub',
        description='统一查询全部金融指标、事件日历及原油库存、炼厂、进出口、分月结算和月差因子；按 published_at 不晚于截止时间筛选，包含相等，由独立 agent 审核后返回。',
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
                    serverInfo=dict(name='Macro Factors Search', title='Macro Factors Search', version='2.0.0'),
                    instructions='Call list_macro_factors for exact identities; macro_factors_search releases independently audited observations with published_at at or before cutoff. ' + cl_calendar.RULE)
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
    parser = argparse.ArgumentParser(description='Macro Factors Search stdio MCP')
    parser.add_argument('--cache-dir', default=str(MACRO_SOURCES_ROOT / 'indicators'))
    parser.add_argument('--audit-dir', default=str(OPS_RUNTIME_ROOT / 'macro-factors-search'))
    parser.add_argument('--max-cutoff', help='Optional immutable host-owned cutoff for a frozen task')
    args = parser.parse_args(argv)
    serve(MacroFactorsSearch(MacroData(args.cache_dir), args.audit_dir, max_cutoff=args.max_cutoff))


if __name__ == '__main__':
    main()
