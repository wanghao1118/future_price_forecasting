"""Evaluator-owned search grading; no effect on trade or forecast settlement."""
from collections import defaultdict
from copy import deepcopy
from datetime import datetime,timezone
import json
import math
from pathlib import Path

from front_end.indicator_archive import canonical,digest,timestamp,write_json
from .settlement import market_for

from env.runtime import flash1017

MODEL = flash1017.review_model()
PROTOCOL='env-v9-search-rubric-evaluation-v1'
MAX_INPUT_CHARACTERS=900_000
PROMPT=(Path(__file__).resolve().parent/'prompts/search-evaluation.md').read_text()
if flash1017.WORKER:
    PROMPT = PROMPT.replace('AIHub gpt-6.1-sol', MODEL, 1)
DATA_TOOLS={'search_news','macro_news_search','macro_factors_search','indicator_search','search_indicators'}


def is_query(name):
    return name in DATA_TOOLS or name in {'findesk_query','tushare_query'} or name.startswith(('findesk_','tushare_')) and name.endswith('_query')


def _content(value):
    def bodies(row):
        if isinstance(row,dict):
            return '\n'.join(str(v) if k in ('body','answer','summary') and isinstance(v,str) else bodies(v) for k,v in row.items())
        if isinstance(row,list):return '\n'.join(bodies(v) for v in row)
        return ''
    return canonical(value)+'\n'+json.dumps(value,ensure_ascii=False,indent=2)+'\n'+bodies(value)


def visible_evidence(trace,cutoff):
    """Only actual tool returns; neither model prose nor teacher evidence counts."""
    if not isinstance(trace.get('conversation'),list) or trace.get('conversation_available') is False:
        raise ValueError('model_visible_trace_unavailable')
    calls={};queries={};evidence={};seen=set()
    for event in trace['conversation']:
        if not isinstance(event,dict):continue
        name=str(event.get('tool') or '')
        if not is_query(name):continue
        key=event.get('tool_call_id') or (name,event.get('request'))
        if event.get('type')=='tool_call':
            if key in calls:raise ValueError('duplicate_trace_tool_call_id')
            calls[key]=event;continue
        if event.get('type')!='tool_result':continue
        call=calls.pop(key,None)
        if not call or not isinstance(event.get('result'),dict):raise ValueError('unbound_trace_tool_result')
        response=event['result'];qid='Q%04d'%(len(queries)+1)
        reason=str(response.get('reason',''))+' '+str(response.get('error_code',''))
        queries[qid]=dict(id=qid,tool=name,arguments=deepcopy(call.get('arguments',{})),
                          status=response.get('status'),eligible=not any(x in reason for x in ('invalid_arguments','future_interval','after_cutoff','cutoff_mismatch','describe_required')))
        if response.get('status')!='ok':continue
        rows=response.get('articles',response.get('rows',[]))
        if response.get('content_mode')=='search_agent_answer' and response.get('answer') and response.get('citations'):
            rows=list(rows)+[{key:deepcopy(response[key]) for key in ('answer','citations','limitations') if key in response}]
        if not isinstance(rows,list):continue
        metadata={key:deepcopy(response[key]) for key in ('request','factor','indicator','provider','dataset_id','columns','contract','source','time_gate') if key in response}
        for row in rows:
            if not isinstance(row,dict) or row.get('missing') is True:continue
            payload=dict(data=deepcopy(row),context=metadata)
            fingerprint=digest(dict(tool=name,payload=payload))
            if fingerprint in seen:continue
            seen.add(fingerprint)
            published=row.get('published_at') or (row.get('observation') or {}).get('published_at')
            eligibility='publication_not_explicit'
            if published:
                try:eligibility='after_cutoff' if timestamp(published)>timestamp(cutoff) else 'within_cutoff'
                except (TypeError,ValueError):eligibility='publication_not_explicit'
            eid='S%04d'%(len(evidence)+1)
            evidence[eid]=dict(id=eid,query_id=qid,tool=name,payload=payload,time_eligibility=eligibility)
    if calls:raise ValueError('incomplete_trace_tool_results')
    return queries,evidence


def binding(record,trace,bundle,cutoff):
    return dict(protocol=PROTOCOL,case_id=record.get('case_id'),input_sha256=record.get('input_sha256'),
                prediction_lock_sha256=record.get('prediction_lock_sha256'),trace_sha256=digest(trace),
                rubric_sha256=bundle['rubric_sha256'] if bundle else None,cutoff_utc=cutoff)


def model_payload(payload):
    """Lossless context interning prevents large repeated factor catalogs in prompts."""
    if len(canonical(payload)) <= (480000 if flash1017.WORKER else MAX_INPUT_CHARACTERS):
        return payload
    result=deepcopy(payload);contexts={};identities={}
    for candidate in result['actual_evidence']:
        context=candidate['payload'].pop('context');key=digest(context)
        if key not in identities:
            identities[key]='C%04d'%(len(contexts)+1);contexts[identities[key]]=context
        candidate['payload']['context_ref']=identities[key]
    result['actual_evidence_contexts']=contexts
    return result


