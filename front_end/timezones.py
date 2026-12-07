"""Explicit UTC+8 serialization without changing instants or guessing zones."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import hashlib
import json
import re
from zoneinfo import ZoneInfo

UTC8 = timezone(timedelta(hours=8))
ISO_CLOCK = re.compile(r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?P<fraction>\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})', re.I)
BARE_CLOCK = r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2})?'
ZONE = r'UTC(?:[+-]\d{1,2}(?::\d{2})?)?'


def parse_timestamp(value):
    if not isinstance(value, str) or not ISO_CLOCK.fullmatch(value) or value.endswith('-00:00'):
        return None
    try:
        normalized = value.replace('Z', '+00:00').replace('z', '+00:00')
        normalized = re.sub(r'\.(\d+)', lambda m: '.' + m[1][:6].ljust(6, '0'), normalized)
        normalized = re.sub(r'([+-]\d{2})(\d{2})$', r'\1:\2', normalized)
        point = datetime.fromisoformat(normalized)
        return point if point.utcoffset() is not None else None
    except ValueError:
        return None


def utc8_timestamp(value):
    point = parse_timestamp(value)
    if point is None:
        return value
    match = ISO_CLOCK.fullmatch(value)
    # Preserve all source fractional digits, including sub-microsecond precision.
    return point.astimezone(UTC8).strftime('%Y-%m-%dT%H:%M:%S') + (match.group('fraction') or '') + '+08:00'


def utc8_clock(value):
    point = parse_timestamp(value)
    return point.astimezone(UTC8).strftime('%Y-%m-%d %H:%M') if point else None


def utc8_text(value):
    """Convert explicitly zoned clocks and scoped session lists in prose."""
    tokens = []

    def protect(text):
        tokens.append(text)
        return '\x00OILTIME{}\x00'.format(len(tokens) - 1)

    def iso_match(match):
        original = match.group()
        return protect(utc8_timestamp(original)) if parse_timestamp(original) else original

    result = re.sub(r'\b' + ISO_CLOCK.pattern + r'\b', iso_match, value, flags=re.I)

    def convert(point, zone):
        match = re.fullmatch(r'UTC(?:([+-])(\d{1,2})(?::(\d{2}))?)?', zone)
        suffix = '{}{}:{}'.format(match[1], match[2].zfill(2), match[3] or '00') if match[1] else 'Z'
        normalized = utc8_timestamp(point.replace(' ', 'T') + suffix)
        if not normalized.endswith('+08:00'):
            return point
        return normalized[:19 if len(point) > 16 else 16].replace('T', ' ')

    bare_range = BARE_CLOCK + r'(?:\s*(?:→|—|–|至)\s*' + BARE_CLOCK + r')?'
    annotated = bare_range + r'(?:[（(][^）)\n]*[）)])?'
    result = re.sub(r'\b(' + ZONE + r')\s+(' + annotated + r'(?:[；;]\s*' + annotated + r')+)(?:\s+' + ZONE + r')?',
                    lambda m: protect(re.sub(BARE_CLOCK, lambda p: convert(p.group(), m[1]), m[2]) + ' UTC+8'), result)
    clock_range = '(' + BARE_CLOCK + r')(?:\s*(→|—|–|至)\s*(' + BARE_CLOCK + r'))?'

    def render(zone, start, separator, end):
        return protect(convert(start, zone) + (' {} {}'.format(separator, convert(end, zone)) if end else '') + ' UTC+8')

    result = re.sub(r'\b(' + ZONE + r')\s+' + clock_range + r'(?:\s+' + ZONE + r')?',
                    lambda m: render(m[1], m[2], m[3], m[4]), result)
    result = re.sub(clock_range + r'\s*(' + ZONE + r')\b', lambda m: render(m[4], m[1], m[2], m[3]), result)
    result = re.sub(r'\b' + ZONE + r'\s+(?=\x00OILTIME)', '', result)
    return re.sub(r'\x00OILTIME(\d+)\x00', lambda m: tokens[int(m[1])], result)


def utc8_record(value, prose=False):
    if isinstance(value, str):
        if parse_timestamp(value):
            return utc8_timestamp(value)
        return utc8_text(value) if prose else value
    if isinstance(value, list):
        return [utc8_record(item, prose) for item in value]
    if isinstance(value, dict):
        return {key: utc8_record(item, prose and not key.endswith(('_url', '_path', '_sha256')))
                for key, item in value.items()}
    return value


def normalize_news_record(record):
    result = utc8_record(record)
    meta = result.get('ingestion') or {}
    raw = meta.get('source_published_at')
    # This source clock has already been verified against published_at. Keep
    # unverified/date-only evidence untouched rather than inventing an offset.
    if meta.get('timezone_status') == 'verified_site_timezone' and isinstance(raw, str) and not parse_timestamp(raw):
        try:
            source = datetime.fromisoformat(raw)
            if source.tzinfo is None:
                source = source.replace(tzinfo=ZoneInfo(meta['source_timezone']))
                published = parse_timestamp(result.get('published_at'))
                if published and source == published:
                    meta['source_published_at'] = source.astimezone(UTC8).isoformat()
        except (ValueError, KeyError, TypeError):
            pass
    return result


def canonical_digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def download_document(value):
    """A transport projection; frozen files and their source digests stay intact."""
    result = utc8_record(deepcopy(value), prose=True)
    if isinstance(result, dict):
        result.pop('_export', None)
        result['_export'] = {
            'timezone': 'UTC+8', 'offset': '+08:00',
            'source_document_sha256': canonical_digest(value),
            'payload_sha256': canonical_digest(result),
            'integrity_scope': 'payload_sha256 covers this export without _export; existing hash fields identify the original source artifacts.',
        }
    return result
