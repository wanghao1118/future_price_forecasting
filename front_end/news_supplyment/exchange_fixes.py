"""Verified settlements from published exchange files and checked historical reports."""
import csv
from datetime import date, datetime, timedelta
from decimal import Decimal
import io
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlparse
import zipfile

ICE_SPEC = 'https://www.ice.com/publicdocs/clear_europe/circulars/C12055_attach1.pdf'


def parse_ice_final_zip(raw, expected_day):
    """Read the documented CSV hierarchy; Record 60 prices are integer ticks."""
    archive = zipfile.ZipFile(io.BytesIO(raw))
    members = archive.infolist()
    if len(members) != 1 or not re.fullmatch(r'IPE\d{4}F\.csv', members[0].filename, re.I):
        raise ValueError('ice_final_zip_member_identity_invalid')
    if members[0].file_size > 128*1024*1024:
        raise ValueError('ice_final_uncompressed_size_exceeded')
    business_day = expected_day.strftime('%Y%m%d')
    header_seen, exchange_seen, active, group, expiry, denominator = False, False, False, None, None, None
    records = {}
    with io.TextIOWrapper(archive.open(members[0]), encoding='utf-8-sig') as stream:
        for count, row in enumerate(csv.reader(stream), 1):
            if count > 2000000:
                raise ValueError('ice_final_row_limit_exceeded')
            if not row:
                continue
            kind = row[0]
            if count == 1:
                if len(row)<5 or row[:3]!=['10','R','5'] or row[3]!=business_day or row[4]!='F':
                    raise ValueError('ice_not_expected_final_business_date')
                header_seen = True
            elif kind == '20':
                exchange_seen = row[1:4] == ['I','IPE','F']
                if not exchange_seen:
                    raise ValueError('ice_wrong_exchange_group')
            elif kind == '30':
                group = row[1]
                active = False; expiry = None
                if group == 'BRN' and (len(row)<6 or row[2]!='Brent Crude Future' or row[4:6]!=['IPE','USD']):
                    raise ValueError('ice_brent_group_identity_changed')
            elif kind == '40':
                active = group=='BRN' and row[1:3]==['B','F']
                expiry = None
                if active:
                    if not exchange_seen or len(row)<13 or row[3]!='B-Brent Crude Future' or row[4]!='USD':
                        raise ValueError('ice_brent_contract_identity_changed')
                    denominator = Decimal(row[5])
                    if denominator != 100 or Decimal(row[6])!=1 or Decimal(row[7])!=10:
                        raise ValueError('ice_brent_tick_specification_changed')
            elif kind == '50' and active:
                if len(row)<7 or not re.fullmatch(r'\d{6}00',row[1]) or row[1]!=row[6]:
                    raise ValueError('ice_brent_month_expiry_invalid')
                parsed = datetime.strptime(row[1][:6],'%Y%m').date()
                expiry = parsed.strftime('%Y-%m')
            elif kind == '60' and active:
                if not expiry or len(row)<5 or row[1:4]!=['0','F','1'] or not re.fullmatch(r'-?\d+',row[4]):
                    raise ValueError('ice_brent_settlement_record_invalid')
                if expiry in records:
                    raise ValueError('ice_duplicate_brent_expiry')
                records[expiry] = dict(contract='BRN'+expiry.replace('-','')+'.ICE', delivery_month=expiry,
                    trading_day=expected_day.isoformat(), settlement=str(Decimal(row[4])/denominator),
                    unit='USD_per_barrel', settlement_ticks=row[4], tick_denominator=str(denominator),
                    source_field='CSV record 60, Settlement Price / record 40, Tick Denominator',
                    source_contract_code='B',source_combined_commodity='BRN',source_final_status='F')
    # Reading to EOF also validates the ZIP member CRC.
    if not header_seen or not exchange_seen or not records:
        raise ValueError('ice_no_verified_brent_settlements')
    return records