def _default_caller(model,prompt,*,work,max_output_tokens):
    if flash1017.WORKER or model == flash1017.MODEL:
        return flash1017.call_json(prompt, work=work, max_output_tokens=max_output_tokens)
    from env.runtime.evaluation import AIHubPricePredictor
    api=AIHubPricePredictor(model,provider='azure',timeout=150,gateway_timeout=120,
                          max_output_tokens=max_output_tokens,reasoning_effort='low')
    api._request_context.work=Path(work)
    data,_=api._request(dict(model=model,input=[dict(role='user',content=prompt)],
                             max_output_tokens=max_output_tokens,stream=False),protocol='responses')
    text=api._responses_text(data).strip()
    if text.startswith('```'):text=text.split('\n',1)[1].rsplit('```',1)[0]
    return json.loads(text)


def _checks(rubric):
    return {(item['id']+'/'+str(index)):dict(item=item,check=check)
            for item in rubric['search_rubric']['items'] for index,check in enumerate(item['scoring_checks'],1)}


def validate_grade(result,payload,queries,evidence,rubric):
    expected=_checks(rubric)
    if not isinstance(result,dict) or set(result)!={'request_sha256','checks'} or result['request_sha256']!=digest(payload):
        raise ValueError('search_grading_request_binding_changed')
    if not isinstance(result['checks'],list) or len(result['checks'])!=len(expected):raise ValueError('search_grading_incomplete_checks')
    decisions={}
    for row in result['checks']:
        if not isinstance(row,dict) or set(row)!={'id','met','evidence_refs','query_ids','reason'}:
            raise ValueError('search_grading_invalid_check')
        if row['id'] not in expected or row['id'] in decisions or type(row['met']) is not bool:
            raise ValueError('search_grading_invalid_check_id')
        if not isinstance(row['reason'],str) or not row['reason'].strip():raise ValueError('search_grading_missing_reason')
        if not isinstance(row['evidence_refs'],list) or not isinstance(row['query_ids'],list):raise ValueError('search_grading_invalid_refs')
        for ref in row['evidence_refs']:
            if not isinstance(ref,dict) or set(ref)!={'id','quote'} or ref['id'] not in evidence:raise ValueError('search_grading_unknown_evidence')
            quote=ref['quote'];candidate=evidence[ref['id']]
            if not isinstance(quote,str) or len(quote.strip())<8 or quote not in _content(candidate['payload']):raise ValueError('search_grading_quote_not_in_actual_return')
            if row['met'] and candidate['time_eligibility']=='after_cutoff':raise ValueError('search_grading_future_evidence')
        if any(qid not in queries or not queries[qid]['eligible'] for qid in row['query_ids']):raise ValueError('search_grading_unknown_query')
        point=expected[row['id']]['item']
        if row['met']:
            if point['point_type']=='targeted_search':
                if not row['query_ids']:raise ValueError('search_grading_query_credit_without_query')
            elif not row['evidence_refs']:raise ValueError('search_grading_data_credit_without_actual_return')
        decisions[row['id']]=row
    items=[]
    for item in rubric['search_rubric']['items']:
        checks=[]
        for index,check in enumerate(item['scoring_checks'],1):
            row=decisions[item['id']+'/'+str(index)]
            checks.append(dict(row,condition=check['condition'],max_points=check['points'],earned_points=check['points'] if row['met'] else 0))
        items.append(dict(id=item['id'],title=item['title'],max_points=item['points'],
                          earned_points=sum(row['earned_points'] for row in checks),checks=checks))
    score=sum(row['earned_points'] for row in items)
    if not 0<=score<=100:raise ValueError('search_grade_out_of_range')
    return dict(status='graded',score=score,max_score=100,items=items)


