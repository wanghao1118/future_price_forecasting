"""Independent release calendars and conservative evidence admission."""
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sqlite3
from zoneinfo import ZoneInfo
from front_end.translate_news import source_digest, VERSION


class TableRows(HTMLParser):
    def __init__(self):
        super().__init__(); self.rows=[]; self.row=None; self.cell=None
    def handle_starttag(self, tag, attributes):
        if tag=='tr': self.row=[]
        if tag in ['th','td'] and self.row is not None: self.cell=[]
    def handle_data(self, text):
        if self.cell is not None: self.cell.append(text)
    def handle_endtag(self, tag):
        if tag in ['th','td'] and self.cell is not None:
            self.row.append(' '.join(''.join(self.cell).split())); self.cell=None
        if tag=='tr' and self.row is not None:
            self.rows.append(self.row); self.row=None


def aware(value):
    parsed=datetime.fromisoformat(value.replace('Z','+00:00'))
    if parsed.tzinfo is None: raise ValueError('timezone_required_for_cutoff')
    return parsed


def publisher_eia_time(info):
    return datetime.strptime(info['release_date']+' '+info['release_time'].upper(),
        '%Y-%m-%d %I:%M %p').replace(tzinfo=ZoneInfo('America/New_York')).isoformat()


def admit_at(capture, cutoff, record=None):
    """A backfilled publication timestamp never moves availability into the past."""
    stamps=[capture['available_at'],capture['first_observed_at']]
    if capture.get('publisher_reported_release_at'):stamps.append(capture['publisher_reported_release_at'])
    if record:
        stamps += [record[k] for k in ['first_observed_at','publisher_reported_at','translation_available_at'] if record.get(k)]
    eligible=max(aware(stamp) for stamp in stamps)
    return dict(admitted=eligible<=aware(cutoff),earliest_admissible_at=eligible.isoformat(),cutoff=cutoff,
                basis='max(local capture availability, verified publisher time, record and translation availability)',
                historical_first_release_verified=capture.get('historical_first_release_verified',False))


def parse_eia_calendar(html, first_year):
    required='10:30 a.m. eastern time on Wednesday'
    if required not in html or 'All times are eastern' not in html:
        raise ValueError('eia_standard_schedule_changed')
    table=TableRows();table.feed(html)
    headers=['Data for the week ending','Alternate release date','Release day','Release time','Holiday']
    if headers not in table.rows:raise ValueError('eia_calendar_schema_changed')
    overrides={}
    for row in table.rows:
        if len(row)!=5 or not re.fullmatch(r'[A-Z][a-z]+ \d{1,2}, \d{4}',row[0]):continue
        week=datetime.strptime(row[0],'%B %d, %Y').date()
        release=datetime.strptime(row[1],'%B %d, %Y').date()
        clock=row[3].replace('a.m.','AM').replace('p.m.','PM')
        parsed=datetime.strptime(release.isoformat()+' '+clock,'%Y-%m-%d %I:%M %p').replace(tzinfo=ZoneInfo('America/New_York'))
        if week.weekday()!=4 or release.strftime('%A')!=row[2] or week in overrides:
            raise ValueError('eia_calendar_exception_invalid')
        overrides[week]=(parsed,row[4])
    if not overrides:raise ValueError('eia_calendar_exceptions_empty')
    # Limit regular projections to the current and next published calendar years.
    last_year=min(first_year+1,max(day.year for day in overrides))
    if last_year<first_year:raise ValueError('eia_calendar_outdated')
    records=[];week=date(first_year,1,1)
    week+=timedelta(days=(4-week.weekday())%7)
    while week.year<=last_year:
        regular=datetime.combine(week+timedelta(days=5),datetime.min.time()).replace(hour=10,minute=30,tzinfo=ZoneInfo('America/New_York'))
        release,holiday=overrides.get(week,(regular,None))
        records.append(dict(period_end=week.isoformat(),scheduled_release_at=release.isoformat(),
            scheduled_release_utc=release.astimezone(timezone.utc).isoformat(),
            scheduled_release_shanghai=release.astimezone(ZoneInfo('Asia/Shanghai')).isoformat(),
            holiday_exception=holiday,actual_first_availability_verified=False))
        week+=timedelta(days=7)
    return records


def collect_calendar(job,api):
    raw=api.http(job['url'],'html')
    records=parse_eia_calendar(raw['body'].decode('utf-8'),datetime.now(ZoneInfo('America/New_York')).year)
    return [api.artifact(job,job['id'],job['folder'],records[0]['period_end']+'_to_'+records[-1]['period_end'],
        dict(records=records,timezone='America/New_York',dst_conversion='IANA zoneinfo',
             schedule_is_actual_release=False,manual_review_required=False),[raw])]


