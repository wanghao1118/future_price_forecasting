"""Direct Flash transport and isolated per-run routing (no real HTTP)."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from env.runtime import flash1017 as api


class Flash1017Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        token = self.root / ".config/buyerbench/flash1017-api-key"
        token.parent.mkdir(parents=True)
        token.write_text(" fixture-only\n")
        self.work = self.root / "audit"
        for target, value in [(patch.object(Path, "home", return_value=self.root), "home_mock"),
                              (patch.object(api, "OPS_RUNTIME_ROOT", self.root), "root_mock"),
                              (patch.object(api, "build_opener"), "opener")]:
            setattr(self, value, target.start())
            self.addCleanup(target.stop)
        self.open = self.opener.return_value.open
        self.payload = dict(model=api.MODEL, messages=[dict(role="user", content="check")], stream=False)

    def test_direct_probe(self):
        data = dict(model=api.MODEL, choices=[dict(message=dict(content='{"ok":true}', reasoning='private-test'))])
        self.open.return_value.__enter__.return_value.read.return_value = json.dumps(data).encode()
        self.assertEqual(api.call_json("check", work=self.work, max_output_tokens=1200), {"ok": True})
        req = self.open.call_args.args[0]
        self.assertEqual(req.full_url, 'http://127.0.0.1:18917/v1/chat/completions')
        self.assertEqual(req.get_header("Authorization"), "Bearer fixture-only")
        self.assertEqual(self.open.call_args.kwargs["timeout"], 1500)
        self.assertIs(json.loads(req.data)["stream"], False)
        self.assertEqual(self.opener.call_args.args[0].proxies, {})
        for path in self.work.glob("*"):
            self.assertNotIn("fixture-only", path.read_text())
            self.assertNotIn("private-test", path.read_text())

    def test_no_transport_retry(self):
        self.open.side_effect = HTTPError(api.URL, 503, "offline", {}, None)
        with self.assertRaisesRegex(RuntimeError, "HTTP 503"):
            api.request(self.payload, self.work)
        self.assertEqual(self.open.call_count, 1)

    def test_invalid_input_is_rejected_locally(self):
        for changes in [dict(stream=True), dict(model="deepseek-v4.1-flash"), dict(messages=[]),
                        dict(messages=[dict(role="user", content="中"*710000)])]:
            with self.assertRaises(ValueError):
                api.request(dict(self.payload, **changes), self.work)
        self.open.assert_not_called()

    def test_wrong_backend_rejected(self):
        self.open.return_value.__enter__.return_value.read.return_value = b'{"model":"other","choices":[{}]}'
        with self.assertRaises(RuntimeError):
            api.request(self.payload, self.work)

    def test_worker_roles(self):
        code = """
from unittest.mock import patch
from env.runtime import flash1017 as api
api.configure_worker(dict(model=api.MODEL, provider=api.PROVIDER, strategy_id=api.STRATEGY,
                          trading_environment_id='env-v9', mode='backtest'))
from env.runtime import evaluation
from front_end.trading_return import _call_aihub_json
from env.env_v9.agents import data_eval, memory_leakage
from env.env_v9 import search_scoring
from mcp.indicator_search.agents import time_gate as indicators
from mcp.macro_factors_search.agents import time_gate as macro
assert all(m.MODEL == api.MODEL for m in [data_eval,memory_leakage,search_scoring,indicators,macro])
assert evaluation.Flash1017Predictor().provider == api.PROVIDER
assert evaluation.strategy_config(api.STRATEGY)['model'] == api.MODEL
with patch.object(api, 'call_json', return_value={'ok':True}) as fake:
    assert _call_aihub_json('gpt-6.1-sol','check')['ok']
    assert search_scoring._default_caller(api.MODEL, 'check', work=None, max_output_tokens=6500)['ok']
    assert fake.call_count == 2
