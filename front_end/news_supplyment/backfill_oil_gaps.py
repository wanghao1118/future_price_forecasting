"""Install the approved seven Factors / four News oil supplements.

Reuses verifiable captured provider responses; never edits the original workbook
or a frozen experiment, and never replaces missing exact fields with proxies.
"""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from front_end.paths import PROJECT_ROOT, OIL_ROOT, MACRO_NEWS_ROOT, resolve_source_path
from front_end.oil_gap_supplements import ROOT, SPECS
from front_end.indicator_archive import write_json
from front_end.macro_news_content import ArticleHTML, article_id, decode, CONTENT_ROOT

ROUTING = {f'{n:02d}': ('macro_factors' if n in (1,2,4,5,6,7,10) else 'macro_news') for n in range(1,12)}
PUBLIC = {
    'oilchem_methodology': ('09', 'https://www.mysteel.net/news/5109392-notice-oilchem-to-adjust-china-refinery-sample-library'),
    'sc_warrant_sep11': ('08', 'https://finance.sina.com.cn/money/future/fmnews/2026-09-11/doc-inirmvzu6867649.shtml'),
    'ice_expiries': ('06', 'https://www.ice.com/products/219/brent-crude-futures/expiry'),
    'ice_history_access': ('07', 'https://www.ice.com/report/147'),
    'cme_aug31': ('02', 'https://www.cmegroup.com/CmeWS/mvc/Settlements/Futures/Settlements/425/FUT?tradeDate=08%2F31%2F2026&pageSize=500'),
    'cme_sep30': ('02', 'https://www.cmegroup.com/CmeWS/mvc/Settlements/Futures/Settlements/425/FUT?tradeDate=09%2F30%2F2026&pageSize=500'),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return json.loads(resolve_source_path(path).read_text())


class SinaArticle(ArticleHTML):
    """Keep the original artibody only, excluding current recommendation feeds."""
    def _text(self,value):
        if any(attrs.get('id')=='artibody' for _,attrs in self.stack):
            super()._text(value)


def fetch_public(root):
    def fetch(item):
        key, (task, url) = item
        path = root / 'public' / (key + '.json')
        if path.exists():
            return key, read(path)
        result = dict(task=task, url=url, observed_at=datetime.now(timezone.utc).isoformat())
        try:
            with urlopen(Request(url, headers={'User-Agent':'FutureSignal-OilSupplement/1.0'}), timeout=25) as response:
                raw = response.read(12 * 1024 * 1024 + 1)
                if len(raw) > 12 * 1024 * 1024:
                    raise ValueError('oversized_public_source')
            if any(marker in raw[:150000] for marker in (b'Access Denied', '人机识别'.encode(), '向右滑动'.encode())):
                raise ValueError('access_challenge')
            raw_path = root / 'public' / (key + '.raw')
            raw_path.parent.mkdir(parents=True, exist_ok=True); raw_path.write_bytes(raw)
            result.update(status='captured', raw_file=str(raw_path), sha256=sha(raw))
        except Exception as error:
            result.update(status='unavailable', reason=type(error).__name__, http_status=getattr(error,'code',None))
        write_json(path, result)
        return key, result
    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(pool.map(fetch, PUBLIC.items()))


def save_dataset(identifier, records, captured_at, gaps, lineage, root=ROOT):
    payload = dict(dataset_id=identifier, captured_at=captured_at, records=records, lineage=lineage,
                   historical_first_release_verified=False, task_number=SPECS[identifier]['task_number'])
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2).encode()
    fingerprint = sha(raw); path = Path('captures') / (identifier + '_' + fingerprint + '.json')
    target = root / path; target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        target.write_bytes(raw)
    return dict(file=str(path), sha256=fingerprint, record_count=len(records), source='NeoData / INE' if identifier.startswith('oil_sc') else 'ICE official Final SPAN' if identifier.startswith('oil_brent_monthly') else '',
                sources=sorted({r.get('lineage_provider','') for r in records if r.get('lineage_provider')}),
                source_urls=sorted({r['source_url'] for r in lineage if r.get('source_url')}),
                status='partial' if records else 'missing', gaps=gaps,
                scope='Exact monthly contracts and fields only. Unavailable fields stay null; capture time is real.')


