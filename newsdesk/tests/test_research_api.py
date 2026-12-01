"""Local research API validation without network or model calls."""

import json
from contextlib import ExitStack
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from newsdesk.server import create_server


class ResearchAPITest(unittest.TestCase):
    def test_strategy_free_api_accepts_no_file_and_keeps_execution_settings(self):
        (self.server.evaluations.root / 'pause.json').write_text(json.dumps({'paused': True}))
        payload = dict(name='strategy ablation', submitter='fixture', models=['deepseek-v4-pro'],
                       mcp=['neodata-local-search'], environment='env-v4', bmk=['backtestingv6'],
                       strategy_enabled=False, dispatch_group='fixture-batch', dispatch_limit=4,
                       generation_overrides=dict(max_output_tokens=32768, timeout=660, gateway_timeout=600),
                       retry_scope_by_progress=True)
        status, result = self.request('/api/trading-return/experiments', payload)
        self.assertEqual(status, 201)
        self.assertFalse(result['strategy_enabled'])
        self.assertIsNone(result['strategy_path'])
        self.assertEqual(result['generation_overrides'], payload['generation_overrides'])
        self.assertEqual(result['dispatch_limit'], 4)
        for invalid in [dict(strategy_enabled=True), dict(strategy_enabled='false'),
                        dict(strategy_doc=dict(filename='leak.md', content='unwanted strategy')),
                        dict(dispatch_limit=13), dict(generation_overrides=dict(model='another-model'))]:
            self.assertEqual(self.request('/api/trading-return/experiments', dict(payload, **invalid))[0], 400)

    def test_indicator_mcp_routes_temporal_inputs_and_rejects_extra_fields(self):
        payload = dict(server='indicator-search', indicator_name='G1 美元指数', start_date='2026-11-16',
                       end_date='2026-11-20', data_cutoff='2026-11-26T08:00:00Z', limit=5)
        expected = dict(status='no_results', rows=[], returned_count=0)
        with patch('newsdesk.indicator_search.IndicatorSearch.call', return_value=expected) as call:
            status, result = self.request('/api/trading-return/mcp-test', payload)
        self.assertEqual(status, 200)
        self.assertEqual(result, expected)
        self.assertEqual(call.call_args.args[0], {k:v for k,v in payload.items() if k != 'server'})
        self.assertEqual(self.request('/api/trading-return/mcp-test', dict(payload, question='unexpected'))[0], 400)
        status, result = self.request('/api/trading-return')
        row = next(item for item in result['mcp'] if item['id'] == 'indicator-search')
        self.assertEqual(row['name'], 'indicator search')
        self.assertTrue(row['experiment_selectable'])

    def test_joint_news_mcp_api_routes_full_question_cutoff_and_keywords(self):
        payload = {"server": "neodata-local-search", "question": "预测原油次日收盘价", "keywords": "原油 库存",
                   "cutoff": "2026-11-19T15:00:00+08:00", "limit": 5}
        with patch("newsdesk.joint_news_search.run_search", return_value={"status": "no_results", "results": []}) as run:
            status, result = self.request('/api/trading-return/mcp-test', payload)
        self.assertEqual(status, 200)
        self.assertEqual(result['results'], [])
        self.assertEqual(run.call_args.args[:5], (payload['question'], payload['cutoff'], payload['keywords'], 5, 'all'))
        self.assertIs(run.call_args.args[5], self.server.news_archive)

    def test_user_pause_blocks_new_and_resumed_evaluations(self):
        (self.server.evaluations.root / 'pause.json').write_text(json.dumps({'paused': True}))
        for path in ['/api/evaluations',
                     '/api/trading-return/experiments/exp-test/resume',
                     '/api/trading-return/experiments/exp-test/restart', '/api/evaluations/test/settle']:
            status, result = self.request(path, {})
            self.assertEqual(status, 409)
            self.assertIn('暂停', result['error'])

    def test_paused_experiment_creation_saves_config_without_dispatch(self):
        (self.server.evaluations.root / 'pause.json').write_text(json.dumps({'paused': True}))
        payload = {'name': 'Env v3 DeepSeek backtest', 'submitter': 'fixture', 'models': ['deepseek-v4-pro'],
                   'mcp': ['local-search'], 'environment': 'env-v3', 'bmk': ['backtesting-v1'],
                   'strategy_doc': {'filename': 'strategy.md', 'content': '# Env v3 fixture strategy'}}
        with patch.object(self.server.experiments, '_build_experiment') as build, \
             patch.object(self.server.experiments, 'notify_live_published') as dispatch, \
             patch.object(self.server.evaluations, 'start') as evaluate:
            status, created = self.request('/api/trading-return/experiments', payload)
            self.assertEqual(status, 201)
            self.assertEqual(created['status'], 'paused')
            self.assertFalse(created['live_enabled'])
            self.assertEqual(created['codex']['status'], 'paused')
            self.assertEqual(created['environment'], 'env-v3')
            self.assertEqual(created['evaluation_runs']['backtesting-v1'], [])
            build.assert_not_called()
            dispatch.assert_not_called()
            evaluate.assert_not_called()
        persisted = json.loads((self.server.experiments.root / created['id'] / 'config.json').read_text())
        self.assertEqual(persisted['models'], ['deepseek-v4-pro'])
        self.assertEqual(persisted['bmk'], ['backtesting-v1'])
        status, detail = self.request('/api/trading-return/experiments/' + created['id'])
        self.assertEqual(status, 200)
        self.assertEqual(detail['experiment']['status'], 'paused')
        self.assertEqual(detail['runs'], [])

    def test_paused_v4_experiment_configuration_keeps_selected_environment_without_dispatch(self):
        (self.server.evaluations.root / 'pause.json').write_text(json.dumps({'paused': True}))
        payload = {'name':'Env v4 fixture','submitter':'fixture','models':['deepseek-v4-pro'],
                   'mcp':['local-search'],'environment':'env-v4','bmk':['backtestingv6'],
                   'strategy_doc':{'filename':'strategy.md','content':'# v4 fixture'}}
        with patch.object(self.server.experiments,'_build_experiment') as build, \
             patch.object(self.server.evaluations,'start') as start:
            status, created = self.request('/api/trading-return/experiments',payload)
            self.assertEqual(status,201)
            self.assertEqual(created['environment'],'env-v4')
            self.assertEqual(created['status'],'paused')
            build.assert_not_called()
            start.assert_not_called()

    def test_env_catalog_two_agents_examples_and_retired_tests(self):
        status, result = self.request('/api/trading-return')
        self.assertEqual(status, 200)
        self.assertEqual([env['id'] for env in result['environments']], ['env-v1', 'env-v2', 'env-v3', 'env-v4', 'env-v5'])
        for env in result['environments']:
            self.assertEqual(len(env['agents']), 3 if env['id'] in ('env-v2', 'env-v3', 'env-v4', 'env-v5') else 2)
            self.assertIn('今日行情：', env['question_example']['generated_question'])
            self.assertTrue(env['dependency_description'])
        for path in ('/api/trading-return/env-test', '/api/trading-return/evaluator-test'):
            status, result = self.request(path, {})
            self.assertEqual(status, 410)
            self.assertIn('已移除', result['error'])

    def test_trading_return_bmk_template_and_utc8_download(self):
        from copy import deepcopy
        from newsdesk.tests.test_bmk_templates import sample
        from newsdesk.timezones import canonical_digest
        question = sample()
        original = deepcopy(question)
        for mode in ['backtest', 'live']:
            with ExitStack() as stack:
                if mode == 'backtest':
                    read = stack.enter_context(patch('newsdesk.family_backtesting.questions', return_value=[question]))
                    stack.enter_context(patch('newsdesk.family_backtesting.summary', return_value={'total_questions': 1}))
                else:
                    read = stack.enter_context(patch.object(self.server.trading_return_benchmarks[mode], 'live_history_questions', return_value=[question]))
                status, data = self.request('/api/trading-return/bmk/questions?mode=' + mode + '&download=1')
                self.assertEqual(status, 200)
                self.assertEqual(data['total'], 1)
                self.assertEqual(data['items'][0]['question'].splitlines()[1:], ['截止时间：{}', '补充信息：{}', '要求输出：{}'])
                self.assertTrue(data['items'][0]['answer'].startswith('次日行情：'))
                self.assertEqual(data['items'][0]['time_windows']['information_cutoff_utc'], '2026-11-03T15:00:00+08:00')
                self.assertEqual(data['_export']['payload_sha256'], canonical_digest({k: v for k, v in data.items() if k != '_export'}))
                if mode == 'backtest':
                    read.assert_called_once_with(self.server.trading_return_benchmarks[mode], 'backtesting-v1', None)
                else:
                    read.assert_called_once_with(family=None)
        self.assertEqual(question, original)
        for query in ['mode=invalid', 'mode=live&mode=backtest', 'family=unknown', 'download=2']:
            self.assertEqual(self.request('/api/trading-return/bmk/questions?' + query)[0], 400)

    def test_sc_only_backtesting_v2_bmk_route(self):
        from newsdesk.tests.test_bmk_templates import sample
        with patch('newsdesk.sc_backtesting.questions', return_value=[sample()]) as read, \
             patch('newsdesk.sc_backtesting.summary', return_value={'total_questions': 30, 'parent_dataset_id': 'fixture'}):
            status, data = self.request('/api/trading-return/bmk/questions?mode=backtest&bmk=backtesting-v2')
            self.assertEqual(status, 200)
            self.assertEqual(data['bmk_id'], 'backtesting-v2')
            self.assertEqual(data['summary']['parent_dataset_id'], 'fixture')
            read.assert_called_once_with(self.server.trading_return_benchmarks['backtest'], None)
        for query in ('mode=live&bmk=backtesting-v2', 'bmk=unknown', 'bmk=backtesting-v2&bmk=backtesting-v1'):
            self.assertEqual(self.request('/api/trading-return/bmk/questions?' + query)[0], 400)

    def test_wti_v1_and_brent_v3_routes_use_exact_single_market_datasets(self):
        from newsdesk.tests.test_benchmark import FakeContinuous
        reader = self.server.trading_return_benchmarks['backtest']
        reader.continuous_market = FakeContinuous()
        reader.build(days=5)
        for bmk_id, family in [('backtesting-v1', 'WTI'), ('backtestingv3', 'Brent')]:
            status, data = self.request('/api/trading-return/bmk/questions?bmk=' + bmk_id)
            self.assertEqual(status, 200)
            self.assertEqual({q['family'] for q in data['items']}, {family})
            self.assertEqual(data['summary']['total_questions'], 5)
            self.assertEqual(data['bmk_id'], bmk_id)
        self.assertEqual(self.request('/api/trading-return/bmk/questions?mode=live&bmk=backtestingv3')[0], 400)

    def test_date_range_bmk_routes_and_download(self):
        from newsdesk.range_backtesting import build
        from newsdesk.tests.test_range_backtesting import RangeMarket
        reader = self.server.trading_return_benchmarks['backtest']
        reader.continuous_market = RangeMarket()
        for key, family in [('backtestingv4', 'SC'), ('backtestingv5', 'AU'), ('backtestingv6', 'GC')]:
            build(reader, key)
            status, data = self.request('/api/trading-return/bmk/questions?mode=backtest&bmk=' + key + '&family=' + family + '&download=1')
            self.assertEqual(status, 200)
            self.assertEqual(data['bmk_id'], key)
            self.assertTrue(data['items'])
            self.assertEqual({q['family'] for q in data['items']}, {family})
            self.assertEqual(data['summary']['date_range']['end'], '2026-11-24' if family == 'SC' else '2026-09-30')
            self.assertIn('截止时间：{}', data['items'][0]['question'])
            self.assertTrue(data['items'][0]['answer'].startswith('次日行情：'))
        for query in ('mode=live&bmk=backtestingv4', 'mode=live&bmk=backtestingv5',
                      'bmk=backtestingv5&bmk=backtestingv4', 'family=AU'):
            self.assertEqual(self.request('/api/trading-return/bmk/questions?' + query)[0], 400)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.server = create_server(port=0, database=Path(self.temp.name) / "news.sqlite3", seed_demo=False)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = "http://127.0.0.1:{}".format(self.server.server_port)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self.temp.cleanup()

    def request(self, path, payload=None):
        request = Request(self.base + path,
                          data=json.dumps(payload).encode() if payload is not None else None,
                          headers={"Content-Type": "application/json"})
        try:
            with urlopen(request, timeout=5) as response:
                return response.status, json.load(response)
        except HTTPError as error:
            return error.code, json.load(error)

    def test_research_catalog_and_empty_question_list(self):
        status, data = self.request("/api/research")
        self.assertEqual(status, 200)
        self.assertEqual(data["benchmark"]["total_questions"], 0)
        self.assertTrue(any(item["id"] == "env01" for item in data["environments"]))
        self.assertTrue(any(item["id"] == "gpt6.1-sol" for item in data["strategies"]))
        self.assertEqual(self.request("/api/benchmark/questions?family=WTI")[1]["items"], [])
        self.assertEqual(self.request("/api/benchmark/questions?family=unknown")[0], 400)

    def test_build_validation_and_freeze_endpoint(self):
        with patch.object(self.server.benchmarks, "build", return_value={"dataset_id": "frozen", "total_questions": 270}) as build:
            self.assertEqual(self.request("/api/benchmark/build", {"days": True})[0], 400)
            self.assertEqual(self.request("/api/benchmark/build", {"days": 30, "unknown": 1})[0], 400)
            self.assertEqual(self.request("/api/benchmark/build", {"days": 30})[0], 201)
            build.assert_called_once_with(days=30, refresh=False, mode="backtest")

    def test_benchmark_modes_are_separate_and_invalid_mode_is_rejected(self):
        self.assertEqual(self.request("/api/benchmark?mode=live")[1]["mode"], "live")
        self.assertEqual(self.request("/api/benchmark?mode=other")[0], 400)
        self.assertEqual(self.request("/api/benchmark/questions?family=WTI&mode=other")[0], 400)
        with patch.object(self.server.benchmarks, "build", return_value={"dataset_id":"live", "mode":"live"}) as build:
            self.assertEqual(self.request("/api/benchmark/build", {"mode":"live"})[0], 201)
            build.assert_called_once_with(days=30, refresh=False, mode="live")

    def test_september_v2_profile_has_independent_read_and_build_routes(self):
        summary = {"dataset_id": "september-v2", "mode": "backtest", "profile": "v2", "total_questions": 57}
        questions = [{"case_id": "september-case", "family": "SC", "input_date": "2026-09-29", "target_date": "2026-09-30"}]
        with patch.object(self.server.benchmarks, "summary", return_value=summary) as read_summary, \
             patch.object(self.server.benchmarks, "questions", return_value=questions) as read_questions, \
             patch.object(self.server.benchmarks, "build", return_value=summary) as build:
            self.assertEqual(self.request("/api/benchmark?mode=backtest&profile=v2"), (200, summary))
            read_summary.assert_called_once_with(mode="backtest", profile="v2")
            result = self.request("/api/benchmark/questions?mode=backtest&profile=v2&family=SC")[1]
            self.assertEqual(result["items"], questions)
            self.assertEqual(result["profile"], "v2")
            read_questions.assert_called_once_with(family="SC", mode="backtest", profile="v2")
            build.assert_not_called()
            self.assertEqual(self.request("/api/benchmark/build", {"mode": "backtest", "profile": "v2"}), (201, summary))
            build.assert_called_once_with(days=30, refresh=False, mode="backtest", profile="v2")

    def test_september_v2_profile_rejects_ambiguous_or_live_selection(self):
        with patch.object(self.server.benchmarks, "build") as build:
            for route in ("/api/benchmark", "/api/benchmark/questions"):
                for query in ("profile=", "profile=v3", "profile=v1&profile=v2", "mode=live&profile=v2",
                              "mode=backtest&mode=live&profile=v2", "mode=live&profile=v2&history=1"):
                    with self.subTest(route=route, query=query):
                        self.assertEqual(self.request(route + "?" + query)[0], 400)
            for payload in ({"profile": "other"}, {"profile": True}, {"profile": {}},
                            {"profile": "v2", "mode": "live"},
                            {"profile": "v2", "start_date": "2026-08-01"}):
                with self.subTest(payload=payload):
                    self.assertEqual(self.request("/api/benchmark/build", payload)[0], 400)
            build.assert_not_called()

    def test_evaluation_start_validates_before_submitting_and_records_conflict(self):
        with patch.object(self.server.evaluations, "start", return_value={"run_id": "test-run", "status": "running"}) as start:
            self.assertEqual(self.request("/api/evaluations", {"workers": 0})[0], 400)
            self.assertEqual(self.request("/api/evaluations", {"workers": True})[0], 400)
            status, result = self.request("/api/evaluations", {"workers": 4})
            self.assertEqual(status, 202)
            self.assertEqual(result["run_id"], "test-run")
            start.assert_called_once_with(strategy_id="gpt6.1-sol", environment_id="env01", dataset_id=None, workers=4, mode="backtest", family=None)
        with patch.object(self.server.evaluations, "start", side_effect=RuntimeError("已有评估运行中")):
            self.assertEqual(self.request("/api/evaluations", {})[0], 409)

    def test_live_history_routes_are_read_only_and_keep_current_routes_separate(self):
        summary = {"mode": "live", "history": True, "total_questions": 2, "history_revision": "revision", "errors": {"bad": {"message": "damaged"}}}
        questions = [{"case_id": "wti", "family": "WTI"}, {"case_id": "sc", "family": "SC"}]
        with patch.object(self.server.benchmarks, "live_history_summary", return_value=summary) as history_summary, \
             patch.object(self.server.benchmarks, "live_history", return_value={"summary": summary, "questions": questions}) as history, \
             patch.object(self.server.benchmarks, "build") as build, \
             patch.object(self.server.benchmarks, "settle_live") as settle, \
             patch.object(self.server.evaluations, "start") as start:
            self.assertEqual(self.request("/api/benchmark?mode=live&history=1"), (200, summary))
            result = self.request("/api/benchmark/questions?mode=live&history=1&family=SC")[1]
            self.assertEqual(result["items"], [questions[1]])
            self.assertEqual(result["history_revision"], "revision")
            self.assertEqual(result["errors"], summary["errors"])
            self.assertEqual(self.request("/api/benchmark/questions?mode=live&history=1")[1]["total"], 2)
            self.assertEqual(self.request("/api/benchmark?mode=live&history=0")[1]["total_questions"], 0)
            self.assertEqual(self.request("/api/benchmark/questions?mode=live")[1]["items"], [])
            history_summary.assert_called_once()
            self.assertEqual(history.call_count, 2)
            build.assert_not_called()
            settle.assert_not_called()
            start.assert_not_called()

    def test_live_history_parameters_reject_ambiguous_or_nonlive_requests(self):
        for route in ("/api/benchmark", "/api/benchmark/questions"):
            for query in ("history=1", "mode=backtest&history=1", "mode=live&history=", "mode=live&history=true", "mode=live&history=2", "mode=live&history=1&history=0", "mode=live&mode=backtest&history=1"):
                with self.subTest(route=route, query=query):
                    self.assertEqual(self.request(route + "?" + query)[0], 400)

    def test_live_prediction_dialog_route_is_read_only_and_public_proxy_compatible(self):
        dataset_id = "qa-" + "a" * 20
        payload = {"mode": "live", "items": [{"model": "gpt-6.1-sol", "status": "pending"}], "total": 1}
        route = "/api/benchmark?mode=live&kind=predictions&dataset_id=" + dataset_id + "&case_id=case-1"
        with patch("newsdesk.live_predictions.live_question_predictions", return_value=payload) as read, \
             patch.object(self.server.benchmarks, "build") as build, \
             patch.object(self.server.benchmarks, "settle_live") as settle, \
             patch.object(self.server.evaluations, "start") as start:
            self.assertEqual(self.request(route), (200, payload))
            read.assert_called_once_with(self.server.benchmarks, self.server.evaluations, dataset_id, "case-1")
            build.assert_not_called()
            settle.assert_not_called()
            start.assert_not_called()
        with patch("newsdesk.live_predictions.live_question_predictions", side_effect=LookupError("missing")):
            self.assertEqual(self.request(route)[0], 404)
        with patch("newsdesk.live_predictions.live_question_predictions", side_effect=ValueError("damaged")):
            self.assertEqual(self.request(route)[0], 503)

    def test_live_prediction_dialog_route_rejects_injection_and_ambiguous_parameters(self):
        dataset_id = "qa-" + "a" * 20
        prefix = "/api/benchmark?kind=predictions&"
        for query in ("mode=backtest&dataset_id=" + dataset_id + "&case_id=case",
                      "mode=live&case_id=case", "mode=live&dataset_id=../../private&case_id=case",
                      "mode=live&dataset_id=" + dataset_id + "&case_id=..%2Fprivate",
                      "mode=live&dataset_id=" + dataset_id + "&case_id=case&case_id=other",
                      "mode=live&mode=backtest&dataset_id=" + dataset_id + "&case_id=case"):
            with self.subTest(query=query):
                self.assertEqual(self.request(prefix + query)[0], 400)

    def test_evaluation_history_and_missing_run(self):
        self.assertEqual(self.request("/api/evaluations")[1]["items"], [])
        self.assertEqual(self.request("/api/evaluations/not-a-run")[0], 404)
        self.assertEqual(self.request("/data/evaluations/labels.json")[0], 404)

    def test_case_trace_is_lazy_and_downloadable(self):
        transcript = {"run_id": "test-run", "case_id": "case-1",
                      "reasoning_capture": "public_summary_only", "conversation": []}
        with patch.object(self.server.evaluations, "get_case_trace", return_value=transcript) as trace:
            self.assertEqual(self.request("/api/evaluations/test-run/cases/case-1/trace"), (200, transcript))
            trace.assert_called_once_with("test-run", "case-1")
            with urlopen(self.base + "/api/evaluations/test-run/cases/case-1/trace?download=1", timeout=5) as response:
                exported = json.load(response)
                self.assertEqual({k: v for k, v in exported.items() if k != '_export'}, transcript)
                self.assertEqual(exported['_export']['timezone'], 'UTC+8')
                self.assertIn('attachment; filename="env01-case-1-trace.json"', response.headers["Content-Disposition"])

    def test_case_trace_rejects_missing_and_malformed_identifiers(self):
        with patch.object(self.server.evaluations, "get_case_trace", side_effect=ValueError("invalid case")):
            self.assertEqual(self.request("/api/evaluations/run/cases/%2E%2E/trace")[0], 404)
        with patch.object(self.server.evaluations, "get_case_trace") as trace:
            self.assertEqual(self.request("/api/evaluations/run/cases/extra/case/trace")[0], 404)
            trace.assert_not_called()

    def test_live_settlement_endpoint_scores_frozen_predictions_without_start(self):
        with patch.object(self.server.evaluations, "settle", return_value={"run_id":"live", "pending":1}) as settle, patch.object(self.server.evaluations, "start") as start:
            self.assertEqual(self.request("/api/evaluations/live/settle", {"refresh":True})[0], 200)
            settle.assert_called_once_with("live", refresh=True)
            start.assert_not_called()
            self.assertEqual(self.request("/api/evaluations/live/settle", {"refresh":"yes"})[0], 400)


if __name__ == "__main__":
    unittest.main()
