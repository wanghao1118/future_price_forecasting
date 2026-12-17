"""One independent factor per data folder, projected from immutable source captures.

Original collector archives remain source evidence. This store is the live
factor directory used by the frontend; a factor contains one value and its own
unit, while contract, country and source are explicit dimensions.
"""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
import fcntl
import gzip
import hashlib
import json
from pathlib import Path
import re
import threading

from front_end.paths import MACRO_FACTORS_ROOT, MACRO_SOURCES_ROOT, PROJECT_ROOT
from front_end.indicator_archive import canonical, digest, timestamp, write_json, validate_entry

ROOT = MACRO_FACTORS_ROOT
VERSION = 'individual-factors-v2'
LOCK = threading.RLock()
_CACHE = {}

OIL_NAMES = {
 'eia_wti_fob':'EIA WTI FOB 现货日价（库欣）', 'eia_brent_fob':'EIA Brent FOB 现货日价（欧洲）',
 'commercial_crude_ex_spr':'美国商业原油库存（不含战略储备）', 'cushing_crude_stocks':'库欣商业原油库存',
 'refinery_crude_inputs':'美国炼厂原油投入', 'sc_warehouse':'SC 注册仓单库存', 'sc_refinery_major':'中国主营炼厂开工率（聚源口径）',
 'china_major_refinery_cdu_oilchem63_candidate':'中国主营炼厂开工率（隆众63家候选口径）', 'sc_port_stocks':'中国港口商业原油库存',
 'naphtha_cracker':'石脑油裂解装置开工率（区域样本未核实）', 'middle_east_asia_naphtha_loadings':'中东至亚洲实际石脑油装船量',
 'asian_naphtha_imports_monthly_all_origins':'亚洲石脑油月进口量（全部来源）',
 'oil_in_transit':'全球原油在途量', 'oil_floating':'全球原油浮仓量',
 'global_onshore_commercial_crude':'全球陆上商业原油库存（精确口径缺口）', 'middle_east_actual_crude_loadings':'中东实际原油装船量（周度口径缺口）',
 'middle_east_actual_daily_loadings':'中东实际原油日装船量（固定口径）',
 'middle_east_crude_exports_monthly':'中东国家原油月出口量', 'middle_east_tanker_activity_proxy':'中东港口油轮出口活动（估算）',
 'country_crude_closing_stocks_monthly':'各国原油月末库存（含储备边界）', 'japan_commercial_crude_monthly':'日本商业原油月库存',
 'europe_commercial_crude_monthly':'欧洲及挪威商业原油月库存',
}
COUNTRIES = {'bahrain':'巴林','iraq':'伊拉克','kuwait':'科威特','oman':'阿曼','qatar':'卡塔尔','saudi':'沙特','middle_east':'中东','uae':'阿联酋'}
FIELDS = {
 'open':('开盘价','Open Price'), 'high':('最高价','High Price'), 'low':('最低价','Low Price'),
 'close':('收盘价','Close Price'), 'settlement':('结算价','Settlement Price'), 'volume':('成交量','Trading Volume'),
 'open_interest':('持仓量','Open Interest'), 'last_trading_date':('最后交易日','Last Trading Date'),
 'volume_rank_all_months':('全月份成交量排名','All Month Volume Rank'), 'account_type':('账户类别','Account Type'),
 'actual_selected_contract':('实际所选合约','Actual Selected Contract'), 'reduction_deadline':('账户减仓截止日','Account Reduction Deadline'),
}
COMPONENTS = {
 'g8':[('fx','人民币兑美元汇率','Chinese Yuan Exchange Rate','CNY/USD'),('premium','沪伦金价差','Shanghai London Gold Premium','CNY/gram')],
 'sofr_iorb':[('value','SOFR－IORB 利差','SOFR IORB Liquidity Spread','bp'),('sofr','SOFR 利率','SOFR Rate','%'),('iorb','IORB 利率','IORB Rate','%')],
 'cftc_gold_net':[('value','CFTC 黄金非商业净多头','CFTC Gold Non Commercial Net Positions','contracts'),('long','CFTC 黄金非商业多头','CFTC Gold Non Commercial Long Positions','contracts'),('short','CFTC 黄金非商业空头','CFTC Gold Non Commercial Short Positions','contracts')],
 'comex_basis':[('value','COMEX 黄金期现升水','COMEX Gold Futures Spot Basis','USD/troy ounce'),('futures','COMEX 黄金第一近月','COMEX Gold Front Month Price','USD/troy ounce'),('spot','伦敦现货黄金','London Spot Gold Price','USD/troy ounce')],
 'fed_cycle':[('value','联邦基金目标区间中点','Federal Funds Target Midpoint','%'),('projections','美联储点阵图当年末利率中位数','Federal Reserve Current Year End Median Projection','%')],
 'marshall_k':[('value','马歇尔 K 值','Marshall K Ratio','percentage points'),('m2','美国 M2（季调月值）','US M2 Monthly Level','USD billion'),('gdp','美国名义 GDP（季调年率）','US Nominal GDP Annual Rate','USD billion')],
 'gold_physical_ratio':[('value','全球黄金实物供需比','Global Physical Gold Demand to Mine Supply Ratio','ratio'),('central_banks','全球央行及其他机构黄金净需求','Central Bank Gold Net Demand','tonnes'),('etf','全球黄金 ETF 净需求','Global Gold ETF Net Demand','tonnes'),('bars_coins','全球金条和金币需求','Global Gold Bar and Coin Demand','tonnes'),('mine','全球矿产金供应','Global Gold Mine Supply','tonnes')],
 'gold_ratios':[('value','黄金避险比价计数','Gold Relative Value Signal Count','count'),('silver','金银比','Gold Silver Ratio','ratio'),('oil','金油比','Gold Oil Ratio','ratio'),('copper','金铜比','Gold Copper Ratio','ratio')],
}

