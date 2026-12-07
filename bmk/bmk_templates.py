"""Environment-neutral BMK market questions and evaluator-only answers."""

from copy import deepcopy
import math

from front_end.timezones import utc8_record

TEMPLATE_VERSION = 'daily-market-env-slots-v2'


def _number(value):
    return '{:g}'.format(value) if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) else None


def market_text(case, bar, day):
    identity = ' · '.join(str(value) for value in (case.get('family'), case.get('contract_code'), day) if value)
    values = []
    for key, label in [('open', '开盘'), ('high', '最高'), ('low', '最低'), ('close', '收盘'), ('volume', '成交量')]:
        value = _number(bar.get(key))
        if value is not None:
            values.append('{} {}'.format(label, value))
    if not values:
        return '{} · 行情未记录'.format(identity)
    return '{}；{}{}。'.format(identity, '、'.join(values), ' ' + case['unit'] if case.get('unit') else '')


def question_template(case):
    bar = deepcopy(case.get('current_bar') or {})
    if bar.get('close') is None and case.get('current_price') is not None:
        bar['close'] = case['current_price']
    return '今日行情：{}\n截止时间：{{}}\n补充信息：{{}}\n要求输出：{{}}'.format(market_text(case, bar, case.get('input_date')))


def answer_text(case):
    actual = case.get('actual')
    if not isinstance(actual, dict):
        return '次日行情：待结算'
    return '次日行情：' + market_text(case, actual, actual.get('target_date') or case.get('actual_target_date') or case.get('target_date'))


def project_bmk_question(case):
    result = utc8_record(deepcopy(case))
    result['question'] = result['question_template'] = question_template(result)
    result['cutoff_time'] = {}
    result['supplemental_information'] = {}
    result['output_requirements'] = {}
    result['answer'] = answer_text(result)
    result['question_template_version'] = TEMPLATE_VERSION
    return result
