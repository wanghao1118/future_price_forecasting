"""Automatic translation, durable retries and English-only search release."""

import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from front_end.news_translation_worker import install_queue, process_pending, QUEUE
from front_end.translate_news import MODEL, VERSION, digest, english_search_view, source_fields
from front_end.server import NewsStore
from front_end.news_archive import NewsArchive
from mcp.local_search.service import LocalNewsSearch
from env.runtime.evaluation import _compact_news_snapshot
from mcp.combined_search_v1.service import _article
from front_end.tests.test_retrieval_cutoff_gate import question
from front_end.tests.publication_fixture import verified_metadata


class AutoTranslationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.database = self.root / "news.sqlite3"
        self.store = NewsStore(self.database, seed_demo=False)
        install_queue(self.database)
        self.item = self.store.save({"title": "原油库存", "body": "库存下降", "category": "inventory",
                                     "assets": ["WTI"], "published_at": "2026-10-29T08:00:00Z",
                                     "source_url": "https://example.invalid/news", "source_name": "Fixture",
                                     "collected_at": "2026-10-29T08:01:00Z",
                                     "ingestion": dict(verified_metadata(), published_date="2026-10-29", timezone_status="verified_offset",
                                                       source_published_at="2026-10-29T08:00:00Z", source_timezone="UTC",
                                                       publication_precision="second")})
        self.calls = []

    def translate(self, batch, strict_numbers=False):
        self.calls.append(dict(batch))
        values = {"原油库存": "Crude oil inventories", "库存下降": "Inventories fell", "库存上升": "Inventories rose"}
        return {sha: values[text] for sha, text in batch.items()}, {"model": "deepseek/" + MODEL, "usage": {}}

    def run_batch(self, **kwargs):
        return process_pending(self.database, self.root / "state", translator=self.translate, **kwargs)

    def queue(self):
        with self.store.connect() as db:
            return db.execute("SELECT news_id,generation,attempts,next_attempt_at,last_error FROM " + QUEUE).fetchall()

    def test_new_news_is_atomic_pending_then_english_in_archive_frozen_snapshot_and_both_searches(self):
        original = self.store.get(self.item['id'])
        self.assertTrue(original['english_translation_required'])
        self.assertEqual(NewsArchive(self.database).all(), [])
        self.assertEqual(_compact_news_snapshot([original]), [])
        self.assertEqual(LocalNewsSearch(question(), [original], self.root / 'pending').search('inventories')['returned_count'], 0)
        with self.assertRaisesRegex(ValueError, 'translation_pending'):
            _article(original, 'local')
        report = self.run_batch()
        self.assertEqual(report['completed'], 1)
        saved = self.store.get(self.item['id'])
        self.assertEqual(source_fields(saved), source_fields(original))
        self.assertEqual(saved['updated_at'], original['updated_at'])
        self.assertEqual(saved['translations']['en']['model'], MODEL)
        self.assertEqual(saved['translations']['en']['version'], VERSION)
        archive = NewsArchive(self.database)
        row = archive.all()[0]
        self.assertEqual(row['body'], 'Inventories fell')
        frozen = _compact_news_snapshot(archive.all())
        self.assertEqual(frozen[0]['content_translation']['model'], MODEL)
        result = LocalNewsSearch(question(), frozen, self.root / 'ready').search('inventories')
        self.assertEqual(result['articles'][0]['body'], 'Inventories fell')
        joint = _article(saved, 'local')
        self.assertEqual(joint['body'], 'Inventories fell')
        self.assertEqual(joint['content_translation']['model'], MODEL)
        from mcp.combined_search_v1.service import JointNewsSearch
        from front_end.tests.test_joint_news_search import review
        with patch('mcp.combined_search_v1.service.NeoDataClient') as remote, \
             patch('front_end.trading_return._call_aihub_json', side_effect=review):
            remote.return_value.search.return_value = []
            combined = JointNewsSearch(dict(question(), question='Forecast the next WTI closing price.'), [saved], self.root/'joint').search('inventories')
        self.assertEqual(combined['articles'][0]['body'], 'Inventories fell')
        self.assertEqual(combined['articles'][0]['content_translation']['model'], MODEL)
        self.assertEqual(self.queue(), [])

    def test_retry_survives_restart_and_cache_avoids_repeated_calls(self):
        with patch('front_end.news_translation_worker.translate'):
            failed = process_pending(self.database, self.root/'state', translator=lambda *a, **kw: (_ for _ in ()).throw(TimeoutError()), clock=lambda: 100)
        self.assertEqual(failed['deferred'], 1)
        self.assertEqual(self.queue()[0][2:4], (1, 115.0))
        self.assertEqual(self.run_batch(clock=lambda: 110)['examined'], 0)
        install_queue(self.database)
        self.assertEqual(self.queue()[0][2], 1)
        self.assertEqual(self.run_batch(clock=lambda: 116)['completed'], 1)
        calls = len(self.calls)
        self.store.save({'body': '库存下降'}, self.item['id'])
        self.assertEqual(self.run_batch()['examined'], 0)
        self.assertEqual(len(self.calls), calls)

    def test_source_edit_requeues_and_metadata_edit_preserves_translation(self):
        self.run_batch()
        self.store.save({'verification': '已确认'}, self.item['id'])
        self.assertEqual(self.queue(), [])
        self.assertEqual(NewsArchive(self.database).all()[0]['body'], 'Inventories fell')
        self.store.save({'body': '库存上升'}, self.item['id'])
        self.assertEqual(NewsArchive(self.database).all(), [])
        self.assertEqual(self.run_batch()['completed'], 1)
        self.assertEqual(NewsArchive(self.database).all()[0]['body'], 'Inventories rose')
        self.assertEqual(list(self.calls[-1].values()), ['库存上升'])

    def test_concurrent_source_edit_is_not_overwritten_or_acknowledged(self):
        def concurrent(batch, **kwargs):
            self.store.save({'body': '库存上升'}, self.item['id'])
            return self.translate(batch, **kwargs)
        result = process_pending(self.database, self.root/'state', translator=concurrent)
        self.assertEqual(result['completed'], 0)
        self.assertEqual(self.store.get(self.item['id'])['body'], '库存上升')
        self.assertTrue(self.queue())
        self.assertEqual(self.run_batch()['completed'], 1)
        self.assertEqual(NewsArchive(self.database).all()[0]['body'], 'Inventories rose')

    def test_startup_discovers_existing_pending_news_and_english_sources_need_no_api(self):
        self.run_batch()
        english = self.store.save({'title': 'OPEC news', 'body': 'Production unchanged', 'category': 'supply',
                                   'published_at': '2026-10-29T08:00:00Z'})
        with patch('front_end.news_translation_worker.translate') as translator:
            process_pending(self.database, self.root/'state', translator=translator)
            translator.assert_not_called()
        self.assertEqual(self.queue(), [])
        self.assertEqual(english_search_view(self.store.get(english['id']))['content_language'], 'en')
        with self.store.connect() as db:
            db.execute('DROP TRIGGER news_english_insert')
            db.execute('DROP TRIGGER news_english_update')
        third = self.store.save({'title': '原油库存', 'body': '库存上升', 'category': 'inventory',
                                 'published_at': '2026-10-29T08:00:00Z'})
        self.assertEqual(install_queue(self.database), 1)
        self.assertEqual(self.queue()[0][0], third['id'])

    def test_non_chinese_foreign_scripts_wait_for_an_english_translation(self):
        foreign = self.store.save({'title': 'Новости', 'body': 'ニュース', 'category': 'macro',
                                   'published_at': '2026-10-29T08:00:00Z'})
        self.assertIsNone(english_search_view(self.store.get(foreign['id'])))
        def translator(batch, **kwargs):
            values = {'原油库存':'Crude oil inventories', '库存下降':'Inventories fell',
                      'Новости':'News', 'ニュース':'News'}
            return {sha:values[text] for sha,text in batch.items()}, {'model':'deepseek/'+MODEL}
        result = process_pending(self.database, self.root/'state', translator=translator)
        self.assertEqual(result['completed'], 2)
        self.assertEqual(english_search_view(self.store.get(foreign['id']))['body'], 'News')
