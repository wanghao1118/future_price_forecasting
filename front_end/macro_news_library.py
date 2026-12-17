"""One local Macro News library shared by the UI, MCP and frozen experiments."""
from datetime import date,datetime,timedelta,timezone
import re
from urllib.parse import urlsplit
from front_end.indicator_archive import digest,timestamp
from front_end.macro_news_content import read_article

VERSION='macro-news-articles-v1'


def publication_interval(value):
    """Preserve source precision. A date with unknown zone spans all civil zones."""
    if not value or not isinstance(value,str):return None
    if 'T' in value:
        try:
            point=timestamp(value)
            return dict(start=point.isoformat(),end=point.isoformat(),precision='second',raw=value)
        except ValueError:return None
    point=None
    for fmt in ('%Y-%m-%d','%b %d, %Y','%B %d, %Y','%d %b %Y','%d %B %Y'):
        try:point=datetime.strptime(value.strip(),fmt).replace(tzinfo=timezone.utc);break
        except ValueError:pass
    if point is None:return None
    return dict(start=(point-timedelta(hours=14)).isoformat(),end=(point+timedelta(hours=36)).isoformat(),
                precision='date_unknown_timezone',date=point.date().isoformat(),raw=value)


def articles():
    from front_end.data_requirements import document_catalog
    result=[]
    for row in document_catalog()['documents']:
        if not row.get('body_available') or row.get('content_kind')=='source_index':continue
        try:stored=read_article(row['article_id'],version=row.get('article_version'))
        except (OSError,ValueError,KeyError):continue
        published=stored.get('publisher_reported_at')
        if not published:
            # These are explicit publisher issue-date fields, not report periods.
            match=re.search(r'Issue Date\s*:\s*(\d{1,2}\s+[A-Za-z]+\s+\d{4})',stored['body'],re.I)
            if match:published=match[1]
        interval=publication_interval(published)
        stamps=[stored.get(k) for k in ('body_cached_at','source_captured_at','first_observed_at') if stored.get(k)]
        try:available=max(timestamp(v) for v in stamps).isoformat()
        except (ValueError,TypeError):available=None
        item=dict(id=stored['id'],article_version=row.get('article_version'),title=row['title'],original_title=stored['title'],body=stored['body'],
            summary=' '.join(stored['body'].split())[:280],source_name=urlsplit(stored['url']).hostname or '',
            source_url=stored['url'],family=row['family'],requirement_tags=row.get('requirement_tags',[]),
            content_kind=stored['content_kind'],publisher_reported_at=published,publication_interval=interval,
            published_at=interval['start'] if interval and interval['precision']=='second' else None,
            first_observed_at=stored.get('first_observed_at'),source_captured_at=stored.get('source_captured_at'),
            body_cached_at=stored['body_cached_at'],available_at=available,body_sha256=stored['body_sha256'])
        for field in ('task_number', 'structured_evidence'):
            if field in stored:item[field]=stored[field]
        item['article_sha256']=digest(item);result.append(item)
    return result


def bundle():
    return dict(version=VERSION,articles=articles())


def catalog(query='',source='',family='',requirement='',sort='published',limit=10,offset=0,*,task=''):
    all_rows=articles();rows=all_rows
    if query:
        text=query.casefold();rows=[r for r in rows if text in (r['title']+' '+r['body']+' '+r['source_name']).casefold()]
    if source:rows=[r for r in rows if r['source_name']==source]
    if family:rows=[r for r in rows if r['family']==family]
    if requirement:rows=[r for r in rows if requirement in r['requirement_tags']]
    if task:rows=[r for r in rows if r.get('task_number')==task or task=='supplements' and r.get('task_number')]
    rows=sorted(rows,key=lambda r:((r.get('publication_interval') or {}).get('start') or '',r['body_cached_at'],r['id']),reverse=sort!='oldest')
    if sort=='updated':rows=sorted(rows,key=lambda r:(r['body_cached_at'],r['id']),reverse=True)
    total=len(rows);rows=rows[offset:offset+limit]
    # Listing metadata has summaries; full bodies are read through the article endpoint.
    items=[{k:v for k,v in row.items() if k!='body'} for row in rows]
    return dict(items=items,total=total,supplement_count=sum(bool(r.get('task_number')) for r in all_rows),
                task_counts={task:sum(r.get('task_number')==task for r in all_rows) for task in sorted({r['task_number'] for r in all_rows if r.get('task_number')})},
                source_names=sorted({r['source_name'] for r in all_rows}),
                families=sorted({r['family'] for r in all_rows}),updated_at=max((r['body_cached_at'] for r in all_rows),default=None))
