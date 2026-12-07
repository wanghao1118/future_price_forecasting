"""Consolidate legacy archives without rewriting frozen evaluation evidence."""

import argparse
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from front_end.news_archive import NewsArchive
from front_end.timezones import UTC8, normalize_news_record

MARKER = 'future_signal_unified_archive_v1'


def merge(database, legacy_database, backup_dir):
    database, legacy_database, backup_dir = map(Path, (database, legacy_database, backup_dir))
    if database.resolve() == legacy_database.resolve():
        raise ValueError('来源库与目标库不能相同')
    backup_dir.mkdir(parents=True, exist_ok=False)
    for source, name in [(database, 'primary-before.sqlite3'), (legacy_database, 'gold-before.sqlite3')]:
        with sqlite3.connect(source.resolve().as_uri() + '?mode=ro', uri=True) as src, \
                sqlite3.connect(backup_dir / name) as dst:
            src.backup(dst)
    with sqlite3.connect(database, timeout=30) as connection:
        connection.execute('BEGIN IMMEDIATE')
        marker = connection.execute('SELECT value FROM metadata WHERE key=?', (MARKER,)).fetchone()
        if marker:
            return dict(status='already_merged', **json.loads(marker[0]))
        before = connection.execute('SELECT count(*) FROM news').fetchone()[0]
        with sqlite3.connect(legacy_database.resolve().as_uri() + '?mode=ro', uri=True) as source:
            legacy_count = source.execute('SELECT count(*) FROM news').fetchone()[0]
        items, aliases = NewsArchive(database, legacy_database).snapshot()
        connection.execute('CREATE TABLE IF NOT EXISTS news_aliases (alias_id TEXT PRIMARY KEY, canonical_id TEXT NOT NULL)')
        for original in items:
            item = normalize_news_record(original)
            if original.get('archive_origin'):
                item['unified_archive'] = True
            connection.execute('INSERT INTO news(id,payload,updated_at) VALUES(?,?,?) '
                               'ON CONFLICT(id) DO UPDATE SET payload=excluded.payload, updated_at=excluded.updated_at',
                               (item['id'], json.dumps(item, ensure_ascii=False, sort_keys=True), item['updated_at']))
        for alias, item in aliases.items():
            if alias != item['id']:
                connection.execute('INSERT OR REPLACE INTO news_aliases(alias_id,canonical_id) VALUES(?,?)', (alias, item['id']))
        after = connection.execute('SELECT count(*) FROM news').fetchone()[0]
        if after != len(items):
            raise ValueError('合并后的记录数与去重快照不一致')
        report = dict(merged_at=datetime.now(UTC8).isoformat(), primary_before=before,
                      legacy_gold_records=legacy_count, unified_records=after,
                      added_records=after - before, au_records=sum('AU' in x.get('assets', []) for x in items),
                      preserved_aliases=sum(alias != item['id'] for alias, item in aliases.items()),
                      backup_dir=str(backup_dir.resolve()), source_database=str(legacy_database.resolve()))
        connection.execute('INSERT INTO metadata(key,value) VALUES(?,?)', (MARKER, json.dumps(report, ensure_ascii=False)))
        if connection.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
            raise ValueError('合并后的数据库校验失败')
    (backup_dir / 'merge-receipt.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    return dict(status='merged', **report)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='将历史新闻库合并到 Future Signal 统一库')
    parser.add_argument('--database', required=True, type=Path)
    parser.add_argument('--legacy-database', required=True, type=Path)
    parser.add_argument('--backup-dir', required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(merge(args.database, args.legacy_database, args.backup_dir), ensure_ascii=False, indent=2))
