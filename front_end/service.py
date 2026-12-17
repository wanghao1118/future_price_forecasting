"""Keep Future Signal running in the current user's session.

Run detached from an authorized terminal; this does not install a login service.
Only one supervisor may run for this workspace. Logs never include environment
variables, and the server inherits the caller's existing private configuration.
"""

from front_end.paths import OPS_RUNTIME_ROOT

import fcntl
import os
from pathlib import Path
import signal
import subprocess
import sys
import threading
import time

from front_end.private_config import load_private_aihub_config


ROOT = Path(__file__).resolve().parent.parent
STATE = OPS_RUNTIME_ROOT / "service"


def main():
    from front_end.paths import ensure_workspace_layout
    ensure_workspace_layout()
    load_private_aihub_config()
    STATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (STATE / "supervisor.lock").open("a+") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("A Future Signal supervisor is already running.")
        lock.seek(0)
        lock.truncate()
        lock.write(str(os.getpid()))
        lock.flush()
        stop = threading.Event()
        children = {}
        restart_at = {}
        terminated_children = set()
        child_specs = {
            "Future Signal": ([sys.executable, "-u", "-m", "front_end.server", "--port", "8765"], STATE / "server.pid"),
            "Macro Factors Search": ([sys.executable, "-u", "-m", "mcp.macro_factors_search.gateway"], STATE / "macro-factors-gateway-worker.pid"),
            "News Translation": ([sys.executable, "-u", "-m", "front_end.news_translation_worker"], STATE / "news-translation-worker.pid"),
        }

        def launch(name, command, pid_path):
            try:
                child_env = os.environ.copy()
                child_env["FUTURE_SIGNAL_SUPERVISED"] = "1"
                child = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL, env=child_env)
            except OSError as error:
                print("{} server could not start: {}. Retrying in 1 second.".format(name, error), flush=True)
                restart_at[name] = time.monotonic() + 1
                return
            children[name] = child
            pid_path.write_text(str(child.pid))
            print("Started {} server with pid {}.".format(name, child.pid), flush=True)

        def terminate_child(name, child):
            if name in terminated_children or child.poll() is not None:
                return
            child.terminate()
            terminated_children.add(name)

        def shutdown(signum, frame):
            stop.set()
            for name, child in children.items():
                terminate_child(name, child)

        signal.signal(signal.SIGTERM, shutdown)
        signal.signal(signal.SIGINT, shutdown)
        try:
            for name, (command, pid_path) in child_specs.items():
                launch(name, command, pid_path)
            while not stop.is_set():
                now = time.monotonic()
                for name, (command, pid_path) in child_specs.items():
                    child = children.get(name)
                    if child is None:
                        if now >= restart_at.get(name, 0):
                            launch(name, command, pid_path)
                        continue
                    code = child.poll()
                    if code is None:
                        continue
                    children.pop(name, None)
                    pid_path.unlink(missing_ok=True)
                    if not stop.is_set():
                        print("{} server exited with code {}; restarting in 1 second.".format(name, code), flush=True)
                        restart_at[name] = now + 1
                stop.wait(0.5)
        finally:
            for name, child in list(children.items()):
                terminate_child(name, child)
                try:
                    child.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()
                child_specs[name][1].unlink(missing_ok=True)
            for _, pid_path in child_specs.values():
                pid_path.unlink(missing_ok=True)
            lock.seek(0)
            lock.truncate()


if __name__ == "__main__":
    main()
