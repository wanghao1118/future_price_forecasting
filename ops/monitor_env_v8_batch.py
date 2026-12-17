"""Monitor the six authorized Env v8 experiments and audit per-question scoring."""
from collections import Counter
from datetime import datetime,timezone,timedelta
from pathlib import Path
import argparse
import fcntl
import json
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from front_end.indicator_archive import digest,timestamp,write_json
from env.env_v8.rubrics import catalog,matches
from env.env_v8.search_scoring import visible_evidence,validate_grade,binding,model_payload


def read(path):return json.loads(Path(path).read_text())


def private_keys(value):
    forbidden={'search_rubric_manifest','search_rubric','rubric_items','reference_evidence','search_rubrics'}
    if isinstance(value,dict):return any(k in forbidden or private_keys(v) for k,v in value.items())
    if isinstance(value,list):return any(private_keys(v) for v in value)
    return False


def contained(base,path):
    base,path=Path(base).resolve(),Path(path).resolve()
    if base not in path.parents:raise ValueError('audit_path_outside_run')
    return path


class Monitor:
    def __init__(self,directory):
        self.directory=Path(directory).resolve();self.manifest=read(self.directory/'manifest.json')
        self.catalog=catalog();self.cache={}

    def audit_case(self,path,run,question,entry,record):
        grade=record.get('search_evaluation') or {}
        if grade.get('status')!='graded' or record.get('status') not in ('success','predicted_pending'):
            return dict(passed=False,scored=False,errors=[],search_status=grade.get('status','pending'))
        attempt=contained(path,path/'cases'/question['case_id']/record['attempt'])
        trace_path=contained(path,path/record['trace_file']);input_path=attempt/'input.json'
        directory=attempt/'search-evaluation'
        if grade.get('audit_directory'):directory=contained(path,path/grade['audit_directory'])
        files=[trace_path,input_path,directory/'input.json',directory/'model-output.json']
        key=(digest(record),run['search_rubric_manifest_sha256'],tuple((str(p),p.stat().st_mtime_ns,p.stat().st_size) for p in files))
        if key in self.cache:return self.cache[key]
        errors=[]
        try:
            trace=read(trace_path);model_input=read(input_path);lock=read(attempt/'prediction-lock.json')
            assert digest(model_input)==record['input_sha256'],'model_input_hash_mismatch'
            assert digest(lock)==record['prediction_lock_sha256'],'prediction_lock_hash_mismatch'
            assert lock['predicted']==record['predicted'] and lock['raw_output_sha256']==digest(record['raw_output']),'locked_forecast_changed'
            assert not private_keys(model_input),'teacher_rubric_in_model_input'
            context_path=attempt/'model/search-context.json'
            if context_path.exists():assert not private_keys(read(context_path)),'teacher_rubric_in_search_context'
            cutoff=grade['binding']['cutoff_utc']
            host=run['retrieval_boundaries'][question['case_id']]['cutoff_utc']
            assert timestamp(cutoff)==timestamp(host),'grading_cutoff_mismatches_host'
            expected_binding=binding(record,trace,entry,cutoff)
            assert expected_binding==grade['binding'] and digest(expected_binding)==grade['binding_sha256'],'search_binding_mismatch'
            assert grade['rubric_sha256']==entry['rubric_sha256'],'wrong_case_rubric'
            saved=read(directory/'input.json');payload=saved['payload'];result=read(directory/'model-output.json')
            if 'model_payload' in saved:
                assert saved['model_payload']==model_payload(payload),'model_prompt_corpus_changed'
                assert saved['model_payload_sha256']==digest(saved['model_payload']),'model_prompt_hash_changed'
            assert digest(payload)==grade['request_sha256'],'search_grading_input_changed'
            assert payload['case']=={k:question[k] for k in ('case_id','family','input_date','target_date')},'grading_question_mismatch'
            queries,evidence=visible_evidence(trace,cutoff)
            assert payload['actual_queries']==list(queries.values()),'query_corpus_changed'
            assert payload['actual_evidence']==list(evidence.values()),'returned_evidence_corpus_changed'
            expected_items=entry['rubric']['search_rubric']['items'];assert len(expected_items)==len(payload['rubric_items']),'rubric_item_count_changed'
            for point,projected in zip(expected_items,payload['rubric_items']):
                for field in ('id','title','points','point_type','query_intent','required_facts','full_credit','no_credit','acceptable_alternatives'):
                    assert projected[field]==point[field],'rubric_field_changed:'+field
                checks=[dict(id=point['id']+'/'+str(i),points=check['points'],condition=check['condition']) for i,check in enumerate(point['scoring_checks'],1)]
                assert projected['checks']==checks,'atomic_rubric_changed'
            verified=validate_grade(result,payload,queries,evidence,entry['rubric'])
            assert verified['score']==grade['score'] and verified['items']==grade['items'],'search_score_not_host_sum'
            if record['status']=='success':
                assert record.get('direction_evaluation',{}).get('status')=='graded','missing_direction_evaluation'
                assert set(record.get('v3_daily',{}))=={'risk-base','risk-stress','fixed-base','fixed-stress'},'missing_v7_trade_paths'
        except Exception as error:errors.append(str(error)[:300])
        report=dict(passed=not errors,scored=True,errors=errors,search_status=grade['status'])
        self.cache[key]=report;return report

    def snapshot(self):
        rows=[];all_errors=[];total_scored=total_audited=total_success=0
        for entry in self.manifest['experiments']:
            folder=ROOT/'results'/entry['results_folder'];config=read(folder/'config.json')
            item=dict(key=entry['key'],id=entry['id'],name=entry['name'],bmk=entry['bmk'],family=entry['family'],skill=entry['use_search_skill'],experiment_status=config['status'],expected=30,successful=0,scored=0,audited=0,run_status='building',rubric_bindings=0,failures=[],audit_errors=[])
            item['label'] = entry.get('label', 'Search Skill' if item['skill'] else '无 Skill')
            try:
                assert config['environment']=='env-v8' and config['models']==['deepseek-v4-pro'],'experiment_model_or_env_changed'
                assert set(config['mcp'])==set(entry.get('mcp') or self.manifest['mcp']),'selected_mcp_changed'
                assert config['strategy_enabled'] is entry['use_search_skill'],'skill_group_changed'
                records=config.get('evaluation_runs',{}).get(entry['bmk'],[])
                if isinstance(records,dict):records=[records]
                found=[r for r in records if r.get('run_id') and r.get('model')=='deepseek-v4-pro']
                if not found:rows.append(item);continue
                run_id=found[-1]['run_id'];path=folder/'runs'/run_id;run=read(path/'run.json')
                item.update(run_id=run_id,run_path=str(path),run_status=run['status'],reported_completed=run.get('completed',0),metrics=run.get('metrics',[]))
                assert run['trading_environment_id']=='env-v8' and run['total']==30,'run_env_or_count_changed'
                if self.manifest.get('local_news_snapshot'):
                    assert config['local_news_snapshot']==run['news_snapshot_sha256']==run['search_snapshot_sha256']==self.manifest['local_news_snapshot'],'paired_snapshot_changed'
                    item['started_at']=run['started_at']
                    item['finished_at']=run.get('finished_at')
                dataset=read(path/'dataset.json');assert digest(dataset)==run['dataset_snapshot_sha256'],'dataset_snapshot_changed'
                questions=dataset['questions'];frozen=read(run['search_rubric_manifest'])
                assert digest(frozen)==run['search_rubric_manifest_sha256'],'frozen_rubric_snapshot_changed'
                assert set(frozen['entries'])=={q['case_id'] for q in questions},'rubric_question_set_mismatch'
                material=read(path/'experiment-material.json');assert digest(material)==run['experiment_material_sha256'],'frozen_experiment_material_changed'
                assert material.get('strategy_enabled') is entry['use_search_skill'],'frozen_skill_flag_changed'
                if entry['use_search_skill']:
                    import hashlib
                    assert hashlib.sha256(material['strategy_document'].encode()).hexdigest()==self.manifest['skill_sha256'],'search_skill_changed'
                else:assert not material.get('strategy_document'),'strategy_in_no_skill_group'
                for q in questions:
                    rubric=frozen['entries'][q['case_id']]
                    assert rubric is not None and matches(rubric['identity'],q),'missing_or_wrong_question_rubric'
                    assert digest(rubric['rubric'])==rubric['rubric_sha256']==self.catalog['cases'][q['case_id']]['rubric_sha256'],'rubric_version_changed'
                    item['rubric_bindings']+=1
                    file=path/'cases'/q['case_id']/'result.json'
                    if not file.exists():continue
                    record=read(file)
                    if record.get('status')=='success':
                        item['successful']+=1
                        if self.manifest.get('local_news_snapshot'):
                            assert record.get('news_service')==entry['mcp'][0] and record.get('search_calls',0)>0,'news_service_or_calls_mismatch'
                    grade=record.get('search_evaluation') or {}
                    if grade.get('status')=='graded' and record.get('status') in ('success','predicted_pending'):item['scored']+=1
                    if record.get('status') in ('failed','predicted_pending') or grade.get('status') in ('failed','not_applicable'):
                        item['failures'].append(dict(case_id=q['case_id'],attempt=record.get('attempt'),status=record.get('status'),error=record.get('error'),search_status=grade.get('status'),search_error=grade.get('message')))
                    audit=self.audit_case(path,run,q,rubric,record)
                    if audit['passed']:item['audited']+=1
                    item['audit_errors'] += [dict(case_id=q['case_id'],message=error) for error in audit['errors']]
                if item['successful']==item['scored']==item['audited']==30 and run['status']=='completed':
                    metrics=run.get('metrics',[])
                    assert {r['metric'] for r in metrics}>={'trading_environment','next_day_direction','search_rubric'},'missing_v8_metrics'
                    assert next(r for r in metrics if r['metric']=='search_rubric' and r['scope']=='overall')['count']==30,'search_aggregation_count_wrong'
                    assert next(r for r in metrics if r['metric']=='next_day_direction' and r['scope']=='overall')['count']==30,'direction_aggregation_count_wrong'
                    item['verified_complete']=True
            except Exception as error:item['audit_errors'].append(dict(message=type(error).__name__+': '+str(error)[:260]))
            total_success+=item['successful'];total_scored+=item['scored'];total_audited+=item['audited']
            all_errors += [dict(experiment=entry['key'],**error) for error in item['audit_errors']]
            rows.append(item)
        complete=len(rows)==6 and all(row.get('verified_complete') for row in rows) and not all_errors
        paused=all(row['experiment_status']=='paused' for row in rows)
        status='complete' if complete else 'paused' if paused else 'audit_attention' if all_errors else 'running'
        snapshot=dict(status=status,checked_at=datetime.now(timezone.utc).isoformat(),expected_experiments=6,expected_cases=180,
                      successful=total_success,search_scored=total_scored,search_audited=total_audited,
                      rubric_bindings=sum(r['rubric_bindings'] for r in rows),experiments=rows,audit_errors=all_errors)
        write_json(self.directory/'status.json',snapshot);self.report(snapshot)
        return snapshot

    def report(self,snapshot):
        lines=['# Env v8 · DeepSeek V4 Pro · '+self.manifest.get('title','有／无 Search Skill 六实验'),'',
               '状态：'+snapshot['status']+'。成功作答 '+str(snapshot['successful'])+'/180；搜索已评分 '+str(snapshot['search_scored'])+'/180；评分绑定已核对 '+str(snapshot['search_audited'])+'/180。','',
               '逐题 Rubric 配置绑定：'+str(snapshot['rubric_bindings'])+'/180。冻结的 Rubric 不进入被测模型输入。','',
               '| 组别 | BMK | 状态 | 成功 | 搜索评分 | 评分核对 |','| --- | --- | --- | ---: | ---: | ---: |']
        for row in snapshot['experiments']:lines.append('| '+row['label']+' | '+row['bmk']+' | '+row['run_status']+' | '+str(row['successful'])+'/30 | '+str(row['scored'])+'/30 | '+str(row['audited'])+'/30 |')
        lines+=['','数值随有效样本更新；样本不足 30 题时，不作完整实验排名。','',
            '| 组别 | BMK | 搜索分／100（题数） | 涨跌准确率（题数） | Risk base 收益率 | Risk stress 收益率 | Fixed base 收益率 | Fixed stress 收益率 |',
            '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |']
        for row in snapshot['experiments']:
            metrics=row.get('metrics',[])
            search=next((m for m in metrics if m['metric']=='search_rubric' and m.get('scope')=='overall'),{})
            direction=next((m for m in metrics if m['metric']=='next_day_direction' and m.get('scope')=='overall'),{})
            search_text=('%.2f（%d）'%(search['search_score'],search['count'])) if search.get('count') else '—'
            direction_text=('%.2f%%（%d）'%(100*direction['direction_accuracy'],direction['count'])) if direction.get('count') else '—'
            cells=[row['label'],row['bmk'],search_text,direction_text]
            for path in ('risk-base','risk-stress','fixed-base','fixed-stress'):
                metric=next((m for m in metrics if m['metric']=='trading_environment' and m.get('path')==path),{})
                cells.append(('%.3f%%'%metric['total_return_pct']) if metric.get('count') else '—')
            lines.append('| '+' | '.join(cells)+' |')
        lines+=['','搜索评分、涨跌准确率、四条资金账本分别统计；不跨币种相加净收益。实验记录与失败尝试保留在对应 results 目录。','']
        if self.manifest.get('local_news_snapshot'):
            lines+=['两组使用相同的冻结新闻快照、内置技术指标、模型和 Env v8 规则，均未注入策略文档。','',
                    '新闻快照 SHA256 为 `'+self.manifest['local_news_snapshot']+'`。','',
                    '本次核对时间为 '+snapshot['checked_at']+'。','']
            lines+=['','| 组别 | 品种 | 实验 | 每题均耗时 | 预计或实际结束时间（北京时间） |',
                    '| --- | --- | --- | ---: | --- |']
            for row in snapshot['experiments']:
                count=row['successful']
                average=finish='—'
                if row.get('started_at') and count:
                    start=datetime.fromisoformat(row['started_at'].replace('Z','+00:00'))
                    now=datetime.now(timezone.utc)
                    if count==30 and row.get('finished_at'):
                        now=datetime.fromisoformat(row['finished_at'].replace('Z','+00:00'))
                    seconds=(now-start).total_seconds()/count
                    average='%.1f 分钟'%(seconds/60)
                    projection=now+timedelta(seconds=seconds*(30-count))
                    finish=('已完成 ' if count==30 else '预计 ')+projection.astimezone(timezone(timedelta(hours=8))).strftime('%m-%d %H:%M')
                lines.append('| '+' | '.join([row['label'],row['family'],row['id'],average,finish])+' |')
            lines+=['','耗时按启动以来的实际墙钟时间和已成功题数估算，含在途、排队和重试时间。']
        (self.directory/'README.md').write_text('\n'.join(lines))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--directory',type=Path,default=ROOT/'ops/runtime/env-v8-six-experiments-20261210');parser.add_argument('--watch',action='store_true');args=parser.parse_args()
    lock=(args.directory/'monitor.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    monitor=Monitor(args.directory);previous=None
    while True:
        snapshot=monitor.snapshot();summary={key:snapshot[key] for key in ('status','checked_at','successful','search_scored','search_audited','rubric_bindings')}
        signature=(summary['status'],summary['successful'],summary['search_scored'],summary['search_audited'])
        if signature!=previous:print(json.dumps(summary,ensure_ascii=False),flush=True);previous=signature
        if not args.watch or snapshot['status'] in ('complete','paused','audit_attention'):return 0 if not snapshot['audit_errors'] else 1
        time.sleep(45)


if __name__=='__main__':raise SystemExit(main())
