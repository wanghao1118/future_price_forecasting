"""Local, versioned article bodies extracted from captured HTML, PDFs and Local News."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
from urllib.parse import urljoin, urlsplit

from front_end.paths import MACRO_NEWS_ROOT, LOCAL_NEWS_ROOT, OIL_ROOT
from front_end.indicator_archive import write_json

CONTENT_ROOT=MACRO_NEWS_ROOT/'articles'


def article_id(row):
    return hashlib.sha256((row['family']+'\n'+row['url']).encode()).hexdigest()


class ArticleHTML(HTMLParser):
    """Extract article/main text, dropping executable, navigation and form content."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack=[];self.blocks=[];self.parts=[];self.links=[];self.current_link=None;self.title=[];self.metadata={}
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs);self.stack.append((tag,attrs))
        if tag in ('p','div','section','article','main','h1','h2','h3','li','br','tr'):self._text('\n')
        if tag=='meta':
            key=attrs.get('property',attrs.get('name',''))
            if attrs.get('content'):self.metadata[key]=attrs['content']
        if tag=='a' and attrs.get('href'):self.current_link=[attrs['href'],[]]
        if tag in ('meta','link','img','br','hr','input','source','wbr','area','base','embed'):self.stack.pop()
    def handle_endtag(self,tag):
        if tag=='a' and self.current_link:
            self.links.append((self.current_link[0],''.join(self.current_link[1]).strip()));self.current_link=None
        if tag in ('p','div','section','article','main','h1','h2','h3','li','tr'):self._text('\n')
        for index in range(len(self.stack)-1,-1,-1):
            if self.stack[index][0]==tag:
                self.stack=self.stack[:index];break
    def _text(self,value):
        if any(tag in {'script','style','nav','header','footer','form','noscript','svg','button'} for tag,_ in self.stack):return
        self.parts.append(value)
        scopes=[attrs.get('class','')+' '+attrs.get('id','') for tag,attrs in self.stack]
        if any(tag in ('article','main') for tag,_ in self.stack) or any(re.search(r'(?:article[-_]?content|blog[-_]?(?:content|body)|rich[-_]?text|w-richtext|content[-_]detail|text[-_]content)',scope,re.I) for scope in scopes):self.blocks.append(value)
    def handle_data(self,value):
        if any(tag=='title' for tag,_ in self.stack):self.title.append(value)
        if self.current_link:self.current_link[1].append(value)
        self._text(value)
    def text(self):
        body=''.join(self.blocks) if len(''.join(self.blocks).strip())>150 else ''.join(self.parts)
        lines=[' '.join(line.split()) for line in body.splitlines()]
        lines=[line for line in lines if line]
        return '\n\n'.join(lines)


def decode(raw):
    for encoding in ('utf-8-sig','gb18030','cp1252'):
        try:return raw.decode(encoding)
        except UnicodeDecodeError:pass
    return raw.decode('utf-8','replace')


def pdf_text(path):
    if shutil.which('pdftotext'):
        result=subprocess.run(['pdftotext','-layout',str(path),'-'],capture_output=True,text=True,timeout=45,check=True)
        return result.stdout
    try:
        from pypdf import PdfReader
        return '\n\n'.join(page.extract_text() or '' for page in PdfReader(str(path)).pages)
    except ImportError:
        if sys.platform!='darwin':raise RuntimeError('pdf_text_extractor_required')
    # PDFKit is available on the Mac hosting this workspace; no global Python install.
    code='import Foundation; import PDFKit; let d = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1]))!; for i in 0..<d.pageCount { print(d.page(at: i)?.string ?? "") }'
    result=subprocess.run(['/usr/bin/swift','-e',code,str(path)],capture_output=True,text=True,timeout=90,check=True)
    return result.stdout


def _raw_document(row):
    from front_end.paths import oil_source_path
    path=oil_source_path(OIL_ROOT,row.get('source_capture') or '').resolve()
    if not path.is_file():return None,None,None
    envelope=json.loads(path.read_text())
    for raw in envelope.get('raw_sources',[]):
        if raw.get('url')!=row['url']:continue
        source=oil_source_path(OIL_ROOT,raw['path']).resolve()
        if source.is_file():
            data=source.read_bytes()
            if hashlib.sha256(data).hexdigest()==raw['sha256']:
                return data,source,envelope
    return None,None,envelope


