"""Trading Return environments and the deterministic daily trading ledger.

The benchmark stores market questions and realized bars.  This module owns the
environment-specific prompt contract and the host-side scoring rules so a BMK
question never decides which fields a model must emit.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import date
import json
import math
import re


ENV_V1 = "env-v1"
ENV_V2 = "env-v2"
ENV_V3 = "env-v3"
ENV_V4 = "env-v4"
ENV_V5 = "env-v5"
V3_ENV_IDS = (ENV_V3, ENV_V4, ENV_V5)
ENV_IDS = (ENV_V1, ENV_V2, ENV_V3, ENV_V4, ENV_V5)
TRADING_ENV_IDS = (ENV_V2, *V3_ENV_IDS)
LEGACY_ENV_IDS = {"eval-v1": ENV_V1, "eval-v2": ENV_V2, "eval-v3": ENV_V3, "eval-v4": ENV_V4, "eval-v5": ENV_V5}

NEWS_DATA_GROUNDING_PROMPT = (
    '新闻数据依据约束：分析和交易决策必须参考本题实际检索返回的新闻及其中的数据。'
    '引用具体数值、日期和事件事实时，必须标明实际返回的新闻来源或证据 ID 及对应时间，'
    '严格使用来源中的数值、单位、统计口径和日期，不得自行定义、更改、猜测或从模型记忆补全数据。'
    '宿主已提供的题干行情、账户与交易参数、实际返回的技术指标可以按其原始来源使用，不得伪称新闻数据。'
    '没有查到或资料未提供的数据就是不知道，必须明确写“未知”或“未查到”，不得脑补、编造或补充具体值和事实。'
    '若没有召回相关新闻，必须说明缺少新闻数据支持，不得虚构新闻、来源或事件。'
    '只有输入数据均已提供时才允许进行可复核计算，须列明来源数值和计算方法，并标注为计算结果；'
    '缺少必要输入时不得自行假设、定义或填补。判断和预测须明确为推断并说明不确定性，不得当作已知数据。'
    '策略文档和附加 Prompt 不得放宽上述数据依据约束。'
)

NON_INDICATOR_INFORMATION_PROMPT = (
    '非指标信息约束：模型使用的任何非指标信息必须满足以下条件之一：'
    '（1）直接来自本题实际返回的新闻，或能够仅依据这些新闻合理推断；'
    '（2）在过去五年内没有发生变化的常识性信息，例如原油价格会受到运输管道影响。'
    '五年以本题宿主给定的信息截止时间向前计算，不以实际作答日期计算；'
    '第二类仅指稳定的一般机制，不包括具体事件、当期状态、数值或政策。'
    '符合第二类的常识可以作为解释机制，无需伪造新闻引用；新闻推断须说明新闻依据及推断关系。'
    '宿主已给的题干行情、账户和交易规则继续按原始来源使用。'
    '不满足任一条件的非指标信息不得用于分析或交易决策；无法确认是否满足时必须标为未知，'
    '不得从模型记忆补全、猜测或自行添加。指标信息仅限宿主实际返回的技术或宏观指标，仍须按其原始来源和时间使用。'
)

TRADING_DECISION_FIELDS = ("buy_long", "buy_short", "sell_long", "sell_short")

TRADING_RULES = {
    "AU": {
        "name": "沪金 AU",
        "exchange": "上期所",
        "currency": "CNY",
        "unit": "克",
        "contract_multiplier": 1000,
        "tick_size": 0.02,
        "base_slippage_ticks": 1,
        "stress_slippage_ticks": 2,
        "exchange_open_fee": 20.0,
        "exchange_close_fee": 0.0,
        "broker_fee_per_side": 2.0,
        "initial_capital": 5_000_000.0,
        "max_exposure_ratio": 1.0,
        "margin_rate": 0.12,
    },
    "SC": {
        "name": "原油 SC",
        "exchange": "上海国际能源交易中心",
        "currency": "CNY",
        "unit": "桶",
        "contract_multiplier": 1000,
        "tick_size": 0.1,
        "base_slippage_ticks": 1,
        "stress_slippage_ticks": 2,
        "exchange_open_fee": 20.0,
        "exchange_close_fee": 0.0,
        "broker_fee_per_side": 2.0,
        "initial_capital": 5_000_000.0,
        "max_exposure_ratio": 1.0,
        "margin_rate": 0.12,
    },
}

ENVIRONMENT_SPECS = {
    ENV_V1: {
        "id": ENV_V1,
        "name": "Env v1",
        "kind": "prediction",
        "model": "gpt-6.1-sol",
        "description": "日频预测环境。模型根据当日已知信息预测下一交易日的方向、涨跌幅和高低点。",
        "metric_description": "方向准确率、涨跌幅 MAE、最高价 MAE、最低价 MAE。",
        "injection_prompt": (
            "请输出 JSON，字段为 direction、return_pct、high、low。direction 只能是 up、down 或 flat。"
            "return_pct 是百分数，high 和 low 是下一交易日最高价和最低价。"
        ),
        "output_schema": {
            "direction": {"label": "下一日涨跌方向", "type": "enum", "values": ["up", "down", "flat"]},
            "return_pct": {"label": "下一日涨跌幅", "type": "number", "unit": "percent"},
            "high": {"label": "下一日最高价", "type": "number"},
            "low": {"label": "下一日最低价", "type": "number"},
        },
    },
    ENV_V2: {
        "id": ENV_V2,
        "name": "Env v2",
        "kind": "trading",
        "model": "gpt-6.1-sol",
        "description": "日频交易环境。模型每天根据题目和账户状态决定买多、买空、卖多、卖空或空仓，环境按规则核算收益。",
        "metric_description": "最终资金、累计收益率、最大回撤、最大单日亏损、手续费、滑点和交易天数。",
        "injection_prompt": (
            "这是日频交易环境。请输出 JSON，字段为 buy_long、buy_short、sell_long、sell_short，"
            "四个字段都是非负整数，表示手数。buy_long 与 buy_short 不得同时大于 0，"
            "sell_long 与 sell_short 不得同时大于 0。买多表示开多，买空表示开空，"
            "卖多表示平多，卖空表示平空；四项都为 0 表示当天不交易。"
            "环境会按固定资金、合约乘数、滑点、手续费、保证金和持仓限制计算每日净收益。"
        ),
        "output_schema": {
            "direction": {"label": "下一日涨跌方向（多模型协调前置输出）", "type": "enum", "values": ["up", "down", "flat"], "optional": True},
            "direction_confidence": {"label": "方向置信度", "type": "number", "minimum": 0, "maximum": 1, "optional": True},
            "buy_long": {"label": "买多手数", "type": "integer", "minimum": 0},
            "buy_short": {"label": "买空手数", "type": "integer", "minimum": 0},
            "sell_long": {"label": "卖多手数", "type": "integer", "minimum": 0},
            "sell_short": {"label": "卖空手数", "type": "integer", "minimum": 0},
        },
    },
}


from newsdesk.trading_v3 import RULES as TRADING_RULES_V3

ENVIRONMENT_SPECS[ENV_V3] = {
    **deepcopy(ENVIRONMENT_SPECS[ENV_V2]),
    'id': ENV_V3, 'name': 'Env v3',
    'description': '策略只提交多、空或空仓方向，沿用账户串行流程，按交易台规则 v0.2 对 AU、SC、WTI、Brent 独立结算。'
                   '固定一手与标准风险仓位各自并列基准、压力滑点；缺少必要结算数据时等待补齐。',
    'metric_description': '按品种、仓位模式及滑点场景分别报告资金、净收益率、回撤、最大单日亏损、费用与交易天数。',
    'rules_version': '黄金与原油期货交易台规则-v0.2',
    'rules_document_url': 'trading-rules-v0.2.html',
    'output_protocol': 'env-v3-direction-v1',
    'output_schema': {
        'direction': {'label': '交易方向', 'type': 'enum', 'values': ['long', 'short', 'flat']},
    },
    'injection_prompt': (
        '这是 Env v3 日频交易环境，使用黄金与原油期货交易台规则 v0.2。'
        '输出 JSON：direction 只能为 long（做多）、short（做空）或 flat（主动空仓），'
        '并提供 reason 和 public_analysis.analysis_document，完整保留公开分析及新闻依据。'
        '策略不提交手数或平仓指令，不输出 buy_long、buy_short、sell_long、sell_short。'
        '策略标识、版本、交易日、合约标识和信号锁定时间由宿主绑定记录，不能由模型编造。'
        '实际手数、退出和未平头寸的优先处理由宿主按 v0.2 规则计算。'
        '每品种每路径初始资金数字均为 500 万；新实验 AU、SC 使用人民币，WTI、Brent 使用美元，'
        '实际记账币种以宿主账户快照为准，历史人民币账本继续保持原口径。'
        '同一信号分别运行固定一手和标准风险仓位。'
        '标准仓位按同月最近 20 个已完成交易日出入场价差样本标准差、0.5% 日预算、'
        '100% 名义敞口及 30% 保证金上限计算；不足 20 日或波动为零时标准仓位为 0。'
        '各路径各自续接上日权益，并列每边 1 跳与 2 跳滑点结果。'
        'AU、SC 使用各自合约参数及当日费率；WTI、Brent 使用 1000 桶乘数、0.01 美元价位、'
        '美元费用；美元账本不作人民币汇率折算，不沿用 SC 参数。'
        '外盘固定参考保证金由宿主按方向提供，使用清算所参考初始保证金的 1.3 倍；'
        '固定参数的参考日期不冒充回测当时可见的市场数据。'
        '沿用宿主已核验的检索边界和工具权限；目标日真实行情与结算参数只供输出锁定后评估。'
    ),
}

ENVIRONMENT_SPECS[ENV_V4] = {
    **deepcopy(ENVIRONMENT_SPECS[ENV_V3]),
    'id': ENV_V4, 'name': 'Env v4',
    'description': ENVIRONMENT_SPECS[ENV_V3]['description'] + '分析必须依据实际返回的新闻数据；未查到的数据明确为未知，禁止脑补或自行补充。',
    'injection_prompt': ENVIRONMENT_SPECS[ENV_V3]['injection_prompt'].replace('Env v3', 'Env v4', 1) + '\n' + NEWS_DATA_GROUNDING_PROMPT,
}

ENVIRONMENT_SPECS[ENV_V5] = {
    **deepcopy(ENVIRONMENT_SPECS[ENV_V4]),
    'id': ENV_V5, 'name': 'Env v5',
    'description': ENVIRONMENT_SPECS[ENV_V4]['description'] + '非指标信息必须来自实际新闻（或可由新闻推断），或属于五年内未变化的常识；否则必须标为未知。',
    'injection_prompt': ENVIRONMENT_SPECS[ENV_V4]['injection_prompt'].replace('Env v4', 'Env v5', 1) + '\n' + NON_INDICATOR_INFORMATION_PROMPT,
}


def normalize_environment_id(value):
    if value is None:
        return ENV_V1
    value = LEGACY_ENV_IDS.get(value, value)
    if value not in ENV_IDS:
        raise ValueError("环境不在 Env Server 可用目录中")
    return value


def environment_spec(environment_id=ENV_V1):
    from newsdesk.environment_agents import agent_contract
    spec = deepcopy(ENVIRONMENT_SPECS[normalize_environment_id(environment_id)])
    spec.update(agent_contract(spec))
    return spec


def environment_injection(environment_id=ENV_V1):
    return environment_spec(environment_id)["injection_prompt"]


def enforce_model_input_policy(environment_id, instruction):
    """Keep each environment's grounding constraints even with custom instructions."""
    environment_id = normalize_environment_id(environment_id)
    required = []
    if environment_id in (ENV_V4, ENV_V5):
        required.append(NEWS_DATA_GROUNDING_PROMPT)
    if environment_id == ENV_V5:
        required.append(NON_INDICATOR_INFORMATION_PROMPT)
    for policy in required:
        if policy not in instruction:
            instruction += '\n' + policy
    return instruction


