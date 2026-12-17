"""English, versioned Macro News views over the independent oil supplements."""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import threading

from front_end.paths import OIL_ROOT, MACRO_NEWS_ROOT
import os
ROOT=OIL_ROOT
VERSION='macro-news-english-v2'
LOCK=threading.RLock()
_CACHE={}
# Stable English identities translate labels, not values, units, dates or source vintages.
LABELS={
 'eia_wti_fob':('EIA WTI Cushing Spot Price FOB','WTI','USD/barrel','daily'),
 'eia_brent_fob':('EIA Europe Brent Spot Price FOB','Brent','USD/barrel','daily'),
 'commercial_crude_ex_spr':('US commercial crude oil stocks excluding SPR','WTI','thousand barrels','weekly'),
 'cushing_crude_stocks':('Cushing commercial crude oil stocks','WTI','thousand barrels','weekly'),
 'refinery_crude_inputs':('US refinery net crude oil inputs','WTI','thousand barrels/day','weekly'),
 'sc_warehouse':('INE registered crude oil warehouse warrants','SC','barrels','daily'),
 'sc_refinery_major':('China major refinery crude distillation utilization','SC','percent','weekly'),
 'china_major_refinery_cdu_oilchem63_candidate':('China major refinery CDU utilization — Oilchem reported 63-refinery sample, vendor crosswalk unverified','SC','percent','weekly'),
 'naphtha_cracker':('Naphtha-to-ethylene cracker utilization — regional sample unverified','SC','percent','weekly'),
 'oil_in_transit':('Global crude oil in transit','Brent','100 million barrels','weekly'),
 'oil_floating':('Global floating crude oil stocks','Brent','100 million barrels','weekly'),
 'sc_port_stocks':('China port commercial crude oil stocks','SC','10,000 tonnes','weekly'),
 'middle_east_tanker_activity_proxy':('Middle East port tanker export activity — estimate, all tanker cargoes','Brent','tonnes','daily'),
 'middle_east_crude_exports_monthly':('Middle East national crude oil exports — monthly control','Brent','thousand barrels/day','monthly'),
 'country_crude_closing_stocks_monthly':('National crude oil closing stocks — includes reserve boundaries','Brent','thousand barrels','monthly'),
 'asian_naphtha_imports_monthly_all_origins':('Asian naphtha imports from all origins — monthly control','SC','thousand tonnes','monthly'),
 'japan_naphtha_import_middle_east':('Japan naphtha imports from the Middle East','SC','kilolitres','monthly'),
 'japan_naphtha_import_oman':('Japan naphtha imports from Oman','SC','kilolitres','monthly'),
 'japan_naphtha_import_kuwait':('Japan naphtha imports from Kuwait','SC','kilolitres','monthly'),
 'japan_naphtha_import_uae':('Japan naphtha imports from the UAE','SC','kilolitres','monthly'),
 'japan_naphtha_import_qatar':('Japan naphtha imports from Qatar','SC','kilolitres','monthly'),
 'japan_naphtha_import_bahrain':('Japan naphtha imports from Bahrain','SC','kilolitres','monthly'),
 'japan_naphtha_import_iraq':('Japan naphtha imports from Iraq','SC','kilolitres','monthly'),
 'japan_naphtha_import_iran':('Japan naphtha imports from Iran','SC','kilolitres','monthly'),
 'japan_naphtha_import_saudi':('Japan naphtha imports from Saudi Arabia','SC','kilolitres','monthly'),
 'japan_commercial_crude_monthly':('Japan commercial crude oil stocks','Brent','million barrels','monthly'),
 'europe_commercial_crude_monthly':('Europe including Norway commercial crude oil stocks','Brent','million barrels','monthly'),
 'middle_east_actual_crude_loadings':('Middle East actual crude loadings — fixed countries, including bypass exports','Brent','barrels/day','weekly'),
 'global_onshore_commercial_crude':('Global onshore commercial crude stocks — excludes SPR, transit and floating','Brent','barrels','weekly'),
 'middle_east_asia_naphtha_loadings':('Middle East to Asia actual naphtha loadings','SC','tonnes','weekly'),
 'eia_release_schedule':('EIA Weekly Petroleum Status Report release schedule','WTI','scheduled instant','event'),
}
ALIASES={'cushing':'cushing_crude_stocks','us_crude_stocks':'commercial_crude_ex_spr','us_refinery_inputs':'refinery_crude_inputs',
 'national_crude_closing_stocks_monthly':'country_crude_closing_stocks_monthly',
 'wti_settlements':'CLF27.NYMEX_settlements','sc_settlements':'SC2701.INE_settlements',
 'brent_settlements':'BRN202702.ICE_official_settlements','brent_calendar_spread':'BRN202702_202703_official_settlement_spread'}
