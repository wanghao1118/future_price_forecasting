"""Persistent user-requested pause of evaluation execution and dispatch."""

import json
import re
from pathlib import Path


def has_recent_case_activity(run_path, cutoff):
    """Include nested retrieval, grading and audit work in the current attempt."""
    for progress_path in (Path(run_path) / 'cases').glob('*/progress.json'):
        try:
            if progress_path.stat().st_mtime >= cutoff:
                return True
            attempt = json.loads(progress_path.read_text()).get('attempt')
            if not isinstance(attempt, str) or not re.fullmatch(r'attempt-[a-f0-9]{10}', attempt):
                continue
            # Older attempts can still have visible trace files; only the
            # attempt bound by progress.json can prove current activity.
            for file in (progress_path.parent / attempt).rglob('*'):
                try:
                    if file.is_file() and file.stat().st_mtime >= cutoff:
                        return True
                except OSError:
                    # Atomic writers rename/remove temporary files while the
                    # watchdog walks; keep checking the stable audit files.
                    continue
        except (OSError, ValueError, AttributeError):
            continue
    return False


def evaluations_paused(root):
    path = Path(root) / 'pause.json'
    if not path.exists():
        return False
    try:
        return json.loads(path.read_text()).get('paused') is True
    except (OSError, ValueError, AttributeError):
        return True


def require_evaluations_enabled(root):
    if evaluations_paused(root):
        raise ValueError('所有评估已按用户要求暂停，请先恢复评估')


def experiment_paused(root, experiment_id):
    if not experiment_id:
        return False
    path = Path(root) / 'paused-experiments.json'
    if not path.exists():
        return False
    try:
        return json.loads(path.read_text()).get('experiments', {}).get(experiment_id, {}).get('paused') is True
    except (OSError, ValueError, AttributeError):
        return True


def set_experiment_paused(root, experiment_id, paused, reason='User requested pause'):
    import fcntl
    from datetime import datetime, timezone
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    path = root / 'paused-experiments.json'
    with (root / 'paused-experiments.lock').open('a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = json.loads(path.read_text()) if path.exists() else {'experiments': {}}
        if paused:
            state.setdefault('experiments', {})[experiment_id] = dict(paused=True, reason=reason,
                paused_at=datetime.now(timezone.utc).isoformat())
        else:
            state.setdefault('experiments', {}).pop(experiment_id, None)
        from env.runtime.evaluation import write_json
        write_json(path, state)
