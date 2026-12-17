"""Immutable paragraph index. Only passage text and query text cross the SSH link."""
import array
import ctypes
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import time
import uuid

from front_end.paths import LOCAL_NEWS_ROOT
from .encoder import DIM, MODEL
from .support import _utc_timestamp, _utc_text, digest

ROOT = LOCAL_NEWS_ROOT / "bge-m3"
REMOTE = "/root/autodl-tmp/wh/forecast"
SSH = ["ssh", "-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15",
       "-o", "ServerAliveInterval=15", "-o", "ServerAliveCountMax=3", "yitianyi"]
RUN = "cd " + REMOTE + " && CUDA_VISIBLE_DEVICES=1 ~/miniconda3/bin/python encoder.py "
VERSION = "paragraph-v1"
MAX_CHARS = 960


def passages(body):
    """Yield half-open offsets into the unmodified search body, with no truncation."""
    for match in re.finditer(r"[^\r\n]+", body):
        start, end = match.span()
        while start < end:
            while start < end and body[start].isspace():
                start += 1
            if start == end:
                break
            cut = min(start + MAX_CHARS, end)
            if cut < end:
                middle = start + MAX_CHARS // 2
                sentence = list(re.finditer(r"[.!?。！？](?=\s|$)", body[middle:cut + 1]))
                if sentence and middle + sentence[-1].end() <= cut:
                    cut = middle + sentence[-1].end()
                else:
                    space = body.rfind(" ", middle, cut)
                    if space > middle:
                        cut = space
            text = body[start:cut].rstrip()
            if text:
                yield start, start + len(text), text
            start = cut


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def rows(articles):
    for article in articles:
        body = article.get("body") or ""
        raw = article.get("published_at")
        try:
            utc = _utc_text(_utc_timestamp(raw))
        except (TypeError, ValueError):
            utc = None
        article_id = article["id"]
        body_hash = sha(body)
        for number, (start, end, text) in enumerate(passages(body), 1):
            chunk_id = digest([VERSION, article_id, body_hash, raw, start, end])[:32]
            yield (chunk_id, article_id, body_hash, number, start, end, raw, utc,
                   article.get("collected_at"), text, sha(text))


def encode_query(query):
    for attempt in range(3):
        try:
            proc = subprocess.run(SSH + [RUN + "query"], timeout=110, check=True, capture_output=True,
                                  input=(json.dumps(query) + "\n").encode())
            reply = json.loads(proc.stdout)
            vector = reply["vector"]
            if (reply["model"] != MODEL or len(vector) != DIM or
                    not math.isclose(sum(x * x for x in vector), 1, abs_tol=0.0001)):
                raise ValueError("invalid_embedding")
            return array.array("f", vector)
        except (OSError, subprocess.SubprocessError, ValueError, KeyError):
            if attempt == 2:
                raise RuntimeError("bge_query_unavailable") from None
            time.sleep(2 ** attempt)


def encode_bulk(texts, directory):
    """Verify the ordered binary response before binding any vector to its paragraph."""
    batch = "batch-" + uuid.uuid4().hex + ".jsonl.gz"
    source = directory / batch
    with gzip.open(source, "wt", encoding="utf-8", compresslevel=4) as stream:
        for text in texts:
            stream.write(json.dumps(text, ensure_ascii=False) + "\n")
    with source.open("rb") as stream:
        subprocess.run(SSH + ["umask 077; cd " + REMOTE + " && cat > " + batch],
                       stdin=stream, check=True, timeout=600)
    result = subprocess.run(SSH + [RUN + "build " + batch + " | tee " + batch + ".log"],
                            stdout=subprocess.PIPE, text=True, check=True, timeout=7200)
    checksum = result.stdout.strip().splitlines()[-1].split()
    if len(checksum) != 2 or checksum[0] != "sha256":
        raise RuntimeError("incomplete_encoder_job")
    vectors = source.with_suffix(".f32")
    for attempt in range(3):
        try:
            with vectors.open("wb") as out:
                subprocess.run(SSH + ["cat " + REMOTE + "/" + batch + ".f32"], stdout=out,
                               check=True, timeout=1200)
            break
        except subprocess.SubprocessError:
            if attempt == 2:
                raise
    h = hashlib.sha256()
    with vectors.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            h.update(block)
    if vectors.stat().st_size != len(texts) * DIM * 4 or h.hexdigest() != checksum[1]:
        raise ValueError("vectors_checksum_mismatch")
    with vectors.open("rb") as stream:
        for _ in texts:
            yield stream.read(DIM * 4)
    subprocess.run(SSH + ["cd " + REMOTE + " && rm -f " + batch + " " + batch + ".f32"],
                   timeout=30, check=False)
    vectors.unlink()
    source.unlink()


