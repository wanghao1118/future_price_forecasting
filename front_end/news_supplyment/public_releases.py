"""Read numerical facts from publicly visible original publisher previews.

These observations remain a separate series until the vendor crosswalk is audited.
No paid article content or implied previous-week values are extracted.
"""
from datetime import date, datetime, timedelta
from decimal import Decimal
from html import unescape
import json
import re

METRIC = 'china_major_refinery_cdu_oilchem63_candidate'


def parse_oilchem_major(html):
    articles = []
    for body in re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html, re.S):
        data = json.loads(body)
        articles.extend(x for x in data.get('@graph', [data]) if x.get('@type') == 'NewsArticle')
    if len(articles) != 1:
        raise ValueError('oilchem_article_identity_missing')
    article = articles[0]
    title = article.get('headline', '')
    if '国内主营炼厂周度产能利用率数据' not in title:
        raise ValueError('oilchem_wrong_refinery_scope')
    period = re.search(r'（(2026)(\d{2})(\d{2})-(\d{2})(\d{2})）', title)
    if not period:
        raise ValueError('oilchem_week_missing')
    year, sm, sd, em, ed = map(int, period.groups())
    start, end = date(year, sm, sd), date(year, em, ed)
    if end-start != timedelta(days=6):
        raise ValueError('oilchem_invalid_week')
    public = re.search(r'<div[^>]+id=["\']article-content["\'][^>]*>(.*?)<script', html, re.S)
    text = ' '.join(unescape(re.sub('<[^>]+>', ' ', public[1])).split()) if public else ''
    if '隆众资讯' not in text or not re.search(r'国内\s*63\s*家主营炼厂', text):
        raise ValueError('oilchem_sample_not_verified')
    observation = re.search(r'本周（(\d{8}-\d{4})），(?:周期内)?主营炼厂常减压产能利用率\s*(\d+(?:\.\d+)?)%', text)
    if not observation or observation[1] != f'{start:%Y%m%d}-{end:%m%d}':
        raise ValueError('oilchem_observation_period_mismatch')
    value = Decimal(observation[2])
    if not 0 <= value <= 100:
        raise ValueError('oilchem_invalid_utilization')
    published = datetime.fromisoformat(article['datePublished'])
    if published.tzinfo is None or published.date() < end:
        raise ValueError('oilchem_invalid_publication_time')
    return dict(period_start=start.isoformat(), period_end=end.isoformat(), value=str(value),
        unit='percent', publisher_reported_at=published.isoformat(),
        source_publish_date=published.date().isoformat(), reported_sample_size=63,
        prior_week_revision_disclosed='上周数据有修正' in text,
        vendor_crosswalk_verified=False,
        record_origin='Oilchem original public preview via Mysteel; current-week China major-refinery CDU utilization, reported 63-refinery sample. Separate from Juyuan; previous-week values are not inferred.')
