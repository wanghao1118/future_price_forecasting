from copy import deepcopy

class EvaluationAgent:
    def __init__(self, environment_id):
        from ..service import normalize_environment_id
        self.environment_id = normalize_environment_id(environment_id)

    def evaluate_search(self, question, trace, directory, bundle, *, record=None, caller=None):
        from ..search_scoring import evaluate_search
        return evaluate_search(question, trace, directory, bundle, record=record, caller=caller)

    def evaluate(self, output, question, actual, initial_capital=None, account_state=None):
        from ..service import ENV_V2, ENV_V8, V3_ENV_IDS, evaluate_trade_case
        if self.environment_id == ENV_V8:
            from ..next_day import evaluate_v8
            return evaluate_v8(output, question, actual, account_state)
        if self.environment_id in V3_ENV_IDS:
            from ..settlement import evaluate_v3
            return evaluate_v3(output, question, actual, account_state)
        if self.environment_id == ENV_V2:
            return evaluate_trade_case(output, question, actual, initial_capital=initial_capital)
        from ..prediction import evaluate_forecast
        return evaluate_forecast(output, actual, question.get('current_price'))

    def trading_context(self, question, history=()):
        """Rebuild one account from earlier settled decisions; return no raw truth."""
        from ..service import V3_ENV_IDS, TRADING_RULES, simulate_trading
        if self.environment_id in V3_ENV_IDS:
            from ..settlement import trading_context
            return trading_context(question, history)
        if question.get('trading_v2'):
            from ..native_settlement import context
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
