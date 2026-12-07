"""Versioned BMK renumbering that preserves frozen evaluation evidence."""

from copy import deepcopy
from pathlib import Path
import re
import shutil
import os

from bmk.benchmark import _digest, _now, _read, _write

CATALOG_VERSION = 2
RENAMES = {'backtestingv3': 'backtestingv4', 'backtestingv4': 'backtestingv5'}


def rename_experiment(item):
    """Update Setup metadata once; retain original prompts and strategy files."""
    result = deepcopy(item)
    if result.get('bmk_catalog_version') == CATALOG_VERSION:
        return result
    result['bmk'] = [RENAMES.get(key, key) for key in result.get('bmk', [])]
    records = {}
    for key, values in result.get('evaluation_runs', {}).items():
        values = deepcopy(values)
        for record in values if isinstance(values, list) else [values]:
            if isinstance(record, dict) and record.get('bmk_id') in RENAMES:
                record['bmk_id'] = RENAMES[record['bmk_id']]
        records[RENAMES.get(key, key)] = values
    result['evaluation_runs'] = records
    if isinstance(result.get('name'), str):
        result['name'] = re.sub(r'\bbacktesting\s*v([34])\b',
                                lambda m: 'Backtesting v' + str(int(m[1]) + 1),
                                result['name'], flags=re.IGNORECASE)
    result['bmk_catalog_version'] = CATALOG_VERSION
    return result


def ensure_catalog(store):
    """Migrate before schedulers start. A receipt prevents repeated renumbering."""
    from front_end.paths import BMK_ROOT, RESULTS_ROOT, PROJECT_ROOT
    data_root = RESULTS_ROOT if store.root == BMK_ROOT.resolve() else store.root.parent
    migration = data_root / 'bmk-catalog-migrations' / 'v2'
    receipt_path = migration / 'receipt.json'
    if receipt_path.exists():
        return _read(receipt_path)
    if not store._pointer('backtest').exists():
        return None
    changed = []

    def save(path, value):
        path = Path(path)
        if path.exists() and _read(path) == value:
            return
        backup = migration / 'before' / (path.relative_to(PROJECT_ROOT) if data_root == RESULTS_ROOT else path.relative_to(data_root))
        if path.exists() and not backup.exists():
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, backup)
        _write(path, value)
        changed.append(str(Path(os.path.relpath(path, data_root))))

    old_ranges = {}
    for filename in ('current-backtestingv3.json', 'current-backtestingv4.json', 'current-backtestingv5.json'):
        path = store.root / filename
        if path.exists():
            data = store.load_dataset(_read(path)['dataset_id'])
            families = [f['id'] for f in data['manifest']['families']]
            if families == ['SC'] and data['manifest'].get('date_range'):
                old_ranges['backtestingv4'] = data
            elif families == ['AU']:
                old_ranges['backtestingv5'] = data
    publications, run_renames = {}, {}
    # Publish AU first so its old v4 pointer can safely be reused for SC.
    for new_id in ('backtestingv5', 'backtestingv4'):
        if new_id not in old_ranges:
            continue
        data = old_ranges[new_id]
        old = data['manifest']
        run_renames[old.get('renamed_from_dataset_id', old['dataset_id'])] = new_id
        if old.get('bmk_id') == new_id:
            publications[new_id] = old['dataset_id']
            continue
        sources = _read(store.root / 'datasets' / old['dataset_id'] / 'source-snapshots.json')
        fingerprints = deepcopy(old['source_fingerprints'])
        fingerprints['range_selection']['bmk_id'] = new_id
        identity = dict(version=old['version'], mode='backtest', days_per_contract=old['build_days'],
                        questions=data['questions'], labels=data['labels'], sources=fingerprints)
        checksum = _digest(identity)
        dataset_id = 'qa-' + checksum[:20]
        manifest = deepcopy(old)
        manifest.update(dataset_id=dataset_id, sha256=checksum, bmk_id=new_id,
                        name='Backtesting v' + new_id[-1], source_fingerprints=fingerprints,
                        renamed_from_dataset_id=old['dataset_id'])
        manifest.pop('manifest_sha256', None)
        manifest['manifest_sha256'] = _digest(manifest)
        destination = store.root / 'datasets' / dataset_id
        for name, value in [('questions', data['questions']), ('labels', data['labels']),
                            ('source-snapshots', sources), ('manifest', manifest)]:
            _write(destination / (name + '.json'), value)
        host_path = store.root / 'datasets' / old['dataset_id'] / 'trading-v3-host-data.json'
        if host_path.exists():
            host = _read(host_path)
            if host.get('dataset_sha256') != old['sha256']:
                raise ValueError('BMK 宿主参数来源校验失败')
            host['dataset_sha256'] = checksum
            _write(destination / host_path.name, host)
        store.load_dataset(dataset_id)
        save(store.root / ('current-' + new_id + '.json'),
             dict(dataset_id=dataset_id, sha256=checksum, updated_at=_now()))
        publications[new_id] = dataset_id
    from bmk.family_backtesting import build
    for bmk_id in ('backtesting-v1', 'backtestingv3'):
        pointer = store.root / ('current-' + bmk_id + '.json')
        if pointer.exists():
            backup = migration / 'before' / (pointer.relative_to(PROJECT_ROOT) if data_root == RESULTS_ROOT else pointer.relative_to(data_root))
            if not backup.exists():
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(pointer, backup)
        publications[bmk_id] = build(store, bmk_id)['dataset_id']
    index_path = data_root / 'experiments' / 'experiments.json'
    if index_path.exists():
        index = _read(index_path)
        if index.get('bmk_catalog_version') != CATALOG_VERSION:
            index['items'] = [rename_experiment(item) for item in index.get('items', [])]
            index['bmk_catalog_version'] = CATALOG_VERSION
            save(index_path, index)
    for path in (data_root / 'experiments').glob('*/config.json'):
        original = _read(path)
        updated = rename_experiment(original)
        if updated != original:
            save(path, updated)
    for path in (data_root / 'evaluations' / 'runs').glob('*/run.json'):
        run = _read(path)
        new_id = run_renames.get(run.get('dataset_id'))
        if new_id and run.get('bmk_id') != new_id:
            run['previous_bmk_id'] = run.get('bmk_id')
            run.update(bmk_id=new_id, bmk_catalog_version=CATALOG_VERSION)
            save(path, run)
    receipt = dict(version=CATALOG_VERSION, migrated_at=_now(), publications=publications,
                   original_backtesting_v1=_read(store._pointer('backtest')),
                   renamed_run_datasets=run_renames, updated_files=changed, frozen_cases_changed=False)
    _write(receipt_path, receipt)
    return receipt
