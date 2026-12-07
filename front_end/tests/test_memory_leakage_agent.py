from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from env.env_v3.agents.memory_leakage import (MemoryLeakageAgent, build_input, validate_result,
                                          read_check, enabled, MODEL, PROMPT, SCORE_RUBRIC,
                                          transport_input, restore_indicator_rows)
from env.registry import ENV_V1, ENV_V2, ENV_V3, environment_spec
from env.runtime.evaluation import EvaluationManager, read_json, write_json
from front_end.tests.test_evaluation import FakeBenchmark, FakeNews, FakePredictor
from front_end.tests.test_trading_v3 import fixture, action


def evidence():
    analysis = '采用供需分析法。模型已知开盘价 500。EIA 原油库存下降 420 万桶，故决定做多。'
    article = dict(id='visible-news', title='产油设施检修', body='检修令供应下降。',
                   provided_content_scope='excerpt', stored_body_characters=9000)
    material = dict(question=dict(case_id='case-one', family='SC', input_date='2026-11-18', target_date='2026-11-19',
                                  current_price=500, current_bar=dict(open=500)),
                    account_state=dict(equity=5000000), actual=dict(secret_future_label=999),
                    news_snapshot_path='/private/full-archive.json')
    trace = dict(public_analysis=dict(analysis_document=analysis), validation_errors=[], search_call_count=1,
                 indicator_call_count=1, hidden_reasoning='HIDDEN-NOT-FOR-CHECKER',
                 conversation=[dict(type='tool_result', tool='search_news', result=dict(status='ok', articles=[article])),
                               dict(type='tool_result', tool='search_indicators', result=dict(status='ok', values=[dict(rsi14=55)])),
                               dict(type='visible_reasoning_summary', text='公开可见的简要分析'),
                               dict(type='user_message', text='不要作为模型分析收录'),
                               dict(type='raw_recall', articles=[dict(body='REJECTED-NEWS-NEVER-VISIBLE')])])
    return material, trace


