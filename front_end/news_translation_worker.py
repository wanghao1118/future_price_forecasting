"""Durable, incremental DeepSeek translations for newly collected news."""

from front_end.paths import LOCAL_NEWS_ROOT

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import fcntl
import json
import os
from pathlib import Path
import signal
import sqlite3
import threading
import time

from front_end.translate_news import (MODEL, VERSION, ROOT, FIELDS, NON_ENGLISH_TEXT, batches, connect_cache,
                                    digest, english_view, now, source_digest, source_fields, translate)

QUEUE = "news_english_queue"
DEFAULT_STATE = LOCAL_NEWS_ROOT / 'translations' / "deepseek-v4-pro-en"


def connect(database):
    return sqlite3.connect(str(database), timeout=30)


def install_queue(database):
    """Track source changes atomically, including writes from other ingestion CLIs."""
    changed = " OR ".join("json_extract(NEW.payload,'$.{0}') IS NOT json_extract(OLD.payload,'$.{0}')".format(key)
                          for key in FIELDS)
    enqueue = ("INSERT INTO " + QUEUE + "(news_id) VALUES (NEW.id) ON CONFLICT(news_id) DO UPDATE SET "
               "generation=generation+1,attempts=0,next_attempt_at=0,last_error=''; "
               "UPDATE news SET payload=json_set(payload,'$.english_translation_required',json('true')) WHERE id=NEW.id;")
    with connect(database) as db:
        db.execute("CREATE TABLE IF NOT EXISTS " + QUEUE + " (news_id TEXT PRIMARY KEY, generation INTEGER NOT NULL DEFAULT 1, "
                   "attempts INTEGER NOT NULL DEFAULT 0,next_attempt_at REAL NOT NULL DEFAULT 0,last_error TEXT NOT NULL DEFAULT '')")
        db.execute("CREATE TRIGGER IF NOT EXISTS news_english_insert AFTER INSERT ON news BEGIN " + enqueue + " END")
        db.execute("CREATE TRIGGER IF NOT EXISTS news_english_update AFTER UPDATE OF payload ON news WHEN " + changed +
                   " BEGIN " + enqueue + " END")
        db.execute("CREATE TRIGGER IF NOT EXISTS news_english_delete AFTER DELETE ON news BEGIN DELETE FROM " + QUEUE +
                   " WHERE news_id=OLD.id; END")
        # The scan runs once per worker start; normal polling reads only the queue.
        pending = []
        for identifier, raw in db.execute("SELECT id,payload FROM news"):
            item = json.loads(raw)
            if item.get("is_demo") or (item.get("agent_review") or {}).get("relevance") is False:
                continue
            if any(NON_ENGLISH_TEXT.search(text) for text in source_fields(english_view(item)).values()):
                pending.append(identifier)
        db.executemany("INSERT OR IGNORE INTO " + QUEUE + "(news_id) VALUES (?)", [(identifier,) for identifier in pending])
        db.executemany("UPDATE news SET payload=json_set(payload,'$.english_translation_required',json('true')) WHERE id=?",
                       [(identifier,) for identifier in pending])
    return len(pending)


