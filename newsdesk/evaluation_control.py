"""Persistent user-requested pause of evaluation execution and dispatch."""

import json
from pathlib import Path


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