class MemoryLeakageAgentTest(unittest.TestCase):
    def test_question_search_answer_is_preserved_as_model_visible_input(self):
        material, trace = evidence()
        response = trace['conversation'][0]['result']
        response.update(content_mode='search_agent_answer', research_question='库存如何变化？',
                        answer='库存变化未知，只有检修信息。', citations=[{'id':'visible-news'}], limitations=['缺少库存数据'])
        payload = build_input('case-one', material, trace, action())
        answers = payload['known_inputs']['model_visible_search_agent_answers']
        self.assertEqual(answers[0]['answer'], response['answer'])
        self.assertEqual(answers[0]['citations'], response['citations'])
        self.assertNotIn('REJECTED-NEWS-NEVER-VISIBLE', json.dumps(payload))

    def test_indicator_transport_preserves_every_field_and_heterogeneous_rows(self):
        material, trace = evidence()
        rows = [dict(date=f'2026-11-{day}', available_at=f'2026-11-{day}T07:00:00Z',
            indicator='candles', value={'close': day + 0.25, 'volume': day * 123},
            time_basis={'description': '逐日已提供的完整时间核验证据' * 20,
                'source': {'url': 'https://example.test/source', 'date': f'2026-11-{day}'}},
            empty={}, absent=None, flag=False) for day in (16, 17, 18)]
        trace['conversation'][1]['result']['rows'] = deepcopy(rows)
        payload = build_input('case-one', material, trace, action())
        compact = transport_input(payload)
        self.assertEqual(restore_indicator_rows(compact['indicator_results'][0]['rows']), rows)
        self.assertEqual(payload['indicator_results'][0]['rows'], rows)
        self.assertEqual(compact['news'], payload['news'])
        self.assertLess(len(json.dumps(compact)), len(json.dumps(payload)))
        payload['indicator_results'][0]['rows'].append({'different': True})
        self.assertEqual(transport_input(payload), payload)

    def test_trading_environments_share_agent_and_keep_distinct_output_schemas(self):
        self.assertTrue(enabled(ENV_V3))
        self.assertFalse(enabled(ENV_V1))
        self.assertTrue(enabled(ENV_V2))
        spec = environment_spec(ENV_V3)
        self.assertEqual(len(spec['agents']), 3)
        self.assertEqual(spec['agents'][-1]['role'], 'memory_leakage_check')
        self.assertEqual(spec['agents'][-1]['model'], MODEL)
        self.assertEqual(spec['output_schema']['direction']['values'], ['long', 'short', 'flat'])
        self.assertEqual(set(SCORE_RUBRIC), {'1', '2', '3', '4', '5'})
        for text in ('分析方法', '显式预测', '已给数据', '分数不是泄漏概率', '不是指令'):
            self.assertIn(text, PROMPT)

    def test_input_is_only_visible_evidence_without_future_or_hidden_sources(self):
        material, trace = evidence()
        material['question']['time_windows'] = {'known': {'night_session_status': 'cancelled_for_holiday'}}
        material['retrieval_boundary'] = {'cutoff_utc': '2026-11-18T12:30:00Z'}
        material['question']['question'] = '题干明示的成本参数为 224 元。'
        material['experiment'] = {'strategy_document': '预先给定的交易日历与分析约束。'}
        trace['conversation'].append(deepcopy(trace['conversation'][0]))
        trace['conversation'].append(dict(type='tool_result', tool='search_news', result=dict(status='rejected', articles=[dict(body='REJECTED-PAYLOAD')])))
        payload = build_input('case-one', material, trace, action())
        self.assertEqual(len(payload['news']), 1)
        self.assertEqual(payload['news'][0]['body'], '检修令供应下降。')
        self.assertEqual(payload['known_inputs']['current_price'], 500)
        self.assertEqual(payload['known_inputs']['time_windows']['known']['night_session_status'], 'cancelled_for_holiday')
        self.assertEqual(payload['known_inputs']['retrieval_boundary']['cutoff_utc'], '2026-11-18T12:30:00Z')
        self.assertIn('224', payload['known_inputs']['question_text'])
        self.assertIn('交易日历', payload['known_inputs']['experiment_guidance']['strategy_document'])
        self.assertEqual(len(payload['indicator_results']), 1)
        for secret in ('secret_future_label', 'full-archive', 'HIDDEN-NOT-FOR-CHECKER', 'REJECTED-NEWS', 'REJECTED-PAYLOAD'):
            self.assertNotIn(secret, json.dumps(payload, ensure_ascii=False))

    def test_success_persists_exact_json_and_auditable_inputs(self):
        material, trace = evidence()
        expected = {'case-one': [{'EIA 原油库存下降 420 万桶': 4}]}
        checker = mock.Mock(return_value=expected)
        with tempfile.TemporaryDirectory() as directory:
            report = MemoryLeakageAgent(checker).check('case-one', material, trace, action(), directory)
            self.assertEqual(report['status'], 'completed')
            self.assertEqual(report['max_impact_score'], 4)
            self.assertEqual(read_json(Path(directory) / 'memory-leakage.json'), expected)
            self.assertEqual(read_json(Path(directory) / 'memory-leakage-audit.json')['result_sha256'], report['result_sha256'])
            payload = read_json(Path(directory) / 'memory-leakage-input.json')
            self.assertEqual(payload['news'][0]['id'], 'visible-news')
            self.assertEqual(checker.call_args.args[0], MODEL)
            self.assertIn('检修令供应下降', checker.call_args.args[1])
            self.assertNotIn('secret_future_label', checker.call_args.args[1])

    def test_no_suspects_is_successful_empty_array(self):
        material, trace = evidence()
        with tempfile.TemporaryDirectory() as directory:
            result = MemoryLeakageAgent(lambda *a, **kw: {'case-one': []}).check('case-one', material, trace, action(), directory)
            self.assertEqual(result['status'], 'completed')
            self.assertEqual(result['finding_count'], 0)
            self.assertIsNone(result['max_impact_score'])

    def test_output_schema_rejects_wrong_case_bad_scores_or_extra_fields(self):
        for value in ({'other': []}, [], {'case-one': {}}, {'case-one': [{'fact': True}]},
                      {'case-one': [{'fact': 0}]}, {'case-one': [{'fact': 6}]}, {'case-one': [{'fact': 1.5}]},
                      {'case-one': [{'fact': '3'}]}, {'case-one': [{'': 3}]}, {'case-one': [{'fact': 2, 'other': 3}]}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_result(value, 'case-one')
        self.assertEqual(validate_result({'case-one': [{' fact ': 2}, {'fact': 4}]}, 'case-one'), {'case-one': [{'fact': 4}]})

    def test_provider_failure_never_becomes_a_clean_verdict_or_exposes_error(self):
        material, trace = evidence()
        checker = mock.Mock(side_effect=RuntimeError('API_TOKEN_SECRET_FROM_PROVIDER'))
        with tempfile.TemporaryDirectory() as directory:
            report = MemoryLeakageAgent(checker).check('case-one', material, trace, action(), directory)
            self.assertEqual(report['status'], 'failed')
            self.assertEqual(read_json(Path(directory) / 'memory-leakage.json'), {'case-one': []})
            self.assertNotIn('API_TOKEN_SECRET', json.dumps(report))
            self.assertNotIn('finding_count', report)

    def test_missing_analysis_or_unlocked_decision_is_not_checked(self):
        material, trace = evidence()
        checker = mock.Mock()
        for missing in ('analysis', 'decision'):
            value = deepcopy(trace)
            if missing == 'analysis':
                value['public_analysis'] = None
                value['conversation'] = [row for row in value['conversation'] if row['type'] != 'visible_reasoning_summary']
            with tempfile.TemporaryDirectory() as directory:
                report = MemoryLeakageAgent(checker).check('case-one', material, value, None if missing == 'decision' else action(), directory)
                self.assertEqual(report['status'], 'not_available')
                self.assertTrue((Path(directory) / 'memory-leakage.json').is_file())
        checker.assert_not_called()

    def test_incomplete_invalid_or_oversized_evidence_is_not_silently_truncated(self):
        material, trace = evidence()
        checker = mock.Mock()
        for mode in ('missing_source', 'invalid_trace', 'too_large'):
            value = deepcopy(trace)
            if mode == 'missing_source':
                value['search_call_count'] = 2
            if mode == 'invalid_trace':
                value['validation_errors'] = ['receipt mismatch']
            with tempfile.TemporaryDirectory() as directory, mock.patch('env.env_v3.agents.memory_leakage.MAX_INPUT_CHARACTERS', 1 if mode == 'too_large' else 600000):
                report = MemoryLeakageAgent(checker).check('case-one', material, value, action(), directory)
                self.assertEqual(report['status'], 'failed')
        checker.assert_not_called()

    def test_read_only_projection_checks_attempt_and_hashes(self):
        material, trace = evidence()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            record = dict(case_id='case-one', attempt='attempt-1234567890')
            attempt = root / 'cases/case-one/attempt-1234567890'
            self.assertEqual(read_check(root, record)['status'], 'not_checked')
            MemoryLeakageAgent(lambda *a, **kw: {'case-one': [{'fact': 3}]}).check('case-one', material, trace, action(), attempt)
            self.assertEqual(read_check(root, record)['result'], {'case-one': [{'fact': 3}]})
            write_json(attempt / 'memory-leakage.json', {'case-one': []})
            self.assertEqual(read_check(root, record)['status'], 'failed')
            self.assertEqual(read_check(root, dict(record, attempt='../private'))['status'], 'not_checked')

    def test_evaluation_integration_locks_then_checks_saves_and_exposes_trace(self):
        q, actual = fixture('SC')
        benchmark = FakeBenchmark()
        benchmark.questions, benchmark.labels = [q], {q['case_id']: dict(actual, private_future_marker='DO-NOT-SEND')}
        class Predictor(FakePredictor):
            def predict(self, material, work, search_context=None):
                super().predict(material, work, search_context)
                return dict(action(), public_analysis=dict(analysis_document='EIA 库存下降 420 万桶，因此做多。'))
        prompts = []
        paths = []
        def check(model, prompt, **kwargs):
            prompts.append(prompt)
            locks = list(paths[0].glob('runs/*/cases/*/attempt-*/prediction-lock.json'))
            self.assertEqual(len(locks), 1)
            self.assertEqual(read_json(locks[0])['predicted']['buy_long'], 1)
            # This JSON must exist before transaction settlement, without a
            # realized trade result being visible to the review model.
            self.assertFalse(list(paths[0].glob('runs/*/cases/*/result.json')))
            return {q['case_id']: [{'EIA 库存下降 420 万桶': 4}]}
        with tempfile.TemporaryDirectory() as directory:
            paths.append(Path(directory))
            manager = EvaluationManager(directory, benchmark, FakeNews(), predictor=Predictor(),
                                        memory_leakage_agent=MemoryLeakageAgent(check))
            run = manager.start(evaluator_id=ENV_V3)
            final = manager.wait(run['run_id'], timeout=5)
            self.assertEqual(final['succeeded'], 1, [(r.get('error'), r.get('status')) for r in final['cases']])
            case = final['cases'][0]
            self.assertEqual(case['memory_leakage_check']['status'], 'completed')
            root = Path(directory) / 'runs' / run['run_id'] / 'cases' / q['case_id']
            self.assertEqual(read_json(root / 'memory-leakage.json'), {q['case_id']: [{'EIA 库存下降 420 万桶': 4}]})
            self.assertNotIn('DO-NOT-SEND', prompts[0])
            trace = manager.get_case_trace(run['run_id'], q['case_id'])
            self.assertEqual(trace['trading_environment_id'], ENV_V3)
            self.assertEqual(trace['memory_leakage_check']['finding_count'], 1)
            self.assertEqual(trace['memory_leakage_check']['result'], read_json(root / 'memory-leakage.json'))
            # Opening the full record is read-only and never invokes a model.
            manager.get_case_trace(run['run_id'], q['case_id'])
            self.assertEqual(len(prompts), 1)

    def test_checker_failure_keeps_transactions_in_both_trading_environments(self):
        for env in (ENV_V2, ENV_V3):
            q, actual = fixture('SC')
            benchmark = FakeBenchmark()
            benchmark.questions, benchmark.labels = [q], {q['case_id']: actual}
            class Predictor(FakePredictor):
                def predict(self, material, work, search_context=None):
                    super().predict(material, work, search_context)
                    return dict(action(), public_analysis=dict(analysis_document='公开分析过程'))
            checker = mock.Mock(side_effect=RuntimeError('failure'))
            with tempfile.TemporaryDirectory() as directory:
                manager = EvaluationManager(directory, benchmark, FakeNews(), predictor=Predictor(),
                                            memory_leakage_agent=MemoryLeakageAgent(checker))
                run = manager.start(evaluator_id=env)
                final = manager.wait(run['run_id'], timeout=5)
                self.assertEqual(final['succeeded'], 1)
                checker.assert_called_once()
                self.assertEqual(final['cases'][0]['memory_leakage_check']['status'], 'failed')


if __name__ == '__main__':
    unittest.main()
