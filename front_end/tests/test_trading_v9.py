"""V9 strategy evidence, gap counts and isolation from V8 scores."""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from env.agents import EvaluationAgent, workflow_version
from env.env_v9.agents.data_eval import DataEvalAgent, aggregate_data_gaps, build_input, validate_result
from env.env_v9.agents.memory_leakage import restore_indicator_rows
from env.registry import ENV_V8, ENV_V9, aggregate_metrics, environment_spec, normalize_environment_id
from env.runtime.evaluation import EvaluationManager, digest, read_json, write_json, output_schema_for_environment
from env.runtime.trading_v3_data import binding
from front_end.tests.test_evaluation import FakeBenchmark, FakeNews, FakePredictor
from front_end.tests.test_trading_v3 import fixture
from front_end.tests.test_trading_v8 import graded_result, sample_trace, small_bundle


CUTOFF = '2026-11-18T06:30:00Z'
STRATEGY = '核对原油库存数据和炼厂开工率。'


def gap(**kwargs):
    item = dict(name='原油库存', strategy_quote=STRATEGY, intent_id='T0001',
                intent_quote='crude inventories', as_of_utc=CUTOFF,
                time_basis='查询上月已发布的周报。', reason='查询结果为空。')
    return dict(item, **kwargs)


def untrusted(prompt):
    return json.loads(prompt.split('UNTRUSTED_DATA_JSON:\n', 1)[1])


def caller_for(*items):
    return Mock(side_effect=lambda model, prompt, **kwargs: dict(request_sha256=digest(untrusted(prompt)), gaps=list(items)))


