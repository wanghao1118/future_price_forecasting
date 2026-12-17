"""Source-aware extraction of news times; the host alone performs UTC+8 arithmetic."""

from copy import deepcopy
from datetime import date, datetime, time, timedelta, timezone
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from ..support import _utc_timestamp, _write_json, digest
from ..review import review_with_retry

PROTOCOL = "news-source-time-to-utc8-v1"
MODEL = "gpt-6.1-sol"
TARGET = timezone(timedelta(hours=8))
FIELDS = ("title", "summary", "body")
PROFILE_VERSION = "issuing-source-local-clocks-v1"
# Global newswires have no default: publisher location is not an event timezone.
SOURCE_PROFILES = (
    ("eia", ("eia.gov",), ("eia", "u.s. energy information administration", "美国能源信息署"), "America/New_York"),
    ("bls", ("bls.gov",), ("bls", "u.s. bureau of labor statistics", "美国劳工统计局"), "America/New_York"),
    ("federal-reserve", ("federalreserve.gov",), ("federal reserve", "美联储"), "America/New_York"),
    ("bank-of-england", ("bankofengland.co.uk",), ("bank of england", "英国央行"), "Europe/London"),
    ("ons", ("ons.gov.uk",), ("office for national statistics", "英国国家统计局"), "Europe/London"),
    ("china-newsroom", ("cls.cn", "10jqka.com.cn", "sina.com.cn", "jin10.com", "news.cn", "xinhuanet.com",
                         "people.com.cn", "chinanews.com.cn", "chinanews.com", "stcn.com", "cs.com.cn",
                         "eastmoney.com", "shfe.com.cn", "ine.cn"),
     ("财联社", "同花顺", "新浪财经", "金十数据", "新华社", "证券时报", "中国证券报", "上海国际能源交易中心"), "Asia/Shanghai"),
)
MONTHS = {name.lower(): i for i, name in enumerate(
    ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"), 1)}
MONTHS.update({name[:3]: value for name, value in list(MONTHS.items())})
MONTH_PATTERN = "(?:" + "|".join(sorted(MONTHS, key=len, reverse=True)) + ")"
CANDIDATE = re.compile(
    r"\b\d{4}-\d{1,2}-\d{1,2}\b|(?:\d{4}年)?\d{1,2}月\d{1,2}日?"
    r"|\b" + MONTH_PATTERN + r"\.?\s+\d{1,2}(?:st|nd|rd|th)?(?:,?\s+\d{4})?\b"
    r"|\b\d{1,2}:\d{2}(?::\d{2})?\b|\d{1,2}[时点](?:\d{1,2}分?)?"
    r"|\b\d{1,2}\s*[ap]\.?m\.?\b|\b(?:yesterday|today|tomorrow)\b|昨天|昨日|今天|今日|明天|明日", re.I)
HINTS = (
    (r"北京时间|中国标准时间|北京時間|Beijing time|China Standard Time|UTC\+0?8(?::00)?|GMT\+0?8(?::00)?", "Asia/Shanghai"),
    (r"美东时间|美国东部时间|Eastern Time|New York|Washington,? D\.?C\.?|\bET\b", "America/New_York"),
    (r"美东夏令时|\bEDT\b", "-04:00"), (r"美东标准时间|\bEST\b", "-05:00"),
    (r"英国时间|伦敦时间|London time|UK time", "Europe/London"),
    (r"\bCEST\b", "+02:00"), (r"\bCET\b", "+01:00"),
    (r"\bPDT\b", "-07:00"), (r"\bPST\b", "-08:00"),
    (r"\bCDT\b", "-05:00"), (r"\bCST\b(?=.*(?:Chicago|Central Standard))|Central Standard Time", "-06:00"),
    (r"日本时间|日本時間|Japan Standard Time|\bJST\b", "Asia/Tokyo"),
    (r"香港时间|Hong Kong time", "Asia/Hong_Kong"),
    (r"(?<![\w+-])(?:UTC|GMT|Z)(?![\w+-])", "+00:00"),
)
REASONS = {"unknown_timezone", "insufficient_date", "reporting_period", "ambiguous_reference", "insufficient_precision"}


def source_profile(article):
    host = (urlsplit(article.get("source_url", "")).hostname or "").lower()
    name = str(article.get("source_name") or "").strip().casefold()
    for identifier, domains, names, zone in SOURCE_PROFILES:
        domain = next((d for d in domains if host == d or host.endswith("." + d)), None)
        if domain or name in {n.casefold() for n in names}:
            return {"version": PROFILE_VERSION, "id": identifier, "timezone": zone,
                    "basis": "source_domain" if domain else "source_name",
                    "evidence": domain or article["source_name"]}
    return {"version": PROFILE_VERSION, "id": "unknown", "timezone": None,
            "basis": "unknown", "evidence": ""}


def _zone(value):
    if not isinstance(value, str):
        raise ValueError("invalid_source_timezone")
    if re.fullmatch(r"[+-]\d{2}:\d{2}", value):
        hours, minutes = map(int, value[1:].split(":"))
        if hours > 14 or minutes > 59 or hours == 14 and minutes:
            raise ValueError("invalid_timezone_offset")
        return timezone((1 if value[0] == "+" else -1) * timedelta(hours=hours, minutes=minutes))
    return ZoneInfo(value)


def _aware(local, zone):
    """Reject both nonexistent spring clocks and ambiguous autumn clocks."""
    instants = {}
    for fold in (0, 1):
        aware = local.replace(tzinfo=zone, fold=fold)
        utc = aware.astimezone(timezone.utc)
        if utc.astimezone(zone).replace(tzinfo=None) == local:
            instants[utc] = aware
    if len(instants) != 1:
        raise ValueError("ambiguous_local_time" if instants else "nonexistent_local_time")
    return next(iter(instants.values()))


def _locations(text, phrase):
    return [m.start() for m in re.finditer(re.escape(phrase), text)]


def _explicit_zone(evidence):
    offset = re.fullmatch(r"(?:UTC|GMT)\s*([+-])(\d{1,2})(?::?(\d{2}))?", evidence, re.I)
    if offset:
        return "{}{:02d}:{:02d}".format(offset[1], int(offset[2]), int(offset[3] or 0))
    choices = {zone for pattern, zone in HINTS if re.search(pattern, evidence, re.I)}
    # EDT/EST include the word Eastern in prose; explicit fixed offsets win.
    fixed = {z for z in choices if z.startswith(("+", "-"))}
    return next(iter(fixed or choices)) if len(fixed or choices) == 1 else None


def _validate_date(mention, local, article, zone):
    basis = mention.get("date_basis")
    published = _utc_timestamp(article["published_at"]).astimezone(zone).date()
    # Source 24:00 belongs to the stated day, while ISO datetime uses the
    # following day's 00:00. Verify the source date before that rollover.
    source_day=local.date()
    if mention.get('precision')!='day' and local.time()==time() and (24,0,0) in _source_clocks(mention['text']):
        source_day-=timedelta(days=1)
    if basis in ("publication_day", "yesterday", "tomorrow"):
        shift = {"publication_day": 0, "yesterday": -1, "tomorrow": 1}[basis]
        if source_day != published + timedelta(days=shift):
            raise ValueError("relative_date_mismatch")
        if basis != "publication_day":
            aliases = ("yesterday", "昨日", "昨天") if shift < 0 else ("tomorrow", "明日", "明天")
            if not any(word in mention["text"].lower() for word in aliases):
                raise ValueError("relative_date_not_in_text")
        return
    evidence = mention.get("date_evidence")
    if basis != "explicit" or not isinstance(evidence, str) or not evidence or evidence not in article[mention["field"]]:
        raise ValueError("missing_date_evidence")
    parts = []
    for m in re.finditer(r"(?<!\d)(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?!\d)", evidence):
        parts.append(tuple(map(int, m.groups())))
    for m in re.finditer(r"(?:(\d{4})年)?(\d{1,2})月(\d{1,2})日?", evidence):
        parts.append((int(m[1] or published.year), int(m[2]), int(m[3])))
    for m in re.finditer(r"\b(" + MONTH_PATTERN + r")\.?\s+(\d{1,2})(?:st|nd|rd|th)?(?:,?\s+(\d{4}))?(?:\s+((?:last|this|next)\s+year))?\b", evidence, re.I):
        # A year qualifier belongs to this date phrase, not to an unrelated
        # sentence. Anchor it to publication in the verified source timezone.
        relative_year=published.year+({'last':-1,'this':0,'next':1}[m[4].split()[0].lower()] if m[4] else 0)
        year=int(m[3]) if m[3] else relative_year
        if m[4] and year!=relative_year:
            continue
        parts.append((year, MONTHS[m[1].lower()], int(m[2])))
    if (source_day.year, source_day.month, source_day.day) not in parts:
        raise ValueError("date_does_not_match_source")


def _source_clocks(text):
    clocks = []
    pattern = r"(?<!\d)(\d{1,2})(?::(\d{2})(?::(\d{2}))?|[时点](?:(\d{1,2})分?)?)(?:\s*([ap])\.?m\.?)?"
    for m in re.finditer(pattern, text, re.I):
        h, minute, second = int(m[1]), int(m[2] or m[4] or 0), int(m[3] or 0)
        if m[5]:
            h = h % 12 + (12 if m[5].lower() == "p" else 0)
        elif any(w in text[:m.start()] for w in ("下午", "晚上")) and h < 12:
            h += 12
        clocks.append((h, minute, second))
    for m in re.finditer(r"\b(\d{1,2})\s*([ap])\.?m\.?", text, re.I):
        clocks.append((int(m[1]) % 12 + (12 if m[2].lower() == "p" else 0), 0, 0))
    return clocks


def _validate_clock(mention, local):
    if mention["precision"] == "day":
        if local.time() != time():
            raise ValueError("date_only_must_start_at_midnight")
        return
    clocks=[(0,0,0) if clock==(24,0,0) else clock for clock in _source_clocks(mention['text'])]
    if (local.hour, local.minute, local.second) not in clocks:
        raise ValueError("clock_does_not_match_source")
    if mention["precision"] == "minute" and local.second or mention["precision"] == "hour" and (local.minute or local.second):
        raise ValueError("time_precision_mismatch")


def _replacement(mention, article, profile):
    text = mention["text"]
    if mention.get("status") == "unresolved":
        reason = mention.get("reason")
        if reason not in REASONS:
            raise ValueError("invalid_unresolved_reason")
        return text + " [UTC+8 conversion unavailable: " + reason + "]", {"status": "unresolved", "reason": reason}
    if mention.get("status") != "resolved" or mention.get("precision") not in ("second", "minute", "hour", "day"):
        raise ValueError("invalid_time_resolution")
    local = datetime.fromisoformat(mention.get("local_datetime", ""))
    if local.tzinfo is not None or local.microsecond:
        raise ValueError("local_datetime_must_be_naive")
    zone_name = mention.get("timezone")
    zone = _zone(zone_name)
    if mention.get("timezone_basis") == "source_profile":
        if not profile["timezone"] or zone_name != profile["timezone"]:
            raise ValueError("timezone_does_not_match_source_profile")
        # A publisher's default never overrides an explicit event timezone.
        explicit = _explicit_zone(text)
        if explicit and explicit != zone_name:
            raise ValueError("explicit_timezone_overrides_publisher")
    elif mention.get("timezone_basis") == "explicit":
        evidence = mention.get("timezone_evidence")
        if not isinstance(evidence, str) or not evidence or evidence not in article[mention["field"]]:
            raise ValueError("missing_timezone_evidence")
        if _explicit_zone(evidence) != zone_name:
            raise ValueError("unverified_explicit_timezone")
    else:
        raise ValueError("missing_timezone_basis")
    _validate_date(mention, local, article, zone)
    _validate_clock(mention, local)
    try:
        start = _aware(local, zone).astimezone(TARGET).isoformat(timespec="seconds")
        if mention["precision"] == "day":
            end = _aware(local + timedelta(days=1), zone).astimezone(TARGET).isoformat(timespec="seconds")
            label = "[" + start + ", " + end + ")"
            result = {"status": "converted", "utc8_start": start, "utc8_end_exclusive": end, "precision": "day"}
        else:
            label, result = start, {"status": "converted", "utc8": start, "precision": mention["precision"]}
    except ValueError as error:
        if str(error) not in ("ambiguous_local_time", "nonexistent_local_time"):
            raise
        return text + " [UTC+8 conversion unavailable: " + str(error) + "]", {"status": "unresolved", "reason": str(error)}
    return label + " [UTC+8; original: " + text + "]", result


def apply_plan(article, plan, profile=None):
    """Only exact, non-overlapping time spans can change; all other bytes survive."""
    if not isinstance(plan, dict) or set(plan) != {"id", "mentions"} or plan["id"] != article["id"] or not isinstance(plan["mentions"], list):
        raise ValueError("invalid_time_normalization_plan")
    profile = profile or source_profile(article)
    output = deepcopy(article)
    edits = {field: [] for field in FIELDS}
    details = []
    allowed = {"field", "text", "occurrence", "status", "reason", "precision", "local_datetime", "timezone",
               "timezone_basis", "timezone_evidence", "date_basis", "date_evidence"}
    for mention in plan["mentions"]:
        if not isinstance(mention, dict) or set(mention) - allowed:
            raise ValueError("invalid_time_mention")
        field, text, occurrence = mention.get("field"), mention.get("text"), mention.get("occurrence")
        if field not in FIELDS or not isinstance(text, str) or not text.strip() or len(text) > 500 or type(occurrence) is not int or occurrence < 1:
            raise ValueError("invalid_time_span")
        starts = _locations(article[field], text)
        if occurrence > len(starts):
            raise ValueError("time_span_not_in_source")
        start, end = starts[occurrence - 1], starts[occurrence - 1] + len(text)
        if any(start < right and end > left for left, right, _ in edits[field]):
            raise ValueError("overlapping_time_spans")
        replacement, result = _replacement(mention, article, profile)
        edits[field].append((start, end, replacement))
        details.append({"field": field, "original": text, "occurrence": occurrence, **result})
    for field in FIELDS:
        for candidate in CANDIDATE.finditer(article[field]):
            if not any(start <= candidate.start() and end >= candidate.end() for start, end, _ in edits[field]):
                raise ValueError("unreviewed_time_expression")
        for start, end, replacement in sorted(edits[field], reverse=True):
            output[field] = output[field][:start] + replacement + output[field][end:]
    output["source_published_at"] = article["published_at"]
    output["published_at"] = _utc_timestamp(article["published_at"]).astimezone(TARGET).isoformat(timespec="seconds")
    output["content_timezone"] = "UTC+08:00"
    output["provided_content_scope"] = "full_body_utc8_time_normalized"
    output["normalized_body_characters"] = len(output["body"])
    output["time_normalization"] = {"protocol": PROTOCOL, "model": MODEL, "source_profile": profile,
        "status": "partial" if any(row["status"] == "unresolved" for row in details) else "complete",
        "mentions": details, "original_content_sha256": digest({f: article[f] for f in FIELDS})}
    return output


SYSTEM = (Path(__file__).resolve().parents[1] / "prompts" / 'source-time.md').read_text(encoding="utf-8")


def _review(rows, work):
    from front_end.trading_return import _call_aihub_json
    payload = []
    for row in rows:
        item = {k: row[k] for k in ("id", *FIELDS, "source_name", "source_url", "published_at")}
        item["source_profile"] = source_profile(row)
        item["time_candidates"] = [{"field": field, "text": m.group(), "start": m.start()}
                                   for field in FIELDS for m in CANDIDATE.finditer(row[field])]
        payload.append(item)
    material = {"articles": payload}
    previous = []
    for file in sorted(work.parent.glob('attempt-*/validation-error.json')):
        try:
            error = json.loads(file.read_text())
            if set(error)=={'article_id','code'} and re.fullmatch(r'[a-z_]{1,100}',error['code']):
                previous.append(error)
        except (OSError,ValueError,TypeError):
            continue
    if previous:
        material['previous_validation_errors'] = previous[-5:]
        material['repair_instruction'] = (
            'Correct the rejected extraction plan while covering every candidate. '
            'Use only exact source text and the supplied source_profile. A city name alone '
            '(for example 北京) is not explicit timezone evidence. If date, timezone or '
            'clock evidence is insufficient, mark that original span unresolved with an '
            'appropriate reason. Never invent evidence or guess a timezone to pass validation.')
    prompt = SYSTEM + "\n" + json.dumps(material, ensure_ascii=False)
    _write_json(work / "prompt.json", {"model": MODEL, "protocol": PROTOCOL, "prompt": prompt})
    decision = _call_aihub_json(MODEL, prompt, max_output_tokens=14000, work=work, request_attempts=1)
    _write_json(work / "decision.json", decision)
    plans = decision.get("articles") if isinstance(decision, dict) else None
    if not isinstance(plans, list) or any(not isinstance(p, dict) for p in plans):
        raise ValueError("invalid_time_agent_decision")
    ids = [p.get("id") for p in plans]
    if len(ids) != len(set(ids)) or set(ids) != {row["id"] for row in rows}:
        raise ValueError("incomplete_time_agent_decision")
    by_id = {p["id"]: p for p in plans}
    result, audit = [], []
    for row in rows:
        plan, profile = by_id[row["id"]], source_profile(row)
        try:
            converted = apply_plan(row, plan, profile)
        except ValueError as error:
            code = str(error)
            if re.fullmatch(r'[a-z_]{1,100}',code):
                _write_json(work/'validation-error.json',{'article_id':row['id'],'code':code})
            raise
        result.append(converted)
        audit.append({"id": row["id"], "source_sha256": digest(row), "source_profile": profile,
                      "plan": plan, "output_sha256": digest(converted)})
    return result, audit


def normalize_articles(rows, work):
    converted, audits = [], []
    for start in range(0, len(rows), 2):
        batch, audit = review_with_retry(lambda attempt: _review(rows[start:start + 2], attempt),
                                        Path(work) / ("time-normalization-" + str(start // 2 + 1)))
        converted.extend(batch)
        audits.extend(audit)
    mentions = [m for row in converted for m in row["time_normalization"]["mentions"]]
    report = {"protocol": PROTOCOL, "model": MODEL, "executed": True,
              "status": "partial" if any(m["status"] == "unresolved" for m in mentions) else "complete",
              "converted_count": sum(m["status"] == "converted" for m in mentions),
              "unresolved_count": sum(m["status"] == "unresolved" for m in mentions),
              "input_articles_sha256": digest(rows), "output_articles_sha256": digest(converted), "articles": audits}
    return converted, report


def verify_normalization(originals, normalized, report):
    if report.get("protocol") != PROTOCOL or report.get("model") != MODEL or report.get("executed") is not True:
        raise ValueError("missing_source_time_normalization")
    if report.get("input_articles_sha256") != digest(originals) or report.get("output_articles_sha256") != digest(normalized):
        raise ValueError("time_normalization_content_mismatch")
    audits = report.get("articles", [])
    if len(audits) != len(originals) or len(normalized) != len(originals):
        raise ValueError("incomplete_time_normalization_audit")
    for original, output, audit in zip(originals, normalized, audits):
        if audit.get("id") != original["id"] or audit.get("source_sha256") != digest(original) or audit.get("source_profile") != source_profile(original):
            raise ValueError("time_normalization_source_mismatch")
        expected = apply_plan(original, audit["plan"], audit["source_profile"])
        if expected != output or audit.get("output_sha256") != digest(expected):
            raise ValueError("time_normalization_replay_mismatch")
