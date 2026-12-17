"""Exclusive routing of the eleven oil backtest supplements.

Source captures stay immutable. This reader never backdates local availability,
substitutes a different contract, or publishes a proxy as an exact physical series.
"""
import hashlib
import json
from pathlib import Path
from front_end.paths import MACRO_SOURCES_ROOT

ROOT = MACRO_SOURCES_ROOT / 'oil_supplements'
DEFINITIONS = [
    ('oil_wti_monthly_market', 'WTI exact monthly contract market data', 'WTI', 'USD/barrel', 'daily', '01'),
    ('oil_wti_selection_panel', 'WTI all-month volume and expiry selection panel', 'WTI', 'contracts', 'daily', '02'),
    ('oil_middle_east_actual_loadings', 'Middle East actual daily crude loadings with fixed scope', 'Brent', 'barrels/day', 'daily', '04'),
    ('oil_global_onshore_commercial_stocks', 'Global onshore commercial crude weekly inventories excluding SPR and waterborne stocks', 'Brent', 'barrels', 'weekly', '05'),
    ('oil_brent_monthly_market', 'ICE Brent exact monthly contract market data', 'Brent', 'USD/barrel', 'daily', '06'),
    ('oil_brent_selection_panel', 'ICE Brent all-month volume and expiry selection panel', 'Brent', 'contracts', 'daily', '07'),
    ('oil_sc_monthly_market', 'INE SC exact monthly OHLCV and contract selection inputs', 'SC', 'CNY/barrel', 'daily', '10'),
]
FIELDS = {
    'oil_wti_monthly_market': ['contract', 'delivery_month', 'open', 'high', 'low', 'close', 'settlement', 'volume', 'last_trading_date', 'session_semantics_verified', 'official_exchange_original', 'expiry_evidence', 'field_units', 'missing_fields'],
    'oil_wti_selection_panel': ['contract', 'volume', 'last_trading_date', 'volume_rank_all_months', 'observed_subset_rank', 'all_months_complete', 'universe_scope', 'missing_fields'],
    'oil_sc_monthly_market': ['contract', 'delivery_month', 'open', 'high', 'low', 'close', 'settlement', 'volume', 'open_interest', 'last_trading_date', 'volume_rank_all_months', 'field_units', 'metadata_as_of', 'account_type', 'actual_selected_contract', 'reduction_deadline', 'missing_fields'],
    'oil_brent_monthly_market': ['contract', 'delivery_month', 'open', 'settlement', 'volume', 'last_trading_date', 'expiry_state', 'expiry_evidence', 'field_units', 'missing_fields'],
}
SPECS = {key: dict(id=key, name=name, family=family, unit=unit, frequency=freq,
                  domain='petroleum', schema='oil_supplement', task_number=task,
                  requirement_relation='task_supplement', requirement_tags=[],
                  aliases=[key], output_fields=FIELDS.get(key, []))
         for key, name, family, unit, freq, task in DEFINITIONS}


def read_manifest(root=ROOT):
    try:
        return json.loads((Path(root) / 'manifest.json').read_text())
    except FileNotFoundError:
        return dict(datasets={}, updated_at=None)


def read_extension(root=ROOT):
    path=Path(root)/'opening_table_extension.json'
    return json.loads(path.read_text()) if path.exists() else {}


def stamp(root=ROOT):
    return tuple(path.stat().st_mtime_ns if path.exists() else 0 for path in
                 [Path(root) / 'manifest.json', Path(root) / 'opening_table_extension.json'])


def bundle(root=ROOT):
    root = Path(root)
    manifest = read_manifest(root)
    extension = read_extension(root)
    indicators, rows = [], []
    for identifier, spec in SPECS.items():
        entry = manifest.get('datasets', {}).get(identifier, {})
        additional = extension.get('datasets', {}).get(identifier, {})
        metadata = dict(entry, **{k:v for k,v in additional.items() if k in {'gaps','scope','status'}})
        captures=[entry, additional, *entry.get('additional_captures', []), *additional.get('additional_captures', [])]
        urls = sorted({url for capture in captures for url in capture.get('source_urls', [])})
        providers=sorted({provider for capture in captures for provider in capture.get('sources', [])})
        indicators.append(dict(spec, source='; '.join(dict.fromkeys(filter(None,[c.get('source','') for c in captures]))), sources=providers,
             source_urls=urls, scope=metadata.get('scope', 'Exact requested definition; missing observations are not filled.'),
             field_gap_detail=metadata.get('field_gap_detail', {}),
             coverage='partial' if any(c.get('record_count') for c in captures) else 'missing',
             gap_detail=metadata.get('gaps', []), supplement_status=metadata.get('status', 'not_collected')))
        seen=set()
        for capture_entry in captures:
            key=(capture_entry.get('file'),capture_entry.get('sha256'))
            if key in seen:continue
            seen.add(key)
            _append_capture(root, identifier, spec, capture_entry, rows)
    updated = max(filter(None, [manifest.get('updated_at'), extension.get('updated_at')]), default=None)
    return dict(indicators=indicators, rows=rows, updated_at=updated)


def _append_capture(root, identifier, spec, entry, rows):
        if not entry.get('file'):
            return
        path = (root / entry['file']).resolve()
        if not path.is_relative_to(root.resolve()):
            raise ValueError('supplement_path_outside_root')
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != entry['sha256']:
            raise ValueError('supplement_capture_hash_mismatch')
        capture = json.loads(raw)
        if capture['dataset_id']!=identifier or capture['task_number']!=spec['task_number']:
            raise ValueError('supplement_capture_identity_mismatch')
        for original in capture['records']:
            row = dict(original)
            row.update(indicator_id=identifier, period_end=original['date'],
                unit=spec['unit'], source=original.get('lineage_provider') or entry['source'],
                first_observed_at=capture['captured_at'], available_at=capture['captured_at'],
                version_captured_at=capture['captured_at'], publisher_reported_at=original.get('publisher_reported_at'),
                source_publish_date=original.get('source_publish_date'), source_capture=str(path), source_version_sha256=entry['sha256'],
                historical_first_release_verified=False, original_release_version_verified=False,
                kind='realized_observation', provisional=bool(original.get('provisional', False)),
                dimensions=dict(contract=original['contract']) if original.get('contract') else original.get('dimensions', {}))
            rows.append(row)
