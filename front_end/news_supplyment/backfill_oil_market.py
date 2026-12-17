"""Install documented NeoData open/settlement records without mixing contract views.

The base and opening-table manifests initially reference the same WTI capture.
The opening-table reference is retained; the base slot holds this additive
source. Publication dates follow the already adopted v7 source-EOD policy.
"""
import argparse
from collections import Counter
from datetime import date,datetime,timezone
from decimal import Decimal,InvalidOperation
import hashlib
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

from front_end.indicator_archive import write_json
from front_end.oil_gap_supplements import ROOT
from .backfill_oil_gaps import save_dataset

MONTHS='FGHJKMNQUVXZ'
SOURCE='NeoData NYMEX daily bars; explicitly identified main or named-month view'
DATASET='oil_wti_monthly_market'


def unpack(receipt):
    result=receipt['response']
    if result.get('isError'):raise ValueError('neodata_tool_error')
    payload=result.get('structuredContent')
    if not payload:
        payload=next(json.loads(part['text']) for part in result['content'] if part.get('type')=='text')
    if payload.get('status')!='success' or not isinstance(payload.get('result'),list):
        raise ValueError('neodata_market_response_invalid')
    return payload['result']


def number(value):
    try:result=Decimal(str(value))
    except (InvalidOperation,TypeError):raise ValueError('invalid_market_value') from None
    if isinstance(value,bool) or not result.is_finite():raise ValueError('invalid_market_value')
    return str(result)


def normalized_contract(value):
    match=re.fullmatch(r'CL([FGHJKMNQUVXZ])(\d{2})\.NYM',value or '')
    if not match:raise ValueError('unverified_wti_month_code')
    return value.replace('.NYM','.NYMEX'),'20'+match[2]+'-'+str(MONTHS.index(match[1])+1).zfill(2)


def publication(day):
    """User-adopted date-only rule; this is not first-release certification."""
    local=datetime.fromisoformat(day+'T23:59:59').replace(tzinfo=ZoneInfo('America/New_York'))
    point=local.astimezone(ZoneInfo('Asia/Shanghai'))
    return dict(published_at=point.isoformat(),published_at_is_imputed=True,published_at_estimated=True,
        published_at_is_sentinel=False,publication_policy_version=7,
        publication_time_kind='user_date_end_of_day_imputation',publication_date=point.date().isoformat(),
        publication_time=point.strftime('%H:%M:%S'),publication_timezone='Asia/Shanghai',publication_utc_offset='+08:00',
        publication_clock_date=point.date().isoformat(),publication_time_day_offset=0,
        publication_time_rule_id='user_source_date_235959',
        publication_source_clock=dict(date=day,clock_date=day,time='23:59:59',timezone='America/New_York',
            source_local_datetime=local.isoformat(),timezone_attribution_estimated=False,
            timezone_resolution_profile='NeoData NYMEX contract_detail.time_zone=美东时间'))


def normalize(receipt,ref,start='2026-01-01',end='2026-12-11'):
    arguments=receipt['arguments']
    if receipt['tool']!='get_futures_quote_entry' or arguments.get('kline_type')!='day':
        raise ValueError('unsupported_market_source')
    seen=set();records=[]
    for item in unpack(receipt):
        if item.get('error'):continue
        code=item['code'];main=code=='CL.NYM'
        if main:
            # In the documented "真实" response the K-line is main, while
            # contract_list is the current listed-month panel. Never ingest it
            # as historical daily observations.
            if arguments.get('contract_kind')!='真实' or item.get('contract_detail',{}).get('time_zone')!='美东时间':
                raise ValueError('main_daily_clock_or_semantics_unverified')
        else:normalized_contract(code)
        for row in item.get('kline_list') or []:
            day=row['trade_date'];date.fromisoformat(day)
            if not start<=day<=end:continue
            # Exclude live/holiday fallback bars lacking the daily settlement
            # or the actual underlying month; never replace it with close.
            if row.get('open') is None or row.get('settle_price') is None or not row.get('contract_code'):continue
            contract,month=normalized_contract(row['contract_code'])
            if not main and row['contract_code']!=code:raise ValueError('named_month_response_mismatch')
            key=(code,day)
            if key in seen:raise ValueError('duplicate_market_day')
            seen.add(key)
            opened,settled=number(row['open']),number(row['settle_price'])
            dimensions=(dict(contract='CL.NYM',contract_kind='main_continuous_unadjusted',
                underlying_contract=contract,underlying_delivery_month=month) if main else dict(contract=contract))
            records.append(dict(date=day,contract=None if main else contract,
                delivery_month=None if main else month,dimensions=dimensions,
                open=opened,settlement=settled,value=settled,factor_fields=['open','settlement'],
                field_units=dict(open='USD/barrel',settlement='USD/barrel'),
                lineage_provider=SOURCE,source_url=ref['url'],lineage_capture=ref['path'],lineage_sha256=ref['sha256'],
                record_origin='NeoData kline_list open and settle_price; '+('main daily series, unadjusted across rolls, underlying month retained; not a fixed-month substitute.' if main else 'explicit named monthly contract; contract_detail expiry metadata is not imported.'),
                session_semantics_verified=False,settlement_semantics_verified=True,official_exchange_original=False,
                historical_first_release_verified=False,original_release_version_verified=False,
                **publication(day)))
    return records


