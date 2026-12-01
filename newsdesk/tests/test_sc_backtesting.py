from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

from newsdesk.benchmark import BenchmarkStore, _read, _write
from newsdesk.sc_backtesting import build, load, questions
from newsdesk.tests.test_benchmark import FakeContinuous


class SCBacktestingTest(unittest.TestCase):
    def test_exact_frozen_subset_and_parent_pointers_stay_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            market = FakeContinuous()
            store = BenchmarkStore(directory, market)
            source = store.build(days=5)
            parent = store.load_dataset(source['dataset_id'])
            pointer = (Path(directory) / 'current-backtest.json').read_bytes()
            calls = len(market.calls)
            result = build(store, source['dataset_id'])
            subset = load(store)
            expected = [q for q in parent['questions'] if q['family'] == 'SC']
            self.assertEqual(subset['questions'], expected)
            self.assertEqual(subset['labels'], {q['case_id']: parent['labels'][q['case_id']] for q in expected})
            self.assertEqual(result['total_questions'], len(expected))
            self.assertEqual({f['id'] for f in result['families']}, {'SC'})
            self.assertEqual((Path(directory) / 'current-backtest.json').read_bytes(), pointer)
            self.assertEqual(len(market.calls), calls)
            self.assertEqual(questions(store, 'Brent'), [])
            self.assertTrue(all(q['actual'] for q in questions(store)))
            self.assertEqual(build(store, source['dataset_id'])['dataset_id'], result['dataset_id'])

    def test_experiment_dispatch_uses_the_selected_sc_dataset(self):
        from unittest.mock import Mock
        from newsdesk.experiments import ExperimentStore
        with tempfile.TemporaryDirectory() as directory:
            benchmark = BenchmarkStore(Path(directory) / 'benchmark', FakeContinuous())
            parent = benchmark.build(days=5)
            child = build(benchmark, parent['dataset_id'])
            manager = Mock()
            manager.start.return_value = dict(run_id='sc-test-run', status='queued', total=5, dataset_id=child['dataset_id'])
            experiments = ExperimentStore(directory, benchmark, Path(directory) / 'news.sqlite3', manager)
            experiments._data = {'items': [dict(id='sc-test', status='ready', models=['deepseek-v4-pro'],
                environment='env-v3', bmk=['backtesting-v2'], evaluation_runs={'backtesting-v2': []})]}
            experiments._start_backtest('sc-test')
            self.assertEqual(manager.start.call_args.kwargs['dataset_id'], child['dataset_id'])
            self.assertEqual(manager.start.call_args.kwargs['evaluator_id'], 'env-v3')
            saved = experiments._find('sc-test')['evaluation_runs']['backtesting-v2']
            self.assertEqual(saved[0]['bmk_id'], 'backtesting-v2')