def field_unit(family, field):
    if field in {'volume','open_interest'}:return 'contracts'
    if field=='volume_rank_all_months':return 'rank'
    if field in {'last_trading_date','reduction_deadline'}:return 'date'
    if field in {'account_type','actual_selected_contract'}:return 'category'
    return 'CNY/barrel' if family=='SC' else 'USD/barrel'


def oil_mapping(spec):
    """Keep different price semantics and physical definitions separate."""
    identifier, family = spec['id'], spec['family']
    prefix=family.lower()
    if identifier in {'oil_sc_monthly_market','oil_brent_monthly_market','oil_wti_monthly_market','oil_wti_selection_panel','oil_brent_selection_panel'}:
        fields=(['open','high','low','close','settlement','volume','open_interest','last_trading_date','volume_rank_all_months','account_type','actual_selected_contract','reduction_deadline'] if family=='SC' else
                ['volume','last_trading_date','volume_rank_all_months'] if identifier.endswith('selection_panel') else
                ['open','high','low','close','settlement','volume','last_trading_date'] if family=='WTI' else ['open','settlement','volume','last_trading_date'])
        return [(prefix+'_'+field,field) for field in fields]
    if re.fullmatch(r'(SC\d{4}\.INE|CL[A-Z]\d{2}\.NYMEX|BRN\d{6}\.ICE)_(official_)?settlements',identifier):
        return [(prefix+'_settlement','value')]
    if identifier.startswith('BRN') and identifier.endswith('historical_price_candidate'):
        return [('brent_chart_price_candidate','value')]
    if identifier.startswith('BRN') and identifier.endswith('official_settlement_spread'):
        return [('brent_calendar_spread','value')]
    if identifier.startswith('BRN') and identifier.endswith('spread_candidate'):
        return [('brent_chart_spread_candidate','value')]
    aliases={'oil_global_onshore_commercial_stocks':'global_onshore_commercial_crude','oil_middle_east_actual_loadings':'middle_east_actual_daily_loadings'}
    return [(aliases.get(identifier,identifier),'value')]


