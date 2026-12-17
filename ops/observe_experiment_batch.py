"""Observe authorized evaluation runs, news coverage and frozen Env v8 scoring."""
import argparse
from collections import Counter
from datetime import datetime,timezone
import fcntl
import json
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from env.runtime.results_layout import run_directory
from env.runtime.evaluation import read_json,write_json,_locked


class Observer:
    def __init__(self,manifest):
        self.manifest=Path(manifest).resolve();self.directory=self.manifest.parent
        config=read_json(self.manifest);self.targets=config['experiments']
        self.deadline=datetime.fromisoformat(config['deadline']).timestamp();self.cache={}

    def case(self,file):
        stat=file.stat();key=(stat.st_mtime_ns,stat.st_size)
        cached=self.cache.get(str(file))
        if cached and cached[0]==key:return cached[1]
        row=read_json(file)
        result={k:row.get(k) for k in ('case_id','status','attempt','target_date','finished_at','error','error_type','news_count','news_review_policy','predicted_signal_direction')}
        result['macro_news_articles']=0
        if row.get('status')=='success' and not row.get('news_count'):
            for receipt in (file.parent/row['attempt']/'model/macro-news').glob('call-*.json'):
                result['macro_news_articles']+=len(read_json(receipt).get('response',{}).get('articles',[]))
        self.cache[str(file)]=(key,result);return result

    def snapshot(self):
        rows=[];violations=[]
        for entry in self.targets:
            path=run_directory(ROOT/'ops/runtime/evaluations',entry['run_id']);run=read_json(path/'run.json')
            cases=[self.case(file) for file in (path/'cases').glob('*/result.json')]
            active=[]
            for file in (path/'cases').glob('*/progress.json'):
                progress=read_json(file);result=next((r for r in cases if r['case_id']==progress['case_id']),{})
                if progress.get('status')!='running' or progress.get('attempt')==result.get('attempt'):continue
                attempt=file.parent/progress['attempt'];latest=file;latest_mtime=file.stat().st_mtime
                for candidate in attempt.rglob('*'):
                    try:
                        if not candidate.is_file():continue
                        modified=candidate.stat().st_mtime
                    except OSError:continue
                    if modified>latest_mtime:latest,latest_mtime=candidate,modified
                trace=attempt/'model/conversation.partial.json';rounds=read_json(trace).get('api_requests') if trace.exists() else None
                active.append(dict(case_id=progress['case_id'],attempt=progress['attempt'],rounds=rounds,
                                   activity_age_seconds=round(time.time()-latest_mtime),latest_file=str(latest.relative_to(attempt)) if latest!=file else 'progress.json'))
            successful=[c for c in cases if c['status']=='success']
            zeros=[c['case_id'] for c in successful if not c.get('news_count') and not c['macro_news_articles']]
            violations.extend(dict(experiment_id=entry['id'],case_id=c) for c in zeros)
            rows.append(dict(entry,status=run['status'],succeeded=run.get('succeeded',0),failed=run.get('failed',0),
                             total=run['total'],metrics=run.get('metrics',[]),execution_locked=_locked(path/'execution.lock'),
                             news_policy=run.get('news_review_policy'),policy_counts=dict(Counter(c.get('news_review_policy') or 'original' for c in successful)),
                             news_covered=len(successful)-len(zeros),active=active,
                             failures=[c for c in cases if c['status']=='failed']))
        audit_path=ROOT/'ops/runtime/env-v8-six-experiments-20261210/status.json'
        audit=read_json(audit_path) if audit_path.exists() else {}
        complete=all(r['status']=='completed' and r['succeeded']==r['total'] and not r['failed'] for r in rows)
        complete=complete and not violations and audit.get('status')=='complete'
        result=dict(status='complete' if complete else 'deadline' if time.time()>=self.deadline else 'running',
                    checked_at=datetime.now(timezone.utc).isoformat(),succeeded=sum(r['succeeded'] for r in rows),
                    total=sum(r['total'] for r in rows),states=dict(Counter(r['status'] for r in rows)),
                    news_violations=violations,v8_audit={k:audit.get(k) for k in ('status','successful','search_scored','search_audited','audit_errors')},runs=rows)
        write_json(self.directory/'supervision-status.json',result)
        return result


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--manifest',type=Path,required=True)
    parser.add_argument('--watch',action='store_true');parser.add_argument('--interval',type=int,default=45)
    args=parser.parse_args();observer=Observer(args.manifest)
    with (observer.directory/'observer.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);previous={}
        while True:
            snapshot=observer.snapshot();changes=[]
            for row in snapshot['runs']:
                signature=(row['status'],row['succeeded'],row['failed'],tuple(a['attempt'] for a in row['active']))
                if previous.get(row['id'])!=signature:
                    changes.append({k:row[k] for k in ('id','name','status','succeeded','failed','total','active','failures')});previous[row['id']]=signature
            event={k:snapshot[k] for k in ('status','checked_at','succeeded','total','states','news_violations','v8_audit')}
            if changes:event['changes']=changes
            stalls=[dict(id=r['id'],**a) for r in snapshot['runs'] for a in r['active'] if a['activity_age_seconds']>780]
            if stalls:event['stalls']=stalls
            print(json.dumps(event,ensure_ascii=False),flush=True)
            if not args.watch or snapshot['status'] in ('complete','deadline'):return
            time.sleep(min(60,max(5,args.interval)))


if __name__=='__main__':main()
