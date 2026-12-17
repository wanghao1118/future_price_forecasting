"""Publication boundaries and removal of collection clocks in both real MCP paths."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock
from unittest.mock import patch

from front_end.indicator_archive import digest
from front_end.macro_data import MacroData, SPECS
from front_end.publication_fields import publication_record
from front_end.tests.test_macro_factors_search import observation, review
from front_end.tests.test_macro_news import article, reviewer
from mcp.macro_factors_search.service import MacroFactorsSearch
from mcp.macro_news_search.service import MacroNewsSearch


class PublicationOnlyTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)

    def assert_no_clocks(self,result,check):
        self.assertEqual(publication_record(result),result)
        for row in result.get('rows',[]):
            self.assertEqual(row['published_at'],row['observation']['published_at'])
            self.assertEqual(row['published_at'],row['evidence']['published_at'])
        payload=json.loads(check.call_args.args[1].split('UNTRUSTED_DATA_JSON:\n')[1])
        self.assertEqual(publication_record(payload),payload)

    def test_oil_uses_publication_even_when_collection_is_later_or_missing(self):
        row=observation(published_at='2026-11-21T12:00:00+08:00',available_at='2099-01-01T00:00:00Z',
            version_captured_at='2099-01-01T00:00:00Z',first_observed_at=None,
            publisher_reported_at='2099-01-01T00:00:00Z',source_publish_date='2099-01-01')
        check=Mock(side_effect=review)
        service=MacroFactorsSearch(directory=self.root/'oil',reviewer=check,offline=True,petroleum_bundle={'rows':[row]})
        args=dict(factor_name='commercial_crude_ex_spr',start_date='2026-11-20',end_date='2026-11-20')
        at=service.call(dict(args,data_cutoff=row['published_at']))
        self.assertEqual(at['returned_count'],1)
        result=service.call(dict(args,data_cutoff='2026-11-21T12:00:01+08:00'))
        self.assertEqual(result['returned_count'],1);self.assert_no_clocks(result,check)
        self.assertNotIn('publisher_reported_at',result['rows'][0]['observation'])
        row.pop('published_at')
        self.assertEqual(service.call(dict(args,data_cutoff='2026-11-30T00:00:00Z'))['rows'],[])

    def test_financial_source_hashes_are_checked_without_collection_clocks(self):
        provider=MacroData(self.root/'provider');provider.cache_dir.mkdir(parents=True,exist_ok=True)
        normalized=dict(indicator=SPECS['dxy'],source={'name':'Fixture'},bars=[dict(date='2026-11-20',close=100,
            is_current_date=False,published_at='2026-11-20T12:00:00Z',fetched_at='2099-01-01T00:00:00Z')])
        raw={'fixture':True};entry=dict(kind='real_macro_indicator_response',normalized=normalized,
            raw_response=raw,raw_sha256=digest(raw),normalized_sha256=digest(normalized))
        (provider.cache_dir/'dxy.json').write_text(json.dumps(entry))
        check=Mock(side_effect=review)
        service=MacroFactorsSearch(provider,self.root/'financial',check,offline=True)
        result=service.call(dict(factor_name='dxy',start_date='2026-11-20',end_date='2026-11-20',data_cutoff='2026-11-21T00:00:00Z'))
        self.assertEqual(result['returned_count'],1);self.assertEqual(result['rows'][0]['published_at'],'2026-11-20T20:00:00+08:00')
        self.assert_no_clocks(result,check)
        entry['normalized']['bars'][0]['close']=999
        (provider.cache_dir/'dxy.json').write_text(json.dumps(entry))
        self.assertEqual(service.call(dict(factor_name='dxy',start_date='2026-11-20',end_date='2026-11-20',data_cutoff='2026-11-21T00:00:00Z'))['rows'],[])

    def test_news_late_collection_does_not_block_and_equal_cutoff_is_included(self):
        row=article(available_at='2099-01-01T00:00:00Z',body_cached_at='2099-01-01T00:00:00Z',
            structured_evidence={'nested':{'source_captured_at':'2099-01-01T00:00:00Z','value':7}})
        check=Mock(side_effect=reviewer)
        service=MacroNewsSearch({'articles':[row]},'2026-11-21T00:00:00Z',self.root/'news',check)
        args=dict(keywords='crude inventory',start_time='2026-11-01T00:00:00Z')
        self.assertEqual(service.call(dict(args,end_time='2026-11-20T12:00:00Z'))['returned_count'],1)
        self.assertEqual(service.call(dict(args,start_time='2026-11-20T12:00:00Z',end_time='2026-11-20T12:00:00Z'))['returned_count'],1)
        result=service.call(dict(args,end_time='2026-11-20T12:00:01Z'))
        self.assertEqual(result['returned_count'],1);self.assertEqual(result['articles'][0]['body'],row['body'])
        self.assert_no_clocks(result,check)

    def test_same_publication_time_conflicting_values_are_not_chosen_by_collection(self):
        first=observation(value=10);second=dict(first,value=20,version_captured_at='2099-01-01T00:00:00Z')
        check=Mock(side_effect=review)
        service=MacroFactorsSearch(directory=self.root/'conflict',reviewer=check,offline=True,petroleum_bundle={'rows':[first,second]})
        result=service.call(dict(factor_name='commercial_crude_ex_spr',start_date='2026-11-20',end_date='2026-11-20',data_cutoff='2026-11-30T00:00:00Z'))
        self.assertEqual(result['rows'],[]);self.assertEqual(result['rejected']['hard']['conflicting_publication_versions'],1)
        check.assert_not_called()

    def test_old_frozen_news_receipts_keep_their_original_hash_binding(self):
        from front_end.indicator_archive import write_json
        from env.runtime.experiment_macro_news import BoundMacroNewsSearch,receipts
        library={'articles':[article()]};bundle=self.root/'old-library.json';write_json(bundle,library)
        context=dict(case=dict(case_id='legacy',question='Predict a later day',target_date='2026-12-02'),
            macro_news_manifest=str(bundle),macro_news_manifest_sha256=digest(library))
        work=self.root/'old-receipt'
        boundary=dict(allowed=True,cutoff_utc='2026-12-01T00:00:00Z')
        with patch('mcp.time_gate_agent.local.LocalTimeGate.retrieval_boundary',return_value=boundary):
            search=BoundMacroNewsSearch(context,work,reviewer)
            search.call(dict(keywords='crude inventory',start_date='2026-11-01',end_date='2026-11-30'))
            receipt_file=work/'macro-news/call-001.json';receipt=json.loads(receipt_file.read_text())
            response=receipt['response'];folder=receipt_file.parent/response['audit_id']
            response['request']['interval_basis']='Publication interval wholly within requested bounds; local body available strictly before interval end.'
            response['request'].update(end_utc='2026-11-30T16:00:00+00:00',cutoff_utc='2026-11-30T16:00:00+00:00')
            original=library['articles'][0];row_id=digest(original)
            response['articles']=[dict(original,row_id=row_id)]
            retrieval={'candidates':[dict(row_id=row_id,article=original,keyword_score=1)]}
            agent=dict(version='macro-news-article-time-gate-v2',status='passed',
                request_sha256=digest(dict(request=response['request'],candidates=retrieval['candidates'],version='macro-news-article-time-gate-v2')),
                decisions=[dict(row_id=row_id,safe=True,reason='pre_cutoff_non_leaking')])
            write_json(folder/'retrieval.json',retrieval);write_json(folder/'agent/agent-receipt.json',agent)
            write_json(folder/'response.json',response)
            receipt.update(response=response,response_sha256=digest(response));write_json(receipt_file,receipt)
            self.assertEqual(len(receipts(work,context)),1)
