"""Build and atomically publish a local, versioned SQLite BGE-M3 database."""
from contextlib import closing
import fcntl
import json
import os
import sqlite3
import tempfile
from pathlib import Path

from front_end.news_archive import NewsArchive
from front_end.paths import LOCAL_NEWS_ROOT
from env.runtime.evaluation import _compact_news_snapshot
from .index import ROOT, VERSION, MODEL, DIM, rows, encode_bulk
from .support import _write_json, _now, digest


def build(directory, articles, previous=None, encode=encode_bulk, *, pending=()):
    # The frozen search snapshot is the sole allowlist. Untranslated originals
    # are indexed for coverage but never enter the model's candidate set.
    if {a["id"] for a in pending}.intersection(a["id"] for a in articles):
        raise ValueError("pending_article_is_searchable")
    with closing(sqlite3.connect(directory / "index.sqlite3")) as db:
        db.executescript("""
            CREATE TABLE chunks(chunk_id TEXT PRIMARY KEY, article_id TEXT, body_hash TEXT,
                ordinal INTEGER, start_char INTEGER, end_char INTEGER, published_at TEXT,
                published_utc TEXT, collected_at TEXT, paragraph TEXT, text_hash TEXT NOT NULL);
            CREATE INDEX by_article ON chunks(article_id);
            CREATE INDEX by_time ON chunks(published_utc);
            CREATE TABLE pending_translation(article_id TEXT PRIMARY KEY);
            CREATE TABLE vectors(text_hash TEXT PRIMARY KEY, embedding BLOB NOT NULL);
            CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);
        """)
        db.executemany("INSERT INTO chunks VALUES(?,?,?,?,?,?,?,?,?,?,?)", rows(articles))
        db.executemany("INSERT INTO pending_translation VALUES(?)", ((r["id"],) for r in pending))
        db.executemany("INSERT INTO chunks VALUES(?,?,?,?,?,?,?,?,?,?,?)", rows(pending))
        db.execute("CREATE INDEX by_text ON chunks(text_hash)")
        if previous:
            db.execute("ATTACH DATABASE ? AS prior", (str(previous),))
            if dict(db.execute("SELECT * FROM prior.meta")).get("model") == MODEL:
                db.execute("""INSERT INTO vectors SELECT * FROM prior.vectors AS p
                              WHERE EXISTS (SELECT 1 FROM chunks WHERE text_hash=p.text_hash)""")
        missing = db.execute("""SELECT text_hash, paragraph FROM chunks LEFT JOIN vectors USING(text_hash)
                                WHERE embedding IS NULL GROUP BY text_hash ORDER BY text_hash""").fetchall()
        print("new vectors", len(missing), flush=True)
        if missing:
            texts = [text for _, text in missing]
            for i, vector in enumerate(encode(texts, directory)):
                if len(vector) != DIM * 4:
                    raise ValueError("invalid_vector_width")
                db.execute("INSERT INTO vectors VALUES (?,?)", (missing[i][0], vector))
        count, distinct, unknown = db.execute(
            "SELECT count(*),count(DISTINCT article_id),count(*)-count(published_utc) FROM chunks").fetchone()
        if not count or db.execute("SELECT count(*) FROM chunks JOIN vectors USING(text_hash)").fetchone()[0] != count:
            raise RuntimeError("incomplete_vector_coverage")
        manifest = dict(model=MODEL, version=VERSION, dimension=DIM, snapshot_sha256=digest(articles),
                        articles=len(articles), indexed_articles=distinct, chunks=count, unknown_time=unknown,
                        pending_translation=len(pending),
                        pending_chunks=db.execute("SELECT count(*) FROM chunks JOIN pending_translation USING(article_id)").fetchone()[0],
                        vectors=db.execute("SELECT count(*) FROM vectors").fetchone()[0], created_at=_now())
        db.executemany("INSERT INTO meta VALUES(?,?)", manifest.items())
        db.commit()
        if db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise RuntimeError("index_integrity_error")
    _write_json(directory / "manifest.json", manifest)
    return manifest


def main():
    os.umask(0o077)
    ROOT.mkdir(parents=True, exist_ok=True)
    with (ROOT / "build.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        archive = NewsArchive(LOCAL_NEWS_ROOT / "news.sqlite3")
        articles = _compact_news_snapshot(archive.all())
        admitted = {row["id"] for row in articles}
        pending = [{key: row.get(key) for key in ("id", "published_at", "collected_at", "body")}
                   for row in archive.snapshot()[0] if row["id"] not in admitted and not row.get("is_demo")]
        snapshot = digest(articles)
        dest = ROOT / snapshot
        current = ROOT / "current.json"
        previous = None
        if current.exists():
            previous = ROOT / json.loads(current.read_text())["snapshot_sha256"] / "index.sqlite3"
        if not dest.exists():
            tmp = Path(tempfile.mkdtemp(prefix=".building-", dir=ROOT))
            _write_json(tmp / "news.json", articles)
            if pending:
                _write_json(tmp / "pending.json", pending)
            manifest = build(tmp, articles, previous, pending=pending)
            tmp.rename(dest)
        else:
            manifest = json.loads((dest / "manifest.json").read_text())
        _write_json(current, manifest)
        print(json.dumps(manifest), flush=True)


if __name__ == "__main__":
    main()
