"""Shared news access, including compatibility with unmigrated archives."""

from datetime import datetime, timezone
from pathlib import Path
import json
import sqlite3
from threading import Lock

from front_end.timezones import normalize_news_record
from front_end.translate_news import english_view, english_search_view


def article_key(item):
    ingestion = item.get("ingestion") or {}
    if ingestion.get("source_id") and ingestion.get("external_id"):
        return ingestion["source_id"], ingestion["external_id"]
    return item["id"]


def categories(item):
    return item.get("categories") or [item["category"]]


def news_time(value):
    try:
        stamp = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return 0
    return stamp.replace(tzinfo=stamp.tzinfo or timezone.utc).timestamp()


def _read(path):
    connection = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        return [json.loads(payload) for payload, in connection.execute(
            "SELECT payload FROM news ORDER BY updated_at DESC, id"
        )]
    finally:
        connection.close()


def _file_version(path):
    try:
        info = path.stat()
    except FileNotFoundError:
        return None
    return info.st_ino, info.st_size, info.st_mtime_ns


def _eligible(item):
    return item.get("agent_review", {}).get("relevance") is not False


class NewsArchive:
    def __init__(self, oil_path, gold_path=None):
        self.oil_path = Path(oil_path)
        self.gold_path = Path(gold_path) if gold_path else None
        self._lock = Lock()
        self._version = None
        self._snapshot = None

    @property
    def has_gold(self):
        return self.gold_path is not None and self.gold_path.is_file()

    @property
    def unified(self):
        with sqlite3.connect(self.oil_path.resolve().as_uri() + '?mode=ro', uri=True) as connection:
            return connection.execute("SELECT 1 FROM metadata WHERE key='future_signal_unified_archive_v1'").fetchone() is not None

    def all(self):
        return [view for item in self.snapshot()[0] if (view := english_search_view(item)) is not None]

    def snapshot(self):
        with self._lock:
            paths = [self.oil_path]
            if self.has_gold and not self.unified:
                paths.append(self.gold_path)
            version = tuple((path, _file_version(path), _file_version(path.with_name(path.name + "-wal")))
                            for path in paths)
            if version == self._version:
                return self._snapshot

            oil_rows = _read(self.oil_path)
            oil_by_article = {article_key(item): item for item in oil_rows if _eligible(item) and not item.get("is_demo")}
            gold_by_article = {}
            by_id = {item["id"]: item for item in oil_rows}
            for gold in _read(self.gold_path) if len(paths) == 2 else ():
                if not _eligible(gold) or gold.get("is_demo"):
                    continue
                key = article_key(gold)
                if key in gold_by_article:
                    by_id[gold["id"]] = gold_by_article[key]
                    continue
                oil = oil_by_article.get(key)
                if oil is None:
                    item = dict(gold, archive_origin="gold")
                else:
                    item = dict(oil, archive_origin="shared", _gold=gold,
                                _oil_categories=categories(oil),
                                assets=list(dict.fromkeys(oil["assets"] + gold["assets"])),
                                categories=list(dict.fromkeys(categories(oil) + categories(gold))))
                    by_id[oil["id"]] = item
                # Existing links to either original can resolve after the merge.
                by_id[gold["id"]] = item
                gold_by_article[key] = item
            items = sorted({item["id"]: item for item in by_id.values()}.values(),
                           key=lambda item: (-news_time(item.get("updated_at")), item["id"]))
            with sqlite3.connect(self.oil_path.resolve().as_uri() + '?mode=ro', uri=True) as connection:
                if connection.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='news_aliases'").fetchone():
                    for alias, canonical in connection.execute('SELECT alias_id,canonical_id FROM news_aliases'):
                        if canonical in by_id:
                            by_id[alias] = by_id[canonical]
            self._snapshot = items, by_id
            self._version = version
            return self._snapshot

    @staticmethod
    def for_asset(item, asset):
        if item.get('unified_archive'):
            return item
        gold = item.get("_gold")
        if asset == "AU" and gold is not None:
            return dict(gold, id=item["id"], assets=item["assets"], archive_origin="shared", analysis_asset="AU")
        if asset and gold is not None:
            return dict(item, categories=item["_oil_categories"])
        return item

    @staticmethod
    def public_item(item, detail=False):
        result = dict(item)
        gold = result.pop("_gold", None)
        oil_categories = result.pop("_oil_categories", None)
        if item.get("archive_origin") == "gold" or item.get("analysis_asset") == "AU":
            ingestion = result.get("ingestion")
            if ingestion:
                result["ingestion"] = {key: value for key, value in ingestion.items()
                                       if key not in {"raw_path", "publication_raw_path"}}
        if detail and gold is not None:
            result["review_categories"] = oil_categories
            result["gold_analysis"] = {key: gold.get(key) for key in
                                       ("summary", "direction", "rationale", "channels", "categories", "agent_review")}
        result = english_view(result)
        return normalize_news_record(result) if item.get("archive_origin") else result
