"""Immutable Macro News experiment bundle and replayable time-gate receipts."""

from env.runtime.results_layout import resolve_saved_path
from pathlib import Path
import json
import front_end.macro_news as archive
from front_end.indicator_archive import write_json
from .legacy_macro_news import LegacyMacroNewsSearch as MacroNewsSearch,TOOL,hard_reason
from .legacy_macro_news_gate import VERSION as GATE_VERSION
from mcp.time_gate_agent.local import LocalTimeGate
VERSION='frozen-macro-news-v1'

def install(path,material):
    bundle=archive.load();file=Path(path)/'macro-news-bundle.json'
    write_json(file,bundle)
    return dict(macro_news_manifest=str(file.resolve()),macro_news_manifest_sha256=archive.digest(bundle),macro_news_protocol=VERSION)

def verify(context):
    bundle=json.loads(resolve_saved_path(context['macro_news_manifest']).read_text())
    if archive.digest(bundle)!=context['macro_news_manifest_sha256']:raise ValueError('macro_news_bundle_changed')
    return bundle

class BoundMacroNewsSearch:
    def __init__(self,context,work,reviewer=None):
        self.context=context;self.work=Path(work);self.bundle=verify(context)
        boundary=LocalTimeGate.retrieval_boundary(context['case'])
        if not boundary['allowed']:raise ValueError('macro_news_host_cutoff_required')
        self.cutoff=boundary['cutoff_utc'];self.tool=TOOL;self.calls=0;self.successful=False;self.reviewer=reviewer
    def call(self,arguments):
        self.calls+=1
        if self.calls>12:return dict(status='unavailable',rows=[],returned_count=0,reason='macro_news_call_limit')
        verify(self.context)
        directory=self.work/'macro-news'
        service=MacroNewsSearch(self.bundle,self.cutoff,directory,self.reviewer,self.context['case'].get('target_date'))
        response=service.call(arguments)
        request=dict(case_id=self.context['case']['case_id'],cutoff_utc=self.cutoff,arguments=arguments,bundle_sha256=self.context['macro_news_manifest_sha256'])
        receipt=dict(request=request,response=response,request_sha256=archive.digest(request),response_sha256=archive.digest(response),status=response['status'],returned_count=response['returned_count'])
        write_json(directory/('call-%03d.json'%self.calls),receipt)
        self.successful=self.successful or response['status'] in ['ok','no_results']
        return response

def receipts(work,context):
    if not context.get('macro_news_manifest'):return []
    bundle=verify(context);valid={archive.digest(r):r for r in bundle['rows']};result=[]
    cutoff=LocalTimeGate.retrieval_boundary(context['case'])['cutoff_utc']
    for file in sorted((Path(work)/'macro-news').glob('call-*.json')):
        receipt=json.loads(file.read_text());request=receipt['request'];response=receipt['response']
        if (archive.digest(request)!=receipt['request_sha256'] or archive.digest(response)!=receipt['response_sha256'] or
            request['case_id']!=context['case']['case_id'] or request['cutoff_utc']!=cutoff or request['bundle_sha256']!=context['macro_news_manifest_sha256']):raise ValueError('macro_news_receipt_binding_changed')
        if response.get('rows'):
            folder=file.parent/response['audit_id'];retrieval=json.loads((folder/'retrieval.json').read_text());agent=json.loads((folder/'agent/agent-receipt.json').read_text())
            stored=json.loads((folder/'response.json').read_text())
            expected=archive.digest(dict(request=response['request'],candidates=retrieval['candidates'],version=GATE_VERSION))
            if archive.digest(stored)!=receipt['response_sha256'] or agent['request_sha256']!=expected or agent['status']!='passed':raise ValueError('macro_news_agent_receipt_changed')
            accepted={d['row_id'] for d in agent['decisions'] if d['safe']}
            if {r['row_id'] for r in response['rows']}!=accepted:raise ValueError('macro_news_agent_release_changed')
            for row in response['rows']:
                if row['row_id'] not in valid or row['observation']!=valid[row['row_id']] or hard_reason(row['observation'],cutoff,context['case'].get('target_date')):raise ValueError('macro_news_time_replay_failed')
        result.append(receipt)
    return result
