"""Formula, inclusive thresholds, alignment, fallback and availability tests."""

from datetime import datetime, timezone
from decimal import Decimal
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from front_end.g8_indicator import LONDON, LONDON_SPOT, fetch, normalize, threshold_score
from front_end.macro_data import MacroData
from front_end.public_proxy import oil_allowed_path


AT = datetime(2026, 11, 25, 8, tzinfo=timezone.utc)


def response(records):
    return dict(content=[dict(type='text', text=json.dumps(dict(status='success', result=records)))])


def fixture(fx=None, shanghai=None, london=None):
    fx = fx if fx is not None else [('2026-11-23', '7', '7'), ('2026-11-24', '7', '7')]
    shanghai = shanghai if shanghai is not None else [('2026-11-23', '100', '99'), ('2026-11-24', '101', '100')]
    london = london if london is not None else [('20261123', '31.1035'), ('20261124', '31.1035')]
    return dict(
        fx=dict(response=response([dict(currency_pair_id='USDCNY.FX', kline_list=[
            dict(trade_date=d, close=v, prev_close=p) for d, v, p in fx])])),
        shanghai=dict(response=response([dict(futures_code='Au99.99.SGE', currency='CNY', market_type='上金所', kline_list=[
            dict(trade_date=d, close=v, prev_close=p) for d, v, p in shanghai])])),
        london=dict(batches=[dict(arguments=dict(start_date='20261001', end_date='20261125'), response=response([
            dict(indicator_name=LONDON, end_date=d, value=v, unit='美元/金衡盎司', publish_date='20261125')
            for d, v in london]))]))


