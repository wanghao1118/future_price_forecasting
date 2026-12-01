from copy import deepcopy
from datetime import date, timedelta
from pathlib import Path
from statistics import stdev
import tempfile
import unittest
from unittest import mock

from newsdesk.trading_environment import ENV_V2, ENV_V3, environment_spec, normalize_environment_id
from newsdesk.trading_v3 import PATHS, aggregate_v3, evaluate_v3, initial_state
from newsdesk.environment_agents import EvaluationAgent, QuestionGenerationAgent
from newsdesk.evaluation import (EvaluationManager, output_schema_for_environment,
                                extract_output_for_environment, read_json)
from newsdesk.experiments import _codex_schema
from newsdesk.tests.test_evaluation import FakeBenchmark, FakeNews, FakePredictor, question


def action(long=1, short=0):
    return dict(buy_long=long, buy_short=short, sell_long=0, sell_short=0, reason='fixture')


def fixture(market='AU', history=True):
    foreign = market in ('WTI', 'Brent')
    opening = 70 if foreign else 500
    q = dict(question('v3-fixture', market, opening), input_date='2026-11-18', target_date='2026-11-19',
             news_cutoff_exclusive='2026-11-19',
             series_type='single_month', contract_code={'AU': 'AU2612', 'SC': 'SC2701', 'WTI': 'CLF27', 'Brent': 'BRNF27'}[market])
    q['trading_v3'] = dict(preopen_price=opening, preopen_fx_rate=6.7131,
                           contract_selection_verified=True, clock_verified=True, execution_constraints_verified=True,
                           data_source='synthetic-test-fixture', margin=dict(exchange_rate=0.12, clearing_initial_per_lot=10000),
                           fees=dict(exchange_open=20, exchange_close_today=0, exchange_close_previous=20, source='synthetic-fees'))
    if foreign:
        q['trading_v3'].update(fees={}, fx_rate=6.7131, fx_date='2026-11-19', fx_source='synthetic-fx', fx_is_latest=True)
    if history:
        q['trading_v3']['history'] = [dict(date=(date(2026, 10, 1) + timedelta(days=i)).isoformat(),
            contract_code=q['contract_code'], open=opening, exit=opening + (i % 4)) for i in range(20)]
    actual = dict(open=opening, close=opening + 1, high=opening + 2, low=opening - 1, target_date=q['target_date'])
    if foreign:
        actual['settlement'] = opening + 1
    return q, actual