def plan(oil_specs=None):
    """Metadata only; contract months never create separate factor folders."""
    from front_end.oil_gap_supplements import SPECS as supplements
    from front_end.macro_data import SPECS as financial
    if oil_specs is None:
        from front_end.eia_spot_prices import SPECS as eia_spot
        oil_specs=list(json.loads((PROJECT_ROOT/'mcp/macro_factors_search/factors/catalog.json').read_text()).values())+list(supplements.values())+list(eia_spot.values())
    result={}
    for source in oil_specs:
        if source.get('frequency')=='event':continue
        for identifier,field in oil_mapping(source):
            family=source['family'];core=identifier.removeprefix(family.lower()+'_')
            name=OIL_NAMES.get(identifier,source['name']);english=source['name']
            if core in FIELDS:
                name=family+' '+FIELDS[core][0];english=family+' '+FIELDS[core][1]
            elif identifier=='brent_chart_price_candidate':name='Brent 图表价格（候选）';english='Brent Chart Price Candidate'
            elif identifier=='brent_calendar_spread':name='Brent 固定月份结算价差';english='Brent Fixed Month Settlement Spread'
            elif identifier=='brent_chart_spread_candidate':name='Brent 图表月差（候选）';english='Brent Chart Spread Candidate'
            elif identifier.startswith('japan_naphtha_import_'):
                name='日本自'+COUNTRIES.get(identifier.removeprefix('japan_naphtha_import_'),identifier)+'进口石脑油'
            item=result.setdefault(identifier,dict(id=identifier,name=name,english_name=english,family=family,domain='petroleum',
                unit=field_unit(family,core) if core in FIELDS else source['unit'],frequency=source.get('frequency','daily'),
                value_field=field,source_bindings=[],requirement_tags=[],scope=source.get('scope','Exact source definition.'),
                gap_detail=[],schema='individual_factor',storage_folder=identifier))
            item['source_bindings'].append(dict(indicator_id=source['id'],field=field))
            if identifier=='sc_refinery_major':
                from front_end.data_requirements import LINKS
                item.update(requirement_relation=LINKS[identifier][1], sample_policy='fixed_provider_series',
                    publication_basis='Juyuan publish_date only. Shanghai 23:59:59 is imputed, not an intraday release or first-vintage certification.',
                    comparison_factor='china_major_refinery_cdu_oilchem63_candidate',
                    adjacency_rule='Require two period ends seven days apart in this series. Do not fill gaps from the comparison factor.')
            item.update({key:source[key] for key in ('price_type','price_basis','source_series_code',
                'source_release_date','source_next_release_date','latest_source_date',
                'requested_date_start','requested_date_end') if key in source})
            item['requirement_tags']=sorted(set(item['requirement_tags']+source.get('requirement_tags',[])))
            if core not in FIELDS:item['gap_detail']=sorted(set(item['gap_detail']+source.get('gap_detail',[])))
            elif core in {'account_type','actual_selected_contract','reduction_deadline'}:
                item['gap_detail']=['该字段需要账户类别、期货公司限制或实际换月台账，目前未提供。']
            if source.get('field_gap_detail',{}).get(core):
                item['gap_detail']=sorted(set(item['gap_detail']+source['field_gap_detail'][core]))
    from mcp.macro_factors_search.factors.financial import NAMES
    for identifier,spec in financial.items():
        components=COMPONENTS.get(identifier,[('schedule' if identifier=='economic_calendar' else 'value',spec['name'],NAMES[identifier],spec['unit'])])
        for view,name,english,unit in components:
            factor=identifier if view in {'value','schedule'} else identifier+'_'+view
            result[factor]=dict(id=factor,name=name,english_name=english,family='金融与宏观',domain='financial',
                unit=unit,frequency='monthly' if identifier=='marshall_k' and view=='m2' else spec['frequency'],
                source_indicator=identifier,series_id=view,source_bindings=[dict(indicator_id=identifier,field=view)],
                requirement_tags=[],scope='Individual source series; its own dates, values and unit are retained.',
                gap_detail=[],schema='individual_factor',storage_folder=factor,
                presentation='chart' if identifier not in COMPONENTS else 'table')
    return result