def cached_final_zip(api, url):
    directory = api.ROOT/'_state/exchange_cache'; directory.mkdir(exist_ok=True)
    key = api.sha(url); meta_path = directory/(key+'.json')
    previous = json.loads(meta_path.read_text()) if meta_path.exists() else None
    if previous:
        _,headers = api.transport(url,method='HEAD')
        old_headers = previous['headers']
        unchanged = (headers['ETag']==old_headers.get('ETag') if headers.get('ETag')
                     else bool(headers.get('Last-Modified') and headers['Last-Modified']==old_headers.get('Last-Modified')))
        path = directory/previous['file']
        if unchanged and path.exists():
            raw = path.read_bytes()
            if api.sha(raw)==previous['sha256']:
                return dict(url=url,body=raw,headers=old_headers)
    raw = api.http(url,max_bytes=32*1024*1024)
    digest = api.sha(raw['body']); filename = digest+'.zip'; path=directory/filename
    if not path.exists():
        path.write_bytes(raw['body']);path.chmod(0o600)
    api.atomic_json(meta_path,dict(file=filename,sha256=digest,headers=raw['headers']))
    return raw


def collect_ice_official(job,api):
    current = datetime.now(api.ZoneInfo('Europe/London')).date()
    month_starts = [current.replace(day=1),(current.replace(day=1)-timedelta(days=1)).replace(day=1)]
    choices, raw_lists = {}, []
    for month in month_starts:
        url='https://www.ice.com/api/irm-files/iceu/list'
        raw,headers=api.transport(url,method='POST',headers={'Content-Type':'application/json'},
                                 body=json.dumps({'month':str(month.month),'year':str(month.year)}))
        raw_lists.append(dict(url=url,body=raw,headers=headers,arguments={'month':month.month,'year':month.year}))
        data=json.loads(raw)
        if not isinstance(data.get('rows'),list):
            raise ValueError('ice_final_file_listing_invalid')
        for row in data['rows']:
            day=date.fromisoformat(row['date'])
            if day>=current:
                continue
            candidates=[x for x in row.get('CSV',[]) if x.get('description')=='Final' and x.get('url')]
            if not candidates:
                continue
            if len(candidates)!=1:
                raise ValueError('ice_multiple_final_csv_links')
            url=urljoin('https://www.ice.com',candidates[0]['url'])
            parsed=urlparse(url)
            pattern=f'/publicdocs/irm_files/iceu/{day.year}/{day.month:02}/IPE{day:%m%d}F.CSV.zip'
            if parsed.scheme!='https' or parsed.hostname!='www.ice.com' or parsed.path!=pattern:
                raise ValueError('ice_unexpected_final_file_url')
            choices[day]=url
    by_month,raws,days={},list(raw_lists),[]
    for day,url in sorted(choices.items(),reverse=True):
        raw=cached_final_zip(api,url)
        values=parse_ice_final_zip(raw['body'],day)
        raws.append(raw);days.append(day.isoformat())
        for month,row in values.items():
            by_month.setdefault(month,[]).append(row)
        if len(days)==6:
            break
    if len(days)!=6:
        raise ValueError('ice_fewer_than_six_final_business_dates')
    output=[]
    for month,rows in sorted(by_month.items()):
        rows.sort(key=lambda row:row['trading_day'])
        code=rows[0]['contract']
        output.append(api.artifact(job,code+'_official_settlements',job['folder'],rows[0]['trading_day']+'_to_'+rows[-1]['trading_day'],
            {'contract':code,'delivery_month':month,'records':rows,'observation_count':len(rows),
             'six_observations_available':len(rows)==6,'continuous_contract':False,
             'settlement_semantics_verified':True,'observed_final_business_dates':sorted(days),
             'source_type':'ICE_Clear_Europe_Final_SPAN_CSV','schema_reference':ICE_SPEC,
             'historical_original_release_verified':False,'host_contract_selected':False},raws))
    near,far=job['fixed_pair']
    if near not in by_month or far not in by_month:
        raise ValueError('ice_official_fixed_pair_missing_no_auto_roll')
    near_rows=[dict(row,historical_price=row['settlement']) for row in by_month[near]]
    far_rows=[dict(row,historical_price=row['settlement']) for row in by_month[far]]
    pairs=api.fixed_ice_spread(near_rows,far_rows,near,far)
    if len(pairs)!=6:
        raise ValueError('ice_official_fixed_pair_window_incomplete')
    output.append(api.artifact(job,'BRN'+near.replace('-','')+'_'+far.replace('-','')+'_official_settlement_spread',
        'ICE固定月份正式结算月差',pairs[0]['trading_day']+'_to_'+pairs[-1]['trading_day'],
        {'fixed_pair':[near,far],'records':pairs,'formula':'near official settlement minus far official settlement',
         'settlement_semantics_verified':True,'six_observations_available':True,'automatic_roll':False,
         'change_over_five_observed_intervals':str(api.number(pairs[-1]['near_minus_far'])-api.number(pairs[0]['near_minus_far'])),
         'schema_reference':ICE_SPEC},raws))
    return output


