"""Env v6: this directory owns the contract and host calculations."""
from __future__ import annotations
from copy import deepcopy
from datetime import date
import json
import math
import re
from pathlib import Path
from env.ids import *
from .settlement import RULES as TRADING_RULES_V3

ENVIRONMENT_ID = 'env-v6'
ROOT = Path(__file__).resolve().parent
TRADING_DECISION_FIELDS = ("buy_long", "buy_short", "sell_long", "sell_short")
TRADING_RULES = json.loads((ROOT / 'references/legacy-trading-rules.json').read_text())

def _raw_spec():
    spec = json.loads((ROOT / 'environment.json').read_text())
    spec['injection_prompt'] = (ROOT / spec.pop('injection_prompt_file')).read_text()
    return spec

ENVIRONMENT_SPECS = {ENVIRONMENT_ID: _raw_spec()}

def normalize_environment_id(value):
    value = ENVIRONMENT_ID if value is None else LEGACY_ENV_IDS.get(value, value)
    if value != ENVIRONMENT_ID:
        raise ValueError("环境与所属 Env 目录不一致")
    return value

def environment_spec(environment_id=ENVIRONMENT_ID):
    from .agents.contract import agent_contract
    normalize_environment_id(environment_id)
    spec = _raw_spec()
    spec.update(agent_contract(spec))
    return spec

def environment_injection(environment_id=ENVIRONMENT_ID):
    return environment_spec(environment_id)["injection_prompt"]

def enforce_model_input_policy(environment_id, instruction):
    normalize_environment_id(environment_id)
    policy = json.loads((ROOT / "policy.json").read_text())
    for filename in policy['required_prompts']:
        text = (ROOT / 'prompts' / filename).read_text()
        if text not in instruction:
            instruction += '\n' + text
    return instruction

def _bmk_cutoff(case, supplemental):
    """Use the Env host's existing retrieval boundary, never a new deadline."""
    from front_end.timezones import parse_timestamp, utc8_timestamp
    supplied = (supplemental or {}).get('retrieval_boundary') or case.get('retrieval_boundary')
    if supplied and supplied.get('allowed') is False:
        raise ValueError('Env 截止时间未通过时间核验')
    if case.get('retrieval_time_policy'):
        from mcp.time_gate_agent.local import LocalTimeGate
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

def inject_bmk_question(case, environment_id=ENVIRONMENT_ID, supplemental=None, output_instruction=None):
    """Run the selected Env's question-generation agent."""
    from .agents.question_generation import QuestionGenerationAgent
    return QuestionGenerationAgent(environment_id).generate(case, supplemental, output_instruction)

def _inject_bmk_slots(case, environment_id=ENVIRONMENT_ID, supplemental=None, output_instruction=None):
    """Host-owned assembly used exclusively by the question-generation agent."""
    from bmk.bmk_templates import question_template, TEMPLATE_VERSION
    from front_end.timezones import utc8_record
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

def project_environment_question(case, environment_id=ENVIRONMENT_ID):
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

def extract_v7_signal(output):
    """Keep the forecast independent of the v5 trade signal, including on replay."""
    value = _structured_output(output)
    direction = value.get('next_day_direction')
    if not isinstance(direction, str) or direction not in ('up', 'down', 'flat'):
        raise ValueError('Env v7 必须额外输出 next_day_direction（up、down 或 flat）')
    if value.get('signal_direction', value.get('direction')) not in ('long', 'short', 'flat'):
        raise ValueError('Env v7 direction 必须为 long、short 或 flat')
    decision = extract_v3_signal(value)
    decision.update(next_day_direction=direction, predicted_direction=direction,
                    signal_protocol=ENVIRONMENT_SPECS[ENV_V7]['output_protocol'])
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
        from .native_settlement import rules_for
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
            from env.env_v3.settlement import _margin, _fees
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
        from .native_settlement import evaluate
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
        from .native_settlement import aggregate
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
