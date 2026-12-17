"""Env roles, public examples, and the settled-account handoff between agents.

Question generation and settlement use host-controlled templates and math.
Trading environments additionally review public analysis with an independent model call.
"""

from copy import deepcopy

WORKFLOW_VERSION = 'question-generation-and-evaluation-v1'
V3_WORKFLOW_VERSION = 'question-generation-evaluation-memory-leakage-v2'
V2_WORKFLOW_VERSION = 'v2-question-generation-evaluation-memory-leakage-v1'
V7_WORKFLOW_VERSION = 'v7-question-generation-trading-direction-evaluation-memory-leakage-v1'


from importlib import import_module
from .registry import ENV_IDS, LEGACY_ENV_IDS, normalize_environment_id


def _agents(environment_id):
    return 'env.' + normalize_environment_id(environment_id).replace('-', '_') + '.agents'


def workflow_version(environment_id):
    environment_id = LEGACY_ENV_IDS.get(environment_id, environment_id)
    if environment_id not in ENV_IDS:
        return WORKFLOW_VERSION
    return import_module(_agents(environment_id) + '.contract').workflow_version(environment_id)


def agent_contract(spec):
    return import_module(_agents(spec['id']) + '.contract').agent_contract(spec)


class EvaluationAgent:
    def __init__(self, environment_id):
        self.environment_id = normalize_environment_id(environment_id)
        self._agent = import_module(_agents(self.environment_id) + '.evaluation').EvaluationAgent(self.environment_id)

    def evaluate(self, output, question, actual, initial_capital=None, account_state=None):
        return self._agent.evaluate(output, question, actual, initial_capital, account_state)

    def trading_context(self, question, history=()):
        return self._agent.trading_context(question, history)

    def evaluate_search(self, question, trace, directory, bundle, *, record=None, caller=None):
        return self._agent.evaluate_search(question, trace, directory, bundle, record=record, caller=caller)


class QuestionGenerationAgent:
    def __init__(self, environment_id):
        self.environment_id = normalize_environment_id(environment_id)
        self._agent = import_module(_agents(self.environment_id) + '.question_generation').QuestionGenerationAgent(self.environment_id)

    def generate(self, question, supplemental=None, output_instruction=None):
        return self._agent.generate(question, supplemental, output_instruction)


def question_examples(environment_id):
    value = normalize_environment_id(environment_id)
    return import_module('env.' + value.replace('-', '_') + '.examples').question_examples(value)
