"""Remaining AU v0.1 factors, with source identities and native observations."""
import calendar
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import date, datetime, timedelta
import hashlib
import html
import io
import json
import re
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from front_end.slow_factors import decimal, source_date, response_rows, combined_publication

START = '2026-01-01'
GVZ_URL = 'https://cdn.cboe.com/api/global/us_indices/daily_prices/GVZ_History.csv'
FT_URL = 'https://markets.ft.com/data/commodities/tearsheet/historical?c=COMEX+Gold'
FT_RATIOS={
    'gold':dict(xid='1045492',symbol='GC.1:CMX',commodity='COMEX Gold',name='COMEX 黄金期货',unit='美元/金衡盎司',scale=1),
    'silver':dict(xid='1045598',symbol='US@SI.1:CMX',commodity='Silver 5000oz',name='COMEX 白银期货',unit='美元/金衡盎司',scale=1),
    'oil':dict(xid='1070572',symbol='CL.1:NYM',commodity='WTI Crude Oil',name='WTI 原油期货',unit='美元/桶',scale=1),
    'copper':dict(xid='1046328',symbol='US@HG.1:CMX',commodity='Copper',name='COMEX 铜期货',unit='美元/吨',scale=2204.6226218487757),
}
SOURCES = {
    'sofr': ('有担保隔夜融资利率SOFR:美国:日', 2, '%', '1', '%', 'SOFR'),
    'iorb': ('准备金余额利率(IORB):美国:日', 2, '%', '1', '%', 'IORB'),
    'cot_release': ('COMEX:期货:持仓数量:黄金:非商业多空净持仓:周(张)', 1, '张', '1', '张', '非商业净多头'),
    'comex': ('COMEX:库存:黄金:日(盎司)', 1, '盎司', '0.0000311034768', '吨', 'COMEX 黄金库存'),
    'shfe': ('期货仓单:黄金:总计:日(千克)', 1, '千克', '0.001', '吨', '上期所黄金仓单'),
    'assets': ('所有联储银行:资产:总资产:美国:周', 2, '百万美元', '0.001', '十亿美元', '美联储总资产'),
    'gold': ('伦敦市场:现货收盘价:黄金:日(美元/金衡盎司)', 1, '美元/金衡盎司', '1', '美元/金衡盎司', '伦敦现货黄金'),
    'silver': ('伦敦市场:现货收盘价:白银:日(美分/金衡盎司)', 1, '美分/金衡盎司', '0.01', '美元/金衡盎司', '伦敦现货白银'),
    'oil': ('现货价:西德克萨斯中级轻质原油(WTI):FOB库欣:美国:日(美元/桶)', 1, '美元/桶', '1', '美元/桶', 'WTI 库欣现货原油'),
    'copper': ('LME:现货结算价:铜:日(美元/吨)', 1, '美元/吨', '1', '美元/吨', 'LME 现货铜'),
}
CONFIG = {
    'sofr_iorb': dict(name='G7 美元流动性', code='SOFR − IORB', factor='G7', unit='bp', kind='value', frequency='daily', role='首选', sources=['sofr','iorb'], rule='利差 =（SOFR − IORB）× 100 bp；利差 < 0 且前一同源观测 > 5 bp 记 +1；利差 ≥ 10 bp 记 −1，其余记 0。只按共同观测日期连接。'),
    'gvz': dict(name='G9 黄金波动率', code='GVZ', factor='G9', unit='点', kind='index', frequency='daily', role='门槛', sources=[], rule='GVZ 日涨幅 ≥ 10% 时门槛 K 加 1；不计入方向总分 S，不产生多空分。'),
    'cftc_gold_net': dict(name='B2 CFTC 黄金非商业净多头', code='CFTC 088691', factor='B2', unit='张', kind='level', frequency='weekly', role='背景', sources=['cot_release'], rule='采用 Legacy Futures Only 黄金 088691；净多头 = 非商业多头 − 非商业空头。相邻周净持仓变化 / |上周净持仓| ≥ +10% 记 +1，≤ −10% 记 −1；上周为零时变化率缺失。有效期按来源发布日 10 天。'),
    'comex_gold_stock': dict(name='B3 COMEX 黄金库存', code='COMEX GOLD STOCK', factor='B3', unit='吨', kind='level', frequency='daily', role='首选', sources=['comex'], rule='相对 20 个观测间隔前的库存下降 ≥ 5% 记 +1，上升 ≥ 5% 记 −1，其余记 0。盎司换算成吨；不把注册仓单当总库存。'),
    'shfe_au_warrant': dict(name='B3 上期所黄金仓单', code='SHFE AU WARRANT', factor='B3', unit='吨', kind='level', frequency='daily', role='替代', sources=['shfe'], rule='B3 首选缺失时采用：相对 20 个观测间隔前的仓单下降 ≥ 5% 记 +1，上升 ≥ 5% 记 −1，其余记 0。千克换算成吨，不与 COMEX 库存相加。'),
    'comex_basis': dict(name='B4 黄金期现升水', code='GC.1 − LONDON SPOT', factor='B4', unit='美元/金衡盎司', kind='value', frequency='daily', role='背景', sources=['gold'], rule='升水 = FT/LSEG 第一近月黄金期货收盘 − 同日伦敦现货黄金收盘。高于含当日的连续 60 条共同观测均值 + 2 个样本标准差记 +1；低于均值 − 2 个标准差记 −1。非同步日收盘；不作为精确 EFP 报价。'),
    'fed_cycle': dict(name='B6 美联储周期', code='FOMC', factor='B6', unit='%', kind='percentage', frequency='event', role='背景', sources=[], rule='依据 FOMC 正式声明中实际目标区间的上调 / 下调判定加息 / 降息周期；维持利率时沿用最近一次明确调整方向，加息记 −1、降息记 +1。点阵图展示同一预测年份相对上次 SEP 的变化，不用反对票或新闻措辞替代正式决定；方向冲突时保留说明。有效期到下一次议息。'),
    'fed_total_assets': dict(name='B7 美联储总资产', code='FED TOTAL ASSETS', factor='B7', unit='十亿美元', kind='level', frequency='weekly', role='背景', sources=['assets'], rule='相邻周美联储总资产增加记 +1，减少记 −1，不变记 0；百万美元换算为十亿美元。有效期按来源发布日 10 天。'),
    'gold_ratios': dict(name='R5 黄金避险比价', code='GOLD RATIOS', factor='R5', unit='个', kind='value', frequency='daily', role='格局', sources=[], rule='分别计算金银比、金油比、金铜比，统一采用 FT/LSEG 第一近月期货历史。与各自过去 5 个自然年的实际观测均值比较，不含当日；三项都高于均值记 +1，三项都低于记 −1，其余记 0。任一项缺少 5 年跨度或同日输入时不计分。'),
}
SPECS = {key:dict(id=key, **{k:c[k] for k in ('name','code','factor','unit','kind','frequency','role')}, calculation_version=1)
         for key,c in CONFIG.items()}