UNITS={'千桶':'thousand barrels','千桶/日':'thousand barrels/day','thousand_barrels':'thousand barrels','thousand_barrels_per_day':'thousand barrels/day','barrels':'barrels',
 '%':'percent','亿桶':'100 million barrels','万吨':'10,000 tonnes','千升':'kilolitres','百万桶':'million barrels',
 'USD_per_barrel':'USD/barrel','CNY_per_barrel':'CNY/barrel','KTONS':'thousand tonnes','KBBL':'thousand barrels','KBD':'thousand barrels/day'}
PROVIDERS={'聚源数据':'Juyuan Data','美国能源信息署(EIA)':'US Energy Information Administration',
 '日本石油协会':'Petroleum Association of Japan','欧佩克(OPEC)':'OPEC'}
SCOPES={
 'eia_wti_fob':'EIA Cushing, Oklahoma WTI physical spot price, FOB, USD per barrel. Not futures open, close or settlement.',
 'eia_brent_fob':'EIA Europe Brent physical spot price, FOB, USD per barrel. Not an ICE futures settlement or fixed-month contract.',
 'naphtha_cracker':'Regional coverage and fixed sample are unverified; not a verified Asian cracker sample.',
 'middle_east_tanker_activity_proxy':'Modelled tanker activity. Cargoes are not identified as crude or naphtha; port coverage does not prove complete actual loadings.',
 'middle_east_crude_exports_monthly':'Monthly national exports, not two completed weekly windows of actual cargo loadings.',
 'country_crude_closing_stocks_monthly':'National total stocks may include government or strategic stocks; not global onshore commercial crude.',
 'asian_naphtha_imports_monthly_all_origins':'Monthly destination imports from all origins; not Middle East-to-Asia weekly loadings.',
 'sc_refinery_major':'Use the same Juyuan weekly major-refinery crude distillation utilization series throughout. Series identity satisfies SC-2. A refinery roster is not required.',
 'china_major_refinery_cdu_oilchem63_candidate':'Original Oilchem current-week release, reported 63-refinery sample. Kept separate from Juyuan; matching observations do not certify identical samples. Previous-week revisions are not inferred.',
}

