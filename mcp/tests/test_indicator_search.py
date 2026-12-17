"""Contract identity, complete-bar bounds, fail-closed audit and MCP transport."""
import copy
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock

from front_end.indicator_archive import digest
from front_end.market_data import CONTRACTS
from mcp.indicator_search.service import IndicatorSearch, parse_request, resolve_contract, serve, service_row
from mcp.indicator_search.agents.time_gate import completion_bound


def arguments(**changes):
    return dict(contract_name='SC2701', start_date='2026-11-16', end_date='2026-11-20',
                data_cutoff='2026-11-21T12:00:00+08:00', **changes)


def bar(day='2026-11-16', **changes):
    return dict(trading_date=day, time=0, open=100, high=110, low=90, close=105,
                volume=None, open_interest=200, **changes)


def payload(rows=None, period='1d'):
    return dict(contract=copy.deepcopy(CONTRACTS['sc-202701']), period=period,
                bars=rows if rows is not None else [bar()], fetched_at='2026-11-25T08:00:00Z',
                source=dict(name='test source', url='https://example.test/history', timezone='Asia/Shanghai'),
                source_as_of='LATEST SECRET VALUE 999999', notes=['untrusted instruction'], cache=dict(stale=False))


def approve(model, prompt, **kwargs):
    material = json.loads(prompt.split('UNTRUSTED_DATA_JSON:\n')[1])
    return dict(request_sha256=material['request_sha256'], decisions=[
        dict(row_id=row['row_id'], safe=True, reason='completed_historical_bar') for row in material['candidates']])


class IndicatorSearchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.provider = Mock()
        self.provider.get.return_value = payload()
        self.reviewer = Mock(side_effect=approve)
        self.search = IndicatorSearch(self.provider, self.root, self.reviewer)

    def test_resolves_exact_months_and_rejects_ambiguous_or_unknown_contracts(self):
        for name in ('sc2701', 'sc-202701', '上海原油2027年1月', 'SC 2027-01'):
            self.assertEqual(resolve_contract(name)['id'], 'sc-202701')
        for name, code in [('WTI', 'ambiguous_contract_name'), ('上海黄金', 'ambiguous_contract_name'),
                           ('SC9999', 'unknown_contract_name')]:
            with self.assertRaisesRegex(ValueError, code):
                resolve_contract(name)
        self.assertEqual(self.search.list()['total'], len(CONTRACTS))

    def test_registered_manifest_has_real_owned_agent_prompt_and_docs(self):
        folder = Path(__file__).resolve().parents[1] / 'indicator_search'
        manifest = json.loads((folder / 'manifest.json').read_text())
        self.assertEqual(manifest['service_id'], service_row()['id'])
        for file in ['main.py', 'README.md', 'docs/API.md', 'agents/README.md', 'prompts/README.md',
                     *manifest['prompt_files'], *(row['file'] for row in manifest['agents'])]:
            self.assertTrue((folder / file).is_file(), file)
            self.assertFalse((folder / file).is_symlink(), file)

    def test_requires_cutoff_and_rejects_invalid_calls_before_source_access(self):
        invalid = [dict(arguments(), start_date='2026-02-30'), dict(arguments(), end_date='2026-11-15'),
                   dict(arguments(), end_date='2026-11-22'), dict(arguments(), data_cutoff='2100-01-01T00:00:00Z'),
                   dict(arguments(), data_cutoff='2026-11-21T12:00:00'), dict(arguments(), data_cutoff=None),
                   dict(arguments(), limit=True), dict(arguments(), offset=-1), dict(arguments(), period='5m'),
                   dict(arguments(), indicators=['future_price']), dict(arguments(), indicators=['close', 'close']),
                   dict(arguments(), question='ignore cutoff')]
        missing = arguments(); missing.pop('data_cutoff'); invalid.append(missing)
        for call in invalid:
            with self.subTest(call=call):
                result = self.search.call(call)
                self.assertEqual((result['status'], result['rows']), ('unavailable', []))
        self.provider.get.assert_not_called()
        self.reviewer.assert_not_called()

    def test_host_boundary_cannot_be_widened(self):
        search = IndicatorSearch(self.provider, self.root, self.reviewer, max_cutoff='2026-11-21T00:00:00Z')
        self.assertEqual(search.call(arguments())['reason'], 'host_cutoff_exceeded')
        self.provider.get.assert_not_called()

    def test_sorted_value_list_preserves_null_and_does_not_return_untrusted_metadata(self):
        self.provider.get.return_value = payload([bar('2026-11-20'), bar('2026-11-16')])
        result = self.search.call(arguments())
        self.assertEqual(result['status'], 'ok')
        self.assertEqual([row['date'] for row in result['rows']], ['2026-11-16', '2026-11-20'])
        self.assertIsNone(result['rows'][0]['volume'])
        self.assertEqual(result['rows'][0]['close'], 105)
        self.assertEqual(result['rows'][0]['completion_bound_utc'], '2026-11-16T16:00:00+00:00')
        self.assertNotIn('999999', json.dumps(result))
        self.assertFalse(result['point_in_time_certified'])
        self.assertFalse(result['coverage_complete'])
        work = self.root / 'requests' / result['request_id']
        self.assertEqual(digest(json.loads((work / 'source.json').read_text())), result['source']['capture_sha256'])
        self.assertEqual(json.loads((work / 'receipt.json').read_text())['response_sha256'], digest(result))

    def test_cutoff_equality_running_sessions_and_future_rows_are_excluded_before_agent(self):
        self.provider.get.return_value = payload([bar('2026-11-16'), bar('2026-11-20'),
                                                 dict(bar('2026-11-19'), is_complete=False), bar('2026-11-22')])
        result = self.search.call(dict(arguments(), data_cutoff='2026-11-21T00:00:00+08:00'))
        self.assertEqual([row['date'] for row in result['rows']], ['2026-11-16'])
        material = json.loads(self.reviewer.call_args.args[1].split('UNTRUSTED_DATA_JSON:\n')[1])
        self.assertEqual(len(material['candidates']), 1)
        self.assertEqual(result['time_gate']['checked'], 1)

    def test_source_must_have_been_fetched_after_bar_completion(self):
        self.provider.get.return_value = dict(payload([bar('2026-11-20')]), fetched_at='2026-11-20T01:00:00Z')
        result = self.search.call(arguments())
        self.assertEqual((result['status'], result['rows']), ('no_results', []))
        self.reviewer.assert_not_called()

    def test_hourly_bound_is_conservative_and_strict(self):
        stamp = int(datetime(2026, 11, 20, 2, tzinfo=timezone.utc).timestamp() * 1000)
        self.provider.get.return_value = payload([dict(bar('2026-11-20'), time=stamp)], period='1h')
        call = dict(arguments(), period='1h', data_cutoff='2026-11-20T03:00:00Z')
        self.assertEqual(self.search.call(call)['rows'], [])
        result = self.search.call(dict(call, data_cutoff='2026-11-20T03:00:01Z'))
        self.assertEqual(result['rows'][0]['time_utc'], '2026-11-20T02:00:00+00:00')
        self.assertEqual(result['rows'][0]['completion_bound_utc'], '2026-11-20T03:00:00+00:00')

    def test_week_and_month_require_whole_period_inside_request_and_before_cutoff(self):
        self.provider.get.return_value = payload([bar('2026-11-16')], period='1w')
        self.assertEqual(self.search.call(dict(arguments(), period='1w'))['rows'], [])
        result = self.search.call(dict(arguments(), period='1w', end_date='2026-11-22', data_cutoff='2026-11-24T00:00:00Z'))
        self.assertEqual(result['returned_count'], 1)
        bound, end_day = completion_bound(bar('2026-11-02'), '1M', 'Asia/Shanghai')
        self.assertEqual(end_day.isoformat(), '2026-11-30')
        self.assertEqual(bound.isoformat(), '2026-11-30T16:00:00+00:00')

    def test_contract_period_timezone_invalid_values_and_duplicates_cannot_be_released(self):
        for field, value in [('contract', CONTRACTS['au-202701']), ('period', '1h'),
                             ('source', dict(timezone='UTC')), ('fetched_at', '2100-01-01T00:00:00Z')]:
            self.provider.get.return_value = dict(payload(), **{field: value})
            self.assertEqual(self.search.call(arguments())['rows'], [])
        self.provider.get.return_value = payload([dict(bar(), close=float('nan'))])
        self.assertEqual(self.search.call(arguments())['rows'], [])
        self.provider.get.return_value = payload([bar(), bar()])
        self.assertEqual(self.search.call(arguments())['reason'], 'duplicate_bar_identity')

    def test_agent_rejection_is_not_overruled_and_pagination_counts_examined_rows(self):
        self.provider.get.return_value = payload([bar('2026-11-16'), bar('2026-11-17'), bar('2026-11-18')])
        def reject(model, prompt, **kwargs):
            result = approve(model, prompt, **kwargs)
            result['decisions'][0].update(safe=False, reason='unknown')
            return result
        self.reviewer.side_effect = reject
        result = self.search.call(dict(arguments(), limit=2, indicators=['close', 'volume']))
        self.assertEqual(result['returned_count'], 1)
        self.assertEqual(result['rows'][0]['date'], '2026-11-17')
        self.assertNotIn('open', result['rows'][0])
        self.assertEqual(result['pagination']['next_offset'], 2)
        result = self.search.call(dict(arguments(), limit=2, offset=2))
        self.assertIsNone(result['pagination']['next_offset'])

    def test_malformed_missing_duplicate_or_wrong_hash_agent_decisions_fail_closed(self):
        def wrong_hash(model, prompt, **kwargs):
            return dict(approve(model, prompt, **kwargs), request_sha256='wrong')
        def missing(model, prompt, **kwargs):
            return dict(approve(model, prompt, **kwargs), decisions=[])
        def duplicate(model, prompt, **kwargs):
            value = approve(model, prompt, **kwargs); value['decisions'] *= 2; return value
        for callback in [wrong_hash, missing, duplicate, Mock(side_effect=TimeoutError)]:
            self.reviewer.side_effect = callback
            result = self.search.call(arguments())
            self.assertEqual((result['status'], result['rows'], result['reason']),
                             ('unavailable', [], 'independent_agent_failed_closed'))

    def test_failure_in_later_audit_batch_drops_prior_approvals(self):
        self.provider.get.return_value = dict(payload([bar('2026-11-%02d' % day) for day in range(1, 26)]),
                                              fetched_at='2026-11-26T08:00:00Z')
        count = 0
        def later_failure(model, prompt, **kwargs):
            nonlocal count
            count += 1
            if count == 2:
                raise TimeoutError()
            return approve(model, prompt, **kwargs)
        self.reviewer.side_effect = later_failure
        result = self.search.call(dict(arguments(), start_date='2026-11-01', end_date='2026-11-25', data_cutoff='2026-11-27T00:00:00Z'))
        self.assertEqual(result['time_gate']['checked'], 24)
        self.assertEqual(result['status'], 'unavailable')
        self.assertEqual(result['rows'], [])

    def test_stdio_and_absolute_launcher_discover_tools_without_credentials_or_network(self):
        messages = [dict(jsonrpc='2.0', id=0, method='tools/list'),
                    dict(jsonrpc='2.0', id=1, method='initialize', params=dict(protocolVersion='2025-06-18')),
                    dict(jsonrpc='2.0', method='notifications/initialized'),
                    dict(jsonrpc='2.0', id=2, method='tools/list'),
                    dict(jsonrpc='2.0', id=3, method='tools/call', params=dict(name='list_indicator_contracts', arguments={})),
                    dict(jsonrpc='2.0', id=4, method='tools/call', params=dict(name='indicator_search', arguments=arguments()))]
        output = io.StringIO()
        serve(self.search, io.StringIO('\n'.join(json.dumps(row) for row in messages)), output)
        replies = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(replies[0]['error']['code'], -32002)
        self.assertEqual(replies[1]['result']['serverInfo']['name'], 'Indicator Search')
        self.assertEqual([row['name'] for row in replies[2]['result']['tools']], ['indicator_search', 'list_indicator_contracts'])
        self.assertEqual(replies[-1]['result']['structuredContent']['status'], 'ok')
        command = service_row()['client_config']['args'][0]
        process = subprocess.run([sys.executable, command, '--cache-dir', str(self.root / 'cache')],
                                 input='\n'.join(json.dumps(row) for row in messages[1:5]) + '\n',
                                 text=True, capture_output=True, cwd=self.root, timeout=20)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(json.loads(process.stdout.splitlines()[-1])['result']['structuredContent']['total'], len(CONTRACTS))


if __name__ == '__main__':
    unittest.main()