def process_pending(database, state=DEFAULT_STATE, *, limit=16, workers=4, translator=translate, clock=time.time):
    """Save valid segments, publish complete records, and retry failures with backoff."""
    state = Path(state)
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    with connect(database) as db:
        rows = db.execute("SELECT n.id,n.payload,q.generation,q.attempts FROM " + QUEUE +
                          " q JOIN news n ON n.id=q.news_id WHERE q.next_attempt_at<=? ORDER BY q.next_attempt_at,n.updated_at DESC LIMIT ?",
                          (clock(), limit)).fetchall()
    if not rows:
        return {"examined": 0, "completed": 0, "deferred": 0}
    cache = connect_cache(state / "translations.sqlite3")
    try:
        segments, known = {}, {}
        for _, raw, _, _ in rows:
            item = json.loads(raw)
            if item.get("is_demo") or (item.get("agent_review") or {}).get("relevance") is False:
                continue
            for source in source_fields(item).values():
                if NON_ENGLISH_TEXT.search(source):
                    segments[digest(source)] = source
        keys = list(segments)
        for start in range(0, len(keys), 500):
            chunk = keys[start:start + 500]
            sql = "SELECT sha,english,translated_at FROM segments WHERE model=? AND version=? AND sha IN (" + ",".join("?" for _ in chunk) + ")"
            known.update({sha: (english, stamp) for sha, english, stamp in cache.execute(sql, [MODEL, VERSION] + chunk)})
        missing = {sha: source for sha, source in segments.items() if sha not in known}
        errors = {}
        strict = any(attempts for _, _, _, attempts in rows)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            active = {pool.submit(translator, batch, strict_numbers=strict): batch for batch in batches(missing, max_chars=3000)}
            for future in as_completed(active):
                batch = active[future]
                try:
                    english, metadata = future.result()
                    stamp = now()
                    # The translator validates completion, script, figures and actual provider model.
                    if str(metadata.get("model", "")).split("/")[-1] != MODEL:
                        raise ValueError("unexpected_translation_model")
                    with cache:
                        for sha, text in english.items():
                            if sha not in batch or not isinstance(text, str) or not text or NON_ENGLISH_TEXT.search(text):
                                raise ValueError("invalid_translation_segment")
                            cache.execute("INSERT OR REPLACE INTO segments VALUES (?,?,?,?,?,?)",
                                          (sha, batch[sha], text, stamp, MODEL, VERSION))
                        cache.execute("INSERT INTO requests(completed_at,segment_count,metadata) VALUES (?,?,?)",
                                      (stamp, len(english), json.dumps(metadata)))
                    known.update({sha: (text, stamp) for sha, text in english.items()})
                    errors.update(metadata.get("invalid_segments", {}))
                except Exception as error:
                    errors.update({sha: type(error).__name__ for sha in batch})
        completed = deferred = 0
        with connect(database) as db:
            for identifier, raw, generation, attempts in rows:
                item = json.loads(raw)
                fields = source_fields(item)
                needed = {key: digest(text) for key, text in fields.items() if NON_ENGLISH_TEXT.search(text)}
                excluded = item.get("is_demo") or (item.get("agent_review") or {}).get("relevance") is False
                if not excluded and not all(sha in known for sha in needed.values()):
                    deferred += 1
                    reason = next((errors[sha] for sha in needed.values() if sha in errors), "translation_pending")
                    delay = min(900, 15 * 2 ** min(attempts, 6))
                    db.execute("UPDATE " + QUEUE + " SET attempts=attempts+1,next_attempt_at=?,last_error=? WHERE news_id=? AND generation=?",
                               (clock() + delay, reason, identifier, generation))
                    continue
                if needed and not excluded:
                    translation = {"status": "completed", "model": MODEL, "version": VERSION,
                                   "source_sha256": source_digest(item), "translated_at": max(known[sha][1] for sha in needed.values()),
                                   "fields": {key: known[needed[key]][0] if key in needed else text for key, text in fields.items()}}
                    item.setdefault("translations", {})["en"] = translation
                    result = db.execute("UPDATE news SET payload=? WHERE id=? AND payload=?",
                                        (json.dumps(item, ensure_ascii=False), identifier, raw))
                    if not result.rowcount:
                        deferred += 1
                        continue
                # Generation guards against a source edit that arrives during the API call.
                deleted = db.execute("DELETE FROM " + QUEUE + " WHERE news_id=? AND generation=?", (identifier, generation))
                completed += deleted.rowcount
        return {"examined": len(rows), "completed": completed, "deferred": deferred}
    finally:
        cache.close()


def status(database, state, latest=None):
    with connect(database) as db:
        pending, retries = db.execute("SELECT count(*),coalesce(sum(attempts>0),0) FROM " + QUEUE).fetchone()
    result = {"status": "waiting_for_retry" if pending and retries == pending else "running" if pending else "idle",
              "model": MODEL, "pid": os.getpid(), "updated_at": now(), "pending": pending, "retrying": retries,
              "last_batch": latest or {}}
    target = Path(state) / "auto-status.json"
    temp = target.with_suffix(".tmp")
    temp.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    os.chmod(temp, 0o600)
    temp.replace(target)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=LOCAL_NEWS_ROOT / 'news.sqlite3')
    parser.add_argument("--state", type=Path, default=DEFAULT_STATE)
    parser.add_argument("--poll-seconds", type=float, default=5)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if not 1 <= args.workers <= 16 or not 1 <= args.poll_seconds <= 60:
        parser.error("invalid translation worker settings")
    args.state.mkdir(parents=True, exist_ok=True, mode=0o700)
    stop = threading.Event()
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, lambda *_: stop.set())
    with (args.state / "worker.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        lock.seek(0); lock.truncate(); lock.write(str(os.getpid())); lock.flush()
        install_queue(args.database)
        status(args.database, args.state)
        while not stop.is_set():
            try:
                latest = process_pending(args.database, args.state, workers=args.workers)
                result = status(args.database, args.state, latest)
                if latest["examined"]:
                    print(json.dumps(result), flush=True)
            except Exception as error:
                # Never log provider credentials or request headers.
                print(json.dumps({"status": "retrying", "error_type": type(error).__name__, "at": now()}), flush=True)
                stop.wait(15)
            stop.wait(args.poll_seconds)


if __name__ == "__main__":
    main()
