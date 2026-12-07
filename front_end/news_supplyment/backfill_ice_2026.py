"""One-time official ICE Final SPAN history, committed month by month."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import date,datetime
import fcntl
import json
from . import collect as api
from .exchange_fixes import parse_ice_final_zip,cached_final_zip,ICE_SPEC

def main():
    root=api.ROOT;directory=root/'_state/ice-history-2026';directory.mkdir(parents=True,exist_ok=True)
    with (root/'_state/collector.lock').open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        state_path=root/'_state/state.json';state=json.loads(state_path.read_text())
        current=datetime.now(api.ZoneInfo('Europe/London')).date()
        for month in range(1,current.month+1):
            job=dict(id=f'ice_2026_history_{month:02}',family='Brent',source_label='ICE_Final_SPAN_history',folder='ICE2026全年分月正式结算历史')
            if state['jobs'].get(job['id'],{}).get('status')=='ok' and month<current.month:continue
            args=dict(month=str(month),year='2026');url='https://www.ice.com/api/irm-files/iceu/list'
            body,headers=api.transport(url,method='POST',headers={'Content-Type':'application/json'},body=json.dumps(args))
            data=json.loads(body);listing=dict(url=url,body=body,headers=headers,arguments=args)
            links=[]
            for row in data['rows']:
                day=date.fromisoformat(row['date'])
                if day>=current or day.year!=2026 or day.month!=month:continue
                items=[x for x in row.get('CSV',[]) if x.get('description')=='Final']
                if not items:continue
                if len(items)!=1:raise ValueError('ambiguous_final_file')
                path=f'/publicdocs/irm_files/iceu/2026/{month:02}/IPE{day:%m%d}F.CSV.zip'
                if items[0]['url']!=path:raise ValueError('unexpected_official_final_url')
                links.append((day,'https://www.ice.com'+path))
            by_month=defaultdict(list);raws=[listing];completed=[]
            def fetch(pair):
                day,url=pair;raw=cached_final_zip(api,url);return day,parse_ice_final_zip(raw['body'],day),raw
            with ThreadPoolExecutor(max_workers=3) as pool:
                for future in as_completed([pool.submit(fetch,pair) for pair in links]):
                    day,records,raw=future.result();raws.append(raw);completed.append(day.isoformat())
                    for delivery,record in records.items():by_month[delivery].append(record)
                    api.atomic_json(directory/'progress.json',dict(month=month,files_completed=len(completed),files_total=len(links),latest_file=day.isoformat(),updated_at=api.now()))
            files=[];new_captures=0
            for delivery,records in sorted(by_month.items()):
                records.sort(key=lambda r:r['trading_day']);contract=records[0]['contract']
                entry=api.artifact(job,contract+'_official_settlements',job['folder'],records[0]['trading_day']+'_to_'+records[-1]['trading_day'],
                    dict(contract=contract,delivery_month=delivery,records=records,settlement_semantics_verified=True,continuous_contract=False,
                         observation_count=len(records),six_observations_available=len(records)>=6,backfill=True,
                         schema_reference=ICE_SPEC,historical_original_release_verified=False,official_final_business_dates=sorted(completed)),raws)
                file,changed=api.store_capture(root,entry,state);files.append(file);new_captures+=changed
            if '2027-02' in by_month and '2027-03' in by_month:
                near=[dict(r,historical_price=r['settlement']) for r in by_month['2027-02']]
                far=[dict(r,historical_price=r['settlement']) for r in by_month['2027-03']]
                # The helper intentionally takes six points; here retain each common day in the month.
                a={r['trading_day']:r for r in near};b={r['trading_day']:r for r in far};spread=[]
                for day in sorted(a.keys()&b.keys()):
                    spread.append(dict(trading_day=day,near_delivery_month='2027-02',far_delivery_month='2027-03',
                        near_price=a[day]['settlement'],far_price=b[day]['settlement'],near_minus_far=str(api.number(a[day]['settlement'])-api.number(b[day]['settlement'])),unit='USD_per_barrel'))
                entry=api.artifact(job,'BRN202702_202703_official_settlement_spread','ICE固定月份正式结算月差',spread[0]['trading_day']+'_to_'+spread[-1]['trading_day'],dict(fixed_pair=['2027-02','2027-03'],records=spread,settlement_semantics_verified=True,automatic_roll=False,backfill=True),raws)
                file,changed=api.store_capture(root,entry,state);files.append(file);new_captures+=changed
            state['jobs'][job['id']]=dict(job_id=job['id'],family='Brent',status='ok',last_attempt_at=api.now(),last_success_at=api.now(),files=files,new_captures=new_captures,
                source_scope='One-time 2026 official monthly backfill; future daily collection remains separate.')
            api.atomic_json(state_path,state)
            manifest=json.loads((root/'latest_manifest.json').read_text());manifest.update(updated_at=api.now(),jobs=state['jobs'],unique_capture_count=len(state['captures']))
            api.atomic_json(root/'latest_manifest.json',manifest)
            print(json.dumps(dict(month=month,official_days=len(completed),contracts=len(by_month),artifacts=len(files))),flush=True)
            del raws,by_month

if __name__=='__main__':main()
