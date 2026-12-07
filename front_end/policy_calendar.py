"""Official FOMC decisions and a source-backed US release calendar."""
import calendar
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
import html
import json
from pathlib import Path
import re
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

from front_end.remaining_factors import download, checked_text, deltas
from front_end.slow_factors import decimal, response_rows

FED_URL='https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm'
BLS_URL='https://www.bls.gov/schedule/2026/home.htm'
SPEC=dict(id='economic_calendar',name='美国事件日历',code='CPI / NFP / FOMC',unit='事件',kind='calendar',frequency='event',calculation_version=1)


def text(fragment):
    return ' '.join(html.unescape(re.sub(r'<[^>]*>',' ',fragment)).replace('\u2011','-').replace('\u2010','-').split())


def meetings(document):
    headings=list(re.finditer(r'<h4[^>]*>.*?(\d{4}) FOMC Meetings.*?</h4>',document,re.S))
    result=[]
    for i,h in enumerate(headings):
        year=int(h.group(1));section=document[h.end():headings[i+1].start() if i+1<len(headings) else len(document)]
        starts=[x for x in re.finditer(r'<div[^>]*class="([^"]*)"[^>]*>',section) if 'fomc-meeting' in x.group(1).split()]
        for j,s in enumerate(starts):
            fragment=section[s.end():starts[j+1].start() if j+1<len(starts) else len(section)]
            month=re.search(r'class="[^"]*fomc-meeting__month[^"]*"[^>]*>(.*?)</div>',fragment,re.S)
            days=re.search(r'class="[^"]*fomc-meeting__date[^"]*"[^>]*>(.*?)</div>',fragment,re.S)
            if not month or not days:continue
            month_name=text(month.group(1)).split('/')[-1].strip();month_num=[x[:3].lower() for x in calendar.month_name].index(month_name[:3].lower())
            stamp=date(year,month_num,int(re.findall(r'\d+',text(days.group(1)))[-1])).isoformat()
            links=[html.unescape(v) for v in re.findall(r'href="([^"]+)"',fragment)]
            statement=next((urljoin(FED_URL,u) for u in links if re.fullmatch(r'/newsevents/pressreleases/monetary\d{8}a.htm',u)),None)
            sep=next((urljoin(FED_URL,u) for u in links if re.fullmatch(r'/monetarypolicy/fomcprojtabl\d{8}.htm',u)),None)
            result.append(dict(date=stamp,statement_url=statement,sep_url=sep,strategy_only='Monetary Policy Strategy Meeting' in text(fragment) or 'notation vote' in text(days.group(1)).lower()))
    if not result:raise ValueError('fed_calendar_schema_changed')
    return sorted(result,key=lambda r:r['date'])


def fetch_policy(at):
    official=download(FED_URL);m=meetings(checked_text(official,FED_URL));today=at.astimezone(ZoneInfo('America/New_York')).date().isoformat()
    wanted=[u for x in m if '{}-01-01'.format(at.year-2)<=x['date']<=today and not x['strategy_only'] for u in (x['statement_url'],x['sep_url']) if u]
    def get(u):
        try:return u,download(u)
        except RuntimeError:return u,dict(error='document_unavailable',url=u)
    with ThreadPoolExecutor(max_workers=4) as pool:documents=dict(pool.map(get,dict.fromkeys(wanted)))
    return dict(calendar=official,documents=documents,next_meeting_date=next((x['date'] for x in m if x['date']>today and not x['strategy_only']),None))


def number(value):
    value=value.strip().replace('¼','-1/4').replace('½','-1/2').replace('¾','-3/4')
    m=re.fullmatch(r'(\d+)[- ](\d+)/(\d+)',value)
    if m:return int(m[1])+int(m[2])/int(m[3])
    return float(value)


