"""Fail-closed interval checks and independent audit of contract bars."""

from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from front_end.indicator_archive import canonical, digest, timestamp, utc_now, write_json

from env.runtime import flash1017

MODEL = flash1017.review_model()
AGENT_ID = 'indicator-search-time-gate-agent'
VERSION = 'contract-indicator-time-gate-v1'
SAFE_REASON = 'completed_historical_bar'
REASONS = {SAFE_REASON, 'incomplete_observation', 'conflicting_time_evidence',
           'unverifiable_dependency', 'outside_requested_interval', 'unknown'}
SYSTEM = (Path(__file__).resolve().parents[1] / 'prompts/time-gate.md').read_text(encoding='utf-8')


def validate_interval(request, timezone_name, max_cutoff=None):
    """Run before accessing a source; an agent cannot relax these boundaries."""
    start, end = date.fromisoformat(request['start_date']), date.fromisoformat(request['end_date'])
    cutoff = timestamp(request['cutoff_utc'])
    if start > end:
        raise ValueError('invalid_date_range')
    if cutoff > utc_now():
        raise ValueError('future_cutoff_not_supported')
    if max_cutoff is not None and cutoff > timestamp(max_cutoff):
        raise ValueError('host_cutoff_exceeded')
    if end > cutoff.astimezone(ZoneInfo(timezone_name)).date():
        raise ValueError('date_range_after_cutoff')
    return dict(agent=AGENT_ID, status='passed', cutoff_utc=cutoff.isoformat(),
                start_date=start.isoformat(), end_date=end.isoformat(), timezone=timezone_name)


def completion_bound(row, period, timezone_name):
    """Use conservative bar completion bounds, never a daily midnight anchor.

    Hourly timestamps may label either endpoint: waiting one full extra hour
    covers both conventions. Daily/weekly/monthly bars wait until the end of
    their entire exchange-local civil period. These are bounds, not claims of
    verified vendor aggregation times or final exchange settlement.
    """
    day = date.fromisoformat(row['trading_date'])
    end_day = day
    if period == '1h':
        value = row['time']
        if type(value) not in (int, float):
            raise ValueError('invalid_bar_time')
        beginning = datetime.fromtimestamp(value / 1000, timezone.utc)
        if beginning.astimezone(ZoneInfo(timezone_name)).date() != day:
            raise ValueError('conflicting_bar_time')
        return beginning + timedelta(hours=1), end_day
    if period == '1w':
        end_day = day + timedelta(days=6 - day.weekday())
    elif period == '1M':
        following = date(day.year + (day.month == 12), day.month % 12 + 1, 1)
        end_day = following - timedelta(days=1)
    elif period != '1d':
        raise ValueError('invalid_period')
    return datetime.combine(end_day + timedelta(days=1), time.min, ZoneInfo(timezone_name)).astimezone(timezone.utc), end_day


def temporal_reason(row, request, fetched_at, timezone_name):
    try:
        bound, end_day = completion_bound(row, request['period'], timezone_name)
        if not request['start_date'] <= row['trading_date'] <= end_day.isoformat() <= request['end_date']:
            return 'outside_requested_interval', None
        if row.get('provisional') is True or row.get('is_complete') is False:
            return 'incomplete_observation', None
        if bound >= timestamp(request['cutoff_utc']) or bound > timestamp(fetched_at):
            return 'incomplete_observation', None
        for key in ('available_at', 'published_at'):
            if row.get(key) is not None and (timestamp(row[key]) >= timestamp(request['cutoff_utc'])
                                           or timestamp(row[key]) > timestamp(fetched_at)):
                return 'conflicting_time_evidence', None
        return None, bound.isoformat()
    except (ValueError, TypeError, KeyError, OverflowError, OSError):
        return 'unverifiable_dependency', None


def audit(request, candidates, directory, caller=None):
    """Audit only selected safe candidates, binding every decision to this call."""
    binding = digest(dict(request=request, candidates=candidates, version=VERSION))
    receipt = dict(agent=AGENT_ID, model=MODEL, version=VERSION, request_sha256=binding,
                   status='not_needed_no_candidates', checked=0, decisions=[])
    if candidates and caller is None:
        from front_end.trading_return import _call_aihub_json
        caller = _call_aihub_json
    try:
        for offset in range(0, len(candidates), 24):
            chunk = candidates[offset:offset + 24]
            payload = dict(request=request, request_sha256=binding, candidates=chunk)
            work = directory / ('batch-%03d' % (offset // 24))
            write_json(work / 'input.json', payload)
            result = caller(MODEL, SYSTEM + '\nUNTRUSTED_DATA_JSON:\n' + canonical(payload),
                            max_output_tokens=2400, work=work, timeout=90, gateway_timeout=60)
            write_json(work / 'model-output.json', result)
            if (not isinstance(result, dict) or set(result) != {'request_sha256', 'decisions'}
                    or result['request_sha256'] != binding or not isinstance(result['decisions'], list)):
                raise ValueError('invalid_agent_output')
            expected, seen = {row['row_id'] for row in chunk}, set()
            for decision in result['decisions']:
                if (not isinstance(decision, dict) or set(decision) != {'row_id', 'safe', 'reason'}
                        or not isinstance(decision['row_id'], str) or decision['row_id'] not in expected
                        or decision['row_id'] in seen or type(decision['safe']) is not bool
                        or not isinstance(decision['reason'], str) or decision['reason'] not in REASONS
                        or decision['safe'] != (decision['reason'] == SAFE_REASON)):
                    raise ValueError('invalid_agent_decision')
                seen.add(decision['row_id'])
            if seen != expected:
                raise ValueError('incomplete_agent_decisions')
            receipt['decisions'].extend(result['decisions'])
            receipt['checked'] += len(chunk)
        if candidates:
            receipt['status'] = 'passed'
    except Exception:
        receipt.update(status='failed_closed', decisions=[])
    write_json(directory / 'agent-receipt.json', receipt)
    return receipt
