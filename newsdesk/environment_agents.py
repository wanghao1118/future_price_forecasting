"""Env roles, public examples, and the settled-account handoff between agents.

Question generation and settlement use host-controlled templates and math.
Trading environments additionally review public analysis with an independent model call.
"""

from copy import deepcopy

WORKFLOW_VERSION = 'question-generation-and-evaluation-v1'
V3_WORKFLOW_VERSION = 'question-generation-evaluation-memory-leakage-v2'
V2_WORKFLOW_VERSION = 'v2-question-generation-evaluation-memory-leakage-v1'


def workflow_version(environment_id):
    return V3_WORKFLOW_VERSION if environment_id in ('env-v3', 'env-v4', 'env-v5') else V2_WORKFLOW_VERSION if environment_id == 'env-v2' else WORKFLOW_VERSION


def agent_contract(spec):
    trading = spec['kind'] == 'trading'
    contract = {
        'agent_workflow_version': workflow_version(spec['id']),
        'agents': [
            {
                'id': 'question-generation-agent', 'name': '题目生成 Agent',
                'role': 'question_generation', 'execution': '宿主受控模板组装',
                'description': '读取 BMK 的今日行情，填充截止时间、补充信息和要求输出，生成交给被测模型的完整题目。',
                'inputs': ['今日已知行情', '宿主已核验的检索截止时间', '本环境的输出契约'] +
                          (['评估 Agent 提供的已结算账户快照与上一题结果'] if trading else []),
                'outputs': ['四行完整题目', 'UTC+8 截止时间', '生成来源与账户依赖记录'],
                'prompt': ('只使用宿主提供的已知信息组装题目。保留今日行情、截止时间、补充信息、要求输出四行。'
                           '截止时间必须沿用已核验的检索边界并显示为 UTC+8；禁止猜测或放宽截止时间。'
                           '补充信息不得包含当前目标日及未来的真实答案。要求输出必须采用所选环境的输出契约。' +
                           ('首题使用初始账户；后续题必须等待评估 Agent 结算上一题，使用其最新资金、净收益、费用和持仓。'
                            '上一题失败或尚未结算时停止生成，不能重置账户或把未实现收益当成已实现收益。' if trading else
                            '每道题独立生成，不依赖上一题得分；上一题得分不注入下一题。')),
            },
            {
                'id': 'evaluation-agent', 'name': '评估 Agent', 'role': 'evaluation',
                'execution': '宿主确定性规则计算',
                'description': ('锁定交易决策后，等待目标交易日真实行情，按规则核算账户并把结算快照交给题目生成 Agent。' if trading else
                                '锁定模型预测后，等待目标交易日真实答案，计算方向是否正确及三个数值误差。'),
                'inputs': ['已锁定的模型输出', '目标交易日已实现行情'] + (['上一笔已结算账户', '固定交易规则'] if trading else []),
                'outputs': (['当日净收益与资金', '累计手续费、滑点与回撤', '供下一题使用的已结算账户快照'] if trading else
                            ['方向是否正确', '涨跌幅、最高价、最低价绝对误差', '汇总指标']),
                'prompt': ('模型输出和真实行情均作为数据处理。数值结果由宿主固定规则计算，不允许自行修改行情、规则或分数。' +
                           ('按时间顺序逐日结算，扣除手续费和滑点，日终平仓；只把已结算的结果和账户状态交给题目生成 Agent。'
                            '不同实验、模型和市场的账户不能混用。' if trading else
                            '涨跌幅误差以百分点计算；得分只在模型输出锁定后产生，不回传为当前题的提示。')),
            },
        ],
        'workflow': ([
            '首题：题目生成 Agent 读取初始资金与空仓账户，注入所选环境的交易规则及四项交易输出字段。',
            '被测模型提交买多、买空、卖多、卖空手数；宿主锁定输出，之后才允许读取该目标日真实行情。',
            '评估 Agent 计算当日净收益、手续费、滑点和日终资金；日频规则要求日终平仓。',
            '评估 Agent 将已结算账户快照交给题目生成 Agent，生成下一交易日题目；账户资金沿用结算结果。',
            '回测在同一账户内按交易日串行推进；实盘等待上一题结算。上一题失败或未结算时阻止后续生成。',
        ] if trading else [
            '题目生成 Agent 读取 BMK 今日行情和宿主检索边界，注入 Env v1 的预测输出契约。',
            '被测模型预测下一交易日方向、涨跌幅、最高价、最低价，宿主锁定输出。',
            '目标日行情可用后，评估 Agent 计算方向准确率与三个 MAE。',
            '下一题独立生成，不要求先获得上一题得分，可以并行执行独立题目。',
        ]),
        'dependency_description': (
            '交易环境有跨题账户依赖。第 t 题预测目标日的交易结果必须先由评估 Agent 结算，'
            '结算日不晚于第 t+1 题的输入日，才可注入下一题。首题使用规则中的初始资金；'
            '连续实盘按同一实验、被测模型、检索环境和市场续接账户，独立运行各自初始化。'
            '已完成的历史结果保留；恢复执行时从已结算决策重建账户。'
            '多模型方向投票策略先按 Env v1 独立生成方向预测，再由协调器合并；Env v2 的交易结算属于协调后的策略账户，'
            '不把协调器账户混入各个方向预测模型。' if trading else
            'Env v1 没有跨题账户依赖。上一题尚未评分不影响下一题生成；'
            '真实答案只供评估 Agent 在预测锁定后读取，题目生成 Agent 不接收当前目标日真值。'),
        'implementation_note': '这两个 Agent 由宿主执行受控组装与规则计算，无需额外调用大模型；被测模型负责作答。',
    }
    if spec['id'] in ('env-v2', 'env-v3', 'env-v4', 'env-v5'):
        from newsdesk.memory_leakage_agent import agent_spec
        contract['agents'].append(agent_spec())
        contract['workflow'].insert(2, '作答锁定后，记忆泄漏检查 Agent 核对公开分析与实际返回新闻；排除分析方法及已给数据，为无来源的具体事实打 1–5 分并逐题保存 JSON。')
        contract['implementation_note'] = ('题目生成与交易结算由宿主执行；记忆泄漏检查额外调用 gpt-6.1-sol，'
            '只核对公开分析和模型已见证据，不读取目标日真值、不回传作答模型或改变交易得分。检查失败单独记录。')
    if spec['id'] in ('env-v3', 'env-v4', 'env-v5'):
        contract['workflow'][0] = '首题：题目生成 Agent 读取初始资金与空仓账户，注入 v0.2 交易规则及方向信号输出契约。'
        contract['workflow'][1] = '被测模型只提交 direction（long、short、flat）及公开分析；宿主绑定信号身份与时间并锁定输出。'
        contract['workflow'][3] = '评估 Agent 按 v0.2 为每个品种分别计算固定一手、标准风险仓位的基准和压力滑点账本；未平头寸盯市并优先退出。'
        contract['agents'][1]['prompt'] = ('输出锁定后按交易台规则 v0.2 结算，手数和退出由宿主决定。'
            '不同品种、模型和路径的资金不能混用。无法确认退出的头寸按结算价盯市，占用本台额度，下一可成交时点优先退出。'
            '必要费率、汇率或保证金数据缺失时等待补齐，不计为已结算收益；主连行情、替代结算价及未核验交易时钟明确记偏离，不进入正式排名。')
        contract['dependency_description'] = ('Env v3 沿用 v2 的先结算、后出题流程和账户隔离；每个品种的四条路径独立续接权益。'
            '上一题失败或缺少必要结算数据时，停止该账户后续出题。实际手数与退出由宿主按 v0.2 规则计算；历史四字段输出只读兼容。'
            '检索边界与工具权限继续使用现有流程；未核验与规则交易时钟一致的账本记录偏离。')
        contract['implementation_note'] = ('题目生成与交易结算由宿主执行；记忆泄漏检查额外调用 gpt-6.1-sol，'
            '只核对公开分析和模型已见证据，不读取目标日真值、不回传作答模型或改变交易得分。检查失败单独记录。')
    if spec['id'] in ('env-v4', 'env-v5'):
        from newsdesk.trading_environment import NEWS_DATA_GROUNDING_PROMPT
        contract['dependency_description'] = contract['dependency_description'].replace('Env v3', spec['name'], 1)
        contract['agents'][0]['prompt'] += '\n' + NEWS_DATA_GROUNDING_PROMPT
        contract['agents'][1]['prompt'] += '\n模型作答前，评估执行器向模型注入以下要求：' + NEWS_DATA_GROUNDING_PROMPT
    if spec['id'] == 'env-v5':
        from newsdesk.trading_environment import NON_INDICATOR_INFORMATION_PROMPT
        contract['agents'][0]['prompt'] += '\n' + NON_INDICATOR_INFORMATION_PROMPT
        contract['agents'][1]['prompt'] += '\n模型作答前，评估执行器还向作答模型注入以下非指标信息要求：' + NON_INDICATOR_INFORMATION_PROMPT
    return contract


