"""Verify promoted labels, source preservation and formal evidence without tmp."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from front_end.factor_publications import PublicationTimes, PUBLIC_FIELDS, SENTINEL, validate_clock
from front_end.factor_store import ensure
from front_end.indicator_archive import write_json
from front_end.paths import MACRO_FACTORS_ROOT


def validate(root=MACRO_FACTORS_ROOT):
    root=Path(root).resolve()
    index=ensure() if root==MACRO_FACTORS_ROOT.resolve() else json.loads((root/'_metadata/index.json').read_text())
    registry=PublicationTimes(root)
    assert registry.manifest and index['publication_metadata']==registry.signature
    generation=registry.directory/'versions'/registry.manifest['version_id']
    previous=json.loads((generation/'previous-factor-index.json').read_text())
    previous={r['id']:r for r in previous['items']}
    evidence=registry.directory/registry.manifest['evidence_directory']
    expected=json.loads((evidence/'summary.json').read_text())['totals']
    totals=Counter();factors=[]
    for item in index['items']:
        fid=item['id'];path=root/fid/item['capture'];raw=gzip.decompress(path.read_bytes())
        assert hashlib.sha256(raw).hexdigest()==item['sha256'],fid
        rows=json.loads(raw)['rows'];old=previous[fid]
        old_raw=gzip.decompress((root/fid/old['capture']).read_bytes())
        assert hashlib.sha256(old_raw).hexdigest()==old['sha256'],fid
        originals=json.loads(old_raw)['rows']
        assert len(rows)==len(originals),fid
        counts=Counter()
        for original,row in zip(originals,rows):
            annotations=set(PUBLIC_FIELDS)|{'publication_time_rule_id','publication_time_precision'}
            assert all(row.get(k)==v for k,v in original.items() if k not in annotations),('source_fields_changed',fid)
            validate_clock(row['published_at'])
            assert row['publication_policy_version']==7,fid
            assert row['publication_timezone']=='Asia/Shanghai',fid
            assert row['publication_utc_offset']=='+08:00',fid
            assert row['published_at_is_sentinel']==(row.get('value') is None),fid
            assert not row.get('is_first_release_verified',False),fid
            if row['value'] is None:assert row['published_at']==SENTINEL,fid
            metadata=registry.metadata(fid,row)
            assert metadata is not None and all(row.get(k)==v for k,v in metadata.items()),fid
            ref=row['publication_metadata_ref']
            assert ref['registry_sha256']==registry.signature['sha256'],fid
            assert ref['source_evidence'].startswith('versions/'),fid
            counts['records']+=1
            counts['populated' if row['value'] is not None else 'null_sentinels']+=1
            counts[ref['binding']]+=1
        assert (evidence/'factors'/(fid+'.jsonl.gz')).exists(),fid
        assert item['publication_coverage']['published_at']==len(rows),fid
        assert item['publication_coverage']['future_sentinels']==counts['null_sentinels'],fid
        totals.update(counts);factors.append(dict(factor_id=fid,**dict(counts)))
    assert totals['records']==expected['published_at_all_rows']
    assert totals['null_sentinels']==expected['future_sentinel_publications']
    for name in ['research','input/captures']:
        assert (evidence/name).is_dir(),name
    result=dict(passed=True,policy=registry.manifest['policy'],factor_count=len(factors),
        counts=dict(totals),source_fields_unchanged=True,first_release_certification_unchanged=True,
        runtime_requires_tmp=False,formal_registry=str(registry.directory/'index.json'),factors=factors)
    write_json(generation/'formal-validation.json',result)
    return {k:v for k,v in result.items() if k!='factors'}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=MACRO_FACTORS_ROOT)
    print(json.dumps(validate(parser.parse_args().root),ensure_ascii=False,indent=2))
