"""Macro News must never release observations from a later local capture."""
from copy import deepcopy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import front_end.macro_news as a
from env.runtime.legacy_macro_news import LegacyMacroNewsSearch as MacroNewsSearch,hard_reason,serve
from env.runtime.experiment_macro_news import BoundMacroNewsSearch,receipts
from front_end.indicator_archive import write_json
from env.registry import environment_spec,enforce_model_input_policy
from env.runtime.trading_v3_data import binding
from env.runtime.environment_policy import allowed_tools

class MacroNewsTests(unittest.TestCase):
    def bundle(self):
        row=dict(indicator_id='commercial_crude_ex_spr',period_end='2026-11-27',value='422194',unit='thousand barrels',dimensions={},
            source_publish_date=None,publisher_reported_at='2026-12-02T10:30:00-05:00',first_observed_at='2026-12-03T08:00:00+00:00',
            available_at='2026-12-03T08:00:00+00:00',version_captured_at='2026-12-03T08:00:00+00:00',
            historical_first_release_verified=False,source_version_sha256='abc',source_capture='WTI/data/test.json',
            provisional=False,kind='realized_observation')
        return dict(version=a.VERSION,source_updated_at='2026-12-03T08:00:00Z',indicators=[dict(id=row['indicator_id'],name='US commercial crude oil stocks excluding SPR',family='WTI',unit=row['unit'],coverage='available')],rows=[row])
    def reviewer(self,model,prompt,**kwargs):
        payload=json.loads(prompt.split('UNTRUSTED_DATA_JSON:\n')[1])
        return dict(request_sha256=payload['request_sha256'],decisions=[dict(row_id=r['row_id'],safe=True,reason='snapshot_before_cutoff') for r in payload['candidates']])
    def arguments(self):return dict(indicator='commercial_crude_ex_spr',start_date='2026-11-01',end_date='2026-11-30')
    def test_before_and_equal_capture_rejected_without_any_values(self):
        for cutoff in ['2026-12-02T20:00:00Z','2026-12-03T08:00:00Z']:
            with self.subTest(cutoff=cutoff),tempfile.TemporaryDirectory() as directory:
                result=MacroNewsSearch(self.bundle(),cutoff,directory,self.reviewer).call(self.arguments())
                self.assertEqual(result['status'],'no_results');self.assertEqual(result['rows'],[])
                self.assertEqual(result['rejected']['availability_not_before_cutoff'],1)
    def test_eligible_value_needs_independent_approval(self):
        with tempfile.TemporaryDirectory() as directory:
            result=MacroNewsSearch(self.bundle(),'2026-12-04T08:00:00Z',directory,self.reviewer).call(self.arguments())
            self.assertEqual(result['rows'][0]['observation']['value'],'422194')
            self.assertEqual(result['time_gate']['agent'],'macro-news-time-gate-agent')
            bad=MacroNewsSearch(self.bundle(),'2026-12-04T08:00:00Z',directory,lambda *args,**kwargs:{})
            result=bad.call(self.arguments());self.assertEqual(result['status'],'unavailable');self.assertEqual(result['rows'],[])
    def test_contradictory_date_target_day_and_provisional_are_blocked(self):
        row=self.bundle()['rows'][0]
        for changes in [dict(source_publish_date='2026-11-02'),dict(provisional=True),dict(period_end='2026-12-05')]:
            self.assertIsNotNone(hard_reason(dict(row,**changes),'2026-12-04T08:00:00Z'))
        self.assertIsNotNone(hard_reason(row,'2026-12-04T08:00:00Z','2026-11-27'))
    def test_revisions_do_not_replace_pre_cutoff_version(self):
        b=self.bundle();new=dict(b['rows'][0],value='999',available_at='2026-12-05T08:00:00Z',first_observed_at='2026-12-05T08:00:00Z',version_captured_at='2026-12-05T08:00:00Z');b['rows'].append(new)
        with tempfile.TemporaryDirectory() as directory:
            result=MacroNewsSearch(b,'2026-12-04T08:00:00Z',directory,self.reviewer).call(self.arguments())
            self.assertEqual([r['observation']['value'] for r in result['rows']],['422194'])
    def test_unknown_month_returns_missing_not_another_month(self):
        with tempfile.TemporaryDirectory() as directory:
            result=MacroNewsSearch(self.bundle(),'2026-12-04T08:00:00Z',directory,self.reviewer).call(dict(self.arguments(),indicator='CLV26.NYMEX_settlements'))
            self.assertEqual(result['status'],'no_results');self.assertEqual(result['indicator']['coverage'],'missing')
            self.assertEqual(result['rows'],[])
    def test_model_cannot_supply_cutoff_or_path(self):
        with tempfile.TemporaryDirectory() as directory:
            service=MacroNewsSearch(self.bundle(),'2026-12-04T08:00:00Z',directory,self.reviewer)
            for key in ['cutoff_utc','as_of','path']:
                self.assertEqual(service.call(dict(self.arguments(),**{key:'x'}))['status'],'unavailable')
    def test_bound_replay_detects_bundle_and_receipt_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory);bundle=self.bundle();write_json(p/'bundle.json',bundle)
            context=dict(case=dict(case_id='test',target_date='2026-12-05'),macro_news_manifest=str(p/'bundle.json'),macro_news_manifest_sha256=a.digest(bundle))
            boundary=dict(allowed=True,cutoff_utc='2026-12-04T08:00:00Z')
            with patch('mcp.time_gate_agent.local.LocalTimeGate.retrieval_boundary',return_value=boundary):
                bound=BoundMacroNewsSearch(context,p/'work',self.reviewer);bound.call(self.arguments())
                self.assertEqual(len(receipts(p/'work',context)),1)
                bundle['rows'][0]['value']='111';write_json(p/'bundle.json',bundle)
                with self.assertRaisesRegex(ValueError,'bundle_changed'):receipts(p/'work',context)
    def test_env_v6_copies_v5_and_requires_oil_rules_in_both_agent_prompts(self):
        v5,v6=environment_spec('env-v5'),environment_spec('env-v6')
        for key in ['output_schema','rules_version','output_protocol','workflow','metric_description']:
            self.assertEqual(v5[key],v6[key])
        for agent in v6['agents'][:2]:
            for term in ['NET crude','actual crude loadings','Missing naphtha','fixed regional sample']:
                self.assertIn(term,agent['prompt'])
        self.assertEqual(binding('env-v6'),binding('env-v5'))
        self.assertIn('Macro News acquisition rules',enforce_model_input_policy('env-v6','custom'))
        self.assertNotIn('macro_news_search',allowed_tools(dict(environment_id='env01')))
        self.assertIn('macro_news_search',allowed_tools(dict(environment_id='env01',macro_news_manifest='frozen')))
    def test_aihub_chat_and_responses_dispatch_macro_news_and_keep_audit(self):
        from env.runtime.evaluation import AIHubPricePredictor,digest as eval_digest
        from front_end.trading_return import _case_for_cutoff
        from front_end.indicator_archive import timestamp
        from front_end.tests.test_evaluation import article,forecast
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);bundle=self.bundle();write_json(root/'bundle.json',bundle)
            case=_case_for_cutoff('WTI oil forecast',timestamp('2026-10-21T07:00:00Z'),'WTI','macro-news-fixture')
            write_json(root/'news.json',[article()]);write_json(root/'technical.json',[])
            context=dict(case=case,environment_id='env01',news_snapshot_path=str(root/'news.json'),news_snapshot_sha256=eval_digest([article()]),
                indicator_snapshot_path=str(root/'technical.json'),indicator_snapshot_sha256=eval_digest([]),macro_news_manifest=str(root/'bundle.json'),macro_news_manifest_sha256=a.digest(bundle))
            technical=dict(indicator='candles',start_time='2026-10-01T00:00:00Z',end_time='2026-10-20T20:00:00Z')
            for model in ['deepseek-v4-pro','gpt-6.1-sol']:
                with self.subTest(model=model):
                    predictor=AIHubPricePredictor(model,api_key='fixture');payloads=[]
                    final=json.dumps(dict(forecast(),reason='observations unavailable at cutoff',public_analysis=dict(analysis_document='No pre-cutoff Macro News versions; missing data remains unknown.')))
                    def respond(payload,protocol='chat'):
                        payloads.append(deepcopy(payload))
                        if len(payloads)==1:
                            calls=[('n','search_news',dict(keywords='crude oil')),('t','search_indicators',technical),('m','macro_news_search',self.arguments())]
                            if protocol=='responses':return dict(id='r1',output=[dict(type='function_call',call_id=id,name=name,arguments=json.dumps(args)) for id,name,args in calls]),'trace'
                            return dict(choices=[dict(message=dict(content=None,tool_calls=[dict(id=id,type='function',function=dict(name=name,arguments=json.dumps(args))) for id,name,args in calls]))]),'trace'
                        if protocol=='responses':return dict(output=[dict(type='message',content=[dict(type='output_text',text=final)])]),'trace'
                        return dict(choices=[dict(message=dict(content=final))]),'trace'
                    work=root/model
                    with patch.object(predictor,'_request',side_effect=respond):predictor.predict(dict(question=case),work,context)
                    trace=json.loads((work/'conversation.json').read_text())
                    self.assertEqual(trace['macro_news_call_count'],1);self.assertEqual(trace['macro_news_count'],0)
                    self.assertIn('macro_news_search',[t.get('name') or t['function']['name'] for t in payloads[0]['tools']])

    def test_stdio_tools_and_no_values_in_catalog(self):
        req=[dict(jsonrpc='2.0',id=1,method='initialize',params={}),dict(jsonrpc='2.0',id=2,method='tools/list',params={}),
             dict(jsonrpc='2.0',id=3,method='tools/call',params=dict(name='list_macro_indicators',arguments={}))]
        out=io.StringIO();serve(MacroNewsSearch(self.bundle()),io.StringIO('\n'.join(map(json.dumps,req))),out)
        result=[json.loads(x) for x in out.getvalue().splitlines()]
        self.assertEqual(result[1]['result']['tools'][0]['name'],'macro_news_search')
        self.assertFalse(result[2]['result']['isError'])
        self.assertEqual(result[2]['result']['structuredContent']['archive_version'],a.VERSION)
        self.assertNotIn('422194',json.dumps(MacroNewsSearch(self.bundle()).list()))

    def test_backfilled_source_proof_is_not_applied_to_an_earlier_capture(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for name,provider,captured,proof in [
                ('older','日本石油协会','2026-12-01T08:00:00Z',{}),
                ('original','METI / e-Stat','2026-12-03T08:00:00Z',
                 dict(source_sheet='Original imports',source_cell='I7',explicit_source_zero=True))]:
                row=dict(period_end='2026-01-31',value='0',unit='kilolitres',source_publish_date='2026-02-16',**proof)
                envelope=dict(metric='japan_naphtha_import_saudi',family='SC',source_label='source-'+name,
                    first_observed_at=captured,captured_at=captured,available_at=captured,content_sha256=name,
                    raw_sources=[dict(url='https://example.com/'+name)],data=dict(provider=provider,records=[row]))
                write_json(root/('SC/data/'+name+'.json'),envelope)
            bundle=a.build(root);spec=next(r for r in bundle['indicators'] if r['id']=='japan_naphtha_import_saudi')
            self.assertEqual(spec['sources'],['METI / e-Stat','Petroleum Association of Japan'])
            self.assertEqual(len(spec['source_urls']),2)
            self.assertEqual(len(bundle['rows']),2)
            args=dict(indicator=spec['id'],start_date='2026-01-01',end_date='2026-01-31')
            old=MacroNewsSearch(bundle,'2026-12-02T08:00:00Z',root/'old',self.reviewer).call(args)
            self.assertEqual(old['rows'][0]['observation']['source'],'Petroleum Association of Japan')
            self.assertNotIn('source_cell',old['rows'][0]['observation'])
            current=MacroNewsSearch(bundle,'2026-12-04T08:00:00Z',root/'new',self.reviewer).call(args)
            actual=current['rows'][0]['observation']
            self.assertEqual(actual['source'],'METI / e-Stat')
            self.assertEqual(actual['source_cell'],'I7')
            self.assertTrue(actual['explicit_source_zero'])

if __name__=='__main__':unittest.main()
