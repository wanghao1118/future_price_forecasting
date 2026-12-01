from datetime import date, timedelta
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from newsdesk.benchmark import BenchmarkStore, _read, _write
from newsdesk.continuous_market import SPECS
from newsdesk.range_backtesting import build, load, questions
from newsdesk.trading_sessions import confirmed_closed_day, confirmed_no_separate_trade_date


class RangeMarket:
    def __init__(self, missing=()):
        self.missing = set(missing)

    def get(self, family, refresh=False):
        bars = []
        day = date(2026, 7, 30)
        while day <= date(2026, 11, 25):
            label = day.isoformat()
            if (not confirmed_closed_day(family, label) and not confirmed_no_separate_trade_date(family, label)
                    and label not in self.missing):
                price = 500 + len(bars)
                bars.append(dict(trading_date=label, open=price, high=price + 3,
                                 low=price - 2, close=price + 1, volume=100, is_complete=True))
            day += timedelta(days=1)
        return dict(contract={**SPECS[family], 'series_type': 'dominant_continuous'}, period='1d', bars=bars,
                    completed_through='2026-11-25', source=dict(name='fixture', timezone=SPECS[family]['timezone']),
                    fetched_at='2026-11-25T08:00:00Z', data_as_of='2026-11-25', cache={'stale': False})


