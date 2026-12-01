from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

from newsdesk.environment_agents import EvaluationAgent
from newsdesk.trading_environment import evaluate_trade_case, aggregate_trade_metrics
from newsdesk.trading_v3_reference import MARGINS


def fixture(family='WTI', day='2026-09-21'):
    foreign = family in ('WTI', 'Brent')
    meta = dict(account_currency='USD' if foreign else 'CNY')
    if foreign:
        meta['margin'] = deepcopy(MARGINS[family.upper()])
    else:
        meta.update(margin=dict(exchange_rate=0.16), fees=dict(exchange_open=20, exchange_close_today=0, source='fixture'))
    question = dict(case_id=family + day, family=family, input_date='2026-09-18', target_date=day,
                    current_price=70, trading_v2=meta)
    actual = dict(open=70, high=72, low=69, close=71, target_date=day)
    return question, actual


def decision(lots=1, short=False):
    return dict(buy_long=0 if short else lots, buy_short=lots if short else 0, sell_long=0, sell_short=0)


class NativeV2Test(unittest.TestCase):
    def test_manager_binds_host_parameters_before_serial_model_execution(self):
        from newsdesk.evaluation import EvaluationManager, write_json
        from newsdesk.tests.test_evaluation import FakeBenchmark, FakeNews, FakePredictor, question
        from newsdesk.trading_v3_data import PROTOCOL
        benchmark = FakeBenchmark()
        first = question('first', 'WTI', 70)
        second = dict(question('second', 'WTI', 71), input_date='2026-10-21', target_date='2026-10-22',
                      news_cutoff_exclusive='2026-10-22')
        benchmark.questions = [second, first]
        benchmark.labels = dict(first=dict(open=70, high=72, low=69, close=71, target_date=first['target_date']),
                                second=dict(open=71, high=73, low=70, close=72, target_date=second['target_date']))
        original_load = benchmark.load_dataset
        def load(*args, **kwargs):
            dataset = original_load(*args, **kwargs)
            dataset['manifest']['bmk_id'] = 'backtesting-v1'
            return dataset
        benchmark.load_dataset = load
        class Predictor(FakePredictor):
            def predict(self, material, work, search_context=None):
                super().predict(material, work, search_context)
                return decision(2)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            benchmark.root = root / 'benchmark'
            payload = dict(protocol=PROTOCOL, dataset_sha256='a' * 64, cases={q['case_id']: dict(
                simulation=dict(account_currency='USD', margin=deepcopy(MARGINS['WTI']), deviations=['reference']),
                sources=['fixture']) for q in benchmark.questions})
            write_json(benchmark.root / 'datasets/dataset-fixture/trading-v3-host-data.json', payload)
            predictor = Predictor()
            manager = EvaluationManager(root / 'evaluation', benchmark, FakeNews(), predictor=predictor)
            started = manager.start(evaluator_id='env-v2', workers=3)
            final = manager.wait(started['run_id'], timeout=5)
            self.assertEqual(final['succeeded'], 2, final)
            self.assertEqual(final['workers'], 1)
            self.assertIn('trading_v2_host_data_sha256', final)
            self.assertEqual([m['question']['case_id'] for m in predictor.calls], ['first', 'second'])
            for material in predictor.calls:
                self.assertEqual(material['trading_environment']['market'], 'WTI')
                self.assertEqual(material['trading_environment']['account_currency'], 'USD')
            first_result = next(r for r in final['cases'] if r['case_id'] == 'first')
            self.assertEqual(predictor.calls[1]['account_state']['equity'], first_result['trade_metrics']['final_equity'])
            self.assertEqual(final['metrics'][0]['currency'], 'USD')

    def test_foreign_native_units_and_directional_margin_without_fx(self):
        for family in ('WTI', 'Brent'):
            q, a = fixture(family)
            for short in (False, True):
                r = evaluate_trade_case(decision(short=short), q, a)
                self.assertEqual(r['trade_metrics']['currency'], 'USD')
                self.assertAlmostEqual(r['trade_metrics']['profit'], -1027 if short else 973)
                suffix = 'short' if short else 'long'
                self.assertAlmostEqual(r['v2_daily']['margin_per_lot'], MARGINS[family.upper()]['clearing_initial_per_lot_' + suffix] * 1.3)

    def test_host_limits_model_quantity_instead_of_using_v3_risk_sizing(self):
        q, a = fixture()
        q['trading_v2']['margin'] = dict(clearing_initial_per_lot_long=1_000_000,
                                         clearing_initial_per_lot_short=2_000_000)
        long = evaluate_trade_case(decision(999), q, a)['v2_daily']
        short = evaluate_trade_case(decision(999, short=True), q, a)['v2_daily']
        self.assertEqual(long['executed_lots'], 1)
        self.assertEqual(long['requested_lots'], 999)
        self.assertEqual(short['executed_lots'], 0)
        self.assertEqual(evaluate_trade_case(decision(3), fixture()[0], a)['v2_daily']['executed_lots'], 3)

    def test_sc_margin_is_exchange_plus_three_percentage_points(self):
        q, a = fixture('SC')
        r = evaluate_trade_case(decision(999), q, a)
        self.assertAlmostEqual(r['v2_daily']['margin_per_lot'], 70 * 1000 * .19)
        self.assertEqual(r['trade_metrics']['currency'], 'CNY')
        self.assertEqual(r['v2_daily']['executed_lots'], 71)
        self.assertEqual(r['v2_daily']['fees'], 71 * 24)

    def test_serial_account_replay_and_aggregate_use_frozen_native_parameters(self):
        q, a = fixture()
        action = decision(2)
        r = dict(evaluate_trade_case(action, q, a), case_id=q['case_id'], status='success')
        next_q = dict(q, case_id='next', input_date=q['target_date'], target_date='2026-09-22')
        context = EvaluationAgent('env-v2').trading_context(next_q, [(q, r)])
        self.assertEqual(context['account_state']['currency'], 'USD')
        self.assertEqual(context['account_state']['initial_capital'], 5000000)
        self.assertEqual(context['account_state']['equity'], 5001946)
        frozen_q = {k: v for k, v in q.items() if k != 'trading_v2'}
        metric = aggregate_trade_metrics([r], [frozen_q])[0]
        self.assertEqual(metric['currency'], 'USD')
        self.assertEqual(metric['final_equity'], 5001946)
        self.assertFalse(metric['eligible_for_ranking'])
        with self.assertRaisesRegex(ValueError, '混用'):
            EvaluationAgent('env-v2').trading_context(next_q, [(q, dict(r, trading_v2=None))])

    def test_legacy_runs_retain_original_sc_mapping(self):
        q, a = fixture()
        q.pop('trading_v2')
        r = evaluate_trade_case(decision(), q, a)
        self.assertEqual(r['trade_metrics']['profit'], 776)
        self.assertNotIn('trading_v2', r)

    def test_host_binding_for_v2_is_separate_and_hash_checked(self):
        from newsdesk.evaluation import digest, write_json
        from newsdesk.trading_v3_data import install, apply, PROTOCOL
        q, a = fixture()
        meta = q.pop('trading_v2')
        ds = dict(questions=[q], labels={q['case_id']: a})
        run = dict(trading_environment_id='env-v2', dataset_snapshot_sha256=digest(ds))
        payload = dict(protocol=PROTOCOL, dataset_snapshot_sha256=digest(ds), cases={q['case_id']: dict(
            simulation=dict(meta, deviations=['fixed-reference']), sources=['fixture'])})
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            write_json(p / 'dataset.json', ds)
            write_json(p / 'run.json', run)
            install(p, payload)
            self.assertTrue((p / 'trading-v2-host-data.json').is_file())
            self.assertFalse((p / 'trading-v3-host-data.json').exists())
            native, _ = apply(p, q, a)
            self.assertEqual(native['trading_v2']['account_currency'], 'USD')
            self.assertNotIn('trading_v3', native)
            payload['cases'][q['case_id']]['simulation']['margin']['clearing_initial_per_lot_long'] += 1
            write_json(p / 'trading-v2-host-data.json', payload)
            with self.assertRaisesRegex(ValueError, '哈希'):
                apply(p, q, a)


if __name__ == '__main__':
    unittest.main()
