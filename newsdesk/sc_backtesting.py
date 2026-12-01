"""BMK Backtesting v2: an immutable SC-only subset of Backtesting v1."""

from copy import deepcopy
from pathlib import Path
import shutil
import tempfile

from newsdesk.benchmark import VERSION, _digest, _now, _read, _write, project_evaluator_question

BMK_ID = 'backtesting-v2'
POINTER = 'current-backtesting-v2-sc.json'


def build(store, source_dataset_id=None):
    with store._lock:
        parent = store.load_dataset(source_dataset_id, mode='backtest')
        old = parent['manifest']
        questions = [deepcopy(q) for q in parent['questions'] if q['family'] == 'SC']
        if not questions:
            raise ValueError('Backtesting v1 没有 SC 题目')
        labels = {q['case_id']: deepcopy(parent['labels'][q['case_id']]) for q in questions}
        sources = _read(store.root / 'datasets' / old['dataset_id'] / 'source-snapshots.json')
        sources = {'SC': sources['SC']}
        fingerprints = {'SC': deepcopy(old['source_fingerprints']['SC']),
                        'parent_backtesting_v1': {'dataset_id': old['dataset_id'], 'sha256': old['sha256']}}
        count = len(questions)
        identity = dict(version=VERSION, mode='backtest', days_per_contract=count,
                        questions=questions, labels=labels, sources=fingerprints)
        checksum = _digest(identity)
        dataset_id = 'qa-' + checksum[:20]
        manifest = deepcopy(old)
        manifest.pop('manifest_sha256', None)
        manifest.pop('profile', None)
        manifest.update(dataset_id=dataset_id, version=VERSION, sha256=checksum, bmk_id=BMK_ID,
            name='Backtesting v2 · SC', created_at=_now(), total_questions=count, expected_questions=count,
            days_per_contract=count, build_days=count, families=[deepcopy(f) for f in old['families'] if f['id'] == 'SC'],
            coverage='完整', coverage_status='complete', source_fingerprints=fingerprints,
            parent_dataset_id=old['dataset_id'], parent_sha256=old['sha256'],
            selection_policy='exact_sc_subset_of_frozen_backtesting_v1-v1',
            sampling_rule='从冻结 Backtesting v1 原样提取全部 SC 题目与标签，不重新抓取或改变日期、价格、时间窗口。',
            questions_sha256=_digest(questions), labels_sha256=_digest(labels), source_snapshots_sha256=_digest(sources),
            errors={k:v for k,v in old.get('errors', {}).items() if k == 'SC'})
        for field in ('input_date', 'target_date'):
            dates = [q[field] for q in questions]
            prefix = field.removesuffix('_date')
            manifest[prefix + '_start'], manifest[prefix + '_end'] = min(dates), max(dates)
        manifest['manifest_sha256'] = _digest(manifest)
        destination = store.root / 'datasets' / dataset_id
        if not destination.exists():
            destination.parent.mkdir(parents=True, exist_ok=True)
            temporary = Path(tempfile.mkdtemp(prefix='.sc-subset-', dir=destination.parent))
            try:
                for name, value in [('questions', questions), ('labels', labels), ('source-snapshots', sources), ('manifest', manifest)]:
                    _write(temporary / (name + '.json'), value)
                temporary.rename(destination)
            finally:
                if temporary.exists():
                    shutil.rmtree(temporary)
        store.load_dataset(dataset_id, mode='backtest')
        _write(store.root / POINTER, dict(dataset_id=dataset_id, sha256=checksum, updated_at=_now()))
        return summary(store)


def load(store):
    pointer = _read(store.root / POINTER)
    dataset = store.load_dataset(pointer['dataset_id'], mode='backtest')
    manifest = dataset['manifest']
    if (manifest.get('bmk_id') != BMK_ID or pointer.get('sha256') != manifest['sha256']
            or any(q.get('family') != 'SC' for q in dataset['questions'])):
        raise ValueError('Backtesting v2 SC 子集校验失败')
    parent = store.load_dataset(manifest['parent_dataset_id'], mode='backtest')
    selected = [q for q in parent['questions'] if q.get('family') == 'SC']
    if (parent['manifest']['sha256'] != manifest['parent_sha256'] or selected != dataset['questions']
            or dataset['labels'] != {q['case_id']: parent['labels'][q['case_id']] for q in selected}):
        raise ValueError('Backtesting v2 与来源 v1 的 SC 题目或标签不一致')
    return dataset


def summary(store):
    dataset = load(store)
    return {**deepcopy(dataset['manifest']), 'settled_questions': len(dataset['labels']), 'pending_questions': 0}


def questions(store, family=None):
    dataset = load(store)
    if family not in (None, 'SC'):
        return []
    result = []
    for q in dataset['questions']:
        item = deepcopy(q)
        item.update(actual=deepcopy(dataset['labels'][q['case_id']]), settlement_status='settled')
        result.append(project_evaluator_question(item))
    return result
