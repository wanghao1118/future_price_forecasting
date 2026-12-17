"""Source boundaries survive grouping, relocation, and document deduplication."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from front_end.data_requirements import requirements, annotation, document_catalog, factor_catalog
import front_end.macro_news as macro_news


class RequirementTests(unittest.TestCase):
    def test_all_25_original_items_are_numbered_once(self):
        rows=requirements()
        self.assertEqual(len(rows),25)
        self.assertEqual({r['tag'] for r in rows},{f'{family}-{i}' for family,total in [('WTI',8),('SC',9),('Brent',8)] for i in range(1,total+1)})
        self.assertTrue(all(r['definition'] and r['source_sha256'] for r in rows))

    def test_proxies_candidates_and_contracts_have_distinct_relations(self):
        self.assertEqual(annotation('commercial_crude_ex_spr')['requirement_tags'],['WTI-1'])
        self.assertEqual(annotation('CLF27.NYMEX_settlements')['requirement_tags'],['WTI-4'])
        self.assertEqual(annotation('BRN202702_202703_official_settlement_spread')['requirement_tags'],['Brent-3'])
        self.assertEqual(annotation('middle_east_tanker_activity_proxy')['requirement_relation'],'proxy_only')
        self.assertEqual(annotation('naphtha_cracker')['requirement_relation'],'regional_candidate')
        self.assertEqual(annotation('dxy')['requirement_tags'],[])

    def test_document_duplicates_do_not_merge_different_families(self):
        row=dict(id='a',indicator='eia_explanatory_notes',family='WTI',url='https://example.test/notes',current=True,title='Notes',captured_at='2026-12-03T00:00:00Z',first_observed_at='2026-12-03T00:00:00Z')
        newer=dict(row,id='b',captured_at='2026-12-04T00:00:00Z',first_observed_at='2026-12-04T00:00:00Z')
        other=dict(row,id='c',family='SC',indicator='ine_announcements')
        with patch('front_end.macro_news.load',return_value=dict(documents=[dict(row,current=False),newer,other],source_updated_at='now')), patch('front_end.macro_news_content.extra_documents',return_value=[]):
            docs=document_catalog()['documents']
        self.assertEqual(len(docs),2)
        wti=next(r for r in docs if r['family']=='WTI')
        self.assertEqual(wti['captured_at'],newer['captured_at'])
        self.assertEqual(wti['first_observed_at'],row['first_observed_at'])
        self.assertEqual(wti['requirement_tags'],['WTI-6'])

    def test_factor_grouping_keeps_events_out_and_missing_definitions_visible(self):
        numerical=dict(id='commercial_crude_ex_spr',family='WTI',frequency='weekly',versioned_observation_count=1,coverage='available')
        event=dict(id='eia_release_schedule',family='WTI',frequency='event',versioned_observation_count=100,coverage='available')
        missing=dict(id='middle_east_actual_crude_loadings',family='Brent',frequency='weekly',versioned_observation_count=0,coverage='missing')
        with patch('front_end.macro_news.catalog',return_value=dict(indicators=[numerical,event,missing],updated_at='now',time_fields={},limitations=[])):
            result=factor_catalog()
        self.assertEqual([r['id'] for r in result['indicators']],[numerical['id'],missing['id']])
        self.assertEqual(next(r for r in result['requirements'] if r['tag']=='Brent-1')['observed_series_count'],0)

    def test_native_and_reviewed_body_entry_are_one_article_with_combined_tags(self):
        native=dict(id='a',indicator='eia_explanatory_notes',family='WTI',url='https://example.test/shared',
            current=True,title='Native reference',captured_at='2026-12-03T00:00:00Z',first_observed_at='2026-12-03T00:00:00Z')
        reviewed=dict(native,id='b',indicator='oil_task_03',title='Reviewed release evidence',source_capture=None,
            captured_at='2026-12-08T00:00:00Z',first_observed_at='2026-12-08T00:00:00Z')
        with patch('front_end.macro_news.load',return_value=dict(documents=[native],source_updated_at='now')),patch('front_end.macro_news_content.extra_documents',return_value=[reviewed]),patch('front_end.macro_news_content.content_info',return_value={}):
            docs=document_catalog()['documents']
        self.assertEqual(len(docs),1);self.assertEqual(docs[0]['title'],'Reviewed release evidence')
        self.assertEqual(docs[0]['requirement_tags'],['WTI-5','WTI-6'])
        self.assertEqual(docs[0]['first_observed_at'],native['first_observed_at'])

    def test_event_captures_load_from_the_real_news_domain_without_changing_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)/'oil';root.mkdir();events=Path(directory)/'events';events.mkdir()
            data=events/'WTI/data/notes';data.mkdir(parents=True)
            capture=dict(metric='eia_explanatory_notes',family='WTI',source_label='EIA',raw_sources=[],
                first_observed_at='2026-12-03T00:00:00Z',captured_at='2026-12-03T00:00:00Z',available_at='2026-12-03T00:00:00Z',
                data=dict(document_url='https://example.test/notes'))
            path=data/'capture.json';path.write_text(json.dumps(capture));before=path.read_bytes()
            (root/'latest_manifest.json').write_text(json.dumps(dict(jobs=dict(notes=dict(files=['../events/WTI/data/notes/capture.json'])))))
            with patch.object(macro_news,'OIL_ROOT',root),patch.object(macro_news,'MACRO_NEWS_ROOT',events):
                bundle=macro_news.build(root)
            self.assertEqual(len(bundle['documents']),1)
            self.assertTrue(bundle['documents'][0]['current'])
            self.assertEqual(path.read_bytes(),before)

    def test_schedule_document_remains_visible_after_structured_rows_are_added(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);folder=root/'WTI/data/calendar';folder.mkdir(parents=True)
            capture=dict(metric='eia_release_schedule',family='WTI',source_label='EIA',
                raw_sources=[dict(url='https://www.eia.gov/petroleum/supply/weekly/schedule.php')],
                first_observed_at='2026-12-03T00:00:00Z',captured_at='2026-12-03T00:00:00Z',available_at='2026-12-03T00:00:00Z',
                data=dict(records=[dict(period_end='2026-12-04',scheduled_release_at='2026-12-09T10:30:00-05:00')]))
            (folder/'capture.json').write_text(json.dumps(capture))
            (root/'latest_manifest.json').write_text(json.dumps(dict(jobs=dict(calendar=dict(files=['WTI/data/calendar/capture.json'])))))
            bundle=macro_news.build(root)
            self.assertEqual(bundle['documents'][0]['url'],capture['raw_sources'][0]['url'])
            self.assertEqual(bundle['rows'][0]['kind'],'known_event_schedule')

    def test_fresh_checkout_storage_routes_to_the_three_canonical_domains(self):
        import front_end.paths as paths
        import sqlite3
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();app=root/'front_end';app.mkdir()
            lake=root/'data_lake'
            values=dict(APP_ROOT=app,PROJECT_ROOT=root,DATA_LAKE=lake,LOCAL_NEWS_ROOT=lake/'local_news',
                MACRO_FACTORS_ROOT=lake/'macro_factors',MACRO_NEWS_ROOT=lake/'macro_news',
                OIL_ROOT=lake/'macro_factors/_metadata/source_archives/oil',RESULTS_ROOT=root/'results',BMK_ROOT=root/'bmk/data',
                OPS_RUNTIME_ROOT=root/'ops/runtime',MACRO_METADATA_ROOT=lake/'macro_factors/_metadata',
                MACRO_SOURCES_ROOT=lake/'macro_factors/_metadata/source_archives')
            with patch.multiple(paths,**values):
                paths.ensure_workspace_layout();paths.ensure_workspace_layout()
                with sqlite3.connect(str(paths.storage_path('news.sqlite3'))) as conn:conn.execute('create table smoke(id integer)')
                self.assertTrue((lake/'local_news/news.sqlite3').is_file())
                self.assertEqual(paths.storage_path('indicators'),lake/'macro_factors/_metadata/source_archives/indicators')
                self.assertEqual(paths.storage_path('evaluations'),root/'ops/runtime/evaluations')
                self.assertFalse((app/'data').exists())
                self.assertEqual({p.name for p in (lake/'macro_factors').iterdir()},{'_metadata'})
                self.assertFalse(any(p.is_symlink() for p in root.rglob('*')))
                self.assertEqual({p.name for p in lake.iterdir()},{'local_news','macro_factors','macro_news'})
