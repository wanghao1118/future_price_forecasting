from pathlib import Path
import tempfile
import unittest

from newsdesk.environment_agents import EvaluationAgent, QuestionGenerationAgent, question_examples
from newsdesk.trading_environment import ENV_V1, ENV_V2, environment_spec
from newsdesk.evaluation import EvaluationManager, digest, write_json
from newsdesk.tests.test_evaluation import FakeBenchmark, FakeNews, FakePredictor, question


class EnvironmentAgentsTest(unittest.TestCase):
    def test_environments_have_expected_roles_and_generated_examples(self):
        for env in (ENV_V1, ENV_V2):
            spec = environment_spec(env)
            self.assertEqual([a['role'] for a in spec['agents']], ['question_generation', 'evaluation'] + (['memory_leakage_check'] if env == ENV_V2 else []))
            sample = question_examples(env)
            self.assertIn('非真实评估结果', sample['label'])
            self.assertEqual(sample['base_template'].splitlines()[1:], ['截止时间：{}', '补充信息：{}', '要求输出：{}'])
            self.assertIn('截止时间：2026-11-18T14:30:00+08:00', sample['generated_question'])
            self.assertNotIn('actual', sample['generated_question'])
        sample = question_examples(ENV_V2)
        self.assertEqual(sample['supplemental_information']['account_state']['equity'], 5002776)
        self.assertEqual(sample['supplemental_information']['previous_evaluation']['net_pnl'], 2776)

    def test_v2_handoff_rejects_pending_failed_future_and_wrong_market(self):
        current = dict(question('second', 'SC', 527), input_date='2026-10-21', target_date='2026-10-22')
        previous = dict(question('first', 'SC', 524), input_date='2026-10-20', target_date='2026-10-21')
        action = {'buy_long': 1, 'buy_short': 0, 'sell_long': 0, 'sell_short': 0}
        result = {'status': 'success', 'predicted': action, 'actual': {'open': 524, 'high': 530, 'low': 521, 'close': 527}}
        agent = EvaluationAgent(ENV_V2)
        context = agent.trading_context(current, [(previous, result)])
        generated = QuestionGenerationAgent(ENV_V2).generate(current, context)
        self.assertEqual(generated['supplemental_information']['account_state']['equity'], 5002776)
        self.assertNotIn('actual', generated['question'])
        for status in ('predicted_pending', 'failed'):
            with self.assertRaisesRegex(ValueError, '尚未成功结算'):
                agent.trading_context(current, [(previous, dict(result, status=status))])
        with self.assertRaisesRegex(ValueError, '可结算交易日'):
            agent.trading_context(current, [(dict(previous, target_date='2026-10-22'), result)])
        with self.assertRaisesRegex(ValueError, '市场不一致'):
            agent.trading_context(current, [(dict(previous, family='AU'), result)])

    def test_v2_executes_in_date_order_and_reuses_settled_equity(self):
        benchmark = FakeBenchmark()
        first = dict(question('first', 'SC', 524), input_date='2026-10-20', target_date='2026-10-21')
        second = dict(question('second', 'SC', 527), input_date='2026-10-21', target_date='2026-10-22', news_cutoff_exclusive='2026-10-22')
        benchmark.questions = [second, first]  # Deliberately reverse source order.
        benchmark.labels = {
            'first': {'open': 524, 'high': 530, 'low': 521, 'close': 527, 'target_date': '2026-10-21'},
            'second': {'open': 527, 'high': 538, 'low': 523, 'close': 535, 'target_date': '2026-10-22'},
        }
        class TradingPredictor(FakePredictor):
            def predict(self, material, work, search_context=None):
                super().predict(material, work, search_context)
                if material['question']['case_id'] == 'second':
                    self_test.assertTrue((run_path[0] / 'cases/first/result.json').is_file())
                return {'buy_long': 1, 'buy_short': 0, 'sell_long': 0, 'sell_short': 0, 'reason': 'fixture'}
        self_test, run_path = self, []
        with tempfile.TemporaryDirectory() as directory:
            predictor = TradingPredictor()
            manager = EvaluationManager(directory, benchmark, FakeNews(), predictor=predictor)
            # Capture the path before the worker can reach the predictor.
            original = manager._launch
            def launch(run_id, workers, retry_failed):
                run_path.append(Path(directory) / 'runs' / run_id)
                original(run_id, workers, retry_failed)
            manager._launch = launch
            started = manager.start(workers=4, evaluator_id=ENV_V2)
            final = manager.wait(started['run_id'], timeout=5)
            self.assertEqual(final['succeeded'], 2, final)
            self.assertEqual(final['workers'], 1)
            self.assertEqual([m['question']['case_id'] for m in predictor.calls], ['first', 'second'])
            info = predictor.calls[1]['question']['supplemental_information']
            self.assertEqual(info['account_state']['equity'], 5002776)
            self.assertEqual(info['previous_evaluation']['net_pnl'], 2776)
            self.assertNotIn('actual', info)
            self.assertEqual(next(row for row in final['cases'] if row['case_id'] == 'second')['account_state_before']['equity'], 5002776)

    def test_live_account_scope_and_unsettled_predecessor(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = EvaluationManager(directory, FakeBenchmark(), FakeNews())
            current = dict(question('today', 'SC'), input_date='2026-10-21', target_date='2026-10-22')
            previous = dict(question('yesterday', 'SC'), input_date='2026-10-20', target_date='2026-10-21')
            run = {'mode': 'live', 'experiment_id': 'exp-one', 'strategy_id': 'fixture',
                   'environment_id': 'env01', 'trading_environment_id': ENV_V2, 'started_at': '2026-10-21'}
            current_path = Path(directory) / 'runs/current'
            def save(name, metadata, cases):
                path = Path(directory) / 'runs' / name
                dataset = {'questions': cases, 'labels': {}}
                write_json(path / 'dataset.json', dataset)
                write_json(path / 'run.json', dict(metadata, dataset_snapshot_sha256=digest(dataset)))
                return path
            save('current', run, [current])
            old = save('previous', dict(run, started_at='2026-10-20'), [previous])
            save('other-model', dict(run, strategy_id='another'), [dict(previous, case_id='unrelated')])
            with self.assertRaisesRegex(ValueError, '尚未成功结算'):
                manager._trading_account_context(current_path, current)
            write_json(old / 'cases/yesterday/result.json', {'status': 'success', 'actual': {'open': 500, 'high': 510, 'low': 490, 'close': 505},
                'predicted': {'buy_long': 1, 'buy_short': 0, 'sell_long': 0, 'sell_short': 0}})
            state = manager._trading_account_context(current_path, current)
            self.assertEqual(state['account_dependency']['source_case_ids'], ['yesterday'])
            self.assertGreater(state['account_state']['equity'], 5000000)


if __name__ == '__main__':
    unittest.main()