def download(url, maximum=4_000_000):
    try:
        with urlopen(Request(url, headers={'User-Agent':'Mozilla/5.0', 'Accept':'application/json,text/csv,text/html,*/*'}), timeout=25) as response:
            data = response.read(maximum + 1)
        if len(data) > maximum:
            raise ValueError('source_too_large')
        return dict(url=url, text=data.decode('utf-8'), sha256=hashlib.sha256(data).hexdigest())
    except (OSError, UnicodeError, ValueError):
        raise RuntimeError('factor_source_download_failed') from None


def checked_text(raw, url=None):
    text = raw.get('text')
    if url and raw.get('url') != url or not isinstance(text,str) or hashlib.sha256(text.encode()).hexdigest() != raw.get('sha256'):
        raise ValueError('factor_source_integrity_failed')
    return text.lstrip('\ufeff')


def ft_closes(document):
    """Use the supplied close even when an illiquid nearby has no OHLC range."""
    body=json.loads(document)
    if not isinstance(body.get('html'),str):raise ValueError('missing_ft_table')
    values={}
    for fragment in re.findall(r'<tr\b[^>]*>(.*?)</tr>',body['html'],re.S|re.I):
        cells=[]
        for cell in re.findall(r'<td\b[^>]*>(.*?)</td>',fragment,re.S|re.I):
            preferred=re.search(r'<span[^>]*class="[^"]*mod-ui-hide-small-below[^"]*"[^>]*>(.*?)</span>',cell,re.S)
            cells.append(html.unescape(re.sub(r'<[^>]*>','',preferred[1] if preferred else cell)).strip())
        if len(cells)!=6:continue
        try:
            d=datetime.strptime(cells[0],'%A, %B %d, %Y').date().isoformat();value=decimal(cells[4].replace(',',''))
            if value is not None:values[d]=dict(trading_date=d,close=float(value))
        except ValueError:continue
    if not values:raise ValueError('no_valid_ft_closes')
    return [values[d] for d in sorted(values)]