def _local_story(row):
    if not row.get('factual_events_extracted'):return None
    path=LOCAL_NEWS_ROOT/'news.sqlite3'
    if not path.is_file():return None
    with sqlite3.connect('file:'+str(path)+'?mode=ro',uri=True) as conn:
        value=conn.execute('select payload from news where id=?',(row['id'],)).fetchone()
    if not value:return None
    data=json.loads(value[0]);body=data.get('body','')
    if not body:return None
    return dict(body=body,title=data.get('title',row['title']),published_at=data.get('published_at'),
                language=data.get('language','original'),method='local_news_full_body')


def read_article(identifier,root=CONTENT_ROOT,*,version=None):
    if not re.fullmatch('[a-f0-9]{64}',identifier):raise ValueError('invalid_article_id')
    pinned=version is not None
    if version is None:
        pointer=json.loads((Path(root)/identifier/'current.json').read_text())
        version=pointer['version']
    if not re.fullmatch('[a-f0-9]{64}',version):raise ValueError('invalid_article_version')
    data=json.loads((Path(root)/identifier/(version+'.json')).read_text())
    if hashlib.sha256(data['body'].encode()).hexdigest()!=data['body_sha256']:raise ValueError('article_body_hash_mismatch')
    if pinned and hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()!=version:
        raise ValueError('article_version_hash_mismatch')
    return data


def content_info(row,root=CONTENT_ROOT):
    ident=article_id(row)
    try:
        version=row.get('article_version')
        value=read_article(ident,root,version=version)
        return dict(article_id=ident,body_available=True,body_characters=len(value['body']),
            article_version=version,
            content_kind=value['content_kind'],excerpt=value['body'][:280],body_cached_at=value['body_cached_at'],
            local_content_url='/api/macro-news/article?id='+ident+('&version='+version if version else ''))
    except (OSError,ValueError,KeyError):return dict(article_id=ident,body_available=False,content_kind='pending',excerpt='')


def extra_documents(root=CONTENT_ROOT):
    rows=[]
    for filename in ('discovered.json', 'oil_supplements.json'):
        try:rows.extend(json.loads((Path(root)/filename).read_text()))
        except (OSError,ValueError):pass
    return rows


