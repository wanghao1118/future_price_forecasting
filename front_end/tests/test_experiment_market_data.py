"""Real native tool dispatch, historical boundaries, and trace replay integrity."""

import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from env.runtime import experiment_market_data as market
from env.runtime.evaluation import AIHubPricePredictor
from env.runtime.environment_policy import allowed_tools
from front_end.indicator_archive import digest, timestamp, write_json
from front_end.trading_return import _case_for_cutoff


class FakeHTTP:
    def __init__(self, payload):
        self.payload, self.calls = payload, []

    def request(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        return 200, copy.deepcopy(self.payload)


def review(request, response, directory):
    result = dict(request_sha256=digest(dict(request=request, response=response)), safe=True, reason='fixture')
    write_json(directory / 'decision.json', result)
    return result


class MarketExperimentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.case = _case_for_cutoff('Predict next day oil', timestamp('2026-10-21T07:00:00Z'), 'WTI', 'market-fixture')
        self.context = dict(case=self.case, environment_id='env01')

    def bind(self, provider='tushare', payload=None):
        self.context.update(market.install(self.root / 'run', dict(mcp=[provider + '_search_mcp'])))
        if payload is None:
            payload = (dict(code=0, data=dict(fields=['trade_date', 'close'], items=[['20261019', 70]]))
                       if provider == 'tushare' else
                       dict(code=200, data=dict(time=['2026-10-19'], close=[70]), meta=dict(billing=dict(charged=1))))
        http = FakeHTTP(payload)
        service = market.service_class(provider)(market.PROJECT_ROOT / 'mcp' / (provider + '_search_mcp'),
                                                 env_file='/no-market-fixture-env', transport=http)
        bound = market.BoundMarketData(self.context, self.root / 'work', services={provider: service}, reviewer=review)
        args = (dict(dataset_id='fut_daily', parameters=dict(trade_date='20261019'), fields=['close'])
                if provider == 'tushare' else
                dict(dataset_id='history', parameters=dict(codes='fixture', indicators='close', start_date='2026-10-19', end_date='2026-10-19')))
        bound.call(provider + '_describe_dataset', dict(dataset_id=args['dataset_id']))
        return bound, http, args

    def test_host_cutoff_blocks_future_or_implicit_queries_before_network(self):
        bound, http, args = self.bind()
        for params in [{}, dict(trade_date='20261022'), dict(trade_date='20261021'), dict(end_date='2026-10-20')]:
            response = bound.call('tushare_query', dict(args, parameters=params))
            self.assertEqual(response['status'], 'unavailable')
        self.assertFalse(http.calls)
        self.assertTrue(bound.missing)

    def test_catalogue_alone_and_schema_errors_cannot_satisfy_source_use(self):
        bound, http, args = self.bind()
        response = bound.call('tushare_query', dict(args, fields=['invented_field']))
        self.assertEqual(response['status'], 'unavailable')
        self.assertFalse(response['query_attempted'])
        self.assertTrue(bound.missing)
        self.assertFalse(http.calls)

    def test_findesk_native_news_end_at_is_checked_and_reaches_the_supplier(self):
        bound, http, _ = self.bind('findesk')
        bound.call('findesk_describe_dataset', dict(dataset_id='news_history'))
        args = dict(dataset_id='news_history', parameters=dict(q='oil', start_at='2026-10-18', end_at='2026-10-19'))
        response = bound.call('findesk_query', args)
        self.assertEqual(len(http.calls), 1)
        self.assertTrue(response['query_attempted'])
        self.assertFalse(bound.missing)
        self.assertEqual(len(market.receipts(self.root/'work', self.context)), 3)

    def test_findesk_native_news_future_or_ambiguous_dates_fail_before_network(self):
        bound, http, _ = self.bind('findesk')
        bound.call('findesk_describe_dataset', dict(dataset_id='news_history'))
        for params in [dict(end_at='2026-10-22'), dict(end_at='2026-10-20'),
                       dict(start_at='2026-10-22', end_at='2026-10-19'), dict(end_at='unknown')]:
            response = bound.call('findesk_query', dict(dataset_id='news_history', parameters=params))
            self.assertEqual(response['error_code'], 'query_not_before_cutoff')
        self.assertEqual(http.calls, [])
        self.assertTrue(bound.missing)

    def test_local_schema_error_exposes_frozen_parameter_names_without_querying(self):
        bound, http, _ = self.bind('findesk')
        bound.call('findesk_describe_dataset', dict(dataset_id='news_history'))
        response = bound.call('findesk_query', dict(dataset_id='news_history', parameters=dict(
            q='oil', end_at='2026-10-19', end_time='2026-10-19T00:00:00Z')))
        self.assertFalse(response['query_attempted'])
        self.assertEqual(response['rejected_parameters'], ['end_time'])
        self.assertIn('end_at', response['allowed_parameters'])
        self.assertNotIn('end_time', response['allowed_parameters'])
        self.assertEqual(http.calls, [])
        self.assertTrue(bound.missing)

    def test_both_suppliers_release_only_audited_past_bars_and_replay(self):
        for provider in ['tushare', 'findesk']:
            with self.subTest(provider=provider):
                bound, http, args = self.bind(provider)
                response = bound.call(provider + '_query', args)
                self.assertEqual(response['status'], 'ok')
                self.assertFalse(response['point_in_time_certified'])
                self.assertEqual(len(http.calls), 1)
                self.assertFalse(bound.missing)
                self.assertEqual(len(market.receipts(self.root / 'work', self.context)), 2)
                # Keep successive provider fixtures in independent receipt trees.
                import shutil
                shutil.rmtree(self.root / 'work')

    def test_future_response_and_revised_macro_values_fail_closed(self):
        bound, http, args = self.bind(payload=dict(code=0, data=dict(fields=['trade_date', 'close'], items=[['20261022', 999]])))
        response = bound.call('tushare_query', args)
        self.assertNotIn('999', json.dumps(response))
        self.assertFalse(bound.missing)
        raw = dict(status='ok', rows=[dict(date='2026-10-19', value=999)])
        self.assertEqual(market.release_reason(raw, dict(dataset_id='cpi', parameters={}), 'tushare', bound.cutoff),
                         'historical_release_or_vintage_unverified')

    def test_audit_failure_and_permission_denial_do_not_invent_values_or_retry(self):
        bound, http, args = self.bind()
        bound.reviewer = lambda *a: dict(safe=False)
        response = bound.call('tushare_query', args)
        self.assertEqual(response['status'], 'no_results')
        self.assertEqual(response['rows'], [])
        self.assertEqual(len(http.calls), 1)
        http.payload = dict(code=-2001, msg='permission denied secret-fixture')
        bound.services['tushare'].secrets = dict(TUSHARE_TOKEN='secret-fixture')
        response = bound.call('tushare_query', args)
        self.assertEqual(response['status'], 'unavailable')
        self.assertEqual(len(http.calls), 2)
        self.assertNotIn('secret-fixture', '\n'.join(p.read_text() for p in (self.root / 'work').rglob('*.json')))

    def test_changed_manifest_or_receipt_is_rejected_and_closed_book_cannot_get_tools(self):
        bound, http, args = self.bind()
        self.assertIn('tushare_query', allowed_tools(self.context))
        self.assertEqual(allowed_tools(dict(self.context, environment_id='env02')), ())
        bound.call('tushare_query', args)
        file = self.root / 'work/market-data/call-002/receipt.json'
        data = json.loads(file.read_text()); data['response']['rows'][0]['close'] = 999
        write_json(file, data)
        with self.assertRaises(ValueError):
            market.receipts(self.root / 'work', self.context)
        write_json(Path(self.context['market_data_manifest']), {})
        with self.assertRaises(ValueError):
            allowed_tools(self.context)

    def test_chat_and_responses_expose_native_tools_and_execute_real_provider_dispatch(self):
        for model, provider in [('deepseek-v4-pro', 'tushare'), ('gpt-6.1-sol', 'findesk')]:
            with self.subTest(model=model):
                bound, http, args = self.bind(provider)
                work = self.root / 'work'
                news = self.root / 'news.json'; write_json(news, [])
                technical = self.root / 'technical.json'; write_json(technical, [])
                self.context.update(news_snapshot_path=str(news), news_snapshot_sha256=digest([]),
                                    indicator_snapshot_path=str(technical), indicator_snapshot_sha256=digest([]))
                predictor = AIHubPricePredictor(model, api_key='fixture-key')
                final = json.dumps(dict(direction='long', next_day_direction='up', reason='fixture', public_analysis=dict(analysis_document='Evidence is unavailable.')))
                steps = [[('search_news', dict(keywords='crude oil')),
                          ('search_indicators', dict(indicator='candles', start_time='2026-10-01T00:00:00Z', end_time='2026-10-19T20:00:00Z')),
                          (provider + '_describe_dataset', dict(dataset_id=args['dataset_id']))],
                         [(provider + '_query', args)]]
                payloads = []
                def respond(payload, protocol='chat'):
                    payloads.append(copy.deepcopy(payload))
                    tools = steps[len(payloads)-1] if len(payloads) <= len(steps) else []
                    if protocol == 'responses':
                        output = [dict(type='function_call', call_id='call-'+str(i), name=name, arguments=json.dumps(arguments)) for i, (name, arguments) in enumerate(tools)]
                        return dict(id='response-'+str(len(payloads)), output=output or [dict(type='message', content=[dict(type='output_text', text=final)])]), 'fixture'
                    calls = [dict(id='call-'+str(i), type='function', function=dict(name=name, arguments=json.dumps(arguments))) for i, (name, arguments) in enumerate(tools)]
                    return dict(choices=[dict(message=dict(content=None, tool_calls=calls) if calls else dict(content=final))]), 'fixture'
                with patch.object(predictor, '_request', side_effect=respond), patch.object(market, 'BoundMarketData', return_value=bound):
                    result = predictor.predict(dict(question=self.case, trading_environment_id='env-v7'), work, self.context)
                self.assertEqual(json.loads(result)['direction'], 'long')
                self.assertEqual(json.loads(result)['next_day_direction'], 'up')
                self.assertEqual(len(http.calls), 1)
                trace = json.loads((work / 'conversation.json').read_text())
                self.assertEqual(trace['market_data_query_count'], 1)
                names = [t.get('name') or t['function']['name'] for t in payloads[0]['tools']]
                self.assertIn(provider + '_query', names)
                self.assertIn(provider + '_describe_dataset', names)
                import shutil
                shutil.rmtree(work)


if __name__ == '__main__':
    unittest.main()
