"""Official EIA daily FOB spot prices and source-bound release metadata.

Only published numerical cells are observations. Blank/NA/withheld cells and
not-yet-published days remain coverage metadata, never zero or forward-filled.
The current table's Release Date describes this captured version, not the
historical first release of every daily observation.
"""
from copy import deepcopy
from datetime import date,datetime,timedelta,timezone
from decimal import Decimal,InvalidOperation
import gzip
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
from urllib.request import Request,urlopen
from zoneinfo import ZoneInfo

from front_end.paths import OIL_ROOT,MACRO_FACTORS_ROOT
from front_end.indicator_archive import canonical,digest,write_json

SPECS={
 'eia_wti_fob':dict(id='eia_wti_fob',name='EIA WTI Cushing Spot Price FOB',family='WTI',domain='petroleum',
    frequency='daily',unit='USD/barrel',url='https://www.eia.gov/dnav/pet/hist/RWTCD.htm',
    source_series_code='RWTC',expected_title='Cushing, OK WTI Spot Price FOB',
    scope='EIA Cushing, Oklahoma WTI physical spot price, FOB, USD per barrel. Not a futures open, close or settlement; no contract roll or price substitution.'),
 'eia_brent_fob':dict(id='eia_brent_fob',name='EIA Europe Brent Spot Price FOB',family='Brent',domain='petroleum',
    frequency='daily',unit='USD/barrel',url='https://www.eia.gov/dnav/pet/hist/RBRTEd.htm',
    source_series_code='RBRTE',expected_title='Europe Brent Spot Price FOB',
    scope='EIA Europe Brent physical spot price, FOB, USD per barrel. Not an ICE futures settlement or a fixed-month contract.'),
}
PROVIDER='US Energy Information Administration'
NO_VALUE={'','-','--','NA','N/A','W'}


class HistoryHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows=[];self.row=None;self.cell=None;self.in_title=False;self.title=[];self.text=[]
    def handle_starttag(self,tag,attrs):
        if tag=='tr':self.row=[]
        elif tag in {'td','th'} and self.row is not None:self.cell=[]
        elif tag=='title':self.in_title=True
    def handle_data(self,value):
        self.text.append(value)
        if self.in_title:self.title.append(value)
        if self.cell is not None:self.cell.append(value)
    def handle_endtag(self,tag):
        if tag in {'td','th'} and self.cell is not None:
            if self.row is not None:self.row.append(' '.join(''.join(self.cell).split()))
            self.cell=None
        elif tag=='tr' and self.row is not None:
            self.rows.append(self.row);self.row=None;self.cell=None
        elif tag=='title':self.in_title=False


