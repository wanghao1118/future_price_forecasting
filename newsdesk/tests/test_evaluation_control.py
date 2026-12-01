import json
from pathlib import Path
import tempfile
import unittest

from newsdesk.evaluation_control import evaluations_paused, require_evaluations_enabled


class EvaluationControlTest(unittest.TestCase):
    def test_close_paused_preserves_results_and_completed_is_not_dispatched(self):
        from newsdesk.experiments import ExperimentStore
        from unittest.mock import Mock, patch
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            manager = Mock()
            manager._threads = {}
            store = ExperimentStore(data, None, data / 'news.sqlite3', manager)
            records = {'backtesting-v1': [{'run_id': 'old-run', 'status': 'paused', 'failed': 8, 'succeeded': 2}]}
            store._data = {'version': 1, 'items': [
                {'id': 'old', 'status': 'paused', 'evaluation_runs': records, 'live_enabled': False},
                {'id': 'new', 'status': 'paused', 'evaluation_runs': {}, 'live_enabled': False}]}
            result = store.complete_paused(['new'])
            self.assertEqual(result['completed_experiment_ids'], ['old'])
            self.assertEqual(store._find('old')['status'], 'completed')
            self.assertEqual(store._find('old')['evaluation_runs'], records)
            self.assertEqual(store._find('new')['status'], 'paused')
            self.assertTrue((data / result['audit_path'] / 'experiments-before.json').is_file())
            with patch.object(store, '_restart_evaluation') as restart, patch.object(store, '_start_backtest') as start:
                store._watch_experiments()
                restart.assert_not_called()
                start.assert_not_called()

    def test_pause_is_persistent_and_invalid_control_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertFalse(evaluations_paused(root))
            control = root / 'pause.json'
            control.write_text(json.dumps({'paused': True}))
            self.assertTrue(evaluations_paused(root))
            with self.assertRaisesRegex(ValueError, '暂停'):
                require_evaluations_enabled(root)
            control.write_text('invalid')
            self.assertTrue(evaluations_paused(root))
            control.write_text(json.dumps({'paused': False}))
            require_evaluations_enabled(root)

    def test_start_resume_and_automatic_dispatch_remain_paused(self):
        from newsdesk.evaluation import EvaluationManager
        from newsdesk.experiments import ExperimentStore
        from newsdesk.live_prediction_auto import AutomaticLivePredictions
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            root = data / 'evaluations'
            root.mkdir()
            (root / 'pause.json').write_text(json.dumps({'paused': True}))
            manager = EvaluationManager(root, None, None)
            with self.assertRaisesRegex(ValueError, '暂停'):
                manager.start()
            with self.assertRaisesRegex(ValueError, '暂停'):
                manager.resume('not-a-real-run')
            automatic = AutomaticLivePredictions(root, None, data / 'news.sqlite3')
            automatic.start()
            automatic.check()
            self.assertIsNone(automatic._thread)
            self.assertEqual(automatic.notify()['status'], 'paused')
            self.assertFalse(automatic.snapshot()['enabled'])
            experiments = ExperimentStore(data, None, data / 'news.sqlite3', manager)
            experiments.start()
            self.assertIsNone(experiments._thread)
            self.assertEqual(experiments.agent_status()['status'], 'paused')


if __name__ == '__main__':
    unittest.main()
