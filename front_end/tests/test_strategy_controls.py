"""Strategy ablation isolation, frozen material and bounded batch admission."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from env.runtime.evaluation import EvaluationManager, AIHubPricePredictor, read_json, write_json, digest
from strategy.experiments import ExperimentStore, WATCHDOG_MAX_RESTARTS
from front_end.tests.test_evaluation import FakeBenchmark, FakeNews, make_context


class StrategyControlsTest(unittest.TestCase):
    def test_no_strategy_retains_mcp_but_never_reads_or_injects_document(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            store = ExperimentStore(root / 'data', None, root / 'news.sqlite3', None)
            write_json(root / 'data' / 'evaluations' / 'pause.json', {'paused': True})
            base = dict(name='control', submitter='fixture', models=['deepseek-v4-pro'],
                        mcp=['neodata-local-search'], environment='env-v4', bmk=['backtestingv6'], prompt='')
            control = store.create(dict(base, strategy_enabled=False))
            path = store.root / control['id']
            self.assertFalse((path / 'strategy.md').exists())
            # Even an accidentally present strategy file is ignored in a control.
            (path / 'strategy.md').write_text('SECRET STRATEGY', encoding='utf-8')
            manager = EvaluationManager(root / 'data' / 'evaluations', None, None)
            material = manager._experiment_material(dict(experiment_id=control['id']))
            self.assertFalse(material['strategy_enabled'])
            self.assertNotIn('strategy_document', material)
            self.assertNotIn('SECRET', json.dumps(material))
            self.assertEqual(material['mcp'], ['neodata-local-search'])
            with self.assertRaises(ValueError):
                store.create(dict(base, strategy_enabled=False, strategy_doc=dict(content='SECRET')))
            with self.assertRaises(ValueError):
                store.create(dict(base, strategy_enabled='false'))
            with self.assertRaises(ValueError):
                store.create(base)  # Existing callers still require a strategy by default.

    def test_start_freezes_both_arms_and_execution_parameters(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manager = EvaluationManager(root / 'data' / 'evaluations', FakeBenchmark(), FakeNews())
            for enabled in (True, False):
                identifier = 'exp-treatment' if enabled else 'exp-control'
                config = dict(strategy_enabled=enabled, mcp=['local-search'], environment='env-v1',
                              generation_overrides=dict(max_output_tokens=32768, timeout=660, gateway_timeout=600),
                              dispatch_group='batch-test', dispatch_limit=1, retry_scope_by_progress=True,
                              news_review_policy='publication-cutoff-v1')
                exp = root / 'data' / 'experiments' / identifier
                write_json(exp / 'config.json', config)
                if enabled:
                    (exp / 'strategy.md').write_text('# exact original\n黄金', encoding='utf-8')
                def check_before_launch(run_id, *args, **kwargs):
                    saved = read_json(manager._path(run_id) / 'run.json')
                    self.assertEqual(saved['news_review_policy'], config['news_review_policy'])
                with patch.object(manager, '_launch', side_effect=check_before_launch):
                    run = manager.start(experiment_id=identifier, workers=1)
                frozen = read_json(manager._path(run['run_id']) / 'experiment-material.json')
                self.assertEqual(run['experiment_material_sha256'], digest(frozen))
                self.assertEqual(frozen['strategy_enabled'], enabled)
                self.assertEqual('strategy_document' in frozen, enabled)
                self.assertNotIn('generation_overrides', frozen)
                self.assertEqual(run['generation_overrides'], config['generation_overrides'])
                self.assertEqual(run['dispatch_limit'], 1)
                self.assertTrue(run['retry_scope_by_progress'])
                self.assertEqual(frozen['news_review_policy'], config['news_review_policy'])
                write_json(exp / 'config.json', dict(config, prompt='changed later'))
                self.assertNotEqual(read_json(exp / 'config.json').get('prompt'), frozen.get('prompt'))

    def test_queue_capacity_and_waiting_do_not_consume_retries(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manager = EvaluationManager(root / 'evaluations', None, None)
            for identifier in ['run-first', 'run-next']:
                write_json(manager.root / 'runs' / identifier / 'run.json',
                           dict(run_id=identifier, dispatch_group='batch', dispatch_limit=1, status='queued'))
            alive = Mock(); alive.is_alive.return_value = True
            manager._threads['run-first'] = alive
            store = ExperimentStore(root, None, root / 'news.sqlite3', manager)
            item = dict(id='fixture', name='fixture')
            store._data = dict(items=[item])
            record = read_json(manager._path('run-next') / 'run.json')
            with patch.object(manager, 'resume') as resume:
                self.assertFalse(store._restart_evaluation(item, record, 'waiting'))
                resume.assert_not_called()
                self.assertNotIn('watchdog', item)
                alive.is_alive.return_value = False
                self.assertTrue(store._restart_evaluation(item, record, 'admitted'))
                resume.assert_called_once_with('run-next', workers=1, retry_failed=True)
                self.assertNotIn('watchdog', item)

    def test_actual_prompt_has_no_strategy_instruction_for_control(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            context = make_context(root)
            for enabled in (True, False):
                predictor = AIHubPricePredictor('deepseek-v4-pro', api_key='fixture-key')
                experiment = dict(strategy_enabled=enabled, mcp=['local-search'], prompt='')
                if enabled:
                    experiment['strategy_document'] = '# unique strategy sentinel'
                work = root / str(enabled)
                with patch.object(predictor, '_request', side_effect=RuntimeError('stop after prompt capture')):
                    with self.assertRaises(RuntimeError):
                        predictor.predict(dict(question=context['case'], experiment=experiment), work, context)
                text = read_json(work / 'prompt.json')['text']
                self.assertEqual('Use the experiment strategy guidance' in text, enabled)
                self.assertEqual('unique strategy sentinel' in text, enabled)

    def test_external_worker_pid_cannot_reset_watchdog_retry_budget(self):
        for progress_scoped in (False, True):
            with self.subTest(progress_scoped=progress_scoped), tempfile.TemporaryDirectory() as directory:
                root=Path(directory)
                manager=EvaluationManager(root/'evaluations',None,None)
                store=ExperimentStore(root,None,root/'news.sqlite3',manager)
                item=dict(id='fixture',name='fixture');store._data=dict(items=[item])
                record=dict(run_id='run-failed',status='failed',owner_pid=os.getpid()+100000,
                            succeeded=0,retry_scope_by_progress=progress_scoped)
                write_json(manager.root/'runs'/'run-failed'/'run.json',record)
                with patch.object(manager,'resume') as resume:
                    for attempt in range(WATCHDOG_MAX_RESTARTS):
                        record['owner_pid']+=1
                        self.assertTrue(store._restart_evaluation(item,record,'same failed case'))
                        self.assertEqual(item['watchdog']['restart_counts']['run-failed'],attempt+1)
                    self.assertFalse(store._restart_evaluation(item,record,'same failed case'))
                    self.assertEqual(resume.call_count,WATCHDOG_MAX_RESTARTS)
                    if progress_scoped:
                        record['succeeded']=1
                        self.assertTrue(store._restart_evaluation(item,record,'new successful progress'))
                        self.assertEqual(item['watchdog']['restart_counts']['run-failed'],1)
                        self.assertEqual(item['watchdog']['restart_success_markers']['run-failed'],1)
                        for _ in range(WATCHDOG_MAX_RESTARTS-1):
                            self.assertTrue(store._restart_evaluation(item,record,'same progress'))
                        self.assertFalse(store._restart_evaluation(item,record,'same progress'))
                        record['news_review_policy']='publication-cutoff-v1'
                        self.assertTrue(store._restart_evaluation(item,record,'user changed review policy'))
                        self.assertEqual(item['watchdog']['restart_counts']['run-failed'],1)
                        for _ in range(WATCHDOG_MAX_RESTARTS-1):
                            self.assertTrue(store._restart_evaluation(item,record,'same revision'))
                        self.assertFalse(store._restart_evaluation(item,record,'same revision'))


if __name__ == '__main__':
    unittest.main()