class G8Tests(unittest.TestCase):
    def idc(self, raw, dates):
        raw['london_legacy'] = raw['london']
        raw['london'] = dict(indicator_name=LONDON_SPOT, batches=[dict(
            arguments=dict(start_date='20261001', end_date='20261125'),
            response=response([dict(indicator_name=LONDON_SPOT, end_date=d, value=v,
                                    unit='美元/盎司', publish_date=None) for d, v in dates]))])
        return raw

    def test_idc_spot_extends_premium_without_splicing_legacy_daily_close(self):
        raw = self.idc(fixture(), [('20261124', '62.207')])
        result = normalize(raw, AT)
        self.assertEqual([b['date'] for b in result['series']['premium']], ['2026-11-24'])
        premium = result['series']['premium'][0]
        self.assertEqual(premium['close'], 87)
        self.assertIsNone(premium['previous_date'])
        self.assertIsNone(premium['london_published_date'])
        self.assertEqual(premium['london_source_code'], LONDON_SPOT)
        self.assertEqual(result['components']['london']['source_unit'], '美元/盎司')
        self.assertFalse(result['availability']['time_gate_eligible'])

    def test_idc_failure_falls_back_to_whole_legacy_history_with_a_notice(self):
        raw = self.idc(fixture(), [('20261124', '62.207')])
        raw['london']['error'] = 'source_unavailable'
        result = normalize(raw, AT)
        self.assertEqual(len(result['series']['premium']), 2)
        self.assertEqual(result['series']['premium'][-1]['close'], 94)
        self.assertTrue(result['components']['london']['fallback'])
        self.assertEqual(result['components']['london']['code'], LONDON)
        self.assertTrue(any('回退' in note for note in result['notes']))

    def test_london_lag_reports_pending_dates_even_after_successful_fetch(self):
        result = normalize(fixture(london=[('20261123', '31.1035')]), AT)
        self.assertEqual(result['freshness']['status'], 'awaiting_london')
        self.assertEqual(result['freshness']['pending_dates'], ['2026-11-24'])
        self.assertEqual(result['freshness']['premium_as_of'], '2026-11-23')
        self.assertEqual(result['data_as_of'], '2026-11-24')
        self.assertEqual(normalize(fixture(), AT)['freshness']['status'], 'aligned')

    def test_fetch_keeps_both_london_sources_in_separate_quarterly_batches(self):
        from unittest.mock import Mock
        client = Mock()
        client._rpc.return_value = response([])
        raw = fetch(client, AT)
        self.assertEqual(raw['london']['indicator_name'], LONDON_SPOT)
        self.assertEqual(raw['london_legacy']['indicator_name'], LONDON)
        for key, name in [('london', LONDON_SPOT), ('london_legacy', LONDON)]:
            self.assertEqual(len(raw[key]['batches']), 4)
            self.assertTrue(all(b['arguments']['indicator_name'] == name for b in raw[key]['batches']))

    def test_formula_retains_inputs_units_negative_premium_and_publication_date(self):
        result = normalize(fixture(), AT)
        premium = result['series']['premium'][-1]
        self.assertEqual(premium['close'], 94)
        self.assertEqual(premium['inputs']['converted_london'], 7)
        self.assertEqual(premium['change'], 1)
        self.assertEqual(premium['reference_score'], 1)
        self.assertEqual(premium['london_published_date'], '2026-11-25')
        self.assertFalse(result['availability']['time_gate_eligible'])
        self.assertFalse(result['availability']['historical_publication_times_verified'])
        negative = normalize(fixture(shanghai=[('2026-11-23', '6', '7'), ('2026-11-24', '5', '6')]), AT)
        self.assertEqual(negative['series']['premium'][-1]['close'], -2)
        self.assertEqual(negative['series']['premium'][-1]['reference_score'], -1)
        self.assertNotIn('open', premium)

    def test_fx_thresholds_are_inclusive_and_not_based_on_rounded_percentages(self):
        for close, expected in [('7.0105', 1), ('6.9895', -1), ('7.01049', 0), ('6.98951', 0)]:
            result = normalize(fixture(fx=[('2026-11-23', '7', '7'), ('2026-11-24', close, '7')]), AT)
            self.assertEqual(result['latest_factor']['score'], expected)
        self.assertEqual(threshold_score(Decimal('1'), Decimal('1')), 1)
        self.assertEqual(threshold_score(Decimal('-1'), Decimal('1')), -1)

    def test_primary_zero_is_not_replaced_or_added_to_alternative_score(self):
        result = normalize(fixture(), AT)
        self.assertEqual(result['series']['premium'][-1]['reference_score'], 1)
        self.assertEqual(result['latest_factor']['score'], 0)
        self.assertEqual(result['latest_factor']['basis'], 'fx')
        self.assertEqual(result['latest_factor']['weight'], 1)

    def test_premium_fallback_only_when_same_day_fx_change_is_missing(self):
        raw = fixture(fx=[('2026-11-23', '7', '7'), ('2026-11-24', '7', None)])
        result = normalize(raw, AT)
        self.assertEqual(result['latest_factor']['score'], 1)
        self.assertEqual(result['latest_factor']['basis'], 'premium')
        raw['london'] = dict(error='unavailable')
        missing = normalize(raw, AT)['latest_factor']
        self.assertIsNone(missing['score'])
        self.assertEqual(missing['basis'], 'missing')

    def test_current_day_is_provisional_and_latest_completed_reference_is_preserved(self):
        raw = fixture(fx=[('2026-11-24', '7', '7'), ('2026-11-25', '7.02', '7')])
        result = normalize(raw, AT)
        self.assertEqual(result['latest_factor']['date'], '2026-11-24')
        self.assertIsNone(result['factors'][-1]['score'])
        self.assertEqual(result['factors'][-1]['provisional_score'], 1)

    def test_missing_input_does_not_forward_fill_or_bridge_a_comparison_gap(self):
        dates = ['2026-11-20', '2026-11-23', '2026-11-24']
        raw = fixture(fx=[(d, '7', '7') for d in dates], shanghai=[(d, '100', '100') for d in dates],
            london=[('20261120', '31.1035'), ('20261124', '31.1035')])
        result = normalize(raw, AT)
        self.assertEqual([bar['date'] for bar in result['series']['premium']], ['2026-11-20', '2026-11-24'])
        self.assertIsNone(result['series']['premium'][-1]['change'])
        self.assertIsNone(result['series']['premium'][-1]['previous_date'])

    def test_wrong_currency_identity_future_publication_and_conflicts_fail_closed(self):
        raw = fixture()
        raw['shanghai']['response'] = response([dict(futures_code='Au99.99.SGE', currency='USD', market_type='上金所')])
        self.assertEqual(normalize(raw, AT)['series']['premium'], [])
        raw = fixture()
        raw['fx']['response'] = response([dict(currency_pair_id='CNH.FX', kline_list=[])])
        with self.assertRaises(ValueError):
            normalize(raw, AT)
        raw = fixture()
        records = json.loads(raw['london']['batches'][0]['response']['content'][0]['text'])['result']
        records[-1]['publish_date'] = '20261126'
        records.append(dict(records[0], value='32'))
        raw['london']['batches'][0]['response'] = response(records)
        self.assertEqual(normalize(raw, AT)['series']['premium'], [])

    def test_capped_london_response_cannot_publish_a_partial_premium(self):
        raw = fixture()
        record = dict(indicator_name=LONDON, end_date='20261124', value='31.1035', unit='美元/金衡盎司')
        raw['london']['batches'][0]['response'] = response([record] * 100)
        result = normalize(raw, AT)
        self.assertEqual(result['components']['london']['status'], 'unavailable')
        self.assertEqual(result['series']['premium'], [])
        self.assertEqual(result['latest_factor']['score'], 0)

    def test_g8_uses_existing_cache_and_explicit_stale_fallback(self):
        with tempfile.TemporaryDirectory() as directory:
            provider = MacroData(directory)
            with patch('front_end.macro_data.now', return_value=AT), patch.object(provider, '_fetch', return_value=fixture()) as fetch:
                first = provider.get('g8')
                self.assertTrue(provider.get('g8')['cache']['hit'])
                self.assertEqual(fetch.call_count, 1)
            with patch.object(provider, '_fetch', side_effect=RuntimeError('failed')):
                stale = provider.get('g8', refresh=True)
            self.assertTrue(stale['cache']['stale'])
            self.assertEqual(stale['series'], first['series'])
            entry = json.loads((Path(directory) / 'g8.json').read_text())
            self.assertIn('raw_sha256', entry)
        self.assertTrue(oil_allowed_path('/api/indicators/g8'))
        self.assertFalse(oil_allowed_path('/api/indicators/g8/private'))


if __name__ == '__main__':
    unittest.main()
