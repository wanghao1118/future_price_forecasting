import json
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
import unittest
from urllib.parse import parse_qs, urlparse

from front_end.news_supplyment import multi_source as m
from front_end.news_supplyment.reconcile import reconcile_origins


class MultiSourceTests(unittest.TestCase):
    def setUp(self):
        self.ports = [dict(portid='port1', portname='A', ISO3='SAU'), dict(portid='port2', portname='B', ISO3='ARE')]
        self.end = date(2026, 11, 27)
        self.rows = [dict(portid=port['portid'], date=(self.end-timedelta(days=day)).isoformat(),
                          export_tanker=10, portcalls_tanker=1) for day in range(14) for port in self.ports]

    def test_portwatch_two_complete_fixed_port_windows(self):
        windows = m.tanker_windows(self.rows, self.ports, self.end, Decimal)
        self.assertEqual(windows[0]['period_end'], '2026-11-20')
        self.assertEqual(windows[1]['period_start'], '2026-11-21')
        self.assertTrue(all(x['complete_fixed_port_coverage'] for x in windows))
        self.assertTrue(all(x['complete_total_tonnes']=='140' for x in windows))

    def test_portwatch_missing_day_is_not_zero_or_a_complete_total(self):
        windows = m.tanker_windows(self.rows[1:], self.ports, self.end, Decimal)
        self.assertFalse(windows[1]['complete_fixed_port_coverage'])
        self.assertIsNone(windows[1]['complete_total_tonnes'])
        self.assertEqual(windows[1]['observed_port_days'], 13)

    def test_portwatch_duplicate_port_day_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duplicate_port_day'):
            m.tanker_windows(self.rows+[self.rows[0]], self.ports, self.end, Decimal)

    def test_arcgis_pages_beyond_1000_without_silent_truncation(self):
        def http(url, *_):
            args = parse_qs(urlparse(url).query)
            if 'returnCountOnly' in args:
                data = {'count': 1001}
            else:
                offset = int(args['resultOffset'][0])
                data = {'features': [{'attributes': {'ObjectId': i}} for i in range(offset, min(offset+1000,1001))]}
            return dict(url=url, body=json.dumps(data).encode())
        rows, raw = m.arcgis_rows(SimpleNamespace(http=http), 'Daily_Ports_Data', {'where':'1=1'})
        self.assertEqual(len(rows), 1001)
        self.assertEqual(len(raw), 3)

    def test_arcgis_http_200_error_is_not_data(self):
        api = SimpleNamespace(http=lambda *_: {'body':b'{"error":{"code":400}}'})
        with self.assertRaisesRegex(ValueError, 'count_query_failed'):
            m.arcgis_rows(api, 'Daily_Ports_Data', {'where':'1=1'})

    def test_jodi_preserves_frequency_and_ignores_conversion_factor(self):
        raw = ('REF_AREA,TIME_PERIOD,ENERGY_PRODUCT,FLOW_BREAKDOWN,UNIT_MEASURE,OBS_VALUE,ASSESSMENT_CODE\n'
               'SA,2026-09,CRUDEOIL,TOTEXPSB,CONVBBL,7323,3\n'
               'SA,2026-09,CRUDEOIL,TOTEXPSB,KBD,5379.4,3\n'
               'AE,2026-09,CRUDEOIL,TOTEXPSB,KBD,-,3\n').encode()
        rows = m.select_jodi(raw, product='CRUDEOIL',flow='TOTEXPSB',unit='KBD',countries=['SA','AE'],numeric=Decimal)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['value'], '5379.4')
        self.assertEqual(rows[0]['period_end'], '2026-09-30')
        self.assertEqual(rows[0]['frequency'], 'monthly')
        self.assertEqual(rows[0]['assessment_code'], '3')

    def test_naphtha_is_not_replaced_with_other_products(self):
        raw = ('REF_AREA,TIME_PERIOD,ENERGY_PRODUCT,FLOW_BREAKDOWN,UNIT_MEASURE,OBS_VALUE,ASSESSMENT_CODE\n'
               'JP,2026-09,GASOLINE,TOTIMPSB,KTONS,2000,1\n'
               'JP,2026-09,NAPHTHA,TOTIMPSB,KTONS,946,1\n').encode()
        rows = m.select_jodi(raw, product='NAPHTHA',flow='TOTIMPSB',unit='KTONS',countries=['JP'],numeric=Decimal)
        self.assertEqual(rows[0]['value'], '946')
        self.assertEqual(rows[0]['product_code'], 'NAPHTHA')

    def test_origin_reconciliation_does_not_forward_fill_or_assign_residual(self):
        parent = dict(period_end='2026-09-30', value='10', unit='千升')
        children = {'oman':[dict(period_end='2026-09-30',value='4',unit='千升')],
                    'saudi':[dict(period_end='2026-08-31',value='3',unit='千升')], 'qatar':[]}
        result = reconcile_origins(parent,children)
        self.assertEqual(result['sum_of_observed_country_components'], '4')
        self.assertEqual(result['unallocated_residual'], '6')
        self.assertEqual(set(result['missing_same_period']), {'saudi','qatar'})
        self.assertFalse(result['residual_is_qatar_estimate'])
        self.assertFalse(result['monthly_import_is_weekly_loading'])

    def test_origin_reconciliation_rejects_mismatched_units(self):
        with self.assertRaisesRegex(ValueError, 'unit_ambiguous'):
            reconcile_origins(dict(period_end='2026-09-30',value='10',unit='千升'),
                              {'oman':[dict(period_end='2026-09-30',value='4',unit='吨')]})


if __name__ == '__main__':
    unittest.main()
