"""Stable public facade and routing to independent Env packages."""
from importlib import import_module
from copy import deepcopy
from .ids import *
from .env_v2 import service as _base


def normalize_environment_id(value):
    value = ENV_V1 if value is None else LEGACY_ENV_IDS.get(value, value)
    if value not in ENV_IDS:
        raise ValueError("环境不在 Env Server 可用目录中")
    return value


def module(environment_id=ENV_V1):
    return import_module('env.' + normalize_environment_id(environment_id).replace('-', '_') + '.service')


def environment_spec(environment_id=ENV_V1):
    return module(environment_id).environment_spec(normalize_environment_id(environment_id))


def environment_injection(environment_id=ENV_V1):
    return module(environment_id).environment_injection(normalize_environment_id(environment_id))


def enforce_model_input_policy(environment_id, instruction):
    return module(environment_id).enforce_model_input_policy(normalize_environment_id(environment_id), instruction)


def inject_bmk_question(case, environment_id=ENV_V1, supplemental=None, output_instruction=None):
    return module(environment_id).inject_bmk_question(case, normalize_environment_id(environment_id), supplemental, output_instruction)


def _inject_bmk_slots(case, environment_id=ENV_V1, supplemental=None, output_instruction=None):
    return module(environment_id)._inject_bmk_slots(case, normalize_environment_id(environment_id), supplemental, output_instruction)


def project_environment_question(case, environment_id=ENV_V1):
    return module(environment_id).project_environment_question(case, normalize_environment_id(environment_id))


def memory_agent_module(environment_id=ENV_V3):
    value = normalize_environment_id(environment_id)
    if value == ENV_V1:
        raise ValueError("Env v1 没有记忆泄漏检查 Agent")
    return import_module('env.' + value.replace('-', '_') + '.agents.memory_leakage')


def search_rubric_module(environment_id):
    value = normalize_environment_id(environment_id)
    if value not in SEARCH_RUBRIC_ENV_IDS:
        raise ValueError("此环境没有搜索 Rubric")
    return import_module('env.' + value.replace('-', '_') + '.rubrics')


def aggregate_metrics(environment_id, cases, questions, protocol):
    value = normalize_environment_id(environment_id)
    package = 'env.' + value.replace('-', '_')
    if value in V3_ENV_IDS:
        scorer = import_module(package + '.settlement')
        result = [dict(row, environment_id=value) for row in scorer.aggregate_v3(cases, questions)]
        if value in DIRECTION_ENV_IDS:
            result.extend(import_module(package + '.next_day').aggregate_directions(cases, questions))
        if value in SEARCH_RUBRIC_ENV_IDS:
            result.extend(import_module(package + '.search_scoring').aggregate_search(cases, questions))
        if value == ENV_V9:
            result.extend(import_module(package + '.agents.data_eval').aggregate_data_gaps(cases, questions))
        return result
    if value == ENV_V2:
        return module(value).aggregate_trade_metrics(cases, questions)
    return import_module(package + '.prediction').aggregate_metrics(cases, questions, protocol)

_bmk_cutoff = import_module("env.env_v2.service")._bmk_cutoff
_structured_output = import_module("env.env_v2.service")._structured_output
_finite_number = import_module("env.env_v2.service")._finite_number
extract_trade_decision = import_module("env.env_v2.service").extract_trade_decision
extract_v3_signal = import_module("env.env_v3.service").extract_v3_signal
extract_v7_signal = import_module("env.env_v7.service").extract_v7_signal
extract_v8_signal = import_module("env.env_v8.service").extract_v8_signal
extract_v9_signal = import_module("env.env_v9.service").extract_v9_signal
_bar_number = import_module("env.env_v2.service")._bar_number
_date_key = import_module("env.env_v2.service")._date_key
_decision_for = import_module("env.env_v2.service")._decision_for
simulate_trading = import_module("env.env_v2.service").simulate_trading
evaluate_trade_case = import_module("env.env_v2.service").evaluate_trade_case
aggregate_trade_metrics = import_module("env.env_v2.service").aggregate_trade_metrics
TRADING_RULES = _base.TRADING_RULES
TRADING_DECISION_FIELDS = _base.TRADING_DECISION_FIELDS
TRADING_RULES_V3 = import_module("env.env_v3.settlement").RULES
NEWS_DATA_GROUNDING_PROMPT = (import_module("env.env_v4.service").ROOT / "prompts" / 'news-data-grounding.md').read_text()
NON_INDICATOR_INFORMATION_PROMPT = (import_module("env.env_v5.service").ROOT / "prompts" / 'non-indicator-information.md').read_text()
NEXT_DAY_DIRECTION_PROMPT = (import_module("env.env_v7.service").ROOT / "prompts" / 'next-day-direction.md').read_text()

def macro_news_instruction():
    return (module(ENV_V6).ROOT / "prompts/macro-news-acquisition.md").read_text()

ENVIRONMENT_SPECS = {value: module(value)._raw_spec() for value in ENV_IDS}