class EvaluationAgent:
    def __init__(self, environment_id):
        from newsdesk.trading_environment import normalize_environment_id
        self.environment_id = normalize_environment_id(environment_id)

    def evaluate(self, output, question, actual, initial_capital=None, account_state=None):
        from newsdesk.trading_environment import ENV_V2, V3_ENV_IDS, evaluate_trade_case
        if self.environment_id in V3_ENV_IDS:
            from newsdesk.trading_v3 import evaluate_v3
            return evaluate_v3(output, question, actual, account_state)
        if self.environment_id == ENV_V2:
            return evaluate_trade_case(output, question, actual, initial_capital=initial_capital)
        from newsdesk.evaluation import evaluate_forecast
        return evaluate_forecast(output, actual, question.get('current_price'))

    def trading_context(self, question, history=()):
        """Rebuild one account from earlier settled decisions; return no raw truth."""
        from newsdesk.trading_environment import V3_ENV_IDS, TRADING_RULES, simulate_trading
        if self.environment_id in V3_ENV_IDS:
            from newsdesk.trading_v3 import trading_context
            return trading_context(question, history)
        if question.get('trading_v2'):
            from newsdesk.trading_v2_native import context
            return context(question, history)
        family = str(question.get('family') or 'SC').upper()
        market = 'AU' if family == 'AU' else 'SC'
        rules = TRADING_RULES[market]
        history = sorted(history, key=lambda pair: (pair[0]['target_date'], pair[0]['case_id']))
        bars, decisions, sources = [], [], []
        for previous, result in history:
            if previous.get('family') != question.get('family'):
                raise ValueError('上一题账户市场不一致')
            if previous['target_date'] > question['input_date']:
                raise ValueError('上一题尚未到达可结算交易日，不能生成下一题')
            if result.get('status') != 'success' or not isinstance(result.get('actual'), dict):
                raise ValueError('上一题尚未成功结算，不能生成下一题：' + previous['case_id'])
            actual = result['actual']
            bars.append({'date': previous['target_date'],
                         'open': actual.get('open') or previous.get('current_price'),
                         'high': actual.get('high'), 'low': actual.get('low'), 'close': actual.get('close')})
            decisions.append(result['predicted'])
            sources.append(previous['case_id'])
        ledger = simulate_trading(bars, decisions, market=market) if bars else None
        equity = ledger['final_equity'] if ledger else rules['initial_capital']
        state = {'family': family, 'market': market, 'currency': rules['currency'],
                 'initial_capital': rules['initial_capital'], 'cash': equity, 'equity': equity,
                 'position': {'long': 0, 'short': 0}, 'settled_through': bars[-1]['date'] if bars else None,
                 'settled_days': len(bars), 'cumulative_profit': ledger['profit'] if ledger else 0,
                 'cumulative_fees': ledger['cumulative_fees'] if ledger else 0,
                 'cumulative_slippage': ledger['cumulative_slippage'] if ledger else 0,
                 'max_drawdown_pct': ledger['max_drawdown_pct'] if ledger else 0}
        last = ledger['daily'][-1] if ledger else None
        previous = ({'case_id': sources[-1], 'target_date': last['date'], 'status': 'settled',
                     'net_pnl': round(last['net_pnl'], 2), 'final_equity': round(last['equity'], 2),
                     'fees': round(last['fees'], 2), 'slippage': round(last['slippage'], 2)} if last else None)
        return {'account_state': state, 'previous_evaluation': previous,
                'account_dependency': {'status': 'settled' if bars else 'initial', 'source_case_ids': sources}}


