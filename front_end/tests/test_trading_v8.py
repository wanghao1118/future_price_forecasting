"""V7 settlement parity, private rubric binding, and evidence-backed search marks."""
from copy import deepcopy
from pathlib import Path
import json
import tempfile
import unittest
from unittest import mock

from env.agents import EvaluationAgent,QuestionGenerationAgent
from env.registry import ENV_V7,ENV_V8,aggregate_metrics,environment_spec,normalize_environment_id
from env.runtime.evaluation import EvaluationManager,digest,read_json,write_json,output_schema_for_environment
from env.runtime.trading_v3_data import binding
from env.env_v8.rubrics import catalog,install,verify
from env.env_v8.search_scoring import evaluate_search
from front_end.tests.test_trading_v3 import fixture
from front_end.tests.test_evaluation import FakeBenchmark,FakeNews,FakePredictor


def small_bundle(q):
    items=[]
    for rid,kind,points in [('R01','retrieved_data',70),('R02','cross_check',20),('R03','targeted_search',10)]:
        items.append(dict(id=rid,title='Inventory evidence',points=points,point_type=kind,
            query_intent='crude inventories',required_facts=['HIDDEN_TEACHER_SENTINEL'],full_credit='Returned source facts.',
            no_credit=['Model prose is not retrieval.'],acceptable_alternatives='Equivalent official or credible source.',
            scoring_checks=[dict(points=points,condition='Retrieve the source observation.',evidence_ids=['TEACHER_EV'])]))
    r=dict(case_id=q['case_id'],family=q['family'],information_cutoff_utc='2026-11-18T10:00:00Z',
           search_rubric=dict(total_points=100,items=items))
    return dict(identity={key:q[key] for key in ('case_id','family','input_date','target_date')},
                rubric=r,reference_evidence={},rubric_sha256=digest(r))


def sample_trace(published='2026-11-18T00:00:00Z',status='ok'):
    response=dict(status=status,articles=[dict(body='Inventory fell 4 million barrels.',published_at=published)] if status=='ok' else [])
    return dict(conversation_available=True,conversation=[
        dict(type='tool_call',tool='search_news',tool_call_id='c1',arguments=dict(keywords='crude inventories')),
        dict(type='tool_result',tool='search_news',tool_call_id='c1',result=response),
        dict(type='assistant_message',text='Untrusted prose and a made-up 100/100 search score.')])


def graded_result(prompt,met=True):
    payload=json.loads(prompt.split('UNTRUSTED_DATA_JSON:\n',1)[1]);checks=[]
    for item in payload['rubric_items']:
        for check in item['checks']:
            query=item['point_type']=='targeted_search'
            refs=[] if query or not met else [dict(id=payload['actual_evidence'][0]['id'],quote='Inventory fell 4 million barrels.')]
            checks.append(dict(id=check['id'],met=met,evidence_refs=refs,
                query_ids=[payload['actual_queries'][0]['id']] if query and met else [],reason='Actual source comparison.'))
    return dict(request_sha256=digest(payload),checks=checks)