CLOCKS = ['publisher_reported_at','source_publish_date','first_observed_at','available_at','version_captured_at',
 'historical_first_release_verified','original_release_version_verified','source_capture','source_version_sha256','provisional','kind',
 'price_field','settlement_semantics_verified','record_origin','source_sheet','source_cell','metadata_as_of',
 'source_url','lineage_capture','lineage_sha256','session_semantics_verified','official_exchange_original',
 'expiry_evidence','all_months_complete','universe_scope','observed_subset_rank',
 'underlying_contract_attribution','source_volume','source_open_interest','source_tool','source_arguments','missing_fields']

def project_oil(row, definition, binding):
    from front_end.factor_publications import PUBLIC_FIELDS
    dimensions=dict(row.get('dimensions',{}))
    if row.get('contract'):dimensions['contract']=row['contract']
    if row.get('delivery_month'):dimensions['delivery_month']=row['delivery_month']
    # Binding distinguishes concurrent source series; never merge candidates into official values.
    dimensions['source_series']=binding['indicator_id']
    value=row.get(binding['field'])
    sample_fields=('reported_sample_size','prior_week_revision_disclosed','vendor_crosswalk_verified')
    return dict({k:row.get(k) for k in CLOCKS},**{k:row[k] for k in (*PUBLIC_FIELDS,*sample_fields) if k in row},indicator_id=definition['id'],date=row['period_end'],period_end=row['period_end'],
        value=value,unit=row.get('unit',definition['unit']) if binding['field']=='value' else definition['unit'],
        dimensions=dimensions,source=row.get('source',''),source_indicator=binding['indicator_id'],
        source_field=binding['field'],missing=value is None,source_schema='individual_factor')


def petroleum_rows(bundle, definition, start='0001-01-01',end='9999-12-31'):
    from front_end.factor_publications import PublicationTimes
    publications=PublicationTimes()
    bindings={b['indicator_id']:b for b in definition['source_bindings']}
    for row in bundle.get('rows',[]):
        binding=bindings.get(row['indicator_id'])
        if binding and supports_binding(row,binding) and start<=row['period_end']<=end:
            yield publications.enrich(definition['id'],project_oil(row,definition,binding),compact=True)


def supports_binding(row,binding):
    """A targeted field backfill must not create nulls in other factors."""
    fields=row.get('factor_fields')
    if fields is None:return True
    if not isinstance(fields,list) or not fields or any(not isinstance(field,str) for field in fields):
        raise ValueError('invalid_factor_field_scope')
    return binding['field'] in fields


def fingerprint():
    files=[MACRO_SOURCES_ROOT/'oil/latest_manifest.json',MACRO_SOURCES_ROOT/'oil_supplements/manifest.json',
           MACRO_SOURCES_ROOT/'oil_supplements/opening_table_extension.json',Path(__file__),Path(__file__).with_name('oil_gap_supplements.py')]
    files+=sorted((MACRO_SOURCES_ROOT/'indicators').glob('*.json'))
    return digest([(str(p.relative_to(PROJECT_ROOT)),p.stat().st_mtime_ns,p.stat().st_size) for p in files if p.exists()])


