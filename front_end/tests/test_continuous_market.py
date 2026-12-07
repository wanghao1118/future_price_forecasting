"""Vendor continuous OHLC parsing, completed sessions and honest cache fallback."""

from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from front_end.continuous_market import (ContinuousMarketData, mark_complete, parse_ft,
                                      parse_eastmoney_gc, normalize_gc_trade_dates)
from front_end.market_data import MarketDataError


def ft_response(high="105.20"):
    return json.dumps({"data": {}, "html": '<tr><td><span class="mod-ui-hide-small-below">Wednesday, October 28, 2026</span><span>Oct 28</span></td>'
                       '<td>101.00</td><td>'+high+'</td><td>99.10</td><td>103.50</td>'
                       '<td><span class="mod-ui-hide-small-below">123,456</span><span>123.46k</span></td></tr>'})


class ContinuousMarketTests(unittest.TestCase):
    def test_comex_daily_field_order_identity_and_invalid_prices(self):
        payload = dict(rc=0, data=dict(code='GC00Y', market=101, name='COMEX黄金', klines=[
            '2026-09-07,100,103,105,99,10', '2026-09-08,103,107,110,101,20',
            '2026-09-09,107,120,110,101,30']))
        rows, notes = parse_eastmoney_gc(json.dumps(payload))
        self.assertEqual((rows[0]['open'], rows[0]['high'], rows[0]['low'], rows[0]['close']), (100,105,99,103))
        self.assertEqual(len(rows), 2)
        self.assertTrue(notes)
        payload['data']['code'] = 'XAUUSD'
        with self.assertRaisesRegex(MarketDataError, 'GC00Y'):
            parse_eastmoney_gc(json.dumps(payload))

    def test_comex_holiday_slices_are_aggregated_without_inventing_prices(self):
        payload = dict(rc=0, data=dict(code='GC00Y', market=101, name='COMEX黄金', klines=[
            '2026-09-07,100,103,105,99,10', '2026-09-08,103,107,110,101,20']))
        rows, _ = parse_eastmoney_gc(json.dumps(payload))
        combined, notes = normalize_gc_trade_dates(rows)
        self.assertEqual(len(combined), 1)
        row = combined[0]
        self.assertEqual((row['trading_date'],row['open'],row['high'],row['low'],row['close'],row['volume']),
                         ('2026-09-08',100,110,99,107,30))
        self.assertEqual(row['trading_date_normalization']['source_bars'], rows)
        self.assertTrue(notes)
        for incomplete in ([rows[0]], [rows[1]]):
            self.assertEqual(normalize_gc_trade_dates(incomplete)[0], [])

    def test_gc_uses_comex_continuous_source_and_rejects_old_ft_cache(self):
        raw = json.dumps(dict(rc=0, data=dict(code='GC00Y', market=101, name='COMEX黄金',
                                            klines=['2026-09-09,100,103,105,99,10'])))
        with tempfile.TemporaryDirectory() as directory:
            provider = ContinuousMarketData(directory)
            self.assertIn('secid=101.GC00Y', provider._source('GC')['endpoint'])
            self.assertIn('fqt=0', provider._source('GC')['endpoint'])
            with patch.object(provider, '_request', return_value=raw):
                actual = provider.get('GC')
            self.assertIsNotNone(provider._read('GC'))
            self.assertEqual(actual['contract']['exchange'], 'COMEX')
            self.assertEqual(actual['contract']['code'], 'GC00Y')
            actual['source']['provider'] = 'ft_continuous_futures'
            provider._write('GC',raw,actual)
            self.assertIsNone(provider._read('GC'))

    def test_ft_exact_ohlc_and_unshortened_volume(self):
        rows, notes = parse_ft(ft_response())
        self.assertEqual(rows[0]["trading_date"], "2026-10-28")
        self.assertEqual(rows[0]["volume"], 123456)
        self.assertEqual(rows[0]["close"], 103.5)
        self.assertEqual(notes, [])
        with self.assertRaises(MarketDataError):
            parse_ft(ft_response(high="100.0"))

    def test_running_session_not_promoted_to_completed_merely_because_bar_exists(self):
        bars = [{"trading_date":"2026-10-29"}]
        for family, before, after in [
            ("SC", "2026-10-29T07:29:59+00:00", "2026-10-29T07:30:00+00:00"),
            ("AU", "2026-10-29T07:29:59+00:00", "2026-10-29T07:30:00+00:00"),
            ("WTI", "2026-10-29T21:29:59+00:00", "2026-10-29T21:30:00+00:00"),
            ("Brent", "2026-10-29T23:29:59+00:00", "2026-10-29T23:30:00+00:00"),
        ]:
            self.assertFalse(mark_complete(bars, family, datetime.fromisoformat(before))[0][0]["is_complete"])
            self.assertTrue(mark_complete(bars, family, datetime.fromisoformat(after))[0][0]["is_complete"])

    def test_foreign_symbols_are_actual_vendor_futures_series_not_sina_cfd(self):
        with tempfile.TemporaryDirectory() as directory:
            provider = ContinuousMarketData(directory)
            for family in ("WTI", "Brent"):
                source = provider._source(family)
                self.assertEqual(source["provider"], "ft_continuous_futures")
                self.assertIn("markets.ft.com", source["endpoint"])
                self.assertNotIn("GlobalFuturesService", source["endpoint"])
            self.assertIn("symbol=SC0", provider._source("SC")["endpoint"])
            self.assertIn("symbol=AU0", provider._source("AU")["endpoint"])

    def test_failed_refresh_returns_only_marked_real_cache_and_detects_tampering(self):
        with tempfile.TemporaryDirectory() as directory:
            provider = ContinuousMarketData(directory)
            with patch.object(provider, "_request", return_value=ft_response()), patch("front_end.continuous_market.utc_now", return_value=datetime(2026,10,29,12,tzinfo=timezone.utc)):
                original = provider.get("WTI")
            with patch.object(provider, "_request", side_effect=MarketDataError("upstream unavailable")):
                stale = provider.get("WTI", refresh=True)
            self.assertTrue(stale["cache"]["stale"])
            self.assertEqual(stale["bars"], original["bars"])
            path = Path(directory) / "wti-main-1d.json"
            record = json.loads(path.read_text())
            record["normalized"]["bars"][0]["close"] = 999
            path.write_text(json.dumps(record))
            self.assertIsNone(provider._read("WTI"))


if __name__ == "__main__":
    unittest.main()
