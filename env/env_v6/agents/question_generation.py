from copy import deepcopy
from .contract import workflow_version
from .evaluation import EvaluationAgent

class QuestionGenerationAgent:
    def __init__(self, environment_id):
        from ..service import normalize_environment_id
        self.environment_id = normalize_environment_id(environment_id)

    def generate(self, question, supplemental=None, output_instruction=None):
        from ..service import TRADING_ENV_IDS, _inject_bmk_slots
        information = deepcopy(supplemental or {})
        if self.environment_id in TRADING_ENV_IDS:
            if 'account_state' not in information:
                information.update(EvaluationAgent(self.environment_id).trading_context(question))
            state = information['account_state']
            if state.get('settled_through') and state['settled_through'] > question['input_date']:
                raise ValueError('账户快照包含未来结算结果')
        result = _inject_bmk_slots(question, self.environment_id, information, output_instruction)
        result['question_generation'] = {'agent_id': 'question-generation-agent', 'workflow_version': workflow_version(self.environment_id),
                                         'account_dependency': information.get('account_dependency')}
        return result
