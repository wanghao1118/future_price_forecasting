from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from front_end.migrate_utc8 import migrate
from front_end.server import NewsStore
from front_end.timezones import canonical_digest, download_document, utc8_record, utc8_timestamp, utc8_text


class UTC8Tests(unittest.TestCase):
    def test_conversion_preserves_offsets_precision_and_unknown_time(self):
        self.assertEqual(utc8_timestamp('2026-12-31T20:30:00.123456789Z'), '2027-01-01T04:30:00.123456789+08:00')
        self.assertEqual(utc8_timestamp('2026-11-03T10:00:00-05:00'), '2026-11-03T23:00:00+08:00')
        for raw in ['2026-11-03', '2026-11-03T10:00:00', '2026-11-03T10:00:00-00:00']:
            self.assertEqual(utc8_timestamp(raw), raw)
        raw = '已知 UTC+0 2026-11-02 13:00 → 2026-11-02 18:30（夜盘）；2026-11-03 01:00 → 2026-11-03 07:00（日盘）'
        expected = '已知 2026-11-02 21:00 → 2026-11-03 02:30（夜盘）；2026-11-03 09:00 → 2026-11-03 15:00（日盘） UTC+8'
        self.assertEqual(utc8_text(raw), expected)
        self.assertEqual(utc8_text(expected), expected)

    def test_download_transforms_a_copy_and_defines_its_integrity_scope(self):
        original = {'created_at': '2026-12-31T20:00:00Z', 'content_sha256': 'source-hash',
                    'nested': [{'time': '2026-11-03T00:00:00-05:00'}], 'date': '2026-11-03'}
        before = deepcopy(original)
        exported = download_document(original)
        self.assertEqual(original, before)
        self.assertEqual(exported['created_at'], '2027-01-01T04:00:00+08:00')
        self.assertEqual(exported['content_sha256'], 'source-hash')
        self.assertEqual(exported['date'], '2026-11-03')
        self.assertEqual(exported['_export']['source_document_sha256'], canonical_digest(original))
        self.assertEqual(exported['_export']['payload_sha256'], canonical_digest({k: v for k, v in exported.items() if k != '_export'}))

    def test_migration_backups_and_checks_every_original_instant(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database = root / 'news.sqlite3'
            record = {'id': 'fixture', 'published_at': '2026-12-31T20:00:00Z', 'occurred_at': '2026-12-31',
                      'updated_at': '2027-01-01T00:30:00-05:00', 'ingestion': {'timezone_status': 'verified_site_timezone',
                      'source_published_at': '2027-01-01 04:00:00', 'source_timezone': 'Asia/Shanghai'}}
            with sqlite3.connect(database) as connection:
                connection.executescript('CREATE TABLE news(id TEXT PRIMARY KEY,payload TEXT,updated_at TEXT); CREATE TABLE metadata(key TEXT PRIMARY KEY,value TEXT);')
                connection.execute('INSERT INTO news VALUES(?,?,?)', ('fixture', json.dumps(record), record['updated_at']))
                connection.execute('INSERT INTO metadata VALUES(?,?)', ('initialized', '2026-01-01T00:00:00Z'))
            report = migrate(database, root / 'migration')
            self.assertEqual(report['rows'], 1)
            self.assertEqual(report['changed_rows'], 1)
            self.assertEqual(report['instant_sha256_before'], report['instant_sha256_after'])
            self.assertEqual(report['integrity_check'], 'ok')
            with sqlite3.connect(database) as connection:
                payload, updated = connection.execute('SELECT payload,updated_at FROM news').fetchone()
            converted = json.loads(payload)
            self.assertEqual(converted['published_at'], '2027-01-01T04:00:00+08:00')
            self.assertEqual(converted['ingestion']['source_published_at'], '2027-01-01T04:00:00+08:00')
            self.assertEqual(datetime.fromisoformat(updated), datetime.fromisoformat(record['updated_at']))
            self.assertEqual(converted['occurred_at'], '2026-12-31')
            with sqlite3.connect(report['backup']) as connection:
                self.assertEqual(json.loads(connection.execute('SELECT payload FROM news').fetchone()[0]), record)
            self.assertEqual(migrate(database, root / 'repeat')['changed_rows'], 0)

    def test_new_store_writes_are_already_utc8(self):
        with tempfile.TemporaryDirectory() as directory:
            store = NewsStore(Path(directory) / 'news.sqlite3', seed_demo=False)
            item = store.save({'published_at': '2026-12-31T20:00:00Z', 'title': '跨年时间测试', 'category': 'supply'})
            self.assertEqual(item['published_at'], '2027-01-01T04:00:00+08:00')
            with store.connect() as connection:
                saved, updated = connection.execute('SELECT payload,updated_at FROM news').fetchone()
            self.assertEqual(json.loads(saved), item)
            self.assertTrue(updated.endswith('+08:00'))


if __name__ == '__main__':
    unittest.main()