def parse_history(raw,identifier,start='2026-01-01',end='2026-12-15'):
    spec=SPECS[identifier];begin=date.fromisoformat(start);until=date.fromisoformat(end)
    if begin>until:raise ValueError('invalid_eia_date_range')
    parser=HistoryHTML();parser.feed(raw.decode('utf-8-sig'))
    title=' '.join(' '.join(parser.title).split())
    if spec['expected_title'].lower() not in title.lower() or 'Dollars per Barrel' not in title:
        raise ValueError('eia_series_title_or_unit_mismatch')
    all_text=' '.join(' '.join(parser.text).split())
    release=re.search(r'(?<!Next )Release Date:\s*(\d{1,2}/\d{1,2}/\d{4})',all_text)
    following=re.search(r'Next Release Date:\s*(\d{1,2}/\d{1,2}/\d{4})',all_text)
    if not release:raise ValueError('eia_release_date_missing')
    release_day=datetime.strptime(release[1],'%m/%d/%Y').date().isoformat()
    next_day=datetime.strptime(following[1],'%m/%d/%Y').date().isoformat() if following else None
    week_pattern=re.compile(r'^(\d{4}) ([A-Za-z]{3})-\s*(\d{1,2}) to ([A-Za-z]{3})-\s*(\d{1,2})$')
    cells={};week_count=0
    for row in parser.rows:
        if not row:continue
        match=week_pattern.fullmatch(row[0])
        if not match:continue
        week_count+=1
        if len(row)!=6:raise ValueError('eia_daily_column_count_changed')
        year,month,day,last_month,last_day=match.groups()
        first=datetime.strptime(f'{year} {month} {day}','%Y %b %d').date()
        last=first+timedelta(days=4)
        if first.weekday()!=0 or last.strftime('%b')!=last_month or last.day!=int(last_day):
            raise ValueError('eia_week_date_alignment_invalid')
        for offset,value in enumerate(row[1:]):
            point=first+timedelta(days=offset)
            if not begin<=point<=until:continue
            key=point.isoformat()
            if key in cells:raise ValueError('eia_duplicate_daily_cell')
            numeric=None
            if value not in NO_VALUE:
                try:number=Decimal(value)
                except InvalidOperation:raise ValueError('eia_invalid_price_cell') from None
                if not number.is_finite():raise ValueError('eia_nonfinite_price_cell')
                numeric=str(number)
            cells[key]=dict(date=key,value=numeric,source_cell=row[0]+' / '+['Mon','Tue','Wed','Thu','Fri'][offset],source_marker=value)
    if not week_count:raise ValueError('eia_daily_table_not_found')
    values=sorted((r for r in cells.values() if r['value'] is not None),key=lambda r:r['date'])
    if not values:raise ValueError('eia_requested_period_has_no_prices')
    latest=values[-1]['date']
    if latest>release_day:raise ValueError('eia_observation_after_table_release')
    omitted=[r for r in cells.values() if r['value'] is None and r['date']<=latest]
    return dict(records=values,source_title=title,source_release_date=release_day,source_next_release_date=next_day,
        latest_source_date=latest,first_source_date=values[0]['date'],price_type='spot',price_basis='FOB',
        source_series_code=spec['source_series_code'],requested_date_start=start,requested_date_end=end,
        source_blank_cells=sorted(omitted,key=lambda r:r['date']),
        requested_days_after_latest=(until-date.fromisoformat(latest)).days,
        gap_detail=[f'Current official table contains prices through {latest}; later requested days through {end} are not published in this version.',
                    'Blank/NA/withheld cells include non-reporting days and holidays; they are not prices and are not filled.',
                    'Publication uses the current table release date, with source-timezone end-of-day imputation. Historical first-release dates/vintages are not certified.'])


def release_metadata(release_day):
    local=datetime.fromisoformat(release_day+'T23:59:59').replace(tzinfo=ZoneInfo('America/New_York'))
    point=local.astimezone(ZoneInfo('Asia/Shanghai'))
    return dict(published_at=point.isoformat(),published_at_is_imputed=True,published_at_estimated=True,
        published_at_is_sentinel=False,publication_policy_version=7,
        publication_time_kind='eia_current_table_release_date_end_of_day_imputation',
        publication_date=point.date().isoformat(),publication_time=point.strftime('%H:%M:%S'),
        publication_timezone='Asia/Shanghai',publication_utc_offset='+08:00',publication_clock_date=point.date().isoformat(),
        publication_time_day_offset=0,
        publication_source_clock=dict(date=release_day,time='23:59:59',timezone='America/New_York',
            source_local_datetime=local.isoformat(),timezone_attribution_estimated=False,
            timezone_resolution_profile='EIA, Washington DC; current table footer Release Date; not observation day'))


def download(directory):
    from concurrent.futures import ThreadPoolExecutor
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    def fetch(item):
        identifier,spec=item
        with urlopen(Request(spec['url'],headers={'User-Agent':'MacroFactors-EIA-Fob/1.0'}),timeout=40) as response:
            raw=response.read(8*1024*1024+1)
            if len(raw)>8*1024*1024:raise ValueError('eia_source_too_large')
            if response.status!=200 or response.url.lower()!=spec['url'].lower():raise ValueError('eia_source_redirect_or_status')
        parse_history(raw,identifier)
        (directory/(identifier+'.html')).write_bytes(raw)
        write_json(directory/(identifier+'.json'),dict(url=spec['url'],status=200,
            captured_at=datetime.now(timezone.utc).isoformat(),sha256=hashlib.sha256(raw).hexdigest()))
    with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(fetch,SPECS.items()))


