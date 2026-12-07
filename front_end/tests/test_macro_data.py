"""Dollar-index identity, missing observations and provenance/cache failures."""

import copy
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from front_end.macro_data import MacroData, RATE_NAMES, history_windows, normalize, normalize_yield
from front_end.market_data import MarketDataError
from front_end.public_proxy import oil_allowed_path
from datetime import date


AT = datetime(2026,11,25,8,tzinfo=timezone.utc)


def response(rows=None, code='DINIW.FX'):
    rows = rows if rows is not None else [
        dict(trade_date='2026-11-23', open='104', high='105', low='103', close='104.5', prev_close='104'),
        dict(trade_date='2026-11-24', open='104.5', high='105', low='103', close='104', prev_close='104.5')]
    body = dict(status='success',result=[dict(currency_pair_id=code,latest_price='104',prev_close='104.6',
        quote_time='2026-11-25 15:00:00',kline_list=rows)])
    return dict(content=[dict(type='text',text=json.dumps(body))])


def rate_response(identifier='us10y_real', rows=None):
    name=RATE_NAMES[identifier]
    rows=rows if rows is not None else [
        dict(indicator_name=name,end_date='20261120',publish_date=None,value='2.77',unit='%',info_source='Federal Reserve'),
        dict(indicator_name=name,end_date='20261123',publish_date=None,value='2.79',unit='%',info_source='Federal Reserve')]
    raw=dict(content=[dict(type='text',text=json.dumps(dict(status='success',result=rows)))])
    return dict(indicator_name=name,batches=[dict(response=raw)])


