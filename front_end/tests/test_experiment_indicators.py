"""Frozen macro vintages, host boundaries, receipts and real tool-loop dispatch."""
import copy
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from env.runtime.experiment_indicators import install, BoundMacroFactorsSearch, receipts, verify_bundle
from front_end.indicator_archive import timestamp, write_json, digest
from front_end.macro_data import MacroData, SPECS
from front_end.trading_return import _case_for_cutoff
from front_end.tests.test_macro_factors_search import review, observation
from front_end.tests.test_evaluation import article, forecast
from env.runtime.evaluation import AIHubPricePredictor
from env.runtime.environment_policy import allowed_tools


class ExperimentIndicatorTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.provider=MacroData(self.root/'source-cache')
        self.case=_case_for_cutoff('预测次日黄金',timestamp('2026-10-21T07:00:00Z'),'AU','macro-fixture')
        self.context=dict(case=self.case,environment_id='env01')
        self.args=dict(factor_name='dxy',start_date='2026-10-01',end_date='2026-10-20',data_cutoff='2026-10-21T07:00:00Z')

    def freeze(self,captured='2026-10-20T20:00:00Z',published='2026-10-20T20:00:00Z'):
        raw=dict(fixture=True)
        n=dict(indicator=SPECS['dxy'],bars=[dict(date='2026-10-20',close=103,is_current_date=False,published_at=published)],
               fetched_at=timestamp(captured).isoformat(),source=dict(name='fixture'))
        path=self.provider.cache_dir/'dxy.json'
        write_json(path,dict(kind='real_macro_indicator_response',raw_response=raw,normalized=n,
                            raw_sha256=digest(raw),normalized_sha256=digest(n)))
        at=timestamp(captured).timestamp();os.utime(path,(at,at))
        self.context.update(install(self.root/'run',dict(strategy_document='frozen strategy'),self.provider))
        return BoundMacroFactorsSearch(self.context,self.root/'work',reviewer=review)

    def test_frozen_vintage_and_agent_release_remain_bound_after_source_changes(self):
        search=self.freeze()
        (self.provider.cache_dir/'dxy.json').unlink()
        response=search.call(self.args)
        self.assertEqual(response['returned_count'],1)
        self.assertEqual(response['rows'][0]['observation']['close'],103)
        self.assertEqual(receipts(self.root/'work',self.context)[0]['response_sha256'],digest(response))
        self.assertIn('macro_factors_search',allowed_tools(self.context))

    def test_collection_time_does_not_override_publication_cutoff(self):
        search=self.freeze('2026-11-25T12:00:00Z')
        with patch.object(MacroData,'get',side_effect=AssertionError('frozen run must stay offline')):
            result=search.call(self.args)
        self.assertEqual(result['status'],'ok');self.assertEqual(result['returned_count'],1)
        self.assertEqual(len(receipts(self.root/'work',self.context)),1)
        self.assertTrue(search.successful)

    def test_future_publication_is_excluded_even_with_early_collection(self):
        search=self.freeze(published='2026-10-21T07:00:01Z')
        result=search.call(self.args)
        self.assertEqual(result['rows'],[])

    def test_calendar_replay_preserves_preprojection_hash_and_schedule_only_fields(self):
        raw={'fixture':'calendar'}
        event=dict(id='fixture-cpi',name='CPI fixture',scheduled_at='2026-10-20T12:30:00Z',
            published_at='2026-10-19T12:00:00Z',time_verified=True,source_url='https://example.invalid/calendar',actual=None)
        normalized=dict(indicator=SPECS['economic_calendar'],events=[event],source={'name':'fixture'})
        write_json(self.provider.cache_dir/'economic_calendar.json',dict(kind='real_macro_indicator_response',raw_response=raw,
            normalized=normalized,raw_sha256=digest(raw),normalized_sha256=digest(normalized)))
        search=self.freeze();result=search.call(dict(self.args,factor_name='economic_calendar'))
        self.assertEqual(result['returned_count'],1,result)
        self.assertNotIn('actual',result['rows'][0]['observation'])
        self.assertEqual(len(receipts(self.root/'work',self.context)),1)

    def test_petroleum_publication_projection_replays_and_rejects_changed_value(self):
        source=observation(period_end='2026-10-19',published_at='2026-10-20T20:00:00Z')
        with patch('front_end.macro_news.load',return_value={'rows':[source]}):search=self.freeze()
        response=search.call(dict(self.args,factor_name='commercial_crude_ex_spr'))
        self.assertEqual(response['returned_count'],1,response)
        self.assertEqual(len(receipts(self.root/'work',self.context)),1)
        path=next((self.root/'work'/'macro-indicators').glob('*.json'));receipt=json.loads(path.read_text())
        receipt['response']['rows'][0]['observation']['value']='999';receipt['response_sha256']=digest(receipt['response'])
        write_json(path,receipt)
        with self.assertRaisesRegex(ValueError,'source_replay'):receipts(self.root/'work',self.context)

    def test_model_cannot_relax_or_replace_host_cutoff(self):
        search=self.freeze()
        for value in ['2026-10-21T07:00:01Z','2026-10-22T07:00:00Z','2026-10-21']:
            self.assertEqual(search.call(dict(self.args,data_cutoff=value))['status'],'unavailable')
        self.assertFalse(search.successful)

    def test_changed_or_extra_snapshot_fails_before_returning_any_value(self):
        self.freeze()
        root,_=verify_bundle(self.context)
        (root/'snapshots'/'dxy'/'extra.json').write_text('{}')
        with self.assertRaises(ValueError):verify_bundle(self.context)

    def test_receipt_response_tampering_fails_replay(self):
        search=self.freeze();search.call(self.args)
        path=next((self.root/'work'/'macro-indicators').glob('*.json'))
        record=json.loads(path.read_text());record['response']['rows'][0]['observation']['close']=999
        path.write_text(json.dumps(record))
        with self.assertRaises(ValueError):receipts(self.root/'work',self.context)

    def test_aihub_chat_and_responses_expose_and_execute_macro_tool(self):
        self.freeze('2026-11-25T12:00:00Z')
        news=self.root/'news.json';write_json(news,[article()])
        self.context.update(news_snapshot_path=str(news),news_snapshot_sha256=digest([article()]))
        technical=self.root/'technical.json';write_json(technical,[])
        self.context.update(indicator_snapshot_path=str(technical),indicator_snapshot_sha256=digest([]))
        technical_args=dict(indicator='candles',start_time='2026-10-01T00:00:00Z',end_time='2026-10-20T20:00:00Z')
        for model in ['deepseek-v4-pro','gpt-6.1-sol']:
            work=self.root/model
            predictor=AIHubPricePredictor(model,api_key='fixture-key')
            final=json.dumps(dict(forecast(),reason='fixture',public_analysis=dict(analysis_document='可核验公开分析')))
            payloads=[]
            def respond(payload,protocol='chat'):
                payloads.append(copy.deepcopy(payload))
                if len(payloads)==1:
                    if protocol=='responses':
                        return dict(id='r1',output=[dict(type='function_call',call_id='n',name='search_news',arguments=json.dumps(dict(keywords='crude oil'))),dict(type='function_call',call_id='t',name='search_indicators',arguments=json.dumps(technical_args)),dict(type='function_call',call_id='m',name='macro_factors_search',arguments=json.dumps(self.args))]),'trace'
                    return dict(choices=[dict(message=dict(content=None,tool_calls=[dict(id='n',type='function',function=dict(name='search_news',arguments=json.dumps(dict(keywords='crude oil')))),dict(id='t',type='function',function=dict(name='search_indicators',arguments=json.dumps(technical_args))),dict(id='m',type='function',function=dict(name='macro_factors_search',arguments=json.dumps(self.args)))]))]),'trace'
                if protocol=='responses':
                    return dict(output=[dict(type='message',content=[dict(type='output_text',text=final)])]),'trace'
                return dict(choices=[dict(message=dict(content=final))]),'trace'
            with patch.object(predictor,'_request',side_effect=respond), patch('front_end.trading_return._call_aihub_json',side_effect=review):
                result=predictor.predict(dict(question=self.case),work,self.context)
            self.assertEqual(json.loads(result)['direction'],'up')
            trace=json.loads((work/'conversation.json').read_text())
            self.assertEqual(trace['macro_indicator_call_count'],1)
            self.assertEqual(trace['macro_indicator_count'],1)
            names=[t.get('name') or t['function']['name'] for t in payloads[0]['tools']]
            self.assertIn('macro_factors_search',names)
            self.assertTrue(any(r.get('tool')=='macro_factors_search' and r.get('type')=='tool_result' for r in trace['conversation']))


if __name__=='__main__':unittest.main()