def build(oil_bundle, financial_entries):
    """Pure projection. No network requests, zero filling or time backdating."""
    definitions=plan(oil_bundle['indicators']);rows=defaultdict(list)
    by_source=defaultdict(list)
    for spec in definitions.values():
        if spec['domain']=='petroleum':
            for binding in spec['source_bindings']:by_source[binding['indicator_id']].append((spec,binding))
    for row in oil_bundle['rows']:
        for spec,binding in by_source.get(row['indicator_id'],[]):
            if supports_binding(row,binding):rows[spec['id']].append(project_oil(row,spec,binding))
    financial_hashes={identifier:digest(captured[0]) for identifier,captured in financial_entries.items()}
    for spec in definitions.values():
        if spec['domain']!='financial':continue
        captured=financial_entries.get(spec['source_indicator'])
        if not captured:continue
        entry,path,modified=captured
        payload=entry['normalized'];captured_at=max(timestamp(payload['fetched_at']),modified).isoformat()
        views={v['id']:v for v in payload.get('views',[])}
        stream=(payload.get('series',{}).get(spec['series_id'],[]) if spec['source_indicator']=='g8' else
            payload.get('events',[]) if spec['series_id']=='schedule' else
            views.get(spec['series_id'],{}).get('bars',payload.get('bars',[]) if spec['series_id']=='value' else []))
        for original in stream:
            day=original.get('date') or (original.get('scheduled_at') or '')[:10]
            if not day:continue
            value=original.get('name') if spec['series_id']=='schedule' else original.get('close')
            rows[spec['id']].append(dict(indicator_id=spec['id'],date=day,period_end=day,value=value,unit=spec['unit'],
                dimensions=dict(event=original.get('id')) if spec['series_id']=='schedule' else {},
                source=payload.get('source',{}).get('name',''),source_indicator=spec['source_indicator'],source_field=spec['series_id'],
                source_capture=str(path),source_version_sha256=financial_hashes[spec['source_indicator']],publisher_reported_at=original.get('published_at'),
                source_publish_date=original.get('published_date'),first_observed_at=captured_at,available_at=captured_at,version_captured_at=captured_at,
                historical_first_release_verified=False,original_release_version_verified=False,provisional=bool(original.get('is_current_date')),
                kind='known_event_schedule' if spec['series_id']=='schedule' else 'realized_observation',missing=value is None,
                source_schema='individual_factor'))
    return definitions,rows


def _read_financial():
    from front_end.macro_data import SPECS
    result={}
    for identifier,spec in SPECS.items():
        path=MACRO_SOURCES_ROOT/'indicators'/(identifier+'.json')
        if not path.exists():continue
        with path.open() as stream:
            entry=json.load(stream)
            modified=datetime.fromtimestamp(__import__('os').fstat(stream.fileno()).st_mtime,timezone.utc)
        try:validate_entry(entry,spec)
        except (ValueError,TypeError,KeyError):continue
        result[identifier]=(entry,path,modified)
    return result


def missing_refinery_thursdays(observations):
    """Calendar checks from the 2026 collection start, not an assumed release schedule."""
    days={date.fromisoformat(r['period_end']) for r in observations if r['value'] is not None}
    day=date(2026,1,1)
    last=max(days,default=day-timedelta(days=1))
    missing=[]
    while day<=last:
        if day not in days:
            missing.append(day.isoformat())
        day+=timedelta(days=7)
    return missing


def materialize(root=ROOT,source_fingerprint=None):
    from front_end.factor_publications import PublicationTimes
    from front_end.macro_news import load
    from front_end.data_requirements import annotation
    source_fingerprint=source_fingerprint or fingerprint()
    bundle=load()
    oil_specs=[dict(s,**annotation(s['id'],s['family'])) for s in bundle['indicators']]
    definitions,rows=build(dict(bundle,indicators=oil_specs),_read_financial())
    root=Path(root);items=[];publications=PublicationTimes(root)
    for identifier,spec in definitions.items():
        if not re.fullmatch(r'[a-z][a-z0-9_]*',identifier):raise ValueError('invalid_factor_folder')
        observations=sorted((publications.enrich(identifier,r) for r in rows[identifier]),key=lambda r:(r['period_end'],canonical(r['dimensions']),r['available_at']))
        periods=sorted({r['period_end'] for r in observations});present=sum(r['value'] is not None for r in observations)
        if identifier=='sc_refinery_major':
            gaps=missing_refinery_thursdays(observations)
            if gaps:
                spec['gap_detail'].append('No Juyuan observation for these calendar Thursdays (release schedule unknown): '+', '.join(gaps))
        item=dict(spec,versioned_observation_count=len(observations),available_value_count=present,missing_value_count=len(observations)-present,
            coverage='missing' if not present else 'partial' if present<len(observations) or spec['gap_detail'] else 'available',
            source='; '.join(sorted({r['source'] for r in observations if r.get('source')})),
            period_coverage=dict(first_period=periods[0] if periods else None,last_period=periods[-1] if periods else None,unique_period_count=len(periods)))
        item['publication_coverage']=dict(published_at=sum(bool(r.get('published_at')) for r in observations),
            future_sentinels=sum(bool(r.get('published_at_is_sentinel')) for r in observations),policy=publications.signature)
        content=dict(version=VERSION,factor_id=identifier,rows=observations);raw=canonical(content).encode();sha=hashlib.sha256(raw).hexdigest()
        relative='captures/'+sha+'.json.gz';path=root/identifier/relative
        if not path.exists():
            path.parent.mkdir(parents=True,exist_ok=True)
            temporary=path.with_suffix('.tmp');temporary.write_bytes(gzip.compress(raw,compresslevel=1,mtime=0));temporary.replace(path)
        write_json(root/identifier/'definition.json',spec)
        manifest=dict(item,capture=relative,sha256=sha)
        write_json(root/identifier/'manifest.json',manifest);items.append(manifest)
        write_factor_readme(root/identifier,manifest)
    index=dict(version=VERSION,fingerprint=source_fingerprint,publication_metadata=publications.signature,updated_at=datetime.now(timezone.utc).isoformat(),
        items=sorted(items,key=lambda x:({'WTI':0,'SC':1,'Brent':2,'金融与宏观':3}.get(x['family'],9),x['name'],x['id'])))
    write_json(root/'_metadata/index.json',index)
    write_directory_readme(root,index)
    return index


