"""Per-article grounded summaries with a lossless ledger of source numeric facts."""

from copy import deepcopy
import json
from pathlib import Path
import re

from ..support import _write_json, digest
from ..review import review_with_retry

MODEL = "gpt-6.1-sol"
PROTOCOL = "news-summary-with-source-data-v1"
FIELDS = ("title", "summary", "body")
NUMBER = re.compile(r"[+-]?\d+(?:,\d{3})*(?:\.\d+)?")


def numbers(text):
    return {m.group().replace(",", "").lstrip("+") for m in NUMBER.finditer(text)}


def data_ledger(article):
    """Keep source figures with their units, period and surrounding sentence."""
    rows, seen = [], set()
    for field in FIELDS:
        for text in re.split(r"\n+|(?<=[。！？!?])\s*|(?<=\.)\s+(?=[A-Z])", article[field]):
            text = text.strip()
            if not text or not NUMBER.search(text) or text in seen:
                continue
            seen.add(text)
            rows.append({"field": field, "quote": text})
    return rows


def summarize_article(article, decision):
    if (not isinstance(decision, dict) or set(decision) != {"id", "summary", "key_information", "uncertainties"}
            or decision["id"] != article["id"] or not isinstance(decision["summary"], str) or not decision["summary"].strip()
            or not isinstance(decision["key_information"], list) or not decision["key_information"]
            or not isinstance(decision["uncertainties"], list)):
        raise ValueError("invalid_news_summary")
    source = "\n".join(article[field] for field in FIELDS)
    claims = decision["key_information"] + decision["uncertainties"]
    for claim in claims:
        if (not isinstance(claim, dict) or set(claim) != {"text", "evidence"}
                or not all(isinstance(claim[key], str) and claim[key].strip() for key in claim)
                or claim["evidence"] not in source):
            raise ValueError("ungrounded_summary_claim")
    prose = decision["summary"] + "\n" + "\n".join(claim["text"] for claim in claims)
    if not numbers(prose).issubset(numbers(source)):
        raise ValueError("invented_summary_number")
    if NUMBER.search(decision["summary"]) and decision["summary"] not in source:
        raise ValueError("numeric_summary_must_quote_source")
    if any(NUMBER.search(claim["text"]) and claim["text"] not in claim["evidence"] for claim in claims):
        raise ValueError("numeric_summary_claim_must_quote_source")
    ledger = data_ledger(article)
    sections = [decision["summary"].strip(), "Key information:\n" + "\n".join("- " + row["text"] for row in decision["key_information"])]
    if ledger:
        sections.append("Data, dates and units (verbatim source; forecasts remain forecasts):\n" + "\n".join("- " + row["quote"] for row in ledger))
    if decision["uncertainties"]:
        sections.append("Uncertainties and qualifications:\n" + "\n".join("- " + row["text"] for row in decision["uncertainties"]))
    text = "\n\n".join(sections)
    if not numbers(source).issubset(numbers(text)):
        raise ValueError("summary_lost_source_data")
    output = {key: deepcopy(article[key]) for key in
              ("id", "title", "source_name", "source_url", "published_at", "retrieval_source")}
    output.update(summary=text, body=text, provided_content_scope="article_summary_with_source_data",
                  summary_agent={"protocol": PROTOCOL, "model": MODEL, "source_content_sha256": digest({f: article[f] for f in FIELDS}),
                                 "source_data_quote_count": len(ledger), "key_information": decision["key_information"],
                                 "uncertainties": decision["uncertainties"]})
    return output


SYSTEM = (Path(__file__).resolve().parents[1] / "prompts" / 'summary.md').read_text(encoding="utf-8")


def _review(rows, work):
    from front_end.trading_return import _call_aihub_json
    payload = [{key: row[key] for key in ("id", *FIELDS, "source_name", "source_url", "published_at")} for row in rows]
    prompt = SYSTEM + "\n" + json.dumps({"articles": payload}, ensure_ascii=False)
    _write_json(work / "prompt.json", {"model": MODEL, "prompt": prompt, "protocol": PROTOCOL})
    value = _call_aihub_json(MODEL, prompt, max_output_tokens=10000, work=work, request_attempts=1)
    _write_json(work / "decision.json", value)
    decisions = value.get("articles") if isinstance(value, dict) else None
    if not isinstance(decisions, list) or any(not isinstance(row, dict) for row in decisions):
        raise ValueError("invalid_summary_agent_decision")
    ids = [row.get("id") for row in decisions]
    if len(ids) != len(set(ids)) or set(ids) != {row["id"] for row in rows}:
        raise ValueError("incomplete_summary_agent_decision")
    plans = {row["id"]: row for row in decisions}
    outputs, audits = [], []
    for row in rows:
        output = summarize_article(row, plans[row["id"]])
        outputs.append(output)
        audits.append({"id": row["id"], "source_sha256": digest(row), "decision": plans[row["id"]], "output_sha256": digest(output)})
    return outputs, audits


def summarize_articles(rows, work):
    outputs, audits = [], []
    for start in range(0, len(rows), 2):
        batch, audit = review_with_retry(lambda attempt: _review(rows[start:start + 2], attempt),
                                        Path(work) / ("summary-" + str(start // 2 + 1)))
        outputs.extend(batch)
        audits.extend(audit)
    return outputs, {"protocol": PROTOCOL, "model": MODEL, "executed": True, "status": "ok",
                     "input_articles_sha256": digest(rows), "output_articles_sha256": digest(outputs), "articles": audits}


def verify_summaries(originals, outputs, audit):
    if (audit.get("protocol") != PROTOCOL or audit.get("model") != MODEL or audit.get("executed") is not True
            or audit.get("input_articles_sha256") != digest(originals) or audit.get("output_articles_sha256") != digest(outputs)):
        raise ValueError("summary_content_mismatch")
    if len(audit.get("articles", [])) != len(originals) or len(outputs) != len(originals):
        raise ValueError("incomplete_summary_audit")
    for row, output, receipt in zip(originals, outputs, audit["articles"]):
        if receipt.get("id") != row["id"] or receipt.get("source_sha256") != digest(row):
            raise ValueError("summary_source_mismatch")
        expected = summarize_article(row, receipt["decision"])
        if output != expected or receipt.get("output_sha256") != digest(expected):
            raise ValueError("summary_replay_mismatch")
