import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from bmk.benchmark import BenchmarkStore
from env.runtime.evaluation import EvaluationManager, read_json, strategy_id_for_model
from mcp.local_search.service import LocalNewsSearch
from front_end.merge_news_archives import merge
from front_end.news_archive import NewsArchive
from front_end.server import NewsStore
from front_end.tests.test_range_backtesting import RangeMarket
from bmk.range_backtesting import build
from front_end.tests.test_retrieval_cutoff_gate import question, article
from front_end.tests.publication_fixture import verified_metadata
from mcp.time_gate_agent.local import LocalTimeGate


class UnifiedArchiveTest(unittest.TestCase):
    def fixture(self, store, title, asset, external):
        row = store.save(dict(title=title, body=title, category='macro', assets=[asset],
                              published_at='2026-08-01T10:00:00Z'))
        row['ingestion'] = dict(verified_metadata(), source_id='fixture', external_id=external,
                                timezone_status='verified_offset', source_published_at=row['published_at'],
                                source_timezone='UTC+8')
        with store.connect() as connection:
            connection.execute('UPDATE news SET payload=? WHERE id=?', (json.dumps(row), row['id']))
        return row

    def test_merge_preserves_aliases_content_time_and_uses_primary_afterwards(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            primary = NewsStore(root / 'news.sqlite3', seed_demo=False)
            gold = NewsStore(root / 'gold.sqlite3', seed_demo=False)
            shared = self.fixture(primary, '央行政策', 'WTI', 'shared')
            gold_shared = self.fixture(gold, '央行政策', 'AU', 'shared')
            gold_only = self.fixture(gold, '黄金需求', 'AU', 'gold')
            gold_bytes = gold.path.read_bytes()
            result = merge(primary.path, gold.path, root / 'backup')
            self.assertEqual((result['primary_before'], result['unified_records'], result['au_records']), (1, 2, 2))
            self.assertTrue((root / 'backup/primary-before.sqlite3').exists())
            self.assertEqual(gold.path.read_bytes(), gold_bytes)
            alias = primary.get(gold_shared['id'])
            self.assertEqual(alias['id'], shared['id'])
            self.assertEqual(set(alias['assets']), {'WTI', 'AU'})
            self.assertEqual(alias['_gold']['body'], gold_shared['body'])
            self.assertEqual(primary.get(gold_only['id'])['body'], gold_only['body'])
            self.assertEqual(primary.get(gold_only['id'])['published_at'], '2026-08-01T18:00:00+08:00')
            archive = NewsArchive(primary.path, gold.path)
            self.assertTrue(archive.unified)
            self.assertEqual(len(archive.all()), 2)
            self.assertEqual(archive.snapshot()[1][gold_shared['id']]['id'], shared['id'])
            updated = primary.save({'summary': '可统一编辑'}, gold_only['id'])
            self.assertTrue(updated['unified_archive'])
            self.assertEqual(updated['assets'], ['AU'])
            primary.delete(gold_only['id'])
            self.assertEqual(len(archive.all()), 1, 'Legacy database must not resurrect a deleted unified record')
            self.assertEqual(merge(primary.path, gold.path, root / 'repeat')['status'], 'already_merged')

    def test_shared_search_is_cross_asset_optional_filter_and_keeps_time_gate(self):
        case = question()
        rows = [dict(article('gold'), assets=['AU'], title='黄金 利率', body='黄金需求变化'),
                dict(article('oil'), assets=['WTI'], title='利率', body='利率影响需求'),
                dict(article('future', '2030-01-01T00:00:00Z'), assets=['AU'], title='黄金', body='未来数据')]
        with tempfile.TemporaryDirectory() as tmp:
            legacy = LocalNewsSearch(case, rows, Path(tmp) / 'legacy').search('黄金 利率')
            self.assertEqual({r['id'] for r in legacy['articles']}, {'oil'})
            case['news_scope'] = 'shared_archive'
            shared = LocalNewsSearch(case, rows, Path(tmp) / 'shared').search('黄金 利率')
            self.assertEqual({r['id'] for r in shared['articles']}, {'oil', 'gold'})
            case['news_asset_filter'] = 'AU'
            filtered = LocalNewsSearch(case, rows, Path(tmp) / 'filtered').search('黄金 利率')
            self.assertEqual({r['id'] for r in filtered['articles']}, {'gold'})

    def test_new_au_evaluation_freezes_the_same_shared_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            primary = NewsStore(root / 'news.sqlite3', seed_demo=False)
            gold = NewsStore(root / 'gold.sqlite3', seed_demo=False)
            self.fixture(primary, '能源供应', 'SC', 'sc')
            self.fixture(gold, '黄金需求', 'AU', 'au')
            merge(primary.path, gold.path, root / 'backup')
            store = BenchmarkStore(root / 'benchmark', continuous_market=RangeMarket())
            manifest = build(store, 'backtestingv5')
            manager = EvaluationManager(root / 'evaluations', store, NewsArchive(primary.path, gold.path))
            with patch.object(manager, '_launch') as launch:
                result = manager.start(strategy_id=strategy_id_for_model('deepseek-v4-pro'), environment_id='env01',
                                       dataset_id=manifest['dataset_id'], workers=1)
                launch.assert_called_once()
            path = manager.root / 'runs' / result['run_id']
            snapshot = read_json(path / 'news-snapshot.json')
            self.assertEqual({tag for row in snapshot for tag in row['assets']}, {'SC', 'AU'})
            self.assertTrue(all(q['news_scope'] == 'shared_archive' for q in read_json(path / 'dataset.json')['questions']))

    def test_mcp_accepts_arbitrary_task_and_gold_tag_with_shared_store(self):
        from front_end.trading_return import run_mcp_test
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = NewsStore(root / 'news.sqlite3', seed_demo=False)
            self.fixture(store, '黄金需求与利率政策', 'AU', 'gold')
            with patch('front_end.trading_return.ROOT', root), \
                    patch('front_end.trading_return._apply_aihub_time_gate', side_effect=lambda q,c,rows,**kwargs: (rows, {'status':'fixture-only'})):
                result = run_mcp_test('local-search', '研究利率政策的影响', '2026-08-03T12:30:00Z',
                                      '黄金 利率', store=NewsArchive(store.path))
                self.assertTrue(result['results'])
                self.assertEqual(result['results'][0]['title'], '黄金需求与利率政策')
                result = run_mcp_test('local-search', '研究黄金需求', '2026-08-03T12:30:00Z',
                                      '黄金', family='AU', store=NewsArchive(store.path))
                self.assertTrue(result['results'])

    def test_v3_model_handoff_keeps_shared_scope_and_recalls_other_asset(self):
        from front_end.tests.test_evaluation import FakeBenchmark, FakeNews, article
        captured = {}
        class SearchProbe:
            def predict(self, material, work, search_context=None):
                captured['case'] = search_context['case']
                rows = read_json(Path(search_context['news_snapshot_path']))
                captured['articles'] = LocalNewsSearch(search_context['case'], rows, work / 'probe').search('黄金')['articles']
                raise RuntimeError('handoff probe completed')
        news = FakeNews()
        news.all = lambda: [article('gold-for-sc', assets=['AU'], title='黄金利率', body='黄金需求变化')]
        with tempfile.TemporaryDirectory() as tmp:
            manager = EvaluationManager(tmp, FakeBenchmark(), news)
            with patch.object(manager, '_launch'):
                started = manager.start(workers=1, family='SC', evaluator_id='env-v3')
            path = manager.root / 'runs' / started['run_id']
            dataset = read_json(path / 'dataset.json')
            case = dataset['questions'][0]
            with patch.object(manager, '_check_memory_leakage'):
                result = manager._case(path, case, dataset['labels'][case['case_id']],
                                       LocalTimeGate(news.all()), SearchProbe())
            self.assertEqual(result.get('error'), 'handoff probe completed')
            self.assertEqual(captured['case']['news_scope'], 'shared_archive')
            self.assertEqual(captured['case']['news_asset_filter'], '')
            self.assertIn('cutoff_time', read_json(path / 'cases' / case['case_id'] / result['attempt'] / 'input.json')['question'])
            self.assertEqual([row['id'] for row in captured['articles']], ['gold-for-sc'])
