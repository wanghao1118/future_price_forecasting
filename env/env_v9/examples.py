from .agents.question_generation import QuestionGenerationAgent
from .agents.evaluation import EvaluationAgent

def question_examples(environment_id):
    """Illustrative fixtures only, never fetched from a model or claimed as a run."""
    from .service import ENV_V2, ENV_V9, V3_ENV_IDS, TRADING_ENV_IDS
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
            'model_output': ({'direction': 'flat', 'next_day_direction': 'up'} if environment_id == ENV_V9 else {'direction': 'long'} if environment_id in V3_ENV_IDS else {'buy_long': 1, 'buy_short': 0, 'sell_long': 0, 'sell_short': 0} if environment_id in TRADING_ENV_IDS else
                             {'direction': 'up', 'return_pct': 0.8, 'high': 535, 'low': 523}),
            'generation_note': ('v9 在交易动作之外额外预测次日收盘涨跌。本例主动空仓但预测上涨；四条交易路径由宿主独立结算，方向准确率每题只计一次。' if environment_id == ENV_V9 else environment_id.removeprefix('env-') + ' 仅输出方向，本例为首题，四条路径各从 500 万元人民币起步；宿主计算实际仓位与退出。' if environment_id in V3_ENV_IDS else '本例前一日以 524 开盘、527 收盘，买多 1 手；扣除双边滑点 200 元、手续费 24 元，'
                                '净收益 2776 元，下一题资金为 5002776 元，日终持仓为 0。' if environment_id == ENV_V2 else
                                '题目生成不依赖前一题得分。目标日真实行情不会出现在这道题的补充信息中。')}
