"""Catch provider boundary omissions without inventing missing observations."""
from datetime import date,timedelta
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from front_end.news_supplyment import year_history as h
from front_end.macro_news import period_coverage

class YearHistoryTests(unittest.TestCase):
    def test_warehouse_exclusive_lower_bound_preserves_every_chunk_start(self):
        job=dict(history_kind='warehouse',start_date='2026-01-01',id='history',
                 family='SC',folder='history',source_label='fixture')
        def rpc(client,tool,args):
            start=date.fromisoformat(f"{args['start_date'][:4]}-{args['start_date'][4:6]}-{args['start_date'][6:]}")
            end=date.fromisoformat(f"{args['end_date'][:4]}-{args['end_date'][4:6]}-{args['end_date'][6:]}")
            rows=[];day=start+timedelta(days=1)
            while day<=end:
                rows.append(dict(trading_day=day.strftime('%Y%m%d'),variety_code='SC.INE',
                    warehouse_code='one',wr_stat_type_name='按仓库统计',wr_unit_name='桶',wrq='10'))
                rows.append(dict(rows[-1],warehouse_code='region',wr_stat_type_name='按地区统计',wrq='10'))
                day+=timedelta(days=1)
            return rows,dict(url='https://fixture.invalid',body=b'{}')
        with tempfile.TemporaryDirectory() as directory,patch.object(h.api,'ROOT',Path(directory)),\
             patch.object(h.api,'completed_china_day',return_value=date(2026,1,7)),\
             patch.object(h,'provider',return_value=None),patch.object(h.api,'rpc',side_effect=rpc):
            result=h.collect_sc_year(job)[0]['data']['records']
            self.assertEqual([r['trading_day'] for r in result],[f'2026-01-{i:02}' for i in range(1,8)])
            self.assertEqual({r['total_registered_warrants'] for r in result},{'10'})

    def test_coverage_counts_periods_without_versions_or_calendar_fill(self):
        rows=[dict(period_end=d) for d in ['2026-01-02','2026-01-02','2026-01-16']]
        result=period_coverage(rows,'weekly')
        self.assertEqual(result['unique_period_count'],2)
        self.assertEqual(result['unobserved_weekly_grid_dates'],['2026-01-09'])
        self.assertEqual(period_coverage([])['unique_period_count'],0)

    def test_shifted_week_does_not_disable_grid_audit_or_create_values(self):
        days=['2026-01-02','2026-01-09','2026-01-15','2026-01-23','2026-01-30']
        rows=[dict(period_end=d) for d in days]
        result=period_coverage(rows,'weekly')
        self.assertEqual(result['unobserved_weekly_grid_dates'],['2026-01-16'])
        self.assertEqual(result['off_grid_weekly_dates'],['2026-01-15'])
        self.assertEqual(result['unique_period_count'],5)

if __name__=='__main__':unittest.main()