def install_news(index, family, task, title, original_title, url, body, published, captured_at, evidence, raw_reference, content_kind='article'):
    row = dict(family=family, indicator='oil_task_' + task, title=title, url=url,
               captured_at=captured_at, first_observed_at=captured_at, source_capture=raw_reference,
               task_number=task, requirement_tags=[])
    ident = article_id(row)
    value = dict(id=ident, family=family, indicator=row['indicator'], title=original_title, url=url,
        body=body.strip(), body_sha256=sha(body.strip().encode()), content_kind=content_kind,
        source_capture=raw_reference, source_captured_at=captured_at, first_observed_at=captured_at,
        body_cached_at=captured_at, publisher_reported_at=published,
        publication_note='Original news timestamp or date. Local capture time remains the real supplementation time.',
        extraction_method='oil_gap_verified_capture', task_number=task, structured_evidence=evidence,
        requirement_tags=[], source_raw_sha256=evidence.get('raw_sha256'))
    version = sha(json.dumps(value, sort_keys=True, ensure_ascii=False).encode())
    write_json(CONTENT_ROOT / ident / (version + '.json'), value)
    write_json(CONTENT_ROOT / ident / 'current.json', dict(version=version))
    index[(family,url)] = dict(row, id=ident, article_version=version)
    return ident


def install_prepared_news(manifest_path):
    """Import reviewed source-backed additions without changing any factor capture."""
    prepared=read(Path(manifest_path))
    allowed={'03','08','09','11'}
    # Validate the entire batch before updating article pointers or indexes.
    for row in prepared['articles']:
        if row['task'] not in allowed or ROUTING[row['task']]!='macro_news':
            raise ValueError('supplement_news_route_mismatch')
        if not row['body'].strip() or not row['url'].startswith('https://'):
            raise ValueError('supplement_news_body_or_source_missing')
        if not row.get('sources'):
            raise ValueError('supplement_news_provenance_missing')
        for source in row['sources']:
            if sha(Path(source['path']).read_bytes())!=source['sha256']:
                raise ValueError('supplement_news_source_hash_mismatch')
    captured_at=datetime.now(timezone.utc).isoformat()
    index_path=CONTENT_ROOT/'oil_supplements.json'
    index={(r['family'],r['url']):r for r in read(index_path)} if index_path.exists() else {}
    added=[]
    for row in prepared['articles']:
        evidence=dict(row['evidence'],sources=row['sources'])
        added.append(install_news(index,row['family'],row['task'],row['title'],row['original_title'],
            row['url'],row['body'],row.get('published'),captured_at,evidence,row['sources'][0]['path'],
            row.get('content_kind','article')))
    write_json(index_path,list(index.values()))
    status=read(ROOT/'latest_result.json')
    status['last_news_extension_at']=captured_at
    for task in allowed:
        entry=status['macro_news'][task]
        entry['article_ids']=sorted({r['id'] for r in index.values() if r.get('task_number')==task})
        if task in prepared.get('gaps',{}):entry['gaps']=prepared['gaps'][task]
    result=dict(captured_at=captured_at,manifest=str(Path(manifest_path).resolve()),
        manifest_sha256=sha(Path(manifest_path).read_bytes()),article_ids=added,
        totals={k:len(v['article_ids']) for k,v in status['macro_news'].items()},gaps=prepared.get('gaps',{}))
    write_json(ROOT/'news_extension.json',result);write_json(ROOT/'latest_result.json',status)
    print(json.dumps({k:result[k] for k in ('captured_at','manifest','totals')},ensure_ascii=False))
    return result


def verified_brent_expiries():
    """Only manually crosschecked official calendar rows with immutable evidence."""
    path=ROOT/'reference/verified_brent_expiries.json'
    if not path.exists():return {}
    proof=read(path)
    for source in proof['sources']:
        if sha((ROOT/source['file']).read_bytes())!=source['sha256']:
            raise ValueError('brent_expiry_evidence_hash_mismatch')
    return {r['contract']:dict(r,evidence_sources=proof['sources']) for r in proof['contracts']}