def verified_wti_backfills(job,official_reports,api):
    """A quoted settlement is accepted only after exact-date/month and CME delta checks."""
    output,raws=[],[]
    for seed in job.get('verified_news_backfills',[]):
        anchor=official_reports.get(seed['next_official_day'])
        if anchor is None:
            continue
        if date.fromisoformat(seed['next_official_day'])-timedelta(days=1)!=date.fromisoformat(seed['trading_day']):
            raise ValueError('wti_backfill_anchor_not_next_calendar_day')
        raw=api.http(seed['url'])
        parser=api.PublicArticleParser();parser.feed(raw['body'].decode('utf-8'))
        articles=[x for x in parser.json_ld if isinstance(x,dict) and x.get('@type')=='NewsArticle']
        if len(articles)!=1:
            raise ValueError('wti_backfill_article_identity_ambiguous')
        article=articles[0]
        if article.get('publisher',{}).get('name')!='FinancialJuice' or not article.get('datePublished','').startswith(seed['trading_day']+'T'):
            raise ValueError('wti_backfill_publisher_or_date_mismatch')
        match=re.fullmatch(r'NYMEX WTI crude ([A-Za-z]+)\.? futures settle at \$(\d+\.\d+) a barrel, up \$(\d+\.\d+), [\d.]+%',article.get('headline',''))
        if not match or match[1].upper() not in api.MONTHS:
            raise ValueError('wti_backfill_not_an_actual_settlement_headline')
        label=match[1].upper()+' '+seed['contract'][3:5]
        month=api.MONTHS[match[1].upper()]
        if seed['contract']!='CL'+api.MONTH_CODES[month-1]+seed['contract'][3:5]+'.NYMEX':
            raise ValueError('wti_backfill_month_contract_mismatch')
        report=json.loads(anchor['body'])
        api.parse_cme_settlements(report,date.fromisoformat(seed['next_official_day']))
        rows=[row for row in report['settlements'] if row['month']==label]
        price=api.number(match[2])
        if len(rows)!=1 or api.number(rows[0]['settle'])-api.number(rows[0]['change'])!=price:
            raise ValueError('wti_backfill_cme_prior_settlement_check_failed')
        year=2000+int(seed['contract'][3:5])
        output.append(dict(contract=seed['contract'],delivery_month=f'{year:04}-{month:02}',
            trading_day=seed['trading_day'],settlement=str(price),unit='USD_per_barrel',
            price_field='reported_NYMEX_settlement',record_origin='FinancialJuice_crosschecked_to_CME',
            publisher_reported_at=article['datePublished'],first_observed_at=api.now(),
            source_url=seed['url'],crosscheck_day=seed['next_official_day'],
            crosscheck_formula='next CME Final settle minus its reported change equals quoted prior settlement',
            contract_year_verified_against_CME_month_label=True))
        raws.append(raw)
    return output,raws