def statement(document,day):
    paragraphs=[text(x) for x in re.findall(r'<p(?:\s[^>]*)?>(.*?)</p>',document,re.S)]
    rate=r'(\d+(?:[- ]\d+/\d+|[¼½¾])?)'
    pattern=r'target range for the federal funds rate.{0,100}?\s+(?:at|to|of)\s+'+rate+r'\s+to\s+'+rate+r'\s+percent'
    matches=[(p,re.search(pattern,p,re.I)) for p in paragraphs]
    paragraph,match=next(((p,m) for p,m in matches if m),('',None))
    release=re.search(r'For release at\s+(\d{1,2}):(\d{2})\s*([ap])\.m\.\s*(EDT|EST)',text(document),re.I)
    if not match or not release:raise ValueError('fed_statement_schema_changed')
    low,high=number(match[1]),number(match[2])
    if not 0<=low<=high<=25:raise ValueError('invalid_target_range')
    hour=int(release[1])%12+(12 if release[3].lower()=='p' else 0)
    published=datetime.fromisoformat(day).replace(hour=hour,minute=int(release[2]),tzinfo=ZoneInfo('America/New_York'))
    if published.tzname()!=release[4].upper():raise ValueError('fed_release_timezone_conflict')
    return dict(date=day,close=(low+high)/2,lower=low,upper=high,published_date=day,
        published_at=published.astimezone(timezone.utc).isoformat(),is_current_date=False,
        action=next((v for v in ('maintain','raise','lower','increase','reduce') if re.search(r'\b'+v+r'\b',paragraph[:match.start()],re.I)),None))


def projection(document,day):
    header=re.search(r'<th\b[^>]*id="(?:xt1b1|xb1)"[^>]*>(.*?)</th>',document,re.S)
    if not header or text(header[1])!=day[:4]:raise ValueError('unverified_projection_forecast_year')
    rows=re.findall(r'<tr\b[^>]*>(.*?)</tr>',document,re.S)
    for i,row in enumerate(rows):
        if not re.search(r'>\s*Federal funds rate\s*</th>',row):continue
        cells=re.findall(r'<td\b[^>]*>(.*?)</td>',row,re.S)
        values=[decimal(text(x)) for x in cells]
        prev_cells=re.findall(r'<td\b[^>]*>(.*?)</td>',rows[i+1],re.S) if i+1<len(rows) and 'projection' in text(rows[i+1]).lower() else []
        previous=decimal(text(prev_cells[0])) if prev_cells else None
        if not values or values[0] is None:continue
        median=values[0];change=median-previous if previous is not None else None
        return dict(date=day,close=float(median),published_date=day,is_current_date=False,
            previous_projection=float(previous) if previous is not None else None,
            projection_direction=-1 if change is not None and change>0 else 1 if change is not None and change<0 else 0 if change is not None else None,
            forecast_year=int(day[:4]),details=[['上次同年度预测',float(previous) if previous is not None else None,'%']])
    raise ValueError('fed_projection_schema_changed')


