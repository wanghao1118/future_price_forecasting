"""Promote reviewed UTC+8 publication labels into the durable factor store."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from front_end.factor_publications import PublicationTimes, POLICY, SENTINEL, identity, validate_clock
from front_end.indicator_archive import canonical, digest, write_json
from front_end.paths import MACRO_FACTORS_ROOT

FIELDS = ('published_at', 'published_at_is_imputed', 'published_at_estimated', 'publication_time_kind',
    'publication_date', 'publication_time', 'publication_timezone', 'publication_utc_offset',
    'publication_clock_date', 'publication_time_day_offset', 'publication_time_rule_id', 'publication_time_precision')


def metadata(row):
    result = {k: row[k] for k in FIELDS if k in row}
    result.update(publication_policy_version=7, published_at_is_sentinel=row['value'] is None)
    original = row.get('publication_original', {}); normalization = row.get('publication_utc8_normalization', {})
    result['publication_source_clock'] = dict(date=original.get('publication_date'),
        clock_date=original.get('publication_clock_date'), time=original.get('publication_time'),
        timezone=normalization.get('source_timezone', original.get('publication_timezone')),
        source_local_datetime=normalization.get('source_local_datetime'), day_offset=original.get('publication_time_day_offset'),
        timezone_resolution_profile=normalization.get('source_timezone_resolution_profile'),
        timezone_attribution_estimated=normalization.get('source_timezone_attribution_estimated', False))
    validate_clock(result['published_at'])
    if row['value'] is None and result['published_at'] != SENTINEL:
        raise ValueError('empty_value_requires_future_sentinel')
    return result


def promote(source, root=MACRO_FACTORS_ROOT):
    source=Path(source).resolve();root=Path(root).resolve()
    verification=json.loads((source/'validation.json').read_text())
    if not verification.get('passed') or verification.get('publication_policy_version') != 7:
        raise ValueError('validated_v7_publication_input_required')
    manifest=json.loads((source/'input/manifest.json').read_text())
    source_summary=json.loads((source/'summary.json').read_text())
    if source_summary.get('publication_policy_version') != 7:
        raise ValueError('publication_policy_v7_required')
    publication_hashes={spec['id']:hashlib.sha256((source/'factors'/(spec['id']+'.jsonl.gz')).read_bytes()).hexdigest()
        for spec in manifest['items']}
    # Counts can stay constant when a clock is corrected; version the actual labels.
    version=digest(dict(policy=POLICY,summary=source_summary,inputs=manifest,publication_hashes=publication_hashes))[:24]
    directory=root/'_metadata/publication_times';generation=directory/'versions'/version
    prior_registry=json.loads((directory/'index.json').read_text()) if (directory/'index.json').exists() else None
    generation.mkdir(parents=True,exist_ok=True)
    factor_files={};counts=Counter()
    for spec in manifest['items']:
        fid=spec['id'];raw=gzip.decompress((source/'input/captures'/(fid+'.json.gz')).read_bytes())
        if hashlib.sha256(raw).hexdigest()!=spec['sha256']:raise ValueError('frozen_input_hash_mismatch:'+fid)
        originals=json.loads(raw)['rows'];entries={};n=0
        with gzip.open(source/'factors'/(fid+'.jsonl.gz'),'rt') as stream:
            for n,line in enumerate(stream,1):
                row=json.loads(line);original=originals[n-1]
                expected=hashlib.sha256(f'{fid}:{spec["sha256"]}:{n-1}'.encode()).hexdigest()
                if row['record_id']!=expected or row['value']!=original.get('value') or row['dimensions']!=original.get('dimensions',{}):
                    raise ValueError('publication_input_binding_mismatch:'+fid)
                key=identity(fid,original);data=metadata(row)
                if key in entries:
                    previous=entries[key]
                    if previous['metadata']['published_at']!=data['published_at']:
                        raise ValueError('conflicting_publication_labels:'+fid)
                    previous['source_record_ids'].append(row['record_id'])
                else:
                    entries[key]=dict(semantic_key=identity(fid,original,False),metadata=data,source_record_ids=[row['record_id']])
                counts['input_rows']+=1;counts['null_sentinels']+=row['value'] is None
        if n!=len(originals):raise ValueError('publication_row_count_mismatch:'+fid)
        body=canonical(dict(version=1,factor_id=fid,entries=entries)).encode()
        path=generation/'factors'/(fid+'.json.gz');path.parent.mkdir(parents=True,exist_ok=True)
        temporary=path.with_suffix('.pending');temporary.write_bytes(gzip.compress(body,compresslevel=1,mtime=0));temporary.replace(path)
        factor_files[fid]=dict(file=str(path.relative_to(directory)),sha256=hashlib.sha256(body).hexdigest(),
            input_records=n,unique_source_records=len(entries),source_capture_sha256=spec['sha256'])
        counts['unique_source_records']+=len(entries)
    evidence=generation/'evidence'
    # Formal evidence is self-contained; no runtime dependency on tmp survives.
    for name in ['factors','research','input']:
        shutil.copytree(source/name,evidence/name,dirs_exist_ok=True)
    for name in ['summary.json','validation.json','time_policy.json','date_policy.json','publisher_locations.json',
                 'README.md','utc8_publication_time.md','sc_publication_rules.md']:
        if (source/name).exists():shutil.copy2(source/name,evidence/name)
    registry=dict(version=1,policy=POLICY,publication_policy_version=7,version_id=version,
        imported_at=(prior_registry['imported_at'] if prior_registry and prior_registry.get('version_id')==version
            else datetime.now(timezone.utc).isoformat()),evidence_directory=str(evidence.relative_to(directory)),
        publication_input_sha256=publication_hashes,counts=dict(counts),factors=factor_files,
        same_value_binding_policy='Changed source versions may reuse an observation publication label only when factor, date, dimensions, source identity and value all match; mark the binding as estimated. Capture checks remain separate.')
    candidate=PublicationTimes(root,manifest=registry)
    current=json.loads((root/'_metadata/index.json').read_text());coverage=Counter();per_factor=[]
    for spec in current['items']:
        body=gzip.decompress((root/spec['id']/spec['capture']).read_bytes())
        if hashlib.sha256(body).hexdigest()!=spec['sha256']:raise ValueError('current_factor_hash_mismatch')
        local=Counter()
        for row in json.loads(body)['rows']:
            data=candidate.metadata(spec['id'],row)
            if data is None:raise ValueError('current_factor_publication_unmatched:'+spec['id'])
            local['records']+=1;local['future_sentinels']+=data['published_at_is_sentinel']
            local[data['publication_metadata_ref']['binding']]+=1
        coverage.update(local);per_factor.append(dict(factor_id=spec['id'],**dict(local)))
    receipt=dict(status='verified_before_activation',policy=POLICY,version_id=version,
        input_counts=dict(counts),current_store_coverage=dict(coverage),factors=per_factor)
    write_json(generation/'promotion-receipt.json',receipt)
    if prior_registry and prior_registry.get('version_id')!=version:
        write_json(directory/'previous-index.json',prior_registry)
    if not (generation/'previous-factor-index.json').exists():
        write_json(generation/'previous-factor-index.json',current)
    write_json(directory/'index.json',registry)
    from front_end.factor_store import ensure, materialize, fingerprint, ROOT as default_root
    active=ensure() if root==default_root.resolve() else materialize(root,source_fingerprint=fingerprint())
    if active.get('publication_metadata')!=candidate.signature:
        raise ValueError('factor_publication_materialization_failed')
    receipt.update(status='active',factor_count=len(active['items']),formal_index=str(root/'_metadata/index.json'))
    write_json(generation/'promotion-receipt.json',receipt)
    return receipt


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--source',type=Path,required=True);parser.add_argument('--root',type=Path,default=MACRO_FACTORS_ROOT)
    args=parser.parse_args();receipt=promote(args.source,args.root)
    print(json.dumps({k:v for k,v in receipt.items() if k!='factors'},ensure_ascii=False,indent=2),flush=True)
