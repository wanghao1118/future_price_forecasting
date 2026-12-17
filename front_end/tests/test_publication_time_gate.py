"""User-selected news publication policy: deterministic boundaries and replay."""
from copy import deepcopy
from datetime import datetime,timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock,patch

from front_end.indicator_archive import digest,write_json
from mcp.publication_time_gate import POLICY,PROTOCOL,release
from mcp.combined_search_v2.service import JointNewsSearchV2,verify_release
from env.runtime.experiment_macro_news import BoundMacroNewsSearch,receipts
from env.runtime.evaluation import _search_receipts
from front_end.tests.test_macro_news import article


class PublicationTimeGateTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.cutoff='2026-12-01T12:00:00+00:00'
        self.case=dict(case_id='fixture',family='WTI',input_date='2026-11-30',target_date='2026-12-02',
                       question='Predict the target close',current_price=100,news_review_policy=POLICY,
                       retrieval_time_policy='forecast-start-minus-30m-utc-v1')

    def test_timestamp_comparison_excludes_unknown_future_and_late_revisions(self):
        base=dict(id='past',title='Oil report',summary='',body='北京10月9日消息；event clock stays original.',
                  source_name='fixture',source_url='https://example.invalid/news',published_at='2026-11-30T12:00:00Z')
        rows=[base,dict(base,id='equal',published_at=self.cutoff),
              dict(base,id='future',published_at='2026-12-01T12:00:01Z'),
              dict(base,id='unknown',published_at=None),dict(base,id='naive',published_at='2026-11-30T12:00:00'),
              dict(base,id='revision',source_modified_at='2026-12-01T12:00:01Z')]
        approved,gate=release('Question',self.cutoff,rows)
        self.assertEqual([r['id'] for r in approved],['past','equal'])
        self.assertEqual(approved[0]['body'],base['body'])
        self.assertEqual(gate['rejected'],4);self.assertEqual(gate['protocol'],PROTOCOL)

    def test_combined_v2_returns_and_replays_original_news_without_model_review(self):
        epoch=datetime.fromisoformat(self.cutoff).timestamp()
        provider=[dict(title='Oil inventory report',content='北京10月9日；original event text.',
                       url='https://example.invalid/report',source='fixture',publishTime=epoch-60),
                  dict(title='Future report',content='future',url='https://example.invalid/future',source='fixture',publishTime=epoch+1)]
        boundary=dict(allowed=True,cutoff_utc=self.cutoff,forecast_start_utc='2026-12-01T12:30:00+00:00',
                      policy=self.case['retrieval_time_policy'],buffer_minutes=30,timezone='UTC')
        with patch('mcp.time_gate_agent.local.LocalTimeGate.retrieval_boundary',return_value=boundary), \
             patch('mcp.combined_search_v2.agents.local_time_gate.LocalTimeGate.retrieval_boundary',return_value=boundary), \
             patch('mcp.combined_search_v2.base_search.LocalNewsSearch') as local, \
             patch('mcp.combined_search_v2.base_search.NeoDataClient') as neo, \
             patch('front_end.trading_return._call_aihub_json',side_effect=AssertionError('No news model audit')) as model:
            local.return_value.search.return_value=dict(status='no_results',articles=[])
            neo.return_value.search.return_value=provider
            search=JointNewsSearchV2(self.case,[],self.root/'search')
            result=search.search('oil inventories',8)
            directory=next((self.root/'search').glob('*/raw-recall.json')).parent
            raw=json.loads((directory/'raw-recall.json').read_text());gate=json.loads((directory/'time-gate.json').read_text())
            self.assertEqual(result['returned_count'],1)
            self.assertEqual(result['articles'][0]['body'],provider[0]['content'])
            verify_release(self.case,raw,gate,result)
            write_json(self.root/'search-context.json',dict(case=self.case,news_service='neodata-local-search-v2',news_snapshot_sha256=digest([])))
            self.assertEqual(len(_search_receipts(self.root)),1)
            changed=deepcopy(result);changed['articles'][0]['body']='forged'
            with self.assertRaisesRegex(ValueError,'not_approved'):verify_release(self.case,raw,gate,changed)
            model.assert_not_called()

    def test_macro_news_empty_is_valid_and_nonempty_receipts_replay_without_a_model(self):
        library=dict(articles=[article()]);file=self.root/'bundle.json';write_json(file,library)
        context=dict(case=self.case,macro_news_manifest=str(file),macro_news_manifest_sha256=digest(library))
        reviewer=Mock(side_effect=AssertionError('No news model audit'))
        args=dict(keywords='crude oil inventories',start_date='2026-11-01',end_date='2026-11-30')
        with patch('mcp.time_gate_agent.local.LocalTimeGate.retrieval_boundary',return_value=dict(allowed=True,cutoff_utc=self.cutoff)):
            search=BoundMacroNewsSearch(context,self.root/'macro',reviewer)
            self.assertEqual(search.call(args)['returned_count'],1)
            self.assertEqual(search.call(dict(args,keywords='nonexistentwidget'))['status'],'no_results')
            self.assertEqual(len(receipts(self.root/'macro',context)),2)
            changed=deepcopy(context);changed['case'].pop('news_review_policy')
            with self.assertRaisesRegex(ValueError,'not_host_bound'):receipts(self.root/'macro',changed)
        reviewer.assert_not_called()


if __name__=='__main__':unittest.main()