def register_publications(envelopes,summaries,root=MACRO_FACTORS_ROOT):
    """Extend the existing formal registry; retain every prior file and clock."""
    from front_end.factor_publications import POLICY,identity,PublicationTimes
    from front_end.factor_store import project_oil,plan
    root=Path(root);directory=root/'_metadata/publication_times';path=directory/'index.json'
    before=path.read_bytes() if path.exists() else None
    current=json.loads(before) if before else dict(version=1,policy=POLICY,publication_policy_version=7,
        factors={},counts={},publication_input_sha256={},source_augmentations={})
    source_hash=digest({key:dict(content_sha256=envelope['content_sha256'],summary=summaries[key]) for key,envelope in envelopes.items()})
    if current.get('source_augmentations',{}).get('eia_fob',{}).get('source_hash')==source_hash:
        return dict(changed=False,version_id=current['version_id'])
    version=digest(dict(previous_registry=digest(current),eia_fob=source_hash))[:24]
    generation=directory/'versions'/version;evidence=generation/'evidence'
    evidence.mkdir(parents=True,exist_ok=True)
    # Existing evidence stays self-contained under the new registry's common
    # evidence directory. Copies preserve all original bytes; no aliases or
    # changes to the older generation are introduced.
    if current.get('evidence_directory'):
        shutil.copytree(directory/current['evidence_directory'],evidence,dirs_exist_ok=True)
    manifest=deepcopy(current);manifest.update(version_id=version,evidence_directory=str(evidence.relative_to(directory)),
        imported_at=datetime.now(timezone.utc).isoformat())
    manifest.setdefault('source_augmentations',{})['eia_fob']=dict(source_hash=source_hash,factor_ids=list(envelopes),
        current_version_only=True,historical_first_release_verified=False)
    generation.mkdir(parents=True,exist_ok=True);write_json(generation/'previous-registry.json',current)
    definitions=plan([SPECS[key] for key in envelopes]);new_count=0
    for identifier,envelope in envelopes.items():
        records={};evidence_rows=[];spec=definitions[identifier]
        previous=current.get('factors',{}).get(identifier)
        if previous:
            raw=gzip.decompress((directory/previous['file']).read_bytes())
            if hashlib.sha256(raw).hexdigest()!=previous['sha256']:raise ValueError('eia_previous_registry_hash_mismatch')
            records=json.loads(raw)['entries']
            existing=evidence/'factors'/(identifier+'.jsonl.gz')
            if existing.exists():
                evidence_rows=[json.loads(line) for line in gzip.decompress(existing.read_bytes()).decode().splitlines() if line]
        clock=release_metadata(summaries[identifier]['source_release_date'])
        for original in envelope['data']['records']:
            raw=dict(indicator_id=identifier,period_end=original['date'],value=original['value'],unit='USD/barrel',
                dimensions={},source=PROVIDER,source_version_sha256=envelope['content_sha256'])
            normalized=project_oil(raw,spec,spec['source_bindings'][0]);key=identity(identifier,normalized)
            record_id=digest(dict(factor_id=identifier,source_version=envelope['content_sha256'],date=original['date']))
            if key not in records:
                records[key]=dict(semantic_key=identity(identifier,normalized,False),metadata=clock,source_record_ids=[record_id])
                evidence_rows.append(dict(record_id=record_id,factor_id=identifier,observation_date=original['date'],
                    value=original['value'],metadata=clock,source_cell=original['source_cell'],
                    source_release_date=summaries[identifier]['source_release_date'],raw_sources=envelope['raw_sources'],
                    historical_first_release_verified=False))
        body=canonical(dict(version=1,factor_id=identifier,entries=records)).encode();target=generation/'factors'/(identifier+'.json.gz')
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(gzip.compress(body,compresslevel=1,mtime=0))
        manifest['factors'][identifier]=dict(file=str(target.relative_to(directory)),sha256=hashlib.sha256(body).hexdigest(),
            input_records=len(records),unique_source_records=len(records),source_capture_sha256=envelope['content_sha256'])
        target=evidence/'factors'/(identifier+'.jsonl.gz');target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(gzip.compress(('\n'.join(canonical(row) for row in evidence_rows)+'\n').encode(),compresslevel=1,mtime=0))
        manifest.setdefault('publication_input_sha256',{})[identifier]=hashlib.sha256(target.read_bytes()).hexdigest()
        new_count+=len(records)
    write_json(evidence/'eia-fob-sources.json',summaries)
    previous_count=current.get('counts',{}).get('eia_fob_records',0)
    for field in ('input_rows','unique_source_records'):
        if field in manifest.get('counts',{}):manifest['counts'][field]+=new_count-previous_count
    manifest.setdefault('counts',{})['eia_fob_records']=new_count
    if before is not None and path.read_bytes()!=before:raise ValueError('publication_registry_changed_during_eia_import')
    # Verify every new per-factor metadata file before the single activation.
    candidate=PublicationTimes(root,manifest=manifest)
    for identifier in envelopes:candidate._factor(identifier)
    write_json(generation/'registry.json',manifest);write_json(path,manifest)
    return dict(changed=True,version_id=version,new_factor_count=len(envelopes),records=new_count)


