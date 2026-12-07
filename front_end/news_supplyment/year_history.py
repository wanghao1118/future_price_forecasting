"""2026 observation backfill; capture times remain the real backfill times."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from collections import defaultdict
from datetime import date,datetime,timedelta
import json
import threading
from . import collect as api

LOCAL=threading.local()
def provider():
    if not getattr(LOCAL,'client',None):LOCAL.client=api.client()
    return LOCAL.client

def date_chunks(start,end,size=3):
    day=start
    while day<=end:
        finish=min(day+timedelta(days=size-1),end)
        yield day,finish
        day=finish+timedelta(days=1)

def collect_sc_year(job):
    kind=job['history_kind'];start=date.fromisoformat(job['start_date']);end=min(api.completed_china_day(),date(start.year,12,31))
    cache=api.ROOT/'_state/history-cache'/(kind+'-v2' if kind=='warehouse' else kind);cache.mkdir(parents=True,exist_ok=True)
    chunks=list(date_chunks(start,end));raws=[];rows_by_key={};failures=[]
    def fetch(interval):
        first,last=interval;key=f'{first}_{last}';path=cache/(key+'.json')
        if path.exists():
            stored=json.loads(path.read_text());raw=dict(stored['raw'],body=stored['raw']['body'].encode());rows=stored['rows']
        else:
            # Warehouse queries use an exclusive lower boundary. Expand it, then filter locally.
            query_start=first-timedelta(days=1) if kind=='warehouse' else first
            args=dict(variety_codes='SC.INE',start_date=query_start.strftime('%Y%m%d'),end_date=last.strftime('%Y%m%d'),limit=100)
            if kind=='warehouse':args['view']='warehouse';tool='get_futures_warehouse_delivery'
            else:args['contract_kind']='真实';tool='get_futures_historical_quote'
            rows,raw=api.rpc(provider(),tool,args)
            api.atomic_json(path,dict(rows=rows,raw=dict(raw,body=raw['body'].decode()),first_observed_at=api.now()))
        if len(rows)>=100:raise ValueError('history_chunk_may_be_truncated')
        return first,last,rows,raw
    with ThreadPoolExecutor(max_workers=3) as pool:
        for future in as_completed({pool.submit(fetch,part):part for part in chunks}):
            first,last,rows,raw=future.result();raws.append(raw)
            for row in rows:
                day=datetime.strptime(row['trading_day'],'%Y%m%d').date()
                if not start<=day<=end:continue
                if not first<=day<=last:continue
                if kind=='warehouse':
                    if row.get('wr_stat_type_name')!='按仓库统计':continue
                    key=(row['trading_day'],row.get('warehouse_code'))
                else:
                    if row.get('is_real_name')!='是' or row.get('variety_code')!='SC.INE':raise ValueError('history_not_real_sc_contract')
                    key=(row['trading_day'],row['contract_code'])
                if key in rows_by_key and rows_by_key[key]!=row:raise ValueError('conflicting_history_observation')
                rows_by_key[key]=row
            progress=dict(job=job['id'],chunks_completed=len(raws),chunks_total=len(chunks),observations=len(rows_by_key),updated_at=api.now())
            api.atomic_json(cache/'progress.json',progress)
    if not rows_by_key:raise ValueError('history_no_observations')
    if kind=='warehouse':
        by_day=defaultdict(list)
        for (day,_),row in rows_by_key.items():by_day[day].append(row)
        records=[api.warehouse_total(rows,day) for day,rows in sorted(by_day.items())]
        return [api.artifact(job,'sc_warehouse',job['folder'],start.isoformat()+'_to_'+end.isoformat(),
            dict(records=records,unit='barrels',calendar_verified=False,backfill=True,
                 source_release_clock_verified=False,no_missing_days_filled=True),raws)]
    by_contract=defaultdict(list)
    for (day,contract),row in rows_by_key.items():
        settlement=api.number(row['settle_price'])
        by_contract[contract].append(dict(contract=contract,trading_day=datetime.strptime(day,'%Y%m%d').date().isoformat(),
            settlement=str(settlement),unit='CNY_per_barrel',price_field='settle_price',source_type='NeoData_real_month_contract'))
    return [api.artifact(job,contract+'_settlements',job['folder'],start.isoformat()+'_to_'+end.isoformat(),
        dict(contract=contract,records=sorted(records,key=lambda r:r['trading_day']),observation_count=len(records),six_observations_available=len(records)>=6,
             continuous_contract=False,backfill=True,calendar_verified=False,settlement_semantics_verified=True,
             limitation='Only dates on which this exact contract has returned settlements; no pre-listing or missing-session fabrication.'),raws)
            for contract,records in sorted(by_contract.items())]