def normalize_policy(raw,at):
    m=meetings(checked_text(raw['calendar'],FED_URL));today=at.date().isoformat();decisions=[];projections=[];missing=[]
    for x in m:
        if not '{}-01-01'.format(at.year-2)<=x['date']<=today or x['strategy_only']:continue
        for key,parser,target in [('statement_url',statement,decisions),('sep_url',projection,projections)]:
            url=x[key]
            if not url:continue
            try:
                row=parser(checked_text(raw.get('documents',{}).get(url,{}),url),x['date'])
                row['source_url']=url
                if key=='statement_url' and datetime.fromisoformat(row['published_at'])>at:continue
                target.append(row)
            except (ValueError,KeyError,TypeError):missing.append(url)
    deltas(decisions);deltas(projections);cycle=None;prior=None
    for b in decisions:
        if prior:
            if b['upper']>prior['upper'] or b['lower']>prior['lower']:cycle=-1
            elif b['upper']<prior['upper'] or b['lower']<prior['lower']:cycle=1
        sep=next((p for p in reversed(projections) if p['date']<=b['date']),None)
        dot=sep.get('projection_direction') if sep else None
        conflict=cycle is not None and dot is not None and cycle*dot==-1
        b.update(cycle_score=cycle,reference_score=None if conflict else cycle,sep_direction=dot,
            cycle_name='加息周期' if cycle==-1 else '降息周期' if cycle==1 else '方向待确认',projection_conflict=conflict,
            details=[['目标下限',b['lower'],'%'],['目标上限',b['upper'],'%'],
                     ['点阵图当年末中位数',sep['close'] if sep else None,'%'],
                     ['上次同年度预测',sep.get('previous_projection') if sep else None,'%']])
        prior=b
    decisions=[b for b in decisions if b['date']>='2026-01-01']
    views=[dict(id='projections',name='点阵图当年末利率中位数',frequency='event',unit='%',kind='percentage',bars=[b for b in projections if b['date']>='2026-01-01'])]
    notes=['目标区间取正式决定，不从反对票推断加息；点阵图为参与者预测而非已实施政策。同年度预测上调 / 下调分别标为偏鹰 / 偏鸽，保持不变不改变周期。周期与点阵图方向冲突时参考分缺失。']
    if missing:notes.append('{} 份政策文件未能解析；未补造决定或预测。'.format(len(missing)))
    if not decisions:raise ValueError('no_verified_fomc_decisions')
    return decisions,views,notes


def fetch_calendar(client,at):
    year=at.astimezone(ZoneInfo('Asia/Shanghai')).year
    batches=[]
    for query in ('CPI','非农','联邦基金'):
        # Monthly windows avoid an undocumented result cap or one topic crowding out another.
        for month in range(1,13):
            lo=date(year,month,1);hi=date(year,month,calendar.monthrange(year,month)[1])
            args=dict(query=query,country='美国',start_date=lo.isoformat(),end_date=hi.isoformat())
            try:batches.append(dict(arguments=args,response=client._rpc('tools/call',dict(name='get_macro_economic_calendar',arguments=args))))
            except RuntimeError:batches.append(dict(arguments=args,error='source_unavailable'))
    try:fed=download(FED_URL)
    except RuntimeError:fed=dict(error='source_unavailable')
    snapshot=json.loads((Path(__file__).parent/'source_calendars/bls-2026.json').read_text())
    try:
        bls=download('https://www.bls.gov/schedule/{}/home.htm'.format(year))
        parse_bls_calendar(checked_text(bls),year,at)
    except RuntimeError:bls=dict(error='bls_direct_http_unavailable',verified_snapshot=snapshot)
    except ValueError:bls=dict(error='bls_calendar_schema_unverified',verified_snapshot=snapshot)
    return dict(batches=batches,fed=fed,bls=bls,bls_snapshot=snapshot)


def parse_bls_calendar(document,year,at):
    visible=text(document)
    if 'Eastern Time' not in visible:raise ValueError('unverified_bls_timezone')
    pattern=r'('+'|'.join(calendar.month_name[1:])+r')\s+(\d{1,2}),?\s+(\d{4})\s+(\d{1,2}):(\d{2})\s+AM\s+(Consumer Price Index|Employment Situation)\b'
    events=[]
    for m in re.finditer(pattern,visible):
        if int(m[3])!=year:continue
        d=date(year,list(calendar.month_name).index(m[1]),int(m[2]))
        events.append(dict(kind='CPI' if m[6]=='Consumer Price Index' else 'NFP',date=d.isoformat(),time='{:02d}:{}'.format(int(m[4])%12,m[5])))
    if not events or not {'CPI','NFP'}<={e['kind'] for e in events}:raise ValueError('bls_calendar_schema_changed')
    return dict(source_url='https://www.bls.gov/schedule/{}/home.htm'.format(year),verified_at=at.isoformat(),timezone='America/New_York',events=events)