def _bmk_cutoff(case, supplemental):
    """Use the Env host's existing retrieval boundary, never a new deadline."""
    from newsdesk.timezones import parse_timestamp, utc8_timestamp
    supplied = (supplemental or {}).get('retrieval_boundary') or case.get('retrieval_boundary')
    if supplied and supplied.get('allowed') is False:
        raise ValueError('Env 截止时间未通过时间核验')
    if case.get('retrieval_time_policy'):
        from time_gate_agent.local import LocalTimeGate
        boundary = LocalTimeGate.retrieval_boundary(case)
        if not boundary.get('allowed'):
            raise ValueError('Env 截止时间未通过时间核验')
        value = boundary.get('cutoff_utc')
        if supplied and supplied.get('cutoff_utc') and parse_timestamp(supplied['cutoff_utc']) != parse_timestamp(value):
            raise ValueError('Env 截止时间与已有检索边界不一致')
    elif supplied:
        value = supplied.get('cutoff_utc')
    else:
        value = case.get('cutoff_utc') or (case.get('time_windows') or {}).get('information_cutoff_utc')
    if case.get('retrieval_time_policy') or supplied:
        if not parse_timestamp(value):
            raise ValueError('Env 截止时间必须包含明确时区')
    return utc8_timestamp(value) if parse_timestamp(value) else None


