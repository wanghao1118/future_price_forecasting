import hashlib
import json
from datetime import datetime, timezone
import unittest

from newsdesk import remaining_factors as f

AT=datetime(2026,11,26,7,tzinfo=timezone.utc)


def macro(key,values):
    name,kind,unit,*_=f.SOURCES[key]
    rows=[dict(indicator_name=name,unit=unit,end_date=d.replace('-',''),publish_date=d.replace('-',''),value=str(v),info_source='test fixture') for d,v in values]
    return dict(name=name,batches=[dict(arguments=dict(start_date='20191201',end_date='20261126'),response=dict(content=[dict(type='text',text=json.dumps(dict(status='success',result=rows)))]))])


def document(text,url='fixture'):
    return dict(text=text,url=url,sha256=hashlib.sha256(text.encode()).hexdigest())


class RemainingFactorTests(unittest.TestCase):
    def test_g7_exact_thresholds_and_zero(self):
        raw=dict(sources={k:macro(k,v) for k,v in dict(sofr=[('2026-01-12',4.06),('2026-01-13',3.99),('2026-01-14',4.10)],iorb=[('2026-01-12',4),('2026-01-13',4),('2026-01-14',4)]).items()})
        n=f.normalize(raw,AT,'sofr_iorb')
        self.assertEqual([b['close'] for b in n['bars']],[6,-1,10])
        self.assertEqual([b['reference_score'] for b in n['bars']],[None,1,-1])

    def test_g7_calendar_iorb_does_not_drop_monday(self):
        raw=dict(sources={'sofr':macro('sofr',[('2026-01-09',4.06),('2026-01-12',3.99)]),'iorb':macro('iorb',[(d,4) for d in ['2026-01-09','2026-01-10','2026-01-11','2026-01-12']])})
        self.assertEqual(f.normalize(raw,AT,'sofr_iorb')['bars'][-1]['reference_score'],1)

    def test_partial_composite_retains_input_without_score(self):
        n=f.normalize(dict(sources={'sofr':macro('sofr',[('2026-01-12',4.1)])}),AT,'sofr_iorb')
        self.assertEqual(n['bars'],[]);self.assertIsNone(n['reference'])
        self.assertEqual(n['availability']['missing_components'],['iorb'])
        self.assertEqual(n['views'][1]['id'],'sofr')

    def test_gvz_only_changes_threshold(self):
        csv='DATE,GVZ\n11/23/2026,20\n11/24/2026,22\n11/25/2026,22\n11/26/2026,44\n'
        n=f.normalize(dict(official=document(csv,f.GVZ_URL)),AT,'gvz')
        self.assertEqual(n['bars'][1]['threshold_increment'],1)
        self.assertEqual(n['reference']['date'],'2026-11-25')
        self.assertEqual(n['reference']['threshold_increment'],0)
        self.assertTrue(all(b['reference_score'] is None for b in n['bars']))

    def test_inventory_troy_ounces_and_20_intervals(self):
        values=[('2026-01-{:02d}'.format(i),1_000_000 if i<21 else 950_000) for i in range(1,22)]
        n=f.normalize(dict(sources={'comex':macro('comex',values)}),AT,'comex_gold_stock')
        self.assertAlmostEqual(n['bars'][0]['close'],31.1034768)
        self.assertIsNone(n['bars'][19]['reference_score'])
        self.assertEqual(n['bars'][20]['reference_score'],1)
        self.assertEqual(n['bars'][20]['baseline_20d_date'],'2026-01-01')

    def test_shfe_is_separate_alternative_tonnes(self):
        n=f.normalize(dict(sources={'shfe':macro('shfe',[('2026-01-12',1000)])}),AT,'shfe_au_warrant')
        self.assertEqual(n['bars'][0]['close'],1)
        self.assertEqual(n['reference']['role'],'替代')

    def test_fed_assets_weekly_gap_has_no_delta(self):
        n=f.normalize(dict(sources={'assets':macro('assets',[('2026-01-07',1000000),('2026-01-14',1100000),('2026-01-28',900000)])}),AT,'fed_total_assets')
        self.assertEqual(n['bars'][1]['reference_score'],1)
        self.assertIsNone(n['bars'][2]['reference_score'])
        self.assertEqual(n['bars'][0]['close'],1000)

    def test_cot_validates_futures_only_and_signed_net(self):
        row=dict(cftc_contract_market_code='088691',futonly_or_combined='FutOnly',market_and_exchange_names='GOLD - COMMODITY EXCHANGE INC.',report_date_as_yyyy_mm_dd='2026-01-06T00:00:00',noncomm_positions_long_all='80',noncomm_positions_short_all='100')
        row2=dict(row,report_date_as_yyyy_mm_dd='2026-01-13T00:00:00',noncomm_positions_long_all='90')
        b,_,_=f.cot_bars(document(json.dumps([row,row2])),None,'2026-11-26')
        self.assertEqual(b[-1]['change_pct'],50)
        self.assertIsNone(b[-1]['published_date'])
        with self.assertRaises(ValueError):f.cot_bars(document(json.dumps([dict(row,futonly_or_combined='Combined')])),None,'2026-11-26')

    def test_cot_zero_previous_does_not_divide(self):
        b=[dict(date='2026-01-06',close=0),dict(date='2026-01-13',close=20)]
        self.assertIsNone(f.deltas(b,True)[-1]['change_pct'])

    def test_five_calendar_year_mean_excludes_current(self):
        b=[dict(date='2020-01-01',close=10),dict(date='2021-01-01',close=20),dict(date='2026-01-01',close=200)]
        f.five_years(b);self.assertEqual(b[-1]['mean5y'],20);self.assertEqual(b[-1]['window_count'],1)

    def test_less_than_five_years_is_not_scored(self):
        b=[dict(date='2022-01-01',close=10),dict(date='2026-01-01',close=20)]
        f.five_years(b);self.assertIsNone(b[-1]['mean5y'])

    def test_five_years_leap_day(self):
        b=[dict(date='2018-01-01',close=5),dict(date='2019-02-28',close=10),dict(date='2024-02-29',close=20)]
        f.five_years(b);self.assertEqual(b[-1]['window_start'],'2019-02-28')

    def test_ft_closes_do_not_require_invented_ohlc(self):
        raw=json.dumps(dict(html='<tr><td>Monday, January 05, 2026</td><td>--</td><td>--</td><td>--</td><td>4,200.50</td><td>0</td></tr>'))
        self.assertEqual(f.ft_closes(raw)[0]['close'],4200.5)

    def test_source_identity_and_hash_are_strict(self):
        with self.assertRaises(ValueError):f.checked_text(dict(document('abc'),sha256='bad'))
        raw=macro('sofr',[('2026-01-12',4)])
        body=json.loads(raw['batches'][0]['response']['content'][0]['text']);body['result'][0]['unit']='bp';raw['batches'][0]['response']['content'][0]['text']=json.dumps(body)
        with self.assertRaises(ValueError):f.macro_normalize(raw,'sofr','2026-11-26')


if __name__=='__main__':unittest.main()
