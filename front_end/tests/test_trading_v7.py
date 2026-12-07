"""Independent forecast fields, deterministic accuracy and v5 ledger compatibility."""

from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from env.agents import EvaluationAgent, QuestionGenerationAgent
from env.runtime.evaluation import (AIHubPricePredictor, CodexPricePredictor, EvaluationManager,
    PUBLIC_CASE_FIELDS, aggregate_metrics, answer_format_feedback, digest,
    extract_output_for_environment, output_schema_for_environment, read_json, write_json)
from strategy.experiments import _codex_schema
from env.registry import (ENV_V5, ENV_V7, NEXT_DAY_DIRECTION_PROMPT,
    NON_INDICATOR_INFORMATION_PROMPT, NEWS_DATA_GROUNDING_PROMPT,
    enforce_model_input_policy, environment_spec, normalize_environment_id)
from env.runtime.trading_v3_data import binding
from env.env_v7.next_day import evaluate_direction
from front_end.tests.test_evaluation import FakeBenchmark, FakeNews, FakePredictor
from front_end.tests.test_trading_v3 import fixture


class TradingV7Test(unittest.TestCase):
    def test_v7_copies_v5_and_has_its_own_required_forecast_contract(self):
        v5, v7 = environment_spec(ENV_V5), environment_spec(ENV_V7)
        self.assertEqual(normalize_environment_id('eval-v7'), ENV_V7)
        for key in ('kind', 'model', 'rules_version', 'rules_document_url'):
            self.assertEqual(v7[key], v5[key])
        self.assertEqual(binding(ENV_V7), binding(ENV_V5))
        self.assertEqual(len(v7['agents']), 3)
        self.assertEqual(v7['agents'][2], v5['agents'][2])
        self.assertNotEqual(v7['output_protocol'], v5['output_protocol'])
        self.assertNotEqual(v7['agent_workflow_version'], v5['agent_workflow_version'])
        self.assertEqual(v7['output_schema']['direction'], v5['output_schema']['direction'])
        self.assertNotIn('next_day_direction', v5['output_schema'])
        for policy in (NEXT_DAY_DIRECTION_PROMPT, NON_INDICATOR_INFORMATION_PROMPT, NEWS_DATA_GROUNDING_PROMPT):
            self.assertIn(policy, v7['injection_prompt'])
            self.assertIn(policy, enforce_model_input_policy(ENV_V7, 'custom output'))
        self.assertNotIn('macro_news_policy_version', v7)
        for schema in (output_schema_for_environment(ENV_V7), _codex_schema('live', ENV_V7)):
            self.assertIn('next_day_direction', schema['required'])
            self.assertEqual(schema['properties']['next_day_direction']['enum'], ['up','down','flat'])
        self.assertNotIn('next_day_direction', output_schema_for_environment(ENV_V5)['properties'])

    def test_prediction_is_independent_of_trade_action_and_survives_replay(self):
        for trade in ('long', 'short', 'flat'):
            for forecast in ('up', 'down', 'flat'):
                with self.subTest(trade=trade, forecast=forecast):
                    parsed = extract_output_for_environment(dict(direction=trade,next_day_direction=forecast), ENV_V7)
                    self.assertEqual(parsed['signal_direction'], trade)
                    self.assertEqual(parsed['next_day_direction'], forecast)
                    self.assertEqual(parsed['predicted_direction'], forecast)
                    self.assertEqual(extract_output_for_environment(parsed, ENV_V7), parsed)
        for value in (None, True, 'long', [], {}):
            with self.subTest(invalid=value), self.assertRaisesRegex(ValueError,'next_day_direction'):
                extract_output_for_environment(dict(direction='long',next_day_direction=value), ENV_V7)
        feedback = answer_format_feedback(dict(direction='long'),environment_id=ENV_V7)
        self.assertIn('next_day_direction', feedback)
        self.assertIsNone(answer_format_feedback(dict(direction='flat',next_day_direction='up'),environment_id=ENV_V7))

    def test_true_direction_is_close_to_close_not_intraday_or_trade_profit(self):
        question, actual = fixture('SC')
        actual.update(open=510, high=520, low=495, close=505)
        grade = EvaluationAgent(ENV_V7).evaluate(dict(direction='flat',next_day_direction='up'),question,actual)
        self.assertEqual(grade['status'],'success')
        self.assertEqual(grade['trade_metrics']['profit'],0)
        self.assertTrue(grade['direction_correct'])
        self.assertEqual(grade['direction_evaluation']['actual'],'up')
        for close, expected in ((501,'up'),(499,'down'),(500,'flat')):
            result = EvaluationAgent(ENV_V7).evaluate(dict(direction='long',next_day_direction=expected),question,dict(actual,close=close))
            self.assertTrue(result['direction_correct'])
            self.assertEqual(result['actual_next_day_direction'],expected)

    def test_v5_trade_paths_and_account_handoff_are_unchanged(self):
        for market in ('AU','SC','WTI','Brent'):
            for trade in ('long','short','flat'):
                with self.subTest(market=market,trade=trade):
                    q, actual = fixture(market)
                    baseline = EvaluationAgent(ENV_V5).evaluate(dict(direction=trade),q,actual)
                    result = EvaluationAgent(ENV_V7).evaluate(dict(direction=trade,next_day_direction='down'),q,actual)
                    self.assertEqual(result['v3_daily'],baseline['v3_daily'])
                    self.assertEqual(result['account_state_after'],baseline['account_state_after'])
                    self.assertFalse(result['direction_correct'])
                    next_q = dict(q,case_id='next',input_date=q['target_date'],target_date='2026-11-20')
                    self.assertEqual(EvaluationAgent(ENV_V7).trading_context(next_q,[(q,result)]),
                                     EvaluationAgent(ENV_V5).trading_context(next_q,[(q,baseline)]))

    def test_direction_can_be_graded_while_trade_waits_for_rule_data(self):
        q, actual = fixture('SC');q['trading_v3'].pop('fees')
        result = EvaluationAgent(ENV_V7).evaluate(dict(direction='long',next_day_direction='up'),q,actual)
        self.assertEqual(result['status'],'predicted_pending')
        self.assertTrue(result['direction_correct'])
        metrics = aggregate_metrics([dict(result,case_id=q['case_id'])],[q],environment_id=ENV_V7)
        self.assertTrue(all(row['count']==0 for row in metrics if row['metric']=='trading_environment'))
        self.assertTrue(all(row['direction_accuracy']==1 for row in metrics if row['metric']=='next_day_direction'))

    def test_missing_or_invalid_prices_do_not_create_a_flat_truth(self):
        q, _ = fixture('SC')
        for close in (None,True,'NaN','Infinity','1e9999'):
            with self.subTest(close=close):
                grade = evaluate_direction(dict(next_day_direction='flat'),q,dict(close=close))
                self.assertEqual(grade['status'],'pending')
                self.assertIsNone(grade['correct'])

    def test_accuracy_counts_unique_questions_and_reports_coverage(self):
        questions, results = [], []
        for index,(market,forecast,status) in enumerate([
            ('SC','up','success'),('SC','down','success'),('WTI','up','success'),
            ('SC','up','failed'),('SC','up','predicted_pending')]):
            q, actual = fixture(market);q['case_id']='case-'+str(index);questions.append(q)
            result = EvaluationAgent(ENV_V7).evaluate(dict(direction='flat',next_day_direction=forecast),q,actual)
            result.update(case_id=q['case_id'],status=status)
            if status=='predicted_pending':
                result.pop('direction_evaluation')
                result['direction_correct']=None
            results.append(result)
        metrics = aggregate_metrics(results,questions,environment_id=ENV_V7)
        forecasts = [row for row in metrics if row['metric']=='next_day_direction']
        overall = next(row for row in forecasts if row['scope']=='overall')
        self.assertEqual((overall['correct'],overall['count'],overall['total']),(2,3,5))
        self.assertEqual((overall['failed'],overall['pending']),(1,1))
        self.assertAlmostEqual(overall['direction_accuracy'],2/3)
        self.assertEqual(overall['coverage'],3/5)
        sc = next(row for row in forecasts if row['family']=='SC')
        self.assertEqual(sc['direction_accuracy'],.5)
        # Four copies of each trade ledger never become four forecast samples.
        self.assertEqual(len([row for row in metrics if row['metric']=='trading_environment']),8)
        empty = aggregate_metrics([],questions,environment_id=ENV_V7)
        self.assertTrue(all(row['direction_accuracy'] is None for row in empty if row['metric']=='next_day_direction'))

    def test_manager_freezes_both_outputs_and_publishes_accuracy_without_truth_leakage(self):
        first,actual1=fixture('SC');second=deepcopy(first)
        second.update(case_id='second',input_date=first['target_date'],target_date='2026-11-20',news_cutoff_exclusive='2026-11-20')
        benchmark=FakeBenchmark();benchmark.questions=[second,first]
        benchmark.labels={first['case_id']:actual1,'second':dict(actual1,target_date=second['target_date'],trading_v3={'private_marker':'future-secret'})}
        class Predictor(FakePredictor):
            def predict(self,material,work,search_context=None):
                super().predict(material,work,search_context)
                return dict(direction='flat',next_day_direction='up' if len(self.calls)==1 else 'down',reason='fixture',public_analysis={'analysis_document':'Only provided evidence.'})
        with tempfile.TemporaryDirectory() as directory, mock.patch('env.runtime.evaluation.EvaluationManager._check_memory_leakage'):
            predictor=Predictor();manager=EvaluationManager(directory,benchmark,FakeNews(),predictor=predictor)
            try:
                run=manager.start(workers=4,evaluator_id=ENV_V7)
                final=manager.wait(run['run_id'],timeout=5)
                self.assertEqual(final['succeeded'],2,final)
                self.assertEqual(final['workers'],1)
                overall=next(row for row in final['metrics'] if row.get('scope')=='overall')
                self.assertEqual(overall['direction_accuracy'],.5)
                self.assertEqual(overall['count'],2)
                self.assertNotIn('future-secret',str(predictor.calls))
                path=manager._path(run['run_id'])
                record=read_json(path/'cases'/first['case_id']/'result.json')
                lock=read_json(path/'cases'/first['case_id']/record['attempt']/'prediction-lock.json')
                self.assertEqual(lock['predicted']['next_day_direction'],'up')
                self.assertTrue(record['direction_correct'])
                trace=manager.get_case_trace(run['run_id'],first['case_id'])
                self.assertEqual(trace['direction_evaluation']['actual'],'up')
                self.assertEqual(trace['final_answer']['next_day_direction'],'up')
                self.assertEqual(record['output_protocol'],environment_spec(ENV_V7)['output_protocol'])
                self.assertIn('next_day_direction',predictor.calls[0]['question']['output_requirements']['schema'])
            finally:
                manager.close()

    def test_all_adapters_receive_the_required_forecast_field_with_custom_prompts(self):
        for adapter in ('chat','responses','cli'):
            with self.subTest(adapter=adapter),tempfile.TemporaryDirectory() as directory:
                root=Path(directory);q,_=fixture('SC')
                generated=QuestionGenerationAgent(ENV_V7).generate(dict(q,answer='future-secret'),output_instruction='custom')
                self.assertNotIn('future-secret',generated['question'])
                material=dict(question=generated,trading_environment_id=ENV_V7,environment_injection='custom')
                write_json(root/'news.json',[]);write_json(root/'indicators.json',[])
                context=dict(case={k:v for k,v in q.items() if k in PUBLIC_CASE_FIELDS},environment_id='env01',
                             news_snapshot_path=str(root/'news.json'),news_snapshot_sha256=digest([]),
                             indicator_snapshot_path=str(root/'indicators.json'),indicator_snapshot_sha256=digest([]))
                captured=[]
                if adapter=='cli':
                    client=CodexPricePredictor(executable='/fixture/codex');process=mock.Mock()
                    def communicate(text,**kwargs):
                        captured.append(text);raise RuntimeError('captured')
                    process.communicate.side_effect=communicate
                    dispatch=mock.patch('env.runtime.evaluation.subprocess.Popen',return_value=process)
                else:
                    client=AIHubPricePredictor('deepseek-v4-pro',api_key='fixture',api_protocol=adapter)
                    def request(payload,protocol='chat'):
                        captured.append(payload['input' if adapter=='responses' else 'messages'][0]['content']);raise RuntimeError('captured')
                    dispatch=mock.patch.object(client,'_request',side_effect=request)
                with dispatch,self.assertRaisesRegex(RuntimeError,'captured'):
                    client.predict(material,root/'model',search_context=context)
                prefix=captured[0].rsplit('\n',1)[0]
                self.assertIn('independent next_day_direction',prefix)
                self.assertIn(NEXT_DAY_DIRECTION_PROMPT,prefix)
                self.assertNotIn('Submit only direction',prefix)

    def test_live_prediction_waits_for_truth_and_settles_without_another_model_call(self):
        benchmark=FakeBenchmark('live')
        live=next(q for q in benchmark.questions if q['family']=='SC')
        template,actual=fixture('SC')
        live.update(trading_v3=deepcopy(template['trading_v3']),series_type='single_month',contract_code='SC2701')
        fees=live['trading_v3'].pop('fees')
        actual['target_date']=live['target_date']
        benchmark.questions=[live];benchmark.truth={live['case_id']:actual}
        class Predictor(FakePredictor):
            def predict(self,material,work,search_context=None):
                super().predict(material,work,search_context)
                return dict(direction='long',next_day_direction='up',reason='fixture')
        with tempfile.TemporaryDirectory() as directory, mock.patch('env.runtime.evaluation._validate_live_open'), \
             mock.patch('env.runtime.evaluation.EvaluationManager._check_memory_leakage'):
            predictor=Predictor();manager=EvaluationManager(directory,benchmark,FakeNews(),predictor=predictor)
            try:
                run=manager.start(mode='live',evaluator_id=ENV_V7)
                pending=manager.wait(run['run_id'],timeout=5)
                self.assertEqual(pending['pending'],1)
                overall=next(row for row in pending['metrics'] if row.get('scope')=='overall')
                self.assertIsNone(overall['direction_accuracy'])
                self.assertEqual(overall['count'],0)
                benchmark.publish_truth=True
                graded=manager.settle(run['run_id'],refresh=False)
                self.assertEqual(graded['cases'][0]['status'],'predicted_pending')
                self.assertTrue(graded['cases'][0]['direction_correct'])
                self.assertEqual(next(row for row in graded['metrics'] if row.get('scope')=='overall')['direction_accuracy'],1)
                benchmark.truth[live['case_id']]['trading_v3']=dict(fees=fees)
                final=manager.settle(run['run_id'],refresh=False)
                self.assertEqual(final['succeeded'],1)
                self.assertEqual(len(predictor.calls),1)
                self.assertEqual(final['cases'][0]['predicted']['next_day_direction'],'up')
            finally:
                manager.close()


if __name__=='__main__':
    unittest.main()