def inject_bmk_question(case, environment_id=ENV_V1, supplemental=None, output_instruction=None):
    """Run the selected Env's question-generation agent."""
    from newsdesk.environment_agents import QuestionGenerationAgent
    return QuestionGenerationAgent(environment_id).generate(case, supplemental, output_instruction)


def _inject_bmk_slots(case, environment_id=ENV_V1, supplemental=None, output_instruction=None):
    """Host-owned assembly used exclusively by the question-generation agent."""
    from newsdesk.bmk_templates import question_template, TEMPLATE_VERSION
    from newsdesk.timezones import utc8_record
    spec = environment_spec(environment_id)
    result = deepcopy(case)
    for key in list(result):
        if key in {'answer', 'actual', 'target_bar', 'labels', 'target_price'} or key.startswith('actual_'):
            result.pop(key)
    template = question_template(result)
    information = {key: deepcopy(result[key]) for key in (
        'family', 'contract_code', 'input_date', 'target_date', 'unit',
        'time_windows', 'display_time_windows', 'retrieval_boundary', 'cutoff_utc',
    ) if key in result}
    information.update(deepcopy(supplemental or {}))
    information = utc8_record(information)
    cutoff = _bmk_cutoff(result, supplemental)
    requirements = {'instruction': enforce_model_input_policy(spec['id'], output_instruction or spec['injection_prompt']), 'schema': spec['output_schema']}
    result.update(question_template=template, question_template_version=TEMPLATE_VERSION,
                  cutoff_time=cutoff, supplemental_information=information, output_requirements=requirements,
                  environment_id=spec['id'], environment_injection=requirements['instruction'])
    result['question'] = '{}\n截止时间：{}\n补充信息：{}\n要求输出：{}'.format(
        template.splitlines()[0], cutoff or '待核实', json.dumps(information, ensure_ascii=False), json.dumps(requirements, ensure_ascii=False))
    return result