def news_fact_match(payload, period_end, release_at, change_kb):
    """Match actual crude inventory news, not forecasts; preserve reported precision."""
    title=payload.get('title','')
    match=re.search(r'(?:美国上周)?EIA原油库存(增加|减少)(\d+(?:\.\d+)?)万桶',title)
    if not match or re.search(r'预计|预测|计划',title[:match.start()]):return None
    publication=aware(payload['published_at'])
    if not aware(release_at)<=publication<aware(release_at)+timedelta(hours=24):return None
    if payload.get('origin_status')!='identified':return None
    ingestion=payload.get('ingestion',{})
    if not ingestion.get('timezone_status','').startswith('verified_'):return None
    quoted=Decimal(match[2])*(1 if match[1]=='增加' else -1)
    actual=Decimal(change_kb)/10
    quantum=Decimal(1).scaleb(Decimal(match[2]).as_tuple().exponent)
    if abs(quoted-actual)>quantum/2:return None
    en=payload.get('translations',{}).get('en',{})
    if (en.get('status')!='completed' or en.get('model')!='deepseek-v4-pro'
            or en.get('version')!=VERSION or en.get('source_sha256')!=source_digest(payload)):return None
    return dict(news_id=payload['id'],source_name=payload['source_name'],source_url=payload['source_url'],
        publisher_reported_at=payload['published_at'],original_news_collected_at=payload['collected_at'],
        translation_available_at=en['translated_at'],english=en['fields'],
        period_end=period_end,period_resolution='matched to official EIA release within 24 hours; not explicit in short headline',
        reported_change_ten_thousand_barrels=str(quoted),official_change_thousand_barrels=str(change_kb),
        tolerance_ten_thousand_barrels=str(quantum/2),direction='increase' if quoted>0 else 'decrease',
        fact_check='actual change agrees with EIA within the news rounding precision',
        original_timezone_audit=ingestion['timezone_status'],historical_cutoff_approval=False)


def collect_news_evidence(job,api):
    eia=api.collect_eia(dict(family='WTI',source_label='EIA'))[0]
    release_at=publisher_eia_time(dict(release_date=eia['source_release_date'],release_time=eia['source_release_time']))
    from front_end.paths import LOCAL_NEWS_ROOT, OIL_ROOT
    database=(LOCAL_NEWS_ROOT/'news.sqlite3' if api.ROOT == OIL_ROOT else api.ROOT.parent/'data/news.sqlite3')
    with sqlite3.connect(database.resolve().as_uri()+'?mode=ro',uri=True) as conn:
        rows=conn.execute("select payload from news where json_extract(payload,'$.published_at')>=? and payload like '%EIA%'",
                          (eia['source_release_date'],)).fetchall()
    retained={}
    manifest_path=api.ROOT/'latest_manifest.json'
    if manifest_path.exists():
        manifest=json.loads(manifest_path.read_text())
        for relative in manifest.get('jobs',{}).get(job['id'],{}).get('files',[]):
            for row in json.loads((api.ROOT/relative).read_text())['data']['records']:
                retained[row['news_id']]=row
    evidence=[];raws=list(eia['raw'])
    for (text,) in rows:
        payload=json.loads(text)
        fact=news_fact_match(payload,eia['period'],release_at,eia['data']['source_reported_change'])
        if fact is None:continue
        proof=payload['ingestion'];path=Path(proof.get('publication_raw_path',''))
        if not path.is_file() or not path.resolve().is_relative_to(database.parent.resolve()):continue
        raw=path.read_bytes()
        if api.sha(raw)!=proof.get('publication_raw_sha256'):continue
        fact['first_observed_at']=api.now()
        fact['original_raw_sha256']=api.sha(raw)
        previous=retained.get(fact['news_id'])
        if previous and {k:v for k,v in previous.items() if k!='first_observed_at'}=={k:v for k,v in fact.items() if k!='first_observed_at'}:
            fact['first_observed_at']=previous['first_observed_at']
        evidence.append(fact)
        raws.append(dict(url=payload['source_url'],body=raw))
        raws.append(dict(url='local-news:'+payload['id'],body=text.encode()))
    if not evidence:raise ValueError('no_time_and_fact_checked_current_eia_news')
    return [api.artifact(job,job['id'],job['folder'],eia['period'],
        dict(records=evidence,publisher_reported_release_at=release_at,
             syndications_are_not_independent_evidence=True,
             historical_cutoff_approval=False,admission_rule='Use time_audit.admit_at with explicit cutoff; no look-ahead backdating.'),raws,
        publisher_reported_release_at=release_at)]
