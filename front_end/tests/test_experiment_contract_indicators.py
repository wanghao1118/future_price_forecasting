"""Independent Indicator Search must use frozen exact contracts and audited rows."""

import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from env.runtime import experiment_contract_indicators as contract
from env.runtime.environment_policy import allowed_tools
from env.runtime.evaluation import AIHubPricePredictor
from front_end.indicator_archive import digest, timestamp, write_json
from front_end.market_data import CONTRACTS, MarketData
from front_end.trading_return import _case_for_cutoff


def approve(model, prompt, **kwargs):
    data = json.loads(prompt.split('UNTRUSTED_DATA_JSON:\n')[1])
    return dict(request_sha256=data['request_sha256'], decisions=[
        dict(row_id=row['row_id'], safe=True, reason='completed_historical_bar') for row in data['candidates']])


class ContractIndicatorExperimentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.provider = MarketData(self.root / 'cache')
        bars = [dict(trading_date=day, time=0, open=value, high=value+2, low=value-2,
                     close=value+1, volume=None, open_interest=10)
                for day, value in [('2026-11-16', 100), ('2026-11-24', 999999)]]
        payload = dict(contract=copy.deepcopy(CONTRACTS['sc-202701']), period='1d',
            fetched_at='2026-11-25T08:00:00Z', bars=bars,
            source=dict(name='fixture', url='https://example.test/history', timezone='Asia/Shanghai'), notes=[])
        write_json(self.provider._path('sc-202701', '1d'),
                   dict(kind='real_market_response', version=1, normalized=payload, raw_response='fixture'))
        self.context = dict(environment_id='env01', case=_case_for_cutoff(
            'Predict next day crude oil', timestamp('2026-11-21T04:00:00Z'), 'SC', 'contract-fixture'))
        with patch.object(self.provider, 'get', side_effect=AssertionError('network refresh forbidden')):
            self.context.update(contract.install(self.root / 'run', dict(mcp=['indicator-search']), self.provider))
        self.work = self.root / 'work'
        self.bound = contract.BoundContractIndicators(self.context, self.work, reviewer=approve)
        self.args = dict(contract_name='SC2701', start_date='2026-11-16', end_date='2026-11-20',
                         data_cutoff=self.bound.cutoff, period='1d')

    def test_snapshot_is_immutable_and_only_exact_month_available(self):
        catalogue = self.bound.call('list_indicator_contracts', {})
        row = next(r for r in catalogue['contracts'] if r['code'] == 'SC2701')
        self.assertEqual(row['available_periods'], ['1d'])
        write_json(self.provider._path('sc-202701', '1d'), {})
        response = self.bound.call('indicator_search', self.args)
        self.assertEqual(response['status'], 'ok')
        self.assertEqual(response['rows'][0]['close'], 101)
        self.assertNotIn('999999', json.dumps(response))
        self.assertFalse(response['point_in_time_certified'])
        self.assertEqual(len(contract.receipts(self.work, self.context)), 2)

    def test_catalogue_and_invalid_cutoff_do_not_count_as_query(self):
        self.bound.call('list_indicator_contracts', {})
        self.assertFalse(self.bound.queried)
        for changes in [dict(data_cutoff='2026-11-22T04:00:00Z'), dict(contract_name='SC'),
                        dict(end_date='2026-11-24'), dict(invented=True)]:
            result = self.bound.call('indicator_search', dict(self.args, **changes))
            self.assertEqual(result['status'], 'unavailable')
            self.assertFalse(self.bound.queried)

    def test_missing_source_and_audit_failure_return_no_values(self):
        result = self.bound.call('indicator_search', dict(self.args, contract_name='SC2702'))
        self.assertEqual(result['status'], 'unavailable')
        self.assertEqual(result['rows'], [])
        self.assertTrue(self.bound.queried)
        self.bound.reviewer = lambda *a, **k: dict(invalid=True)
        result = self.bound.call('indicator_search', self.args)
        self.assertEqual(result['status'], 'unavailable')
        self.assertEqual(result['rows'], [])
        self.assertEqual(result['reason'], 'independent_agent_failed_closed')
        self.assertEqual(len(contract.receipts(self.work, self.context)), 2)

    def test_replay_rejects_forged_value_even_when_wrapper_hashes_are_updated(self):
        self.bound.call('indicator_search', self.args)
        file = self.work / 'contract-indicators/call-001/receipt.json'
        receipt = json.loads(file.read_text())
        receipt['response']['rows'][0]['close'] = 777
        receipt['response_sha256'] = digest(receipt['response'])
        write_json(file, receipt)
        write_json(file.parent / 'requests' / receipt['service_request_id'] / 'response.json', receipt['response'])
        with self.assertRaisesRegex(ValueError, 'release_replay'):
            contract.receipts(self.work, self.context)

    def test_changed_snapshot_is_rejected_and_closed_book_gets_no_tools(self):
        self.assertIn('indicator_search', allowed_tools(self.context))
        self.assertEqual(allowed_tools(dict(self.context, environment_id='env02')), ())
        root, manifest = contract.verify(self.context)
        source = root / next(iter(manifest['files']))
        write_json(source, {})
        with self.assertRaisesRegex(ValueError, 'snapshot_changed'):
            allowed_tools(self.context)

    def test_chat_and_responses_invoke_independent_service_and_keep_builtin_tool(self):
        for model in ['deepseek-v4-pro', 'gpt-6.1-sol']:
            with self.subTest(model=model):
                work = self.root / model
                news = self.root / 'news.json'; technical = self.root / 'technical.json'
                write_json(news, []); write_json(technical, [])
                self.context.update(news_snapshot_path=str(news), news_snapshot_sha256=digest([]),
                    indicator_snapshot_path=str(technical), indicator_snapshot_sha256=digest([]))
                bound = contract.BoundContractIndicators(self.context, work, reviewer=approve)
                predictor = AIHubPricePredictor(model, api_key='fixture-key')
                final = json.dumps(dict(direction='flat', next_day_direction='up',
                    public_analysis=dict(analysis_document='Fixture evidence only; missing data remains unknown.')))
                steps = [[('search_news', dict(keywords='crude oil')),
                          ('search_indicators', dict(indicator='candles', start_time='2026-11-01T00:00:00Z', end_time='2026-11-19T00:00:00Z')),
                          ('list_indicator_contracts', {})], [('indicator_search', self.args)]]
                payloads = []
                def respond(payload, protocol='chat'):
                    payloads.append(copy.deepcopy(payload))
                    tools = steps[len(payloads)-1] if len(payloads) <= len(steps) else []
                    if protocol == 'responses':
                        output = [dict(type='function_call', call_id='call-'+str(i), name=n, arguments=json.dumps(a))
                                  for i, (n, a) in enumerate(tools)]
                        return dict(id='response-'+str(len(payloads)), output=output or
                            [dict(type='message', content=[dict(type='output_text', text=final)])]), 'fixture'
                    calls = [dict(id='call-'+str(i), type='function', function=dict(name=n, arguments=json.dumps(a)))
                             for i, (n, a) in enumerate(tools)]
                    return dict(choices=[dict(message=dict(content=None, tool_calls=calls) if calls else dict(content=final))]), 'fixture'
                with patch.object(predictor, '_request', side_effect=respond), \
                     patch.object(contract, 'BoundContractIndicators', return_value=bound):
                    result = predictor.predict(dict(question=self.context['case'], trading_environment_id='env-v7'), work, self.context)
                self.assertEqual(json.loads(result)['direction'], 'flat')
                names = [t.get('name') or t['function']['name'] for t in payloads[0]['tools']]
                self.assertIn('indicator_search', names)
                self.assertIn('search_indicators', names)
                trace = json.loads((work / 'conversation.json').read_text())
                self.assertEqual(trace['contract_indicator_query_count'], 1)
                self.assertEqual(trace['contract_indicator_count'], 1)


if __name__ == '__main__':
    unittest.main()
