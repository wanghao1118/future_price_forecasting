"""Env v5 trade settlement plus an independent next-day direction evaluation."""

from collections import defaultdict
from decimal import Decimal, InvalidOperation
import math

from .service import ENV_V7, extract_v7_signal
from .settlement import evaluate_v3, market_for


def _price(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        number = Decimal(str(value))
    except InvalidOperation:
        return None
    return number if number.is_finite() and math.isfinite(float(number)) else None


def evaluate_direction(decision, question, actual):
    current = _price(question.get('current_price'))
    close = _price(actual.get('close'))
    result = dict(basis='target_close_vs_input_close', predicted=decision['next_day_direction'],
                  input_date=question.get('input_date'), target_date=question.get('target_date'))
    if current is None or close is None:
        return dict(result, status='pending', actual=None, correct=None,
                    reason='缺少有效的当前收盘价或目标交易日真实收盘价')
    direction = 'up' if close > current else 'down' if close < current else 'flat'
    return dict(result, status='graded', actual=direction, correct=decision['next_day_direction'] == direction,
                current_close=float(current), target_close=float(close))


def evaluate_v7(output, question, actual, account_state=None):
    decision = extract_v7_signal(output)
    score = evaluate_v3(decision, question, actual, account_state)
    # evaluate_v3 normalizes its own legacy trade signal. Retain both original
    # locked fields here, independently of whether trade settlement is pending.
    direction = evaluate_direction(decision, question, actual)
    score.update(predicted=decision, direction_evaluation=direction,
                 direction_correct=direction['correct'], actual_next_day_direction=direction['actual'])
    return score


def aggregate_directions(cases, questions):
    """One observation per question; the four trade paths do not multiply it."""
    rows = {row['case_id']: row for row in cases}
    expected = defaultdict(dict)
    for question in questions:
        expected[market_for(question)][question['case_id']] = question
    metrics = []
    for family, selected in sorted(expected.items()):
        graded = []
        for case_id in selected:
            row = rows.get(case_id, {})
            grade = row.get('direction_evaluation') or {}
            if (row.get('status') in ('success', 'predicted_pending') and grade.get('status') == 'graded'
                    and type(grade.get('correct')) is bool):
                graded.append(grade)
        count = len(graded)
        total = len(selected)
        correct = sum(grade['correct'] for grade in graded)
        failed = sum(rows.get(case_id, {}).get('status') == 'failed' for case_id in selected)
        metrics.append(dict(metric='next_day_direction', environment_id=ENV_V7, family=family,
                            scope='family',
                            basis='target_close_vs_input_close', direction_accuracy=correct / count if count else None,
                            correct=correct, count=count, graded=count, total=total, failed=failed,
                            pending=total - count - failed, coverage=count / total if total else 0,
                            eligible_for_ranking=count == total))
    if metrics:
        count = sum(row['count'] for row in metrics)
        correct = sum(row['correct'] for row in metrics)
        total = sum(row['total'] for row in metrics)
        metrics.append(dict(metric='next_day_direction', environment_id=ENV_V7, family='ALL', scope='overall',
                            basis='target_close_vs_input_close', direction_accuracy=correct / count if count else None,
                            correct=correct, count=count, graded=count, total=total,
                            failed=sum(row['failed'] for row in metrics),
                            pending=sum(row['pending'] for row in metrics), coverage=count / total if total else 0,
                            eligible_for_ranking=count == total))
    return metrics
