"""Exact historical panel identity, field semantics, and additive storage."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from front_end.news_supplyment.backfill_cl_year import normalize, register_publications, FIELDS
from front_end.news_supplyment.backfill_oil_gaps import save_dataset
from front_end.oil_gap_supplements import bundle
from front_end.factor_store import build

REF=dict(path='/immutable/test.json',sha256='a'*64)
DATASET='oil_wti_monthly_market'

def receipt():
    return dict(tool='get_futures_quote_entry',arguments=dict(codes='CL.NYM',contract_kind='真实',
        kline_type='day',start_date='20260921',end_date='20260921'),
        response=dict(structuredContent=dict(status='success',result=[dict(code='CL.NYM',
            contract_detail=dict(time_zone='美东时间'),contract_list=[dict(contract_code='CLF27.NYM',
            trade_date='2026-09-21',open=None,high=None,low=None,close='86.15',settle_price='86.47',volume=0)],
            kline_list=[dict(contract_code='CLX26.NYM',trade_date='2026-09-21',open=96.75,high=97.22,
            low=91.19,close=91.97,settle_price=92.37)])])))


class CLYearBackfillTests(unittest.TestCase):
    def test_exact_month_attribution_and_nulls_are_preserved(self):
        records,stats=normalize(receipt(),REF)
        self.assertEqual(len(records),2)
        self.assertEqual(records[0]['source_volume'],0)
        self.assertIsNone(records[0]['open'])
        self.assertEqual(records[0]['close'],'86.15')
        self.assertEqual(records[0]['settlement'],'86.47')
        self.assertEqual(records[1]['contract'],'CLX26.NYMEX')
        self.assertEqual(records[1]['record_origin'],'explicit_underlying_of_unadjusted_main')
        self.assertFalse(records[1]['official_exchange_original'])
        self.assertEqual(records[1]['published_at'],'2026-09-22T11:59:59+08:00')
        self.assertEqual(stats['attributed_main_rows'],1)

    def test_fallback_is_not_backdated_and_multi_day_panel_is_rejected(self):
        source=receipt();item=source['response']['structuredContent']['result'][0]
        item['contract_list'][0]['trade_date']='2026-09-18';item['kline_list']=[]
        rows,stats=normalize(source,REF)
        self.assertEqual(rows,[]);self.assertEqual(stats['fallback_rows'],1)
        source['arguments']['end_date']='20260922'
        with self.assertRaisesRegex(ValueError,'one_exact_day'):normalize(source,REF)

    def test_conflicting_main_and_panel_are_rejected(self):
        source=receipt();item=source['response']['structuredContent']['result'][0]
        item['contract_list']=[deepcopy(item['kline_list'][0])]
        self.assertEqual(len(normalize(source,REF)[0]),1)
        item['contract_list'][0]['settle_price']=999
        with self.assertRaisesRegex(ValueError,'price_mismatch'):normalize(source,REF)

    def test_additional_capture_preserves_prior_value_and_clock_and_field_scope(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            old=save_dataset(DATASET,[dict(date='2026-09-21',contract='CLZ26.NYMEX',close='77',factor_fields=['close'])],
                '2026-12-01T00:00:00Z',[],[],root=root)
            old['source']='old fixture';before=(root/old['file']).read_bytes()
            rows,_=normalize(receipt(),REF)
            new=save_dataset(DATASET,rows,'2026-12-15T00:00:00Z',[],[],root=root);new['source']='new fixture'
            old['additional_captures']=[new]
            (root/'manifest.json').write_text(json.dumps(dict(datasets={DATASET:old})))
            data=bundle(root);self.assertEqual(len(data['rows']),3)
            self.assertEqual((root/old['file']).read_bytes(),before)
            self.assertEqual(data['rows'][0]['available_at'],'2026-12-01T00:00:00Z')
            definitions,values=build(data,{})
            self.assertEqual(len(values['wti_close']),3)
            self.assertEqual(len(values['wti_settlement']),2)
            self.assertFalse(values['wti_volume'])
            self.assertEqual(values['wti_close'][1]['source_volume'],0)

    def test_publication_registry_is_source_bound_additive_and_repeatable(self):
        from front_end.factor_publications import PublicationTimes
        from front_end.factor_store import plan, project_oil
        from front_end.oil_gap_supplements import SPECS
        rows,_=normalize(receipt(),REF)
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            first=register_publications(rows,dict(sha256='b'*64),root,'fixture-one')
            registry=PublicationTimes(root);old_entries,_=registry._factor('wti_settlement')
            self.assertEqual(len(old_entries),2)
            second=register_publications(rows,dict(sha256='c'*64),root,'fixture-two')
            self.assertNotEqual(first['version_id'],second['version_id'])
            registry=PublicationTimes(root);entries,_=registry._factor('wti_settlement')
            self.assertEqual(len(entries),4)
            self.assertTrue(all(entries[k]==v for k,v in old_entries.items()))
            repeated=register_publications(rows,dict(sha256='c'*64),root,'fixture-two')
            self.assertFalse(repeated['changed'])
            definition=plan([SPECS[DATASET]])['wti_open']
            binding=next(b for b in definition['source_bindings'] if b['indicator_id']==DATASET)
            raw=dict(rows[0],period_end=rows[0]['date'],source=rows[0]['lineage_provider'],source_version_sha256='c'*64)
            null=registry.enrich('wti_open',project_oil(raw,definition,binding))
            self.assertTrue(null['published_at_is_sentinel'])

if __name__=='__main__':unittest.main()