class RangeBacktestingTest(unittest.TestCase):
    def test_v6_is_comex_gold_with_dollar_ounce_units_and_verified_us_sessions(self):
        with tempfile.TemporaryDirectory() as directory:
            store = BenchmarkStore(directory, continuous_market=RangeMarket())
            summary = build(store, 'backtestingv6')
            dataset = load(store, 'backtestingv6')
            self.assertEqual(summary['date_range']['start'], '2026-08-01')
            self.assertEqual(summary['date_range']['end'], '2026-09-30')
            self.assertEqual(summary['total_questions'], 41)
            self.assertEqual(summary['coverage_status'], 'complete')
            for case in dataset['questions']:
                self.assertEqual((case['family'], case['exchange'], case['contract_code']), ('GC', 'COMEX', 'GC00Y'))
                self.assertEqual((case['currency'], case['unit']), ('USD', '美元 / 金衡盎司'))
                self.assertTrue('2026-08-01' <= case['input_date'] < case['target_date'] <= '2026-09-30')
                self.assertEqual(case['time_windows']['status'], 'ready')
                self.assertNotEqual(case['input_date'], '2026-09-07')
                self.assertNotEqual(case['target_date'], '2026-09-07')
            self.assertIn(('2026-09-04','2026-09-08'), {(q['input_date'],q['target_date']) for q in dataset['questions']})
            holiday = next(q for q in dataset['questions'] if q['target_date'] == '2026-09-08')
            self.assertEqual(holiday['time_windows']['forecast']['start_utc'], '2026-09-06T22:00:00Z')
            self.assertEqual(holiday['time_windows']['forecast']['end_utc'], '2026-09-08T21:00:00Z')
            first = dataset['questions'][0]
            self.assertEqual(first['time_windows']['known']['start_utc'], '2026-08-02T22:00:00Z')
            self.assertEqual(first['time_windows']['known']['end_utc'], '2026-08-03T21:00:00Z')
            self.assertEqual(set(dataset['labels']), {q['case_id'] for q in dataset['questions']})

    def test_missing_comex_bar_is_still_excluded_instead_of_meeting_a_question_quota(self):
        with tempfile.TemporaryDirectory() as directory:
            store = BenchmarkStore(directory, continuous_market=RangeMarket(missing=['2026-09-16']))
            result = build(store,'backtestingv6')
            self.assertEqual(result['coverage_status'], 'partial')
            self.assertEqual(result['total_questions'], 39)
            self.assertEqual(result['selection']['unverified_missing_weekdays'], ['2026-09-16'])
            self.assertNotIn(('2026-09-15','2026-09-17'),
                {(q['input_date'],q['target_date']) for q in load(store,'backtestingv6')['questions']})

    def test_exact_boundaries_cross_month_holiday_and_unchanged_old_pointer(self):
        with tempfile.TemporaryDirectory() as directory:
            store = BenchmarkStore(directory, continuous_market=RangeMarket())
            pointer = Path(directory) / 'current-backtest.json'
            pointer.write_text('existing frozen v1 pointer')
            au = build(store, 'backtestingv5')
            sc = build(store, 'backtestingv4')
            self.assertEqual(pointer.read_text(), 'existing frozen v1 pointer')
            self.assertEqual((au['input_start'], au['target_end'], au['total_questions']), ('2026-08-03', '2026-09-30', 41))
            self.assertEqual((sc['input_start'], sc['target_end'], sc['total_questions']), ('2026-10-26', '2026-11-24', 21))
            data = load(store, 'backtestingv5')
            dates = {(q['input_date'], q['target_date']) for q in data['questions']}
            self.assertIn(('2026-08-31', '2026-09-01'), dates)
            self.assertIn(('2026-09-24', '2026-09-28'), dates)
            self.assertNotIn(('2026-07-31', '2026-08-03'), dates)
            self.assertNotIn(('2026-09-30', '2026-10-08'), dates)
            self.assertEqual(au['coverage_status'], 'complete')
            self.assertEqual(questions(store, 'backtestingv5', 'SC'), [])
            self.assertEqual({q['family'] for q in questions(store, 'backtestingv5')}, {'AU'})
            self.assertEqual(build(store, 'backtestingv5')['dataset_id'], au['dataset_id'])
            path = store.root / 'datasets' / au['dataset_id'] / 'labels.json'
            corrupted = _read(path)
            corrupted[next(iter(corrupted))]['close'] = -1
            _write(path, corrupted)
            with self.assertRaisesRegex(ValueError, 'integrity'):
                load(store, 'backtestingv5')

    def test_missing_day_does_not_become_next_trading_day_and_marks_partial(self):
        with tempfile.TemporaryDirectory() as directory:
            store = BenchmarkStore(directory, continuous_market=RangeMarket(missing=['2026-09-08']))
            result = build(store, 'backtestingv5')
            self.assertEqual(result['coverage_status'], 'partial')
            self.assertEqual(result['selection']['unverified_missing_weekdays'], ['2026-09-08'])
            self.assertNotIn(('2026-09-07', '2026-09-09'),
                             {(q['input_date'], q['target_date']) for q in load(store, 'backtestingv5')['questions']})

    def test_experiment_dispatch_uses_each_selected_dataset(self):
        from newsdesk.experiments import ExperimentStore
        with tempfile.TemporaryDirectory() as directory:
            store = BenchmarkStore(Path(directory) / 'benchmark', continuous_market=RangeMarket())
            published = {key: build(store, key) for key in ('backtestingv4', 'backtestingv5', 'backtestingv6')}
            manager = Mock()
            manager.start.side_effect = lambda **kw: dict(run_id=kw['dataset_id'], status='queued',
                                                          total=1, dataset_id=kw['dataset_id'])
            experiments = ExperimentStore(directory, store, Path(directory) / 'news.sqlite3', manager)
            experiments._data = {'items': [dict(id='range-test', status='ready', models=['deepseek-v4-pro'],
                environment='env-v2', bmk=list(published), evaluation_runs={})]}
            experiments._start_backtest('range-test')
            self.assertEqual({c.kwargs['dataset_id'] for c in manager.start.call_args_list},
                             {item['dataset_id'] for item in published.values()})
            for key in published:
                self.assertEqual(experiments._find('range-test')['evaluation_runs'][key][0]['dataset_id'],
                                 published[key]['dataset_id'])

    def test_v3_installs_bound_host_data_before_launching_each_benchmark(self):
        from newsdesk.evaluation import EvaluationManager, read_json, strategy_id_for_model
        from newsdesk.trading_v3_data import PROTOCOL
        with tempfile.TemporaryDirectory() as directory:
            store = BenchmarkStore(Path(directory) / 'benchmark', continuous_market=RangeMarket())
            news = Mock()
            news.all.return_value = []
            manager = EvaluationManager(Path(directory) / 'evaluations', store, news)
            for key in ('backtestingv4', 'backtestingv5', 'backtestingv6'):
                published = build(store, key)
                dataset = load(store, key)
                source_path = store.root / 'datasets' / published['dataset_id'] / 'trading-v3-host-data.json'
                cases = {q['case_id']: dict(settlement={'fees': {'exchange_open': 20,
                    'exchange_close_today': 0, 'source': 'synthetic-test-only'}},
                    simulation={'account_currency':'USD'} if q['family']=='GC' else {}, sources=['synthetic-test-only'])
                    for q in dataset['questions']}
                _write(source_path, dict(protocol=PROTOCOL, dataset_sha256=published['sha256'], cases=cases))
                def launch(run_id, *args, **kwargs):
                    path = manager.root / 'runs' / run_id
                    run = read_json(path / 'run.json')
                    self.assertTrue(run['trading_v3_host_data_sha256'])
                    self.assertEqual(read_json(path / 'trading-v3-host-data.json')['cases'], cases)
                with patch.object(manager, '_launch', side_effect=launch) as start:
                    run = manager.start(strategy_id=strategy_id_for_model('deepseek-v4-pro'), environment_id='env01',
                                        evaluator_id='env-v3', dataset_id=published['dataset_id'], workers=1)
                    start.assert_called_once()
                    self.assertEqual(run['bmk_id'], key)
                _write(source_path, dict(protocol=PROTOCOL, dataset_sha256='wrong-dataset', cases=cases))
                with patch.object(manager, '_launch') as start:
                    with self.assertRaisesRegex(ValueError, '来源校验'):
                        manager.start(strategy_id=strategy_id_for_model('deepseek-v4-pro'), environment_id='env01',
                                      evaluator_id='env-v3', dataset_id=published['dataset_id'], workers=1,
                                      experiment_id='tampered-test')
                    start.assert_not_called()
