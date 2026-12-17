"""Durable publication labels bound to a factor's observation and source value.

Publication labels augment source evidence; they never replace capture clocks.
"""
from collections import OrderedDict
from copy import deepcopy
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import json
from pathlib import Path
import threading

from front_end.paths import MACRO_FACTORS_ROOT
from front_end.indicator_archive import canonical, digest

SENTINEL = '2099-12-31T23:59:59+08:00'
POLICY = 'factor-publication-utc8-v7'
_CACHE = OrderedDict()
_LOCK = threading.RLock()
PUBLIC_FIELDS = ('published_at', 'published_at_is_imputed', 'published_at_is_sentinel', 'published_at_estimated',
    'publication_policy_version', 'publication_time_kind', 'publication_date', 'publication_time',
    'publication_timezone', 'publication_utc_offset', 'publication_clock_date', 'publication_time_day_offset',
    'publication_source_clock', 'publication_metadata_ref')


def value_key(value):
    if value is None or isinstance(value, bool):
        return value
    try:
        number = Decimal(str(value))
        if number.is_finite():
            return {'number': str(number.normalize()) if number else '0'}
    except (InvalidOperation, ValueError):
        pass
    return value


def identity(factor_id, row, versioned=True):
    key = dict(factor_id=factor_id, date=row.get('period_end', row.get('date')),
        dimensions=row.get('dimensions', {}), value=value_key(row.get('value')),
        source=row.get('source', ''), source_indicator=row.get('source_indicator'), source_field=row.get('source_field'))
    if versioned:
        key['source_version_sha256'] = row.get('source_version_sha256')
        if not key['source_version_sha256']:
            key['source_capture'] = row.get('source_capture')
    return digest(key)


def validate_clock(value):
    point = datetime.fromisoformat(value)
    if point.utcoffset() != timedelta(hours=8):
        raise ValueError('publication_timestamp_must_be_utc8')
    return point


class PublicationTimes:
    def __init__(self, root=None, manifest=None):
        self.root = Path(root) if root is not None else MACRO_FACTORS_ROOT
        self.directory = self.root / '_metadata/publication_times'
        path = self.directory / 'index.json'
        self.manifest = manifest if manifest is not None else (json.loads(path.read_text()) if path.exists() else None)
        if self.manifest and (self.manifest.get('version') != 1 or self.manifest.get('policy') != POLICY):
            raise ValueError('unsupported_publication_metadata_policy')
        self._signature = dict(policy=POLICY, version=1, sha256=digest(self.manifest)) if self.manifest else None

    @property
    def signature(self):
        return self._signature

    def _factor(self, factor_id):
        spec = self.manifest.get('factors', {}).get(factor_id) if self.manifest else None
        if not spec:
            return {}, {}
        cache_key = (str(self.root.resolve()), self.signature['sha256'], factor_id)
        with _LOCK:
            if cache_key in _CACHE:
                _CACHE.move_to_end(cache_key)
                return _CACHE[cache_key]
        path = (self.directory / spec['file']).resolve()
        if not path.is_relative_to(self.directory.resolve()):
            raise ValueError('invalid_publication_metadata_path')
        raw = gzip.decompress(path.read_bytes())
        if hashlib.sha256(raw).hexdigest() != spec['sha256']:
            raise ValueError('publication_metadata_hash_mismatch')
        payload = json.loads(raw)
        if payload['factor_id'] != factor_id:
            raise ValueError('publication_metadata_factor_mismatch')
        exact = payload['entries']; semantic = {}
        for key, entry in exact.items():
            validate_clock(entry['metadata']['published_at'])
            candidate = semantic.get(entry['semantic_key'])
            if candidate is None or entry['metadata']['published_at'] > candidate[1]['metadata']['published_at']:
                semantic[entry['semantic_key']] = (key, entry)
        result = exact, semantic
        with _LOCK:
            _CACHE[cache_key] = result
            while len(_CACHE) > 3:
                _CACHE.popitem(last=False)
        return result

    def metadata(self, factor_id, row):
        if not self.manifest:
            return None
        exact, semantic = self._factor(factor_id)
        key = identity(factor_id, row); entry = exact.get(key); binding = 'exact_source_version'
        if entry is None:
            found = semantic.get(identity(factor_id, row, versioned=False))
            if found:
                key, entry = found; binding = 'same_value_source_identity'
        if entry is None:
            if row.get('value') is not None:
                return None
            metadata = dict(published_at=SENTINEL, published_at_is_imputed=True,
                published_at_is_sentinel=True, published_at_estimated=True, publication_policy_version=7,
                publication_time_kind='empty_value_future_sentinel', publication_date='2099-12-31',
                publication_time='23:59:59', publication_timezone='Asia/Shanghai', publication_utc_offset='+08:00',
                publication_clock_date='2099-12-31', publication_time_day_offset=0)
            binding = 'policy_for_new_empty_value'
        else:
            metadata = deepcopy(entry['metadata'])
            if binding != 'exact_source_version':
                metadata['published_at_estimated'] = True
        metadata['publication_metadata_ref'] = dict(policy=POLICY, registry_sha256=self.signature['sha256'],
            factor_id=factor_id, record_key=key, binding=binding,
            source_evidence=self.manifest['evidence_directory'] + '/factors/' + factor_id + '.jsonl.gz')
        return metadata

    def enrich(self, factor_id, row, compact=False):
        metadata = self.metadata(factor_id, row)
        if not metadata:
            return row
        if compact:
            metadata = {k: metadata[k] for k in PUBLIC_FIELDS if k in metadata}
        return dict(row, **metadata)