def connect(path):
    return sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)


def score(matrix, vector):
    """Exact cosine similarities for unit vectors, using the host BLAS where available."""
    if len(vector) != DIM or len(matrix) % DIM or not math.isclose(sum(x*x for x in vector), 1, abs_tol=0.0001):
        raise ValueError("invalid_vector_shape_or_norm")
    count = len(matrix) // DIM
    if not count:
        return []
    if sys.platform == "darwin":
        blas = ctypes.CDLL("/System/Library/Frameworks/Accelerate.framework/Accelerate")
        output = array.array("f", [0]) * count
        ptr = lambda data: ctypes.c_void_p(data.buffer_info()[0])
        blas.cblas_sgemv.restype = None
        blas.cblas_sgemv(101, 111, count, DIM, ctypes.c_float(1), ptr(matrix), DIM, ptr(vector),
                         1, ctypes.c_float(0), ptr(output), 1)
        return output
    try:
        import numpy as np
    except ImportError:
        return [sum(x * y for x, y in zip(matrix[n:n + DIM], vector)) for n in range(0, len(matrix), DIM)]
    return np.frombuffer(matrix, dtype=np.float32).reshape(count, DIM) @ vector


def snapshot_path(snapshot=None):
    if snapshot is None:
        snapshot = json.loads((ROOT / "current.json").read_text())["snapshot_sha256"]
    if not isinstance(snapshot, str) or not re.fullmatch("[a-f0-9]{64}", snapshot):
        raise ValueError("invalid_snapshot")
    path = ROOT / snapshot
    meta = json.loads((path / "manifest.json").read_text())
    if (meta["snapshot_sha256"] != snapshot or meta["model"] != MODEL or meta["version"] != VERSION
            or meta["dimension"] != DIM or not (path / "index.sqlite3").is_file()):
        raise ValueError("incompatible_index")
    return path


class Candidates:
    """Load only eligible documents into the matrix, once per host-bound question."""

    def __init__(self, directory, snapshot, eligible):
        from contextlib import closing
        self.sources = eligible
        self.chunks = []
        self.matrix = array.array("f")
        with closing(connect(directory / "index.sqlite3")) as db:
            meta = dict(db.execute("SELECT * FROM meta"))
            if meta.get("snapshot_sha256") != snapshot or meta.get("model") != MODEL or meta.get("version") != VERSION:
                raise ValueError("index_binding_mismatch")
            db.execute("CREATE TEMP TABLE allowed(id TEXT PRIMARY KEY, hash TEXT)")
            db.executemany("INSERT INTO allowed VALUES(?,?)",
                           ((key, sha(row["body"])) for key, row in eligible.items()))
            hits = db.execute("""SELECT c.article_id, c.chunk_id, c.ordinal, c.start_char, c.end_char,
                                  c.published_at, c.text_hash, v.embedding FROM allowed a
                                  JOIN chunks c ON a.id=c.article_id AND a.hash=c.body_hash
                                  JOIN vectors v ON v.text_hash=c.text_hash WHERE c.published_utc IS NOT NULL
                                  ORDER BY c.chunk_id""")
            found = set()
            for aid, cid, ordinal, start, end, published, text_hash, blob in hits:
                source = eligible[aid]
                if (source["published_at"] != published or len(blob) != 4 * DIM
                        or sha(source["body"][start:end]) != text_hash):
                    raise ValueError("chunk_binding_mismatch")
                found.add(aid)
                self.matrix.frombytes(blob)
                self.chunks.append((aid, cid, ordinal, start, end))
            if found != set(eligible):
                raise ValueError("missing_indexed_article")
        if sys.byteorder != "little":
            self.matrix.byteswap()

    def top(self, vector, limit):
        import heapq
        scores = score(self.matrix, vector)
        # Stable tie order for exact replay, including repeated passages.
        for i in heapq.nlargest(limit, range(len(scores)), key=scores.__getitem__):
            aid, cid, ordinal, start, end = self.chunks[i]
            source = self.sources[aid]
            yield source, dict(id=cid, article_id=aid, chunk_id=cid, chunk_number=ordinal,
                               start_char=start, end_char=end, body=source["body"][start:end],
                               provided_content_scope="stored_paragraph",
                               similarity=round(float(scores[i]), 6))
