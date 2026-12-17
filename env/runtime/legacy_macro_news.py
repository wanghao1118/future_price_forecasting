"""Macro News MCP: indicator + statistical date range, with a host-bound time gate."""

from front_end.paths import OPS_RUNTIME_ROOT

from front_end.paths import APP_ROOT, PROJECT_ROOT
from collections import Counter
from datetime import date,datetime,timezone
import json
from pathlib import Path
import sys
import uuid
import front_end.macro_news as archive
from front_end.indicator_archive import write_json
from .legacy_macro_news_gate import audit,MODEL,VERSION as GATE_VERSION

VERSION='macro-news-search-v2'
TOOL=dict(name='macro_news_search',title='Macro News Search',
    description='Query an exact English Macro News indicator ID and an inclusive statistical date range. Returns versioned values with units, contract/country dimensions, observation dates, publisher times, actual captured source and verified availability. METI original monthly records preserve worksheet/cell evidence and explicit source zeros; absent months stay missing. Oilchem 63-refinery observations remain a separate candidate series and cannot fill Juyuan gaps. The host supplies the immutable as-of cutoff in experiments. Only pre-cutoff observations independently approved by the time gate agent are released. No historical vintage means no_results, never zero. Monthly imports, tanker estimates and chart prices retain their proxy/candidate labels. Use list_macro_indicators for exact identities.',
    inputSchema=dict(type='object',additionalProperties=False,properties=dict(
        indicator=dict(type='string',minLength=1,maxLength=200),start_date=dict(type='string',format='date'),end_date=dict(type='string',format='date'),
        limit=dict(type='integer',minimum=1,maximum=240,default=100),offset=dict(type='integer',minimum=0,maximum=100000,default=0)),required=['indicator','start_date','end_date']),
    annotations=dict(readOnlyHint=True,destructiveHint=False,openWorldHint=False))
LIST_TOOL=dict(name='list_macro_indicators',description='List English Macro News indicator identities and their exact scope, without values or observation counts.',
    inputSchema=dict(type='object',additionalProperties=False,properties={}),annotations=dict(readOnlyHint=True,destructiveHint=False))

def hard_reason(row,cutoff,target_date=None):
    try:
        cut=archive.timestamp(cutoff)
        for key in ['available_at','first_observed_at','version_captured_at']:
            if archive.timestamp(row[key])>=cut:return 'availability_not_before_cutoff'
        if row.get('provisional'):return 'incomplete_observation'
        day=date.fromisoformat(row['period_end'])
        if row['kind']!='known_event_schedule':
            if day>cut.date() or (target_date and row['period_end']>=target_date):return 'incomplete_observation'
            if row.get('source_publish_date') and row['source_publish_date']<row['period_end']:return 'conflicting_time_evidence'
        if row.get('publisher_reported_at'):
            if archive.timestamp(row['publisher_reported_at'])>=cut:return 'availability_not_before_cutoff'
            if row['kind']!='known_event_schedule' and archive.timestamp(row['publisher_reported_at']).date()<day:return 'conflicting_time_evidence'
    except (ValueError,KeyError,TypeError):return 'unknown'
    return None

