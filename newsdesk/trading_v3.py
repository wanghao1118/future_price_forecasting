"""v0.2 host-owned ledgers with model-owned direction signals.

Settlement inputs are supplied by the host, never by model output. Missing
historical fees, FX or margin data leave a locked signal pending settlement.
"""

from copy import deepcopy
import math
from statistics import stdev
from newsdesk.trading_v3_reference import MARGINS

VERSION = '黄金与原油期货交易台规则-v0.2'
INITIAL_CAPITAL = 5_000_000.0
PATHS = ('risk-base', 'risk-stress', 'fixed-base', 'fixed-stress')
RULES = {
    'AU': dict(name='沪金 AU', currency='CNY', contract_multiplier=1000, tick_size=0.02),
    'SC': dict(name='原油 SC', currency='CNY', contract_multiplier=1000, tick_size=0.1),
    'WTI': dict(name='WTI 原油 CL', currency='USD', contract_multiplier=1000, tick_size=0.01),
    'BRENT': dict(name='Brent 原油', currency='USD', contract_multiplier=1000, tick_size=0.01),
    'GC': dict(name='COMEX 黄金 GC', currency='USD', contract_multiplier=100, tick_size=0.1),
}
for _rule in RULES.values():
    _rule.update(initial_capital=INITIAL_CAPITAL, base_slippage_ticks=1, stress_slippage_ticks=2,
                 daily_risk_budget=0.005, event_risk_budget=0.0025, volatility_window=20,
                 max_exposure_ratio=1.0, max_margin_ratio=0.30, account_currency=_rule['currency'])
for _market, _margin_reference in MARGINS.items():
    RULES[_market]['reference_margin'] = deepcopy(_margin_reference)


class PendingSettlement(ValueError):
    pass


def market_for(question):
    market = str(question.get('family') or '').upper()
    market = {'CL': 'WTI'}.get(market, market)
    if market not in RULES:
        raise ValueError('Env v3 支持 AU、SC、WTI、Brent 和 GC，不能借用其他品种参数')
    return market


