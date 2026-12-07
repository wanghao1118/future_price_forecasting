"""Offline checks for units, contract identity, provenance and failure recovery."""
import json
from pathlib import Path
import tempfile
import unittest
from datetime import date, datetime, timedelta
from urllib.parse import urlparse, parse_qs
from unittest.mock import patch

from front_end.news_supplyment import collect as c


class CollectionTests(unittest.TestCase):
    def test_eia_units_rounding_and_legacy_encoding(self):
        metadata = {'metadata': {'release_date': '2026-12-02', 'release_time': '10:30 am',
                    'time_period': {'end_date': '2026-11-27'}},
                    'data': {'U.S.': {'units': 'thousand barrels',
                             'time_series': [{'date': '2026-11-27', 'value': 422194}]}}}
        payloads = [json.dumps(metadata).encode(),
                    b'STUB_1,STUB_2,11/27/26,11/20/26,Difference\nRefinery,Crude Oil Inputs,17405,17346,58\nNote,\x96 independent rounding\n',
                    b'STUB_1,11/27/26,11/20/26,Difference\nCommercial (Excluding SPR),422.194,418.906,3.287\nCushing,25.023,25.613,-0.590\n']
        def fetch(url, *args):
            return {'url': url, 'body': payloads.pop(0)}
        with patch.object(c, 'http', side_effect=fetch):
            results = c.collect_eia({'family': 'WTI', 'source_label': 'EIA'})
        stocks, cushing, inputs = [item['data'] for item in results]
        self.assertEqual(stocks['records'][0]['value'], '422194.000')
        self.assertEqual(stocks['source_reported_change'], '3287.000')
        self.assertEqual(stocks['difference_of_rounded_levels'], '3288.000')
        self.assertEqual(cushing['records'][0]['value'], '25023.000')
        self.assertEqual(inputs['records'][0]['value'], '17405')
        self.assertEqual(inputs['source_reported_change'], '58')
        self.assertEqual(inputs['difference_of_rounded_levels'], '59')

    def test_eia_rejects_mixed_release_tables(self):
        sources = [{'body': json.dumps({'metadata': {'time_period': {'end_date': '2026-11-27'}}}).encode()},
                   {'body': b'A,B,11/27/26,11/20/26\n'}, {'body': b'A,11/20/26,11/13/26\n'}]
        with patch.object(c, 'http', side_effect=sources), self.assertRaisesRegex(ValueError, 'different_releases'):
            c.collect_eia({'family': 'WTI', 'source_label': 'EIA'})

    def row(self, code='one', value=10, **changes):
        result = dict(variety_code='SC.INE', wr_stat_type_name='按仓库统计', warehouse_code=code,
                      trading_day='20261202', wr_unit_name='桶', wrq=value)
        return dict(result, **changes)

    def test_warehouse_does_not_double_count_region_totals(self):
        rows = [self.row(), self.row('two', 20), self.row('region', 30, wr_stat_type_name='按地区统计')]
        self.assertEqual(c.warehouse_total(rows, '20261202')['total_registered_warrants'], '30')

    def test_warehouse_rejects_duplicate_and_wrong_units(self):
        for rows in [[self.row(), self.row()], [self.row(wr_unit_name='吨')]]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                c.warehouse_total(rows, '20261202')

    def test_rpc_rejects_possible_silent_row_truncation(self):
        class Client:
            def _rpc(self, *args):
                return {'content': [{'type': 'text', 'text': json.dumps({'status': 'success', 'result': [{}]*100})}]}
        with self.assertRaisesRegex(ValueError, 'truncation'):
            c.rpc(Client(), 'warehouse', {})

    def test_sc_uses_exact_month_settlement_not_close_or_continuous(self):
        raw = {'report_date': '20261203', 'o_curinstrument': [
            {'PRODUCTID': 'sc_f', 'DELIVERYMONTH': '2701', 'SETTLEMENTPRICE': '622.9', 'CLOSEPRICE': '630'},
            {'PRODUCTID': 'sc_f', 'DELIVERYMONTH': '9999', 'SETTLEMENTPRICE': '999'}]}
        def fetch(url, *args):
            value = dict(raw, report_date=url.split('kx')[1].split('.')[0])
            return {'url': url, 'body': json.dumps(value).encode()}
        with patch.object(c, 'http', side_effect=fetch):
            entries = c.collect_sc_settlements({'family': 'SC', 'source_label': 'INE', 'folder': 'settlements'})
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]['data']['contract'], 'SC2701.INE')
        self.assertEqual(len(entries[0]['data']['records']), 6)
        self.assertTrue(all(row['settlement'] == '622.9' for row in entries[0]['data']['records']))

    def test_capture_deduplication_revision_and_conservative_availability(self):
        with tempfile.TemporaryDirectory() as directory:
            root, state = Path(directory), {}
            entry = c.artifact({'family': 'WTI', 'source_label': 'EIA'}, 'stock', '库存', '2026-11-27',
                               {'value': 10}, [{'url': 'https://example.org', 'body': b'original'}])
            with patch.object(c, 'now', return_value='2026-12-03T08:00:00+00:00'):
                first, fresh = c.store_capture(root, entry, state)
            self.assertTrue(fresh)
            with patch.object(c, 'now', return_value='2026-12-03T09:00:00+00:00'):
                repeat, fresh = c.store_capture(root, entry, state)
                entry['data']['value'] = 11
                revision, revised = c.store_capture(root, entry, state)
            self.assertEqual(repeat, first)
            self.assertFalse(fresh)
            self.assertTrue(revised)
            self.assertNotEqual(revision, first)
            original = json.loads((root/first).read_text())
            self.assertEqual(original['available_at'], '2026-12-03T08:00:00+00:00')
            self.assertEqual(original['data']['value'], 10)
            self.assertFalse(original['historical_first_release_verified'])

    def test_schedule_skips_recent_job_and_preserves_last_good_on_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root/'sources.json').write_text(json.dumps({'jobs': [dict(id='test', family='WTI', kind='fake', interval_seconds=3600)]}))
            entry = c.artifact({'family': 'WTI', 'source_label': 'EIA'}, 'stock', '库存', '2026-11-27',
                               {'value': 10}, [{'url': 'https://example.org', 'body': b'original'}])
            with patch.dict(c.HANDLERS, {'fake': lambda _: [entry]}):
                success = c.run_once(root)
            with patch.dict(c.HANDLERS, {'fake': lambda _: self.fail('job is not due')}):
                self.assertEqual(c.run_once(root)['last_run_jobs'], 0)
            def failed(_):
                raise ValueError('unit_changed')
            with patch.dict(c.HANDLERS, {'fake': failed}):
                failure = c.run_once(root, force=True)
            record = failure['jobs']['test']
            self.assertEqual(record['status'], 'retry_pending')
            self.assertEqual(record['files'], success['jobs']['test']['files'])
            self.assertTrue(record['previous_success_preserved'])
            with patch.dict(c.HANDLERS, {'fake': lambda _: [entry]}):
                recovered = c.run_once(root, force=True)['jobs']['test']
            self.assertEqual(recovered['status'], 'ok')
            self.assertIsNone(recovered['validation_error'])
            self.assertIsNone(recovered['http_status'])

    def test_missing_numeric_is_never_zero(self):
        for value in [None, True, '', 'NaN', 'Infinity']:
            with self.subTest(value=value), self.assertRaises(ValueError):
                c.number(value)

    def test_cme_settlement_field_and_month_identity(self):
        payload = {'tradeDate': '12/02/2026', 'dsHeader': 'Crude Oil Future', 'reportType': 'Final',
                   'settlements': [{'month': 'JAN 27', 'settle': '86.99', 'last': '87.44'}, {'month': 'Total'}]}
        rows = c.parse_cme_settlements(payload, date(2026, 12, 2))
        self.assertEqual(rows['CLF27.NYMEX']['settlement'], '86.99')
        self.assertEqual(rows['CLF27.NYMEX']['delivery_month'], '2027-01')

    def test_cme_rejects_stale_dates_preliminary_and_truncation(self):
        good = {'tradeDate': '12/02/2026', 'dsHeader': 'Crude Oil Future', 'reportType': 'Final',
                'settlements': [{'month': 'JAN 27', 'settle': '86.99'}, {'month': 'Total'}]}
        for changes in [dict(tradeDate='12/01/2026'), dict(reportType='Preliminary'),
                        dict(settlements=good['settlements'][:1]), dict(dsHeader='Brent')]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                c.parse_cme_settlements(dict(good, **changes), date(2026, 12, 2))

    def test_cme_empty_report_does_not_become_zero(self):
        data = dict(tradeDate='11/24/2026', dsHeader='Crude Oil Future', reportType='Final', settlements=[], empty=True)
        self.assertEqual(c.parse_cme_settlements(data, date(2026, 11, 24)), {})

    def test_cme_preserves_older_same_month_records_when_public_window_advances(self):
        latest = datetime.now(c.ZoneInfo('America/Chicago')).date() - timedelta(days=1)
        while latest.weekday() > 4:
            latest -= timedelta(days=1)
        old_days, day = [], latest - timedelta(days=1)
        while len(old_days) < 5:
            if day.weekday() < 5:old_days.append(day)
            day -= timedelta(days=1)
        old_records = [dict(contract='CLF27.NYMEX', delivery_month='2027-01', trading_day=day.isoformat(),
                            settlement='80', first_observed_at='2026-01-01T00:00:00+00:00') for day in old_days]
        def fetch(url, *_):
            requested = parse_qs(urlparse(url).query)['tradeDate'][0]
            active = requested == latest.strftime('%m/%d/%Y')
            data = dict(tradeDate=requested, dsHeader='Crude Oil Future', reportType='Final', empty=not active,
                        settlements=[dict(month='JAN 27', settle='86.99'), dict(month='Total')] if active else [])
            return {'url': url, 'body': json.dumps(data).encode()}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root/'previous.json').write_text(json.dumps({'data': {'records': old_records}}))
            (root/'latest_manifest.json').write_text(json.dumps({'jobs': {'cme': {'files': ['previous.json']}}}))
            with patch.object(c, 'ROOT', root), patch.object(c, 'http', side_effect=fetch):
                output = c.collect_cme_settlements(dict(id='cme', family='WTI', source_label='CME', folder='CL'))
            data = output[0]['data']
            self.assertTrue(data['six_observations_available'])
            self.assertEqual(data['records'][-1]['trading_day'], latest.isoformat())
            self.assertEqual(data['records'][0]['first_observed_at'], '2026-01-01T00:00:00+00:00')
            self.assertEqual(data['records'][0]['retained_source_capture'], 'previous.json')
            self.assertTrue(all(row['contract'] == 'CLF27.NYMEX' for row in data['records']))

    def test_ice_month_identity_no_continuous_roll(self):
        self.assertEqual(c.ice_contract_month('Feb27'), '2027-02')
        for label in ['Front', 'Feb27-Mar27', 'Feb2027']:
            with self.assertRaises(ValueError):c.ice_contract_month(label)

    def test_ice_history_excludes_current_day_and_keeps_candidate_price_type(self):
        data = {'marketId': 123, 'bars': [['Wed Dec 02 00:00:00 2026', 95.33], ['Thu Dec 03 00:00:00 2026', 99]]}
        rows = c.parse_ice_history(data, 123, date(2026, 12, 3))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['historical_price'], '95.33')
        self.assertNotIn('settlement', rows[0])
        with self.assertRaisesRegex(ValueError, 'identity_mismatch'):
            c.parse_ice_history(data, 999, date(2026, 12, 3))

    def test_ice_spread_preserves_fixed_months_and_common_dates(self):
        near = [{'trading_day': f'2026-11-{day:02}', 'historical_price': str(day+10)} for day in range(20, 28)]
        far = [{'trading_day': f'2026-11-{day:02}', 'historical_price': str(day+8)} for day in range(21, 27)]
        rows = c.fixed_ice_spread(near, far, '2027-02', '2027-03')
        self.assertEqual(len(rows), 6)
        self.assertTrue(all(row['near_minus_far'] == '2' for row in rows))
        self.assertTrue(all(row['near_delivery_month'] == '2027-02' for row in rows))
        with self.assertRaisesRegex(ValueError, 'not_adjacent'):
            c.fixed_ice_spread(near, far, '2027-02', '2027-04')

    def test_public_article_parser_excludes_scripts_and_preserves_source_date_claims(self):
        parser = c.PublicArticleParser()
        parser.feed('<meta property="og:title" content="Oil update"><script type="application/ld+json">'
                    '{"@type":"BlogPosting","datePublished":"Dec 2, 2026"}</script>'
                    '<style>fake number 100</style><p>Actual shipments</p><a href="/blog/oil">Read</a>')
        self.assertEqual(parser.title, 'Oil update')
        self.assertEqual(parser.parts, ['Actual shipments', 'Read'])
        self.assertEqual(parser.json_ld[0]['datePublished'], 'Dec 2, 2026')


if __name__ == '__main__':
    unittest.main()
