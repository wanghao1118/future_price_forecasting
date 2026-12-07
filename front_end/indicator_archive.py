"""Immutable captures for point-in-time macro retrieval (not historical vintages)."""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def timestamp(value):
    if not isinstance(value, str) or 'T' not in value:
        raise ValueError('explicit_timezone_timestamp_required')
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError('explicit_timezone_timestamp_required')
    return result.astimezone(timezone.utc)


def utc_now():
    return datetime.now(timezone.utc)


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile('w', dir=path.parent, encoding='utf-8', delete=False) as stream:
        os.chmod(stream.name, 0o600)
        stream.write(canonical(value))
        name = stream.name
    os.replace(name, path)


def validate_entry(entry, spec):
    if (entry.get('kind') != 'real_macro_indicator_response'
            or entry['normalized']['indicator'] != spec
            or digest(entry['raw_response']) != entry['raw_sha256']
            or digest(entry['normalized']) != entry['normalized_sha256']):
        raise ValueError('invalid_source_capture')
    timestamp(entry['normalized']['fetched_at'])


class IndicatorArchive:
    def __init__(self, directory):
        self.directory = Path(directory)

    def capture(self, cache_file, spec):
        # fstat binds the completion upper bound to the opened inode, even if the
        # cache is atomically replaced by a concurrent provider refresh.
        with Path(cache_file).open(encoding='utf-8') as stream:
            entry = json.load(stream)
            modified = datetime.fromtimestamp(os.fstat(stream.fileno()).st_mtime, timezone.utc)
        validate_entry(entry, spec)
        captured = max(timestamp(entry['normalized']['fetched_at']), modified)
        if captured > utc_now():
            raise ValueError('future_source_capture')
        body = dict(version=1, indicator_id=spec['id'], captured_at=captured.isoformat(),
                    availability_basis='host_cache_capture_upper_bound', entry=entry)
        snapshot_id = digest(body)
        path = self.directory / spec['id'] / (snapshot_id + '.json')
        if not path.exists():
            write_json(path, dict(body, snapshot_id=snapshot_id))
        return snapshot_id

    def select(self, spec, cutoff):
        eligible = []
        for path in (self.directory / spec['id']).glob('*.json'):
            try:
                body = json.loads(path.read_text(encoding='utf-8'))
                snapshot_id = body.pop('snapshot_id')
                if snapshot_id != path.stem or digest(body) != snapshot_id or body['indicator_id'] != spec['id']:
                    continue
                validate_entry(body['entry'], spec)
                captured = timestamp(body['captured_at'])
                if timestamp(body['entry']['normalized']['fetched_at']) > captured:
                    continue
                if captured < cutoff and captured <= utc_now():
                    eligible.append((captured, snapshot_id, body))
            except (OSError, ValueError, TypeError, KeyError):
                continue
        if not eligible:
            return None
        _, snapshot_id, body = max(eligible, key=lambda item: (item[0], item[1]))
        return dict(body, snapshot_id=snapshot_id)