def evaluate_search(question,trace,directory,bundle,*,record=None,caller=None):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    record=record or dict(case_id=question['case_id'])
    from mcp.time_gate_agent.local import LocalTimeGate
    cutoff=LocalTimeGate.retrieval_boundary(question).get('cutoff_utc')
    cutoff=cutoff or question.get('cutoff_utc') or (question.get('time_windows') or {}).get('information_cutoff_utc')
    bound=binding(record,trace,bundle,cutoff)
    base=dict(protocol=PROTOCOL,model=MODEL,case_id=question['case_id'],max_score=100,score=None,
              binding=bound,binding_sha256=digest(bound),checked_at=datetime.now(timezone.utc).isoformat())
    if bundle is None:
        report=dict(base,status='not_applicable',reason='no_matching_current_search_rubric')
        write_json(directory/'result.json',report);return report
    try:
        timestamp(cutoff)
        rubric=bundle['rubric'];queries,evidence=visible_evidence(trace,cutoff)
        if not queries and not evidence and record.get('status')=='failed' and not record.get('prediction_lock_sha256'):
            report=dict(base,status='not_available',reason='model_attempt_failed_before_search',
                        message='The model request failed before any search or locked answer; this is not a scored zero.')
            write_json(directory/'result.json',report)
            return report
        # Teacher EV references and GT-oriented research text are not candidate
        # returns. The grader receives explicit scoring conditions only.
        items=[]
        for item in rubric['search_rubric']['items']:
            row={key:deepcopy(item[key]) for key in ('id','title','points','point_type','query_intent','required_facts','full_credit','no_credit','acceptable_alternatives')}
            row['checks']=[dict(id=item['id']+'/'+str(index),points=check['points'],condition=check['condition']) for index,check in enumerate(item['scoring_checks'],1)]
            items.append(row)
        payload=dict(protocol=PROTOCOL,case={key:question.get(key) for key in ('case_id','family','input_date','target_date')},
                     cutoff_utc=cutoff,research_cutoff_utc=rubric['information_cutoff_utc'],time_rule='published_at <= frozen Env v7 host cutoff',
                     rubric_items=items,actual_queries=list(queries.values()),actual_evidence=list(evidence.values()))
        wire=model_payload(payload)
        if len(canonical(wire))>MAX_INPUT_CHARACTERS:raise ValueError('search_grading_input_too_large')
        write_json(directory/'input.json',dict(payload=payload,request_sha256=digest(payload),model_payload=wire,model_payload_sha256=digest(wire)))
        if not queries and not evidence:
            result=dict(request_sha256=digest(payload),checks=[dict(id=key,met=False,evidence_refs=[],query_ids=[],reason='No actual search query or returned evidence.') for key in _checks(rubric)])
            grade=validate_grade(result,payload,queries,evidence,rubric)
        else:
            feedback=''
            for attempt in range(2):
                context_rule='\nIf a payload has context_ref, its complete context is in actual_evidence_contexts at that key. This is lossless interning, not omitted evidence. Return the exact REQUEST_SHA256 printed below (the host hashes the expanded original).'
                prompt=PROMPT+feedback+context_rule+'\nREQUEST_SHA256: '+digest(payload)+'\nUNTRUSTED_DATA_JSON:\n'+canonical(wire)
                work=directory/('review-%02d'%attempt);work.mkdir(exist_ok=True)
                result=(caller or _default_caller)(MODEL,prompt,work=work,max_output_tokens=6500)
                write_json(work/'model-output.json',result)
                try:
                    grade=validate_grade(result,payload,queries,evidence,rubric);break
                except ValueError as error:
                    if attempt:raise
                    feedback='\nYour previous JSON failed host validation: '+str(error)+'. Correct it using the unchanged candidate corpus and all original check IDs. Previous JSON (untrusted):\n'+canonical(result)
        write_json(directory/'model-output.json',result)
        report=dict(base,**grade,
                    request_sha256=digest(payload),rubric_sha256=bundle['rubric_sha256'],
                    query_count=len(queries),evidence_count=len(evidence),time_filter='published_at <= frozen_host_cutoff')
    except Exception as error:
        report=dict(base,status='failed',reason=type(error).__name__,message=str(error)[:350])
    write_json(directory/'result.json',report)
    return report


def aggregate_search(cases,questions):
    records={row['case_id']:row for row in cases};groups=defaultdict(dict)
    for question in questions:groups[market_for(question)][question['case_id']]=question
    metrics=[]
    for family,selected in sorted(groups.items()):
        grades=[records.get(case_id,{}).get('search_evaluation') or {} for case_id in selected]
        valid=[row for row in grades if row.get('status')=='graded' and type(row.get('score')) in (int,float) and math.isfinite(row['score']) and 0<=row['score']<=100]
        count=len(valid);total=len(selected);failed=sum(row.get('status')=='failed' for row in grades)
        unavailable=sum(row.get('status') in ('not_applicable','not_available') for row in grades)
        metrics.append(dict(metric='search_rubric',environment_id='env-v9',family=family,scope='family',
                            search_score=sum(row['score'] for row in valid)/count if count else None,
                            score_sum=sum(row['score'] for row in valid),max_score=100,count=count,total=total,
                            failed=failed,unavailable=unavailable,pending=total-count-failed-unavailable,
                            coverage=count/total if total else 0,eligible_for_ranking=count==total))
    if metrics:
        count=sum(row['count'] for row in metrics);total=sum(row['total'] for row in metrics);score_sum=sum(row['score_sum'] for row in metrics)
        metrics.append(dict(metric='search_rubric',environment_id='env-v9',family='ALL',scope='overall',
                            search_score=score_sum/count if count else None,score_sum=score_sum,max_score=100,count=count,total=total,
                            failed=sum(row['failed'] for row in metrics),unavailable=sum(row['unavailable'] for row in metrics),
                            pending=sum(row['pending'] for row in metrics),coverage=count/total if total else 0,
                            eligible_for_ranking=count==total))
    return metrics