class LegacyMacroNewsSearch:
    def __init__(self,bundle=None,cutoff=None,directory=None,reviewer=None,target_date=None):
        self.bundle=bundle if bundle is not None else archive.load()
        self.cutoff=cutoff or archive.utcnow();archive.timestamp(self.cutoff)
        self.directory=Path(directory or OPS_RUNTIME_ROOT / 'macro-news-search')
        self.reviewer=reviewer;self.target_date=target_date
        self.tool=TOOL
    def list(self):
        return dict(status='ok',version=VERSION,archive_version=self.bundle.get('version'),
            indicators=self.bundle['indicators'],as_of_policy='Host-bound cutoff; exact local capture availability required.')
    def call(self,arguments):
        result=dict(status='unavailable',rows=[],returned_count=0)
        try:
            schema=TOOL['inputSchema']
            if (not isinstance(arguments,dict) or set(arguments)-set(schema['properties']) or not set(schema['required'])<=set(arguments)):raise ValueError('invalid_arguments')
            for key in ['start_date','end_date']:date.fromisoformat(arguments[key])
            if arguments['start_date']>arguments['end_date']:raise ValueError('invalid_interval')
            limit,offset=arguments.get('limit',100),arguments.get('offset',0)
            if type(limit) is not int or not 1<=limit<=240 or type(offset) is not int or not 0<=offset<=100000:raise ValueError('invalid_pagination')
            if archive.timestamp(self.cutoff)>datetime.now(timezone.utc):raise ValueError('future_cutoff')
            spec,rows=archive.select(self.bundle,arguments['indicator'],arguments['start_date'],arguments['end_date'])
        except (ValueError,TypeError,KeyError):return dict(result,reason='invalid_indicator_or_interval')
        request=dict(indicator=spec['id'],start_date=arguments['start_date'],end_date=arguments['end_date'],cutoff_utc=self.cutoff,
                     target_date=self.target_date,limit=limit,offset=offset)
        directory=self.directory/uuid.uuid4().hex
        rejected=Counter();eligible={}
        for row in rows:
            reason=hard_reason(row,self.cutoff,self.target_date)
            if reason:rejected[reason]+=1;continue
            key=(row['period_end'],archive.canonical(row['dimensions']))
            if key not in eligible or archive.timestamp(row['available_at'])>archive.timestamp(eligible[key]['available_at']):eligible[key]=row
        ordered=sorted(eligible.values(),key=lambda r:(r['period_end'],archive.canonical(r['dimensions'])))
        selected=ordered[offset:offset+limit]
        candidates=[dict(row_id=archive.digest(row),indicator_id=spec['id'],series_name=spec['name'],unit=row['unit'],observation=row,
            evidence=dict(captured_at=row['version_captured_at'],first_observed_at=row['first_observed_at'],available_at=row['available_at'],
                source_version_sha256=row['source_version_sha256'],snapshot_id=archive.digest(row),all_returned_fields_bound_to_same_capture=True,
                historical_publication_times_verified=row['historical_first_release_verified'])) for row in selected]
        write_json(directory/'request.json',request);write_json(directory/'retrieval.json',dict(candidates=candidates,rejected=dict(rejected)))
        review=audit(request,candidates,directory/'agent',self.reviewer)
        decisions={r['row_id']:r for r in review['decisions']}
        approved=[] if review['status']=='failed_closed' else [r for r in candidates if decisions[r['row_id']]['safe']]
        result.update(status='unavailable' if review['status']=='failed_closed' else 'ok' if approved else 'no_results',
            request=request,indicator=spec,rows=approved,returned_count=len(approved),
            reason='independent_time_gate_failed_closed' if review['status']=='failed_closed' else 'no_verified_pre_cutoff_values' if not approved else None,
            time_gate={k:review[k] for k in ['agent','model','status','checked','request_sha256']},
            rejected=dict(rejected),pagination=dict(eligible_count=len(ordered),offset=offset,next_offset=offset+len(selected) if offset+len(selected)<len(ordered) else None),
            limitations=['Observation dates are not availability timestamps.','Historical first-release vintages are not certified.','Missing and proxy series retain their exact scope.'])
        result['audit_id']=directory.name
        write_json(directory/'response.json',result)
        return result

def service_row():
    return dict(id='macro-news-search',name='Macro News Search',kind='audited-macro-news-search',experiment_selectable=True,experiment_provider='AIHub',
        description='English oil macro observations with explicit statistical, publication and capture times; independent gpt-6.1-sol time-leakage audit before release.',
        prompt=TOOL['description'],input_schema={k:v.get('type') for k,v in TOOL['inputSchema']['properties'].items()})

def serve(service=None,input_stream=None,output_stream=None):
    live=service is None
    service=service or LegacyMacroNewsSearch();input_stream=input_stream or sys.stdin;output_stream=output_stream or sys.stdout
    initialized=False
    for line in input_stream:
        try:
            m=json.loads(line);reply=dict(jsonrpc='2.0',id=m.get('id'))
            if 'id' not in m:continue
            method=m.get('method');params=m.get('params',{})
            if method=='initialize':
                initialized=True;reply['result']=dict(protocolVersion=params.get('protocolVersion','2025-03-26'),capabilities=dict(tools={}),serverInfo=dict(name='macro-news-search',version=VERSION))
            elif method=='ping':reply['result']={}
            elif not initialized:reply['error']=dict(code=-32002,message='Initialize first')
            elif method=='tools/list':reply['result']=dict(tools=[TOOL,LIST_TOOL])
            elif method=='tools/call':
                current=LegacyMacroNewsSearch() if live else service
                if params.get('name')==LIST_TOOL['name'] and not params.get('arguments'):value=current.list()
                elif params.get('name')==TOOL['name']:value=current.call(params.get('arguments',{}))
                else:raise ValueError('unknown_tool')
                reply['result']=dict(content=[dict(type='text',text=archive.canonical(value))],structuredContent=value,isError=value['status']=='unavailable')
            else:reply['error']=dict(code=-32601,message='Unknown method')
        except Exception:reply=dict(jsonrpc='2.0',id=None,error=dict(code=-32602,message='Invalid request; no values released'))
        output_stream.write(archive.canonical(reply)+'\n');output_stream.flush()

if __name__=='__main__':serve()
