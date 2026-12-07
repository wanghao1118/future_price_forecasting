"""Read-only boundary, field contracts, temporal integrity and stdio integration."""
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from market_data_runtime import DataError, serve


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


TS = load('tushare_data_service', ROOT / 'tushare_search_mcp/service.py').TushareMCP
FD = load('findesk_data_service', ROOT / 'findesk_search_mcp/service.py').FinDeskMCP


class FakeHTTP:
    def __init__(self, payload=None, http=200):
        self.payload = payload or {}
        self.http = http
        self.calls = []

    def request(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        return self.http, self.payload


class MarketMCPTests(unittest.TestCase):
    def ts(self, payload=None):
        fake = FakeHTTP(payload)
        return TS(ROOT / 'tushare_search_mcp', env_file='/no-market-test-env', transport=fake), fake

    def fd(self, payload=None, http=200):
        fake = FakeHTTP(payload, http)
        return FD(ROOT / 'findesk_search_mcp', env_file='/no-market-test-env', transport=fake), fake

    def test_numeric_named_interest_fields_and_market_units_are_discoverable(self):
        service, fake = self.ts()
        fields = service.call('tushare_describe_dataset', {'dataset_id': 'shibor'})['items']
        self.assertIn('1w', {x['name'] for x in fields})
        day = service.call('tushare_describe_dataset', {'dataset_id': 'daily', 'field_query': 'amount'})
        self.assertTrue(any('千元' in x['description'] for x in day['items']))
        minute = service.call('tushare_describe_dataset', {'dataset_id': 'stk_mins', 'field_query': 'amount'})
        self.assertTrue(any('元' in x['description'] for x in minute['items']))
        self.assertEqual(fake.calls, [])

    def test_unknown_fields_do_not_issue_a_provider_request(self):
        service, fake = self.ts()
        with self.assertRaises(DataError) as error:
            service.call('tushare_query', dict(dataset_id='daily', parameters={'ts_code': '600519.SH'}, fields=['invented_price']))
        self.assertEqual(error.exception.payload['error_code'], 'unknown_fields')
        self.assertEqual(fake.calls, [])

    def test_account_and_credential_overrides_cannot_be_smuggled_in_params(self):
        service, fake = self.ts()
        with self.assertRaises(DataError):
            service.call('tushare_query', dict(dataset_id='daily', parameters={'token': 'untrusted'}, fields=['close']))
        with self.assertRaises(DataError):
            service.call('tushare_query', dict(dataset_id='daily', parameters={}, fields=['close'], account=True))
        self.assertEqual(fake.calls, [])

    def test_save_delete_are_discoverable_but_never_executed(self):
        service, fake = self.ts()
        for name in ['p_save', 'p_delete']:
            self.assertFalse(service.describe(name)['callable'])
            with self.assertRaises(DataError):
                service.call('tushare_query', dict(dataset_id=name, parameters={}, fields=['name']))
        self.assertEqual(fake.calls, [])

    def test_tushare_field_alignment_and_explicit_preview(self):
        payload = dict(code=0, data=dict(fields=['ts_code', 'trade_date', 'close'],
            items=[['600519.SH', '20261204', 1513.0]] * 3, has_more=False))
        service, fake = self.ts(payload)
        result = service.call('tushare_query', dict(dataset_id='daily', parameters={'trade_date': '20261204'},
                                                  fields=['close'], max_rows=1))
        self.assertEqual(result['status'], 'partial')
        self.assertEqual(result['provider_row_count'], 3)
        self.assertEqual(result['returned_count'], 1)
        self.assertTrue(result['preview_truncated'])
        self.assertIn('trade_date', fake.calls[0][1]['body']['fields'])
        service.http.payload['data']['items'] = [[1, 2]]
        with self.assertRaises(DataError):
            service.call('tushare_query', dict(dataset_id='daily', parameters={}, fields=['close']))

    def test_invalid_dates_are_rejected_before_network_billing(self):
        for service, fake in [self.ts(), self.fd()]:
            args = dict(dataset_id='history' if service.provider == 'findesk' else 'daily',
                        parameters=dict(start_date='2026-12-04', end_date='2026-12-01'))
            if service.provider == 'tushare':
                args['fields'] = ['close']
            with self.assertRaises(DataError):
                service.call(service.provider + '_query', args)
            self.assertEqual(fake.calls, [])

    def test_findesk_nested_data_field_names_are_exposed(self):
        service, fake = self.fd()
        info = service.describe('global_macro_series', 'rows[].value')
        self.assertIn('data.rows[].value', {x['name'] for x in info['items']})
        self.assertIn('items[].headline', {x['name'] for x in service.describe('latest_news', 'headline')['items']})
        self.assertEqual(fake.calls, [])

    def test_findesk_macro_alias_is_mapped_and_disclosed(self):
        body = dict(code=200, data=dict(time=['2026-09-21'], edb_value=[6.7487]), quota_used=1)
        service, fake = self.fd(body)
        result = service.call('findesk_query', dict(dataset_id='macro', parameters=dict(
            codes='ffd.macro.fx.usdcny.central_parity', start_date='2026-09-21', end_date='2026-09-25')))
        self.assertEqual(fake.calls[0][1]['body']['codes'], 'M002842089')
        self.assertEqual(result['code_mappings'][0]['requested_id'], 'ffd.macro.fx.usdcny.central_parity')
        self.assertEqual(result['status'], 'ok')

    def test_findesk_fallback_value_is_not_released_for_requested_date(self):
        body = dict(code=200, data=dict(time=['2026-12-03'], value=['6.7052']), quota_used=1,
                    edb_coverage=dict(latest_observation_by_code={'M002842089': {'value': '6.7052'}}),
                    warnings=['fallback value 6.7052'])
        service, fake = self.fd(body)
        result = service.call('findesk_query', dict(dataset_id='macro', parameters=dict(
            codes='M002842089', start_date='2026-12-04', end_date='2026-12-04')))
        self.assertEqual(result['status'], 'date_mismatch')
        self.assertEqual(result['rows'], [])
        self.assertNotIn('6.7052', json.dumps(result))
        self.assertEqual(result['billing']['quota_used'], 1)
        self.assertEqual(len(fake.calls), 1)

    def test_empty_macro_preserves_the_nonzero_charge(self):
        body = dict(code=200, data=dict(rows=[], summary={'production_ready': False}), meta={'charged_points': 1})
        service, fake = self.fd(body)
        result = service.call('findesk_query', dict(dataset_id='global_macro_series', parameters=dict(
            series_id='DGS10', start_date='2026-12-04', end_date='2026-12-04', limit=1)))
        self.assertEqual(result['status'], 'no_results')
        self.assertEqual(result['billing']['charged_points'], 1)
        self.assertEqual(len(fake.calls), 1)

    def test_closed_options_and_undocumented_function_do_not_call_provider(self):
        service, fake = self.fd()
        for args in [dict(dataset_id='options_market_data', parameters={}),
                     dict(dataset_id='macro', parameters={'function': 'ffd_virtual_portfolio'})]:
            with self.assertRaises(DataError):
                service.call('findesk_query', args)
        self.assertEqual(fake.calls, [])

    def test_field_search_uses_only_the_declared_dictionary(self):
        service, fake = self.fd(dict(results=[{'field_code': 'test', 'field_name': '收盘价',
            'ifind_mappings': [{'route': str(i)} for i in range(3)]}], total=1))
        result = service.call('findesk_search_fields', dict(query='收盘价', scope='topics', limit=2))
        self.assertEqual(fake.calls[0][0], ('findesk', '/api/v1/catalog/topic-fields'))
        self.assertEqual(fake.calls[0][1]['query']['q'], '收盘价')
        self.assertEqual(result['provider_row_count'], 1)
        self.assertEqual(len(result['response']['results'][0]['ifind_mappings']), 3)

    def test_provider_rejection_is_returned_once_without_inventing_zero_billing(self):
        body = dict(detail=dict(error_code='UPSTREAM_CAPABILITY_UNAVAILABLE', retryable=False, request_id='test-id'))
        service, fake = self.fd(body, 400)
        result = service.call('findesk_query', dict(dataset_id='macro', parameters={'codes': 'EMG00000745'}))
        self.assertEqual(result['status'], 'unavailable')
        self.assertIsNone(result['billing']['charged_points'])
        self.assertEqual(len(fake.calls), 1)

    def test_stdio_notifications_errors_and_credential_redaction(self):
        service, fake = self.ts()
        service.secrets['TUSHARE_TOKEN'] = 'private-test-token'
        service.http.payload = dict(code=2002, msg='failed private-test-token')
        messages = [dict(jsonrpc='2.0', id=1, method='initialize', params={'protocolVersion': 'future-version'}),
                    dict(jsonrpc='2.0', method='notifications/initialized'),
                    dict(jsonrpc='2.0', id=2, method='tools/list'),
                    dict(jsonrpc='2.0', id=3, method='tools/call', params=dict(name='tushare_query', arguments=dict(dataset_id='daily', parameters={}, fields=['close'])))]
        input_stream = io.StringIO('\n'.join(map(json.dumps, messages)) + '\nnot-json\n')
        output = io.StringIO()
        serve(service, input_stream, output)
        replies = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(len(replies), 4)
        self.assertEqual(replies[0]['result']['protocolVersion'], '2025-11-25')
        self.assertTrue(replies[2]['result']['isError'])
        self.assertEqual(replies[3]['error']['code'], -32700)
        self.assertNotIn('private-test-token', output.getvalue())

    def test_real_entrypoints_work_from_an_unrelated_working_directory(self):
        messages = [dict(jsonrpc='2.0', id=1, method='initialize', params={'protocolVersion': '2025-11-25'}),
                    dict(jsonrpc='2.0', id=2, method='tools/list'),
                    dict(jsonrpc='2.0', id=3, method='tools/call', params=dict(name='', arguments={}))]
        for provider, count in [('tushare', 4), ('findesk', 6)]:
            messages[2]['params']['name'] = provider + '_health'
            result = subprocess.run([sys.executable, str(ROOT / (provider + '_search_mcp/main.py')),
                                     '--env-file', '/no-market-test-env'],
                input='\n'.join(map(json.dumps, messages))+'\n', text=True, capture_output=True,
                cwd='/tmp', timeout=15, check=True)
            replies = [json.loads(line) for line in result.stdout.splitlines()]
            self.assertEqual(replies[0]['result']['serverInfo']['name'], provider + '_search_mcp')
            self.assertEqual(len(replies[1]['result']['tools']), count)
            self.assertEqual(replies[2]['result']['structuredContent']['status'], 'ok')
            self.assertEqual(result.stderr, '')


if __name__ == '__main__':
    unittest.main()