class TradingV3Test(unittest.TestCase):
    def test_comex_gold_uses_100_ounce_multiplier_and_own_dollar_fees(self):
        q, actual = fixture('AU')
        q.update(family='GC',contract_code='GCZ26',currency='USD',current_price=4000)
        q['trading_v3'].update(account_currency='USD',preopen_price=4000,
            margin=dict(clearing_initial_per_lot=21468),
            fees=dict(exchange_open=1.65,exchange_close_today=1.65,exchange_close_previous=1.65,
                      broker_per_side=2,source='synthetic-gc-fees'))
        q['trading_v3']['history'] = [dict(row,contract_code='GCZ26') for row in q['trading_v3']['history']]
        actual.update(open=4000,close=4010,settlement=4010,high=4020,low=3990)
        long = evaluate_v3({'direction':'long'},q,actual)
        short = evaluate_v3({'direction':'short'},q,actual)
        self.assertEqual(long['status'],'success')
        self.assertEqual(long['account_state_after']['currency'],'USD')
        self.assertAlmostEqual(long['v3_daily']['fixed-base']['net_pnl'],972.7)
        self.assertAlmostEqual(long['v3_daily']['fixed-stress']['net_pnl'],952.7)
        self.assertAlmostEqual(short['v3_daily']['fixed-base']['net_pnl'],-1027.3)
        self.assertEqual(long['v3_daily']['risk-base']['executed_lots'],12)
        self.assertAlmostEqual(long['v3_daily']['fixed-base']['margin_per_lot'],21468*1.3)
        continuous_q = deepcopy(q)
        continuous_q.update(series_type='dominant_continuous',contract_code='GC00Y')
        continuous_q['trading_v3']['history'] = [dict(row,contract_code='GC00Y') for row in q['trading_v3']['history']]
        continuous = evaluate_v3({'direction':'long'},continuous_q,actual)
        self.assertEqual(continuous['v3_daily']['risk-base']['executed_lots'],0)
        self.assertIn('same_month_volatility_history_unverified',continuous['v3_daily']['risk-base']['deviations'])
        self.assertAlmostEqual(continuous['v3_daily']['fixed-base']['net_pnl'],972.7)
        from newsdesk.trading_v2_native import rules_for
        with self.assertRaisesRegex(ValueError,'不支持'):
            rules_for('GC')
        pending_q = deepcopy(q)
        pending_q['trading_v3'].pop('fees')
        self.assertEqual(evaluate_v3({'direction':'long'},pending_q,actual)['settlement_status'],'awaiting_rule_data')
        pending_exit = deepcopy(actual)
        pending_exit['trading_v3'] = dict(exit_can_fill=False)
        first = evaluate_v3({'direction':'long'},q,pending_exit)
        next_q = deepcopy(q)
        next_q.update(input_date=q['target_date'],target_date='2026-11-20')
        next_actual = dict(actual,open=4012,target_date='2026-11-20')
        next_day = evaluate_v3({'direction':'short'},next_q,next_actual,first['account_state_after'])
        self.assertEqual(next_day['v3_daily']['fixed-base']['status'],'priority_exit')
        self.assertAlmostEqual(next_day['v3_daily']['fixed-base']['net_pnl'],186.35)

    def test_native_dollar_ledger_needs_no_fx_and_preserves_legacy_cny(self):
        for market in ('WTI', 'Brent'):
            q, actual = fixture(market)
            legacy = evaluate_v3(action(), q, actual)
            self.assertEqual(legacy['account_state_after']['currency'], 'CNY')
            self.assertAlmostEqual(legacy['v3_daily']['fixed-base']['net_pnl'], 973 * 6.7131)
            q['trading_v3']['account_currency'] = 'USD'
            for field in ('fx_rate', 'fx_date', 'fx_source', 'fx_is_latest', 'preopen_fx_rate'):
                q['trading_v3'].pop(field, None)
            result = evaluate_v3(action(), q, actual)
            self.assertEqual(result['status'], 'success')
            self.assertEqual(result['account_state_after']['currency'], 'USD')
            self.assertEqual(result['account_state_after']['initial_capital'], 5000000)
            self.assertEqual(result['v3_daily']['fixed-base']['net_pnl'], 973)
            self.assertEqual(result['v3_daily']['fixed-base']['margin_per_lot'], 13000)
            self.assertEqual(aggregate_v3([dict(result, case_id=q['case_id'])], [q])[0]['currency'], 'USD')
            with self.assertRaisesRegex(ValueError, '币种'):
                evaluate_v3(action(), q, actual, legacy['account_state_after'])

    def test_direction_specific_initial_margin_caps_native_dollar_positions(self):
        q, actual = fixture('WTI')
        q['trading_v3'].update(account_currency='USD', margin=dict(
            clearing_initial_per_lot_long=1000000, clearing_initial_per_lot_short=2000000))
        long = evaluate_v3(action(), q, actual)['v3_daily']['risk-base']
        short = evaluate_v3(action(0, 1), q, actual)['v3_daily']['risk-base']
        self.assertEqual(long['margin_per_lot'], 1300000)
        self.assertEqual(long['executed_lots'], 1)
        self.assertEqual(short['margin_per_lot'], 2600000)
        self.assertEqual(short['executed_lots'], 0)

    def test_fixed_simulation_is_distinct_from_historical_known_parameters(self):
        from newsdesk.trading_v3_data import validate, PROTOCOL
        from newsdesk.evaluation import digest
        from newsdesk.trading_v3_reference import MARGINS
        q, actual = fixture('WTI')
        dataset = dict(questions=[q], labels={q['case_id']: actual})
        run = dict(dataset_snapshot_sha256=digest(dataset))
        entry = dict(sources=[MARGINS['WTI']['source']], simulation=dict(account_currency='USD',
                     margin=deepcopy(MARGINS['WTI']), deviations=['fixed-reference-simulation']))
        payload = dict(protocol=PROTOCOL, dataset_snapshot_sha256=digest(dataset), cases={q['case_id']: entry})
        self.assertEqual(validate(payload, run, dataset), payload)
        entry.update(known=dict(preopen_price=70), known_at='2026-11-25T00:00:00+00:00')
        with mock.patch('newsdesk.evaluation.retrieval_metadata', return_value={'cutoff_utc': '2026-11-19T00:00:00Z'}):
            with self.assertRaisesRegex(ValueError, '截止点前'):
                validate(payload, run, dataset)

    def test_full_case_record_displays_original_direction_signal_without_internal_lots(self):
        from newsdesk.evaluation import write_json
        with tempfile.TemporaryDirectory() as directory:
            manager = EvaluationManager(directory, FakeBenchmark(), FakeNews())
            path = Path(directory) / 'runs' / 'display-fixture'
            raw = {'direction': 'short', 'reason': 'visible reason', 'public_analysis': {'analysis_document': 'full analysis'}}
            write_json(path / 'run.json', {'trading_environment_id': ENV_V3})
            write_json(path / 'cases' / 'case' / 'result.json', {
                'case_id': 'case', 'raw_output': raw, 'predicted': action(0, 1)})
            trace = manager.get_case_trace('display-fixture', 'case')
            self.assertEqual(trace['final_answer'], raw)
            self.assertNotIn('buy_long', trace['final_answer'])
            self.assertEqual(read_json(path / 'cases' / 'case' / 'result.json')['predicted'], action(0, 1))

    def test_direction_contract_and_immutable_legacy_compatibility(self):
        self.assertEqual(normalize_environment_id('eval-v3'), ENV_V3)
        self.assertEqual(output_schema_for_environment(ENV_V3)['required'], ['direction', 'reason'])
        self.assertEqual(_codex_schema('live', ENV_V3)['required'], ['direction'])
        self.assertIn('buy_long', output_schema_for_environment(ENV_V2)['required'])
        self.assertNotIn('buy_long', environment_spec(ENV_V3)['output_schema'])
        for direction, buy_long, buy_short in [('long', 1, 0), ('short', 0, 1), ('flat', 0, 0)]:
            output = dict(direction=direction, reason='fixture', public_analysis={'analysis_document': 'complete analysis'})
            signal = extract_output_for_environment(output, ENV_V3)
            self.assertEqual((signal['buy_long'], signal['buy_short']), (buy_long, buy_short))
            self.assertEqual(signal['signal_protocol'], 'env-v3-direction-v1')
            q, actual = fixture('WTI')
            result = evaluate_v3(output, q, actual)
            self.assertEqual(result['status'], 'success')
            self.assertEqual(result['v3_daily']['fixed-base']['executed_lots'], int(direction != 'flat'))
        self.assertEqual(extract_output_for_environment(action(100), ENV_V3)['buy_long'], 100)
        for output in (action(-1), action(1, 1), dict(buy_long=1), dict(direction='up'), dict(direction=True)):
            with self.assertRaises(ValueError):
                extract_output_for_environment(output, ENV_V3)

    def test_document_au_and_wti_examples_base_and_stress(self):
        q, actual = fixture()
        score = evaluate_v3(action(99), q, actual)
        self.assertEqual(score['status'], 'success')
        fixed = score['v3_daily']['fixed-base']
        self.assertEqual(fixed['net_pnl'], 936)
        self.assertEqual(fixed['fees'], 24)
        self.assertEqual(fixed['slippage'], 40)
        self.assertEqual(fixed['executed_lots'], 1)
        self.assertEqual(score['v3_daily']['fixed-stress']['net_pnl'], 896)
        q, actual = fixture('WTI')
        score = evaluate_v3(action(), q, actual)
        fixed = score['v3_daily']['fixed-base']
        self.assertEqual(fixed['native_net_pnl'], 973)
        self.assertAlmostEqual(fixed['net_pnl'], 6531.8463)
        self.assertEqual(fixed['native_fees'], 7)
        self.assertEqual(fixed['native_slippage'], 20)
        self.assertEqual(score['v3_daily']['fixed-stress']['native_net_pnl'], 953)
        self.assertEqual(fixed['fee_source'], 'document-permitted-simulation-default')

    def test_all_four_markets_use_their_own_ticks_and_currency(self):
        for market, cost in [('AU', 64), ('SC', 224), ('WTI', 27), ('Brent', 27)]:
            q, actual = fixture(market)
            actual.update(close=actual['open'])
            if market in ('WTI', 'Brent'):
                actual['settlement'] = actual['open']
            daily = evaluate_v3(action(), q, actual)['v3_daily']['fixed-base']
            self.assertAlmostEqual(daily['native_net_pnl'], -cost)
            self.assertEqual(daily['native_currency'], 'USD' if market in ('WTI', 'Brent') else 'CNY')

    def test_standard_sizing_and_caps_and_short(self):
        q, actual = fixture()
        sigma = stdev([i % 4 for i in range(20)])
        daily = evaluate_v3(action(), q, actual)['v3_daily']['risk-base']
        self.assertEqual(daily['requested_lots'], int(25000 / (sigma * 1000)))
        self.assertEqual(daily['executed_lots'], 10)  # 100% notional cap.
        q['trading_v3']['opening_limit'] = 2
        short = evaluate_v3(action(0, 1), q, actual)['v3_daily']['risk-base']
        self.assertEqual(short['executed_lots'], 2)
        self.assertEqual(short['net_pnl'], -2128)
        q['trading_v3']['margin'] = dict(broker_rate=0.8)
        q['trading_v3'].pop('opening_limit')
        self.assertEqual(evaluate_v3(action(), q, actual)['v3_daily']['risk-base']['executed_lots'], 3)
        q['trading_v3']['reserved_margin_cny'] = 1500000
        self.assertEqual(evaluate_v3(action(), q, actual)['v3_daily']['fixed-base']['executed_lots'], 0)

    def test_warmup_flat_and_zero_volatility(self):
        q, actual = fixture(history=False)
        result = evaluate_v3(action(), q, actual)
        self.assertEqual(result['v3_daily']['risk-base']['executed_lots'], 0)
        self.assertEqual(result['v3_daily']['fixed-base']['executed_lots'], 1)
        self.assertEqual(evaluate_v3(action(0), q, actual)['trade_metrics']['profit'], 0)
        q, actual = fixture()
        for row in q['trading_v3']['history']:
            row['exit'] = row['open']
        self.assertEqual(evaluate_v3(action(), q, actual)['v3_daily']['risk-base']['executed_lots'], 0)

    def test_future_other_month_and_target_data_cannot_change_sizing(self):
        q, actual = fixture('WTI')
        initial = evaluate_v3(action(), q, actual)['v3_daily']['risk-base']
        q['trading_v3']['history'] += [dict(date='2026-11-19', contract_code=q['contract_code'], open=1, exit=99999),
                                     dict(date='2026-11-18', contract_code='OTHER', open=1, exit=99999)]
        actual.update(settlement=1000, trading_v3=dict(fx_rate=7.5, preopen_fx_rate=1000, preopen_price=999999))
        changed = evaluate_v3(action(), q, actual)['v3_daily']['risk-base']
        self.assertEqual(initial['requested_lots'], changed['requested_lots'])
        self.assertEqual(initial['executed_lots'], changed['executed_lots'])

    def test_missing_fee_margin_fx_and_open_never_become_profits(self):
        for field in ('fees', 'margin'):
            q, actual = fixture()
            q['trading_v3'].pop(field)
            result = evaluate_v3(action(), q, actual)
            self.assertEqual(result['status'], 'predicted_pending')
            self.assertNotIn('trade_metrics', result)
        for field in ('fx_rate', 'fx_source', 'fx_is_latest', 'preopen_fx_rate'):
            q, actual = fixture('WTI')
            q['trading_v3'].pop(field)
            self.assertEqual(evaluate_v3(action(), q, actual)['settlement_status'], 'awaiting_rule_data')
        q, actual = fixture()
        actual.pop('open')
        self.assertEqual(evaluate_v3(action(), q, actual)['status'], 'predicted_pending')

    def test_account_inclusive_fee_is_not_counted_twice(self):
        q, actual = fixture()
        q['trading_v3']['fees'] = dict(account_total_includes_exchange=True, account_open=22, account_close_today=2)
        self.assertEqual(evaluate_v3(action(), q, actual)['v3_daily']['fixed-base']['net_pnl'], 936)

    def test_unfilled_exit_is_marked_and_exited_before_new_entry(self):
        q, actual = fixture()
        actual['trading_v3'] = dict(exit_can_fill=False)
        first = evaluate_v3(action(), q, actual)
        self.assertEqual(first['v3_daily']['fixed-base']['net_pnl'], 958)
        self.assertIsNotNone(first['account_state_after']['v3_paths']['fixed-base']['position'])
        next_q = dict(q, input_date='2026-11-19', target_date='2026-11-20')
        next_actual = dict(open=502, close=503)
        second = evaluate_v3(action(0, 1), next_q, next_actual, first['account_state_after'])
        day = second['v3_daily']['fixed-base']
        self.assertEqual(day['status'], 'priority_exit')
        self.assertEqual(day['requested_lots'], 0)
        self.assertEqual(day['net_pnl'], 958)
        self.assertIsNone(second['account_state_after']['v3_paths']['fixed-base']['position'])

    def test_reference_data_excluded_and_aggregate_separates_markets(self):
        cases, questions = [], []
        for market in ('AU', 'WTI'):
            q, actual = fixture(market)
            q['case_id'] = market
            q['series_type'] = 'dominant_continuous'
            actual.pop('settlement', None)
            questions.append(q)
            cases.append(dict(evaluate_v3(action(), q, actual), case_id=market))
        metrics = aggregate_v3(cases, questions)
        self.assertEqual(len(metrics), 8)
        self.assertEqual({m['family'] for m in metrics}, {'AU', 'WTI'})
        self.assertTrue(all(not m['eligible_for_ranking'] for m in metrics))
        self.assertEqual({m['path'] for m in metrics}, set(PATHS))

    def test_event_budget_and_nonpositive_open(self):
        q, actual = fixture('WTI')
        q['trading_v3'].update(event_scenario=True, registered_event_in_holding_window=True)
        daily = evaluate_v3(action(), q, actual)['v3_daily']['risk-base']
        self.assertEqual(daily['budget_ratio'], 0.0025)
        self.assertEqual(daily['requested_lots'], int(12500 / (stdev([i % 4 for i in range(20)]) * 1000 * 6.7131)))
        for price in (0, -37.63):
            actual['open'] = price
            result = evaluate_v3(action(), q, actual)
            self.assertTrue(all(r['executed_lots'] == 0 for r in result['v3_daily'].values()))

    def test_context_uses_all_four_accounts_and_rejects_pending(self):
        q, actual = fixture()
        first = evaluate_v3(action(), q, actual)
        current = dict(q, case_id='next', input_date='2026-11-19', target_date='2026-11-20')
        context = EvaluationAgent(ENV_V3).trading_context(current, [(q, first)])
        self.assertEqual(context['account_state']['v3_paths']['fixed-base']['equity'], 5000936)
        generated = QuestionGenerationAgent(ENV_V3).generate(current, context)
        self.assertEqual(generated['environment_id'], ENV_V3)
        self.assertNotIn('actual', generated['question'])
        with self.assertRaisesRegex(ValueError, '尚未成功结算'):
            EvaluationAgent(ENV_V3).trading_context(current, [(q, dict(first, status='predicted_pending'))])
        with self.assertRaisesRegex(ValueError, '不能重复结算'):
            evaluate_v3(action(), q, actual, first['account_state_after'])

    def test_evaluation_manager_serial_handoff_and_no_target_metadata_leak(self):
        first, actual1 = fixture('SC')
        second = deepcopy(first)
        second.update(case_id='second', input_date='2026-11-19', target_date='2026-11-20', news_cutoff_exclusive='2026-11-20')
        actual2 = dict(actual1, target_date='2026-11-20', trading_v3=dict(private_marker='settlement-secret-fixture'))
        benchmark = FakeBenchmark()
        benchmark.questions = [second, first]
        benchmark.labels = {first['case_id']: actual1, 'second': actual2}
        class TradingPredictor(FakePredictor):
            def predict(self, material, work, search_context=None):
                super().predict(material, work, search_context)
                return action()
        with tempfile.TemporaryDirectory() as directory:
            predictor = TradingPredictor()
            manager = EvaluationManager(directory, benchmark, FakeNews(), predictor=predictor)
            run = manager.start(workers=4, evaluator_id=ENV_V3)
            final = manager.wait(run['run_id'], timeout=5)
            self.assertEqual(final['succeeded'], 2, [(r['case_id'], r.get('error'), r.get('settlement_reason')) for r in final['cases']])
            self.assertEqual(final['workers'], 1)
            self.assertEqual([c['question']['case_id'] for c in predictor.calls], [first['case_id'], 'second'])
            self.assertEqual(predictor.calls[1]['account_state']['v3_paths']['fixed-base']['equity'], 5000776)
            self.assertNotIn('settlement-secret-fixture', str(predictor.calls))
            self.assertEqual(predictor.calls[0]['trading_environment']['market'], 'SC')
            self.assertEqual(predictor.calls[0]['trading_environment']['id'], ENV_V3)
            self.assertEqual(len(final['metrics']), 4)

    def test_live_rule_data_can_be_completed_without_another_model_call(self):
        benchmark = FakeBenchmark('live')
        live = next(q for q in benchmark.questions if q['family'] == 'SC')
        template, actual = fixture('SC')
        live.update(trading_v3=deepcopy(template['trading_v3']), series_type='single_month', contract_code='SC2701')
        fees = live['trading_v3'].pop('fees')
        actual['target_date'] = live['target_date']
        benchmark.questions = [live]
        benchmark.truth = {live['case_id']: actual}
        class TradingPredictor(FakePredictor):
            def predict(self, material, work, search_context=None):
                super().predict(material, work, search_context)
                return action()
        with tempfile.TemporaryDirectory() as directory, mock.patch('newsdesk.evaluation._validate_live_open'):
            predictor = TradingPredictor()
            manager = EvaluationManager(directory, benchmark, FakeNews(), predictor=predictor)
            run = manager.start(mode='live', evaluator_id=ENV_V3)
            self.assertEqual(manager.wait(run['run_id'], timeout=5)['pending'], 1)
            benchmark.publish_truth = True
            pending = manager.settle(run['run_id'], refresh=False)
            self.assertEqual(pending['cases'][0]['settlement_status'], 'awaiting_rule_data')
            self.assertEqual(pending['succeeded'], 0)
            self.assertNotIn('trade_metrics', pending['cases'][0])
            benchmark.truth[live['case_id']]['trading_v3'] = dict(fees=fees)
            settled = manager.settle(run['run_id'], refresh=False)
            self.assertEqual(settled['succeeded'], 1)
            self.assertNotIn('settlement_reason', settled['cases'][0])
            self.assertEqual(settled['cases'][0]['v3_daily']['fixed-base']['net_pnl'], 776)
            self.assertEqual(len(predictor.calls), 1)

    def test_pending_predecessor_stops_further_model_calls(self):
        first, actual = fixture('SC')
        first['trading_v3'].pop('fees')
        second = deepcopy(first)
        second.update(case_id='next', input_date='2026-11-19', target_date='2026-11-20', news_cutoff_exclusive='2026-11-20')
        benchmark = FakeBenchmark()
        benchmark.questions = [second, first]
        benchmark.labels = {first['case_id']: actual, 'next': dict(actual, target_date='2026-11-20')}
        class TradingPredictor(FakePredictor):
            def predict(self, material, work, search_context=None):
                super().predict(material, work, search_context)
                return action()
        with tempfile.TemporaryDirectory() as directory:
            predictor = TradingPredictor()
            manager = EvaluationManager(directory, benchmark, FakeNews(), predictor=predictor)
            run = manager.start(evaluator_id=ENV_V3)
            final = manager.wait(run['run_id'], timeout=5)
            self.assertEqual(len(predictor.calls), 1)
            self.assertEqual(final['succeeded'], 0)
            self.assertEqual(final['pending'], 1)
            from newsdesk.trading_v3_data import install, validate, apply, PROTOCOL
            from newsdesk.evaluation import digest
            path = Path(directory) / 'runs' / run['run_id']
            frozen = read_json(path / 'dataset.json')
            original_lock = (path / 'cases' / first['case_id'] / final['cases'][0]['attempt'] / 'prediction-lock.json').read_bytes()
            supplemental = dict(protocol=PROTOCOL, dataset_snapshot_sha256=final['dataset_snapshot_sha256'],
                cases={q['case_id']: dict(settlement=dict(fees=dict(exchange_open=20,
                    exchange_close_today=0, source='synthetic-test-only')), sources=['synthetic-test-only'])
                    for q in frozen['questions']})
            install(path, supplemental)
            manager.resume(run['run_id'], retry_failed=True)
            recovered = manager.wait(run['run_id'], timeout=5)
            self.assertEqual(recovered['succeeded'], 2, recovered.get('error'))
            self.assertEqual(len(predictor.calls), 2)
            self.assertEqual((path / 'cases' / first['case_id'] / final['cases'][0]['attempt'] / 'prediction-lock.json').read_bytes(), original_lock)
            self.assertEqual(digest(read_json(path / 'dataset.json')), final['dataset_snapshot_sha256'])
            self.assertNotIn('trading_v3', predictor.calls[1]['question'])
            invalid = deepcopy(supplemental)
            invalid['cases'][first['case_id']].update(known={'preopen_price': 1}, known_at='2099-01-01T00:00:00Z')
            with self.assertRaisesRegex(ValueError, '截止点前'):
                validate(invalid, recovered, frozen)
            invalid['cases'][first['case_id']] = dict(settlement={'close': 999}, sources=['synthetic-test-only'])
            with self.assertRaisesRegex(ValueError, '替换行情'):
                validate(invalid, recovered, frozen)
            (path / 'trading-v3-host-data.json').write_text('{}')
            with self.assertRaisesRegex(ValueError, '哈希'):
                apply(path, first, actual)


if __name__ == '__main__':
    unittest.main()
