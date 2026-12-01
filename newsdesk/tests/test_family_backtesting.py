from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from newsdesk.benchmark import BenchmarkStore, _read, _write
from newsdesk.family_backtesting import build, load, questions
from newsdesk.tests.test_benchmark import FakeContinuous


class FamilyBacktestingTest(unittest.TestCase):
    def test_subsets_keep_exact_questions_labels_and_original_publication(self):
        with tempfile.TemporaryDirectory() as directory:
            market = FakeContinuous()
            store = BenchmarkStore(Path(directory) / 'benchmark', continuous_market=market)
            parent = store.build(days=5)
            original = store.load_dataset(parent['dataset_id'])
            pointer = store._pointer('backtest').read_bytes()
            calls = len(market.calls)
            for bmk_id, family in [('backtesting-v1', 'WTI'), ('backtestingv3', 'Brent')]:
                result = build(store, bmk_id)
                subset = load(store, bmk_id)
                expected = [q for q in original['questions'] if q['family'] == family]
                self.assertEqual(subset['questions'], expected)
                self.assertEqual(subset['labels'], {q['case_id']: original['labels'][q['case_id']] for q in expected})
                self.assertEqual({f['id'] for f in result['families']}, {family})
                self.assertEqual(questions(store, bmk_id, 'SC'), [])
                self.assertTrue(all(q['actual'] for q in questions(store, bmk_id)))
                self.assertEqual(build(store, bmk_id)['dataset_id'], result['dataset_id'])
            self.assertEqual(store._pointer('backtest').read_bytes(), pointer)
            self.assertEqual(len(market.calls), calls)

    def test_dispatch_binds_new_wti_and_brent_subsets(self):
        from newsdesk.experiments import ExperimentStore
        with tempfile.TemporaryDirectory() as directory:
            store = BenchmarkStore(Path(directory) / 'benchmark', continuous_market=FakeContinuous())
            store.build(days=5)
            manager = Mock()
            manager.start.side_effect = lambda **kw: dict(run_id=kw['dataset_id'], status='queued', dataset_id=kw['dataset_id'])
            experiments = ExperimentStore(directory, store, Path(directory) / 'news.sqlite3', manager)
            experiments._data = {'items': [dict(id='test', status='ready', models=['deepseek-v4-pro'],
                environment='env-v2', bmk=['backtesting-v1', 'backtestingv3'], evaluation_runs={})]}
            experiments._start_backtest('test')
            ids = {call.kwargs['dataset_id'] for call in manager.start.call_args_list}
            self.assertEqual(ids, {load(store, key)['manifest']['dataset_id']
                                   for key in ['backtesting-v1', 'backtestingv3']})

    def test_catalog_migration_renumbers_once_and_preserves_evidence_and_sc_v2(self):
        from newsdesk.bmk_catalog_migration import ensure_catalog
        from newsdesk.range_backtesting import build as build_range, load as load_range
        from newsdesk.sc_backtesting import build as build_sc
        from newsdesk.tests.test_range_backtesting import RangeMarket
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            store = BenchmarkStore(root / 'benchmark', FakeContinuous(), RangeMarket())
            store.build(days=5)
            build_sc(store)
            old_specs = {
                'backtestingv3': dict(name='backtestingv3', family='SC', start='2026-10-24', end='2026-11-24'),
                'backtestingv4': dict(name='backtestingv4', family='AU', start='2026-08-01', end='2026-09-30'),
            }
            with patch.dict('newsdesk.range_backtesting.SPECS', old_specs, clear=True):
                old = {key: build_range(store, key) for key in old_specs}
            saved = {p: p.read_bytes() for p in [store._pointer('backtest'), store.root / 'current-backtesting-v2-sc.json']}
            for key, manifest in old.items():
                path = store.root / 'datasets' / manifest['dataset_id']
                for p in path.glob('*.json'):
                    saved[p] = p.read_bytes()
                _write(path / 'trading-v3-host-data.json', dict(dataset_sha256=manifest['sha256'], cases={}))
                runpath = root / 'evaluations' / 'runs' / key
                _write(runpath / 'run.json', dict(bmk_id=key, dataset_id=manifest['dataset_id'], status='completed'))
                _write(runpath / 'cases' / 'case' / 'result.json', dict(status='success', profit=123))
                p = runpath / 'cases' / 'case' / 'result.json'
                saved[p] = p.read_bytes()
            item = dict(id='test', name='Env v3 backtestingv3 + backtestingv4',
                        prompt='Original user prompt: backtestingv3', bmk=list(old),
                        evaluation_runs={key: [dict(run_id=key, bmk_id=key)] for key in old})
            _write(root / 'experiments' / 'experiments.json', dict(items=[item]))
            _write(root / 'experiments' / 'test' / 'config.json', item)
            receipt = ensure_catalog(store)
            for before, after in [('backtestingv3', 'backtestingv4'), ('backtestingv4', 'backtestingv5')]:
                data = load_range(store, after)
                original = store.load_dataset(old[before]['dataset_id'])
                self.assertEqual(data['questions'], original['questions'])
                self.assertEqual(data['labels'], original['labels'])
                host = _read(store.root / 'datasets' / data['manifest']['dataset_id'] / 'trading-v3-host-data.json')
                self.assertEqual(host['dataset_sha256'], data['manifest']['sha256'])
                self.assertEqual(_read(root / 'evaluations' / 'runs' / before / 'run.json')['bmk_id'], after)
            migrated = _read(root / 'experiments' / 'experiments.json')['items'][0]
            self.assertEqual(migrated['bmk'], ['backtestingv4', 'backtestingv5'])
            self.assertEqual(migrated['evaluation_runs']['backtestingv4'][0]['run_id'], 'backtestingv3')
            self.assertEqual(migrated['evaluation_runs']['backtestingv5'][0]['bmk_id'], 'backtestingv5')
            self.assertEqual(migrated['name'], 'Env v3 Backtesting v4 + Backtesting v5')
            self.assertEqual(migrated['prompt'], item['prompt'])
            self.assertEqual(_read(root / 'experiments' / 'test' / 'config.json'), migrated)
            self.assertEqual(ensure_catalog(store), receipt)
            self.assertEqual(_read(root / 'experiments' / 'experiments.json')['items'][0], migrated)
            for path, content in saved.items():
                self.assertEqual(path.read_bytes(), content, str(path))
