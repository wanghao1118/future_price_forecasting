"""Exercise real Macro Factors stdio MCP queries and publication cutoff boundaries."""
from datetime import datetime, timedelta, timezone
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from front_end.indicator_archive import write_json, timestamp
from front_end.paths import MACRO_FACTORS_ROOT
from front_end.publication_fields import publication_record


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only-boundaries',action='store_true',help='Reuse saved successful value queries; recheck cutoff boundaries through a new MCP connection.')
    parser.add_argument('--retry-audit-api-errors',action='store_true',help='Retry a fresh independent MCP request at most twice after an audit API error; retain every failed response.')
    options=parser.parse_args()
    output=MACRO_FACTORS_ROOT/'_metadata/publication_times/publication-only-check'
    output.mkdir(parents=True,exist_ok=True)
    cutoff=(datetime.now(timezone.utc)-timedelta(minutes=6)).isoformat()
    sequence=0;checks=[];responses={}
    with (output/'stderr.log').open('w') as stderr:
        process=subprocess.Popen([sys.executable,str(ROOT/'mcp/macro_factors_search/main.py')],
            cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=stderr,text=True)
        print(json.dumps(dict(transport='stdio JSON-RPC MCP',pid=process.pid,entrypoint='mcp/macro_factors_search/main.py')),flush=True)
        def rpc(method,params):
            nonlocal sequence
            sequence+=1
            message=dict(jsonrpc='2.0',id=sequence,method=method,params=params)
            process.stdin.write(json.dumps(message)+'\n');process.stdin.flush()
            reply=json.loads(process.stdout.readline())
            assert reply.get('id')==sequence and 'error' not in reply,reply
            return reply['result']

        def query(name,arguments,positive=False,expected_reason=None):
            arguments=dict(arguments);arguments.setdefault('limit',1);arguments.setdefault('data_cutoff',cutoff)
            for attempt in range(3 if options.retry_audit_api_errors else 1):
                result=rpc('tools/call',{'name':'macro_factors_search','arguments':arguments})['structuredContent']
                write_json(output/(name+'.attempt-%d.json'%attempt),dict(arguments=arguments,response=result))
                if result.get('reason')!='independent_agent_failed_closed':break
                batch=ROOT/'ops/runtime/macro-factors-search/requests'/result['request_id']/'agent/batch-000'
                # Retry only a failed API call, never a semantic rejection or
                # malformed model decision; each new request still audits normally.
                errors=batch/'api-errors.jsonl'
                if (batch/'model-output.json').exists() or not errors.exists():break
                print(json.dumps(dict(name=name,attempt=attempt,status='audit_api_error_retry',failed_request_id=result['request_id'])),flush=True)
            assert publication_record(result)==result,'collection_clock_in_mcp_result'
            write_json(output/(name+'.json'),dict(arguments=arguments,response=result))
            if positive:
                assert result['status']=='ok' and result['returned_count']==1,(name,result.get('reason'),result.get('rejected'))
                row=result['rows'][0];published=row['published_at']
                assert published.endswith('+08:00')
                assert row['observation']['published_at']==row['evidence']['published_at']==published
                assert timestamp(published)<=timestamp(arguments['data_cutoff'])
                assert result['time_gate']['status']=='passed' and result['time_gate']['model']=='gpt-6.1-sol'
            else:
                assert result['status']=='no_results' and not result['rows'],(name,result.get('reason'))
                assert result['time_gate']['checked']==0,name
                assert result['pagination']['eligible_count']==0,name
                if expected_reason:
                    assert result['rejected']['hard'].get(expected_reason,0)>0,(name,result.get('rejected'))
            row=result['rows'][0] if result['rows'] else {}
            check=dict(name=name,status=result['status'],returned_count=result['returned_count'],
                data_cutoff=arguments['data_cutoff'],published_at=row.get('published_at'),
                value=row.get('observation',{}).get('value',row.get('observation',{}).get('close')),
                unit=row.get('unit'),dimensions=row.get('observation',{}).get('dimensions'),
                rejected=result.get('rejected'),time_gate=result.get('time_gate'))
            checks.append(check);responses[name]=result
            print(json.dumps(check,ensure_ascii=False),flush=True)
            return result

        try:
            rpc('initialize',dict(protocolVersion='2024-11-05',capabilities={},clientInfo=dict(name='published-at-boundary-check',version='1')))
            catalog=rpc('tools/call',dict(name='list_macro_factors',arguments={}))['structuredContent']
            write_json(output/'catalog.json',catalog)
            assert catalog['total']==101 and catalog['publication_timestamp_field']=='published_at'
            requests=[
                ('sc',dict(factor_name='SC Settlement Price',start_date='2026-11-26',end_date='2026-11-26')),
                ('wti',dict(factor_name='WTI Settlement Price',start_date='2026-09-21',end_date='2026-09-21')),
                ('brent',dict(factor_name='Brent Settlement Price',start_date='2026-09-21',end_date='2026-09-21')),
                ('eia',dict(factor_name='US commercial crude oil stocks excluding SPR',start_date='2026-11-20',end_date='2026-11-27')),
                ('fed',dict(factor_name='Federal Reserve Total Assets',start_date='2026-11-18',end_date='2026-11-25')),
            ]
            prior=json.loads((output/'summary.json').read_text()) if options.only_boundaries else None
            for name,args in requests:
                if options.only_boundaries:
                    name='current_'+name
                    responses[name]=json.loads((output/(name+'.json')).read_text())['response']
                    checks.append(next(item for item in prior['checks'] if item['name']==name))
                else:
                    query('current_'+name,args,positive=True)
            sc=dict(requests[0][1]);point=datetime.fromisoformat(responses['current_sc']['rows'][0]['published_at'])
            query('sc_before_publication',dict(sc,data_cutoff=(point-timedelta(seconds=1)).isoformat()),expected_reason='publication_after_cutoff')
            query('sc_at_publication',dict(sc,data_cutoff=point.isoformat()),positive=True)
            query('sc_at_publication_utc',dict(sc,data_cutoff=point.astimezone(timezone.utc).isoformat()),positive=True)
            assert responses['sc_at_publication']['request']['cutoff_utc']==responses['sc_at_publication_utc']['request']['cutoff_utc']
            assert responses['sc_at_publication']['rejected']==responses['sc_at_publication_utc']['rejected']
            # A later local collection clock no longer blocks a published observation.
            query('sc_after_publication_before_capture',dict(sc,data_cutoff=(point+timedelta(seconds=1)).isoformat()),
                positive=True)
            query('empty_future_sentinel',dict(factor_name='SC Actual Selected Contract',start_date='2026-11-26',end_date='2026-11-26'),
                expected_reason='publication_after_cutoff')
            wti=dict(requests[1][1]);point=datetime.fromisoformat(responses['current_wti']['rows'][0]['published_at'])
            query('wti_at_imputed_eod',dict(wti,data_cutoff=point.isoformat()),positive=True)
            summary=dict(passed=True,checked_at=datetime.now(timezone.utc).isoformat(),transport='stdio JSON-RPC MCP',
                entrypoint='mcp/macro_factors_search/main.py',server_pid=process.pid,independent_model='gpt-6.1-sol',
                client='new-project-stdio-connection',checks=checks,
                current_queries_reused_from_prior_run=options.only_boundaries,
                retry_audit_api_errors=options.retry_audit_api_errors,
                cutoff_policy='published_at <= cutoff; equality is included; no collection clocks')
            write_json(output/'summary.json',summary)
            print(json.dumps(dict(passed=True,check_count=len(checks),summary=str(output/'summary.json'))),flush=True)
        finally:
            process.stdin.close()
            try:process.wait(timeout=10)
            except subprocess.TimeoutExpired:process.terminate();process.wait(timeout=10)


if __name__=='__main__':main()
