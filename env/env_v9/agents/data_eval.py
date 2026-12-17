"""Strategy-grounded data gaps in a single, completed model-visible trace."""

from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from pathlib import Path
import unicodedata
from zoneinfo import ZoneInfo

from env.runtime.experiment_market_data import DataError, validate_query
from front_end.indicator_archive import canonical, digest, timestamp, write_json
from mcp.time_gate_agent.local import LocalTimeGate
from ..search_scoring import MAX_INPUT_CHARACTERS, MODEL, _default_caller
from ..settlement import market_for
from .memory_leakage import TABLE_EXPLANATION, _flatten_row, transport_input

AGENT_ID = 'data-eval-agent'
PROTOCOL = 'env-v9-data-evaluation-v1'
PROMPT = (Path(__file__).resolve().parents[1] / 'prompts/data-eval.md').read_text()
GAP_FIELDS = {'name', 'strategy_quote', 'intent_id', 'intent_quote', 'as_of_utc', 'time_basis', 'reason'}


def _cutoff(question, material, trace):
    """Never infer a deadline from a model query or a benchmark target date."""
    if question.get('retrieval_time_policy'):
        boundary = LocalTimeGate.retrieval_boundary(question)
        if not boundary.get('allowed'):
            raise ValueError('invalid_host_time_gate')
        value = boundary['cutoff_utc']
    else:
        value = (question.get('cutoff_utc') or (question.get('time_windows') or {}).get('information_cutoff_utc')
                 or (material.get('retrieval_boundary') or {}).get('cutoff_utc'))
    cutoff = timestamp(value)
    for source in (material.get('retrieval_boundary') or {}, trace):
        if source.get('cutoff_utc') and timestamp(source['cutoff_utc']) != cutoff:
            raise ValueError('trace_cutoff_mismatch')
    return value


def _eligible(call, response, cutoff):
    """Exclude invalid requests before the semantic release-time review."""
    code = ' '.join(str(response.get(k, '')) for k in ('reason', 'error_code', 'code')).lower()
    if any(reason in code for reason in (
            'invalid_arguments', 'invalid_date', 'future_', 'after_cutoff', 'cutoff_mismatch',
            'cutoff_exceeded', 'exceeds_host_cutoff', 'before_history_start', 'reversed_time_range',
            'query_not_before_cutoff', 'describe_required', 'historical_end_required')):
        return False
    args = call['arguments']
    try:
        if call['tool'] in ('findesk_query', 'tushare_query'):
            validate_query(args, cutoff.isoformat())
        for key in ('start_time', 'end_time', 'data_cutoff', 'cutoff_utc'):
            if args.get(key) and timestamp(args[key]) > cutoff:
                return False
        if args.get('start_time') and args.get('end_time') and timestamp(args['start_time']) > timestamp(args['end_time']):
            return False
        # Macro News dates are Shanghai civil dates. Contract bars use the
        # exchange timezone enforced by their own gate.
        interval = response.get('interval')
        zone = interval.get('timezone') if call['tool'] == 'indicator_search' and isinstance(interval, dict) else None
        if call['tool'] == 'macro_news_search':
            zone = 'Asia/Shanghai'
        day = cutoff.astimezone(ZoneInfo(zone)).date() if zone else cutoff.date()
        if args.get('start_date') and args.get('end_date') and args['start_date'] > args['end_date']:
            return False
        if call['tool'] != 'indicator_search' or zone:
            for key in ('start_date', 'end_date'):
                if args.get(key) and date.fromisoformat(args[key]) > day:
                    return False
    except (DataError, ValueError, TypeError, KeyError):
        return False
    return True


def _compact_result(response):
    """Preserve row order even when nullable observation metadata changes shape."""
    rows = response.get('rows')
    if not isinstance(rows, list) or len(rows) < 2 or not all(isinstance(row, dict) for row in rows):
        return response
    groups = defaultdict(list)
    for index, row in enumerate(rows):
        groups[tuple(_flatten_row(row))].append((index, row))
    batches = [dict(indices=[i for i, _ in group], rows=[row for _, row in group]) for group in groups.values()]
    tables = transport_input({'indicator_results': batches})['indicator_results']
    compact = tables[0]['rows'] if len(tables) == 1 else {'groups': tables}
    return dict(response, rows=compact) if len(canonical(compact)) < len(canonical(rows)) else response