def calendar_rows(raw):
    result=[];failures=0
    for batch in raw.get('batches',[]):
        try:
            rows=response_rows(batch['response'])
            if len(rows)>=100:raise ValueError('calendar_response_truncated')
            for r in rows:
                if r.get('region')!='美国':continue
                name=r.get('name','')
                kind='CPI' if 'CPI年率未季调' in name and '核心' not in name and '能源' not in name else 'NFP' if '非农就业人口变动季调后' in name and '私营' not in name else 'FOMC' if '联邦基金利率目标上限' in name else None
                if not kind:continue
                d=date.fromisoformat(r['date'].replace('/','-'))
                if not batch['arguments']['start_date']<=d.isoformat()<=batch['arguments']['end_date']:continue
                dt=datetime.fromisoformat(d.isoformat()+'T'+r['time']).replace(tzinfo=ZoneInfo('Asia/Shanghai'))
                result.append(dict(kind=kind,timestamp=dt.astimezone(timezone.utc).isoformat(),provider_name=name))
        except (ValueError,KeyError,TypeError):failures+=1
    return result,failures


def normalize_calendar(raw,at):
    provider,failures=calendar_rows(raw);events={};conflicts=[]
    def add(kind,stamp,url,basis,known_at,verified=True):
        dt=datetime.fromisoformat(stamp);key=(kind,stamp)
        events[key]=dict(id=kind+'-'+dt.date().isoformat(),kind=kind,name={'CPI':'美国 CPI','NFP':'美国非农就业','FOMC':'FOMC 利率决定'}[kind],
            scheduled_at=stamp,beijing_time=dt.astimezone(ZoneInfo('Asia/Shanghai')).isoformat(),
            eastern_time=dt.astimezone(ZoneInfo('America/New_York')).isoformat(),source_url=url,source_name=basis,
            schedule_observed_at=known_at,time_verified=verified,status='即将公布' if dt>at else '已发生')
    snapshot=raw['bls_snapshot'] if raw['bls'].get('error') else parse_bls_calendar(checked_text(raw['bls']),at.year,at)
    known=snapshot['verified_at']
    if not re.fullmatch(r'https://www.bls.gov/schedule/\d{4}/home.htm',snapshot.get('source_url','')) or snapshot.get('timezone')!='America/New_York':raise ValueError('wrong_bls_snapshot')
    bls_events=snapshot.get('events') or [dict(kind=k,date=d,time=snapshot.get('time','08:30')) for k,dates in snapshot['dates'].items() for d in dates]
    for e in bls_events:
        dt=datetime.fromisoformat(e['date']+'T'+e['time']+':00').replace(tzinfo=ZoneInfo('America/New_York'))
        add(e['kind'],dt.astimezone(timezone.utc).isoformat(),snapshot['source_url'],'BLS 官方日历核验快照' if raw['bls'].get('error') else 'BLS 官方日历',known)
    fed=meetings(checked_text(raw['fed'],FED_URL)) if not raw['fed'].get('error') else []
    for row in provider:
        dt=datetime.fromisoformat(row['timestamp']);kind=row['kind']
        if kind in ('CPI','NFP'):
            existing=events.get((kind,row['timestamp']))
            if existing:existing['provider_corrobated']=True
            else:conflicts.append(dict(kind=kind,provider_timestamp=row['timestamp'],reason='not_in_verified_official_snapshot'))
        else:
            local=dt.astimezone(ZoneInfo('America/New_York'))
            meeting=next((m for m in fed if m['date']==local.date().isoformat() and not m['strategy_only']),None)
            if meeting and local.hour==14 and local.minute==0:add(kind,row['timestamp'],FED_URL,'Federal Reserve / NeoData 日程交叉核对',at.isoformat())
            else:conflicts.append(dict(kind=kind,provider_timestamp=row['timestamp'],reason='official_meeting_or_time_unverified'))
    events=sorted(events.values(),key=lambda e:e['scheduled_at'])
    if not events:raise ValueError('no_verified_calendar_events')
    pending=[dict(kind='FOMC',date=m['date'],source_url=FED_URL,reason='公布时分未核验') for m in fed
             if not m['strategy_only'] and m['date']>=at.date().isoformat()
             and not any(e['kind']=='FOMC' and e['eastern_time'][:10]==m['date'] for e in events)]
    notes=['公布时间统一换算为北京时间与美东时间，自动处理夏令时。只提供日程，不提供未来公布值。',
           '当前日程快照不能证明历史截止时刻已公布同一安排；历史改期版本未核验，未接入冻结回测。',
           'FOMC 仅纳入与官方会议日期及美东 14:00 交叉核对的供应商日程；策略研讨会议不按利率决定计入。']
    if raw['bls'].get('error'):notes.append('BLS 本机直连返回访问错误，使用 2026-11-26 已核验的官方全年日程快照；NeoData 持续补充交叉核对，未将直连失败当作日程更新成功。')
    if conflicts:notes.append('{} 条供应商日程未与官方快照匹配，未直接采信。'.format(len(conflicts)))
    if pending:notes.append('有 {} 次官方会议仅确认日期，公布时分待核验，不据此自动提高门槛。'.format(len(pending)))
    payload=dict(indicator=dict(SPEC),bars=[],events=events,pending_events=pending,schedule_conflicts=conflicts,
        fetched_at=at.isoformat(),data_as_of=at.date().isoformat(),source=dict(name='BLS / Federal Reserve / NeoData',url=BLS_URL),notes=notes,
        coverage=dict(start=events[0]['scheduled_at'],end=events[-1]['scheduled_at'],known_from=bls_events[0]['date'][:4]+'-01-01T00:00:00+08:00',known_until=bls_events[-1]['date'][:4]+'-12-31T23:59:59+08:00' if len(bls_events)>=24 else events[-1]['scheduled_at'],counts={k:sum(e['kind']==k for e in events) for k in ('CPI','NFP','FOMC')},failed_batches=failures),
        availability=dict(time_gate_eligible=False,historical_schedule_versions_verified=False,observed_at=at.isoformat()))
    for offset in range(15):
        candidate=at.astimezone(ZoneInfo('Asia/Shanghai')).date()+timedelta(days=offset)
        try:
            window=assess_window(payload,candidate.isoformat())
            if datetime.fromisoformat(window['entry_at'])>at:
                payload['holding_window']=window;break
        except ValueError:continue
    return payload


