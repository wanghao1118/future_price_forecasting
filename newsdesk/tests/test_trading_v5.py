"""Env v5 copies Env v4 and tightens non-indicator information grounding."""

import tempfile
import unittest
from pathlib import Path
from unittest import mock

from newsdesk.environment_agents import QuestionGenerationAgent
from newsdesk.evaluation import (
    AIHubPricePredictor,
    CodexPricePredictor,
    PUBLIC_CASE_FIELDS,
    digest,
    read_json,
    write_json,
)
from newsdesk.trading_environment import (
    ENV_V3,
    ENV_V4,
    ENV_V5,
    NEWS_DATA_GROUNDING_PROMPT,
    NON_INDICATOR_INFORMATION_PROMPT,
    enforce_model_input_policy,
    environment_spec,
    normalize_environment_id,
)
from newsdesk.trading_v3_data import binding
from newsdesk.tests.test_trading_v3 import fixture


class TradingV5Test(unittest.TestCase):
    def test_v5_copies_v4_contract_and_adds_non_indicator_policy(self):
        v4, v5 = environment_spec(ENV_V4), environment_spec(ENV_V5)
        self.assertEqual(normalize_environment_id('eval-v5'), ENV_V5)
        for key in ('kind', 'model', 'metric_description', 'rules_version', 'rules_document_url',
                    'output_protocol', 'output_schema', 'workflow'):
            self.assertEqual(v5[key], v4[key], key)
        self.assertIn(NEWS_DATA_GROUNDING_PROMPT, v5['injection_prompt'])
        self.assertIn(NON_INDICATOR_INFORMATION_PROMPT, v5['injection_prompt'])
        self.assertNotIn(NON_INDICATOR_INFORMATION_PROMPT, v4['injection_prompt'])
        self.assertIn(NON_INDICATOR_INFORMATION_PROMPT, v5['agents'][1]['prompt'])
        self.assertEqual(v5['agents'][2], v4['agents'][2])
        self.assertEqual(binding(ENV_V5), binding(ENV_V4))

    def test_custom_instruction_cannot_remove_v5_policies(self):
        result = enforce_model_input_policy(ENV_V5, '自定义输出格式')
        self.assertIn(NEWS_DATA_GROUNDING_PROMPT, result)
        self.assertIn(NON_INDICATOR_INFORMATION_PROMPT, result)
        self.assertEqual(enforce_model_input_policy(ENV_V3, '自定义输出格式'), '自定义输出格式')

    def test_actual_model_prompt_contains_v5_policy_for_all_adapters(self):
        for adapter in ('chat', 'responses', 'cli'):
            with self.subTest(adapter=adapter), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                question, _ = fixture('SC')
                generated = QuestionGenerationAgent(ENV_V5).generate(question)
                material = dict(question=generated, trading_environment_id=ENV_V5,
                                environment_injection='自定义输出格式')
                write_json(root / 'news.json', [])
                write_json(root / 'indicators.json', [])
                context = dict(
                    case={key: value for key, value in question.items() if key in PUBLIC_CASE_FIELDS},
                    environment_id='env01',
                    news_snapshot_path=str(root / 'news.json'),
                    news_snapshot_sha256=digest([]),
                    indicator_snapshot_path=str(root / 'indicators.json'),
                    indicator_snapshot_sha256=digest([]),
                )
                captured = []
                if adapter == 'cli':
                    client = CodexPricePredictor(executable='/fixture/codex')
                    process = mock.Mock()
                    def communicate(text, **kwargs):
                        captured.append(text)
                        raise RuntimeError('captured')
                    process.communicate.side_effect = communicate
                    dispatch = mock.patch('newsdesk.evaluation.subprocess.Popen', return_value=process)
                else:
                    client = AIHubPricePredictor('deepseek-v4-pro', api_key='fixture', api_protocol=adapter)
                    def request(payload, protocol='chat'):
                        captured.append(payload['input' if adapter == 'responses' else 'messages'][0]['content'])
                        raise RuntimeError('captured')
                    dispatch = mock.patch.object(client, '_request', side_effect=request)
                with dispatch, self.assertRaisesRegex(RuntimeError, 'captured'):
                    client.predict(material, root / 'model', search_context=context)
                self.assertEqual(len(captured), 1)
                self.assertEqual(read_json(root / 'model/prompt.json')['text'], captured[0])
                prompt = captured[0].rsplit('\n', 1)[0]
                self.assertIn(NEWS_DATA_GROUNDING_PROMPT, prompt)
                self.assertIn(NON_INDICATOR_INFORMATION_PROMPT, prompt)


if __name__ == '__main__':
    unittest.main()
