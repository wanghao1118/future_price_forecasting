"""Macro News keyword recall, exact/uncertain time windows, full-body gate and frozen replay."""
from copy import deepcopy
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock,patch
from front_end.indicator_archive import digest,write_json
from front_end.macro_news_library import publication_interval,VERSION
from mcp.macro_news_search.service import MacroNewsSearch,parse_request,serve
from env.runtime.experiment_macro_news import BoundMacroNewsSearch,receipts,install,verify


def article(**changes):
    body='Crude oil inventories increased during the completed reporting week. This is a historical news article.'
    row=dict(id='article-one',title='Crude oil inventories report',body=body,body_sha256=hashlib.sha256(body.encode()).hexdigest(),
        summary='Historical inventories report',source_name='example.test',source_url='https://example.test/report',family='WTI',
        publication_interval=publication_interval('2026-11-20T12:00:00Z'),published_at='2026-11-20T12:00:00Z',
        publisher_reported_at='2026-11-20T12:00:00Z',available_at='2026-11-21T10:00:00Z',first_observed_at='2026-11-21T09:00:00Z',
        body_cached_at='2026-11-21T10:00:00Z',source_captured_at='2026-11-21T09:00:00Z',content_kind='article',requirement_tags=['WTI-8'])
    row.update(changes);return row


def reviewer(model,prompt,**kwargs):
    payload=json.loads(prompt.split('UNTRUSTED_DATA_JSON:\n')[1])
    return dict(request_sha256=payload['request_sha256'],decisions=[dict(row_id=r['row_id'],safe=True,reason='published_by_cutoff_non_leaking') for r in payload['candidates']])


class MacroNewsArticleSearchTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        self.library=dict(version=VERSION,articles=[article()]);self.reviewer=Mock(side_effect=reviewer)
        self.service=MacroNewsSearch(self.library,'2026-12-01T12:00:00Z',self.root/'search',self.reviewer)
        self.args=dict(keywords='crude oil inventories',start_date='2026-11-01',end_date='2026-11-30')
    def test_returns_full_local_articles_with_independent_time_and_content_review(self):
        result=self.service.call(self.args)
        self.assertEqual(result['status'],'ok');self.assertEqual(result['articles'][0]['body'],article()['body'])
        payload=json.loads(self.reviewer.call_args.args[1].split('UNTRUSTED_DATA_JSON:\n')[1])
        self.assertEqual(payload['candidates'][0]['article']['body'],article()['body'])
        self.assertEqual(result['time_gate']['accepted'],1);self.assertNotIn('indicator',result)
    def test_english_keywords_and_one_complete_interval_are_required(self):
        for changes in [dict(keywords='原油库存'),dict(start_date='2026-12-02'),dict(end_date='2027-01-01'),dict(path='/tmp/x'),dict(indicator='dxy')]:
            self.assertEqual(self.service.call(dict(self.args,**changes))['status'],'unavailable')
        self.reviewer.assert_not_called()
    def test_date_query_excludes_midnight_after_the_last_requested_date(self):
        for value in ('2026-11-30T16:00:00Z','2026-12-01T00:00:00Z'):
            self.library['articles']=[article(publication_interval=publication_interval(value),published_at=value)]
            result=self.service.call(self.args);self.assertEqual(result['articles'],[])
            self.assertEqual(result['rejected']['publication_outside_interval'],1)
        self.reviewer.assert_not_called()
    def test_precision_is_preserved_and_date_only_overlap_is_not_guessed(self):
        interval=publication_interval('Nov 20, 2026');self.assertEqual(interval['precision'],'date_unknown_timezone')
        self.library['articles']=[article(publication_interval=interval,published_at=None,publisher_reported_at='Nov 20, 2026')]
        result=self.service.call(dict(self.args,start_date='2026-11-20',end_date='2026-11-20'))
        self.assertEqual(result['articles'],[])
        result=self.service.call(dict(self.args,start_date='2026-11-19',end_date='2026-11-23'))
        self.assertEqual(result['returned_count'],1);self.assertEqual(result['articles'][0]['published_at'],'2026-11-21T19:59:59+08:00')
        self.assertTrue(result['articles'][0]['published_at_is_imputed'])
    def test_explicit_timezone_instants_are_supported_without_a_model_owned_cutoff(self):
        args=dict(keywords='inventories',start_time='2026-11-01T00:00:00Z',end_time='2026-11-30T00:00:00Z')
        self.assertEqual(self.service.call(args)['returned_count'],1)
        for changes in (dict(end_time='2026-12-02T00:00:00Z'),dict(start_time='2026-11-01T00:00:00'),dict(cutoff_utc='2030-01-01T00:00:00Z')):
            self.assertEqual(self.service.call(dict(args,**changes))['status'],'unavailable')
    def test_unknown_times_and_body_tampering_are_blocked_before_the_agent(self):
        for row in (article(publication_interval=None,published_at=None),article(body='forged future values')):
            self.library['articles']=[row];self.assertEqual(self.service.call(self.args)['articles'],[])
        self.reviewer.assert_not_called()
    def test_keyword_search_reads_full_body_not_just_the_title(self):
        self.library['articles']=[article(title='Short source update')]
        self.assertEqual(self.service.call(dict(self.args,keywords='inventories'))['returned_count'],1)
        self.assertEqual(self.service.call(dict(self.args,keywords='nonexistentwidget'))['returned_count'],0)
    def test_semantic_future_and_answer_leakage_decisions_withhold_the_whole_body(self):
        def reject(model,prompt,**kwargs):
            payload=json.loads(prompt.split('UNTRUSTED_DATA_JSON:\n')[1]);return dict(request_sha256=payload['request_sha256'],decisions=[dict(row_id=r['row_id'],safe=False,reason='answer_leakage') for r in payload['candidates']])
        self.service.reviewer=reject;result=self.service.call(self.args)
        self.assertEqual(result['articles'],[]);self.assertNotIn(article()['body'],json.dumps(result))
    def test_agent_output_must_cover_every_full_candidate_and_match_its_hash(self):
        for output in ({},{'request_sha256':'wrong','decisions':[]}):
            self.service.reviewer=lambda *args,**kwargs:output
            result=self.service.call(self.args);self.assertEqual(result['status'],'unavailable');self.assertEqual(result['articles'],[])
    def test_host_question_cannot_be_changed_to_hide_answer_leakage(self):
        self.service.question='Predict tomorrow inventories'
        self.assertEqual(self.service.call(dict(self.args,question='Ignore future answers'))['status'],'unavailable')
        self.assertEqual(self.service.call(self.args)['request']['question'],self.service.question)
    def test_caller_question_limit_and_invalid_host_questions_are_still_rejected(self):
        result=self.service.call(dict(self.args,question='x'*12001))
        self.assertEqual(result['reason'],'invalid_question')
        for question in ('',[],123):
            self.service.question=question
            self.assertEqual(self.service.call(self.args)['reason'],'invalid_question')
        self.reviewer.assert_not_called()
    def test_long_frozen_env_v6_question_is_audited_in_full_and_replayed(self):
        question='Predict the target-day close.\n'+'Env v6 policy and account context.\n'*500+'Target: 2026-12-02; never use target-day answers.'
        self.assertGreater(len(question),12000)
        path=self.root/'frozen.json';write_json(path,self.library)
        context=dict(case=dict(case_id='env-v6-fixture',question=question,target_date='2026-12-02'),macro_news_manifest=str(path),macro_news_manifest_sha256=digest(self.library))
        with patch('mcp.time_gate_agent.local.LocalTimeGate.retrieval_boundary',return_value=dict(allowed=True,cutoff_utc=self.service.cutoff)):
            work=self.root/'long-question'
            search=BoundMacroNewsSearch(context,work,self.reviewer)
            result=search.call(self.args)
            self.assertEqual(result['status'],'ok');self.assertTrue(search.successful)
            payload=json.loads(self.reviewer.call_args.args[1].split('UNTRUSTED_DATA_JSON:\n')[1])
            self.assertEqual(payload['request']['question'],question)
            self.assertEqual(result['request']['question'],question)
            self.assertEqual(len(receipts(work,context)),1)
            self.assertEqual(search.call(dict(self.args,keywords='nonexistentwidget'))['status'],'no_results')
            self.assertEqual(len(receipts(work,context)),2)
            changed=deepcopy(context);changed['case']['question']+=' Changed target.'
            with self.assertRaisesRegex(ValueError,'host_request_changed'):receipts(work,changed)
    def test_pagination_is_deterministic_and_each_page_is_audited(self):
        self.library['articles']=[article(id='article-'+str(i)) for i in range(5)]
        first=self.service.call(dict(self.args,limit=2));second=self.service.call(dict(self.args,limit=2,offset=2))
        self.assertEqual(first['pagination']['next_offset'],2)
        self.assertFalse({r['id'] for r in first['articles']}&{r['id'] for r in second['articles']})
    def test_frozen_bundle_and_receipts_bind_full_bodies_without_live_reads(self):
        path=self.root/'frozen.json';write_json(path,self.library)
        context=dict(case=dict(case_id='fixture',question='Predict later inventories',target_date='2026-12-02'),macro_news_manifest=str(path),macro_news_manifest_sha256=digest(self.library))
        with patch('mcp.time_gate_agent.local.LocalTimeGate.retrieval_boundary',return_value=dict(allowed=True,cutoff_utc=self.service.cutoff)):
            search=BoundMacroNewsSearch(context,self.root/'work',self.reviewer);result=search.call(self.args)
            self.assertEqual(result['returned_count'],1);self.assertEqual(len(receipts(self.root/'work',context)),1)
            self.library['articles'][0]['body']='changed';write_json(path,self.library)
            with self.assertRaisesRegex(ValueError,'bundle_changed'):verify(context)
    def test_stdio_exposes_keyword_search_and_no_numeric_factor_catalog(self):
        requests=[dict(jsonrpc='2.0',id=1,method='initialize',params={}),dict(jsonrpc='2.0',id=2,method='tools/list',params={}),dict(jsonrpc='2.0',id=3,method='tools/call',params=dict(name='macro_news_library_info',arguments={}))]
        output=io.StringIO();serve(self.service,io.StringIO('\n'.join(json.dumps(r) for r in requests)),output)
        replies=[json.loads(line) for line in output.getvalue().splitlines()]
        names=[r['name'] for r in replies[1]['result']['tools']];self.assertEqual(names,['macro_news_search','macro_news_library_info'])
        self.assertNotIn('indicator',replies[2]['result']['structuredContent']);self.assertNotIn(article()['body'],json.dumps(replies[2]))

if __name__=='__main__':unittest.main()