def install(directory,start='2026-01-01',end='2026-12-15',oil_root=OIL_ROOT,factor_root=MACRO_FACTORS_ROOT):
    from front_end.news_supplyment.collect import artifact,store_capture
    directory=Path(directory);oil_root=Path(oil_root);state_path=oil_root/'_state/eia_fob_state.json'
    state=json.loads(state_path.read_text()) if state_path.exists() else dict(captures={},raw_files={})
    envelopes={};summaries={};files={}
    # Validate both sources before writing any archive or registration.
    prepared={}
    for identifier,spec in SPECS.items():
        raw=(directory/(identifier+'.html')).read_bytes();receipt=json.loads((directory/(identifier+'.json')).read_text())
        if (receipt.get('status')!=200 or receipt.get('url','').lower()!=spec['url'].lower()
                or hashlib.sha256(raw).hexdigest()!=receipt['sha256']):raise ValueError('eia_download_receipt_mismatch')
        prepared[identifier]=(raw,parse_history(raw,identifier,start,end))
    for identifier,(raw,summary) in prepared.items():
        spec=SPECS[identifier]
        data=dict(summary,provider=PROVIDER,records=[dict(row,unit='USD_per_barrel',
            source_publish_date=summary['source_release_date'],
            record_origin='Official EIA '+spec['source_series_code']+' daily physical FOB spot price; not futures settlement.')
            for row in summary['records']])
        job=dict(family=spec['family'],source_label='EIA_official_FOB')
        entry=artifact(job,identifier,'EIA原油FOB现货日价',summary['first_source_date']+'_to_'+summary['latest_source_date'],
            data,[dict(url=spec['url'],body=raw)])
        relative,_=store_capture(oil_root,entry,state);files[identifier]=relative
        envelopes[identifier]=json.loads((oil_root/relative).read_text())
        summaries[identifier]={k:v for k,v in summary.items() if k!='records'}
        summaries[identifier].update(valid_price_count=len(summary['records']),source_url=spec['url'],
            raw_sha256=hashlib.sha256(raw).hexdigest(),source_file=relative)
    registration=register_publications(envelopes,summaries,root=factor_root)
    write_json(state_path,state)
    # This existing manifest is watched by the archive and all running MCPs.
    # Preserve other jobs and never change their source captures.
    path=oil_root/'latest_manifest.json';manifest=json.loads(path.read_text()) if path.exists() else dict(jobs={})
    manifest.setdefault('jobs',{})
    for identifier,relative in files.items():
        manifest['jobs'][identifier]=dict(status='ok',files=[relative],source='EIA official daily FOB spot table')
    manifest['updated_at']=datetime.now(timezone.utc).isoformat();write_json(path,manifest)
    result=dict(status='installed',factors=summaries,publication_registry=registration)
    write_json(oil_root/'_state/eia_fob_installation.json',result)
    return result


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--input',type=Path,required=True)
    parser.add_argument('--start',default='2026-01-01');parser.add_argument('--end',default='2026-12-15')
    parser.add_argument('--download',action='store_true');args=parser.parse_args()
    if args.download:download(args.input)
    print(json.dumps(install(args.input,args.start,args.end),ensure_ascii=False))