def canonical(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(value):return hashlib.sha256(canonical(value).encode()).hexdigest()
def timestamp(value):
    if not isinstance(value,str) or 'T' not in value:raise ValueError('exact_timezone_required')
    point=datetime.fromisoformat(value.replace('Z','+00:00'))
    if point.tzinfo is None:raise ValueError('exact_timezone_required')
    return point.astimezone(timezone.utc)
def utcnow():return datetime.now(timezone.utc).isoformat(timespec='seconds')

def identity(metric,family,data):
    if metric in LABELS:return LABELS[metric]
    code=data.get('contract')
    if code:return (f'{code} '+('unverified chart price candidate' if 'candidate' in metric else 'daily settlement — see row provenance'),family,
                     'CNY/barrel' if family=='SC' else 'USD/barrel','daily')
    if data.get('fixed_pair'):return ('ICE Brent '+ ' / '.join(data['fixed_pair'])+' '+('price spread candidate' if 'candidate' in metric else 'official settlement calendar spread'),family,'USD/barrel','daily')
    return (metric.replace('_',' ').replace('-',' '),family,'document','event')

def numeric(row):
    for key in ['value','settlement','total_registered_warrants','near_minus_far','historical_price','export_tanker','scheduled_release_at']:
        if row.get(key) is not None:
            if key=='scheduled_release_at':return row[key],key
            try:
                value=Decimal(str(row[key]))
                if value.is_finite():return str(value),key
            except InvalidOperation:pass
    return None,None

def build(root=ROOT):
    root=Path(root);series={};points={};documents=[];errors=[]
    manifest=json.loads((root/'latest_manifest.json').read_text()) if (root/'latest_manifest.json').exists() else {'jobs':{}}
    current_files={p for job in manifest['jobs'].values() for p in job.get('files',[])}
    paths=set(root.glob('*/data/**/*.json'))
    if root.resolve() == OIL_ROOT.resolve():
        paths.update(MACRO_NEWS_ROOT.glob('*/data/**/*.json'))
    paths=sorted(paths)
    for path in paths:
        relative=os.path.relpath(path, root)
        try:
            envelope=json.loads(path.read_text());data=envelope['data'];metric=envelope['metric'];family=envelope['family']
            name,_,unit,frequency=identity(metric,family,data)
            provider=data.get('provider') or envelope.get('source_label','')
            provider=PROVIDERS.get(provider,provider if provider.isascii() else envelope.get('source_label',''))
            source_urls={r['url'] for r in envelope.get('raw_sources',[]) if r.get('url','').startswith('https://')}
            spec=series.setdefault(metric,dict(id=metric,name=name,family=family,unit=unit,frequency=frequency,
                scope=SCOPES.get(metric,'Exact source series; preserve its original statistical and contract boundaries.'),
                source=provider,sources=[],
                coverage='candidate' if 'candidate' in metric or metric=='naphtha_cracker' else 'available',
                source_urls=[],
                contract=data.get('contract'),fixed_pair=data.get('fixed_pair'),language='en',translation_version=VERSION))
            spec['sources']=sorted(set(spec['sources'])|{provider})
            spec['source']='; '.join(spec['sources'])
            spec['source_urls']=sorted(set(spec['source_urls'])|source_urls)
            if metric in {'eia_wti_fob','eia_brent_fob'}:
                spec.update({key:data[key] for key in ('gap_detail','price_type','price_basis','source_series_code',
                    'source_release_date','source_next_release_date','latest_source_date',
                    'requested_date_start','requested_date_end') if key in data})
            exact_release=envelope.get('publisher_reported_release_at') or data.get('publisher_reported_release_at')
            observed=envelope['first_observed_at'];captured=envelope['captured_at'];timestamp(observed);timestamp(captured)
            rows=data.get('records',[])
            if data.get('document_url') or data.get('url') or metric=='eia_release_schedule' and source_urls:
                documents.append(dict(id=digest(relative),indicator=metric,title=data.get('title') or data.get('document_name') or name,family=family,
                    url=data.get('document_url') or data.get('url') or sorted(source_urls)[0],first_observed_at=observed,captured_at=captured,source_capture=relative,
                    current=relative in current_files,content_language='en' if data.get('language')=='en' else 'original source document',
                    factual_events_extracted=False))
            for original in rows:
                if original.get('source_url') and original.get('news_id'):
                    documents.append(dict(id=original['news_id'],indicator=metric,title=(original.get('english') or {}).get('title') or name,family=family,
                        url=original['source_url'],first_observed_at=observed,captured_at=captured,source_capture=relative,
                        current=relative in current_files,content_language='en',factual_events_extracted=True))
                value,field=numeric(original)
                day=original.get('period_end') or original.get('trading_day') or original.get('date')
                if value is None or not day:continue
                if len(day)==8 and day.isdigit():day=f'{day[:4]}-{day[4:6]}-{day[6:]}'
                datetime.strptime(day,'%Y-%m-%d')
                published=original.get('publisher_reported_at') or exact_release
                available=max([timestamp(envelope['available_at']),timestamp(observed)]+([timestamp(original['first_observed_at'])] if original.get('first_observed_at') else [])).isoformat()
                dimensions={k:original[k] for k in ['contract','country_iso2','portid','ISO3','near_delivery_month','far_delivery_month'] if k in original}
                point=dict(indicator_id=metric,period_end=day,value=value,unit=UNITS.get(original.get('unit'),unit),dimensions=dimensions,
                    source_publish_date=original.get('source_publish_date'),publisher_reported_at=published,
                    first_observed_at=observed,available_at=available,version_captured_at=captured,
                    historical_first_release_verified=envelope.get('historical_first_release_verified',False),
                    source_version_sha256=envelope.get('content_sha256'),source_capture=relative,source=provider,
                    price_field=field,original_release_version_verified=envelope.get('first_release_vintage_verified',False),
                    provisional=original.get('provisional',False),kind='known_event_schedule' if field=='scheduled_release_at' else 'realized_observation',
                    settlement_semantics_verified=data.get('settlement_semantics_verified',field=='settlement'),
                    comparison_value_in_current_report=original.get('role')=='comparison_value_in_current_report')
                if original.get('record_origin'):point['record_origin']=original['record_origin']
                for field_name in ['source_sheet','source_cell','explicit_source_zero','reported_sample_size',
                                   'prior_week_revision_disclosed','vendor_crosswalk_verified']:
                    if field_name in original:point[field_name]=original[field_name]
                key=digest({k:point[k] for k in ['indicator_id','period_end','value','unit','dimensions','publisher_reported_at','source_publish_date','comparison_value_in_current_report','source']})
                previous=points.get(key)
                if previous is None or timestamp(point['available_at'])<timestamp(previous['available_at']):points[key]=point
        except (ValueError,KeyError,TypeError,OverflowError):errors.append(relative)
    for key in ['middle_east_actual_crude_loadings','global_onshore_commercial_crude','middle_east_asia_naphtha_loadings','japan_naphtha_import_qatar']:
        if key not in series:
            name,family,unit,frequency=LABELS[key];series[key]=dict(id=key,name=name,family=family,unit=unit,frequency=frequency,
                coverage='missing',scope='No verified series matching this exact definition is available. Related monthly/proxy series are not substitutes.',source='',source_urls=[],language='en',translation_version=VERSION)
    if root.resolve() == OIL_ROOT.resolve():
        from front_end.oil_gap_supplements import bundle as supplement_bundle
        supplements = supplement_bundle(root.parent/'oil_supplements')
        series.update({r['id']: r for r in supplements['indicators']})
        for row in supplements['rows']:
            points[digest(row)] = row
        if supplements.get('updated_at'):
            manifest['updated_at']=max(filter(None,[manifest.get('updated_at'),supplements['updated_at']]),key=timestamp)
    result=dict(version=VERSION,built_at=utcnow(),source_updated_at=manifest.get('updated_at'),indicators=sorted(series.values(),key=lambda r:(r['family'],r['name'])),
        rows=sorted(points.values(),key=lambda r:(r['indicator_id'],r['period_end'],r['available_at'])),documents=documents,invalid_capture_count=len(errors))
    return result

def load(root=ROOT):
    root=Path(root);manifest=root/'latest_manifest.json';stamp=manifest.stat().st_mtime_ns if manifest.exists() else 0
    if root.resolve() == OIL_ROOT.resolve():
        from front_end.oil_gap_supplements import stamp as supplement_stamp
        stamp = (stamp, supplement_stamp(root.parent/'oil_supplements'))
    with LOCK:
        cached=_CACHE.get(str(root))
        if not cached or cached[0]!=stamp:_CACHE[str(root)]=(stamp,build(root))
        return _CACHE[str(root)][1]

def period_coverage(rows,frequency=None):
    periods=sorted({r['period_end'] for r in rows})
    gaps=[];off_grid=[]
    # This describes the observed grid, not a certified release calendar.
    if frequency=='weekly' and len(periods)>1:
        days=[date.fromisoformat(p) for p in periods]
        weekday,count=Counter(d.weekday() for d in days).most_common(1)[0]
        if count/len(days)>=0.8:
            off_grid=[d.isoformat() for d in days if d.weekday()!=weekday]
            present=set(periods);day=days[0]+timedelta(days=(weekday-days[0].weekday())%7)
            while day<=days[-1]:
                if day.isoformat() not in present:gaps.append(day.isoformat())
                day+=timedelta(days=7)
    return dict(first_period=periods[0] if periods else None,last_period=periods[-1] if periods else None,
        unique_period_count=len(periods),unobserved_weekly_grid_dates=gaps,off_grid_weekly_dates=off_grid,
        calendar_note='Observed dates only. Weekly grid uses the dominant weekday; shifted dates and holidays can explain grid holes. No filling or zero substitution.')

def catalog(bundle=None):
    bundle=bundle or load();grouped=defaultdict(list)
    for row in bundle['rows']:grouped[row['indicator_id']].append(row)
    return dict(status='ok',version=VERSION,updated_at=bundle['source_updated_at'],language='en',
        indicators=[dict(x,versioned_observation_count=len(grouped[x['id']]),
            period_coverage=period_coverage(grouped[x['id']],x.get('frequency'))) for x in bundle['indicators']],
        documents=[x for x in bundle['documents'] if x['current']],
        time_fields=dict(period_end='Statistical observation date; never the availability time.',
          publisher_reported_at='Source-declared exact timestamp when provided; not proof of first release.',
          source_publish_date='Source-declared date only; exact time unknown.',first_observed_at='First local observation of this immutable source version.',
          available_at='Earliest verified local availability; cannot be backdated to the statistical period.',version_captured_at='Immutable source capture timestamp.'),
        limitations=['Historical original releases are not certified.','Unknown scope, missing data and unverified candidates remain explicit.'])

def resolve(indicator,bundle):
    if not isinstance(indicator,str):raise ValueError('indicator_required')
    indicator=ALIASES.get(indicator,indicator)
    matches=[x for x in bundle['indicators'] if indicator.casefold() in [x['id'].casefold(),x['name'].casefold()]]
    if not matches and __import__('re').fullmatch(r'(?:CL[A-Z]\d{2}\.NYMEX|SC\d{4}\.INE|BRN\d{6}\.ICE)_(?:official_)?settlements',indicator):
        family='WTI' if indicator.startswith('CL') else 'SC' if indicator.startswith('SC') else 'Brent'
        return dict(id=indicator,name=indicator.replace('_',' '),family=family,unit='CNY/barrel' if family=='SC' else 'USD/barrel',frequency='daily',coverage='missing',scope='No archived exact-month observations; never substitute a continuous or different month.')
    if len(matches)!=1:raise ValueError('unknown_or_ambiguous_indicator')
    return matches[0]

def select(bundle,indicator,start,end):
    spec=resolve(indicator,bundle)
    return spec,[r for r in bundle['rows'] if r['indicator_id']==spec['id'] and start<=r['period_end']<=end]

def preview(indicator,start='1900-01-01',end='9999-12-31',limit=1000,*,offset=None,contract=''):
    date.fromisoformat(start);date.fromisoformat(end)
    if start>end or not 1<=limit<=1000 or offset is not None and not 0<=offset<=100000:
        raise ValueError('invalid_interval_or_pagination')
    spec,rows=select(load(),indicator,start,end);latest={}
    for row in rows:
        key=(row['period_end'],canonical(row['dimensions']))
        if key not in latest or timestamp(row['available_at'])>timestamp(latest[key]['available_at']):latest[key]=row
    values=sorted(latest.values(),key=lambda x:(x['period_end'],canonical(x['dimensions'])))
    contracts=sorted({r.get('contract') or r.get('dimensions',{}).get('contract') for r in values
                      if r.get('contract') or r.get('dimensions',{}).get('contract')})
    if contract:
        values=[r for r in values if (r.get('contract') or r.get('dimensions',{}).get('contract'))==contract]
    return dict(status='ok',indicator=spec,rows=values[-limit:] if offset is None else values[offset:offset+limit],total=len(values),
        limit=limit,offset=max(0,len(values)-limit) if offset is None else offset,contracts=contracts,contract=contract,
        field_coverage={key:dict(present=sum(r.get(key) is not None for r in values),missing=sum(r.get(key) is None for r in values))
                        for key in spec.get('output_fields',[]) if key not in {'field_units','missing_fields'}},
        period_coverage=period_coverage(values,spec.get('frequency')),view='current_archive',
        historical_time_gate_applied=False,time_note='Archive preview. Model-facing searches independently enforce the frozen as-of cutoff.')
