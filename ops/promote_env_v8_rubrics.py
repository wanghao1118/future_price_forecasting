"""Export only the audited current search rubrics into the formal Env package."""
from collections import Counter
from pathlib import Path
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from front_end.indicator_archive import digest,write_json


def promote(source,target):
    source,target=Path(source),Path(target)
    audit=json.loads((source/'artifact_audit.json').read_text())
    assert audit['passed']==audit['total']==90
    assert all(row['passed'] and not row['errors'] for row in audit['cases'])
    cases=json.loads((source/'shared/cases.json').read_text())
    entries={};items=checks=0
    for case in cases:
        q=case['question'];folder=source/case['bmk']/q['case_id']
        original=json.loads((folder/'rubric.json').read_text())
        body={k:v for k,v in original.items() if k!='provenance'}
        assert digest(body)==original['provenance']['rubric_sha256']
        evidence=json.loads((folder/'evidence.json').read_text())
        ids=set()
        for item in body['search_rubric']['items']:
            ids.update(ref['evidence_id'] for ref in item['evidence_refs'])
            for check in item['scoring_checks']:ids.update(check.get('evidence_ids',[]))
        for step in body['ideal_retrieval_path']:ids.update(step.get('observed_evidence_ids',[]))
        for row in body.get('macro_source_assessment',{}).values():ids.update(row.get('used_evidence_ids',[]))
        refs={eid:dict(evidence_id=eid,tool=evidence[eid]['tool'],call_id=evidence[eid]['call_id'],
                      payload=evidence[eid]['payload'],payload_sha256=digest(evidence[eid]['payload']),
                      research_response_sha256=evidence[eid]['response_sha256']) for eid in sorted(ids)}
        for eid in ids:
            record=evidence[eid];response=Path(record['source_response_ref'])
            assert digest(json.loads(response.read_text()))==record['response_sha256']
        rubric=dict(body,provenance=dict(model=original['provenance']['model'],provider='AIHub',
            source_revision=audit['revision'],research_artifact_sha256=digest(original),
            input_sha256=case['input_sha256'],rubric_sha256=digest(body),
            source_audit_passed=True,publication_filter='published_at <= cutoff'))
        dest=target/case['bmk']/q['case_id'];dest.mkdir(parents=True,exist_ok=True)
        write_json(dest/'rubric.json',rubric);write_json(dest/'reference_evidence.json',refs)
        identity={k:q[k] for k in ['case_id','family','input_date','target_date','current_price']}
        row=dict(identity,bmk=case['bmk'],path=str((dest/'rubric.json').relative_to(target)),
                 rubric_sha256=digest(rubric),reference_evidence_sha256=digest(refs),
                 original_input_sha256=case['input_sha256'],research_cutoff=body['information_cutoff_utc'],
                 item_count=len(body['search_rubric']['items']),atomic_check_count=sum(len(i['scoring_checks']) for i in body['search_rubric']['items']))
        entries[q['case_id']]=row;items+=row['item_count'];checks+=row['atomic_check_count']
        lines=[f"# {case['bmk'].upper()} · {q['family']} · {q['input_date']} → {q['target_date']}",'',
               '当前搜索 Rubric，100分。只评实际检索命中及来源核对，不要求分析或交易方向与GT相同。',
               '原研究截止：`'+body['information_cutoff_utc']+'`。正式运行的检索时间门沿用 Env v7 的冻结宿主边界。','',
               '## 理想检索路径','']
        for step in body['ideal_retrieval_path']:lines.append(str(step['step'])+'. '+step['information_need']+'：'+step['expected_data'])
        for item in body['search_rubric']['items']:
            lines+=['',f"## {item['id']} · {item['title']} · {item['points']}分",'',
                    '应召回：'+'；'.join(item['required_facts']),'','满分：'+item['full_credit'],'',
                    '| 检查项 | 分值 | 命中条件 |','| --- | ---: | --- |']
            for index,check in enumerate(item['scoring_checks'],1):lines.append('| '+str(index)+' | '+str(check['points'])+' | '+check['condition'].replace('|','／')+' |')
            lines+=['','不得分：'+'；'.join(item['no_credit']),'','等价来源：'+item['acceptable_alternatives']]
        lines+=['','[机器 Rubric](rubric.json) · [当前参考证据](reference_evidence.json)','']
        (dest/'rubric.md').write_text('\n'.join(lines))
    assert len(entries)==90 and items==636 and checks==2216
    manifest=dict(version='env-v8-search-rubrics-v1',model='AIHub gpt-6.1-sol',source_revision=audit['revision'],
                  source_audit_sha256=digest(audit),total=90,total_items=items,total_atomic_checks=checks,
                  total_points_per_case=100,time_filter='published_at <= frozen_host_cutoff',
                  runtime_cutoff_policy='Env v7 host boundary unchanged; research cutoffs retained as provenance.',cases=entries)
    write_json(target/'manifest.json',manifest)
    lines=['# Env v8 当前搜索 Rubric','',f'共90题，{items}个采分点、{checks}条可累加检查项；每题100分。仅保留当前已核对版本。','',
           'Rubric和参考证据只提供给作答锁定后的评估 Agent，不进入被测模型题目、搜索上下文或后续账户交接。','',
           '| BMK | 品种 | 输入日 → 目标日 | Rubric |','| --- | --- | --- | --- |']
    for row in entries.values():lines.append('| '+row['bmk']+' | '+row['family']+' | '+row['input_date']+' → '+row['target_date']+' | [查看]('+row['path'].replace('rubric.json','rubric.md')+') |')
    (target/'README.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps(dict(total=90,items=items,atomic_checks=checks,by_bmk=dict(Counter(x['bmk'] for x in entries.values())),target=str(target)),ensure_ascii=False))

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path,help='Audited current research output to promote.')
    parser.add_argument('--target',type=Path,default=ROOT/'env/env_v8/search_rubrics')
    args=parser.parse_args()
    promote(args.source,args.target)