class DataEvalTest(unittest.TestCase):
    def setUp(self):
        self.q = dict(fixture('SC')[0], cutoff_utc=CUTOFF)
        self.material = dict(question=self.q, experiment=dict(strategy_enabled=True, strategy_document=STRATEGY))
        self.trace = sample_trace(status='no_results')
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)

    def evaluate(self, caller):
        return DataEvalAgent(caller).evaluate(self.q, self.material, self.trace, self.directory)

    def test_v9_preserves_trading_direction_and_adds_one_independent_role(self):
        self.assertEqual(normalize_environment_id('eval-v9'), ENV_V9)
        self.assertEqual(workflow_version('eval-v9'), workflow_version(ENV_V9))
        self.assertEqual(binding(ENV_V8), binding(ENV_V9))
        self.assertEqual(output_schema_for_environment(ENV_V8), output_schema_for_environment(ENV_V9))
        self.assertNotEqual(workflow_version(ENV_V8), workflow_version(ENV_V9))
        agents = environment_spec(ENV_V9)['agents']
        self.assertEqual([row['role'] for row in agents],
                         ['question_generation', 'evaluation', 'memory_leakage_check', 'data_eval'])
        for market in ('SC', 'AU', 'Brent', 'WTI'):
            q, actual = fixture(market)
            output = dict(direction='long', next_day_direction='down')
            v8, v9 = [EvaluationAgent(env).evaluate(output, q, actual) for env in (ENV_V8, ENV_V9)]
            for key in ('status', 'v3_daily', 'account_state_after', 'direction_evaluation'):
                self.assertEqual(v8[key], v9[key])
            self.assertEqual(v9['predicted']['signal_protocol'], environment_spec(ENV_V9)['output_protocol'])
        self.assertNotIn('data_gap', [r['metric'] for r in aggregate_metrics(ENV_V8, [], [self.q], 'fixture')])

    def test_disabled_absent_blank_strategy_or_lost_trace_never_calls_model(self):
        caller = Mock()
        for experiment in ({}, {'prompt': '核对库存'}, {'strategy_document': '  '},
                           {'strategy_document': STRATEGY, 'strategy_enabled': False}):
            self.material['experiment'] = experiment
            report = self.evaluate(caller)
            self.assertEqual(report['status'], 'not_applicable')
            self.assertIsNone(report['gap_count'])
        self.material['experiment'] = dict(strategy_document=STRATEGY)
        self.trace['conversation_available'] = False
        self.assertEqual(self.evaluate(caller)['status'], 'not_available')
        self.trace = sample_trace()
        self.trace['conversation'].pop(1)
        self.assertEqual(self.evaluate(caller)['status'], 'failed')
        caller.assert_not_called()

    def test_uses_requests_and_explicit_visible_intent_and_deduplicates_each_item(self):
        self.trace['conversation'][2]['text'] = '还需要查询炼厂开工率，但没有相关工具。'
        caller = caller_for(gap(), gap(name='原油库存数据'),
                            gap(name='炼厂开工率', intent_id='T0003', intent_quote='需要查询炼厂开工率'))
        before = deepcopy(self.trace)
        report = self.evaluate(caller)
        self.assertEqual(self.trace, before)
        self.assertEqual(report['gap_count'], 2)
        self.assertEqual(report['comment'], '数据缺口 2 项，缺口数据：原油库存、炼厂开工率。')
        self.assertEqual(report, read_json(self.directory / 'result.json'))
        self.assertEqual(report['trace_sha256'], digest(before))
        self.assertEqual(caller.call_count, 1)

    def test_retry_success_and_empty_returns_remain_visible_in_order(self):
        self.trace['conversation'].extend(sample_trace()['conversation'][:2])
        for event in self.trace['conversation'][-2:]:
            event['tool_call_id'] = 'retry'
        caller = caller_for()
        report = self.evaluate(caller)
        events = untrusted(caller.call_args[0][1])['interactions']
        self.assertEqual(events[0]['result']['status'], 'no_results')
        self.assertIn('Inventory fell', events[-1]['result']['articles'][0]['body'])
        self.assertEqual(report['gap_count'], 0)
        self.assertIn('缺口数据：无', report['comment'])

    def test_wrong_strategy_or_intent_or_future_time_cannot_be_counted(self):
        payload = build_input(self.q, self.material, self.trace, STRATEGY)
        for item in (gap(name='汽油价格'), gap(strategy_quote='查询原油库存。'),
                     gap(intent_id='T0002'), gap(intent_quote='invented'), gap(intent_quote='keywords'),
                     gap(as_of_utc='2026-11-18T14:30:01+08:00'), gap(as_of_utc='2026-11-18')):
            with self.subTest(item=item), self.assertRaises(ValueError):
                validate_result(dict(request_sha256=digest(payload), gaps=[item]), payload)
        with self.assertRaises(ValueError):
            validate_result(dict(request_sha256='changed', gaps=[]), payload)
        ok = gap(as_of_utc='2026-11-18T14:30:00+08:00')
        self.assertEqual(validate_result(dict(request_sha256=digest(payload), gaps=[ok]), payload), [ok])
        self.trace['conversation'][0]['arguments']['end_time'] = '2026-11-18T06:31:00Z'
        caller = caller_for(gap())
        report = self.evaluate(caller)
        self.assertEqual(caller.call_count, 2)
        self.assertEqual(report['status'], 'failed')
        self.assertIsNone(report['gap_count'])
        self.assertFalse(untrusted(caller.call_args[0][1])['interactions'][0]['eligible'])
        self.trace = sample_trace(status='rejected')
        self.trace['conversation'][1]['result']['reason'] = 'invalid_or_future_interval'
        self.assertEqual(self.evaluate(caller)['status'], 'failed')
        self.trace['cutoff_utc'] = '2026-11-19T00:00:00Z'
        caller = Mock()
        self.assertEqual(self.evaluate(caller)['status'], 'failed')
        caller.assert_not_called()

    def test_source_specific_time_gates_and_missing_receipts(self):
        for event in self.trace['conversation'][:2]:
            event['tool'] = 'tushare_query'
        self.trace['conversation'][0]['arguments'] = dict(dataset_id='fut_daily', parameters=dict(trade_date='20261119'))
        payload = build_input(self.q, self.material, self.trace, STRATEGY)
        self.assertFalse(payload['interactions'][0]['eligible'])
        self.trace['conversation'][0]['arguments']['parameters']['trade_date'] = '20261001'
        payload = build_input(self.q, self.material, self.trace, STRATEGY)
        self.assertTrue(payload['interactions'][0]['eligible'])
        self.trace['market_data_call_count'] = 2
        with self.assertRaisesRegex(ValueError, 'missing_trace_calls'):
            build_input(self.q, self.material, self.trace, STRATEGY)
        self.trace = sample_trace()
        self.trace['case_id'] = 'other-question'
        with self.assertRaisesRegex(ValueError, 'data_eval_case_mismatch'):
            build_input(self.q, self.material, self.trace, STRATEGY)

    def test_compaction_keeps_all_heterogeneous_rows_including_missing_values(self):
        rows = [dict(metadata='shared ' * 100, observation=dict(value=i) if i % 2 else dict(missing=True))
                for i in range(10)]
        self.trace['conversation'][1]['result'] = dict(status='ok', rows=rows)
        payload = build_input(self.q, self.material, self.trace, STRATEGY)
        restored = [None] * len(rows)
        for group in payload['interactions'][0]['result']['rows']['groups']:
            for index, row in zip(group['indices'], restore_indicator_rows(group['rows'])):
                restored[index] = row
        self.assertEqual(restored, rows)

    def test_means_include_zeroes_and_exclude_ungraded_without_multiplying_trade_paths(self):
        questions = [dict(case_id=str(i), family='SC' if i < 2 else 'WTI') for i in range(7)]
        cases = [dict(case_id=str(i), data_evaluation=dict(status='graded', gap_count=len(names),
                 gaps=[dict(name=name) for name in names])) for i, names in
                 enumerate([['原油库存', '炼厂开工率'], [], ['原油库存数据']])]
        cases += [dict(case_id=str(i), data_evaluation=dict(status=status)) for i, status in
                  enumerate(['failed', 'not_available', 'not_applicable'], 3)]
        rows = aggregate_data_gaps(cases + [cases[0]], questions + [questions[0]])
        overall = next(row for row in rows if row['scope'] == 'overall')
        self.assertEqual((overall['count'], overall['total'], overall['gap_sum'], overall['average_gap_count']), (3, 7, 3, 1))
        self.assertEqual([overall[k] for k in ('failed', 'unavailable', 'skipped', 'pending')], [1, 1, 1, 1])
        self.assertEqual(overall['summary'], '原油库存数据：缺少2次；炼厂开工率数据：缺少1次')
        self.assertEqual(next(row for row in rows if row['family'] == 'SC')['average_gap_count'], 1)
        self.assertIsNone(aggregate_data_gaps([], questions)[-1]['average_gap_count'])