def project_environment_question(case, environment_id=ENV_V1):
    """Remove stale BMK output wording and attach the selected Env contract."""
    environment_id = normalize_environment_id(environment_id)
    result = deepcopy(case)
    question = result.get("question")
    if isinstance(question, str):
        result["question"] = re.sub(r"请预测[\s\S]*?返回这四项具体结果。", "请预测下一交易日的行情表现。", question)
    result["environment_id"] = environment_id
    result["environment_injection"] = environment_injection(environment_id)
    # Historical clients still read these names.  The canonical owner is Env Server.
    result["evaluator_id"] = environment_id.replace('env-', 'eval-')
    result["evaluator_injection"] = result["environment_injection"]
    return result


def _structured_output(output):
    if isinstance(output, dict):
        return output
    if not isinstance(output, str):
        raise ValueError("模型输出必须是 JSON 对象")
    text = output.strip()
    try:
        value = json.loads(text)
    except ValueError:
        blocks = re.findall(r"```(?:json)?\s*\n?(.*?)```", text, flags=re.S | re.I)
        values = []
        for block in blocks:
            try:
                values.append(json.loads(block.strip()))
            except ValueError:
                continue
        if len(values) != 1:
            raise ValueError("模型必须返回唯一的 JSON 对象")
        value = values[0]
    if not isinstance(value, dict):
        raise ValueError("模型输出必须是 JSON 对象")
    return value