def macro_fetch(client, key, start, end):
    name, source_type, *_ = SOURCES[key]
    batches = []
    while start <= end:
        month = ((start.month-1)//3+1)*3+1
        following = date(start.year+1,1,1) if month > 12 else date(start.year,month,1)
        stop = min(end,following-timedelta(days=1))
        args = dict(indicator_name=name,indicator_type=source_type,start_date=start.strftime('%Y%m%d'),end_date=stop.strftime('%Y%m%d'))
        batches.append(dict(arguments=args,response=client._rpc('tools/call',dict(name='macro_indicator_data',arguments=args))))
        start = following
    return dict(name=name,batches=batches)


def fetch(client, identifier, at):
    config = CONFIG[identifier]
    if identifier == 'gvz':
        return dict(official=download(GVZ_URL))
    if identifier == 'fed_cycle':
        from front_end.policy_calendar import fetch_policy
        return fetch_policy(at)
    today = at.astimezone(ZoneInfo('Asia/Shanghai')).date()
    if identifier == 'gold_ratios':
        def get_product(item):
            key,spec=item;page='https://markets.ft.com/data/commodities/tearsheet/historical?'+urlencode(dict(c=spec['commodity']))
            result=dict(identity=dict(spec),metadata=download(page),batches=[])
            # The public table allows one year's data per request.
            for year in range(2020,today.year+1):
                lo=date(year,1,1);hi=min(today,date(year,12,31))
                args=dict(startDate=lo.strftime('%Y/%m/%d'),endDate=hi.strftime('%Y/%m/%d'),symbol=spec['xid'])
                result['batches'].append(dict(start=lo.isoformat(),end=hi.isoformat(),response=download('https://markets.ft.com/data/equities/ajax/get-historical-prices?'+urlencode(args))))
            return key,result
        with ThreadPoolExecutor(max_workers=4) as pool:return dict(ft_sources=dict(pool.map(get_product,FT_RATIOS.items())))
    start = date(2020,1,1) if identifier == 'gold_ratios' else date(2019,12,1) if config['frequency']=='weekly' else date(2025,10,1)
    result = {'sources':{}}
    for key in config['sources']:
        try:
            result['sources'][key] = macro_fetch(client,key,start,today)
        except RuntimeError:
            result['sources'][key] = dict(error='source_unavailable')
    if identifier == 'cftc_gold_net':
        args={'$select':'market_and_exchange_names,report_date_as_yyyy_mm_dd,cftc_contract_market_code,noncomm_positions_long_all,noncomm_positions_short_all,futonly_or_combined',
              '$where':"cftc_contract_market_code='088691' AND report_date_as_yyyy_mm_dd>='2019-12-01T00:00:00'",'$order':'report_date_as_yyyy_mm_dd ASC','$limit':'1000'}
        result['official'] = download('https://publicreporting.cftc.gov/resource/6dca-aqww.json?'+urlencode(args))
    if identifier == 'comex_basis':
        args=dict(startDate=start.strftime('%Y/%m/%d'),endDate=today.strftime('%Y/%m/%d'),symbol='1045492')
        result['futures'] = download('https://markets.ft.com/data/equities/ajax/get-historical-prices?'+urlencode(args))
        result['futures']['identity'] = dict(symbol='GC.1:CMX',xid='1045492',method='first_nearby_unadjusted',unit='USD/troy ounce')
    return result


def deltas(bars, weekly=False):
    previous = None
    for b in bars:
        valid = previous is not None and (not weekly or (date.fromisoformat(b['date'])-date.fromisoformat(previous['date'])).days==7)
        prior = decimal(previous['close']) if valid else None
        value = decimal(b['close'])
        change = value-prior if prior is not None else None
        b.update(period=b['date'], prev_close=float(prior) if prior is not None else None,
            previous_date=previous['date'] if valid else None, change=float(change) if change is not None else None,
            change_pct=float(change/abs(prior)*100) if prior not in (None,0) else None)
        previous=b
    return bars


def macro_normalize(raw,key,today):
    config=SOURCES[key];name,_,unit,scale,out_unit,label=config
    if raw.get('name')!=name or raw.get('error'):
        raise ValueError('wrong_macro_source')
    values,conflicts,providers={},set(),set()
    for batch in raw.get('batches',[]):
        rows=response_rows(batch['response'])
        if len(rows)>=100:raise ValueError('factor_history_truncated')
        lo,hi=source_date(batch['arguments']['start_date']),source_date(batch['arguments']['end_date'])
        for row in rows:
            if row.get('indicator_name')!=name or row.get('unit')!=unit:raise ValueError('wrong_factor_series_or_unit')
            d=source_date(row.get('end_date')); pub=source_date(row['publish_date']) if row.get('publish_date') else None
            value=decimal(row.get('value'))
            if not lo<=d<=min(hi,today) or pub and pub>today or value is None:continue
            if key not in ('cot_release','oil') and value<0:continue
            b=dict(date=d,close=float(value*decimal(scale)),published_date=pub if not pub or pub>=d else None,
                   source_published_at=row.get('publish_date'),is_current_date=d==today)
            if d in values and values[d]!=b:conflicts.add(d)
            values[d]=b
            if row.get('info_source'):providers.add(row['info_source'])
    bars=[values[d] for d in sorted(values) if d not in conflicts]
    if not bars:raise ValueError('no_valid_factor_source')
    return dict(name=label,unit=out_unit,kind='percentage' if unit=='%' else 'level',frequency='daily',
                bars=deltas(bars),providers=sorted(providers),conflicts=sorted(conflicts))


def ratio_bars(left,right,operation):
    a={b['date']:b for b in left};b={b['date']:b for b in right};result=[]
    for d in sorted(a.keys() & b.keys()):
        value=operation(decimal(a[d]['close']),decimal(b[d]['close']))
        if value is None:continue
        result.append(dict(date=d,close=float(value),published_date=combined_publication([a[d],b[d]]),
            is_current_date=a[d].get('is_current_date',False) or b[d].get('is_current_date',False),
            inputs={'left':a[d]['close'],'right':b[d]['close']}))
    deltas(result)
    # Never bridge a different input's intervening observation for a daily delta.
    for row in result:
        if row['previous_date'] and not a[row['date']].get('previous_date')==b[row['date']].get('previous_date')==row['previous_date']:
            row.update(prev_close=None,previous_date=None,change=None,change_pct=None)
    return result


def gvz_bars(raw,today):
    reader=csv.DictReader(io.StringIO(checked_text(raw,GVZ_URL)))
    if reader.fieldnames!=['DATE','GVZ']:raise ValueError('gvz_schema_changed')
    values={}
    for r in reader:
        d=datetime.strptime(r['DATE'],'%m/%d/%Y').date().isoformat();v=decimal(r['GVZ'])
        if '2025-12-01'<=d<=today and v is not None and v>=0:
            values[d]=dict(date=d,close=float(v),published_date=None,is_current_date=d==today)
    return deltas([values[d] for d in sorted(values)])


def cot_bars(raw,release,today):
    rows=json.loads(checked_text(raw));values={};longs=[];shorts=[]
    if len(rows)>=1000:raise ValueError('cot_history_truncated')
    publications={b['date']:b for b in release['bars']} if release else {}
    for r in rows:
        if r.get('cftc_contract_market_code')!='088691' or r.get('futonly_or_combined')!='FutOnly' or r.get('market_and_exchange_names')!='GOLD - COMMODITY EXCHANGE INC.':raise ValueError('wrong_cot_market_or_report')
        d=r['report_date_as_yyyy_mm_dd'][:10];long=decimal(r['noncomm_positions_long_all']);short=decimal(r['noncomm_positions_short_all'])
        if d>today or long is None or short is None or min(long,short)<0:continue
        net=long-short;pub=publications.get(d)
        if pub and decimal(pub['close'])!=net:continue
        values[d]=dict(date=d,close=float(net),published_date=pub.get('published_date') if pub else None,is_current_date=False,
                      inputs={'long':float(long),'short':float(short)},details=[['非商业多头',float(long),'张'],['非商业空头',float(short),'张']])
        longs.append(dict(values[d],close=float(long)));shorts.append(dict(values[d],close=float(short)))
    return deltas([values[d] for d in sorted(values)],True),deltas(longs,True),deltas(shorts,True)


def rolling_inventory(bars):
    for i,b in enumerate(bars):
        prior=bars[i-20] if i>=20 else None
        change=(decimal(b['close'])/decimal(prior['close'])-1)*100 if prior and prior['close']>0 else None
        b.update(change_20d_pct=float(change) if change is not None else None,baseline_20d_date=prior['date'] if prior else None,
                 reference_score=None if change is None else 1 if change<=-5 else -1 if change>=5 else 0,
                 details=[['20 个观测间隔变化',float(change) if change is not None else None,'%']])


def five_years(bars):
    for i,b in enumerate(bars):
        d=date.fromisoformat(b['date'])
        try:start=d.replace(year=d.year-5)
        except ValueError:start=d.replace(year=d.year-5,day=28)
        window=[x for x in bars[:i] if start.isoformat()<=x['date']<b['date']]
        complete=bars[0]['date']<=start.isoformat() and bool(window)
        mean=sum(decimal(x['close']) for x in window)/len(window) if complete else None
        b.update(mean5y=float(mean) if mean is not None else None,window_start=start.isoformat(),window_count=len(window),
                 above_mean=None if mean is None else decimal(b['close'])>mean,
                 below_mean=None if mean is None else decimal(b['close'])<mean,
                 details=[['过去 5 年均值',float(mean) if mean is not None else None,'倍'],['均值样本数',len(window),'个']])


def ft_normalize(raw,key,today):
    spec=FT_RATIOS[key]
    if raw.get('identity')!=spec:raise ValueError('wrong_futures_identity')
    page=checked_text(raw['metadata'])
    configs=[json.loads(html.unescape(x)) for x in re.findall(r'data-mod-config="([^"]+)"',page)]
    if not any(x.get('xid')==spec['xid'] and x.get('symbol')==spec['symbol'] for x in configs) or 'Price (USD)' not in page:
        raise ValueError('unverified_ft_symbol_or_currency')
    values,conflicts={},set()
    for batch in raw['batches']:
        bars=ft_closes(checked_text(batch['response']))
        for b in bars:
            d=b['trading_date']
            if not batch['start']<=d<=min(today,batch['end']):continue
            value=b['close']*spec['scale']
            if key!='oil' and value<=0:continue
            if d in values and values[d]['close']!=value:conflicts.add(d)
            values[d]=dict(date=d,close=value,published_date=None,is_current_date=d==today)
    bars=deltas([values[d] for d in sorted(values) if d not in conflicts])
    if not bars:raise ValueError('no_valid_futures_history')
    return dict(name=spec['name'],unit=spec['unit'],kind='level',frequency='daily',bars=bars,providers=['FT / LSEG 第一近月期货'],conflicts=sorted(conflicts))


def normalize(raw,at,identifier):
    c,spec=CONFIG[identifier],SPECS[identifier];today=at.astimezone(ZoneInfo('Asia/Shanghai')).date().isoformat()
    components={};missing=[];views=[];extra=[]
    def view(key,name,bars,unit,kind='level',frequency='daily'):
        return dict(id=key,name=name,bars=[b for b in bars if b['date']>=('2020-01-01' if frequency=='weekly' else START)],unit=unit,kind=kind,frequency=frequency,digits=4 if unit=='倍' else 2)
    for key in c['sources']:
        try:components[key]=macro_normalize(raw.get('sources',{}).get(key,{}),key,today)
        except (KeyError,TypeError,ValueError):missing.append(key)
    if identifier=='gold_ratios':
        for key in FT_RATIOS:
            try:components[key]=ft_normalize(raw.get('ft_sources',{}).get(key,{}),key,today)
            except (KeyError,TypeError,ValueError):missing.append(key)
    bars=[]
    if identifier=='gvz':
        bars=gvz_bars(raw['official'],today)
        for b in bars:b.update(reference_score=None,threshold_increment=1 if b['change_pct'] is not None and b['change_pct']>=10 else 0 if b['change_pct'] is not None else None)
    elif identifier=='fed_cycle':
        from front_end.policy_calendar import normalize_policy
        bars,views,extra=normalize_policy(raw,at)
    elif identifier=='cftc_gold_net':
        bars,longs,shorts=cot_bars(raw['official'],components.get('cot_release'),today)
        for b in bars:b['reference_score']=None if b['change_pct'] is None else 1 if b['change_pct']>=10 else -1 if b['change_pct']<=-10 else 0
        views=[view('long','非商业多头',longs,'张','level','weekly'),view('short','非商业空头',shorts,'张','level','weekly')]
        extra.append('CFTC 为周二持仓快照；发布日期来自匹配数值的供应商标注，可能晚于 CFTC 实际发布，不按周五日历推造历史发布时间。')
    elif identifier in ('comex_gold_stock','shfe_au_warrant','fed_total_assets'):
        if not missing:bars=components[c['sources'][0]]['bars']
        if identifier=='fed_total_assets':
            deltas(bars,True)
            for b in bars:b['reference_score']=None if b['change'] is None else 1 if b['change']>0 else -1 if b['change']<0 else 0
        else:rolling_inventory(bars)
    elif identifier=='sofr_iorb':
        if not missing:
            bars=ratio_bars(components['sofr']['bars'],components['iorb']['bars'],lambda a,b:(a-b)*100)
            # IORB has calendar-day values; compare adjacent SOFR business observations.
            deltas(bars)
            sofr_previous={b['date']:b.get('previous_date') for b in components['sofr']['bars']}
            for b in bars:
                if b['previous_date']!=sofr_previous.get(b['date']):b.update(prev_close=None,previous_date=None,change=None,change_pct=None)
            for b in bars:b['reference_score']=-1 if b['close']>=10 else 1 if b['close']<0 and b['prev_close'] is not None and b['prev_close']>5 else 0 if b['prev_close'] is not None else None
        views=[view(key,co['name'],co['bars'],co['unit'],'percentage') for key,co in components.items()]
        extra.append('SOFR 为交易日的隔夜回购利率，通常次一美国营业日约 08:00 ET 发布；观察日期不是公开日期。IORB 的周末日值不会填入缺少 SOFR 的日期。')
    elif identifier=='comex_basis':
        identity=dict(symbol='GC.1:CMX',xid='1045492',method='first_nearby_unadjusted',unit='USD/troy ounce')
        if raw.get('futures',{}).get('identity')!=identity:raise ValueError('unverified_nearby_contract')
        futures=ft_closes(checked_text(raw['futures']))
        futures=deltas([dict(date=b['trading_date'],close=b['close'],published_date=None,is_current_date=b['trading_date']==today) for b in futures if b['trading_date']<=today])
        if 'gold' in components:
            bars=ratio_bars(futures,components['gold']['bars'],lambda a,b:a-b)
            for i,b in enumerate(bars):
                values=[decimal(x['close']) for x in bars[max(0,i-59):i+1]]
                mean=sum(values)/60 if len(values)==60 else None
                std=(sum((x-mean)**2 for x in values)/59).sqrt() if mean is not None else None
                b.update(mean60=float(mean) if mean is not None else None,std60=float(std) if std is not None else None,
                    reference_score=None if mean is None else 1 if decimal(b['close'])>mean+2*std else -1 if decimal(b['close'])<mean-2*std else 0,
                    details=[['近月期货',b['inputs']['left'],c['unit']],['伦敦现货',b['inputs']['right'],c['unit']],['60 日均值',float(mean) if mean is not None else None,c['unit']],['样本标准差',float(std) if std is not None else None,c['unit']]])
        views=[view('futures','COMEX 黄金第一近月',futures,c['unit'])]+[view('spot',co['name'],co['bars'],co['unit']) for co in components.values()]
        extra.append('期货采用 FT/LSEG GC.1:CMX 第一近月未复权序列，保留换月跳空；其日收盘与伦敦现货收盘并非同一时刻。')
    elif identifier=='gold_ratios':
        ratios={}
        for key,name in [('silver','金银比'),('oil','金油比'),('copper','金铜比')]:
            if 'gold' not in components or key not in components:continue
            values=ratio_bars(components['gold']['bars'],components[key]['bars'],lambda a,b:a/b if b>0 else None)
            five_years(values);ratios[key]={b['date']:b for b in values}
            views.append(view(key,name,values,'倍','value'))
        if len(ratios)==3:
            for d in sorted(set.intersection(*(set(x) for x in ratios.values()))):
                inputs=[ratios[key][d] for key in ('silver','oil','copper')]
                valid=all(x['above_mean'] is not None for x in inputs)
                if not valid:continue
                count=sum(x['above_mean'] for x in inputs);below=sum(x['below_mean'] for x in inputs)
                bars.append(dict(date=d,close=count,published_date=combined_publication(inputs),is_current_date=d==today,
                    reference_score=1 if count==3 else -1 if below==3 else 0,
                    details=[[name,ratios[key][d]['close'],'倍'] for key,name in [('silver','金银比'),('oil','金油比'),('copper','金铜比')]]))
            deltas(bars)
        extra.append('长期窗口已按用户选择设为过去 5 个自然年，不含当日；均值只使用实际观测，不填补缺日。四项统一采用 FT/LSEG 第一近月未复权期货历史，不与短期现货序列拼接。铜由美元/磅换算为美元/吨；金油比为桶/金衡盎司，金铜比为吨/金衡盎司，页面以价格数值比展示。负油价或零分母不计算比值。')
    bars=[b for b in bars if b['date']>=('2020-01-01' if c['frequency']=='weekly' else START)]
    primary=dict(id='value',name=c['name']+' · 目标区间中点' if identifier=='fed_cycle' else c['name'],bars=bars,unit=c['unit'],kind=c['kind'],frequency=c['frequency'],digits=0 if c['unit']=='个' else 3 if identifier=='fed_cycle' else 2)
    views=[primary]+views
    if not any(v['bars'] for v in views):raise ValueError('no_valid_factor_history')
    completed=[b for b in bars if not b.get('is_current_date')]
    latest=completed[-1] if completed else None
    reference=dict(factor=c['factor'],role=c['role'],date=latest['date'],period=latest['date'],score=latest.get('reference_score'),published_date=latest.get('published_date')) if latest else None
    if reference and identifier=='gvz':reference['threshold_increment']=latest.get('threshold_increment')
    validity=10 if c['frequency']=='weekly' else 5 if c['factor']=='B3' or c['factor']=='B4' else 1
    if reference:
        reference['validity_days']=validity
        if reference['published_date']:reference['valid_until']=(date.fromisoformat(reference['published_date'])+timedelta(days=validity)).isoformat()
        if identifier=='fed_cycle':reference.update(valid_until=None,validity_days=None,
            valid_until_meeting_date=raw.get('next_meeting_date'),valid_until_timezone='America/New_York')
    notes=['按来源实际统计日期展示，不填补缺失观测。参考分只取已结束统计期；发布日期与精确可用时间分别看待。',
           '当前下载包含历史修订值，历史公开时间和版本尚未完整核验，尚未进入冻结回测。']+extra
    if missing:notes.append('缺少输入：'+ '、'.join(missing)+'；仅展示已有原始输入，不推造组合结果。')
    source=dict(name='FT / LSEG' if identifier=='gold_ratios' else 'Cboe' if identifier=='gvz' else 'Federal Reserve' if identifier=='fed_cycle' else 'CFTC / NeoData' if identifier=='cftc_gold_net' else 'FT / NeoData' if identifier=='comex_basis' else 'NeoData',
        url=FT_URL if identifier=='gold_ratios' else GVZ_URL if identifier=='gvz' else 'https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm' if identifier=='fed_cycle' else 'https://publicreporting.cftc.gov/' if identifier=='cftc_gold_net' else FT_URL if identifier=='comex_basis' else 'https://neodata.tencent.com/',
        original_sources=sorted({p for co in components.values() for p in co['providers']}))
    return dict(indicator=dict(spec),bars=bars,views=views,components=components,reference=reference,rule=c['rule'],source=source,notes=notes,
        data_as_of=bars[-1]['date'] if bars else max(v['bars'][-1]['date'] for v in views if v['bars']),fetched_at=at.isoformat(),
        history_coverage=dict(requested_start='2020-01-01' if c['frequency']=='weekly' else START,available_start=bars[0]['date'] if bars else None,available_end=bars[-1]['date'] if bars else None,bar_count=len(bars)),
        availability=dict(time_gate_eligible=False,historical_publication_times_verified=False,native_frequency=c['frequency'],missing_components=missing,observed_at=at.isoformat()))