class TradingV8Test(unittest.TestCase):
    def test_v8_is_registered_and_keeps_v7_outputs_agents_and_trade_math(self):
        self.assertEqual(normalize_environment_id('eval-v8'),ENV_V8)
        self.assertEqual(output_schema_for_environment(ENV_V7),output_schema_for_environment(ENV_V8))
        self.assertEqual(binding(ENV_V7),binding(ENV_V8))
        self.assertEqual([a['role'] for a in environment_spec(ENV_V8)['agents']],['question_generation','evaluation','memory_leakage_check'])
        for market in ('AU','SC','WTI','Brent'):
            q,actual=fixture(market)
            for trade in ('long','short','flat'):
                output=dict(direction=trade,next_day_direction='up')
                v7=EvaluationAgent(ENV_V7).evaluate(output,q,actual);v8=EvaluationAgent(ENV_V8).evaluate(output,q,actual)
                for key in ('status','v3_daily','account_state_after','direction_evaluation'):
                    self.assertEqual(v7[key],v8[key],(market,trade,key))
                next_q=dict(q,case_id='next',input_date=q['target_date'],target_date='2026-11-20')
                self.assertEqual(EvaluationAgent(ENV_V7).trading_context(next_q,[(q,v7)]),EvaluationAgent(ENV_V8).trading_context(next_q,[(q,v8)]))
        for file in ['agents/memory_leakage.py','prompts/memory-leakage.md','policy.json','agents/question_generation.py']:
            self.assertEqual((Path('env/env_v7')/file).read_bytes(),(Path('env/env_v8')/file).read_bytes())

    def test_current_catalog_has_all_audited_rubrics_and_points(self):
        c=catalog();self.assertEqual(c['total'],90);self.assertEqual(c['total_items'],636);self.assertEqual(c['total_atomic_checks'],2216)
        self.assertEqual(set(row['bmk'] for row in c['cases'].values()),{'btv1','btv2','btv3'})

    def test_grade_sums_atomic_points_and_binds_actual_quotes(self):
        q,_=fixture('SC');q['cutoff_utc']='2026-11-18T10:00:00Z'
        def caller(model,prompt,**kwargs):return graded_result(prompt)
        with tempfile.TemporaryDirectory() as d:
            report=evaluate_search(q,sample_trace(),d,small_bundle(q),caller=caller)
            self.assertEqual(report['status'],'graded',report);self.assertEqual(report['score'],100)
            self.assertEqual(sum(row['earned_points'] for row in report['items']),100)
            payload=read_json(Path(d)/'input.json')['payload']
            self.assertNotIn('assistant_message',str(payload));self.assertNotIn('reference_evidence',payload)

    def test_query_only_does_not_count_as_successful_data_retrieval(self):
        q,_=fixture('SC');q['cutoff_utc']='2026-11-18T10:00:00Z'
        def caller(model,prompt,**kwargs):
            r=graded_result(prompt,False)
            row=r['checks'][-1];row.update(met=True,query_ids=['Q0001']);return r
        with tempfile.TemporaryDirectory() as d:
            report=evaluate_search(q,sample_trace(status='no_results'),d,small_bundle(q),caller=caller)
            self.assertEqual(report['status'],'graded',report);self.assertEqual(report['score'],10)

    def test_large_repeated_context_is_interned_without_losing_evidence(self):
        q,_=fixture('SC');q['cutoff_utc']='2026-11-18T10:00:00Z'
        trace=sample_trace();response=trace['conversation'][1]['result']
        response['factor']={'description':'SOURCE_CONTEXT_SENTINEL'*6000}
        response['articles']=[dict(response['articles'][0],number=i) for i in range(12)]
        def caller(model,prompt,**kwargs):
            wire=json.loads(prompt.split('UNTRUSTED_DATA_JSON:\n',1)[1])
            self.assertEqual(len(wire['actual_evidence']),12)
            self.assertEqual(len(wire['actual_evidence_contexts']),1)
            self.assertIn('SOURCE_CONTEXT_SENTINEL',str(wire['actual_evidence_contexts']))
            result=graded_result(prompt)
            result['request_sha256']=prompt.split('REQUEST_SHA256: ')[1].split('\n')[0]
            return result
        with tempfile.TemporaryDirectory() as d:
            report=evaluate_search(q,trace,d,small_bundle(q),caller=caller)
            self.assertEqual(report['status'],'graded',report);self.assertEqual(report['score'],100)
            saved=read_json(Path(d)/'input.json')
            for candidate,original in zip(saved['model_payload']['actual_evidence'],saved['payload']['actual_evidence']):
                reconstructed=deepcopy(candidate);ref=reconstructed['payload'].pop('context_ref')
                reconstructed['payload']['context']=saved['model_payload']['actual_evidence_contexts'][ref]
                self.assertEqual(reconstructed,original)

    def test_missing_search_is_zero_but_missing_trace_is_not_a_fabricated_zero(self):
        q,_=fixture('SC');q['cutoff_utc']='2026-11-18T10:00:00Z';caller=mock.Mock(side_effect=AssertionError('No API needed.'))
        with tempfile.TemporaryDirectory() as d:
            result=evaluate_search(q,dict(conversation_available=True,conversation=[]),d,small_bundle(q),caller=caller)
            self.assertEqual(result['score'],0)
            missing=evaluate_search(q,{},d,small_bundle(q),caller=caller)
            self.assertEqual(missing['status'],'failed');self.assertIsNone(missing['score']);caller.assert_not_called()
            transport_failure=evaluate_search(q,dict(conversation_available=True,conversation=[]),d,small_bundle(q),
                record=dict(case_id=q['case_id'],status='failed'),caller=caller)
            self.assertEqual(transport_failure['status'],'not_available');self.assertIsNone(transport_failure['score']);caller.assert_not_called()

    def test_forged_teacher_ids_future_rows_and_unbound_results_cannot_earn_points(self):
        q,_=fixture('SC');q['cutoff_utc']='2026-11-18T10:00:00Z'
        for kind in ('teacher_id','bad_quote','future','unbound','incomplete'):
            trace=sample_trace('2026-11-18T10:00:01Z' if kind=='future' else '2026-11-18T10:00:00Z')
            if kind=='unbound':trace['conversation'].pop(0)
            def caller(model,prompt,**kwargs):
                result=graded_result(prompt)
                if kind=='teacher_id':result['checks'][0]['evidence_refs'][0]['id']='TEACHER_EV'
                if kind=='bad_quote':result['checks'][0]['evidence_refs'][0]['quote']='Invented source observation.'
                if kind=='incomplete':result['checks'].pop()
                return result
            with self.subTest(kind=kind),tempfile.TemporaryDirectory() as d:
                report=evaluate_search(q,trace,d,small_bundle(q),caller=caller)
                self.assertEqual(report['status'],'failed',report);self.assertIsNone(report['score'])
        with tempfile.TemporaryDirectory() as d:
            equal=evaluate_search(q,sample_trace('2026-11-18T10:00:00Z'),d,small_bundle(q),caller=lambda model,prompt,**kwargs:graded_result(prompt))
            self.assertEqual(equal['score'],100,equal)

    def test_run_freeze_detects_changes_and_unknown_cases_are_not_graded_as_zero(self):
        from env.env_v8.rubrics import load_case
        entry=next(iter(catalog()['cases'].values()));q={k:entry[k] for k in ('case_id','family','input_date','target_date')}
        with tempfile.TemporaryDirectory() as d:
            run=install(d,[q]);frozen=verify(run,q)
            with mock.patch('env.env_v8.rubrics.catalog',side_effect=RuntimeError('New catalog version.')):
                self.assertEqual(verify(run,q),frozen)
            file=Path(run['search_rubric_manifest']);data=read_json(file);data['entries'][q['case_id']]['rubric']['search_rubric']['items'][0]['points']+=1;write_json(file,data)
            with self.assertRaisesRegex(ValueError,'snapshot_changed'):verify(run,q)
        missing=dict(q,case_id='new-live-case');self.assertIsNone(load_case(missing))
        with tempfile.TemporaryDirectory() as d:
            grade=evaluate_search(missing,{},d,None);self.assertEqual(grade['status'],'not_applicable');self.assertIsNone(grade['score'])

    def test_aggregation_is_per_case_not_per_trade_path_and_scores_are_independent(self):
        q,actual=fixture('SC');r=EvaluationAgent(ENV_V8).evaluate(dict(direction='flat',next_day_direction='down'),q,actual)
        r.update(case_id=q['case_id'],search_evaluation=dict(status='graded',score=90))
        metrics=aggregate_metrics(ENV_V8,[r],[q],'fixture')
        self.assertEqual(len([x for x in metrics if x['metric']=='trading_environment']),4)
        direction=next(x for x in metrics if x['metric']=='next_day_direction' and x['scope']=='overall')
        search=next(x for x in metrics if x['metric']=='search_rubric' and x['scope']=='overall')
        self.assertEqual(direction['direction_accuracy'],0);self.assertEqual(search['count'],1);self.assertEqual(search['search_score'],90)

    def test_manager_keeps_rubric_private_and_api_failure_does_not_change_trade_or_accuracy(self):
        q,actual=fixture('SC');benchmark=FakeBenchmark();benchmark.questions=[q];benchmark.labels={q['case_id']:dict(actual,private_marker='FUTURE_TRUTH_SENTINEL')}
        class Predictor(FakePredictor):
            def predict(self,material,work,search_context=None):
                super().predict(material,work,search_context)
                self.context=deepcopy(search_context)
                return dict(direction='flat',next_day_direction='up',reason='fixture',public_analysis={'analysis_document':'Actual supplied sources only.'})
        for failure in (False,True):
            def caller(model,prompt,**kwargs):
                if failure:raise RuntimeError('fixture API unavailable')
                return graded_result(prompt,False)
            with self.subTest(failure=failure),tempfile.TemporaryDirectory() as d, \
                 mock.patch('env.env_v8.rubrics.load_case',return_value=small_bundle(q)), \
                 mock.patch('env.runtime.evaluation.EvaluationManager._check_memory_leakage'):
                predictor=Predictor();manager=EvaluationManager(d,benchmark,FakeNews(),predictor=predictor,search_rubric_caller=caller)
                try:
                    run=manager.start(evaluator_id=ENV_V8);final=manager.wait(run['run_id'],timeout=5);self.assertEqual(final['succeeded'],1,final)
                    path=manager._path(run['run_id']);result=read_json(path/'cases'/q['case_id']/'result.json')
                    self.assertTrue(result['direction_correct']);self.assertEqual(result['trade_metrics']['profit'],0)
                    self.assertEqual(result['search_evaluation']['status'],'failed' if failure else 'graded')
                    visible=json.dumps([predictor.calls,predictor.context],ensure_ascii=False)
                    self.assertNotIn('HIDDEN_TEACHER_SENTINEL',visible);self.assertNotIn('FUTURE_TRUTH_SENTINEL',visible)
                    self.assertNotIn('search_rubric_manifest',predictor.context)
                    trace=manager.get_case_trace(run['run_id'],q['case_id']);self.assertIn('search_evaluation',trace);self.assertIn('direction_evaluation',trace)
                    metrics=manager.get_run(run['run_id'])['metrics'];self.assertEqual(next(r for r in metrics if r.get('scope')=='overall' and r['metric']=='next_day_direction')['direction_accuracy'],1)
                finally:manager.close()

    def test_live_search_is_graded_before_truth_and_preserved_during_settlement(self):
        benchmark=FakeBenchmark('live');q=next(row for row in benchmark.questions if row['family']=='SC')
        template,actual=fixture('SC');q.update(trading_v3=deepcopy(template['trading_v3']),series_type='single_month',contract_code='SC2701')
        q['trading_v3'].pop('fees');actual['target_date']=q['target_date']
        benchmark.questions=[q];benchmark.truth={q['case_id']:actual}
        class Predictor(FakePredictor):
            def predict(self,material,work,search_context=None):
                super().predict(material,work,search_context)
                return dict(direction='flat',next_day_direction='up',reason='fixture')
        caller=mock.Mock(side_effect=lambda model,prompt,**kwargs:graded_result(prompt,False))
        with tempfile.TemporaryDirectory() as d, mock.patch('env.env_v8.rubrics.load_case',return_value=small_bundle(q)), \
             mock.patch('env.runtime.evaluation._validate_live_open'), \
             mock.patch('env.runtime.evaluation.EvaluationManager._check_memory_leakage'):
            manager=EvaluationManager(d,benchmark,FakeNews(),predictor=Predictor(),search_rubric_caller=caller)
            try:
                run=manager.start(mode='live',evaluator_id=ENV_V8);pending=manager.wait(run['run_id'],timeout=5)
                self.assertEqual(pending['pending'],1,pending)
                path=manager._path(run['run_id']);file=path/'cases'/q['case_id']/'result.json';before=read_json(file)['search_evaluation']
                self.assertEqual(before['status'],'graded');calls=caller.call_count
                benchmark.publish_truth=True;manager.settle(run['run_id']);after=read_json(file)
                self.assertEqual(after['search_evaluation'],before);self.assertEqual(caller.call_count,calls)
                self.assertTrue(after['direction_correct'])
            finally:manager.close()


if __name__=='__main__':unittest.main()
