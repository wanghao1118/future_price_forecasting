"""Local article bodies are genuine captured content, never links or audit JSON."""
import hashlib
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