def _text(path, content):
    if not path.exists() or path.read_text(encoding='utf-8') != content:
        path.write_text(content,encoding='utf-8')


def write_factor_readme(folder, spec):
    tags=', '.join(spec.get('requirement_tags',[])) or '不属于桌面三份原油清单'
    coverage=spec['period_coverage']
    lines=['# '+spec['name'],'',spec['english_name'],'',
        '- 因子名称：`'+spec['id']+'`','- 单位：'+spec['unit'],
        '- 频率：'+spec['frequency'],'- 数据需求标签：'+tags,
        '- 统计口径：'+spec['scope'],'- 数据状态：'+spec['coverage'],
        '- 版本化观测：'+str(spec['versioned_observation_count']),
        '- 观测日期：'+str(coverage['first_period'])+' 至 '+str(coverage['last_period']),'',
        '## 文件','',
        '- `definition.json`：这个因子的身份、单位、统计口径及来源字段。',
        '- `manifest.json`：当前数据版本、覆盖情况和 SHA256。',
        '- `captures/`：实际观测数据，按内容散列保存压缩 JSON；每份数据只包含本因子的值，合约、国家、来源保留为明确维度。',
        '- `published_at`：按已核验口径统一为 UTC+8 的发布时间；仅有日期时先在原时区补 23:59:59 再换算。空值记录标为 2099-12-31T23:59:59+08:00，值仍为 null。',
        '- 发布时间的原时区、推定标记与证据引用随行保存；正式证据位于 `../_metadata/publication_times/`。发布时间不替换原始抓取时间，也不认证历史首发版本。',
        '- 跨因子的原始供应商响应及时间证据保存在 `../_metadata/source_archives/`，原始内容和捕获时间不改写。','']
    if spec.get('gap_detail'):lines+=['## 已知缺口','',*['- '+str(x) for x in spec['gap_detail']],'']
    _text(folder/'README.md','\n'.join(lines))


def write_directory_readme(root,index):
    lines=['# Macro Factors','',
        '本目录直接按因子 ID 建立真实文件夹。每个因子保存自己的定义、观测数据、版本清单和说明。',
        '共有 '+str(len(index['items']))+' 个因子；缺失数据保持缺失，不以代理或零值填充。','',
        '`_metadata/` 统一保存总索引、桌面需求清单及跨因子的原始来源证据。原始响应可能同时包含多个指标，保留完整内容用于校验；因子数据位于各自目录。','',
        '各因子当前 capture 的 `published_at` 已接入 UTC+8 发布时间。`_metadata/publication_times/index.json` 指向独立的版本化时间登记及自包含证据，运行不依赖 tmp。空值用 2099-12-31T23:59:59+08:00 延后；实际抓取时钟与首发核验状态保持独立。','',
        '| 因子 | ID | 需求标签 | 数据状态 |','| --- | --- | --- | --- |']
    for r in index['items']:
        lines.append('| ['+r['name']+']('+r['id']+'/README.md) | `'+r['id']+'` | '+', '.join(r['requirement_tags'])+' | '+r['coverage']+' |')
    _text(root/'README.md','\n'.join(lines)+'\n')


