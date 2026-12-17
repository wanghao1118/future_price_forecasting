"""Collect exact-day CL month panels, retaining provider receipts and nulls.

Run from the repository root with python3 -m front_end.news_supplyment.backfill_cl_year.
The root's contract_list is an as-of panel, not a historical series. Every
accepted panel row must match the single day requested. The separate unadjusted
main bar is attributable only to its explicitly reported underlying month.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re

from front_end.neodata import NeoDataClient
from .backfill_oil_market import normalized_contract, number, publication, unpack

FIELDS = {'open': 'open', 'high': 'high', 'low': 'low', 'close': 'close', 'settlement': 'settle_price'}
SOURCE = 'NeoData exact-day NYMEX CL named-month panel'
URL = 'https://neodata.tencent.com/proxy/mcp'


def dates(start, end):
    day = date.fromisoformat(start)
    while day <= date.fromisoformat(end):
        if day.weekday() < 5:
            yield day.isoformat()
        day += timedelta(days=1)


def collect(directory, start, end, workers=3):
    directory = Path(directory); directory.mkdir(parents=True, exist_ok=True)

    def fetch(day):
        path = directory / (day + '.json')
        if path.exists():
            receipt = json.loads(path.read_text())
        else:
            client = NeoDataClient(timeout=60)
            client._rpc('initialize', {'protocolVersion': '2025-03-26', 'capabilities': {},
                'clientInfo': {'name': 'cl-year-backfill', 'version': '1.0'}})
            client._rpc('notifications/initialized', {}, notification=True)
            args = dict(codes='CL.NYM', contract_kind='真实', kline_type='day',
                start_date=day.replace('-', ''), end_date=day.replace('-', ''), limit=1000)
            response = client._rpc('tools/call', {'name': 'get_futures_quote_entry', 'arguments': args})
            receipt = dict(tool='get_futures_quote_entry', arguments=args,
                captured_at=datetime.now(timezone.utc).isoformat(), response=response)
            path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2))
        items = unpack(receipt)
        rows = [r for item in items for r in item.get('contract_list') or []]
        return dict(day=day, exact_rows=sum(r.get('trade_date') == day for r in rows),
            returned_dates=sorted({r.get('trade_date', '') for r in rows}))

    results=[]; failures=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        jobs={pool.submit(fetch, day): day for day in dates(start, end)}
        for job in as_completed(jobs):
            try: results.append(job.result())
            except Exception as exc:
                failures.append(dict(day=jobs[job], error=type(exc).__name__))
            if (len(results)+len(failures)) % 20 == 0:
                print(json.dumps(dict(completed=len(results), failures=len(failures)), ensure_ascii=False), flush=True)
    report=dict(start=start, end=end, results=sorted(results, key=lambda r:r['day']), failures=failures)
    (directory.parent/'collection-summary.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
    return report


def normalize(receipt, ref):
    args = receipt['arguments']
    if receipt['tool'] != 'get_futures_quote_entry' or args.get('kline_type') != 'day' or args.get('contract_kind') != '真实':
        raise ValueError('unsupported_cl_panel_source')
    if args.get('start_date') != args.get('end_date'):
        raise ValueError('panel_requires_one_exact_day')
    day=datetime.strptime(args['start_date'], '%Y%m%d').date().isoformat()
    rows=[]; panel_keys=set(); stats=dict(date=day, fallback_rows=0, panel_rows=0, attributed_main_rows=0)
    for item in unpack(receipt):
        if item.get('code') != 'CL.NYM' or item.get('error'): continue
        if item.get('contract_detail', {}).get('time_zone') != '美东时间':
            raise ValueError('cl_panel_timezone_unverified')
        for origin, source_rows in [('named_month_panel', item.get('contract_list') or []),
                                    ('explicit_underlying_of_unadjusted_main', item.get('kline_list') or [])]:
            for raw in source_rows:
                if raw.get('trade_date') != day:
                    stats['fallback_rows'] += 1
                    continue
                contract, month=normalized_contract(raw.get('contract_code'))
                key=(contract, day)
                if key in panel_keys:
                    if origin == 'named_month_panel': raise ValueError('duplicate_cl_panel_contract_day')
                    previous=next(r for r in rows if r['contract']==contract)
                    for field, source_field in FIELDS.items():
                        value=raw.get(source_field)
                        if value is not None and previous[field] is not None and number(value) != previous[field]:
                            raise ValueError('main_underlying_panel_price_mismatch')
                    continue
                values={field: number(raw[source_field]) if raw.get(source_field) is not None else None
                        for field, source_field in FIELDS.items()}
                if all(value is None for value in values.values()): continue
                ohlc=[values[f] for f in ['open','high','low','close']]
                if all(v is not None for v in ohlc):
                    from decimal import Decimal
                    o,h,l,c=map(Decimal, ohlc)
                    if l>h or not l<=o<=h or not l<=c<=h:
                        raise ValueError('invalid_cl_ohlc_bounds')
                rows.append(dict(date=day, contract=contract, delivery_month=month,
                    dimensions=dict(contract=contract), **values, value=values['settlement'],
                    factor_fields=list(FIELDS), field_units={f:'USD/barrel' for f in FIELDS},
                    lineage_provider=SOURCE, source_url=URL, lineage_capture=ref['path'], lineage_sha256=ref['sha256'],
                    source_tool='get_futures_quote_entry', source_arguments=args,
                    record_origin=origin, underlying_contract_attribution=origin!='named_month_panel',
                    source_volume=raw.get('volume'), source_open_interest=raw.get('open_interest'),
                    session_semantics_verified=False, settlement_semantics_verified=True,
                    official_exchange_original=False, historical_first_release_verified=False,
                    original_release_version_verified=False,
                    missing_fields=[f for f,v in values.items() if v is None], **publication(day)))
                panel_keys.add(key)
                stats['panel_rows' if origin=='named_month_panel' else 'attributed_main_rows'] += 1
    return rows, stats


def prepare(directory, output):
    directory=Path(directory); output=Path(output); output.mkdir(parents=True, exist_ok=True)
    records=[]; stats=[]; refs=[]; clocks=[]
    for path in sorted(directory.glob('2026-*.json')):
        raw=path.read_bytes(); receipt=json.loads(raw); sha=hashlib.sha256(raw).hexdigest()
        ref=dict(path=str(path.resolve()),sha256=sha,url=URL,tool=receipt['tool'],arguments=receipt['arguments'])
        rows,stat=normalize(receipt,ref)
        records.extend(rows); stats.append(stat); refs.append(ref); clocks.append(receipt['captured_at'])
    result=dict(records=records, daily_stats=stats, lineage=refs, captured_at=max(clocks))
    (output/'normalized.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    return result


def bulletin_rows(path):
    """Read only the CL section in the archived official web PDF extraction.

    This source has no closing column. Bid/ask qualified high/low cells are
    retained as evidence, never admitted as traded high/low prices.
    """
    from .backfill_oil_market import MONTHS
    path=Path(path); raw=path.read_bytes(); text=raw.decode()
    url='https://www.cmegroup.com/daily_bulletin/current/Section61_Energy_Futures_Products.pdf'
    if url not in text or 'Fri, Dec 11, 2026' not in text or 'FINAL' not in text:
        raise ValueError('unexpected_official_cl_bulletin')
    section=text.split('CL FUT NYMEX CRUDE OIL (PHYSICAL)',1)[1].split('TOTAL CL FUT',1)[0]
    # FINAL is published the next business day, not on its trade date. For
    # Friday December 11 that is Monday December 14. Apply the adopted EOD
    # policy to that source-local release date; this is a conservative estimate.
    from zoneinfo import ZoneInfo
    local=datetime(2026,12,14,23,59,59,tzinfo=ZoneInfo('America/Chicago'))
    point=local.astimezone(ZoneInfo('Asia/Shanghai'));clock=publication('2026-12-14')
    clock.update(published_at=point.isoformat(),publication_date=point.date().isoformat(),
        publication_time=point.strftime('%H:%M:%S'),publication_clock_date=point.date().isoformat(),
        publication_time_kind='cme_final_bulletin_next_business_date_end_of_day_imputation',
        publication_source_clock=dict(date='2026-12-14',clock_date='2026-12-14',time='23:59:59',
            timezone='America/Chicago',source_local_datetime=local.isoformat(),timezone_attribution_estimated=False,
            timezone_resolution_profile='CME FINAL bulletin next-business-day schedule; conservative date EOD, exact posting unverified'))
    records=[]; months=['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC']
    for line in section.splitlines():
        line=re.sub(r'^L\d+@P\d+:\s*','',line).strip()
        match=re.fullmatch(r'([A-Z]{3})(\d{2})\s+(\S+)\s+(.+?)\s+(\d+\.\d+)\s+[+-]\s+\d+\.\d+\s+.*',line)
        if not match:continue
        month,year,opened,range_cell,settled=match.groups(); index=months.index(month)
        opened=opened if re.fullmatch(r'\d+\.\d+',opened) else None
        high=low=None
        if '/' in range_cell:
            high_cell,low_cell=map(str.strip,range_cell.split('/'))
            high=high_cell if re.fullmatch(r'\d+\.\d+',high_cell) else None
            low=low_cell if re.fullmatch(r'\d+\.\d+',low_cell) else None
        values=dict(open=opened,high=high,low=low,settlement=settled)
        records.append(dict(date='2026-12-11',contract='CL'+MONTHS[index]+year+'.NYMEX',
            delivery_month='20'+year+'-'+str(index+1).zfill(2),**values,value=settled,
            factor_fields=list(values),field_units={f:'USD/barrel' for f in values},
            lineage_provider='CME Group official FINAL daily bulletin PG61',source_url=url,
            lineage_capture=str(path.resolve()),lineage_sha256=hashlib.sha256(raw).hexdigest(),
            record_origin='Official CL FUT bulletin; Globex open/high/low, separate settlement; no close column. '
                +'Bid/ask qualifiers excluded from trade prices. Original row: '+line,
            official_exchange_original=True,session_semantics_verified=True,settlement_semantics_verified=True,
            historical_first_release_verified=False,original_release_version_verified=False,
            missing_fields=[f for f,v in values.items() if v is None], **clock))
    if len(records)!=67:raise ValueError('unexpected_official_cl_bulletin_row_count')
    return records


def register_publications(rows, entry, factor_root, batch, *, publication_rule='existing v7 New York source-date end-of-day imputation'):
    """Add exact source/value identities without changing any prior label."""
    from copy import deepcopy
    import gzip
    import shutil
    from front_end.factor_publications import POLICY, PUBLIC_FIELDS, PublicationTimes, identity
    from front_end.factor_store import plan, project_oil
    from front_end.oil_gap_supplements import SPECS
    from front_end.indicator_archive import canonical, digest, write_json
    dataset='oil_wti_monthly_market'
    directory=Path(factor_root)/'_metadata/publication_times'; path=directory/'index.json'
    before=path.read_bytes() if path.exists() else None
    current=json.loads(before) if before else dict(version=1,policy=POLICY,publication_policy_version=7,
        factors={},counts={},publication_input_sha256={},source_augmentations={})
    if current.get('source_augmentations',{}).get(batch,{}).get('source_hash')==entry['sha256']:
        return dict(changed=False,version_id=current['version_id'])
    version=digest(dict(previous_registry=digest(current),batch=batch,source_hash=entry['sha256']))[:24]
    generation=directory/'versions'/version;evidence=generation/'evidence';evidence.mkdir(parents=True,exist_ok=True)
    if current.get('evidence_directory'):
        # Immutable evidence is large. Link unchanged files across generations.
        # Files rewritten below must always be independent of the prior version.
        import os
        def copy_evidence(src, dst):
            if Path(src).name not in {'wti_'+field+'.jsonl.gz' for field in FIELDS}:
                if Path(dst).exists() and os.path.samefile(src, dst):
                    return dst
                if not Path(dst).exists():
                    try:
                        os.link(src, dst)
                        return dst
                    except OSError:
                        pass
            return shutil.copy2(src, dst)
        shutil.copytree(directory/current['evidence_directory'],evidence,dirs_exist_ok=True,
                        copy_function=copy_evidence)
    manifest=deepcopy(current);manifest.update(version_id=version,evidence_directory=str(evidence.relative_to(directory)),
        imported_at=datetime.now(timezone.utc).isoformat())
    definitions=plan([SPECS[dataset]]); added=0; factor_counts={}
    for field in FIELDS:
        identifier='wti_'+field; definition=definitions[identifier]
        binding=next(b for b in definition['source_bindings'] if b['indicator_id']==dataset)
        previous=current.get('factors',{}).get(identifier); entries={}; evidence_rows=[]
        if previous:
            raw=gzip.decompress((directory/previous['file']).read_bytes())
            if hashlib.sha256(raw).hexdigest()!=previous['sha256']:raise ValueError('previous_cl_publication_hash_mismatch')
            entries=json.loads(raw)['entries']
        existing=evidence/'factors'/(identifier+'.jsonl.gz')
        if existing.exists():evidence_rows=[json.loads(line) for line in gzip.decompress(existing.read_bytes()).decode().splitlines() if line]
        count=0
        for original in rows:
            if original.get(field) is None or field not in original['factor_fields']:continue
            source=dict(original,indicator_id=dataset,period_end=original['date'],unit='USD/barrel',
                source=original['lineage_provider'],source_version_sha256=entry['sha256'])
            normalized=project_oil(source,definition,binding);key=identity(identifier,normalized)
            if key in entries:continue
            clock={k:original[k] for k in PUBLIC_FIELDS if k in original}
            record_id=digest(dict(factor_id=identifier,source_version=entry['sha256'],date=original['date'],contract=original['contract']))
            entries[key]=dict(semantic_key=identity(identifier,normalized,False),metadata=clock,source_record_ids=[record_id])
            evidence_rows.append(dict(record_id=record_id,factor_id=identifier,observation_date=original['date'],
                contract=original['contract'],value=original[field],metadata=clock,
                source_url=original['source_url'],lineage_capture=original['lineage_capture'],lineage_sha256=original['lineage_sha256'],
                official_exchange_original=original['official_exchange_original'],record_origin=original['record_origin'],
                historical_first_release_verified=False))
            count+=1
        body=canonical(dict(version=1,factor_id=identifier,entries=entries)).encode()
        target=generation/'factors'/(identifier+'.json.gz');target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(gzip.compress(body,compresslevel=1,mtime=0))
        manifest['factors'][identifier]=dict(file=str(target.relative_to(directory)),sha256=hashlib.sha256(body).hexdigest(),
            input_records=len(entries),unique_source_records=len(entries))
        target=evidence/'factors'/(identifier+'.jsonl.gz');target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(gzip.compress(('\n'.join(canonical(r) for r in evidence_rows)+'\n').encode(),compresslevel=1,mtime=0))
        manifest.setdefault('publication_input_sha256',{})[identifier]=hashlib.sha256(target.read_bytes()).hexdigest()
        added+=count;factor_counts[identifier]=count
    manifest.setdefault('source_augmentations',{})[batch]=dict(source_hash=entry['sha256'],factor_counts=factor_counts,
        historical_first_release_verified=False,publication_rule=publication_rule)
    for field in ['input_rows','unique_source_records']:
        if field in manifest.get('counts',{}):manifest['counts'][field]+=added
    manifest.setdefault('counts',{})[batch+'_records']=added
    candidate=PublicationTimes(factor_root,manifest)
    for field in FIELDS:candidate._factor('wti_'+field)
    if before is not None and path.read_bytes()!=before:raise ValueError('cl_publication_registry_changed_during_import')
    write_json(generation/'previous-registry.json',current);write_json(generation/'registry.json',manifest);write_json(path,manifest)
    return dict(changed=True,version_id=version,added_records=added,factor_counts=factor_counts)


def install(directory, root=None, factor_root=None):
    import shutil
    from collections import Counter
    from front_end.oil_gap_supplements import ROOT
    from front_end.paths import MACRO_FACTORS_ROOT
    from front_end.indicator_archive import write_json
    from .backfill_oil_gaps import save_dataset
    root=Path(root or ROOT);factor_root=Path(factor_root or MACRO_FACTORS_ROOT);directory=Path(directory)
    dataset='oil_wti_monthly_market';batch='cl-year-20261215'
    manifest_path=root/'manifest.json';before=manifest_path.read_bytes();manifest=json.loads(before)
    output=root/'extensions'/batch;sources=output/'sources';sources.mkdir(parents=True,exist_ok=True)
    records=[];refs=[];stats=[];clocks=[]
    for path in sorted((directory/'daily').glob('2026-*.json')):
        raw=path.read_bytes();receipt=json.loads(raw);sha=hashlib.sha256(raw).hexdigest();target=sources/(sha+'.json')
        if not target.exists():target.write_bytes(raw)
        ref=dict(path=str(target.resolve()),sha256=sha,url=URL,source_url=URL,tool=receipt['tool'],arguments=receipt['arguments'])
        rows,stat=normalize(receipt,ref);records.extend(rows);refs.append(ref);stats.append(stat);clocks.append(receipt['captured_at'])
    pdf=directory/'cme/official-bulletin-web-extract.txt'
    if pdf.exists():
        target=sources/(hashlib.sha256(pdf.read_bytes()).hexdigest()+'.txt')
        if not target.exists():shutil.copyfile(pdf,target)
        official=bulletin_rows(target);records.extend(official)
        refs.append(dict(path=str(target.resolve()),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
            source_url=official[0]['source_url'],retrieval_method='web PDF text extraction; direct PDF HTTP403'))
        schedule=directory/'cme/daily-bulletin-publication-schedule.txt'
        if not schedule.exists():raise ValueError('cme_publication_schedule_evidence_required')
        target=sources/(hashlib.sha256(schedule.read_bytes()).hexdigest()+'.txt')
        if not target.exists():shutil.copyfile(schedule,target)
        refs.append(dict(path=str(target.resolve()),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
            source_url='https://www.cmegroup.com/market-data/daily-bulletin.html'))
    if not records:raise ValueError('no_verified_cl_rows')
    gaps=['Exact-day panels return at most 100 months; omitted months are not assumed unavailable at the exchange.',
        'CLX/CLZ separate monthly queries are empty; only dates with explicit main-underlying attribution are added from that route.',
        'Null open/high/low remain null; close and settlement are kept as distinct provider fields.',
        'Latest NeoData trade date is '+max(r['date'] for r in records)+'; December 14/15 daily data are not returned yet.',
        'Most historical settlements are vendor data, not CME original files. Official bulletin rows retain separate source identity.',
        'Publication uses adopted v7 source-day New York end-of-day imputation, not certified first-release/vintage.']
    entry=save_dataset(dataset,records,max(clocks),gaps,refs,root=root)
    scope='Named CL monthly OHLC and settlement with exact contract, date and delivery month. CL.NYM main remains a distinct view. Unadjusted main bars are attributable only to the explicitly reported underlying month on that date. Preserve vendor versus exchange-original source identity.'
    field_gaps={f:list(gaps) for f in FIELDS}
    entry.update(source=SOURCE+'; CME official daily bulletin',backfill_batch=batch,scope=scope,field_gap_detail=field_gaps)
    registration=register_publications(records,entry,factor_root,batch)
    previous=manifest['datasets'][dataset]
    # Replace only an identical batch reference on repeats; retain every older
    # immutable capture and its original collection/publication timestamps.
    extra=[r for r in previous.get('additional_captures',[]) if r.get('backfill_batch')!=batch]
    previous['additional_captures']=[*extra,entry];previous.update(gaps=gaps,scope=scope,field_gap_detail=field_gaps)
    manifest['updated_at']=datetime.now(timezone.utc).isoformat()
    if manifest_path.read_bytes()!=before:raise ValueError('cl_source_manifest_changed_during_import')
    backup=output/'previous-manifest.json'
    if not backup.exists():backup.write_bytes(before)
    write_json(manifest_path,manifest)
    extension_path=root/'opening_table_extension.json'
    if extension_path.exists():
        extension=json.loads(extension_path.read_text());backup=output/'previous-opening-table-extension.json'
        if not backup.exists():write_json(backup,extension)
        if dataset in extension.get('datasets',{}):extension['datasets'][dataset].update(gaps=gaps,scope=scope,field_gap_detail=field_gaps)
        write_json(extension_path,extension)
    result=dict(status='installed',batch=batch,rows=len(records),contracts=len({r['contract'] for r in records}),
        days=len({r['date'] for r in records}),first_date=min(r['date'] for r in records),last_date=max(r['date'] for r in records),
        populated_fields={f:sum(r.get(f) is not None for r in records) for f in FIELDS},
        origins=dict(Counter(r['record_origin'] if not r['official_exchange_original'] else 'CME official bulletin' for r in records)),
        capture=entry,daily_stats=stats,publication_registration=registration,gaps=gaps)
    write_json(output/'installation-receipt.json',result)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('action', choices=['collect','prepare','install'])
    parser.add_argument('--directory',type=Path,required=True); parser.add_argument('--output',type=Path)
    parser.add_argument('--start',default='2026-01-01'); parser.add_argument('--end',default='2026-12-15')
    parser.add_argument('--workers',type=int,default=3); args=parser.parse_args()
    if args.action=='collect':
        result=collect(args.directory,args.start,args.end,args.workers)
        print(json.dumps(dict(completed=len(result['results']),failures=result['failures']),ensure_ascii=False))
    elif args.action=='prepare':
        result=prepare(args.directory,args.output or args.directory.parent)
        print(json.dumps(dict(records=len(result['records']),days=len(result['daily_stats'])),ensure_ascii=False))
    else:
        result=install(args.directory)
        print(json.dumps({k:v for k,v in result.items() if k not in ['daily_stats','capture']},ensure_ascii=False))