def _interactions(trace, cutoff):
    """Pair both AIHub and Codex calls with their own receipts, including misses."""
    pending, events = {}, []
    counts = Counter()
    for index, event in enumerate(trace['conversation'], 1):
        kind = event['type']
        event_id = f'T{index:04d}'
        if kind in ('tool_call', 'tool_result'):
            tool = event['tool']
            key = (tool, event.get('tool_call_id') or event.get('event_id') or event.get('request'))
            if kind == 'tool_call':
                if key in pending or not isinstance(event.get('arguments'), dict):
                    raise ValueError('invalid_trace_call')
                call = dict(id=event_id, tool=tool, arguments=event['arguments'])
                pending[key] = call
                events.append(call)
            else:
                call = pending.pop(key, None)
                response = event.get('result')
                if call is None or not isinstance(response, dict):
                    raise ValueError('unbound_trace_result')
                counts[tool] += 1
                call.update(result=_compact_result(response), eligible=_eligible(call, response, cutoff))
        elif kind in ('visible_reasoning_summary', 'assistant_message', 'public_analysis', 'final_answer'):
            content = event.get('text') or event.get('result')
            if content:
                events.append(dict(id=event_id, type=kind, text=content))
    for tool, field in (('search_news', 'search_call_count'), ('search_indicators', 'indicator_call_count'),
                        ('macro_news_search', 'macro_news_call_count'), ('macro_factors_search', 'macro_indicator_call_count')):
        if counts[tool] < trace.get(field, 0):
            raise ValueError('missing_trace_calls')
    market_calls = sum(n for name, n in counts.items() if name.startswith(('findesk_', 'tushare_')))
    if (market_calls < trace.get('market_data_call_count', 0) or
            counts['list_indicator_contracts'] + counts['indicator_search'] < trace.get('contract_indicator_call_count', 0)):
        raise ValueError('missing_trace_calls')
    if pending:
        raise ValueError('incomplete_trace_tool_results')
    if trace.get('public_analysis') and not any(e.get('type') == 'public_analysis' for e in events):
        events.append(dict(id='analysis', type='public_analysis', text=trace['public_analysis']))
    return events


def build_input(question, material, trace, strategy):
    cutoff = _cutoff(question, material, trace)
    inputs = material.get('question') or question
    if inputs.get('case_id') != question['case_id'] or trace.get('case_id', question['case_id']) != question['case_id']:
        raise ValueError('data_eval_case_mismatch')
    known = {k: inputs[k] for k in ('case_id', 'family', 'contract_code', 'input_date', 'target_date',
             'current_price', 'current_bar', 'unit', 'exchange_timezone', 'time_windows', 'question') if k in inputs}
    events = _interactions(trace, timestamp(cutoff))
    return dict(protocol=PROTOCOL, case_id=question['case_id'], cutoff_utc=cutoff, strategy_document=strategy,
                known_inputs=known, interactions=events)


def _key(name):
    return ''.join(unicodedata.normalize('NFKC', name).casefold().split()).removesuffix('数据')


def _quoted(quote, source):
    if isinstance(source, dict):
        return any(_quoted(quote, value) for value in source.values())
    if isinstance(source, list):
        return any(_quoted(quote, value) for value in source)
    return isinstance(source, str) and quote in source


def validate_result(result, payload):
    if (not isinstance(result, dict) or set(result) != {'request_sha256', 'gaps'}
            or result['request_sha256'] != digest(payload) or not isinstance(result['gaps'], list)):
        raise ValueError('invalid_data_eval_response_or_request_hash')
    events = {row['id']: row for row in payload['interactions']}
    gaps = {}
    for gap in result['gaps']:
        if (not isinstance(gap, dict) or set(gap) != GAP_FIELDS
                or not all(isinstance(value, str) and value.strip() for value in gap.values())):
            raise ValueError('invalid_data_gap_fields')
        name = gap['name'].strip()
        if (not _key(name) or len(name) > 160 or name not in gap['strategy_quote']
                or gap['strategy_quote'] not in payload['strategy_document']):
            raise ValueError('data_gap_not_in_strategy')
        event = events.get(gap['intent_id'])
        if not event or not event.get('eligible', True):
            raise ValueError('ineligible_data_gap_intent')
        source = event.get('arguments', event.get('text'))
        if not _quoted(gap['intent_quote'], source):
            raise ValueError('intent_quote_not_in_request_or_model_text')
        if timestamp(gap['as_of_utc']) > timestamp(payload['cutoff_utc']):
            raise ValueError('data_gap_after_cutoff')
        gaps.setdefault(_key(name), dict(gap, name=name))
    return list(gaps.values())


