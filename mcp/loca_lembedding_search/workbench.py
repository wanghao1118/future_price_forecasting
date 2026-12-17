from pathlib import Path
import json
import uuid

from front_end.paths import OPS_RUNTIME_ROOT
from front_end.trading_return import _case_for_cutoff
from . import SERVICE_ID
from .service import EmbeddingSearch
from .index import snapshot_path
from .support import digest, _utc_text


def run_search(question, cutoff, query, limit, family):
    directory = snapshot_path()
    articles = json.loads((directory / "news.json").read_text())
    if digest(articles) != directory.name:
        raise ValueError("news_snapshot_hash_mismatch")
    case = _case_for_cutoff(question, cutoff, family, "workbench-" + uuid.uuid4().hex[:12])
    audit = OPS_RUNTIME_ROOT / "trading-return" / SERVICE_ID / uuid.uuid4().hex
    search = EmbeddingSearch(case, articles, audit, 1, directory.name)
    response = search.search(query, limit)
    receipt = search.summary()["receipts"][-1]
    gate = json.loads(Path(receipt["files"]["time_gate"]["path"]).read_text())
    review = gate.get("semantic_review", {})
    return dict(status=response["status"], server=SERVICE_ID, query=query, cutoff_utc=_utc_text(cutoff),
                results=response["articles"], time_gate={k: review.get(k) for k in
                ("model", "status", "checked", "accepted", "rejected")},
                **{k: response[k] for k in ("fatal", "error") if k in response})
