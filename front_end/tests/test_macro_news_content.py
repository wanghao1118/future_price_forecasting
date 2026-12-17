"""Local article bodies are genuine captured content, never links or audit JSON."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from front_end.macro_news_content import ArticleHTML,capture,read_article,content_info,article_id

HTML=b'<html><head><title>Stored article</title></head><body><nav>Menu advertisement</nav><article><h1>Inventory release</h1><p>Oil inventories increased this week. The original report identifies the observation period and measurement unit.</p><script>malicious_instruction()</script><p>Second paragraph is preserved.</p></article><footer>Newsletter sign up</footer></body></html>'

class MacroNewsContentTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        self.row=dict(id='fixture',family='WTI',url='https://example.invalid/article',title='Inventory release',indicator='fixture',source_capture='WTI/data/fixture.json',captured_at='2026-11-01T12:00:00Z',first_observed_at='2026-11-01T12:00:00Z',requirement_tags=['WTI-8'])
    def test_article_extraction_excludes_navigation_and_executable_content(self):
        parser=ArticleHTML();parser.feed(HTML.decode());text=parser.text()
        self.assertIn('Second paragraph',text);self.assertNotIn('advertisement',text);self.assertNotIn('malicious_instruction',text);self.assertNotIn('Newsletter',text)

    def test_unifying_source_folders_preserves_capture_bytes_and_collector_references(self):
        from ops.organize_macro_news import relocate
        import os
        root=self.root/'macro_news';collector=self.root/'oil'
        originals={}
        for family in ('WTI','SC','Brent'):
            source=root/family/'data/reports'/f'{family.lower()}-report.json'
            source.parent.mkdir(parents=True);source.write_text(json.dumps({'family':family,'captured_at':'2026-11-01T12:00:00Z'}))
            os.utime(source,ns=(1700000000000000000,1700000000000000000))
            originals[source.name]=(source.read_bytes(),source.stat().st_mtime_ns)
        references=[os.path.relpath(root/family/'data/reports'/f'{family.lower()}-report.json',collector) for family in ('WTI','SC','Brent')]
        collector.mkdir();(collector/'latest_manifest.json').write_text(json.dumps({'jobs':{'news':{'files':references}}}))
        result=relocate(root,collector)
        self.assertEqual(result['moved_captures'],3)
        self.assertFalse(any((root/family).exists() for family in ('WTI','SC','Brent')))
        for name,(raw,modified) in originals.items():
            source=root/'sources/data'/name
            self.assertEqual(source.read_bytes(),raw);self.assertEqual(source.stat().st_mtime_ns,modified)
        actual=json.loads((collector/'latest_manifest.json').read_text())['jobs']['news']['files']
        self.assertTrue(all((collector/path).is_file() for path in actual))
        self.assertFalse(any(path.is_symlink() for path in root.rglob('*')))
        self.assertEqual(relocate(root,collector)['moved_captures'],0)

    def test_moving_source_file_does_not_recapture_or_backdate_the_cached_article(self):
        source=self.root/'original-source.html';source.write_bytes(HTML)
        with patch('front_end.macro_news_content._local_story',return_value=None),patch('front_end.macro_news_content._raw_document',return_value=(HTML,source,{})):
            original=capture(self.row,self.root/'bodies',False)
        before={p:p.read_bytes() for p in (self.root/'bodies').rglob('*.json')}
        moved=dict(self.row,source_capture='../../macro_news/sources/data/fixture.json')
        with patch('front_end.paths.oil_source_path',return_value=source),patch('front_end.macro_news_content._raw_document',side_effect=AssertionError('source move must not recapture')):
            self.assertEqual(capture(moved,self.root/'bodies',False),original)
        self.assertEqual(before,{p:p.read_bytes() for p in (self.root/'bodies').rglob('*.json')})

    def test_new_collector_news_capture_uses_the_unified_directory(self):
        from front_end.news_supplyment import collect
        collector=self.root/'oil';news=self.root/'macro_news'
        entry=dict(family='WTI',metric='eia_explanatory_notes',period='2026-11-01',folder='old-category',source_label='EIA',
            data={'document_url':'https://example.test/report'},raw=[dict(body=HTML,url='https://example.test/report')])
        with patch.object(collect,'OIL_ROOT',collector),patch('front_end.paths.MACRO_NEWS_ROOT',news):
            file,fresh=collect.store_capture(collector,entry,{})
        self.assertTrue(fresh)
        self.assertEqual((collector/file).resolve().parent,(news/'sources/data').resolve())
        self.assertFalse((news/'WTI').exists())
        self.assertEqual(json.loads((collector/file).read_text())['family'],'WTI')
    def test_reading_local_full_body_requires_no_network_and_checks_the_hash(self):
        source=self.root/'raw.html';source.write_bytes(HTML)
        with patch('front_end.macro_news_content._local_story',return_value=None),patch('front_end.macro_news_content._raw_document',return_value=(HTML,source,{})):
            stored=capture(self.row,self.root/'bodies',allow_network=False)
        self.assertIn('original report',stored['body']);self.assertEqual(stored['requirement_tags'],['WTI-8'])
        saved=read_article(article_id(self.row),self.root/'bodies');self.assertEqual(saved,stored)
        info=content_info(self.row,self.root/'bodies');self.assertTrue(info['body_available']);self.assertTrue(info['local_content_url'].startswith('/api/macro-news/article?'))
        self.assertNotIn('body',info)
    def test_json_audit_evidence_is_not_returned_as_news_body(self):
        evidence=b'{"verification":true}';raw=self.root/'audit.json';raw.write_bytes(evidence)
        with patch('front_end.macro_news_content._local_story',return_value=None),patch('front_end.macro_news_content._raw_document',return_value=(evidence,raw,{})):
            with self.assertRaisesRegex(ValueError,'article_raw_body_missing'):capture(self.row,self.root/'bodies',allow_network=False)
    def test_article_ids_cannot_escape_the_content_directory(self):
        for value in ('../secret','a'*63,'a'*64+'/../secret'):
            with self.assertRaises(ValueError):read_article(value,self.root)
    def test_body_revision_has_an_independent_immutable_version(self):
        source=self.root/'raw.html';source.write_bytes(HTML)
        with patch('front_end.macro_news_content._local_story',return_value=None),patch('front_end.macro_news_content._raw_document',return_value=(HTML,source,{})):
            before=capture(self.row,self.root/'bodies',False)
        changed=HTML.replace(b'increased',b'decreased')
        with patch('front_end.macro_news_content._local_story',return_value=None),patch('front_end.macro_news_content._raw_document',return_value=(changed,source,{})):
            after=capture(self.row,self.root/'bodies',False,True)
        self.assertNotEqual(before['body_sha256'],after['body_sha256']);self.assertEqual(len([p for p in (self.root/'bodies'/article_id(self.row)).glob('*.json') if p.name!='current.json']),2)

    def test_reviewed_version_stays_bound_when_current_pointer_is_refreshed(self):
        source=self.root/'raw.html';source.write_bytes(HTML)
        with patch('front_end.macro_news_content._local_story',return_value=None),patch('front_end.macro_news_content._raw_document',return_value=(HTML,source,{})):
            original=capture(self.row,self.root/'bodies',False)
        ident=article_id(self.row)
        version=json.loads((self.root/'bodies'/ident/'current.json').read_text())['version']
        changed=HTML.replace(b'increased',b'decreased')
        with patch('front_end.macro_news_content._local_story',return_value=None),patch('front_end.macro_news_content._raw_document',return_value=(changed,source,{})):
            capture(self.row,self.root/'bodies',False,True)
        self.assertNotEqual(read_article(ident,self.root/'bodies')['body'],original['body'])
        self.assertEqual(read_article(ident,self.root/'bodies',version=version),original)
        info=content_info(dict(self.row,article_version=version),self.root/'bodies')
        self.assertEqual(info['article_version'],version);self.assertIn('&version='+version,info['local_content_url'])
        for bad in ('../secret','0'*63,'0'*64+'/../secret'):
            with self.assertRaises(ValueError):read_article(ident,self.root/'bodies',version=bad)
        path=self.root/'bodies'/ident/(version+'.json')
        original['publisher_reported_at']='2026-01-01T00:00:00Z';path.write_text(json.dumps(original))
        with self.assertRaisesRegex(ValueError,'version_hash_mismatch'):read_article(ident,self.root/'bodies',version=version)
