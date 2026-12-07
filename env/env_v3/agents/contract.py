"""Role descriptions and prompts owned by env-v3."""
from copy import deepcopy
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
ENVIRONMENT_ID = 'env-v3'

def workflow_version(environment_id):
    if environment_id != ENVIRONMENT_ID:
        raise ValueError("环境与 Agent 目录不一致")
    return json.loads((ROOT / 'agents/contract.json').read_text())['agent_workflow_version']

def agent_contract(spec):
    workflow_version(spec['id'])
    contract = json.loads((ROOT / 'agents/contract.json').read_text())
    for index, agent in enumerate(contract['agents']):
        if agent['role'] == 'memory_leakage_check':
            from .memory_leakage import agent_spec
            contract['agents'][index] = agent_spec()
        else:
            agent['prompt'] = (ROOT / agent.pop('prompt_file')).read_text()
    return contract