class QuestionGenerationAgent:
    def __init__(self, environment_id):
        from newsdesk.trading_environment import normalize_environment_id
        self.environment_id = normalize_environment_id(environment_id)

    def generate(self, question, supplemental=None, output_instruction=None):
        from newsdesk.trading_environment import TRADING_ENV_IDS, _inject_bmk_slots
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


def question_examples(environment_id):
    """Illustrative fixtures only, never fetched from a model or claimed as a run."""
    from newsdesk.trading_environment import ENV_V2, V3_ENV_IDS, TRADING_ENV_IDS
    question = {'case_id': 'example-sc-20261118', 'family': 'SC', 'contract_code': 'SC0', 'unit': '元 / 桶',
                'input_date': '2026-11-18', 'target_date': '2026-11-19', 'current_price': 527,
                'current_bar': {'open': 524, 'high': 530, 'low': 521, 'close': 527},
                'cutoff_utc': '2026-11-18T06:30:00Z'}
    supplemental = {}
    if environment_id == ENV_V2:
        previous = dict(question, case_id='example-sc-20261117', input_date='2026-11-17', target_date='2026-11-18', current_price=524)
        result = {'status': 'success', 'predicted': {'buy_long': 1, 'buy_short': 0, 'sell_long': 0, 'sell_short': 0},
                  'actual': {'open': 524, 'high': 530, 'low': 521, 'close': 527}}
        supplemental = EvaluationAgent(environment_id).trading_context(question, [(previous, result)])
    if environment_id in V3_ENV_IDS:
        supplemental = EvaluationAgent(environment_id).trading_context(question)
    generated = QuestionGenerationAgent(environment_id).generate(question, supplemental)
    return {'label': '说明用示例，非真实评估结果', 'base_template': generated['question_template'],
            'generated_question': generated['question'], 'supplemental_information': generated['supplemental_information'],
            'model_output': ({'direction': 'long'} if environment_id in V3_ENV_IDS else {'buy_long': 1, 'buy_short': 0, 'sell_long': 0, 'sell_short': 0} if environment_id in TRADING_ENV_IDS else
                             {'direction': 'up', 'return_pct': 0.8, 'high': 535, 'low': 523}),
            'generation_note': (environment_id.removeprefix('env-') + ' 仅输出方向，本例为首题，四条路径各从 500 万元人民币起步；宿主计算实际仓位与退出。' if environment_id in V3_ENV_IDS else '本例前一日以 524 开盘、527 收盘，买多 1 手；扣除双边滑点 200 元、手续费 24 元，'
                                '净收益 2776 元，下一题资金为 5002776 元，日终持仓为 0。' if environment_id == ENV_V2 else
                                '题目生成不依赖前一题得分。目标日真实行情不会出现在这道题的补充信息中。')}
