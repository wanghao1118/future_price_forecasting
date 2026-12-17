"""Real failure boundaries: source clocks, quote semantics and panel completeness."""
import json
from pathlib import Path
import tempfile
import unittest

from front_end.news_supplyment.backfill_opening_table import quote_rows
from front_end.news_supplyment.backfill_oil_gaps import save_dataset
from front_end.oil_gap_supplements import bundle, stamp
from front_end.factor_store import build


class OpeningTableBackfillTests(unittest.TestCase):
    def test_close_does_not_become_settlement_and_last_unconfirmed_bar_is_omitted(self):
        data=dict(meta=dict(symbol='CLX26.NYM',exchangeTimezoneName='America/New_York'),
            timestamp=[1788494400,1788753600],indicators=dict(quote=[dict(
                open=[93.529998,94],high=[95,95],low=[89,90],close=[89.37999,92],volume=[123,456])]))
        rows=list(quote_rows(data))
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['open'],93.53)
        self.assertEqual(rows[0]['close'],89.38)
        self.assertIsNone(rows[0]['settlement'])
        self.assertFalse(rows[0]['session_semantics_verified'])
        self.assertFalse(rows[0]['official_exchange_original'])
        data['indicators']['quote'][0].update(open=[None,94],high=[None,95],low=[None,90],close=[None,92],volume=[0,456])
        sparse=list(quote_rows(data))[0]
        self.assertEqual(sparse['volume'],0)
        self.assertIsNone(sparse['open'])

    def test_overlay_keeps_old_capture_availability_and_rejects_tampered_or_external_capture(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);identifier='oil_wti_monthly_market'
            record=dict(date='2026-09-21',contract='CLX26.NYMEX',open=96.75,settlement=None)
            base=save_dataset(identifier,[record],'2026-12-08T01:00:00Z',[],[],root=root)
            (root/'manifest.json').write_text(json.dumps(dict(updated_at='2026-12-08T01:00:00Z',datasets={identifier:base})))
            before=stamp(root)
            overlay=save_dataset(identifier,[dict(record,settlement=92.37,publisher_reported_at='2026-09-22T00:55:00-04:00')],
                                 '2026-12-09T06:00:00Z',[],[],root=root)
            (root/'opening_table_extension.json').write_text(json.dumps(dict(updated_at='2026-12-09T06:00:00Z',datasets={identifier:overlay})))
            self.assertNotEqual(before,stamp(root))
            rows=bundle(root)['rows']
            self.assertEqual([r['available_at'] for r in rows],['2026-12-08T01:00:00Z','2026-12-09T06:00:00Z'])
            self.assertEqual(rows[1]['publisher_reported_at'],'2026-09-22T00:55:00-04:00')
            self.assertFalse(rows[1]['historical_first_release_verified'])
            (root/'manifest.json').write_text(json.dumps(dict(datasets={identifier:overlay})))
            self.assertEqual(len(bundle(root)['rows']),1,'A compatibility pointer must not double the immutable capture')
            (root/overlay['file']).write_bytes(b'tampered')
            with self.assertRaisesRegex(ValueError,'hash_mismatch'):bundle(root)
            (root/'manifest.json').write_text(json.dumps(dict(datasets={identifier:base})))
            overlay['file']='../outside.json'
            (root/'opening_table_extension.json').write_text(json.dumps(dict(datasets={identifier:overlay})))
            with self.assertRaisesRegex(ValueError,'outside_root'):bundle(root)

    def test_partial_panel_is_not_all_month_ranking_and_close_has_its_own_factor(self):
        spec=dict(id='oil_wti_selection_panel',family='WTI',name='Observed month subset',unit='contracts',frequency='daily')
        row=dict(indicator_id=spec['id'],period_end='2026-08-31',date='2026-08-31',
                 dimensions=dict(contract='CLX26.NYMEX'),volume=109797,volume_rank_all_months=None,
                 observed_subset_rank=1,all_months_complete=False,universe_scope='missing expired CLV26',
                 available_at='2026-12-09T06:00:00Z',source='Fixture archive')
        definitions,rows=build(dict(indicators=[spec],rows=[row]),{})
        self.assertIsNone(rows['wti_volume_rank_all_months'][0]['value'])
        self.assertFalse(rows['wti_volume'][0]['all_months_complete'])
        self.assertEqual(rows['wti_volume'][0]['observed_subset_rank'],1)
        spec=dict(spec,id='oil_wti_monthly_market',unit='USD/barrel')
        row=dict(row,indicator_id=spec['id'],open=93.53,close=89.38,settlement=None)
        _,rows=build(dict(indicators=[spec],rows=[row]),{})
        self.assertEqual(rows['wti_close'][0]['value'],89.38)
        self.assertIsNone(rows['wti_settlement'][0]['value'])


if __name__=='__main__':unittest.main()
