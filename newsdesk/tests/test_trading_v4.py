"""V4 changes model input guidance while retaining the v3 trading contract."""

from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from newsdesk.environment_agents import EvaluationAgent, QuestionGenerationAgent
from newsdesk.evaluation import (AIHubPricePredictor, CodexPricePredictor, EvaluationManager,
    aggregate_metrics, answer_format_feedback, digest, extract_output_for_environment,
    output_schema_for_environment, read_json, write_json, PUBLIC_CASE_FIELDS)
from newsdesk.experiments import _codex_schema
from newsdesk.trading_environment import (ENV_V3, ENV_V4, NEWS_DATA_GROUNDING_PROMPT,
    environment_spec, normalize_environment_id)
from newsdesk.trading_v3_data import binding, install, apply, PROTOCOL
from newsdesk.tests.test_evaluation import FakeBenchmark, FakeNews, FakePredictor
from newsdesk.tests.test_trading_v3 import fixture


class DispatchCaptured(RuntimeError):
    pass


class TradingV4Test(unittest.TestCase):
    def test_v4_copies_v3_rules_schema_agents_and_adds_only_input_policy(self):
        v3, v4 = environment_spec(ENV_V3), environment_spec(ENV_V4)
        self.assertEqual(normalize_environment_id('eval-v4'), ENV_V4)
        for key in ('kind', 'model', 'metric_description', 'rules_version', 'rules_document_url',
                    'output_protocol', 'output_schema', 'agent_workflow_version', 'workflow', 'implementation_note'):
            self.assertEqual(v4[key], v3[key], key)
        self.assertEqual(v4['dependency_description'],v3['dependency_description'].replace('Env v3','Env v4',1))
        self.assertEqual(v4['injection_prompt'], v3['injection_prompt'].replace('Env v3','Env v4',1) + '\n' + NEWS_DATA_GROUNDING_PROMPT)
        self.assertNotIn(NEWS_DATA_GROUNDING_PROMPT, v3['injection_prompt'])
        self.assertEqual(v4['agents'][2], v3['agents'][2], 'The post-answer reviewer is unchanged')
        self.assertEqual(output_schema_for_environment(ENV_V4), output_schema_for_environment(ENV_V3))
        self.assertEqual(_codex_schema('live', ENV_V4), _codex_schema('live', ENV_V3))
        for direction in ('long','short','flat'):
            answer = dict(direction=direction,reason='fixture',public_analysis={'analysis_document':'新闻未查到，所需数据未知。'})
            self.assertEqual(extract_output_for_environment(answer, ENV_V4), extract_output_for_environment(answer, ENV_V3))
            self.assertIsNone(answer_format_feedback(answer, document_required=True, environment_id=ENV_V4))

    def test_identical_accounts_settlement_and_missing_data_behavior(self):
        for market in ('AU','SC','WTI','Brent','GC'):
            q, actual = fixture('AU' if market=='GC' else market)
            if market=='GC':
                q.update(family='GC',contract_code='GCZ26',currency='USD')
                q['trading_v3']['account_currency'] = 'USD'
                q['trading_v3']['fees']['broker_per_side'] = 2
                q['trading_v3']['history'] = [dict(row,contract_code='GCZ26') for row in q['trading_v3']['history']]
                actual['settlement'] = actual['close']
            answer = dict(direction='long',reason='fixture')
            v3 = EvaluationAgent(ENV_V3).evaluate(answer,q,actual)
            v4 = EvaluationAgent(ENV_V4).evaluate(answer,q,actual)
            self.assertEqual(v4, v3)
            current = dict(q,case_id='next',input_date=q['target_date'],target_date='2026-11-20')
            self.assertEqual(EvaluationAgent(ENV_V4).trading_context(current,[(q,v4)]), EvaluationAgent(ENV_V3).trading_context(current,[(q,v3)]))
            with self.assertRaisesRegex(ValueError,'尚未成功结算'):
                EvaluationAgent(ENV_V4).trading_context(current,[(q,dict(v4,status='predicted_pending'))])
            cases = [dict(v4,case_id=q['case_id'])]
            metrics = aggregate_metrics(cases,[q],environment_id=ENV_V4)
            expected = aggregate_metrics(cases,[q],environment_id=ENV_V3)
            self.assertEqual(metrics,[dict(row,environment_id=ENV_V4) for row in expected])

    def test_custom_question_instructions_cannot_omit_data_policy(self):
        q, _ = fixture('SC')
        result = QuestionGenerationAgent(ENV_V4).generate(dict(q,actual={'secret':123},answer='hidden'),output_instruction='自定义输出格式')
        self.assertIn(NEWS_DATA_GROUNDING_PROMPT,result['output_requirements']['instruction'])
        self.assertEqual(result['environment_id'],ENV_V4)
        self.assertNotIn('hidden',result['question'])
        self.assertNotIn('secret',result['question'])

    def test_both_model_adapters_dispatch_policy_in_top_level_prompt(self):
        for env in (ENV_V3,ENV_V4):
            for adapter in ('chat','responses','cli'):
                with self.subTest(env=env,adapter=adapter), tempfile.TemporaryDirectory() as directory:
                    root = Path(directory); q, _ = fixture('SC')
                    generated = QuestionGenerationAgent(env).generate(q)
                    material = dict(question=generated,trading_environment_id=env,environment_injection='自定义输出格式')
                    write_json(root/'news.json',[]); write_json(root/'indicators.json',[])
                    context = dict(case={key:value for key,value in q.items() if key in PUBLIC_CASE_FIELDS},environment_id='env01',news_snapshot_path=str(root/'news.json'),news_snapshot_sha256=digest([]),indicator_snapshot_path=str(root/'indicators.json'),indicator_snapshot_sha256=digest([]))
                    captured = []
                    if adapter == 'cli':
                        client = CodexPricePredictor(executable='/fixture/codex')
                        process = mock.Mock()
                        def communicate(text, **kwargs):
                            captured.append(text); raise DispatchCaptured()
                        process.communicate.side_effect = communicate
                        dispatch = mock.patch('newsdesk.evaluation.subprocess.Popen',return_value=process)
                    else:
                        client = AIHubPricePredictor('deepseek-v4-pro',api_key='fixture',api_protocol=adapter)
                        def request(payload, protocol='chat'):
                            captured.append(payload['input' if adapter=='responses' else 'messages'][0]['content'])
                            raise DispatchCaptured()
                        dispatch = mock.patch.object(client,'_request',side_effect=request)
                    with dispatch, self.assertRaises(DispatchCaptured):
                        client.predict(material,root/'model',search_context=context)
                    self.assertEqual(len(captured),1)
                    self.assertEqual(read_json(root/'model/prompt.json')['text'],captured[0])
                    prefix = captured[0].rsplit('\n',1)[0]
                    self.assertEqual(NEWS_DATA_GROUNDING_PROMPT in prefix,env==ENV_V4)
                    self.assertIn('direction (long, short or flat)',prefix)

    def test_v4_host_history_uses_the_existing_v3_hash_and_data_contract(self):
        self.assertEqual(binding(ENV_V4),binding(ENV_V3))
        q, actual = fixture('SC')
        q['cutoff_utc'] = '2026-11-18T06:30:00Z'
        dataset = dict(questions=[q],labels={q['case_id']:actual})
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_json(root/'run.json',dict(trading_environment_id=ENV_V4,dataset_snapshot_sha256=digest(dataset)))
            write_json(root/'dataset.json',dataset)
            with mock.patch('newsdesk.evaluation.retrieval_metadata',return_value={'cutoff_utc':q['cutoff_utc']}):
                checksum = install(root,dict(protocol=PROTOCOL,dataset_snapshot_sha256=digest(dataset),cases={q['case_id']:dict(known=deepcopy(q['trading_v3']),known_at='2026-11-17T00:00:00Z',sources=['synthetic fixture'])}))
            self.assertEqual(read_json(root/'run.json')['trading_v3_host_data_sha256'],checksum)
            applied,_ = apply(root,{key:value for key,value in q.items() if key!='trading_v3'},actual)
            self.assertEqual(applied['trading_v3'],q['trading_v3'])
            (root/'trading-v3-host-data.json').write_text('{}')
            with self.assertRaisesRegex(ValueError,'哈希'):
                apply(root,q,actual)

    def test_manager_keeps_v4_serial_handoff_and_four_ledgers(self):
        first, actual1 = fixture('SC'); second = deepcopy(first)
        second.update(case_id='second',input_date='2026-11-19',target_date='2026-11-20',news_cutoff_exclusive='2026-11-20')
        benchmark = FakeBenchmark(); benchmark.questions = [second,first]
        benchmark.labels = {first['case_id']:actual1,'second':dict(actual1,target_date=second['target_date'],trading_v3={'private_marker':'future-secret'})}
        class Predictor(FakePredictor):
            def predict(self,material,work,search_context=None):
                super().predict(material,work,search_context)
                return dict(direction='long',reason='fixture',public_analysis={'analysis_document':'仅使用已提供信息，未查到数据明确未知。'})
        with tempfile.TemporaryDirectory() as directory, mock.patch('newsdesk.evaluation.EvaluationManager._check_memory_leakage'):
            predictor = Predictor(); manager = EvaluationManager(directory,benchmark,FakeNews(),predictor=predictor)
            run = manager.start(workers=4,evaluator_id=ENV_V4)
            final = manager.wait(run['run_id'],timeout=5)
            self.assertEqual(final['succeeded'],2,final)
            self.assertEqual(final['workers'],1)
            self.assertEqual([row['question']['case_id'] for row in predictor.calls],[first['case_id'],'second'])
            self.assertEqual(predictor.calls[1]['account_state']['v3_paths']['fixed-base']['equity'],5000776)
            self.assertTrue(all(row['trading_environment']['id']==ENV_V4 for row in predictor.calls))
            self.assertTrue(all(NEWS_DATA_GROUNDING_PROMPT in row['question']['question'] for row in predictor.calls))
            self.assertNotIn('future-secret',str(predictor.calls))
            self.assertEqual(len(final['metrics']),4)
            self.assertTrue(all(row['environment_id']==ENV_V4 for row in final['metrics']))


if __name__ == '__main__':
    unittest.main()
