"""Freeze the local Macro News article library and bind every released body to its audit."""
import copy
import hashlib
import json
from pathlib import Path
from front_end.indicator_archive import digest,timestamp,write_json
from front_end.macro_news_library import bundle as library_bundle
from mcp.macro_news_search.service import MacroNewsSearch,TOOL,hard_reason,parse_request,keywords_score
from mcp.macro_news_search.agents.time_gate import VERSION as GATE_VERSION
from mcp.time_gate_agent.local import LocalTimeGate

VERSION='frozen-macro-news-articles-v2'


def install(path,material):
    bundle=library_bundle();file=Path(path)/'macro-news-bundle.json';write_json(file,bundle)
    return dict(macro_news_manifest=str(file.resolve()),macro_news_manifest_sha256=digest(bundle),macro_news_protocol=VERSION)


def verify(context):
    bundle=json.loads(Path(context['macro_news_manifest']).read_text())
    if digest(bundle)!=context['macro_news_manifest_sha256']:raise ValueError('macro_news_bundle_changed')
    for article in bundle.get('articles',[]):
        if hashlib.sha256(article['body'].encode()).hexdigest()!=article['body_sha256']:raise ValueError('macro_news_body_changed')
    return bundle


class BoundMacroNewsSearch:
    def __init__(self,context,work,reviewer=None):
        self.context=context;self.work=Path(work);self.bundle=verify(context);self.reviewer=reviewer
        self.calls=0;self.successful=False;self._legacy=None
        if 'articles' not in self.bundle:
            from .legacy_experiment_macro_news import BoundMacroNewsSearch as HistoricalSearch
            self._legacy=HistoricalSearch(context,work,reviewer)
            self.cutoff=self._legacy.cutoff;self.tool=self._legacy.tool;return
        boundary=LocalTimeGate.retrieval_boundary(context['case'])
        if not boundary['allowed']:raise ValueError('macro_news_host_cutoff_required')
        self.cutoff=boundary['cutoff_utc'];self.tool=copy.deepcopy(TOOL)
        self.tool['inputSchema']['properties'].pop('question',None)
        self.tool['description']+=' The host fixes the task question and as-of boundary to '+self.cutoff+'.'
    def call(self,arguments):
        if self._legacy is not None:
            response=self._legacy.call(arguments);self.calls=self._legacy.calls;self.successful=self._legacy.successful;return response
        self.calls+=1
        if self.calls>12:return dict(status='unavailable',articles=[],returned_count=0,reason='macro_news_call_limit')
        verify(self.context);directory=self.work/'macro-news'
        service=MacroNewsSearch(self.bundle,self.cutoff,directory,self.reviewer,self.context['case'].get('target_date'),self.context['case'].get('question'))
        response=service.call(arguments)
        request=dict(case_id=self.context['case']['case_id'],cutoff_utc=self.cutoff,arguments=arguments,bundle_sha256=self.context['macro_news_manifest_sha256'])
        receipt=dict(request=request,response=response,request_sha256=digest(request),response_sha256=digest(response),status=response['status'],returned_count=response['returned_count'])
        write_json(directory/('call-%03d.json'%self.calls),receipt)
        self.successful=self.successful or response['status'] in ('ok','no_results');return response


def receipts(work,context):
    if not context.get('macro_news_manifest'):return []
    bundle=verify(context)
    if 'articles' not in bundle:
        from .legacy_experiment_macro_news import receipts as historical_receipts
        return historical_receipts(work,context)
    sources={digest(r):r for r in bundle['articles']};result=[]
    cutoff=LocalTimeGate.retrieval_boundary(context['case'])['cutoff_utc']
    for file in sorted((Path(work)/'macro-news').glob('call-*.json')):
        receipt=json.loads(file.read_text());request=receipt['request'];response=receipt['response']
        if (digest(request)!=receipt['request_sha256'] or digest(response)!=receipt['response_sha256'] or
            request['case_id']!=context['case']['case_id'] or request['cutoff_utc']!=cutoff or request['bundle_sha256']!=context['macro_news_manifest_sha256']):raise ValueError('macro_news_receipt_binding_changed')
        if response.get('articles'):
            parsed=parse_request(request['arguments'],cutoff,context['case'].get('question'));parsed['target_date']=context['case'].get('target_date')
            if parsed!=response['request']:raise ValueError('macro_news_host_request_changed')
            folder=file.parent/response['audit_id'];retrieval=json.loads((folder/'retrieval.json').read_text());agent=json.loads((folder/'agent/agent-receipt.json').read_text())
            stored=json.loads((folder/'response.json').read_text())
            expected=digest(dict(request=response['request'],candidates=retrieval['candidates'],version=GATE_VERSION))
            if digest(stored)!=receipt['response_sha256'] or agent['request_sha256']!=expected or agent['status']!='passed':raise ValueError('macro_news_agent_receipt_changed')
            accepted={d['row_id'] for d in agent['decisions'] if d['safe']}
            if {r['row_id'] for r in response['articles']}!=accepted:raise ValueError('macro_news_agent_release_changed')
            for row in response['articles']:
                original={k:v for k,v in row.items() if k!='row_id'}
                if row['row_id'] not in sources or original!=sources[row['row_id']] or hard_reason(original,response['request']) or not keywords_score(original,response['request']['keywords']):raise ValueError('macro_news_time_or_body_replay_failed')
        result.append(receipt)
    return result