class MacroDataTests(unittest.TestCase):
    def test_exact_dxy_identity_and_series_denominator(self):
        result = normalize(response(),AT)
        self.assertEqual(result['indicator']['name'],'美元指数')
        self.assertEqual(result['bars'][-1]['change'],-.5)
        self.assertAlmostEqual(result['bars'][-1]['change_pct'],(104 / 104.5 - 1) * 100)
        self.assertIsNone(result['latest_quote']['source_timezone'])
        self.assertFalse(result['availability']['historical_publication_times_verified'])
        with self.assertRaises(ValueError):normalize(response(code='USDCNY.FX'),AT)

    def test_invalid_ohlc_future_rows_and_conflicting_dates_are_not_filled(self):
        valid = dict(trade_date='2026-11-24',open='104',high='105',low='103',close='104',prev_close='103')
        rows = [valid,dict(valid,trade_date='2026-11-25',close='106'),
                dict(valid,trade_date='2026-11-26'),dict(valid,trade_date='2026-11-23'),
                dict(valid,trade_date='2026-11-23',close='104.5'),dict(valid,trade_date='2026-11-22',open='0')]
        result = normalize(response(rows),AT)
        self.assertEqual([r['date'] for r in result['bars']],['2026-11-24'])
        self.assertIn('冲突',result['notes'][-1])

    def test_unknown_previous_close_remains_missing(self):
        row=dict(trade_date='2026-11-25',open='104',high='105',low='103',close='104',prev_close=None)
        result=normalize(response([row]),AT)
        self.assertIsNone(result['bars'][0]['change_pct'])
        self.assertTrue(result['bars'][0]['is_current_date'])

    def test_valid_cache_is_reused_and_failed_refresh_is_explicitly_stale(self):
        with tempfile.TemporaryDirectory() as directory:
            provider=MacroData(directory)
            with patch('front_end.macro_data.now',return_value=AT),patch.object(provider,'_fetch',return_value=response()) as fetch:
                original=provider.get('dxy')
                cached=provider.get('dxy')
            self.assertEqual(fetch.call_count,1)
            self.assertTrue(cached['cache']['hit'])
            with patch('front_end.macro_data.now',return_value=AT),patch.object(provider,'_fetch',side_effect=RuntimeError('unavailable')):
                stale=provider.get('dxy',refresh=True)
            self.assertTrue(stale['cache']['stale'])
            self.assertEqual(stale['bars'],original['bars'])
            with patch('front_end.macro_data.now',return_value=AT):
                self.assertTrue(provider.get('dxy')['cache']['stale'])

    def test_corrupt_cache_and_empty_upstream_fail_without_synthetic_data(self):
        with tempfile.TemporaryDirectory() as directory:
            provider=MacroData(directory)
            with patch('front_end.macro_data.now',return_value=AT),patch.object(provider,'_fetch',return_value=response()):provider.get('dxy')
            path=Path(directory)/'dxy.json';stored=json.loads(path.read_text());stored['normalized']['bars'][0]['close']=999
            path.write_text(json.dumps(stored))
            with patch('front_end.macro_data.now',return_value=AT),patch.object(provider,'_fetch',return_value=response([])):
                with self.assertRaises(MarketDataError) as error:provider.get('dxy')
            self.assertEqual(error.exception.status,502)

    def test_unknown_indicator_and_proxy_paths_remain_bounded(self):
        with tempfile.TemporaryDirectory() as directory:
            provider=MacroData(directory)
            with patch.object(provider,'_fetch') as fetch:
                with self.assertRaises(MarketDataError) as error:provider.get('../../private')
                self.assertEqual(error.exception.status,404);fetch.assert_not_called()
        for path in ['/api/indicators','/api/indicators/dxy','/macro-indicators.js']:
            self.assertTrue(oil_allowed_path(path))
        self.assertFalse(oil_allowed_path('/api/indicators/../../private'))

    def test_tips_change_is_basis_points_without_synthetic_ohlc(self):
        result=normalize_yield(rate_response(),AT,'us10y_real')
        self.assertAlmostEqual(result['bars'][-1]['change_bp'],2)
        self.assertIsNone(result['bars'][-1]['change_pct'])
        self.assertNotIn('open',result['bars'][-1])
        self.assertNotIn('high',result['bars'][-1])
        self.assertEqual(result['data_as_of'],'2026-11-23')
        self.assertFalse(result['availability']['historical_publication_times_verified'])

    def test_rates_allow_zero_negative_yields_and_do_not_cross_tenors(self):
        name=RATE_NAMES['us10y_real']
        rows=[dict(indicator_name=name,end_date='20261120',value='-0.01',unit='%'),
              dict(indicator_name=name,end_date='20261123',value='0',unit='%'),
              dict(indicator_name=name,end_date='20261124',value='0.01',unit='%')]
        result=normalize_yield(rate_response(rows=rows),AT,'us10y_real')
        self.assertEqual([r['close'] for r in result['bars']],[-.01,0,.01])
        self.assertAlmostEqual(result['bars'][-1]['change_bp'],1)
        wrong=rate_response();wrong['indicator_name']=RATE_NAMES['us10y']
        with self.assertRaises(ValueError):normalize_yield(wrong,AT,'us10y_real')
        rows[0]['indicator_name']='国债收益率:5年:美国:日'
        with self.assertRaises(ValueError):normalize_yield(rate_response(rows=rows),AT,'us10y_real')

    def test_rate_quarter_windows_and_provider_row_cap(self):
        windows=list(history_windows(date(2026,11,25)))
        self.assertEqual(windows,[('20260101','20260331'),('20260401','20260630'),('20260701','20260930'),('20261001','20261125')])
        rows=[dict(indicator_name=RATE_NAMES['us10y'],end_date='20261120',value='4.92',unit='%')]*100
        with self.assertRaises(ValueError):normalize_yield(rate_response('us10y',rows),AT,'us10y')

    def test_indicator_caches_and_failure_state_are_independent(self):
        def fetch(identifier):
            return response() if identifier=='dxy' else rate_response(identifier)
        with tempfile.TemporaryDirectory() as directory:
            provider=MacroData(directory)
            with patch('front_end.macro_data.now',return_value=AT),patch.object(provider,'_fetch',side_effect=fetch):
                provider.get('dxy');provider.get('us10y_real');provider.get('us10y')
            self.assertEqual(set(p.name for p in Path(directory).glob('*.json')),{'dxy.json','us10y_real.json','us10y.json'})
            with patch('front_end.macro_data.now',return_value=AT),patch.object(provider,'_fetch',side_effect=RuntimeError('failed')):
                self.assertTrue(provider.get('us10y_real',refresh=True)['cache']['stale'])
                self.assertFalse(provider.get('us10y')['cache']['stale'])
                self.assertFalse(provider.get('dxy')['cache']['stale'])
        self.assertTrue(oil_allowed_path('/api/indicators/us10y_real'))
        self.assertTrue(oil_allowed_path('/api/indicators/us10y'))


if __name__ == '__main__':unittest.main()
