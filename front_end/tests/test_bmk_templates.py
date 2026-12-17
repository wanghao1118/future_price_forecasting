from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from bmk.bmk_templates import project_bmk_question
from env.registry import ENV_V1, ENV_V2, inject_bmk_question


def sample():
    return {'case_id': 'sc-case', 'family': 'SC', 'contract_code': 'SC0', 'unit': '元 / 桶',
            'input_date': '2026-11-03', 'target_date': '2026-11-04',
            'current_price': 500, 'current_bar': {'open': 498, 'high': 505, 'low': 497, 'close': 500},
            'time_windows': {'timezone': 'UTC', 'information_cutoff_utc': '2026-11-03T07:00:00Z'},
            'actual': {'open': 510, 'high': 519.7, 'low': 508, 'close': 515.8, 'target_date': '2026-11-04'}}


class BMKTemplatesTest(unittest.TestCase):
    def test_base_template_has_exactly_three_empty_slots_and_separate_answer(self):
        original = sample()
        before = deepcopy(original)
        result = project_bmk_question(original)
        lines = result['question'].splitlines()
        self.assertEqual(len(lines), 4)
        self.assertTrue(lines[0].startswith('今日行情：'))
        self.assertIn('开盘 498', lines[0])
        self.assertEqual(lines[1:], ['截止时间：{}', '补充信息：{}', '要求输出：{}'])
        self.assertEqual(result['cutoff_time'], {})
        self.assertTrue(result['answer'].startswith('次日行情：'))
        self.assertIn('收盘 515.8', result['answer'])
        self.assertNotIn('515.8', result['question'])
        self.assertEqual(original, before)
        self.assertEqual(result['time_windows']['information_cutoff_utc'], '2026-11-03T15:00:00+08:00')
        del original['actual']
        self.assertEqual(project_bmk_question(original)['answer'], '次日行情：待结算')

    def test_env_v1_and_v2_fill_slots_without_leaking_realized_truth(self):
        for selected, required in [(ENV_V1, 'return_pct'), (ENV_V2, 'buy_long')]:
            with self.subTest(environment=selected):
                result = inject_bmk_question(sample(), selected, {'account': {'cash': 5000000}})
                lines = result['question'].splitlines()
                self.assertEqual(len(lines), 4)
                self.assertEqual(lines[1], '截止时间：2026-11-03T15:00:00+08:00')
                self.assertEqual(result['cutoff_time'], '2026-11-03T15:00:00+08:00')
                information = json.loads(lines[2].split('：', 1)[1])
                requirements = json.loads(lines[3].split('：', 1)[1])
                self.assertEqual(information['account']['cash'], 5000000)
                self.assertIn(required, requirements['schema'])
                self.assertNotIn('actual', result)
                self.assertNotIn('515.8', json.dumps(result))
                self.assertNotIn('519.7', json.dumps(result))
                self.assertEqual(result['question_template'].splitlines()[1:], ['截止时间：{}', '补充信息：{}', '要求输出：{}'])

    def test_direct_live_prompt_uses_env_injected_template(self):
        from strategy.experiments import ExperimentStore
        with tempfile.TemporaryDirectory() as directory:
            store = ExperimentStore.__new__(ExperimentStore)
            store.root = Path(directory)
            store.named_results = False
            (store.root / 'exp-fixture').mkdir()
            (store.root / 'exp-fixture' / 'strategy.md').write_text('只使用已知信息。')
            prompt = store._live_prompt({'id': 'exp-fixture', 'models': ['fixture'], 'mcp': [], 'environment': ENV_V2}, sample())
            self.assertIn('今日行情：', prompt)
            self.assertIn('补充信息：{', prompt)
            self.assertIn('buy_long', prompt)
            self.assertNotIn('要求输出：{}', prompt)
            self.assertNotIn('515.8', prompt)

    def test_env_cutoff_uses_host_boundary_and_rejects_unverified_time(self):
        result = inject_bmk_question(sample(), ENV_V1, {'retrieval_boundary': {'cutoff_utc': '2026-11-03T23:30:00Z'}})
        self.assertEqual(result['cutoff_time'], '2026-11-04T07:30:00+08:00')
        self.assertIn('截止时间：2026-11-04T07:30:00+08:00', result['question'])
        for boundary in [{'allowed': False, 'cutoff_utc': '2026-11-03T23:30:00Z'}, {'cutoff_utc': '2026-11-03T23:30:00'}]:
            with self.assertRaises(ValueError):
                inject_bmk_question(sample(), ENV_V1, {'retrieval_boundary': boundary})
        missing = sample()
        missing['time_windows']['information_cutoff_utc'] = '2026-11-03T07:00:00'
        self.assertIsNone(inject_bmk_question(missing)['cutoff_time'])
        self.assertIn('截止时间：待核实', inject_bmk_question(missing)['question'])

    def test_evaluation_dispatch_injects_bmk_slots_before_predictor(self):
        from env.runtime.evaluation import EvaluationManager
        from front_end.tests.test_evaluation import FakeBenchmark, FakeNews, FakePredictor
        with tempfile.TemporaryDirectory() as directory:
            predictor = FakePredictor()
            manager = EvaluationManager(directory, FakeBenchmark(), FakeNews(), predictor=predictor)
            with patch.object(manager, '_experiment_material', return_value={
                    'id': 'exp-test', 'environment': ENV_V1, 'strategy_mode': 'independent-actions'}):
                started = manager.start(workers=1)
                finished = manager.wait(started['run_id'], timeout=5)
            self.assertEqual(finished['succeeded'], 2)
            self.assertEqual(len(predictor.calls), 2)
            for material in predictor.calls:
                question = material['question']
                self.assertEqual(question['question_template'].splitlines()[1:], ['截止时间：{}', '补充信息：{}', '要求输出：{}'])
                lines = question['question'].splitlines()
                from front_end.timezones import parse_timestamp
                self.assertEqual(parse_timestamp(question['cutoff_time']), parse_timestamp(material['retrieval_boundary']['cutoff_utc']))
                self.assertEqual(lines[1], '截止时间：' + question['cutoff_time'])
                self.assertTrue(json.loads(lines[2].split('：', 1)[1]))
                self.assertIn('direction', json.loads(lines[3].split('：', 1)[1])['schema'])
                self.assertNotIn('answer', question)
                self.assertNotIn('actual', question)


if __name__ == '__main__':
    unittest.main()