def number(value, label, positive=False, nonnegative=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise PendingSettlement('缺少或无效的' + label)
    if (positive and value <= 0) or (nonnegative and value < 0):
        raise PendingSettlement('无效的' + label)
    return float(value)


def initial_state(question):
    market = market_for(question)
    currency = (question.get('trading_v3') or {}).get('account_currency', 'CNY')
    if currency not in ('CNY', RULES[market]['currency']):
        raise ValueError('Env v3 账户币种与品种不匹配')
    return dict(family=question.get('family'), market=market, currency=currency, initial_capital=INITIAL_CAPITAL,
                cash=INITIAL_CAPITAL, equity=INITIAL_CAPITAL, position={'long': 0, 'short': 0},
                settled_through=None, settled_days=0, cumulative_profit=0, cumulative_fees=0,
                cumulative_slippage=0, max_drawdown_pct=0,
                v3_paths={key: dict(equity=INITIAL_CAPITAL, peak=INITIAL_CAPITAL, position=None,
                                   cumulative_fees=0, cumulative_slippage=0, trading_days=0,
                                   max_drawdown_pct=0, max_single_day_loss=0) for key in PATHS},
                volatility_history=[])


def _fx(meta, target):
    rate = number(meta.get('fx_rate'), '结算日人民币汇率中间价', positive=True)
    day = meta.get('fx_date')
    if not isinstance(day, str) or day > target or not meta.get('fx_source'):
        raise PendingSettlement('缺少结算日或此前最近公布日的汇率日期与来源')
    if meta.get('fx_is_latest') is not True:
        raise PendingSettlement('尚未核验结算汇率为当日或此前最近公布日中间价')
    return rate


def _fees(meta, market, closing='close_today'):
    fees = meta.get('fees') or {}
    broker = number(fees.get('broker_per_side', 2), '公司每边手续费', nonnegative=True)
    if fees.get('account_total_includes_exchange'):
        return (number(fees.get('account_open'), '账户开仓含费总额', nonnegative=True),
                number(fees.get('account_' + closing), '账户平仓含费总额', nonnegative=True), 'account-inclusive')
    if market in ('WTI', 'BRENT'):
        opening = number(fees.get('exchange_open', 1.5), '交易所开仓费', nonnegative=True)
        close = number(fees.get('exchange_' + closing, 1.5), '交易所平仓费', nonnegative=True)
        source = fees.get('source') or 'document-permitted-simulation-default'
    else:
        opening = number(fees.get('exchange_open'), '当日月份合约开仓费', nonnegative=True)
        close = number(fees.get('exchange_' + closing), '当日月份合约平仓费', nonnegative=True)
        source = fees.get('source')
        if not source:
            raise PendingSettlement('缺少当日月份合约手续费来源')
    return opening + broker, close + broker, source


def _margin(meta, market, price, fx, side=1):
    margin = meta.get('margin') or {}
    if market in ('AU', 'SC'):
        rate = margin.get('broker_rate')
        if rate is None:
            rate = number(margin.get('exchange_rate'), '交易所保证金率', positive=True) + 0.03
        return price * 1000 * fx * number(rate, '公司保证金率', positive=True)
    suffix = '_long' if side > 0 else '_short'
    amount = margin.get('broker_initial_per_lot' + suffix, margin.get('broker_initial_per_lot'))
    if amount is None:
        amount = number(margin.get('clearing_initial_per_lot' + suffix, margin.get('clearing_initial_per_lot')),
                        '清算所每手初始保证金', positive=True) * 1.3
    return number(amount, '公司每手初始保证金', positive=True) * fx


def _volatility(question, state, contract):
    """Only earlier completed, same-month observations; never target-day OHLC."""
    if (market_for(question) == 'GC' and question.get('series_type') != 'single_month'
            and not (question.get('trading_v3') or {}).get('volatility_contract_code')):
        return 0, 0
    history = list((question.get('trading_v3') or {}).get('history') or []) + state['volatility_history']
    samples = {}
    for row in history:
        day = row.get('date', '')
        if (not day or day > question['input_date'] or day >= question['target_date']
                or row.get('contract_code') != contract):
            continue
        try:
            opening = number(row.get('open'), '历史开盘价', positive=True)
            closing = number(row.get('exit'), '历史出场参考价', positive=True)
        except PendingSettlement:
            continue
        samples[day] = closing - opening
    values = [samples[day] for day in sorted(samples)[-20:]]
    return (stdev(values) if len(values) == 20 else 0), len(values)


def _daily_path(key, previous, signal, question, actual, meta, rules, state):
    path = deepcopy(previous)
    market, target = market_for(question), question['target_date']
    multiplier = rules['contract_multiplier']
    contract = meta.get('contract_code') or question.get('contract_code')
    opening = number(actual.get('open'), '目标日开盘参考价')
    closing = actual.get('settlement') if market in ('WTI', 'BRENT', 'GC') else actual.get('close')
    deviations = list(meta.get('deviations') or [])
    if closing is None and market in ('WTI', 'BRENT', 'GC'):
        closing = actual.get('close')
        deviations.append('daily_close_instead_of_exchange_settlement')
    closing = number(closing, '目标日出场参考价', positive=market in ('AU', 'SC', 'GC'))
    if question.get('series_type') != 'single_month' or not meta.get('contract_selection_verified'):
        deviations.append('contract_selection_or_single_month_data_unverified')
    if not meta.get('clock_verified'):
        deviations.append('inherited_v2_clock_not_verified_against_v0.2')
    if not meta.get('execution_constraints_verified'):
        deviations.append('daily_bar_execution_constraints_unverified')
    if meta.get('preopen_price') is None:
        deviations.append('current_close_instead_of_latest_visible_settlement')
    account_currency = state.get('currency', 'CNY')
    needs_fx = rules['currency'] == 'USD' and account_currency == 'CNY'
    fx = _fx(meta, target) if needs_fx else 1.0
    sigma, samples = _volatility(question, state, meta.get('volatility_contract_code') or contract)
    if market == 'GC' and question.get('series_type') != 'single_month' and not meta.get('volatility_contract_code'):
        deviations.append('same_month_volatility_history_unverified')
    budget_ratio = 0.0025 if meta.get('event_scenario') and meta.get('registered_event_in_holding_window') else 0.005
    slippage = rules['tick_size'] * (2 if key.endswith('stress') else 1)
    equity_before = path['equity']
    requested = executed = 0
    pnl_native = fees_native = slippage_native = 0.0
    fee_source = None
    margin_per_lot = None
    status = 'strategy_flat' if signal == 0 else 'risk_rejected'
    position = path['position']
    trades = []
    # A blocked exit is marked to market and occupies this account until a
    # confirmed fill. No fresh opening order is submitted on the recovery day.
    if position:
        if position['contract_code'] != contract:
            raise PendingSettlement('未平头寸需要原月份合约行情，不能用新月份行情结算')
        lots, side = position['lots'], position['side']
        fill = meta.get('carry_exit_can_fill', True)
        reference = number(meta.get('carry_exit_price', opening), '优先退出参考价') if fill else closing
        pnl_native = side * lots * multiplier * (reference - position['mark_price'])
        if fill:
            _, fee, fee_source = _fees(meta, market, 'close_previous')
            fees_native = lots * fee
            slippage_native = lots * multiplier * slippage
            pnl_native -= slippage_native
            path['position'] = None
            trades.append(dict(action='priority_exit', lots=lots, price=reference - side * slippage))
        else:
            path['position']['mark_price'] = closing
        status = 'priority_exit' if fill else 'exit_unfilled_marked_to_market'
    else:
        valid_price = opening > 0
        sizing_fx = number(meta.get('preopen_fx_rate'), '盘前可见汇率', positive=True) if needs_fx and signal else 1.0
        if signal and valid_price:
            if key.startswith('fixed'):
                requested = 1
            elif sigma > 0:
                requested = max(0, math.floor(equity_before * budget_ratio / (sigma * multiplier * sizing_fx)))
        if signal and not valid_price:
            status = 'nonpositive_reference_no_new_position'
        if signal and not requested and key.startswith('risk') and valid_price:
            status = 'insufficient_or_zero_volatility'
        if requested:
            # Both pre-session estimates and opening-gap checks bind. FX used
            # for the estimate must be the latest rate visible before cutoff.
            preopen = number(meta.get('preopen_price', question.get('current_price')), '盘前可见结算参考价', positive=True)
            prefx = number(meta.get('preopen_fx_rate'), '盘前可见汇率', positive=True) if needs_fx else 1.0
            caps = [requested]
            if account_currency != 'CNY' and any(meta.get(key) for key in ('reserved_exposure_cny', 'reserved_margin_cny')):
                raise PendingSettlement('美元账本不能使用人民币额度占用')
            occupied_exposure = number(meta.get('reserved_exposure_account', meta.get('reserved_exposure_cny', 0)), '已占名义敞口', nonnegative=True)
            occupied_margin = number(meta.get('reserved_margin_account', meta.get('reserved_margin_cny', 0)), '已占保证金', nonnegative=True)
            for price, rate in ((preopen, prefx), (opening, prefx)):
                margin_per_lot = _margin(meta, market, price, rate, signal)
                caps.extend([math.floor(max(0, equity_before - occupied_exposure) / (price * multiplier * rate)),
                             math.floor(max(0, equity_before * 0.30 - occupied_margin) / margin_per_lot)])
            for field in ('position_limit', 'opening_limit'):
                if meta.get(field) is not None:
                    caps.append(math.floor(number(meta[field], field, nonnegative=True)))
            executed = max(0, min(caps))
            rejected = any(meta.get(flag) for flag in ('halted', 'duplicate_signal', 'expired_signal', 'price_out_of_bounds', 'entry_limit_locked', 'entry_halted'))
            if rejected or meta.get('entry_can_fill') is False:
                executed = 0
                status = 'entry_rejected_or_unfilled'
            if executed:
                open_fee, close_fee, fee_source = _fees(meta, market)
                close_fill = meta.get('exit_can_fill', True)
                fees_native = executed * (open_fee + (close_fee if close_fill else 0))
                slippage_native = executed * multiplier * slippage * (2 if close_fill else 1)
                pnl_native = signal * executed * multiplier * (closing - opening) - slippage_native
                trades.append(dict(action='buy_long' if signal > 0 else 'buy_short', lots=executed,
                                   entry=opening + signal * slippage,
                                   exit=closing - signal * slippage if close_fill else None))
                status = 'filled' if close_fill else 'exit_unfilled_marked_to_market'
                if not close_fill:
                    path['position'] = dict(contract_code=contract, lots=executed, side=signal, mark_price=closing)
    net = (pnl_native - fees_native) * fx
    path['equity'] += net
    path['peak'] = max(path['peak'], path['equity'])
    drawdown = (path['peak'] - path['equity']) / path['peak'] * 100
    path['max_drawdown_pct'] = max(path['max_drawdown_pct'], drawdown)
    path['max_single_day_loss'] = min(path['max_single_day_loss'], net)
    path['cumulative_fees'] += fees_native * fx
    path['cumulative_slippage'] += slippage_native * fx
    path['trading_days'] += bool(trades)
    daily = dict(date=target, market=market, contract_code=contract, path=key, status=status, signal=signal,
                 requested_lots=requested, executed_lots=executed, volatility=sigma, volatility_samples=samples,
                 budget_ratio=budget_ratio, net_pnl=net, equity=path['equity'], fees=fees_native * fx,
                 slippage=slippage_native * fx, currency=account_currency, native_currency=rules['currency'], native_pnl=pnl_native,
                 native_fees=fees_native, native_slippage=slippage_native, native_net_pnl=pnl_native - fees_native,
                 fx_rate=fx, fx_date=meta.get('fx_date'), fx_source=meta.get('fx_source'), fee_source=fee_source,
                 margin_source=(meta.get('margin') or {}).get('source'),
                 margin_per_lot=margin_per_lot, margin_policy=(meta.get('margin') or {}).get('policy'),
                 margin_reference_date=(meta.get('margin') or {}).get('reference_date'),
                 margin_reference_expiry=(meta.get('margin') or {}).get('reference_expiry'),
                 parameter_contract_code=meta.get('parameter_contract_code'),
                 volatility_contract_code=meta.get('volatility_contract_code') or contract,
                 data_source=meta.get('data_source'), rollover_method=meta.get('rollover_method'),
                 return_pct=net / equity_before * 100 if equity_before else 0,
                 drawdown_pct=drawdown, position=deepcopy(path['position']), trades=trades,
                 deviations=deviations, eligible_for_ranking=not deviations)
    return path, daily


def evaluate_v3(output, question, actual, account_state=None):
    from newsdesk.trading_environment import extract_v3_signal
    decision = extract_v3_signal(output)
    market = market_for(question)
    state = deepcopy(account_state or initial_state(question))
    if state['market'] != market:
        raise ValueError('Env v3 账户市场不一致')
    if state.get('currency', 'CNY') != initial_state(question)['currency']:
        raise ValueError('Env v3 账户币种不一致，不能混用历史账本')
    if state.get('settled_through') and state['settled_through'] >= question['target_date']:
        raise ValueError('同一账户同一交易日不能重复结算')
    if state.get('settled_through') and state['settled_through'] > question['input_date']:
        raise ValueError('账户快照包含未来结算结果')
    signal = 1 if decision['buy_long'] else -1 if decision['buy_short'] else 0
    meta = deepcopy(question.get('trading_v3') or {})
    meta.update(deepcopy(actual.get('trading_v3') or {}))
    for key in ('preopen_price', 'preopen_fx_rate', 'account_currency', 'event_scenario', 'registered_event_in_holding_window'):
        if key in (question.get('trading_v3') or {}):
            meta[key] = question['trading_v3'][key]
        else:
            meta.pop(key, None)
    daily = {}
    try:
        for key in PATHS:
            state['v3_paths'][key], daily[key] = _daily_path(key, state['v3_paths'][key], signal, question,
                                                           actual, meta, RULES[market], state)
    except PendingSettlement as exc:
        return dict(predicted=decision, actual=deepcopy(actual), status='predicted_pending',
                    settlement_status='awaiting_rule_data', settlement_reason=str(exc), rules_version=VERSION)
    main, row = state['v3_paths']['risk-base'], daily['risk-base']
    state.update(cash=main['equity'], equity=main['equity'], settled_through=question['target_date'],
                 settled_days=state['settled_days'] + 1, cumulative_profit=main['equity'] - INITIAL_CAPITAL,
                 cumulative_fees=main['cumulative_fees'], cumulative_slippage=main['cumulative_slippage'],
                 max_drawdown_pct=main['max_drawdown_pct'],
                 position={'long': (main['position'] or {}).get('lots', 0) if (main['position'] or {}).get('side') == 1 else 0,
                           'short': (main['position'] or {}).get('lots', 0) if (main['position'] or {}).get('side') == -1 else 0})
    exit_price = actual.get('settlement', actual.get('close')) if market in ('WTI', 'BRENT', 'GC') else actual.get('close')
    state['volatility_history'].append(dict(date=question['target_date'], contract_code=meta.get('observed_contract_code') or row['contract_code'], open=actual.get('open'), exit=exit_price))
    state['volatility_history'] = state['volatility_history'][-100:]
    metrics = dict(profit=row['net_pnl'], final_equity=main['equity'], total_return_pct=row['return_pct'],
                   cumulative_fees=row['fees'], cumulative_slippage=row['slippage'], trading_days=bool(row['trades']),
                   max_drawdown_pct=main['max_drawdown_pct'], max_single_day_loss=min(0, row['net_pnl']),
                   rejected_actions=int(row['status'] == 'entry_rejected_or_unfilled'),
                   risk_limited_actions=int(row['executed_lots'] < row['requested_lots']))
    return dict(predicted=decision, actual=deepcopy(actual), status='success', settlement_status='settled',
                rules_version=VERSION, trade_metrics=metrics, v3_daily=daily, account_state_after=state,
                entry_price_basis='target_open', eligible_for_ranking=all(r['eligible_for_ranking'] for r in daily.values()))


def trading_context(question, history):
    state = initial_state(question)
    sources, last = [], None
    for previous, result in sorted(history, key=lambda pair: (pair[0]['target_date'], pair[0]['case_id'])):
        if previous.get('family') != question.get('family'):
            raise ValueError('上一题账户市场不一致')
        if previous['target_date'] > question['input_date']:
            raise ValueError('上一题尚未到达可结算交易日，不能生成下一题')
        if result.get('status') != 'success' or not isinstance(result.get('actual'), dict):
            raise ValueError('上一题尚未成功结算，不能生成下一题：' + previous['case_id'])
        score = evaluate_v3(result['predicted'], previous, result['actual'], state)
        if score['status'] != 'success':
            raise ValueError('上一题尚未成功结算：' + score['settlement_reason'])
        state, last = score['account_state_after'], score['v3_daily']['risk-base']
        sources.append(previous['case_id'])
    summary = (dict(case_id=sources[-1], target_date=last['date'], status='settled', net_pnl=last['net_pnl'],
                    final_equity=last['equity'], fees=last['fees'], slippage=last['slippage']) if last else None)
    return dict(account_state=state, previous_evaluation=summary,
                account_dependency=dict(status='settled' if sources else 'initial', source_case_ids=sources))


def aggregate_v3(cases, questions):
    """Separate each market and path; never rank an average across markets."""
    rows = {row['case_id']: row for row in cases}
    metrics = []
    for market in sorted({market_for(q) for q in questions}):
        selected = sorted([q for q in questions if market_for(q) == market], key=lambda q: q['target_date'])
        good = [rows[q['case_id']] for q in selected if rows.get(q['case_id'], {}).get('status') == 'success']
        pending = sum(rows.get(q['case_id'], {}).get('status') == 'predicted_pending' for q in selected)
        failed = sum(rows.get(q['case_id'], {}).get('status') == 'failed' for q in selected)
        for path in PATHS:
            days = [r['v3_daily'][path] for r in good if path in r.get('v3_daily', {})]
            initial = (days[0]['equity'] - days[0]['net_pnl']) if days else INITIAL_CAPITAL
            final = days[-1]['equity'] if days else initial
            metrics.append(dict(metric='trading_environment', environment_id='env-v3', rules_version=VERSION,
                                family=market, market=market, currency=days[0].get('currency', 'CNY') if days else initial_state(selected[0])['currency'], path=path,
                                count=len(days), total=len(selected), pending=pending, failed=failed,
                                eligible_for_ranking=len(days) == len(selected) and all(d['eligible_for_ranking'] for d in days),
                                initial_capital=initial, final_equity=final, profit=final - initial,
                                total_return_pct=(final / initial - 1) * 100,
                                max_drawdown_pct=max((d['drawdown_pct'] for d in days), default=0),
                                max_single_day_loss=min([0] + [d['net_pnl'] for d in days]),
                                cumulative_fees=sum(d['fees'] for d in days), cumulative_slippage=sum(d['slippage'] for d in days),
                                trading_days=sum(bool(d['trades']) for d in days), daily=days))
    return metrics
