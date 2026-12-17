"""Unify Macro News captures without altering article bodies or source envelopes."""
from pathlib import Path
import fcntl
import hashlib
import json
import os
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from front_end.paths import MACRO_NEWS_ROOT,OIL_ROOT,news_source_name
from front_end.indicator_archive import write_json


def relocate(root=MACRO_NEWS_ROOT,collector_root=OIL_ROOT):
    root,collector_root=Path(root).resolve(),Path(collector_root).resolve()
    target=root/'sources/data';files=[]
    for family in ('WTI','SC','Brent'):
        directory=root/family
        if not directory.exists():continue
        if directory.is_symlink():raise ValueError('news_source_alias_not_allowed')
        files.extend(p for p in directory.rglob('*') if p.is_file() and p.name!='.DS_Store')
    files.extend(target.glob('*.json'))
    destinations={};fingerprints={}
    for p in files:
        if p.is_symlink() or p.suffix!='.json':raise ValueError('unexpected_macro_news_source_file')
        raw=p.read_bytes();envelope=json.loads(raw);topic=envelope.get('folder','')
        descriptive=news_source_name(topic,p.name)
        prefix=news_source_name(topic,'')
        name=p.name if prefix and p.name.startswith(prefix) else descriptive
        destination=target/name;sha=hashlib.sha256(raw).hexdigest()
        if destination in fingerprints and fingerprints[destination]!=sha:
            raise ValueError('conflicting_macro_news_source_names')
        if destination.exists() and hashlib.sha256(destination.read_bytes()).hexdigest()!=sha:
            raise ValueError('conflicting_macro_news_source_names')
        destinations[p]=destination;fingerprints[destination]=sha
    lock_path=collector_root/'_state/collector.lock'
    lock=lock_path.open('a+') if lock_path.parent.exists() else None
    try:
        if lock:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if files:target.mkdir(parents=True,exist_ok=True)
        for source,destination in destinations.items():
            if source==destination:continue
            if destination.exists():source.unlink()
            else:source.rename(destination)
            assert hashlib.sha256(destination.read_bytes()).hexdigest()==fingerprints[destination]
        # Only mutable collector pointers change. Signed source data stays intact.
        def rebase(value):
            if isinstance(value,dict):return {k:rebase(v) for k,v in value.items()}
            if isinstance(value,list):return [rebase(v) for v in value]
            if isinstance(value,str):
                original=Path(os.path.abspath(collector_root/value))
                if original in destinations:
                    destination=destinations[original]
                    return str(destination) if Path(value).is_absolute() else os.path.relpath(destination,collector_root)
            return value
        for p in [collector_root/'latest_manifest.json',collector_root/'_state/state.json']:
            if p.exists():
                before=json.loads(p.read_text());after=rebase(before)
                if before!=after:write_json(p,after)
        for family in ('WTI','SC','Brent'):
            directory=root/family
            if not directory.exists():continue
            for p in sorted(directory.rglob('*'),key=lambda x:len(x.parts),reverse=True):
                if p.is_dir():p.rmdir()
                elif p.name=='.DS_Store':p.unlink()
            directory.rmdir()
        (root/'README.md').write_text('# Macro News\n\n'
            '统一新闻库，不按 WTI、SC、Brent 或新闻类型分目录。前端点击 Macro News 直接展示全部新闻。\n\n'
            '- `articles/`：按新闻 ID 保存本地完整正文、不可变历史版本及原始网页/PDF。\n'
            '- `sources/data/`：全部新闻与公告的来源捕获档案，统一存放，原始内容与时间不改写。\n'
            '- `catalog.json`：可重新生成的合并索引，保留来源、发布时间、需求编号及关联标签。\n\n'
            '品种仅作为新闻元数据和关联标签保留；不建立品种子库或替身目录。库存、炼厂开工、结算价、月差等数值由 `macro_factors/` 保存。\n\n'
            'Macro News Search 对统一正文库使用英文关键词和时间区间检索，并检查时间边界及未来信息／答案泄漏。\n',encoding='utf-8')
        return dict(moved_captures=sum(source!=destination for source,destination in destinations.items()),verified_unique_captures=len(fingerprints))
    finally:
        if lock:lock.close()


if __name__=='__main__':
    result=relocate()
    from front_end.data_requirements import document_catalog
    write_json(MACRO_NEWS_ROOT/'catalog.json',document_catalog())
    print(json.dumps(result))