def _finite_number(value, label):
    if isinstance(value, bool):
        raise ValueError(label + " 必须是有限数值")
    if isinstance(value, str) and re.fullmatch(r"\d+", value.strip()):
        value = int(value.strip())
    if not isinstance(value, (int, float)) or not math.isfinite(float(value)):
        raise ValueError(label + " 必须是有限数值")
    return value


def extract_trade_decision(output):
    value = _structured_output(output)
    missing = [field for field in TRADING_DECISION_FIELDS if field not in value]
    if missing:
        raise ValueError("模型输出缺少交易字段：" + ", ".join(missing))
    decision = {}
    for field in TRADING_DECISION_FIELDS:
        number = _finite_number(value[field], field)
        if int(number) != number or number < 0 or number > 1_000_000:
            raise ValueError(field + " 必须是 0 至 1000000 的整数")
        decision[field] = int(number)
    if decision["buy_long"] and decision["buy_short"]:
        raise ValueError("买多和买空不能同时大于 0")
    if decision["sell_long"] and decision["sell_short"]:
        raise ValueError("卖多和卖空不能同时大于 0")
    if isinstance(value.get("reason"), str):
        decision["reason"] = value["reason"][:2000]
    direction = value.get("direction", value.get("predicted_direction"))
    if direction in {"up", "down", "flat"}:
        decision["predicted_direction"] = direction
    confidence = value.get("direction_confidence")
    if isinstance(confidence, (int, float)) and not isinstance(confidence, bool) and 0 <= float(confidence) <= 1:
        decision["direction_confidence"] = float(confidence)
    if isinstance(value.get("public_analysis"), (dict, str)):
        decision["public_analysis"] = deepcopy(value["public_analysis"])
    return decision


def extract_v3_signal(output):
    """Normalize new direction signals and retain old immutable v3 answers."""
    value = _structured_output(output)
    if any(field in value for field in TRADING_DECISION_FIELDS):
        decision = extract_trade_decision(value)
        direction = 'long' if decision['buy_long'] else 'short' if decision['buy_short'] else 'flat'
        if value.get('direction') in ('long', 'short', 'flat') and value['direction'] != direction:
            raise ValueError('方向信号与旧交易字段冲突')
        decision.update(signal_direction=direction, signal_protocol=value.get('signal_protocol', 'env-v3-legacy-actions'))
        return decision
    direction = value.get('signal_direction', value.get('direction'))
    if direction not in ('long', 'short', 'flat'):
        raise ValueError('Env v3 direction 必须为 long、short 或 flat')
    decision = {field: 0 for field in TRADING_DECISION_FIELDS}
    decision.update(buy_long=int(direction == 'long'), buy_short=int(direction == 'short'),
                    signal_direction=direction, signal_protocol='env-v3-direction-v1',
                    predicted_direction={'long': 'up', 'short': 'down', 'flat': 'flat'}[direction])
    for key in ('reason', 'public_analysis'):
        if key in value:
            decision[key] = deepcopy(value[key])
    return decision


def _bar_number(bar, field):
    value = bar.get(field) if isinstance(bar, dict) else None
    value = _finite_number(value, "行情 " + field)
    if float(value) <= 0:
        raise ValueError("行情 " + field + " 必须大于 0")
    return float(value)


def _date_key(bar, index):
    value = bar.get("date") or bar.get("trading_date") or bar.get("target_date")
    return str(value) if value is not None else "day-{:06d}".format(index)


def _decision_for(decisions, key, index):
    if isinstance(decisions, dict):
        value = decisions.get(key) or decisions.get(str(index))
    elif isinstance(decisions, list):
        value = decisions[index] if index < len(decisions) else None
    else:
        value = None
    return extract_trade_decision(value or {field: 0 for field in TRADING_DECISION_FIELDS})


