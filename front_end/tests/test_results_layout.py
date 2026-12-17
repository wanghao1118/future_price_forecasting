import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from contextlib import ExitStack
from unittest.mock import patch

from env.runtime import results_layout as layout
from env.runtime.evaluation import EvaluationManager, read_json, write_json, _contained_file
from strategy.experiments import ExperimentStore


class ResultsLayoutTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name)
        self.results = self.project / 'results'
        self.runtime = self.project / 'ops' / 'runtime'
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        for module in ['env.runtime.results_layout', 'strategy.experiments']:
            self.stack.enter_context(patch(module + '.RESULTS_ROOT', self.results))
            self.stack.enter_context(patch(module + '.OPS_RUNTIME_ROOT', self.runtime))
        self.stack.enter_context(patch.object(layout, 'PROJECT_ROOT', self.project))
        self.manager = EvaluationManager(self.runtime / 'evaluations', None, None)

    def experiment(self, identifier='exp-abc', name='实验 A', submitter='张三'):
        item = dict(id=identifier, name=name, submitter=submitter, status='completed',
                    models=['test-model'], mcp=['local-search'], prompt='比较检索策略。')
        folder = layout.reserve_experiment(self.results, item)
        item['results_folder'] = folder.name
        write_json(folder / 'config.json', item)
        return item, folder

    def make_run(self, identifier='run-a', experiment='exp-abc'):
        path = layout.new_run_directory(self.manager.root, identifier, experiment)
        write_json(path / 'run.json', dict(run_id=identifier, experiment_id=experiment,
                   model='test-model', status='paused', completed=2, total=10, succeeded=1, failed=1))
        return path

    def test_unicode_names_and_collisions_are_real_separate_directories(self):
        item, first = self.experiment()
        _, second = self.experiment('exp-other')
        self.assertEqual(first.name, '实验 A_张三')
        self.assertNotEqual(first, second)
        self.assertTrue(second.name.endswith('_张三'))
        self.assertFalse(first.is_symlink())
        self.assertFalse(second.is_symlink())
        self.assertLessEqual(len(layout.folder_name('金' * 500, '人' * 500).encode()), 230)
        self.assertNotIn('/', layout.folder_name('../a/b', '../../c'))

    def test_manager_lists_and_deletes_only_owned_runs(self):
        _, folder = self.experiment()
        self.experiment('exp-other', '实验 B')
        first = self.make_run()
        second = self.make_run('run-other', 'exp-other')
        self.assertEqual(self.manager._path('run-a'), first)
        self.assertEqual(len(self.manager.runs()), 2)
        self.assertEqual(self.manager.delete_experiment('exp-abc'), ['run-a'])
        self.assertFalse(first.exists())
        self.assertTrue(second.exists())
        self.assertTrue(folder.exists())
        with self.assertRaises(ValueError):
            self.manager._path('../run-other')

    def test_historical_absolute_pointers_resolve_without_rewriting_frozen_bytes(self):
        self.experiment()
        run = self.make_run()
        source = run / 'news-snapshot.json'
        source.write_text('[{"title":"frozen"}]')
        old = self.project / 'results/evaluations/runs/run-a/news-snapshot.json'
        context = run / 'search-context.json'
        context.write_text(json.dumps({'news_snapshot_path': str(old)}))
        before = hashlib.sha256(context.read_bytes()).hexdigest()
        self.assertEqual(read_json(old), [{'title': 'frozen'}])
        self.assertEqual(before, hashlib.sha256(context.read_bytes()).hexdigest())
        self.assertFalse(old.exists())
        self.assertEqual(layout.resolve_saved_path(self.project / 'newsdesk/data/evaluations/runs/run-a/news-snapshot.json'), source.resolve())
        arbitrary = self.project / 'elsewhere/evaluations/runs/run-a/news-snapshot.json'
        self.assertEqual(layout.resolve_saved_path(arbitrary), arbitrary)
        with self.assertRaises(ValueError):
            _contained_file(run / 'cases/case-a', old)

    def test_readme_uses_real_progress_and_marks_missing_runs(self):
        item, folder = self.experiment()
        item['evaluation_runs'] = {'bmk': [{'run_id': 'missing-run'}]}
        self.make_run()
        layout.refresh_experiment_readme(folder, item)
        doc = (folder / 'README.md').read_text()
        self.assertIn('2 / 10', doc)
        self.assertIn('missing-run', doc)
        self.assertIn('paused', doc)
        self.assertIn('比较检索策略', doc)
        self.assertNotIn('准确率：100', doc)

    def test_store_creates_future_experiments_with_named_folders_and_docs(self):
        store = ExperimentStore(self.results, None, self.project / 'news.db', self.manager)
        with patch.object(store, 'notify_live_published'), patch.object(store, '_start_task'):
            row = store.create(dict(name='新实验', submitter='李四', mcp=['local-search'],
                                   models=['deepseek-v4-pro'], environment='env-v3', bmk=['backtesting-v1'],
                                   strategy_doc={'filename': 'test.md', 'content': '# 策略\n测试策略。'}))
        folder = self.results / '新实验_李四'
        self.assertEqual(store._folder(row['id']), folder)
        self.assertTrue((folder / 'README.md').is_file())
        self.assertTrue((folder / 'strategy.md').is_file())
        self.assertTrue((self.runtime / 'experiments.json').is_file())
        self.assertFalse((self.results / 'experiments').exists())
        self.make_run('new-run', row['id'])
        store.delete(row['id'])
        self.assertFalse(folder.exists())

    def test_standalone_runs_get_an_explicit_unknown_submitter(self):
        folder = layout.new_run_directory(self.manager.root, 'run-standalone', name='模型测试')
        self.assertTrue(folder.parent.parent.name.endswith('_未知提交人'))
        write_json(folder / 'run.json', dict(run_id='run-standalone', status='queued'))
        self.assertTrue((folder.parent.parent / 'README.md').exists())

    def test_run_path_cannot_escape_through_a_symlink(self):
        self.experiment()
        run = self.make_run()
        other = self.project / 'outside'
        other.mkdir()
        (other / 'run.json').write_text('{}')
        alias = run.parent / 'outside-run'
        alias.symlink_to(other, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.manager._path('outside-run')
        with self.assertRaises(ValueError):
            layout.new_run_directory(self.manager.root, '../outside')


if __name__ == '__main__':
    unittest.main()
