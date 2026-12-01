"""Single-market Trading Return subsets of the original frozen benchmark."""

from copy import deepcopy
from pathlib import Path
import shutil
import tempfile

from newsdesk.benchmark import _digest, _now, _read, _write, project_evaluator_question


SPECS = {
    'backtesting-v1': dict(family='WTI', name='Backtesting v1 · WTI'),
    'backtestingv3': dict(family='Brent', name='Backtesting v3 · Brent'),
}


def build(store, bmk_id, source_dataset_id=None):
    spec = SPECS[bmk_id]
    with store._lock:
        parent = store.load_dataset(source_dataset_id, mode='backtest')
        old = parent['manifest']
        family = spec['family']
        questions = [deepcopy(q) for q in parent['questions'] if q['family'] == family]
        if not questions:
            raise ValueError('原冻结题库没有 ' + family + ' 题目')
        labels = {q['case_id']: deepcopy(parent['labels'][q['case_id']]) for q in questions}
        sources = _read(store.root / 'datasets' / old['dataset_id'] / 'source-snapshots.json')
        sources = {family: sources[family]}
        fingerprints = {family: deepcopy(old['source_fingerprints'][family]),
                        'parent_backtesting_v1': dict(dataset_id=old['dataset_id'], sha256=old['sha256']),
                        'family_subset': dict(bmk_id=bmk_id, family=family)}
        count = len(questions)
        identity = dict(version=old['version'], mode='backtest', days_per_contract=count,
                        questions=questions, labels=labels, sources=fingerprints)
        checksum = _digest(identity)
        dataset_id = 'qa-' + checksum[:20]
        manifest = deepcopy(old)
        for field in ('manifest_sha256', 'profile'):
            manifest.pop(field, None)
        manifest.update(dataset_id=dataset_id, sha256=checksum, bmk_id=bmk_id, name=spec['name'],
            created_at=_now(), total_questions=count, expected_questions=count,
            days_per_contract=count, build_days=count,
            families=[deepcopy(f) for f in old['families'] if f['id'] == family],
            source_fingerprints=fingerprints, parent_dataset_id=old['dataset_id'], parent_sha256=old['sha256'],
            selection_policy='exact_family_subset_of_frozen_backtesting_v1-v1',
            sampling_rule='从原冻结 Backtesting v1 原样提取 ' + family + ' 题目与标签，保留日期、价格和时间窗口。',
            questions_sha256=_digest(questions), labels_sha256=_digest(labels), source_snapshots_sha256=_digest(sources),
            errors={k: v for k, v in old.get('errors', {}).items() if k == family})
        for field in ('input_date', 'target_date'):
            dates = [q[field] for q in questions]
            prefix = field.removesuffix('_date')
            manifest[prefix + '_start'], manifest[prefix + '_end'] = min(dates), max(dates)
        manifest['manifest_sha256'] = _digest(manifest)
        destination = store.root / 'datasets' / dataset_id
        if not destination.exists():
            temporary = store.root / 'datasets'
            temporary.mkdir(parents=True, exist_ok=True)
            temporary = Path(tempfile.mkdtemp(prefix='.family-bmk-', dir=temporary))
            try:
                for name, value in [('questions', questions), ('labels', labels), ('source-snapshots', sources), ('manifest', manifest)]:
                    _write(temporary / (name + '.json'), value)
                old_host = store.root / 'datasets' / old['dataset_id'] / 'trading-v3-host-data.json'
                if old_host.exists():
                    host = _read(old_host)
                    if host.get('dataset_sha256') != old['sha256']:
                        raise ValueError('原题库宿主参数来源校验失败')
                    host.update(dataset_sha256=checksum,
                                cases={key: value for key, value in host['cases'].items() if key in labels})
                    _write(temporary / old_host.name, host)
                temporary.rename(destination)
            finally:
                if temporary.exists():
                    shutil.rmtree(temporary)
        store.load_dataset(dataset_id)
        _write(store.root / ('current-' + bmk_id + '.json'),
               dict(dataset_id=dataset_id, sha256=checksum, updated_at=_now()))
        return summary(store, bmk_id)


def load(store, bmk_id):
    pointer_path = store.root / ('current-' + bmk_id + '.json')
    if not pointer_path.exists():
        build(store, bmk_id)
    pointer = _read(pointer_path)
    dataset = store.load_dataset(pointer['dataset_id'])
    manifest = dataset['manifest']
    if (manifest.get('bmk_id') != bmk_id or pointer.get('sha256') != manifest['sha256']
            or not dataset['questions']
            or any(q['family'] != SPECS[bmk_id]['family'] for q in dataset['questions'])):
        raise ValueError('单品种 BMK 校验失败')
    parent = store.load_dataset(manifest['parent_dataset_id'])
    expected = [q for q in parent['questions'] if q['family'] == SPECS[bmk_id]['family']]
    if (parent['manifest']['sha256'] != manifest['parent_sha256'] or dataset['questions'] != expected
            or dataset['labels'] != {q['case_id']: parent['labels'][q['case_id']] for q in expected}):
        raise ValueError('单品种 BMK 与原冻结题目或标签不一致')
    return dataset


def summary(store, bmk_id):
    dataset = load(store, bmk_id)
    private = {'source_fingerprints', 'source_snapshots_sha256', 'labels_sha256'}
    return {**deepcopy({k: v for k, v in dataset['manifest'].items() if k not in private}),
            'settled_questions': len(dataset['labels']), 'pending_questions': 0}


def questions(store, bmk_id, family=None):
    dataset = load(store, bmk_id)
    result = []
    for question in dataset['questions']:
        if family is not None and question['family'] != family:
            continue
        item = deepcopy(question)
        item.update(actual=deepcopy(dataset['labels'][item['case_id']]), settlement_status='settled')
        result.append(project_evaluator_question(item))
    return result