def simulate_trading(bars, decisions, market="SC", initial_capital=None, slippage_scenario="base", host_parameters=None):
    """Run the rules document's daily open/close ledger on model decisions."""
    market = str(market or "SC").upper()
    if host_parameters is not None:
        from newsdesk.trading_v2_native import rules_for
        rules = rules_for(market)
    elif market not in TRADING_RULES:
        raise ValueError("交易环境当前支持 AU 和 SC")
    else:
        rules = deepcopy(TRADING_RULES[market])
    if initial_capital is None:
        initial_capital = rules["initial_capital"]
    initial_capital = float(_finite_number(initial_capital, "初始资金"))
    if initial_capital <= 0:
        raise ValueError("初始资金必须大于 0")
    ticks = rules["stress_slippage_ticks"] if slippage_scenario == "stress" else rules["base_slippage_ticks"]
    if slippage_scenario not in ("base", "stress"):
        raise ValueError("滑点场景必须是 base 或 stress")
    bars = list(bars or [])
    if not bars:
        raise ValueError("至少需要一条日线行情")
    if host_parameters is not None and len(host_parameters) != len(bars):
        raise ValueError('每个交易日必须绑定独立宿主参数')
    cash = initial_capital
    peak = initial_capital
    records = []
    rejected = 0
    risk_limited = 0
    cumulative_fees = 0.0
    cumulative_slippage = 0.0
    total_turnover = 0.0
    position = {"long": 0, "short": 0}
    for index, bar in enumerate(bars):
        key = _date_key(bar, index)
        opening = _bar_number(bar, "open")
        high = _bar_number(bar, "high")
        low = _bar_number(bar, "low")
        closing = _bar_number(bar, "close")
        if high < max(opening, closing) or low > min(opening, closing) or high < low:
            raise ValueError("行情高低点与开收盘价不一致：" + key)
        decision = _decision_for(decisions, key, index)
        equity_before = cash
        close_long = min(position["long"], decision["sell_long"])
        close_short = min(position["short"], decision["sell_short"])
        position["long"] -= close_long
        position["short"] -= close_short
        entry_long = decision["buy_long"]
        entry_short = decision["buy_short"]
        if entry_long and entry_short:
            rejected += 1
            entry_long = entry_short = 0
        entry_price = opening * rules["contract_multiplier"]
        max_by_exposure = int(equity_before * rules["max_exposure_ratio"] // entry_price)
        if host_parameters is not None:
            from newsdesk.trading_v3 import _margin, _fees
            meta = host_parameters[index]
            if meta.get('account_currency') != rules['currency']:
                raise ValueError('Env v2 账户币种与品种不一致')
            margin_per_lot = _margin(meta, market, opening, 1.0, -1 if entry_short else 1)
            open_fee, close_fee, _ = _fees(meta, market)
        else:
            margin_per_lot = entry_price * rules['margin_rate']
            open_fee = rules['exchange_open_fee'] + rules['broker_fee_per_side']
            close_fee = rules['exchange_close_fee'] + rules['broker_fee_per_side']
        max_by_margin = int(equity_before * 0.30 // margin_per_lot)
        allowed_lots = max(0, min(max_by_exposure, max_by_margin))
        requested = entry_long or entry_short
        executed = min(requested, allowed_lots)
        if executed < requested:
            risk_limited += 1
        entry_long = executed if entry_long else 0
        entry_short = executed if entry_short else 0
        # A same-day decision may explicitly pair an opening action with its
        # closing action. The rules still flatten any remainder at session end.
        if decision["sell_long"] > position["long"] + entry_long or decision["sell_short"] > position["short"] + entry_short:
            rejected += 1
        slippage = rules["tick_size"] * ticks
        pnl = 0.0
        fees = 0.0
        slippage_cost = 0.0
        trades = []
        if close_long:
            exit_price = closing - slippage
            pnl += (exit_price - closing) * rules["contract_multiplier"] * close_long
            fees += close_long * close_fee
            slippage_cost += slippage * rules["contract_multiplier"] * close_long
            total_turnover += closing * rules["contract_multiplier"] * close_long
            trades.append({"action": "sell_long", "lots": close_long, "price": exit_price})
        if close_short:
            exit_price = closing + slippage
            pnl += (closing - exit_price) * rules["contract_multiplier"] * close_short
            fees += close_short * close_fee
            slippage_cost += slippage * rules["contract_multiplier"] * close_short
            total_turnover += closing * rules["contract_multiplier"] * close_short
            trades.append({"action": "sell_short", "lots": close_short, "price": exit_price})
        if entry_long:
            entry_price_value = opening + slippage
            exit_price = closing - slippage
            pnl += (exit_price - entry_price_value) * rules["contract_multiplier"] * entry_long
            fees += entry_long * (open_fee + close_fee)
            slippage_cost += slippage * rules["contract_multiplier"] * entry_long * 2
            total_turnover += (opening + closing) * rules["contract_multiplier"] * entry_long
            trades.append({"action": "buy_long", "lots": entry_long, "entry": entry_price_value, "exit": exit_price})
        if entry_short:
            entry_price_value = opening - slippage
            exit_price = closing + slippage
            pnl += (entry_price_value - exit_price) * rules["contract_multiplier"] * entry_short
            fees += entry_short * (open_fee + close_fee)
            slippage_cost += slippage * rules["contract_multiplier"] * entry_short * 2
            total_turnover += (opening + closing) * rules["contract_multiplier"] * entry_short
            trades.append({"action": "buy_short", "lots": entry_short, "entry": entry_price_value, "exit": exit_price})
        # The rules require all newly opened intraday positions to be closed by the session end.
        position["long"] = position["short"] = 0
        net = pnl - fees
        cash += net
        peak = max(peak, cash)
        drawdown = (peak - cash) / peak * 100 if peak else 0.0
        cumulative_fees += fees
        cumulative_slippage += slippage_cost
        records.append({"date": key, "decision": decision, "pnl": pnl, "fees": fees,
                        "slippage": slippage_cost, "net_pnl": net, "equity": cash,
                        "return_pct": net / equity_before * 100 if equity_before else 0.0,
                        "drawdown_pct": drawdown, "trades": trades,
                        "requested_lots": requested, "executed_lots": executed})
        if host_parameters is not None:
            records[-1].update(currency=rules['currency'], margin_per_lot=margin_per_lot,
                               margin=deepcopy(meta.get('margin')), max_lots_by_margin=max_by_margin)
    max_drawdown = max((row["drawdown_pct"] for row in records), default=0.0)
    max_loss = min((row["net_pnl"] for row in records), default=0.0)
    return {"market": market, "rules_version": "黄金与原油期货交易台规则-v0.1",
            **({'currency': rules['currency'], 'account_policy': rules['account_policy']} if host_parameters is not None else {}),
            "initial_capital": initial_capital, "final_equity": cash,
            "profit": cash - initial_capital, "total_return_pct": (cash / initial_capital - 1) * 100,
            "max_drawdown_pct": max_drawdown, "max_single_day_loss": max_loss,
            "trading_days": sum(bool(row["trades"]) for row in records),
            "decision_days": len(records), "cumulative_fees": cumulative_fees,
            "cumulative_slippage": cumulative_slippage, "turnover": total_turnover,
            "rejected_actions": rejected, "risk_limited_actions": risk_limited,
            "daily": records, "rules": rules}


def evaluate_trade_case(decision, question, actual, initial_capital=None):
    """Evaluate one daily decision and return a case-shaped scoring record."""
    if question.get('trading_v2'):
        from newsdesk.trading_v2_native import evaluate
        return evaluate(decision, question, actual, initial_capital)
    family = str((question or {}).get("family") or "SC").upper()
    market = "AU" if family == "AU" else "SC"
    current = (question or {}).get("current_bar") or {}
    actual = actual if isinstance(actual, dict) else {}
    bar = {"date": actual.get("target_date") or question.get("target_date"),
           "open": actual.get("open") or question.get("current_price"),
           "high": actual.get("high"), "low": actual.get("low"), "close": actual.get("close")}
    # Historical BMK labels created before Env v2 may not carry target open.
    # In that case use the last known close and mark the input basis explicitly.
    result = simulate_trading([bar], [decision], market=market, initial_capital=initial_capital)
    result["entry_price_basis"] = "target_open" if actual.get("open") is not None else "current_close_fallback"
    result["current_bar"] = deepcopy(current)
    return {"predicted": decision, "actual": actual, "trade_metrics": {
        key: result[key] for key in ("profit", "final_equity", "total_return_pct", "cumulative_fees",
                                     "cumulative_slippage", "trading_days", "max_drawdown_pct",
                                     "max_single_day_loss", "rejected_actions", "risk_limited_actions")
    }, "entry_price_basis": result["entry_price_basis"]}


def aggregate_trade_metrics(cases, questions, initial_capital=5_000_000.0):
    if any(row.get('trading_v2') for row in cases if isinstance(row, dict)):
        from newsdesk.trading_v2_native import aggregate
        return aggregate(cases, questions, initial_capital)
    rows = {row.get("case_id"): row for row in cases if isinstance(row, dict)}
    question_map = {row.get("case_id"): row for row in questions if isinstance(row, dict)}
    bars, decisions = [], []
    pending = failed = 0
    for case_id, row in rows.items():
        if row.get("status") == "predicted_pending":
            pending += 1
            continue
        if row.get("status") != "success" or not isinstance(row.get("predicted"), dict):
            failed += 1
            continue
        actual = row.get("actual") if isinstance(row.get("actual"), dict) else {}
        question = question_map.get(case_id, row)
        bars.append({"date": actual.get("target_date") or question.get("target_date") or case_id,
                     "open": actual.get("open") or question.get("current_price"),
                     "high": actual.get("high"), "low": actual.get("low"), "close": actual.get("close")})
        decisions.append(row["predicted"])
    if not bars:
        return [{"metric": "trading_environment", "count": 0, "total": len(questions),
                 "pending": pending, "failed": failed, "eligible_for_ranking": False,
                 "initial_capital": initial_capital}]
    # Cases from multiple families are kept as independent ledgers.
    ledgers = []
    for family in sorted({str((question_map.get(row.get("case_id"), row)).get("family") or "SC").upper()
                          for row in rows.values()}):
        family_rows = [(row, question_map.get(row.get("case_id"), row)) for row in rows.values()
                       if str((question_map.get(row.get("case_id"), row)).get("family") or "SC").upper() == family
                       and row.get("status") == "success" and isinstance(row.get("predicted"), dict)]
        if not family_rows:
            continue
        family_bars = []
        family_decisions = []
        for row, question in sorted(family_rows, key=lambda pair: str(pair[1].get("target_date") or pair[0].get("case_id"))):
            actual = row.get("actual") or {}
            family_bars.append({"date": actual.get("target_date") or question.get("target_date") or row.get("case_id"),
                                "open": actual.get("open") or question.get("current_price"),
                                "high": actual.get("high"), "low": actual.get("low"), "close": actual.get("close")})
            family_decisions.append(row["predicted"])
        ledgers.append(simulate_trading(family_bars, family_decisions, market="AU" if family == "AU" else "SC",
                                        initial_capital=initial_capital))
    return [{"metric": "trading_environment", "count": len(bars), "total": len(questions),
             "pending": pending, "failed": failed, "eligible_for_ranking": not pending and not failed,
             "initial_capital": initial_capital,
             "final_equity": sum(item["final_equity"] for item in ledgers),
             "profit": sum(item["profit"] for item in ledgers),
             "total_return_pct": sum(item["total_return_pct"] for item in ledgers) / len(ledgers),
             "max_drawdown_pct": max(item["max_drawdown_pct"] for item in ledgers),
             "max_single_day_loss": min(item["max_single_day_loss"] for item in ledgers),
             "cumulative_fees": sum(item["cumulative_fees"] for item in ledgers),
             "cumulative_slippage": sum(item["cumulative_slippage"] for item in ledgers),
             "trading_days": sum(item["trading_days"] for item in ledgers),
             "rejected_actions": sum(item["rejected_actions"] for item in ledgers),
             "risk_limited_actions": sum(item["risk_limited_actions"] for item in ledgers),
             "ledgers": ledgers}]
