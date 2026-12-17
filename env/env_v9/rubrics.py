"""Host-only current rubric catalog and immutable per-run copies."""
from copy import deepcopy
import json
from pathlib import Path
from front_end.indicator_archive import digest,write_json

# Reuse the published v8 reference data. Each run freezes its own verified copy.
ROOT=Path(__file__).resolve().parents[1]/'env_v8'/'search_rubrics'
PROTOCOL='env-v9-frozen-search-rubrics-v1'
CONTEXT_KEYS=('search_rubric_manifest','search_rubric_manifest_sha256','search_rubric_protocol')


def catalog(root=ROOT):
    root=Path(root);index=json.loads((root/'manifest.json').read_text())
    if index['total']!=len(index['cases']) or index['total']!=90:raise ValueError('invalid_search_rubric_catalog')
    return index


def matches(entry,question):
    return all(entry.get(key)==question.get(key) for key in ('case_id','family','input_date','target_date'))


def load_case(question,root=ROOT):
    root=Path(root).resolve();index=catalog(root);entry=index['cases'].get(question.get('case_id'))
    if not entry or not matches(entry,question):return None
    path=(root/entry['path']).resolve()
    if root not in path.parents:raise ValueError('search_rubric_path_outside_catalog')
    rubric=json.loads(path.read_text());evidence=json.loads((path.parent/'reference_evidence.json').read_text())
    if digest(rubric)!=entry['rubric_sha256'] or digest(evidence)!=entry['reference_evidence_sha256']:
        raise ValueError('search_rubric_catalog_hash_mismatch')
    items=rubric['search_rubric']['items']
    if rubric['case_id']!=question['case_id'] or sum(item['points'] for item in items)!=100:
        raise ValueError('invalid_search_rubric_case')
    for item in items:
        if sum(check['points'] for check in item['scoring_checks'])!=item['points']:
            raise ValueError('invalid_search_rubric_atomic_points')
    return dict(identity={key:entry[key] for key in ('case_id','family','input_date','target_date')},
                rubric=rubric,reference_evidence=evidence,rubric_sha256=entry['rubric_sha256'])


def install(directory,questions):
    """These private grading files are never added to model material/context."""
    entries={q['case_id']:load_case(q) for q in questions}
    bundle=dict(protocol=PROTOCOL,catalog_sha256=digest(catalog()),entries=entries)
    file=Path(directory)/'search-rubrics.json';write_json(file,bundle)
    return dict(search_rubric_manifest=str(file.resolve()),search_rubric_manifest_sha256=digest(bundle),
                search_rubric_protocol=PROTOCOL)


def verify(run,question):
    if run.get('search_rubric_protocol')!=PROTOCOL:raise ValueError('search_rubric_snapshot_required')
    bundle=json.loads(Path(run['search_rubric_manifest']).read_text())
    if digest(bundle)!=run['search_rubric_manifest_sha256'] or bundle.get('protocol')!=PROTOCOL:
        raise ValueError('search_rubric_snapshot_changed')
    entry=bundle['entries'].get(question['case_id'])
    if entry and (not matches(entry['identity'],question) or digest(entry['rubric'])!=entry['rubric_sha256']):
        raise ValueError('search_rubric_case_binding_changed')
    return deepcopy(entry)


def validate_catalog(root=ROOT):
    """Validate the self-contained promoted version without its research workspace."""
    index=catalog(root);items=checks=0
    for entry in index['cases'].values():
        loaded=load_case(entry,root);rubric=loaded['rubric'];refs=loaded['reference_evidence']
        body={k:v for k,v in rubric.items() if k!='provenance'}
        if digest(body)!=rubric['provenance']['rubric_sha256']:raise ValueError('rubric_body_changed_after_research')
        for ref in refs.values():
            if digest(ref['payload'])!=ref['payload_sha256']:raise ValueError('reference_payload_changed')
        rows=rubric['search_rubric']['items'];items+=len(rows)
        if len({row['id'] for row in rows})!=len(rows):raise ValueError('duplicate_rubric_item')
        if sum(row['points'] for row in rows if row['point_type']=='targeted_search')>20:raise ValueError('query_only_credit_over_20')
        for row in rows:
            checks+=len(row['scoring_checks'])
            for check in row['scoring_checks']:
                if type(check['points']) is not int or check['points']<=0:raise ValueError('invalid_atomic_weight')
                if any(eid not in refs for eid in check.get('evidence_ids',[])):raise ValueError('missing_reference_evidence')
            for citation in row['evidence_refs']:
                payload=refs[citation['evidence_id']]['payload']
                text=json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n'+json.dumps(payload,ensure_ascii=False,indent=2)+'\n'+str(payload.get('body',''))
                if len(citation['quote'].strip())<8 or citation['quote'] not in text:raise ValueError('reference_quote_changed')
    if items!=index['total_items'] or checks!=index['total_atomic_checks']:raise ValueError('rubric_catalog_counts_changed')
    return dict(status='passed',total=index['total'],passed=index['total'],item_count=items,atomic_check_count=checks,
                catalog_sha256=digest(index),self_contained=True)