def capture(row,root=CONTENT_ROOT,allow_network=True,refresh=False):
    root=Path(root);ident=article_id(row)
    if not refresh:
        try:
            cached=read_article(ident,root)
            if cached.get('source_capture')==row.get('source_capture'):return cached
            # A file reorganization is not a new capture or a new availability time.
            from front_end.paths import oil_source_path
            previous=oil_source_path(OIL_ROOT,cached.get('source_capture') or '')
            current=oil_source_path(OIL_ROOT,row.get('source_capture') or '')
            if previous.is_file() and previous.resolve()==current.resolve():return cached
        except (OSError,ValueError,KeyError):pass
    local=_local_story(row);raw,source,envelope=_raw_document(row)
    method='captured_html';parser=None
    if local:
        body=local['body'];title=local['title'];published=local.get('published_at');method=local['method'];kind='article'
    else:
        # JSON audit files are evidence, never a substitute for the actual story.
        if raw is not None and raw.lstrip().startswith((b'{',b'[')):raw=None
        if raw is None:
            if not allow_network:raise ValueError('article_raw_body_missing')
            from front_end.news_supplyment.collect import http
            response=http(row['url']);raw=response['body'];suffix='.pdf' if raw.startswith(b'%PDF') else '.html'
            source=root/'raw'/(hashlib.sha256(raw).hexdigest()+suffix);source.parent.mkdir(parents=True,exist_ok=True)
            if not source.exists():source.write_bytes(raw)
            method='publisher_fetch'
        if raw.startswith(b'%PDF'):
            body=pdf_text(source).strip();title=row['title'];published=None;kind='report';method+=':pdf_text'
        else:
            parser=ArticleHTML();parser.feed(decode(raw));body=parser.text();title=parser.metadata.get('og:title') or row['title']
            published=parser.metadata.get('article:published_time');kind='article';method+=':html_article'
            if row['indicator'] in {'ine_announcements','mscio_advisories','cme_holiday_calendar','ice_holiday_calendar','eia_release_schedule'}:
                kind='schedule' if 'calendar' in row['indicator'] or 'schedule' in row['indicator'] else 'source_index'
        if envelope and not published:
            claims=envelope.get('data',{}).get('source_date_claims',[])
            published=next((x.get('datePublished') for x in claims if x.get('datePublished')),None)
    body=body.strip()
    if len(body)<(15 if local else 40):raise ValueError('article_body_empty_or_too_short')
    cached_at=datetime.now(timezone.utc).isoformat(timespec='seconds')
    value=dict(id=ident,family=row['family'],title=title,url=row['url'],indicator=row['indicator'],
        body=body,body_sha256=hashlib.sha256(body.encode()).hexdigest(),content_kind=kind,
        source_capture=row.get('source_capture'),source_captured_at=row.get('captured_at'),
        first_observed_at=row.get('first_observed_at'),body_cached_at=cached_at,publisher_reported_at=published,
        publication_note='Source-declared date/time only; unknown precision remains unknown.',
        requirement_tags=row.get('requirement_tags',[]),extraction_method=method,
        source_raw_sha256=hashlib.sha256(raw).hexdigest() if raw else None)
    version=hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    write_json(root/ident/(version+'.json'),value);write_json(root/ident/'current.json',dict(version=version))
    return value


def discover_ine(rows,root=CONTENT_ROOT,allow_network=True):
    """Crawl actual announcement articles found in the captured INE index."""
    known={row['url'] for row in rows};discovered=[]
    for row in rows:
        if row['indicator']!='ine_announcements':continue
        raw,_,_= _raw_document(row)
        if not raw:continue
        parser=ArticleHTML();parser.feed(decode(raw))
        for href,title in parser.links:
            url=urljoin(row['url'],href);parsed=urlsplit(url)
            if parsed.hostname not in {'www.ine.cn','ine.cn'} or not re.search(r'/(?:publicnotice|news)/(?:notice|marketnews|news)/.*\.html?$',parsed.path) or url in known:continue
            known.add(url)
            discovered.append(dict(row,id=hashlib.sha256(url.encode()).hexdigest(),url=url,title=title or parsed.path.rsplit('/',1)[-1],
                indicator='ine_announcement_article',source_capture=None,factual_events_extracted=False,current=True))
            if len(discovered)>=8:break
    if discovered:
        existing=extra_documents(root);merged={r['url']:r for r in existing+discovered}
        write_json(Path(root)/'discovered.json',list(merged.values()))
    return discovered


def crawl_documents(allow_network=True,refresh=False):
    from front_end.data_requirements import document_catalog
    rows=document_catalog()['documents']
    rows+=discover_ine(rows,allow_network=allow_network)
    rows=list({article_id(row):row for row in rows}.values());completed=[];errors=[]
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures={pool.submit(capture,row,allow_network=allow_network,refresh=refresh):row for row in rows}
        for future in as_completed(futures):
            row=futures[future]
            try:
                value=future.result();completed.append(dict(id=value['id'],family=value['family'],characters=len(value['body']),kind=value['content_kind']))
            except Exception as error:errors.append(dict(id=article_id(row),url=row['url'],error=type(error).__name__+': '+str(error)[:200]))
    result=dict(completed=completed,errors=errors,total=len(rows))
    write_json(CONTENT_ROOT/'crawl-status.json',result)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--offline',action='store_true');parser.add_argument('--refresh',action='store_true');args=parser.parse_args()
    result=crawl_documents(not args.offline,args.refresh)
    print(json.dumps(dict(total=result['total'],cached=len(result['completed']),errors=result['errors']),ensure_ascii=False))

if __name__=='__main__':main()
