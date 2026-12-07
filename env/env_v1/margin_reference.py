"""Explicit fixed-margin assumptions for native-currency Env v3 experiments."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

from front_end.paths import APP_ROOT
REFERENCE_PATH = Path(__file__).resolve().parent / 'references' / 'trading-v3-reference-20261125.json'
REFERENCE = json.loads(REFERENCE_PATH.read_text(encoding='utf-8'))
MARGINS = REFERENCE['margins']


def prepare_dataset(store, dataset_id):
    """Supplement parameters only; frozen questions and labels remain unchanged."""
    from bmk.benchmark import _read, _write
    from env.runtime.trading_v3_data import PROTOCOL
    dataset = store.load_dataset(dataset_id)
    manifest = dataset['manifest']
    path = store.root / 'datasets' / dataset_id / 'trading-v3-host-data.json'
    if path.exists():
        before = path.read_bytes()
        revision = path.parent / 'trading-v3-host-data-revisions' / (hashlib.sha256(before).hexdigest() + '.json')
        if not revision.exists():
            revision.parent.mkdir(parents=True, exist_ok=True)
            revision.write_bytes(before)
    payload = _read(path) if path.exists() else dict(protocol=PROTOCOL, dataset_sha256=manifest['sha256'], cases={})
    if payload.get('dataset_sha256') != manifest['sha256']:
        raise ValueError('Env v3 宿主参数来源校验失败')
    checksum = hashlib.sha256(REFERENCE_PATH.read_bytes()).hexdigest()
    for question in dataset['questions']:
        family = question['family'].upper()
        entry = payload['cases'].setdefault(question['case_id'], dict(known={}, settlement={}, sources=[]))
        simulation = entry.setdefault('simulation', {})
        simulation['account_currency'] = 'USD' if family in MARGINS else 'CNY'
        if family in MARGINS:
            simulation['margin'] = deepcopy(MARGINS[family])
            simulation['deviations'] = ['fixed_reference_margin_snapshot_outside_backtest_window']
            source = dict(url=MARGINS[family]['source'], reference_date=REFERENCE['reference_date'],
                          reference_expiry=REFERENCE['reference_expiry'], parameter_sha256=checksum,
                          use='user-authorized-fixed-simulation-parameter-not-historical-market-information')
            if source not in entry['sources']:
                entry['sources'].append(source)
    _write(path, payload)
    return payload
