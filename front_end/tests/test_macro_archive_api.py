"""Full archive fields, pagination and honest missingness at the UI boundary."""
from copy import deepcopy
import unittest
from unittest.mock import patch
from front_end.macro_news import preview
from front_end.macro_data_api import read
from front_end.macro_news_library import catalog


class ArchiveAPITests(unittest.TestCase):
    def bundle(self):
        spec=dict(id='market',name='Market fixture',schema='oil_supplement',frequency='daily',output_fields=['contract','open','volume','account_type'])
        rows=[]
        for day in ['2026-09-10','2026-09-11']:
            for contract in ['SC2610.INE','SC2611.INE']:
                rows.append(dict(indicator_id='market',period_end=day,dimensions=dict(contract=contract),contract=contract,
                    open=None,volume=0,account_type=None,available_at='2026-12-08T01:00:00Z',missing_fields=['open','account_type']))
        return dict(indicators=[spec],rows=rows)

    def test_contract_pagination_includes_zero_and_full_fields_and_latest_version(self):
        bundle=self.bundle();revision=deepcopy(bundle['rows'][0]);revision.update(volume=30,available_at='2026-12-08T02:00:00Z');bundle['rows'].append(revision)
        with patch('front_end.macro_news.load',return_value=bundle):
            first=preview('market','2026-09-10','2026-09-11',1,offset=0,contract='SC2611.INE')
            second=preview('market','2026-09-10','2026-09-11',1,offset=1,contract='SC2611.INE')
            self.assertEqual(first['total'],2);self.assertEqual(first['rows'][0]['volume'],0)
            self.assertIsNone(first['rows'][0]['open']);self.assertEqual(first['field_coverage']['open'],dict(present=0,missing=2))
            self.assertEqual(first['field_coverage']['volume'],dict(present=2,missing=0))
            self.assertEqual(first['contracts'],['SC2610.INE','SC2611.INE'])
            self.assertEqual(second['rows'][0]['period_end'],'2026-09-11')
            self.assertFalse(first['historical_time_gate_applied'])
            self.assertEqual(preview('market',limit=1,offset=0)['rows'][0]['volume'],30)
            self.assertEqual(preview('market',contract='unknown',offset=0)['rows'],[])
            # Existing callers retain the latest-tail default.
            self.assertEqual(preview('market',limit=1)['rows'][0]['period_end'],'2026-09-11')

    def test_invalid_filters_return_400_not_a_silent_default(self):
        for path,query in [('/api/macro-news/series','indicator=market&start_date=2026-13-01'),
            ('/api/macro-news/series','indicator=market&start_date=2026-09-12&end_date=2026-09-11'),
            ('/api/macro-news/series','indicator=market&limit=1001'),('/api/macro-news/series','indicator=market&offset=-1'),
            ('/api/macro-news/library','task=10'),('/api/macro-news/library','offset=-1')]:
            with self.subTest(query=query),patch('front_end.macro_news.load',return_value=self.bundle()):
                self.assertEqual(read(path,query)[1],400)

    def test_news_task_filters_retain_evidence_and_unknown_publication(self):
        rows=[dict(id=str(i),title='source',body='full body',source_name='example.test',family='SC',body_cached_at='2026-12-08T01:00:00Z',publication_interval=None,
              structured_evidence=dict(exact_publication_time_verified=False),**({'task_number':task} if task else {})) for i,task in enumerate(['08','08','11',None])]
        with patch('front_end.macro_news_library.articles',return_value=rows):
            result=catalog(task='08');self.assertEqual(result['total'],2);self.assertEqual(result['supplement_count'],3)
            self.assertEqual(result['task_counts'],{'08':2,'11':1});self.assertNotIn('body',result['items'][0])
            self.assertIsNone(result['items'][0]['publication_interval']);self.assertFalse(result['items'][0]['structured_evidence']['exact_publication_time_verified'])
            self.assertEqual(catalog(task='supplements')['total'],3)
            result,status=read('/api/macro-news/library','task=11&limit=10');self.assertEqual((status,result['total']),(200,1))


if __name__=='__main__':unittest.main()
