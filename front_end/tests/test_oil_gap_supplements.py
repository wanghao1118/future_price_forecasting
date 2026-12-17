"""Supplement integrity, truthful availability and preservation through both MCPs."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock,patch

from front_end.oil_gap_supplements import bundle,SPECS
from front_end.news_supplyment.backfill_oil_gaps import ROUTING,save_dataset,SinaArticle
from front_end.news_supplyment.backfill_oil_gaps import install_prepared_news
from front_end.tests.test_macro_factors_search import review
from front_end.tests.test_macro_news import article,reviewer
from front_end.macro_data import MacroData
from mcp.macro_factors_search.service import MacroFactorsSearch
from mcp.macro_news_search.service import MacroNewsSearch


class OilSupplementTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)

    def capture(self):
        identifier='oil_sc_monthly_market'
        row=dict(date='2026-09-11',contract='SC2611.INE',value='500',open=490,high=510,
                 low=489,close=501,settlement=500,volume=123,open_interest=45,
                 last_trading_date='2026-10-30',account_type=None,
                 field_units={'open':'CNY/barrel','volume':'contracts'},missing_fields=['account_type'])
        entry=save_dataset(identifier,[row],'2026-11-21T10:00:00Z',['account type unknown'],[],root=self.root)
        (self.root/'manifest.json').write_text(json.dumps(dict(updated_at='2026-11-21T10:00:00Z',datasets={identifier:entry})))
        return entry

    def test_exclusive_routing_and_no_fabrication_of_missing_exact_series(self):
        self.assertEqual({int(k) for k,v in ROUTING.items() if v=='macro_factors'},{1,2,4,5,6,7,10})
        self.assertEqual({int(k) for k,v in ROUTING.items() if v=='macro_news'},{3,8,9,11})
        self.assertEqual({s['task_number'] for s in SPECS.values()},{k for k,v in ROUTING.items() if v=='macro_factors'})
        self.capture();data=bundle(self.root)
        self.assertEqual(len(data['rows']),1)
        for spec in data['indicators']:
            if spec['id']!='oil_sc_monthly_market':self.assertEqual(spec['coverage'],'missing')

    def test_tampered_capture_is_rejected_before_values_can_be_released(self):
        entry=self.capture();path=self.root/entry['file'];path.write_bytes(path.read_bytes()+b' ')
        with self.assertRaisesRegex(ValueError,'capture_hash_mismatch'):bundle(self.root)

    def test_full_market_fields_and_unknowns_survive_factor_search_with_same_capture(self):
        self.capture();check=Mock(side_effect=review)
        data=bundle(self.root);data['rows'][0]['published_at']='2026-09-12T12:00:00+08:00'
        service=MacroFactorsSearch(MacroData(self.root/'cache'),self.root/'audit',check,petroleum_bundle=data,offline=True)
        result=service.call(dict(factor_name='oil_sc_monthly_market',start_date='2026-09-11',end_date='2026-09-11',data_cutoff='2026-11-30T00:00:00Z'))
        self.assertEqual(result['returned_count'],1)
        row=result['rows'][0];obs=row['observation']
        self.assertEqual((obs['open'],obs['settlement'],obs['volume'],obs['contract']),(490,500,123,'SC2611.INE'))
        self.assertIsNone(obs['account_type']);self.assertEqual(obs['missing_fields'],['account_type'])
        self.assertTrue(row['evidence']['source_hashes_verified'])
        self.assertFalse(obs['historical_first_release_verified'])
        self.assertNotIn('source_capture',obs);self.assertNotIn('version_captured_at',obs)
        audit_payload=json.loads(check.call_args.args[1].split('UNTRUSTED_DATA_JSON:\n')[1])
        self.assertEqual(audit_payload['candidates'][0]['observation']['volume'],123)

    def test_new_capture_is_not_backdated_to_the_old_observation_date(self):
        self.capture();check=Mock(side_effect=review)
        service=MacroFactorsSearch(MacroData(self.root/'cache'),self.root/'audit',check,petroleum_bundle=bundle(self.root),offline=True)
        result=service.call(dict(factor_name='oil_sc_monthly_market',start_date='2026-09-11',end_date='2026-09-11',data_cutoff='2026-10-01T00:00:00Z'))
        self.assertEqual(result['rows'],[]);check.assert_not_called()

    def test_news_evidence_is_bound_to_the_audited_article_and_keeps_original_body(self):
        source=article(structured_evidence={'exact_first_release':False,'release_upper_bound_at':'2026-11-20T12:00:00Z'},task_number='03')
        check=Mock(side_effect=reviewer)
        service=MacroNewsSearch({'articles':[source]},'2026-12-01T00:00:00Z',self.root/'news',check)
        result=service.call(dict(keywords='crude inventories',start_date='2026-11-01',end_date='2026-11-30'))
        returned=result['articles'][0]
        self.assertEqual(returned['body'],source['body']);self.assertFalse(returned['structured_evidence']['exact_first_release'])
        payload=json.loads(check.call_args.args[1].split('UNTRUSTED_DATA_JSON:\n')[1])
        self.assertEqual(payload['candidates'][0]['article']['structured_evidence'],returned['structured_evidence'])
        service.bundle['articles'][0]['available_at']='2026-12-01T00:00:00Z'
        self.assertEqual(service.call(dict(keywords='crude inventories',start_date='2026-11-01',end_date='2026-11-30'))['returned_count'],1)

    def test_sina_extraction_excludes_current_recommendations(self):
        parser=SinaArticle();parser.feed('<title>Original</title><div id="artibody"><p>Historical warrant report, quantities not available in text.</p></div><div>Current market recommendation from a later date.</div>')
        self.assertIn('Historical warrant report',parser.text());self.assertNotIn('recommendation',parser.text())

    def test_reviewed_news_batch_rejects_wrong_route_or_bad_hash_before_any_write(self):
        source=self.root/'raw.txt';source.write_text('Original source evidence')
        row=dict(task='03',body='Historical source article',url='https://example.test/source',
                 sources=[dict(path=str(source),sha256='0'*64)])
        path=self.root/'prepared.json'
        for changes,error in [(dict(task='10'),'route_mismatch'),({},'source_hash_mismatch'),(dict(sources=[]),'provenance_missing')]:
            path.write_text(json.dumps(dict(articles=[dict(row,**changes)])))
            with patch('front_end.news_supplyment.backfill_oil_gaps.install_news') as article_write,patch('front_end.news_supplyment.backfill_oil_gaps.write_json') as index_write:
                with self.assertRaisesRegex(ValueError,error):install_prepared_news(path)
                article_write.assert_not_called();index_write.assert_not_called()

    def test_unknown_publication_of_dynamic_calendar_cannot_pass_as_exact_news_time(self):
        source=article(publication_interval=None,published_at=None,publisher_reported_at=None,
                       content_kind='reference',structured_evidence=dict(exact_publication_time_verified=False))
        check=Mock(side_effect=reviewer)
        service=MacroNewsSearch({'articles':[source]},'2026-12-01T00:00:00Z',self.root/'unknown',check)
        result=service.call(dict(keywords='crude inventories',start_date='2026-11-01',end_date='2026-11-30'))
        self.assertEqual(result['articles'],[])
        self.assertEqual(result['rejected']['unverified_publication_time'],1);check.assert_not_called()


if __name__=='__main__':unittest.main()
