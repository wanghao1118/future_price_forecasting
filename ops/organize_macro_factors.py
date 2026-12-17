"""Arrange actual factor folders and retain shared source evidence separately."""
from pathlib import Path
import fcntl
import json
import os
import shutil
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from front_end.factor_store import ensure,ROOT

SOURCE_DOMAINS=('indicators','oil','oil_supplements','market','continuous-market',
                'macro-factors-search','indicator-search')


def move_tree(source,target):
    if not source.exists():return
    if source.is_symlink() or target.is_symlink():raise ValueError('symbolic_links_are_not_supported')
    if not target.exists():
        target.parent.mkdir(parents=True,exist_ok=True);source.rename(target);return
    if source.is_dir() and target.is_dir():
        for child in list(source.iterdir()):move_tree(child,target/child.name)
        source.rmdir();return
    if source.is_file() and target.is_file() and source.read_bytes()==target.read_bytes():
        # Preserve the earliest retained filesystem completion bound.
        if source.stat().st_mtime_ns<target.stat().st_mtime_ns:
            shutil.copystat(source,target)
        source.unlink();return
    raise ValueError('conflicting_factor_files: '+str(target))


def relocate(root=ROOT):
    root=Path(root);meta=root/'_metadata';archives=meta/'source_archives'
    old_oil=root/'oil';new_oil=archives/'oil'
    lock_path=old_oil/'_state/collector.lock'
    lock=lock_path.open('a+') if lock_path.parent.exists() else None
    try:
        if lock:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for name in SOURCE_DOMAINS:move_tree(root/name,archives/name)
        move_tree(root/'requirements',meta/'requirements')
        move_tree(root/'catalog.json',meta/'catalog.json')
        old=root/'factors'
        if old.exists():
            for p in list(old.iterdir()):
                if p.is_dir():move_tree(p,root/p.name)
                elif p.name=='index.json':
                    # The index is derived and is rebuilt under the new layout.
                    p.unlink()
                elif p.name=='.refresh.lock':p.unlink()
                else:move_tree(p,meta/p.name)
            old.rmdir()
        # Collector control metadata contains root-relative document pointers.
        # Source envelopes and raw evidence are never rewritten.
        def rebase(value):
            if isinstance(value,dict):return {k:rebase(v) for k,v in value.items()}
            if isinstance(value,list):return [rebase(v) for v in value]
            if isinstance(value,str) and value.startswith('../'):
                target=Path(os.path.normpath(str(old_oil/value)))
                news=root.parent/'macro_news'
                if target.is_relative_to(news):return os.path.relpath(target,new_oil)
            return value
        for p in [new_oil/'latest_manifest.json',new_oil/'_state/state.json']:
            if p.exists():
                data=json.loads(p.read_text());updated=rebase(data)
                if updated!=data:
                    from front_end.indicator_archive import write_json
                    write_json(p,updated)
        (root/'.DS_Store').unlink(missing_ok=True)
        meta.mkdir(parents=True,exist_ok=True)
        (meta/'README.md').write_text('# 共用元数据与来源证据\n\n'
            '- `index.json`、`catalog.json`：全部因子的派生索引。\n'
            '- `requirements/`：桌面数据需求清单原文、需求编号和散列。\n'
            '- `source_archives/`：不可拆改的原始供应商响应、原始文件、捕获版本、行情源及采集状态。一个原始响应可能包含多个指标，完整保留用于来源校验。\n\n'
            '供查看与查询的独立因子数据直接位于上一级各因子目录的 `captures/` 中。这里不充当旧路径替身，也不建立符号链接。\n',encoding='utf-8')
    finally:
        if lock:lock.close()


if __name__=='__main__':
    relocate();result=ensure()
    print(json.dumps(dict(root=str(ROOT),factors=len(result['items']),
        groups={family:sum(r['family']==family for r in result['items']) for family in ['WTI','SC','Brent','金融与宏观']},
        observations=sum(r['versioned_observation_count'] for r in result['items'])),ensure_ascii=False))
