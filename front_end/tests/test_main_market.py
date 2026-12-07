"""Continuous-only navigation, shared GC identity and truthful aggregation."""

import copy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from front_end.continuous_market import SPECS
from front_end.main_market import MainMarketData
from front_end.market_data import MarketDataError
from front_end.market_indicators import MarketIndicators


def capture(family='SC'):
    return dict(contract=dict(SPECS[family], series_type='dominant_continuous'), period='1d',
        source=dict(name='captured upstream'), data_as_of='2026-11-24', fetched_at='2026-11-25T00:00:00+00:00',
        cache=dict(hit=True, stale=False), notes=[], raw_response='preserved in provider cache', bars=[
            dict(time=1795478400000, trading_date='2026-11-24', open=100, high=110, low=95, close=105, volume=20)])


class MainMarketTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.market = MainMarketData(Path(self.tmp.name) / 'market')

    def tearDown(self):
        self.tmp.cleanup()

    def test_three_markets_keep_instruments_under_their_own_exchange(self):
        result = self.market.catalog()
        self.assertEqual([x['id'] for x in result['families']], ['CME', 'ICE', 'SHANGHAI'])
        self.assertEqual(len(result['contracts']), 5)
        expected = {'CME': ['WTI', 'GC'], 'ICE': ['Brent'], 'SHANGHAI': ['SC', 'AU']}
        for market in result['families']:
            self.assertEqual([c['familyId'] for c in market['contracts']], expected[market['id']])
            self.assertTrue(all('主连' not in c['name'] for c in market['contracts']))
            self.assertTrue(all(c['id'].endswith('-main') for c in market['contracts']))
        gold = result['families'][0]['contracts'][1]
        self.assertEqual((gold['id'], gold['exchange'], gold['product']), ('gc-main', 'COMEX', 'gold'))
        self.assertEqual(result['families'][1]['contracts'][0]['exchange'], 'ICE')
        self.assertEqual([c['familyId'] for c in result['families'][2]['contracts']], ['SC', 'AU'])

    def test_month_and_hour_requests_are_rejected_before_upstream_access(self):
        with patch.object(self.market.continuous_market, 'get') as upstream:
            for identifier, period, status in [('sc-202612', '1d', 404), ('sc-main', '1h', 400)]:
                with self.assertRaises(MarketDataError) as error:
                    self.market.get(identifier, period)
                self.assertEqual(error.exception.status, status)
            upstream.assert_not_called()

    def test_weekly_prices_use_real_daily_bars_and_leave_capture_untouched(self):
        original = capture()
        before = copy.deepcopy(original)
        with patch.object(self.market.continuous_market, 'get', return_value=original) as upstream:
            result = self.market.get('sc-main', '1w')
        upstream.assert_called_once_with('SC', refresh=False)
        self.assertEqual(result['period'], '1w')
        self.assertEqual(result['bars'][0]['close'], 105)
        self.assertEqual(result['bars'][0]['volume'], 20)
        self.assertEqual(result['contract']['familyId'], 'SC')
        self.assertNotIn('raw_response', result)
        self.assertEqual(original, before)

    def test_month_position_reports_are_never_assigned_to_a_continuous_series(self):
        supplemental = Mock()
        with patch.object(self.market.continuous_market, 'get', return_value=capture()):
            result = MarketIndicators(self.market, supplemental).get('sc-main', history=True)
        supplemental.get.assert_not_called()
        supplemental.get_history.assert_not_called()
        rows = {r['id']: r for r in result['rows']}
        self.assertEqual(rows['member_net']['status'], 'unavailable')
        self.assertIn('未复权主连', result['notes'][0])

    def test_refresh_is_five_unique_daily_series_and_stale_is_a_failure(self):
        def get(identifier, period='1d', refresh=False):
            data = capture()
            if identifier == 'gc-main':
                data['cache'] = dict(stale=True, error='upstream unavailable')
            return data
        with patch.object(self.market, 'get', side_effect=get) as candles:
            result = self.market.refresh_all()
        self.assertEqual(candles.call_count, 5)
        self.assertEqual(result['updated'], 4)
        self.assertEqual(result['failed'], 1)
        self.assertEqual(result['status'], 'partial')
        self.assertEqual(result['failures'][0]['contract_id'], 'gc-main')


if __name__ == '__main__':
    unittest.main()