def install(audit_root, public=True, public_capture_root=None):
    audit_root = Path(audit_root); ROOT.mkdir(parents=True, exist_ok=True)
    run_root = ROOT / 'runs' / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    run_root.mkdir(parents=True)
    captured_at = datetime.now(timezone.utc).isoformat()
    public_results = ({p.stem:read(p) for p in (Path(public_capture_root)/'public').glob('*.json')}
                      if public_capture_root else fetch_public(run_root) if public else {})
    info_path = audit_root / 'neodata/sc_contract_info.json'
    info_capture=read(info_path)
    info = info_capture['parsed']['result']
    contracts = {r['contract_code']:r for r in info if r.get('last_trading_date')}
    grouped, lineage, seen = defaultdict(list), [], {}
    source_paths=list((OIL_ROOT/'_state/history-cache/settlements').glob('*.json'))
    source_paths+=list((ROOT/'extra_sc_sources').glob('*.json'))
    for path in sorted(source_paths):
        data = read(path)
        for row in data.get('rows', []):
            if row.get('variety_code')!='SC.INE' or row.get('is_real_name')!='是':
                continue
            key = (row['contract_code'], row['trading_day'])
            if key in seen and seen[key] != row:
                raise ValueError('conflicting_sc_provider_rows')
            seen[key] = row
        if data.get('rows'):
            lineage.append(dict(path=str(path.relative_to(PROJECT_ROOT)), sha256=sha(path.read_bytes()), source_url='https://neodata.tencent.com/proxy/mcp'))
    for (code, day), r in sorted(seen.items()):
        metadata = contracts.get(code,{})
        if day<'20260101' or day>'20261208' or metadata.get('last_trading_date',day)<day:
            continue
        # A genuine zero-volume month still belongs in the all-month panel.
        # An exchange may publish settlement with no traded open/high/low.
        if r.get('settle_price') is None or r.get('turnover_volume') is None:
            continue
        record=dict(date=f'{day[:4]}-{day[4:6]}-{day[6:]}', contract=code,
            delivery_month='20'+code[2:4]+'-'+code[4:6], value=str(r['settle_price']),
            open=r.get('open_price'), high=r.get('high_price'), low=r.get('low_price'), close=r.get('close_price'),
            settlement=r['settle_price'], volume=r['turnover_volume'], open_interest=r.get('open_interest'),
            last_trading_date=datetime.strptime(metadata['last_trading_date'],'%Y%m%d').date().isoformat() if metadata.get('last_trading_date') else None,
            field_units=dict(open='CNY/barrel',high='CNY/barrel',low='CNY/barrel',close='CNY/barrel',settlement='CNY/barrel',volume='contracts',open_interest='contracts'),
            metadata_as_of=info_capture['finished_at'], account_type=None, actual_selected_contract=None, reduction_deadline=None,
            missing_fields=['account_type','actual_selected_contract','reduction_deadline','exact_source_publication_time']+
                [name for name,key in [('open','open_price'),('high','high_price'),('low','low_price'),('close','close_price')] if r.get(key) is None],
            market_state='zero_reported_volume; no traded open is inferred' if r['turnover_volume']==0 else 'reported_trading_volume',
            lineage_provider='NeoData / INE', settlement_semantics_verified=True)
        grouped['oil_sc_monthly_market'].append(record)
    # Volume rankings are observable inputs, not actual account/position decisions.
    panels=defaultdict(list)
    for r in grouped['oil_sc_monthly_market']:
        panels[r['date']].append(r)
    for rows in panels.values():
        for rank, r in enumerate(sorted(rows,key=lambda r:(-r['volume'],r['delivery_month'])),1):
            r['volume_rank_all_months']=rank

    from front_end.macro_news import load
    native=load(); latest={}
    for r in native['rows']:
        if re.fullmatch(r'BRN\d{6}\.ICE_official_settlements',r['indicator_id']):
            contract=r.get('dimensions',{}).get('contract') or r['indicator_id'].removesuffix('_official_settlements')
            key=(contract,r['period_end'])
            if key not in latest or r['version_captured_at']>latest[key]['version_captured_at']:
                latest[key]=r
    brent_lineage={};expiries=verified_brent_expiries();excluded_after_expiry=[]
    for (code,day),r in sorted(latest.items()):
        if not '2026-01-01'<=day<='2026-12-08':continue
        expiry=expiries.get(code)
        if expiry and day>expiry['last_trading_date']:
            excluded_after_expiry.append(dict(contract=code,date=day,reason='official risk price retained after last trading day'))
            continue
        brent_lineage[r['source_capture']]=dict(path=r['source_capture'], content_sha256=r['source_version_sha256'],source_url='https://www.ice.com/api/irm-files/iceu/list')
        grouped['oil_brent_monthly_market'].append(dict(date=day,contract=code,delivery_month=code[3:7]+'-'+code[7:9],
            value=r['value'],settlement=r['value'],open=None,volume=None,last_trading_date=expiry['last_trading_date'] if expiry else None,
            field_units=dict(settlement='USD/barrel',open='USD/barrel',volume='contracts'),
            missing_fields=['open','volume','exact_source_publication_time']+([] if expiry else ['last_trading_date']),
            expiry_state='within_verified_last_trading_date' if expiry else 'unverified; risk files may retain a price after last trading day',
            expiry_evidence=expiry,
            lineage_provider=r['source'],lineage_capture=r['source_capture'],lineage_content_sha256=r['source_version_sha256'],
            settlement_semantics_verified=True))

    # All exact missing products are registered, but no fake observation is added.
    gaps={
      'oil_wti_monthly_market':['CLX26/CLZ26 official monthly open, settlement and volume history not obtained; continuous prices and Farmbucks closes are not substitutes.'],
      'oil_wti_selection_panel':['2026-08-31 and 2026-09-30 all-month volume and expiry panel not obtained.'],
      'oil_middle_east_actual_loadings':['No licensed exact daily actual crude loadings data; monthly exports and tanker estimates excluded.'],
      'oil_global_onshore_commercial_stocks':['No exact fixed-sample global onshore commercial crude weekly series; SPR/waterborne/quarterly proxies excluded.'],
      'oil_brent_monthly_market':['Official settlements imported; target Nov26/Dec26/Jan27/Feb27 expiries verified. Session opens, volume and exact publication clocks remain missing; other contract expiries remain unverified.'],
      'oil_brent_selection_panel':['All-month daily volume panels for 2026-08-31 and 2026-09-30 not obtained.'],
      'oil_sc_monthly_market':['Market OHLCV and expiry inputs imported. Account category, broker restrictions and actual roll ledger are not supplied.'],
    }
    datasets={}
    for identifier in SPECS:
        datasets[identifier]=save_dataset(identifier,grouped[identifier],captured_at,gaps[identifier],
            lineage+[dict(path=str(info_path),sha256=sha(info_path.read_bytes()))] if identifier=='oil_sc_monthly_market' else list(brent_lineage.values()) if identifier=='oil_brent_monthly_market' else [],root=ROOT)
    write_json(ROOT/'manifest.json',dict(version=1,updated_at=captured_at,routing=ROUTING,datasets=datasets))

    news_index_path=CONTENT_ROOT/'oil_supplements.json'
    index={(r['family'],r['url']):r for r in read(news_index_path)} if news_index_path.exists() else {}
    news_status={task:dict(article_ids=[],gaps=[]) for task in ('03','08','09','11')}
    bounds=read(audit_root/'coverage_evidence.json')['eia_upper_bound_news']
    for proof in bounds:
        path=audit_root/proof['receipt'];response=read(path)['parsed']['result']
        r=next(r for r in response if r['title']==proof['title'] and r.get('url')==proof['url'])
        target=run_root/'news_sources'/('eia_'+proof['report_date']+'.json');write_json(target,r)
        evidence=dict(report_date=proof['report_date'],release_upper_bound_at=proof['latest_public_by_cst'],
                      exact_first_release=False,raw_sha256=sha(target.read_bytes()))
        ident=install_news(index,'WTI','03','EIA crude oil inventories weekly report availability '+proof['report_date'],r['title'],r['url'],r['content'],proof['latest_public_by_cst'],captured_at,evidence,str(target))
        news_status['03']['article_ids'].append(ident)
    news_status['03']['gaps']=['Seven report upper bounds recorded; exact EIA first-release instants remain unverified.']

    for key in ('oilchem_methodology','sc_warrant_sep11'):
        result=public_results.get(key,{})
        if result.get('status')!='captured':continue
        raw=Path(result['raw_file']).read_bytes()
        parser=SinaArticle() if key=='sc_warrant_sep11' else ArticleHTML()
        parser.feed(decode(raw));body=parser.text()
        if len(body)<80:continue
        if key=='oilchem_methodology':
            # Do not assert that OilChem's changed sample equals Juyuan's series.
            title='OilChem refinery sample methodology change; Juyuan sample crosswalk UNVERIFIED'
            published='2026-01-08';task='09'
            evidence=dict(relation='related_only',juyuan_crosswalk_verified=False,raw_sha256=sha(raw))
        else:
            title='INE SC crude warehouse warrant report publication evidence 2026-09-11'
            task='08';published='2026-09-11T15:20:00+08:00'
            # Require the actual dated source byline, not a guessed routine time.
            if not re.search(r'2026年09月11日\s*15:20',decode(raw)):continue
            evidence=dict(report_date='2026-09-11',release_upper_bound_at=published,
                          warrant_quantity_crosschecked=False,exact_exchange_first_release=False,raw_sha256=sha(raw))
        ident=install_news(index,'SC',task,title,''.join(parser.title).strip() or title,result['url'],body,published,captured_at,evidence,result['raw_file'])
        news_status[task]['article_ids'].append(ident)

    # Dated notices are separate versions, never assumed to be a complete rule history.
    candidates=read(audit_root/'sources/local_news_candidates.json')
    rules={
      'bfcc83f8-5cfd-5f71-93ea-18ba4d95c5e9':dict(title='INE SC margin and price limit change announced 2026-06-23 effective 2026-06-25',
          effective_date='2026-06-25',effective_boundary='closing settlement',price_limit_percent=14,
          hedge_margin_percent=15,general_margin_percent=16,contract_scope='Explicit SC contract list and subsequently listed contracts; see original body'),
      'f0aed901-61f3-50c0-a755-d39c6f30c134':dict(title='INE SC daily opening trading limit announced 2026-06-23 effective 2026-06-25',
          effective_date='2026-06-25',effective_boundary='trading session starting with 2026-06-24 night session',daily_opening_limit_contracts=1600,
          contract_scope='Explicit SC contract list and subsequently listed contracts; see original body'),
      '731014cb-2495-5f40-aa04-1fa0cab17194':dict(title='INE SC margin and price limit change announced 2026-10-30 effective 2026-11-03',
          effective_date='2026-11-03',effective_boundary='closing settlement',contracts=['SC2612.INE','SC2701.INE'],
          price_limit_percent=18,hedge_margin_percent=19,general_margin_percent=20),
      '5accec7f-1d80-573c-8f0e-5d46aef9dd5f':dict(title='INE SC daily opening trading limit announced 2026-11-09 effective 2026-11-11',
          effective_date='2026-11-11',effective_boundary='trading session starting with 2026-11-10 night session',
          contracts=['SC2612.INE','SC2701.INE'],daily_opening_limit_contracts=500,hedge_and_market_making_exempt=True),
    }
    for r in candidates:
        if r.get('id') not in rules:continue
        rule=dict(rules[r['id']]);title=rule.pop('title')
        target=run_root/'news_sources'/('sc_rule_notice_'+r['id']+'.json');write_json(target,r)
        ident=install_news(index,'SC','11',title,r['title'],r['source_url'],r['body'],r['published_at'],captured_at,
            dict(rule,source_news_id=r['id'],complete_rule_timeline_verified=False,historical_account_fee_schedule_verified=False,raw_sha256=sha(target.read_bytes())),str(target))
        news_status['11']['article_ids'].append(ident)
    news_status['08']['gaps']=['Only verified dated publication evidence is admitted; other daily warrant release clocks remain unverified.']
    news_status['09']['gaps']=['OilChem methodology is related evidence only. Juyuan fixed refinery list, changes and exact weekly publication clocks not obtained.']
    news_status['11']['gaps']=['Four dated SC margin/opening-limit notices only; no complete rule timeline, historical account-specific costs, fee schedule or per-signal news binding.']
    write_json(news_index_path,list(index.values()))
    status=dict(captured_at=captured_at,routing=ROUTING,macro_factors={k:dict(rows=v['record_count'],status=v['status'],gaps=v['gaps']) for k,v in datasets.items()},macro_news=news_status,public_sources=public_results,
        excluded_after_expiry=excluded_after_expiry,verified_brent_expiries={k:v['last_trading_date'] for k,v in expiries.items()},
        input_root=str(audit_root),historical_asof_backdated=False)
    write_json(run_root/'result.json',status);write_json(ROOT/'latest_result.json',status)
    # Retain reviewed extensions and precision corrections on later reruns.
    extension=ROOT/'news_extension.json'
    if extension.exists():
        prepared_path=resolve_source_path(read(extension)['manifest'])
        install_prepared_news(prepared_path)
        status=read(ROOT/'latest_result.json')
    print(json.dumps(dict(macro_factors={k:v['rows'] for k,v in status['macro_factors'].items()},macro_news={k:len(v['article_ids']) for k,v in status['macro_news'].items()},run=str(run_root)),ensure_ascii=False))
    return status


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit-root',type=Path,default=PROJECT_ROOT/'tmp/oil_row_gap_audit_20261208')
    parser.add_argument('--no-public',action='store_true')
    parser.add_argument('--public-capture-root',type=Path,help='Reuse an immutable previous public fetch run instead of fetching again.')
    parser.add_argument('--news-manifest',type=Path,help='Import a reviewed source-hashed news batch without rebuilding factors.')
    args=parser.parse_args()
    if args.news_manifest:install_prepared_news(args.news_manifest)
    else:install(args.audit_root,public=not args.no_public,public_capture_root=args.public_capture_root)
