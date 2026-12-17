"""Environment ownership and dispatch remain independent after directory moves."""
from importlib import import_module
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from front_end.paths import PROJECT_ROOT
from env.registry import ENV_IDS, environment_spec, enforce_model_input_policy
from env.agents import QuestionGenerationAgent, EvaluationAgent


class EnvLayoutTests(unittest.TestCase):
    def test_every_active_environment_owns_agents_prompts_and_docs(self):
        found=[]
        for path in (PROJECT_ROOT/'env').glob('env_v*/manifest.json'):
            manifest=json.loads(path.read_text());found.append(manifest['environment_id'])
            for agent in manifest['agents']:
                target=path.parent/agent['file']
                self.assertTrue(target.is_file())
                self.assertFalse(target.is_symlink())
            for relative in ['service.py','environment.json','README.md','agents/README.md','prompts/injection.md','docs/API.md']:
                self.assertTrue((path.parent/relative).is_file())
        self.assertEqual(set(found),set(ENV_IDS))

    def test_dispatch_constructs_the_selected_environments_own_agent_classes(self):
        questions=[];evaluators=[];memories=[]
        for environment in ENV_IDS:
            prefix='env.'+environment.replace('-','_')
            question=QuestionGenerationAgent(environment)._agent
            evaluator=EvaluationAgent(environment)._agent
            self.assertEqual(question.__class__.__module__,prefix+'.agents.question_generation')
            self.assertEqual(evaluator.__class__.__module__,prefix+'.agents.evaluation')
            questions.append(question.__class__);evaluators.append(evaluator.__class__)
            if environment!='env-v1':memories.append(import_module(prefix+'.agents.memory_leakage').MemoryLeakageAgent)
        self.assertEqual(len(set(questions)),len(ENV_IDS))
        self.assertEqual(len(set(evaluators)),len(ENV_IDS))
        self.assertEqual(len(set(memories)),len(ENV_IDS)-1)

    def test_custom_policy_uses_only_the_selected_environment_prompt_files(self):
        v4=import_module('env.env_v4.service')
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'prompts').mkdir()
            (root/'policy.json').write_text(json.dumps(dict(required_prompts=['custom.md'])))
            (root/'prompts/custom.md').write_text('Independent Env v4 fixture policy')
            with patch.object(v4,'ROOT',root):
                self.assertIn('Independent Env v4 fixture policy',enforce_model_input_policy('env-v4','custom'))
                self.assertNotIn('Independent Env v4 fixture policy',enforce_model_input_policy('env-v5','custom'))

    def test_margin_and_trade_rules_are_independent_copies(self):
        v3=import_module('env.env_v3.settlement');v4=import_module('env.env_v4.settlement')
        self.assertIsNot(v3.RULES,v4.RULES)
        original=v4.RULES['SC']['initial_capital']
        with patch.dict(v3.RULES['SC'],initial_capital=123):
            self.assertEqual(v4.RULES['SC']['initial_capital'],original)