try: evaluation.AIHubPricePredictor('deepseek-v4-pro')
except RuntimeError: pass
else: raise AssertionError('AIHub enabled in direct worker')
"""
        subprocess.run([sys.executable, "-c", code], check=True, cwd=Path(__file__).resolve().parents[2])
        self.assertFalse(api.WORKER)
        self.assertEqual(api.review_model(), "gpt-6.1-sol")

class BudgetTests(unittest.TestCase):
    def test_exact_context_boundary(self):
        for maximum in (api.budget.FORECAST, api.budget.AUDIT, api.budget.GRADE):
            payload = dict(max_tokens=maximum, messages=[dict(role="user", content="x")])
            boundary = api.budget.CONTEXT - maximum - api.budget.MARGIN
            with patch.object(api.budget, 'count', return_value=boundary):
                sent, m = api.budget.fit(payload)
                self.assertEqual(m['input_limit'], boundary)
                self.assertEqual(sent, payload)
            with patch.object(api.budget, 'count', return_value=boundary+1):
                with self.assertRaisesRegex(ValueError, "input_exceeds_budget"):
                    api.budget.fit(payload)

    def test_long_tool_history_lossless(self):
        from env.env_v9.agents.memory_leakage import restore_indicator_rows
        rows = [dict(date='2026-10-%02d'%i, x=i, repeated='r'*500) for i in range(1, 10)]
        original = json.dumps(dict(rows=rows))
        messages = [dict(role='user',content='test')] + [dict(role='tool',tool_call_id=i,content=original)
                                                         for i in ['a','b']]
        payload = dict(max_tokens=24576, messages=messages, tools=[{}])
        with patch.object(api.budget, 'count', side_effect=[240000,150000]):
            sent, meta = api.budget.fit(payload)
        self.assertTrue(meta['compacted'])
        self.assertEqual(restore_indicator_rows(json.loads(sent['messages'][1]['content'])['rows']), rows)
        self.assertEqual(json.loads(sent['messages'][2]['content'])['identical_tool_result_ref'], 'a')
        self.assertEqual(messages[1]['content'], original)
        self.assertEqual(messages[0]['content'], 'test')

class AdaptiveBudgetTests(unittest.TestCase):
    def setUp(self):
        self.payload = dict(model=api.MODEL, messages=[dict(role='user',content='x')],
                            stream=False, max_tokens=32768)
        self.cut = dict(choices=[dict(finish_reason='length', message=dict(content='partial'))])
        self.ok = dict(choices=[dict(finish_reason='stop', message=dict(content='complete'))])
        for p in (patch.object(api, 'WORKER', True), patch.object(api, '_expanded', {})):
            p.start()
            self.addCleanup(p.stop)

    def test_restart_only_truncated_generation(self):
        with patch.object(api.budget, 'count', return_value=120000), patch.object(
                api, '_send', side_effect=[self.cut,self.ok,self.ok]) as send:
            self.assertEqual(api.request(self.payload,None),self.ok)
            self.assertEqual(api.request(self.payload,None),self.ok)
            self.assertEqual([c.args[0]['max_tokens'] for c in send.call_args_list],[32768,65536,65536])
            self.assertEqual(send.call_args_list[0].args[3]['generation_group'],
                             send.call_args_list[1].args[3]['generation_group'])
            self.assertEqual(self.payload['max_tokens'],32768)
            self.assertEqual(send.call_args_list[0].args[0]['messages'],send.call_args_list[1].args[0]['messages'])

    def test_long_input_bounded_growth(self):
        with patch.object(api.budget, 'count', return_value=210245), patch.object(
                api,'_send',side_effect=[self.cut,self.ok]) as send:
            api.request(self.payload,None)
            self.assertEqual(send.call_args_list[-1].args[0]['max_tokens'],47803)

    def test_no_partial_return_if_full(self):
        with patch.object(api.budget,'count',return_value=225280),patch.object(api,'_send',return_value=self.cut) as send:
            with self.assertRaisesRegex(RuntimeError,'window_exhausted'):
                api.request(self.payload,None)
            self.assertEqual(send.call_count,1)

    def test_no_http_retry(self):
        with patch.object(api.budget,'count',return_value=100),patch.object(api,'_send',side_effect=RuntimeError('HTTP 503')) as send:
            with self.assertRaisesRegex(RuntimeError,'503'):
                api.request(self.payload,None)
            self.assertEqual(send.call_count,1)