def install(directory,root=ROOT):
    directory=Path(directory);root=Path(root)
    base_path=root/'manifest.json';extension_path=root/'opening_table_extension.json'
    base=json.loads(base_path.read_text());extension=json.loads(extension_path.read_text())
    previous=base['datasets'][DATASET];older=extension['datasets'][DATASET]
    # An unrelated newer source must not be displaced by a repeat invocation.
    if (previous.get('file'),previous.get('sha256'))!=(older.get('file'),older.get('sha256')) and previous.get('backfill_batch')!='neodata-market-20261211':
        raise ValueError('base_slot_contains_unpreserved_source')
    # Verify the retained source before preparing or activating replacements.
    if hashlib.sha256((root/older['file']).read_bytes()).hexdigest()!=older['sha256']:
        raise ValueError('retained_capture_hash_mismatch')
    output=root/'extensions/20261211_neodata_market';sources=output/'sources';sources.mkdir(parents=True,exist_ok=True)
    lineage=[];records=[];receipts=[]
    for name in ['wti_main_real_2026.json','wti_v_short.json']:
        raw=(directory/name).read_bytes();receipt=json.loads(raw);fingerprint=hashlib.sha256(raw).hexdigest()
        path=sources/(fingerprint+'.json')
        if not path.exists():path.write_bytes(raw)
        ref=dict(path=str(path.resolve()),sha256=fingerprint,url='https://neodata.tencent.com/proxy/mcp',
            tool=receipt['tool'],arguments=receipt['arguments'],source_url='https://neodata.tencent.com/proxy/mcp')
        records+=normalize(receipt,ref);lineage.append(ref);receipts.append(receipt)
    if not records:raise ValueError('no_verified_market_records')
    capture=max(receipt['captured_at'] for receipt in receipts)
    gaps=['Main CL.NYM is an unadjusted, explicitly labelled view, not a substitute for a non-main monthly contract.',
        'NeoData separately queried CLX26.NYM and CLZ26.NYM return no historical rows; their full named-month settlement panels remain missing.',
        'Latest main daily settlement in this response is 2026-12-09; 2026-12-10 main settlement and a direct Wind CL.NYM response are not included.',
        'Publication dates follow the existing v7 New York end-of-day imputation rule; historical first-release vintage is not certified.']
    entry=save_dataset(DATASET,records,capture,gaps,lineage,root=root)
    scope='WTI named-month and explicitly labelled main daily views. Main rows retain contract=CL.NYM and underlying_contract dimensions; never splice them into fixed-month history.'
    entry.update(source=SOURCE,scope=scope,backfill_batch='neodata-market-20261211')
    # Keep immutable source and pre-activation metadata available for audit.
    for name,data in [('previous-manifest.json',base),('previous-opening-table-extension.json',extension)]:
        path=output/name
        if not path.exists():write_json(path,data)
    base['datasets'][DATASET]=entry;base['updated_at']=datetime.now(timezone.utc).isoformat()
    # The older capture remains unchanged, while its display metadata describes
    # the combined views returned by the reader.
    extension['datasets'][DATASET]=dict(older,scope=scope,gaps=gaps)
    write_json(base_path,base);write_json(extension_path,extension)
    counts=Counter('main' if r['dimensions'].get('contract_kind') else 'named_month' for r in records)
    receipt=dict(status='installed',dataset=DATASET,records=len(records),counts=dict(counts),
        added_factor_fields=['wti_open','wti_settlement'],old_capture_retained=older['file'],
        source_capture=entry['file'],source_sha256=entry['sha256'],date_start=min(r['date'] for r in records),
        date_end=max(r['date'] for r in records),scope=scope,gaps=gaps,
        named_month_dates=sorted({r['date'] for r in records if not r['dimensions'].get('contract_kind')}))
    write_json(output/'installation-receipt.json',receipt)
    return receipt


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--input',type=Path,required=True)
    parser.add_argument('--root',type=Path,default=ROOT)
    args=parser.parse_args();print(json.dumps(install(args.input,args.root),ensure_ascii=False))
