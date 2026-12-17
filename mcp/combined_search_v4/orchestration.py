
from front_end.paths import OPS_RUNTIME_ROOT
QUESTION_SERVICE = "neodata-local-search-v4"

def run_variant_search(service, recall, question, cutoff, keywords, limit=5, family="all", store=None, audit_dir=None):
    from pathlib import Path
    import uuid
    from .support import _write_json
    from front_end.news_keywords import require_english_keywords
    from front_end.trading_return import ROOT, _clean_text, _parse_cutoff
    question = _clean_text(question, "题目", 8000)
    cutoff = _parse_cutoff(cutoff)
    if service != QUESTION_SERVICE:
        keywords = _clean_text(keywords, "搜索关键字", 256)
        require_english_keywords(keywords)
    elif keywords is not None:
        raise ValueError("Combined Search MCP v4 接收问题，不接收关键词")
    if type(limit) is not int or not 1 <= limit <= 8:
        raise ValueError("limit 必须是 1–8 的整数")
    work = Path(audit_dir or OPS_RUNTIME_ROOT / 'trading-return' / service / uuid.uuid4().hex)
    try:
        articles = store.all() if store is not None else []
    except Exception:
        articles = None
    if service == QUESTION_SERVICE:
        response, raw, gate = recall(question, cutoff, limit, family, articles, work)
    else:
        response, raw, gate = recall(question, cutoff, keywords, limit, family, articles, work)
    response.update(server=service, cutoff_utc=cutoff.isoformat().replace("+00:00", "Z"))
    request = {"question": question, "cutoff_utc": response["cutoff_utc"]}
    if keywords is not None:
        request["keywords"] = keywords
    for name, value in [("request", request), ("raw-recall", raw), ("time-gate", gate), ("response", response)]:
        _write_json(work / (name + ".json"), value)
    return {**response, "results": response["articles"]}

def original_public_articles(raw, returned):
    from .base_search import PUBLIC_FIELDS, TRANSLATION_FIELDS
    by_id = {row["id"]: row for row in raw.get("articles", [])}
    originals = []
    for row in returned:
        original = by_id.get(row.get("id"))
        if original is None:
            raise ValueError("transformed_article_not_in_recall")
        item = {key: original[key] for key in PUBLIC_FIELDS}
        item.update({key: original[key] for key in TRANSLATION_FIELDS if key in original})
        item.update(provided_content_scope="stored_body", stored_body_characters=len(item["body"]))
        originals.append(item)
    return originals
