
from front_end.paths import OPS_RUNTIME_ROOT
from pathlib import Path
import uuid
from .service import LocalNewsSearch
from .agents.time_gate import _apply_aihub_time_gate
from front_end.paths import APP_ROOT as ROOT
from front_end.trading_return import _case_for_cutoff, _public_articles

def _run_local_search(question, cutoff, keywords, limit, family, store):
    case = _case_for_cutoff(question, cutoff, family, "trading-return-" + uuid.uuid4().hex[:12])
    articles = store.all()
    audit_dir = OPS_RUNTIME_ROOT / 'trading-return' / "local-search" / uuid.uuid4().hex
    search = LocalNewsSearch(case, articles, audit_dir, max_calls=1)
    recalled = search.search(keywords, limit)
    gated, gate = _apply_aihub_time_gate(question, cutoff, recalled.get("articles", []), audit_dir=audit_dir / "semantic-review")
    gate["local_gate"] = {"cutoff_utc": cutoff.isoformat().replace("+00:00", "Z"),
                          "recalled": len(recalled.get("articles", []))}
    status = ("failed" if gate.get("fatal") else "ok" if gated else
              "no_results" if recalled.get("status") in ("ok", "no_results") else "unavailable")
    return {"status": status, "server": "local-search", "query": keywords,
            "cutoff_utc": cutoff.isoformat().replace("+00:00", "Z"), "time_gate": gate,
            "results": _public_articles(gated),
            **({"fatal": True, "error": gate["error"]} if gate.get("fatal") else {})}
