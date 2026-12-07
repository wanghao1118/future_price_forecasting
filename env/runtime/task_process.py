"""Interruptible child processes owned by a single experiment or evaluation."""

import os
import signal
import subprocess
import time


class TaskCancelled(RuntimeError):
    pass


def run_process(command, *, cancel_event, timeout=None, input=None, **kwargs):
    """Cancel the whole process group, including CLI/MCP descendants, and reap it."""
    if cancel_event.is_set():
        raise TaskCancelled("实验已删除，任务已取消")
    process = subprocess.Popen(command, start_new_session=True, **kwargs)
    started = time.monotonic()
    first = True
    try:
        while True:
            if cancel_event.is_set():
                raise TaskCancelled("实验已删除，任务已取消")
            remaining = None if timeout is None else timeout - (time.monotonic() - started)
            if remaining is not None and remaining <= 0:
                raise subprocess.TimeoutExpired(command, timeout)
            try:
                stdout, stderr = process.communicate(input if first else None,
                                                     timeout=min(0.2, remaining) if remaining else 0.2)
                return subprocess.CompletedProcess(command, process.returncode, stdout, stderr)
            except subprocess.TimeoutExpired:
                first = False
    finally:
        # Reap descendants even if the group leader has already exited.
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.communicate()