class DataEvalAgent:
    def __init__(self, caller=None):
        self.caller = caller or _default_caller

    def evaluate(self, question, material, trace, directory, *, record=None):
        directory = Path(directory)
        record = record or {}
        experiment = material.get('experiment') or {}
        strategy = experiment.get('strategy_document')
        report = dict(agent_id=AGENT_ID, protocol=PROTOCOL, model=MODEL, case_id=question['case_id'],
                      checked_at=datetime.now(timezone.utc).isoformat(), gap_count=None, gaps=[])
        if not experiment.get('strategy_enabled', True) or not isinstance(strategy, str) or not strategy.strip():
            report.update(status='not_applicable', reason='no_strategy', comment='未传入策略，跳过数据缺口评估。')
        elif (not isinstance(trace.get('conversation'), list) or not trace['conversation']
              or trace.get('conversation_available') is False or trace.get('validation_errors')
              or trace.get('status') == 'failed'):
            report.update(status='not_available', reason='incomplete_trace', comment='轨迹缺失或未通过校验，无法评估数据缺口。')
        else:
            try:
                payload = build_input(question, material, trace, strategy)
                if not payload['interactions']:
                    raise ValueError('no_model_interactions')
                request_hash = digest(payload)
                report.update(request_sha256=request_hash, cutoff_utc=payload['cutoff_utc'],
                              strategy_sha256=digest(strategy), trace_sha256=digest(trace),
                              input_sha256=record.get('input_sha256'), prediction_lock_sha256=record.get('prediction_lock_sha256'))
                write_json(directory / 'input.json', dict(request_sha256=request_hash, payload=payload))
                wire = canonical(payload)
                if len(wire) > MAX_INPUT_CHARACTERS:
                    raise ValueError('data_eval_input_too_large')
                feedback = ''
                for attempt in range(2):
                    prompt = (PROMPT + TABLE_EXPLANATION + '如有 groups，各组 indices 为原始行号，从 0 开始。'
                              + feedback + '\nREQUEST_SHA256: ' + request_hash
                              + '\nUNTRUSTED_DATA_JSON:\n' + wire)
                    work = directory / f'review-{attempt:02d}'
                    work.mkdir(parents=True, exist_ok=True)
                    result = self.caller(MODEL, prompt, work=work, max_output_tokens=6500)
                    write_json(work / 'model-output.json', result)
                    try:
                        gaps = validate_result(result, payload)
                        break
                    except ValueError as error:
                        if attempt:
                            raise
                        feedback = '\n上次输出未通过校验，请根据原始材料重新检查全部缺口。校验错误为 ' + str(error)
                names = '、'.join(item['name'] for item in gaps) or '无'
                report.update(status='graded', gap_count=len(gaps), gaps=gaps,
                              comment=f'数据缺口 {len(gaps)} 项，缺口数据：{names}。')
            except Exception as error:
                report.update(status='failed', reason=type(error).__name__, message=str(error)[:300],
                              comment='数据缺口评估失败，未计入平均值。')
        write_json(directory / 'result.json', report)
        return report


def aggregate_data_gaps(cases, questions):
    """One observation per case, including graded zeroes, across trade paths."""
    records = {row['case_id']: row.get('data_evaluation') or {} for row in cases}
    groups = defaultdict(dict)
    for question in questions:
        case_id = question['case_id']
        groups[market_for(question)][case_id] = records.get(case_id, {})
    if not groups:
        return []
    groups['ALL'] = {k: v for group in groups.values() for k, v in group.items()}
    metrics = []
    for family, selected in groups.items():
        statuses = Counter(row.get('status') for row in selected.values())
        frequencies, names = Counter(), {}
        for row in selected.values():
            if row.get('status') != 'graded':
                continue
            keys = set()
            for item in row['gaps']:
                key = _key(item['name'])
                names.setdefault(key, item['name'])
                keys.add(key)
            frequencies.update(keys)
        count, total = statuses['graded'], len(selected)
        ordered = sorted(frequencies, key=lambda key: (-frequencies[key], key))
        items = [{'name': names[key], 'count': frequencies[key]} for key in ordered]
        summary = '；'.join(f"{item['name'].removesuffix('数据')}数据：缺少{item['count']}次" for item in items)
        gap_sum = sum(frequencies.values())
        metrics.append(dict(metric='data_gap', environment_id='env-v9', family=family,
                            scope='overall' if family == 'ALL' else 'family',
                            average_gap_count=gap_sum / count if count else None, gap_sum=gap_sum if count else None,
                            frequencies=items, summary=summary or ('无数据缺口' if count else '暂无有效评估'),
                            count=count, total=total, coverage=count / total, failed=statuses['failed'],
                            unavailable=statuses['not_available'], skipped=statuses['not_applicable'],
                            pending=statuses[None]))
    return metrics