def assess_window(payload,trading_date):
    from env.runtime.trading_sessions import daily_session
    d=date.fromisoformat(trading_date)
    if d.weekday()>=5:raise ValueError('非交易日')
    session=daily_session('AU',trading_date)
    if not session.get('start_utc') or not session.get('end_utc'):raise ValueError('该日交易时段未核验')
    start=datetime.fromisoformat(session['start_utc'].replace('Z','+00:00'));end=datetime.fromisoformat(session['end_utc'].replace('Z','+00:00'))
    matches=[e for e in payload['events'] if e['time_verified'] and start<=datetime.fromisoformat(e['scheduled_at'])<=end]
    coverage_end=datetime.fromisoformat(payload['coverage'].get('known_until',payload['coverage']['end']))
    complete=start>=datetime.fromisoformat(payload['coverage'].get('known_from',payload['coverage']['start'])) and end<=coverage_end and not payload['coverage']['failed_batches']
    local_start=start.astimezone(ZoneInfo('America/New_York')).date().isoformat()
    local_end=end.astimezone(ZoneInfo('America/New_York')).date().isoformat()
    if any(local_start<=e['date']<=local_end for e in payload.get('pending_events',[])):
        complete=False
    return dict(trading_date=trading_date,entry_at=start.isoformat(),exit_at=end.isoformat(),cutoff_at=(start-timedelta(minutes=30)).isoformat(),
        events=matches,threshold_increment=1 if matches else 0 if complete else None,calendar_coverage_complete=complete,
        historical_schedule_version_verified=False,notes='仅评估日程是否落入持仓区间，不代表历史时点可用性已经核验。')