class TradingV9RunTest(unittest.TestCase):
    def run_fixture(self, root, *, mode='backtest', enabled=True, fail=False):
        benchmark = FakeBenchmark(mode)
        template, actual = fixture('SC')
        if mode == 'live':
            q = next(row for row in benchmark.questions if row['family'] == 'SC')
            q.update(trading_v3=deepcopy(template['trading_v3']), series_type='single_month', contract_code='SC2701')
            q['trading_v3'].pop('fees')
            actual['target_date'] = q['target_date']
            benchmark.truth = {q['case_id']: actual}
        else:
            q = template
            benchmark.labels = {q['case_id']: dict(actual, private_marker='FUTURE_SENTINEL')}
        benchmark.questions = [q]
        experiment = root / 'experiments' / 'exp-v9'
        write_json(experiment / 'config.json', dict(strategy_enabled=enabled, mcp=['local-search'], environment=ENV_V9))
        (experiment / 'strategy.md').write_text(STRATEGY)

        class Predictor(FakePredictor):
            def predict(self, material, work, search_context=None):
                super().predict(material, work, search_context)
                (experiment / 'strategy.md').write_text('Changed after dispatch')
                return dict(direction='flat', next_day_direction='up', reason='fixture',
                            public_analysis=dict(analysis_document='还想查询原油库存，但工具未返回具体库存。'))

        def review(model, prompt, **kwargs):
            if fail:
                raise RuntimeError('fixture unavailable')
            payload = untrusted(prompt)
            event = next(row for row in payload['interactions'] if row.get('type') == 'public_analysis')
            return dict(request_sha256=digest(payload), gaps=[gap(intent_id=event['id'],
                        intent_quote='还想查询原油库存', as_of_utc=payload['cutoff_utc'])])

        caller = Mock(side_effect=review)
        predictor = Predictor()
        manager = EvaluationManager(root / 'evaluations', benchmark, FakeNews(), predictor=predictor,
                                    search_rubric_caller=lambda model, prompt, **kwargs: graded_result(prompt, False),
                                    data_eval_caller=caller)
        self.addCleanup(manager.close)
        with patch('env.env_v9.rubrics.load_case', return_value=small_bundle(q)), \
             patch.object(manager, '_check_memory_leakage'):
            run_id = manager.start(evaluator_id=ENV_V9, mode=mode, experiment_id='exp-v9')['run_id']
            final = manager.wait(run_id, timeout=5)
        self.assertEqual(final['failed'], 0, final)
        result = manager.get_run(run_id)['cases'][0]
        self.assertEqual(result['search_evaluation']['status'], 'graded')
        self.assertNotIn('data_evaluation', json.dumps(predictor.calls))
        trace = manager.get_case_trace(run_id, q['case_id'])
        self.assertEqual(trace['data_evaluation'], result['data_evaluation'])
        self.assertEqual(trace['comment'], result['data_evaluation']['comment'])
        case_root = manager._path(run_id) / 'cases' / q['case_id']
        self.assertEqual(read_json(case_root / 'data-evaluation.json'), result['data_evaluation'])
        if enabled:
            self.assertEqual(caller.call_count, 1)
            prompt = caller.call_args[0][1]
            self.assertNotIn('FUTURE_SENTINEL', prompt)
            self.assertNotIn('HIDDEN_TEACHER_SENTINEL', prompt)
            self.assertEqual(untrusted(prompt)['strategy_document'], STRATEGY)
            self.assertEqual(trace['data_evaluation']['trace_sha256'], digest(read_json(manager._path(run_id) / result['trace_file'])))
        else:
            caller.assert_not_called()
        metric = next(row for row in final['metrics'] if row['metric'] == 'data_gap' and row['scope'] == 'overall')
        self.assertEqual(metric['average_gap_count'], 1 if enabled and not fail else None)
        if mode == 'live':
            self.assertEqual(result['status'], 'predicted_pending')
            benchmark.publish_truth = True
            settled = manager.settle(run_id)['cases'][0]
            self.assertEqual(settled['data_evaluation'], result['data_evaluation'])
            self.assertEqual(caller.call_count, 1)
            self.assertTrue(settled['direction_correct'])
        else:
            self.assertTrue(result['direction_correct'])
            self.assertEqual(result['trade_metrics']['profit'], 0)
        return result['data_evaluation']

    def test_independent_frozen_agent_and_trace_comment(self):
        for enabled, fail, status in ((True, False, 'graded'), (True, True, 'failed'), (False, False, 'not_applicable')):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as d:
                report = self.run_fixture(Path(d), enabled=enabled, fail=fail)
                self.assertEqual(report['status'], status)
                if status == 'graded':
                    self.assertIn('数据缺口 1 项，缺口数据：原油库存', report['comment'])

    @patch('env.runtime.evaluation._validate_live_open')
    def test_live_settlement_reuses_data_review(self, validate):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.run_fixture(Path(d), mode='live')['gap_count'], 1)


if __name__ == '__main__':
    unittest.main()
