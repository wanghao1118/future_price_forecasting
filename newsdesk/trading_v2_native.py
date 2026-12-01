"""Opt-in Env v2 ledgers using frozen native-currency host parameters.

The model still chooses all four action quantities. Only account currency,
contract parameters and margin funding are shared with the Env v3 comparison.
Legacy runs without this host binding keep their original settlement rules.
"""

from copy import deepcopy

POLICY = 'env-v2-native-margin-v1'


def rules_for(market):
    from newsdesk.trading_environment import TRADING_RULES
    from newsdesk.trading_v3 import RULES
    if market not in ('AU', 'SC', 'WTI', 'BRENT'):
        raise ValueError('Env v2 原币账户不支持该品种')
    if market in TRADING_RULES:
        rules = deepcopy(TRADING_RULES[market])
    else:
        rules = dict(name=RULES[market]['name'], currency='USD', unit='桶',
                     exchange='NYMEX' if market == 'WTI' else 'ICE',
                     contract_multiplier=1000, tick_size=0.01,
                     base_slippage_ticks=1, stress_slippage_ticks=2,
                     exchange_open_fee=1.5, exchange_close_fee=1.5,
                     broker_fee_per_side=2.0, initial_capital=5_000_000.0,
                     max_exposure_ratio=1.0)
    rules.pop('margin_rate', None)
    rules.update(account_policy=POLICY, max_margin_ratio=0.30)
    return rules


def parameters(question, actual=None):
    meta = deepcopy(question.get('trading_v2') or {})
    if not meta:
        raise ValueError('Env v2 原币账户缺少冻结宿主参数')
    from newsdesk.trading_v3 import market_for
    market = market_for(question)
    if meta.get('account_currency') != rules_for(market)['currency']:
        raise ValueError('Env v2 原币账户币种与品种不一致')
    settlement = (actual or {}).get('trading_v2') or {}
    if 'account_currency' in settlement or 'account_policy' in settlement:
        raise ValueError('结算数据不能更改账户币种或规则')
    meta.update(deepcopy(settlement))
    return meta


def bar_for(question, actual):
    actual = actual or {}
    return dict(date=actual.get('target_date') or question['target_date'],
                open=actual.get('open') or question.get('current_price'),
                high=actual.get('high'), low=actual.get('low'), close=actual.get('close'))


def evaluate(decision, question, actual, initial_capital=None):
    from newsdesk.trading_environment import simulate_trading
    from newsdesk.trading_v3 import market_for
    meta = parameters(question, actual)
    result = simulate_trading([bar_for(question, actual)], [decision], market=market_for(question),
                              initial_capital=initial_capital, host_parameters=[meta])
    keys = ('profit', 'final_equity', 'total_return_pct', 'cumulative_fees',
            'cumulative_slippage', 'trading_days', 'max_drawdown_pct',
            'max_single_day_loss', 'rejected_actions', 'risk_limited_actions', 'currency')
    return dict(predicted=decision, actual=actual, trading_v2=meta,
                trade_metrics={key: result[key] for key in keys},
                v2_daily=result['daily'][0],
                entry_price_basis='target_open' if actual.get('open') is not None else 'current_close_fallback')


def context(question, history=()):
    from newsdesk.trading_environment import simulate_trading
    from newsdesk.trading_v3 import market_for
    market = market_for(question)
    meta = parameters(question)
    rules = rules_for(market)
    bars, decisions, params, sources = [], [], [], []
    for previous, result in sorted(history, key=lambda pair: (pair[0]['target_date'], pair[0]['case_id'])):
        if previous.get('family') != question.get('family'):
            raise ValueError('上一题账户市场不一致')
        if previous['target_date'] > question['input_date']:
            raise ValueError('上一题尚未到达可结算交易日，不能生成下一题')
        if result.get('status') != 'success' or not isinstance(result.get('actual'), dict):
            raise ValueError('上一题尚未成功结算，不能生成下一题：' + previous['case_id'])
        old_meta = parameters(previous, result['actual'])
        if not result.get('trading_v2') or old_meta['account_currency'] != meta['account_currency']:
            raise ValueError('不能混用不同规则或币种的账户')
        if result['trading_v2'] != old_meta:
            raise ValueError('已结算宿主参数与冻结参数不一致')
        bars.append(bar_for(previous, result['actual']))
        decisions.append(result['predicted'])
        params.append(old_meta)
        sources.append(previous['case_id'])
    ledger = simulate_trading(bars, decisions, market=market, host_parameters=params) if bars else None
    equity = ledger['final_equity'] if ledger else rules['initial_capital']
    state = dict(family=question['family'], market=market, currency=rules['currency'], account_policy=POLICY,
                 initial_capital=rules['initial_capital'], cash=equity, equity=equity,
                 position=dict(long=0, short=0), settled_through=bars[-1]['date'] if bars else None,
                 settled_days=len(bars), cumulative_profit=ledger['profit'] if ledger else 0,
                 cumulative_fees=ledger['cumulative_fees'] if ledger else 0,
                 cumulative_slippage=ledger['cumulative_slippage'] if ledger else 0,
                 max_drawdown_pct=ledger['max_drawdown_pct'] if ledger else 0)
    last = ledger['daily'][-1] if ledger else None
    previous = (dict(case_id=sources[-1], target_date=last['date'], status='settled',
                     net_pnl=round(last['net_pnl'], 2), final_equity=round(last['equity'], 2),
                     fees=round(last['fees'], 2), slippage=round(last['slippage'], 2)) if last else None)
    return dict(account_state=state, previous_evaluation=previous,
                account_dependency=dict(status='settled' if bars else 'initial', source_case_ids=sources))


def aggregate(cases, questions, initial_capital=5_000_000.0):
    from newsdesk.trading_environment import simulate_trading
    from newsdesk.trading_v3 import market_for
    question_map = {q['case_id']: q for q in questions}
    metrics = []
    for family in sorted({q['family'] for q in questions}):
        expected = {q['case_id'] for q in questions if q['family'] == family}
        rows = [r for r in cases if r.get('case_id') in expected]
        success = [r for r in rows if r.get('status') == 'success']
        pending = sum(r.get('status') == 'predicted_pending' for r in rows)
        failed = sum(r.get('status') == 'failed' for r in rows)
        market = market_for(dict(family=family))
        metric = dict(metric='trading_environment', environment_id='env-v2', family=family,
                      currency=rules_for(market)['currency'], account_policy=POLICY,
                      count=len(success), total=len(expected), pending=pending, failed=failed,
                      initial_capital=initial_capital, eligible_for_ranking=False)
        if success:
            bars, decisions, params = [], [], []
            for row in sorted(success, key=lambda r: question_map[r['case_id']]['target_date']):
                if not row.get('trading_v2'):
                    raise ValueError('不能混用历史与原币 Env v2 账本')
                bars.append(bar_for(question_map[row['case_id']], row['actual']))
                decisions.append(row['predicted'])
                params.append(row['trading_v2'])
            ledger = simulate_trading(bars, decisions, market=market, initial_capital=initial_capital,
                                      host_parameters=params)
            metric.update({k: v for k, v in ledger.items() if k not in ('rules', 'daily')})
            metric['ledgers'] = [ledger]
        metrics.append(metric)
    return metrics
