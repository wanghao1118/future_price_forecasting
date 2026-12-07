"""Deletion stops real workers before removing experiment-owned artifacts."""

import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from env.runtime.evaluation import EvaluationManager, write_json
from strategy.experiments import ExperimentStore
from env.runtime.task_process import run_process, TaskCancelled


class ExperimentDeletionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.manager = EvaluationManager(self.root / 'evaluations', None, None)
        self.store = ExperimentStore(self.root, None, self.root / 'news.db', self.manager)
        self.experiment_id = 'exp-0123456789ab'
        self.store._data['items'] = [{'id': self.experiment_id, 'name': 'delete test', 'status': 'ready'}]
        self.store._save()
        self.directory = self.store.root / self.experiment_id
        self.directory.mkdir()
        (self.directory / 'strategy.md').write_text('# strategy')

    def run_record(self, run_id, owner):
        path = self.manager.root / 'runs' / run_id
        write_json(path / 'run.json', {'run_id': run_id, 'experiment_id': owner, 'status': 'queued'})
        return path

    def wait_file(self, path):
        deadline = time.monotonic() + 5
        while not path.exists() and time.monotonic() < deadline:
            time.sleep(.02)
        self.assertTrue(path.exists())

    def test_delete_kills_running_process_and_its_child_before_removing_files(self):
        run = self.run_record('owned-run', self.experiment_id)
        other = self.run_record('other-run', 'exp-unrelated')
        marker = self.root / 'processes.json'
        script = ('import os,json,subprocess,sys,time; from pathlib import Path; '
                  'p=subprocess.Popen([sys.executable,"-c","import time; time.sleep(120)"]); '
                  f'Path({str(marker)!r}).write_text(json.dumps([os.getpid(),p.pid])); time.sleep(120)')
        real_run_process = run_process
        def worker(command, **kwargs):
            return real_run_process([sys.executable, '-c', script], **kwargs)
        with patch('env.runtime.evaluation.run_process', side_effect=worker):
            self.manager._launch('owned-run', 1, False)
            self.wait_file(marker)
            pids = json.loads(marker.read_text())
            result = self.store.delete(self.experiment_id)
        self.assertTrue(result['tasks_stopped'])
        self.assertEqual(result['deleted_run_ids'], ['owned-run'])
        self.assertFalse(run.exists())
        self.assertFalse(self.directory.exists())
        self.assertTrue(other.exists())
        self.assertIsNone(self.store._find(self.experiment_id))
        for pid in pids:
            deadline = time.monotonic() + 3
            while time.monotonic() < deadline:
                status = subprocess.run(['ps', '-o', 'stat=', '-p', str(pid)], capture_output=True, text=True).stdout.strip()
                if not status or status.startswith('Z'):
                    break
                time.sleep(.02)
            self.assertTrue(not status or status.startswith('Z'), (pid, status))
        time.sleep(.1)
        self.assertFalse(run.exists())

    def test_locked_external_worker_prevents_false_success_and_retains_files(self):
        run = self.run_record('external-run', self.experiment_id)
        with (run / 'execution.lock').open('a') as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            with self.assertRaisesRegex(RuntimeError, '尚未停止'):
                self.store.delete(self.experiment_id)
        self.assertTrue(self.directory.exists())
        self.assertEqual(self.store._find(self.experiment_id)['status'], 'deleting')
        self.store.delete(self.experiment_id)
        self.assertFalse(self.directory.exists())

    def test_delete_cancels_build_and_prevents_stale_task_restart(self):
        marker = self.root / 'building'
        failures = []
        def build(experiment_id):
            try:
                run_process([sys.executable, '-c', f'from pathlib import Path; import time; Path({str(marker)!r}).touch(); time.sleep(120)'],
                            cancel_event=self.store._cancel_events[experiment_id])
            except TaskCancelled:
                failures.append('cancelled')
        self.store._start_task(self.experiment_id, build, 'test-build')
        self.wait_file(marker)
        self.store.delete(self.experiment_id)
        self.assertEqual(failures, ['cancelled'])
        with patch.object(threading.Thread, 'start') as start:
            self.store._start_task(self.experiment_id, build, 'stale-build')
            start.assert_not_called()
        self.assertFalse(self.directory.exists())

    def test_real_evaluation_worker_runs_in_managed_process(self):
        run = self.run_record('invalid-input', self.experiment_id)
        self.manager._launch('invalid-input', 1, False)
        self.manager._threads['invalid-input'].join(timeout=10)
        self.assertFalse(self.manager._threads['invalid-input'].is_alive())
        self.assertEqual(json.loads((run / 'run.json').read_text())['status'], 'failed')


if __name__ == '__main__':
    unittest.main()
