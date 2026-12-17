"""Add source-verified first-table records without replacing older captures.

Public download receipts are prepared separately. No quote close is promoted
to settlement, no incomplete month panel is given an all-month rank, and no
historical local availability is backdated.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import csv
import io
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

from front_end.paths import PROJECT_ROOT, resolve_source_path
from front_end.oil_gap_supplements import ROOT
from front_end.indicator_archive import write_json
from front_end.macro_news_content import ArticleHTML, CONTENT_ROOT, decode
from .backfill_oil_gaps import save_dataset, install_news


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class ScopedText(ArticleHTML):
    def __init__(self, scope):
        super().__init__()
        self.scope = scope

    def _text(self, value):
        if any(self.scope == attrs.get('id') or self.scope in attrs.get('class','').split()
               for _,attrs in self.stack):
            super()._text(value)


def text(raw, scope=None):
    parser = ScopedText(scope) if scope else ArticleHTML()
    parser.feed(decode(raw))
    return parser.text(), ''.join(parser.title)


def quote_rows(data):
    """Yahoo daily bars: retain source semantics and omit the last unconfirmed bar."""
    code=data['meta']['symbol']
    if not re.fullmatch(r'CL[FGHJKMNQUVXZ]\d{2}\.NYM',code):
        raise ValueError('not_a_named_wti_month')
    stamps=data['timestamp'];quote=data['indicators']['quote'][0]
    if len(set(stamps))!=len(stamps) or any(len(v)!=len(stamps) for v in quote.values()):
        raise ValueError('invalid_quote_grid')
    zone=ZoneInfo(data['meta']['exchangeTimezoneName'])
    for i,stamp in enumerate(stamps[:-1]):
        day=datetime.fromtimestamp(stamp,zone).date().isoformat()
        if not '2026-01-01'<=day<='2026-12-09':continue
        if quote['volume'][i] is None:continue
        values={f:float(Decimal(str(quote[f][i])).quantize(Decimal('.01'))) if quote[f][i] is not None else None
                for f in ['open','high','low','close']}
        volume=quote['volume'][i]
        if type(volume) is not int or volume<0:raise ValueError('invalid_volume')
        if all(v is not None for v in values.values()) and not values['low']<=min(values['open'],values['close'])<=max(values['open'],values['close'])<=values['high']:
            raise ValueError('invalid_ohlc')
        yield dict(date=day,contract=code.replace('.NYM','.NYMEX'),contract_original=code,
                   delivery_month='20'+code[3:5]+'-'+str('FGHJKMNQUVXZ'.index(code[2])+1).zfill(2),
                   **values,volume=volume,settlement=None,last_trading_date=None,
                   value=str(values['close']) if values['close'] is not None else None,settlement_semantics_verified=False,
                   official_exchange_original=False,session_semantics_verified=False,
                   record_origin='Yahoo Finance named-month daily bar in a pinned public archive; Close is not official settlement; exact Globex session boundary not independently certified.',
                   lineage_provider='Yahoo Finance / Data4ThePeople public archive')


def install(public_root):
    public_root=Path(public_root)
    captured=datetime.now(timezone.utc).isoformat()
    extension_root=ROOT/'extensions/20261209_opening_table'
    source_root=extension_root/'sources';source_root.mkdir(parents=True,exist_ok=True)
    sources={};articles=[];datasets={};checks={}

    def source(key):
        if key in sources:return sources[key]
        receipt=json.loads((public_root/(key+'.json')).read_text())
        raw=(public_root/(key+'.raw')).read_bytes()
        rendered=receipt.get('retrieval_method')=='web.run_rendered_source' and receipt.get('status')=='source_rendered'
        if (receipt.get('http_status')!=200 and not rendered) or sha(raw)!=receipt['sha256']:
            raise ValueError('unverified_download:'+key)
        target=source_root/(sha(raw)+'.raw')
        if not target.exists():target.write_bytes(raw)
        result=dict(path=str(target),sha256=sha(raw),url=receipt['url'])
        sources[key]=(raw,result)
        return raw,result

    def add_news(key,task,family,title,body,published,evidence,extra_sources=()):
        raw,ref=source(key)
        if not body.strip():raise ValueError('empty_original_body')
        search_title=title
        if task=='08':search_title='INE SC crude oil warehouse warrants value publication '+evidence['report_date']
        if task=='09':search_title='China major refinery CDU utilization '+('secondary report ' if 'report' in key else 'original public preview ')+(evidence.get('quoted_period_end') or evidence.get('period_end') or '')
        if task=='11':search_title='INE SC '+('price limit margin' if 'margin' in key else 'daily opening trading limit')+' original exchange notice effective '+evidence['effective_date']
        articles.append(dict(task=task,family=family,title=search_title,original_title=title,
            url=ref['url'],body=body.strip(),published=published,evidence=evidence,
            sources=[ref,*extra_sources],content_kind='document' if task=='03' else 'article'))

    expiry_raw,expiry_source=source('wti_expiry_reference')
    expiry_text,_=text(expiry_raw)
    # Explicit published secondary-calendar dates, not an exchange original.
    expiries={}
    for match in re.finditer(r'([FGHJKMNQUVXZ]\d{2})\s*(?:Mon|Tue|Wed|Thu|Fri)\s*(\d{1,2})\s+([A-Z][a-z]{2})\s+(20\d{2})',expiry_text):
        code,day,month,year=match.groups()
        expiries['CL'+code+'.NYMEX']=datetime.strptime(day+' '+month+' '+year,'%d %b %Y').date().isoformat()
    if len(expiries)!=24 or expiries.get('CLX26.NYMEX')!='2026-10-20' or expiries.get('CLZ26.NYMEX')!='2026-11-20':
        raise ValueError('expiry_reference_does_not_match')
    write_json(extension_root/'secondary_wti_expiry_calendar.json',dict(contracts=expiries,source=expiry_source,exchange_original_verified=False))
    target_contracts={'CLX26.NYMEX','CLZ26.NYMEX'}
    market=[];panel=[];lineage=[]
    for path in sorted(public_root.glob('CL*.NYM.raw')):
        raw,ref=source(path.stem);data=json.loads(raw)
        if data['meta']['symbol']+'.raw'!=path.name:raise ValueError('quote_symbol_mismatch')
        lineage.append(dict(path=ref['path'],sha256=ref['sha256'],source_url=ref['url']))
        for r in quote_rows(data):
            r.update(source_url=ref['url'],lineage_capture=ref['path'],lineage_sha256=ref['sha256'],
                field_units=dict(open='USD/barrel',high='USD/barrel',low='USD/barrel',close='USD/barrel',volume='contracts'),
                last_trading_date=expiries.get(r['contract']),
                expiry_evidence=dict(source=expiry_source,exchange_original_verified=False) if r['contract'] in expiries else None,
                missing_fields=['official_settlement','exact_source_publication_time','verified_globex_session_boundary'])
            if r['contract'] in target_contracts:market.append(r)
            if r['date'] in ['2026-08-31','2026-09-30']:
                panel.append(dict(r,value=r['volume'],volume_rank_all_months=None,all_months_complete=False,
                    universe_scope='Observed named WTI months in pinned archive only; expired CLV26 and other listed months are absent.',
                    missing_fields=['complete_listed_month_universe','volume_rank_all_months','official_exchange_original']))
    # The October month is absent from the price archive; retain its public
    # expiry reference without inventing its Aug31 volume or a Sep30 live quote.
    panel.append(dict(date='2026-08-31',contract='CLV26.NYMEX',delivery_month='2026-10',value=None,volume=None,
        last_trading_date=expiries['CLV26.NYMEX'],volume_rank_all_months=None,observed_subset_rank=None,
        all_months_complete=False,universe_scope='Secondary expiry reference only; CLV26 volume is missing.',
        lineage_provider='CrudeOilPrice secondary expiry calendar',source_url=expiry_source['url'],
        lineage_capture=expiry_source['path'],lineage_sha256=expiry_source['sha256'],
        official_exchange_original=False,expiry_evidence=dict(source=expiry_source,exchange_original_verified=False),
        missing_fields=['volume','volume_rank_all_months','exchange_original_calendar']))
    lineage.append(dict(path=expiry_source['path'],sha256=expiry_source['sha256'],source_url=expiry_source['url']))
    for day in {r['date'] for r in panel}:
        for rank,r in enumerate(sorted([r for r in panel if r['date']==day and r['volume'] is not None],key=lambda r:(-r['volume'],r['contract'])),1):
            r['observed_subset_rank']=rank
    for key,day,code,settlement,opened in [
        ('wti_sep21','2026-09-21','CLX26.NYMEX',92.37,None),
        ('wti_sep25_rendered','2026-09-25','CLX26.NYMEX',92.41,None),
        ('wti_oct30','2026-10-30','CLZ26.NYMEX',104.12,102.80)]:
        raw,ref=source(key);body,_=text(raw)
        pattern=(r'WTI for November delivery.{0,100}settle at \$92\.41' if key=='wti_sep25_rendered' else
                 r'(?:November WTI|December crude).{0,100}settle(?: at)? '+str(settlement))
        if not re.search(pattern,body,re.S):
            raise ValueError('named_contract_settlement_not_in_report')
        if opened is not None and 'opened at 102.80' not in body:raise ValueError('open_not_in_report')
        published=re.search(r'"datePublished"\s*:\s*"([^\"]+)"',decode(raw))
        provider='Rigzone / Bloomberg named-month settlement report (secondary)' if key=='wti_sep25_rendered' else 'AlgoIndex named-month settlement report (secondary)'
        market.append(dict(date=day,contract=code,delivery_month='2026-'+('11' if 'X26' in code else '12'),
            value=str(settlement),open=opened,settlement=settlement,volume=None,last_trading_date=expiries[code],
            lineage_provider=provider,source_url=ref['url'],publisher_reported_at=published[1] if published else None,
            source_publish_date=published[1][:10] if published else '2026-09-25',
            lineage_capture=ref['path'],lineage_sha256=ref['sha256'],
            settlement_semantics_verified=True,official_exchange_original=False,session_semantics_verified=opened is not None,
            expiry_evidence=dict(source=expiry_source,exchange_original_verified=False),
            record_origin='Explicit named-month settlement in a secondary report; CME original settlement file and precise first-release clock are still unavailable.',
            field_units=dict(open='USD/barrel',settlement='USD/barrel'),missing_fields=['cme_original_settlement_file','volume','exact_source_publication_time']))
        lineage.append(dict(path=ref['path'],sha256=ref['sha256'],source_url=ref['url']))
    for identifier,records,gaps in [
        ('oil_wti_monthly_market',market,['Named CLX26/CLZ26 archived OHLCV plus three explicitly named secondary settlement observations. Remaining live dates after 2026-10-08 and CME original settlements/publication clocks are not complete. Secondary expiry reference, not an official exchange calendar capture.']),
        ('oil_wti_selection_panel',panel,['Archive month subset only at Aug31/Sep30; missing expired CLV26 and other listed months. All-month ranks remain null.'])]:
        entry=save_dataset(identifier,records,captured,gaps,lineage,root=ROOT)
        entry.update(source='Multiple explicitly identified public sources',scope='Named WTI contracts; each record retains source semantics. Incomplete panel ranks and unknown values stay null.')
        datasets[identifier]=entry
    checks['wti_market_records']=len(market)
    checks['wti_archive_ohlcv_records']=sum(r.get('close') is not None for r in market)
    checks['wti_first_batch_ohlcv_records']=sum('2026-08-01'<=r['date']<='2026-10-30' and r.get('close') is not None for r in market)
    checks['wti_secondary_settlements']=sum(r.get('settlement') is not None for r in market)
    checks['selection_panel_records']=len(panel)
    checks['selection_volume_records']=sum(r['volume'] is not None for r in panel)
    checks['selection_months_by_date']=dict(Counter(r['date'] for r in panel if r['volume'] is not None))
    checks['secondary_calendar_contracts']=len(expiries)

    # Original historical EIA tables supplement already-ingested numerical series.
    from front_end.macro_news import load
    native=load();verified_metrics={'commercial_crude_ex_spr','cushing_crude_stocks','refinery_crude_inputs','sc_warehouse'}
    native_values={(r['indicator_id'],r['period_end']):Decimal(str(r['value']))
                   for r in native['rows'] if r['indicator_id'] in verified_metrics and r['value'] is not None}
    eia_checks=[]
    for path in sorted(public_root.glob('eia_*_4.raw')):
        key=path.stem;raw4,ref4=source(key);key1=key[:-1]+'1'
        if not (public_root/(key1+'.raw')).exists():continue
        raw1,ref1=source(key1)
        table4=list(csv.reader(io.StringIO(decode(raw4))));table1=list(csv.reader(io.StringIO(decode(raw1))))
        period=datetime.strptime(table4[0][1],'%m/%d/%y').date().isoformat()
        if table1[0][1]!=table4[0][1]:raise ValueError('different_eia_report_dates')
        values={}
        for metric,label in [('commercial_crude_ex_spr','Commercial (Excluding SPR)'),('cushing_crude_stocks','Cushing')]:
            rows=[r for r in table4 if r and r[0].strip()==label]
            if len(rows)!=1:raise ValueError('ambiguous_eia_row')
            values[metric]=Decimal(rows[0][1].replace(',',''))*1000
        inputs=[r for r in table1 if len(r)>2 and 'Crude Oil Input to Refineries' in r[1]]
        if len(inputs)!=1:raise ValueError('eia_refinery_row_missing')
        values['refinery_crude_inputs']=Decimal(inputs[0][2].replace(',',''))
        matches={k:v==native_values.get((k,period)) for k,v in values.items()}
        if not all(matches.values()):raise ValueError('eia_original_disagrees_with_ingested_value:'+period)
        release='2026-'+key[4:6]+'-'+key[7:9]
        body='EIA historical Table 4 (original CSV)\n'+decode(raw4)+'\nEIA historical Table 1 (original CSV)\n'+decode(raw1)
        add_news(key,'03','WTI','EIA original weekly tables '+release,body,release,
            dict(report_date=release,statistical_period_end=period,original_tables_captured=True,
                 values={k:str(v) for k,v in values.items()},matches_existing_series=matches,
                 original_release_version_verified=False,exact_first_release=False,publication_precision='date_only'),[ref1])
        eia_checks.append(dict(release=release,period=period,matches=matches))
    checks['eia_original_table_pairs']=len(eia_checks);checks['eia_original_checks']=eia_checks

    for key,day,published,scope in [
        ('warrant_sep04','2026-09-04','2026-09-04T16:10:07+08:00','news-content-parsed'),
        ('warrant_sep11','2026-09-11','2026-09-11T15:08:43+08:00','detail-content')]:
        raw,ref=source(key);body,title=text(raw,scope);html=decode(raw)
        clock=published[11:19]
        if clock not in html or '2961000' not in body or ('仓单' not in body):raise ValueError('warrant_value_clock_not_bound')
        if native_values.get(('sc_warehouse',day))!=Decimal(2961000):raise ValueError('warrant_value_mismatch')
        add_news(key,'08','SC',title or 'SC warrant value publication '+day,body,published,
            dict(report_date=day,total_registered_warrants_barrels=2961000,release_upper_bound_at=published,
                 value_release_at_article_time_verified=True,warrant_quantity_crosschecked=True,
                 exact_exchange_first_release=False,original_release_version_verified=False))
    # Visible source title/time with a paywalled value is article-time evidence only.
    raw,_=source('refinery_sep03');body,title=text(raw)
    if '2026-09-03 15:03' not in decode(raw):raise ValueError('refinery_article_time_missing')
    add_news('refinery_sep03','09','SC',title,body,'2026-09-03T15:03:00+08:00',
        dict(quoted_period_end='2026-09-03',value=None,value_visible_in_original_preview=False,
             value_release_at_article_time_verified=False,juyuan_crosswalk_verified=False))
    raw,_=source('refinery_sep03_report');body,title=text(raw)
    if '76.03%' not in body or '2026-09-04 08:47' not in body:raise ValueError('refinery_secondary_evidence_missing')
    # Keep the report original; unrelated navigation and recommendations are excluded.
    start=body.index('瑞达期货晨会纪要观点20260904');body=body[start:]
    add_news('refinery_sep03_report','09','SC',title,body,'2026-09-04T08:47:00+08:00',
        dict(quoted_period_end='2026-09-03',quoted_utilization_percent=76.03,
             release_upper_bound_at='2026-09-04T08:47:00+08:00',juyuan_crosswalk_verified=False,fixed_refinery_roster_verified=False))
    raw,_=source('refinery_oct29');from .public_releases import parse_oilchem_major
    fact=parse_oilchem_major(decode(raw));body,title=text(raw,'article-content')
    add_news('refinery_oct29','09','SC',title,body,fact['publisher_reported_at'],
        dict(fact,quoted_utilization_percent=float(fact['value']),juyuan_crosswalk_verified=False,
             fixed_refinery_roster_verified=False,original_release_version_verified=False))
    for key,kind,notice,margin_day,limit_day,contracts in [
        ('sc_margin_sep11','margin','2026-09-11','2026-09-14','2026-09-15',['SC2610.INE','SC2611.INE']),
        ('sc_limit_sep11','opening_limit','2026-09-11','2026-09-14','2026-09-15',['SC2610.INE','SC2611.INE']),
        ('sc_margin_oct09','margin','2026-10-09','2026-10-12','2026-10-13',['SC2612.INE','SC2701.INE']),
        ('sc_limit_oct09','opening_limit','2026-10-09','2026-10-12','2026-10-13',['SC2612.INE','SC2701.INE'])]:
        raw,_=source(key);body,title=text(raw);start=body.index('上能发〔2026〕')
        notice_text='2026年'+str(int(notice[5:7]))+'月'+str(int(notice[8:10]))+'日'
        end=body.index(notice_text,start)+len(notice_text);body=body[start:end]
        ev=dict(contracts=contracts,source_is_exchange_original=True,
                complete_rule_timeline_verified=False,account_specific_costs=False)
        if kind=='margin':ev.update(effective_date=margin_day,effective_boundary='closing settlement',price_limit_percent=16,hedge_margin_percent=17,general_margin_percent=18)
        else:ev.update(effective_date=limit_day,effective_boundary=margin_day+' night session',daily_opening_limit_contracts=800,hedge_and_market_making_exempt=True)
        if ('16%' if kind=='margin' else '800手') not in body:raise ValueError('rule_values_missing')
        add_news(key,'11','SC',title,body,notice,ev)

    prepared=dict(prepared_at=captured,articles=articles,checks=checks)
    write_json(extension_root/'news_manifest.json',prepared)
    # All sources and numbers are validated above before changing the live pointers.
    for row in articles:
        for s in row['sources']:
            if sha(Path(s['path']).read_bytes())!=s['sha256']:raise ValueError('source_hash_mismatch')
    index_path=CONTENT_ROOT/'oil_supplements.json'
    index={(r['family'],r['url']):r for r in json.loads(index_path.read_text())}
    for row in articles:
        install_news(index,row['family'],row['task'],row['title'],row['original_title'],row['url'],row['body'],
                     row['published'],captured,dict(row['evidence'],sources=row['sources']),row['sources'][0]['path'],row['content_kind'])
    write_json(index_path,list(index.values()))
    overlay=dict(version=1,updated_at=captured,datasets=datasets,news_manifest=str(extension_root/'news_manifest.json'),
                 checks=checks,historical_asof_backdated=False)
    write_json(ROOT/'opening_table_extension.json',overlay)
    status_path=ROOT/'latest_result.json';status=json.loads(status_path.read_text())
    status['opening_table_extension']=dict(captured_at=captured,checks=checks)
    for task in ['03','08','09','11']:
        status['macro_news'][task]['article_ids']=sorted({r['id'] for r in index.values() if r.get('task_number')==task})
    for ident,entry in datasets.items():status['macro_factors'][ident]=dict(rows=entry['record_count'],status=entry['status'],gaps=entry['gaps'])
    write_json(status_path,status)
    checks['new_news_documents']=len(articles);checks['new_news_by_task']=dict(Counter(r['task'] for r in articles))
    write_json(extension_root/'verification.json',checks)
    print(json.dumps(checks,ensure_ascii=False))
    return overlay


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--public-root',type=Path,default=PROJECT_ROOT/'tmp/oil_opening_backfill_20261209/public')
    install(parser.parse_args().public_root)
