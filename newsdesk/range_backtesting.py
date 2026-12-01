"""Frozen, independently published Trading Return date-range benchmarks."""

from copy import deepcopy
from pathlib import Path
import shutil
import tempfile

from newsdesk.benchmark import (VERSION, OUTPUTS, METRICS, PRICE_BASIS, _digest, _now, _read,
                               _write, _backtest_v2_pairs, _outcome, project_evaluator_question)


SPECS = {
    'backtestingv4': dict(name='Backtesting v4', family='SC', start='2026-10-24', end='2026-11-24'),
    'backtestingv5': dict(name='Backtesting v5', family='AU', start='2026-08-01', end='2026-09-30'),
    'backtestingv6': dict(name='Backtesting v6', family='GC', start='2026-08-01', end='2026-09-30'),
}
SELECTION_POLICY = 'both-dates-in-range-verified-adjacent-daily-bars-v1'


def _spec(bmk_id):
    if bmk_id not in SPECS:
        raise ValueError('未知日期区间 BMK')
    return SPECS[bmk_id]


def _pointer(store, bmk_id):
    _spec(bmk_id)
    return store.root / ('current-' + bmk_id + '.json')


def build(store, bmk_id, refresh=False):
    spec = _spec(bmk_id)
    family = spec['family']
    bounds = dict(start=spec['start'], end=spec['end'], fields=['input_date', 'target_date'])
    with store._lock:
        snapshot = store._snapshot(family, refresh)
        pairs, selection = _backtest_v2_pairs(snapshot, family, bounds)
        if not pairs:
            raise ValueError('指定区间没有可核验的相邻完整日线')
        if selection['excluded_pairs']:
            selection['coverage_status'] = 'partial'
        questions = [store._question(family, snapshot, current, target, 'backtest') for current, target in pairs]
        labels = {q['case_id']: _outcome(current, target) for q, (current, target) in zip(questions, pairs)}
        used = {bar['trading_date']: bar for pair in pairs for bar in pair}
        selected = [used[day] for day in sorted(used)]
        history = [bar for day, bar in snapshot['ordered'] if bar is not None and day <= spec['end']]
        sources = {family: {key: deepcopy(value) for key, value in snapshot.items() if key != 'ordered'}}
        sources[family].update(selected_bars=selected, history_bars=history)
        fingerprints = {family: {key: deepcopy(snapshot[key]) for key in
                                ('contract', 'source', 'normalized_sha256', 'raw_response_sha256')}}
        fingerprints[family].update(selected_bars=selected, history_bars=history)
        fingerprints['range_selection'] = dict(bmk_id=bmk_id, date_range=bounds, policy=SELECTION_POLICY)
        count = len(questions)
        identity = dict(version=VERSION, mode='backtest', days_per_contract=None,
                        questions=questions, labels=labels, sources=fingerprints)
        checksum = _digest(identity)
        dataset_id = 'qa-' + checksum[:20]
        contract = snapshot['contract']
        complete = selection['coverage_status'] == 'complete'
        manifest = dict(dataset_id=dataset_id, version=VERSION, mode='backtest', sha256=checksum,
            bmk_id=bmk_id, name=spec['name'], created_at=_now(), status='ready',
            total_questions=count, expected_questions=count, days_per_contract=None, build_days=None,
            period='1d', horizon='next_actual_trading_day', series_type='dominant_continuous',
            date_range=bounds, selection_policy=SELECTION_POLICY, selection=selection,
            coverage='完整' if complete else '部分', coverage_status='complete' if complete else 'partial',
            price_basis=PRICE_BASIS, price_basis_description='供应商未复权主连日线，保留换月跳空。',
            sampling_rule='输入日与目标日均位于指定区间；使用全部可核验相邻完整日线，不设固定题数。',
            data_gap_policy='仅跳过已核实休市日；不跨越未核实数据缺口，不补造价格。',
            time_window_policy='已知与预测交易时段均须核实；真实答案仅供评估使用。',
            display_timezone='UTC+8', time_windows_schema='exchange-session-utc-v1',
            outputs=OUTPUTS, metrics=METRICS, errors={}, source_fingerprints=fingerprints,
            families=[dict(id=family, name=contract['name'], exchange=contract['exchange'],
                currency=contract['currency'], unit=contract['unit'], count=count,
                series_type='dominant_continuous', contracts=[dict(id=contract['id'], code=contract['code'],
                    count=count, source_name=snapshot['source']['name'], source_stale=snapshot['source_stale'],
                    data_as_of=snapshot['data_as_of'], status=selection['coverage_status'], selection=selection)])],
            questions_sha256=_digest(questions), labels_sha256=_digest(labels), source_snapshots_sha256=_digest(sources))
        for field in ('input_date', 'target_date'):
            dates = [q[field] for q in questions]
            prefix = field.removesuffix('_date')
            manifest[prefix + '_start'], manifest[prefix + '_end'] = min(dates), max(dates)
        manifest['manifest_sha256'] = _digest(manifest)
        destination = store.root / 'datasets' / dataset_id
        if not destination.exists():
            destination.parent.mkdir(parents=True, exist_ok=True)
            temporary = Path(tempfile.mkdtemp(prefix='.range-bmk-', dir=destination.parent))
            try:
                for name, value in [('questions', questions), ('labels', labels), ('source-snapshots', sources), ('manifest', manifest)]:
                    _write(temporary / (name + '.json'), value)
                temporary.rename(destination)
            finally:
                if temporary.exists():
                    shutil.rmtree(temporary)
        store.load_dataset(dataset_id)
        _write(_pointer(store, bmk_id), dict(dataset_id=dataset_id, sha256=checksum, updated_at=_now()))
        return summary(store, bmk_id)


def load(store, bmk_id):
    spec = _spec(bmk_id)
    pointer = _read(_pointer(store, bmk_id))
    dataset = store.load_dataset(pointer['dataset_id'])
    manifest = dataset['manifest']
    bounds = dict(start=spec['start'], end=spec['end'], fields=['input_date', 'target_date'])
    if (pointer.get('sha256') != manifest['sha256'] or manifest.get('bmk_id') != bmk_id
            or manifest.get('date_range') != bounds or manifest.get('selection_policy') != SELECTION_POLICY
            or not dataset['questions'] or set(dataset['labels']) != {q['case_id'] for q in dataset['questions']}
            or any(q['family'] != spec['family'] or not spec['start'] <= q['input_date'] < q['target_date'] <= spec['end']
                   for q in dataset['questions'])):
        raise ValueError('日期区间 BMK 校验失败')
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
