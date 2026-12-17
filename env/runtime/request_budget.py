"""Shared, opt-in project request/token admission across evaluation processes."""
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import time
import uuid

from front_end.paths import OPS_RUNTIME_ROOT
from front_end.indicator_archive import write_json


def _output_cap(payload):
    return max(int(payload.get(k) or 0) for k in
               ('max_tokens', 'max_completion_tokens', 'max_output_tokens'))


def estimate_tokens(payload):
    # Reserve the full output cap until the gateway reports actual usage.
    text = json.dumps(payload, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    nonascii = sum(ord(c) > 127 for c in text)
    return max(1, math.ceil((len(text)-nonascii)/4+nonascii*1.1)+_output_cap(payload))


def _namespace(api_key, base_url):
    fingerprint = hashlib.sha256(api_key.encode()).hexdigest()
    namespace = hashlib.sha256((base_url+'|'+fingerprint).encode()).hexdigest()[:24]
    return fingerprint, namespace


def _alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def defer(api_key, base_url, seconds=60, root=None):
    """Share a project throttle, falling back to full reservations if necessary."""
    root = Path(root or OPS_RUNTIME_ROOT)
    config_path = root/'aihub-request-budget.json'
    if not config_path.exists():
        return
    config = json.loads(config_path.read_text())
    fingerprint, namespace = _namespace(api_key, base_url)
    if not config.get('enabled') or config.get('scope_keys') and fingerprint not in config['scope_keys']:
        return
    directory = root/'aihub-request-budget'
    directory.mkdir(parents=True, exist_ok=True)
    file = directory/(namespace+'.json')
    with (directory/(namespace+'.lock')).open('a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = json.loads(file.read_text()) if file.exists() else {'tickets': []}
        state['blocked_until'] = max(state.get('blocked_until', 0), time.time()+seconds)
        write_json(file, state)
        if config.get('settle_actual_usage'):
            config['settle_actual_usage'] = False
            config['usage_settlement_fallback'] = 'Project throttle observed; keep full output reservations.'
            write_json(config_path, config)


def acquire(api_key, base_url, payload, *, remaining=None, work=None, root=None,
            clock=None, sleep=None):
    root = Path(root or OPS_RUNTIME_ROOT)
    clock, sleep = clock or time.time, sleep or time.sleep
    config_path = root/'aihub-request-budget.json'
    if not config_path.exists():
        return
    config = json.loads(config_path.read_text())
    fingerprint, namespace = _namespace(api_key, base_url)
    if not config.get('enabled') or config.get('scope_keys') and fingerprint not in config['scope_keys']:
        return
    rpm, tpm = int(config['requests_per_minute']), int(config['tokens_per_minute'])
    window = float(config.get('window_seconds', 60))
    if not 1 <= rpm <= 60 or not 1 <= tpm <= 1000000 or not 1 <= window <= 60:
        raise ValueError('Invalid shared API budget')
    cost = estimate_tokens(payload)
    if cost > 1000000:
        raise ValueError('Estimated request exceeds the project token ceiling')
    directory = root/'aihub-request-budget'
    directory.mkdir(parents=True, exist_ok=True)
    queues = directory/'queues'
    queues.mkdir(exist_ok=True)
    state_path, queue_path = directory/(namespace+'.json'), queues/(namespace+'.json')
    ticket_id, started, last_note = uuid.uuid4().hex, clock(), -float('inf')
    queued = False
    try:
        while True:
            now = clock()
            if remaining is not None:
                available = remaining()
                if available is not None and available <= 1:
                    raise TimeoutError('Live deadline leaves no shared API budget wait')
            with (directory/(namespace+'.lock')).open('a+') as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                state = json.loads(state_path.read_text()) if state_path.exists() else {'tickets': []}
                tickets = [r for r in state['tickets'] if 0 <= now-r[0] < window]
                queue = json.loads(queue_path.read_text()) if queue_path.exists() else []
                queue = [r for r in queue if now-r['updated'] < 120 and _alive(r['pid'])]
                own = next((r for r in queue if r['id'] == ticket_id), None)
                if own is None:
                    own = dict(id=ticket_id, pid=os.getpid(), updated=now)
                    queue.append(own)
                own['updated'] = now
                queued = True
                used = sum(r[1] for r in tickets)
                can_fit = used+cost <= tpm or not tickets and cost <= 1000000
                ready = now >= max(float(config.get('not_before', 0)), state.get('blocked_until', 0))
                if queue[0]['id'] == ticket_id and ready and len(tickets) < rpm and can_fit:
                    tickets.append([now, cost, ticket_id])
                    state['tickets'] = tickets
                    write_json(state_path, state)
                    write_json(queue_path, queue[1:])
                    queued = False
                    if work is not None and now > started+1:
                        write_json(Path(work)/'api-budget-wait.json', dict(
                            status='admitted', wait_seconds=round(now-started, 2), estimated_tokens=cost))
                    return dict(root=str(root), namespace=namespace, id=ticket_id,
                                estimated_input=max(0, cost-_output_cap(payload)))
                write_json(queue_path, queue)
            if work is not None and now-last_note >= 20:
                write_json(Path(work)/'api-budget-wait.json', dict(
                    status='waiting_for_shared_project_budget', wait_seconds=round(now-started, 2),
                    estimated_tokens=cost))
                last_note = now
            sleep(.5)
    finally:
        if queued:
            with (directory/(namespace+'.lock')).open('a+') as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                queue = json.loads(queue_path.read_text()) if queue_path.exists() else []
                write_json(queue_path, [r for r in queue if r['id'] != ticket_id])


def settle(reservation, usage, *, work=None):
    """Reconcile only a successful gateway response with complete token counts."""
    if not reservation or not isinstance(usage, dict):
        return
    prompt = usage.get('prompt_tokens', usage.get('input_tokens'))
    output = usage.get('completion_tokens', usage.get('output_tokens'))
    if type(prompt) is not int or type(output) is not int or prompt < 0 or output < 0:
        return
    total = usage.get('total_tokens', prompt+output)
    if type(total) is not int or total < prompt+output or total <= 0:
        return
    root = Path(reservation['root'])
    config = json.loads((root/'aihub-request-budget.json').read_text())
    if not config.get('enabled') or not config.get('settle_actual_usage'):
        return
    directory = root/'aihub-request-budget'
    file = directory/(reservation['namespace']+'.json')
    with (directory/(reservation['namespace']+'.lock')).open('a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = json.loads(file.read_text())
        ticket = next((r for r in state['tickets'] if len(r)>2 and r[2] == reservation['id']), None)
        if ticket is None:
            return  # Expired reservations cannot change newer requests.
        before = ticket[1]
        ticket[1] = max(total, reservation['estimated_input']+output)
        write_json(file, state)
        if work is not None:
            with (Path(work)/'api-budget-settlement.jsonl').open('a', encoding='utf-8') as log:
                os.chmod(log.name, 0o600)
                log.write(json.dumps(dict(at=time.time(), reserved=before, settled=ticket[1],
                                          prompt_tokens=prompt, output_tokens=output))+'\n')