def ensure():
    from front_end.factor_publications import PublicationTimes
    with LOCK:
        ROOT.mkdir(parents=True,exist_ok=True)
        (ROOT/'_metadata').mkdir(parents=True,exist_ok=True)
        with (ROOT/'_metadata/.refresh.lock').open('a+') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            stamp=fingerprint()
            try:index=json.loads((ROOT/'_metadata/index.json').read_text())
            except (OSError,ValueError):index={}
            if (index.get('fingerprint')!=stamp or index.get('version')!=VERSION
                    or index.get('publication_metadata')!=PublicationTimes().signature):
                index=materialize(source_fingerprint=stamp)
            return index


def catalog():
    from front_end.macro_news import catalog as legacy_catalog
    index=ensure()
    items=[{k:v for k,v in row.items() if k not in {'capture','sha256'}} for row in index['items']]
    return dict(status='ok',archive_api_version=2,layout_version=VERSION,updated_at=index['updated_at'],indicators=items,
        groups=[dict(id=family,name=family,factor_ids=[r['id'] for r in items if r['family']==family]) for family in ['WTI','SC','Brent','金融与宏观']],
        total=len(items),time_fields=legacy_catalog()['time_fields'])


def preview(identifier,start='0001-01-01',end='9999-12-31',limit=100,offset=0,contract='',source=''):
    date.fromisoformat(start);date.fromisoformat(end)
    if start>end or type(limit) is not int or not 1<=limit<=1000 or type(offset) is not int or not 0<=offset<=100000:raise ValueError('invalid_factor_filters')
    index=ensure();matches=[r for r in index['items'] if r['id']==identifier]
    if len(matches)!=1:raise ValueError('unknown_factor')
    spec=matches[0];path=(ROOT/identifier/spec['capture']).resolve()
    if not path.is_relative_to((ROOT/identifier).resolve()):raise ValueError('invalid_factor_capture')
    key=(str(path),path.stat().st_mtime_ns,path.stat().st_size)
    with LOCK:
        if key not in _CACHE:
            raw=gzip.decompress(path.read_bytes())
            if hashlib.sha256(raw).hexdigest()!=spec['sha256']:raise ValueError('factor_capture_hash_mismatch')
            content=json.loads(raw)
            if content['factor_id']!=identifier:raise ValueError('factor_capture_identity_mismatch')
            _CACHE.clear();_CACHE[key]=content['rows']
        rows=[r for r in _CACHE[key] if start<=r['period_end']<=end]
    latest={}
    for row in rows:
        key=(row['period_end'],canonical(row['dimensions']),row['source'])
        if key not in latest or timestamp(row['available_at'])>timestamp(latest[key]['available_at']):latest[key]=row
    values=list(latest.values())
    contracts=sorted({r['dimensions']['contract'] for r in values if r['dimensions'].get('contract')})
    if contract:values=[r for r in values if r['dimensions'].get('contract')==contract]
    sources=sorted({r['source_indicator'] for r in values})
    if source:values=[r for r in values if r['source_indicator']==source]
    values.sort(key=lambda r:(r['period_end'],r['available_at'],canonical(r['dimensions']),r['source']),reverse=True)
    periods=sorted({r['period_end'] for r in values})
    return dict(status='ok',archive_api_version=2,indicator={k:v for k,v in spec.items() if k not in {'capture','sha256'}},
        rows=values[offset:offset+limit],total=len(values),offset=offset,limit=limit,contracts=contracts,sources=sources,
        period_coverage=dict(first_period=periods[0] if periods else None,last_period=periods[-1] if periods else None,unique_period_count=len(periods)),
        field_coverage=dict(value=dict(present=sum(r['value'] is not None for r in values),missing=sum(r['value'] is None for r in values))),
        sort='date_desc',view='current_archive',historical_time_gate_applied=False)
