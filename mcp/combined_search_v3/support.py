from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

def _utc_timestamp(value):
    """Independent retrieval-side parsing; never interpret a date as midnight."""
    if not isinstance(value, str) or not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?(?:Z|[+-]\d{2}:\d{2})", value):
        raise ValueError("unverified_timestamp")
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)

def _utc_text(value):
    return value.isoformat().replace("+00:00", "Z")

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()

def _now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")

def _private_dir(path):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(path, 0o700)
    return path

def _write_json(path, value):
    path = Path(path)
    _private_dir(path.parent)
    data = canonical(value).encode("utf-8")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        temporary = Path(output.name)
        os.chmod(temporary, 0o600)
        output.write(data)
        output.flush()
        os.fsync(output.fileno())
    os.replace(temporary, path)
    return {"path": str(path.resolve()), "sha256": hashlib.sha256(data).hexdigest()}
