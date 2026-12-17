"""Source semantics, scoped factor projection and additive activation."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from front_end.factor_store import build,petroleum_rows,plan
from front_end.oil_gap_supplements import bundle,SPECS
from front_end.news_supplyment.backfill_oil_gaps import save_dataset
from front_end.news_supplyment.backfill_oil_market import normalize,publication,install,DATASET


def receipt(code='CL.NYM',**bar):
    row=dict(trade_date='2026-09-21',contract_code='CLX26.NYM',open='96.75',settle_price='92.37',close='91.97')
    row.update(bar)
    return dict(tool='get_futures_quote_entry',captured_at='2026-12-11T09:00:00+00:00',
        arguments=dict(codes=code,contract_kind='真实',kline_type='day'),
        response=dict(isError=False,structuredContent=dict(status='success',result=[dict(code=code,
            contract_detail=dict(time_zone='美东时间'),kline_list=[row],
            contract_list=[dict(code='CLZ99.NYM',settle_price='999999')])])) )


REF=dict(path='/immutable/fixture.json',sha256='a'*64,url='https://neodata.tencent.com/proxy/mcp')


class OilMarketBackfillTests(unittest.TestCase):
    def test_main_does_not_become_a_named_month_and_close_is_not_settlement(self):
        row=normalize(receipt(),REF)[0]
        self.assertIsNone(row['contract'])
        self.assertEqual(row['dimensions']['contract'],'CL.NYM')
        self.assertEqual(row['dimensions']['underlying_contract'],'CLX26.NYMEX')
        self.assertEqual(row['settlement'],'92.37')
        self.assertEqual(row['factor_fields'],['open','settlement'])
        self.assertNotIn('999999',json.dumps(row))
        self.assertFalse(row['historical_first_release_verified'])

    def test_named_month_identity_is_checked_and_missing_live_bars_are_not_filled(self):
        row=normalize(receipt('CLX26.NYM'),REF)[0]
        self.assertEqual(row['contract'],'CLX26.NYMEX')
        with self.assertRaisesRegex(ValueError,'month_response_mismatch'):
            normalize(receipt('CLV26.NYM'),REF)
        self.assertEqual(normalize(receipt(settle_price=None),REF),[])
        self.assertEqual(normalize(receipt(contract_code=None),REF),[])

    def test_source_timezone_eod_rule_keeps_dst_and_estimation_flags(self):
        self.assertEqual(publication('2026-01-02')['published_at'],'2026-01-03T12:59:59+08:00')
        self.assertEqual(publication('2026-09-21')['published_at'],'2026-09-22T11:59:59+08:00')
        self.assertTrue(publication('2026-09-21')['published_at_estimated'])

    def test_targeted_projection_does_not_add_nulls_to_unrequested_factors(self):
        row=normalize(receipt(),REF)[0]
        row.update(indicator_id=DATASET,period_end=row['date'],source='Fixture',unit='USD/barrel',
            available_at='2026-12-11T09:00:00Z',source_version_sha256='a'*64)
        data=dict(indicators=[SPECS[DATASET]],rows=[row])
        definitions,rows=build(data,{})
        self.assertEqual(set(k for k,v in rows.items() if v),{'wti_open','wti_settlement'})
        for identifier in ['wti_open','wti_settlement']:
            result=list(petroleum_rows(data,definitions[identifier]))
            self.assertEqual(len(result),1)
            self.assertEqual(result[0]['dimensions']['contract'],'CL.NYM')
        self.assertEqual(list(petroleum_rows(data,definitions['wti_close'])),[])
        bad=deepcopy(data);bad['rows'][0]['factor_fields']='open'
        with self.assertRaisesRegex(ValueError,'invalid_factor_field_scope'):build(bad,{})

    def test_activation_keeps_old_capture_and_is_repeatable(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)/'store';root.mkdir();source=Path(directory)/'input';source.mkdir()
            old=save_dataset(DATASET,[], '2026-12-09T00:00:00Z',[],[],root=root)
            original=json.dumps(dict(datasets={DATASET:old}))
            (root/'manifest.json').write_text(original);(root/'opening_table_extension.json').write_text(original)
            before=(root/old['file']).read_bytes()
            (source/'wti_main_real_2026.json').write_text(json.dumps(receipt()))
            (source/'wti_v_short.json').write_text(json.dumps(receipt('CLV26.NYM',contract_code='CLV26.NYM')))
            first=install(source,root);second=install(source,root)
            self.assertEqual(first['source_sha256'],second['source_sha256'])
            self.assertEqual((root/old['file']).read_bytes(),before)
            data=bundle(root)
            self.assertEqual(len(data['rows']),2)
            self.assertEqual({r['published_at'] for r in data['rows']},{'2026-09-22T11:59:59+08:00'})
            self.assertEqual(next(r for r in data['rows'] if r['contract'] is None)['dimensions']['contract'],'CL.NYM')


if __name__=='__main__':unittest.main()
