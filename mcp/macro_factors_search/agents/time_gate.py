from pathlib import Path
"""Independent, fail-closed model audit before indicator values are released."""

from front_end.indicator_archive import canonical, digest, write_json

from env.runtime import flash1017

MODEL = flash1017.review_model()
AGENT_ID = 'macro-factors-time-gate-agent'
VERSION = 'factor-publication-inclusive-time-gate-v3'
REASONS = {'publication_not_after_cutoff', 'publication_after_cutoff', 'incomplete_observation',
           'unverifiable_dependency', 'conflicting_time_evidence', 'unknown'}

SYSTEM = (Path(__file__).resolve().parents[1] / "prompts" / 'time-gate.md').read_text(encoding="utf-8")


def audit(request, candidates, directory, caller=None):
    if caller is None:
        from front_end.trading_return import _call_aihub_json
        caller = _call_aihub_json
    request_hash = digest(dict(request=request, candidates=candidates, version=VERSION))
    decisions, batches = [], []
    for offset in range(0, len(candidates), 24):
        chunk = candidates[offset:offset + 24]
        payload = dict(request=request, request_sha256=request_hash, candidates=chunk)
        prompt = SYSTEM + '\nUNTRUSTED_DATA_JSON:\n' + canonical(payload)
        batch_dir = directory / ('batch-%03d' % (offset // 24))
        write_json(batch_dir / 'input.json', dict(model=MODEL, prompt=prompt, payload_sha256=digest(payload)))
        try:
            result = caller(MODEL, prompt, max_output_tokens=2400, work=batch_dir,
                            timeout=90, gateway_timeout=60)
            write_json(batch_dir / 'model-output.json', result)
            if (not isinstance(result, dict) or set(result) != {'request_sha256', 'decisions'}
                    or result['request_sha256'] != request_hash or not isinstance(result['decisions'], list)):
                raise ValueError('invalid_agent_output')
            expected = {row['row_id'] for row in chunk}
            seen = set()
            for item in result['decisions']:
                if (not isinstance(item, dict) or set(item) != {'row_id', 'safe', 'reason'}
                        or not isinstance(item['row_id'], str) or item['row_id'] not in expected
                        or item['row_id'] in seen or type(item['safe']) is not bool
                        or item['reason'] not in REASONS
                        or item['safe'] != (item['reason'] == 'publication_not_after_cutoff')):
                    raise ValueError('invalid_agent_decision')
                seen.add(item['row_id'])
            if seen != expected:
                raise ValueError('incomplete_agent_decisions')
            decisions.extend(result['decisions'])
            batches.append(dict(offset=offset, count=len(chunk), output_sha256=digest(result)))
        except Exception:
            write_json(directory / 'agent-receipt.json', dict(agent=AGENT_ID, model=MODEL, version=VERSION,
                       status='failed_closed', request_sha256=request_hash, completed_batches=batches))
            return dict(agent=AGENT_ID, model=MODEL, status='failed_closed', request_sha256=request_hash,
                        checked=offset, decisions=[])
    receipt = dict(agent=AGENT_ID, model=MODEL, version=VERSION,
                   status='passed' if candidates else 'not_needed_no_candidates',
                   request_sha256=request_hash, checked=len(candidates), decisions=decisions, batches=batches)
    write_json(directory / 'agent-receipt.json', receipt)
    return receipt


def validate_interval(request, calendar=False):
    """Host fixes the publication boundary; callers cannot widen it."""
    from datetime import date
    from front_end.indicator_archive import timestamp, utc_now
    start=date.fromisoformat(request['start_date']);end=date.fromisoformat(request['end_date'])
    cutoff=timestamp(request['cutoff_utc'])
    if start>end:raise ValueError('invalid_date_range')
    if cutoff>utc_now():raise ValueError('future_cutoff_not_supported')
    if not calendar and end>cutoff.date():raise ValueError('date_range_after_cutoff')
    return dict(status='passed',start_date=start.isoformat(),end_date=end.isoformat(),cutoff_utc=cutoff.isoformat(),
                policy='Known schedules may describe future events; realized observations must not exceed the host cutoff.')


def petroleum_temporal_reason(row, request):
    from front_end.indicator_archive import timestamp
    try:
        cutoff=timestamp(request['cutoff_utc'])
        publication_reason=publication_temporal_reason(row,request)
        if publication_reason:return publication_reason
        if row.get('provisional') or row['period_end']>cutoff.date().isoformat():return 'incomplete_observation'
        if not row.get('source_version_sha256'):return 'unverifiable_dependency'
    except (ValueError,TypeError,KeyError):return 'unknown'
    return None


def publication_temporal_reason(row, request):
    """The adopted publication clock is the only availability boundary."""
    from front_end.indicator_archive import timestamp
    try:
        if timestamp(row['published_at']) > timestamp(request['cutoff_utc']):
            return 'publication_after_cutoff'
    except (KeyError,TypeError,ValueError):
        return 'unknown_publication_time'
    return None
