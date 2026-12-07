"""Back up and atomically normalize the active news database to UTC+8."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3

from front_end.timezones import UTC8, normalize_news_record, parse_timestamp, utc8_timestamp


def instants(value, path=()):
    if isinstance(value, dict):
        for key, item in sorted(value.items()):
            yield from instants(item, path + (key,))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from instants(item, path + (str(index),))
    elif parse_timestamp(value):
        yield path, parse_timestamp(value).astimezone(timezone.utc).isoformat()


def migrate(database, output):
    database, output = Path(database).resolve(), Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    backup = output / 'news-before.sqlite3'
    report = {'database': str(database), 'backup': str(backup), 'timezone': 'UTC+8',
              'started_at': datetime.now(UTC8).isoformat(), 'rows': 0, 'changed_rows': 0,
              'verified_timestamp_fields': 0}
    before_hash, after_hash = hashlib.sha256(), hashlib.sha256()
    connection = sqlite3.connect(str(database), timeout=60)
    try:
        connection.execute('BEGIN IMMEDIATE')
        # A second read connection observes the exact pre-migration snapshot
        # while the reserved writer lock prevents concurrent changes.
        with sqlite3.connect(database.as_uri() + '?mode=ro', uri=True) as reader, sqlite3.connect(str(backup)) as saved:
            reader.backup(saved)
        for identifier, payload, updated in connection.execute('SELECT id,payload,updated_at FROM news ORDER BY id').fetchall():
            original = json.loads(payload)
            normalized = normalize_news_record(original)
            for path, instant in instants(original):
                candidate = normalized
                for part in path:
                    candidate = candidate[int(part)] if isinstance(candidate, list) else candidate[part]
                assert parse_timestamp(candidate).astimezone(timezone.utc).isoformat() == instant, (identifier, path)
                token = json.dumps([identifier, path, instant], ensure_ascii=False).encode()
                before_hash.update(token)
                after_hash.update(json.dumps([identifier, path, parse_timestamp(candidate).astimezone(timezone.utc).isoformat()], ensure_ascii=False).encode())
                report['verified_timestamp_fields'] += 1
            new_updated = utc8_timestamp(updated)
            if parse_timestamp(updated):
                assert parse_timestamp(updated) == parse_timestamp(new_updated)
            report['rows'] += 1
            if normalized != original or new_updated != updated:
                connection.execute('UPDATE news SET payload=?,updated_at=? WHERE id=?',
                                   (json.dumps(normalized, ensure_ascii=False), new_updated, identifier))
                report['changed_rows'] += 1
        for key, value in connection.execute('SELECT key,value FROM metadata').fetchall():
            normalized = utc8_timestamp(value)
            if normalized != value:
                connection.execute('UPDATE metadata SET value=? WHERE key=?', (normalized, key))
        connection.execute("INSERT OR REPLACE INTO metadata VALUES('timestamp_storage_timezone','UTC+8')")
        assert before_hash.digest() == after_hash.digest()
        report['instant_sha256_before'] = before_hash.hexdigest()
        report['instant_sha256_after'] = after_hash.hexdigest()
        connection.commit()
        report['integrity_check'] = connection.execute('PRAGMA quick_check').fetchone()[0]
    except BaseException:
        connection.rollback()
        raise
    finally:
        connection.close()
    report['finished_at'] = datetime.now(UTC8).isoformat()
    (output / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--database', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(migrate(args.database, args.output), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
