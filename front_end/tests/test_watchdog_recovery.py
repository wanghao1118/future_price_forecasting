"""Watchdog activity includes nested audits; recovery never kills the service."""
import os
from pathlib import Path
import signal
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

from env.runtime.evaluation import EvaluationManager, read_json, write_json
from env.runtime.evaluation_control import has_recent_case_activity
from strategy.experiments import ExperimentStore


class WatchdogRecoveryTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.manager=EvaluationManager(self.root/'evaluations',None,None)
        self.run_id='run-stalled';self.path=self.manager.root/'runs'/self.run_id
        self.record=dict(run_id=self.run_id,status='running',owner_pid=123456789,
                         updated_at='2000-01-01T00:00:00Z',succeeded=0,failed=0)
        write_json(self.path/'run.json',self.record)
        self.cutoff=time.time()-600

    def progress(self):
        file=self.path/'cases'/'fixture'/'progress.json'
        write_json(file,dict(attempt='attempt-0123456789',status='running'))
        os.utime(file,(self.cutoff-100,self.cutoff-100))
        return file.parent

    def test_nested_retrieval_and_grading_activity_prevent_false_stalls(self):
        case=self.progress()
        for name in ['model/search/call/time-normalization/attempt-1/prompt.json',
                     'search-evaluation/attempt-2/api-response-metadata.jsonl']:
            with self.subTest(path=name):
                file=case/'attempt-0123456789'/name;write_json(file,{'active':True})
                self.assertTrue(has_recent_case_activity(self.path,self.cutoff))
                os.utime(file,(self.cutoff-100,self.cutoff-100))
        self.assertFalse(has_recent_case_activity(self.path,self.cutoff))

    def test_old_attempt_activity_does_not_hide_a_stalled_current_attempt(self):
        case=self.progress()
        write_json(case/'attempt-abcdef0123'/'model/decision.json',{'old':True})
        self.assertFalse(has_recent_case_activity(self.path,self.cutoff))

    def test_disappearing_atomic_tempfile_does_not_hide_later_nested_activity(self):
        self.progress();gone=Mock();gone.is_file.return_value=True;gone.stat.side_effect=FileNotFoundError()
        active=Mock();active.is_file.return_value=True;active.stat.return_value.st_mtime=time.time()
        with patch.object(Path,'rglob',return_value=iter([gone,active])):
            self.assertTrue(has_recent_case_activity(self.path,self.cutoff))

    def test_active_nested_work_is_not_interrupted(self):
        case=self.progress();write_json(case/'attempt-0123456789'/'model/search/agent/input.json',{})
        with patch('env.runtime.evaluation._locked',return_value=True), patch('env.runtime.evaluation.os.killpg') as kill:
            self.assertFalse(self.manager.interrupt_stalled_run(self.run_id,inactive_before=self.cutoff))
            kill.assert_not_called()

    def test_only_verified_orphan_worker_group_is_terminated(self):
        held=[True];command='python -m env.runtime.evaluation_worker --root {} --run-id {} --workers 1'.format(self.manager.root,self.run_id)
        with patch('env.runtime.evaluation._locked',side_effect=lambda _:held[0]), \
             patch('env.runtime.evaluation.subprocess.check_output',return_value=command), \
             patch('env.runtime.evaluation.os.getpgid',return_value=self.record['owner_pid']), \
             patch('env.runtime.evaluation.os.killpg',side_effect=lambda *_:held.__setitem__(0,False)) as kill:
            self.assertTrue(self.manager.interrupt_stalled_run(self.run_id,inactive_before=self.cutoff))
            kill.assert_called_once_with(self.record['owner_pid'],signal.SIGTERM)
        self.assertEqual(read_json(self.path/'run.json')['status'],'failed')

    def test_other_run_process_is_never_terminated(self):
        command='python -m env.runtime.evaluation_worker --root {} --run-id other-run --workers 1'.format(self.manager.root)
        with patch('env.runtime.evaluation._locked',return_value=True), \
             patch('env.runtime.evaluation.subprocess.check_output',return_value=command), \
             patch('env.runtime.evaluation.os.getpgid',return_value=self.record['owner_pid']), \
             patch('env.runtime.evaluation.os.killpg') as kill:
            with self.assertRaisesRegex(RuntimeError,'not this evaluation'):
                self.manager.interrupt_stalled_run(self.run_id,inactive_before=self.cutoff)
            kill.assert_not_called()

    def test_watchdog_recovers_one_stalled_run_without_restarting_server(self):
        store=ExperimentStore(self.root,None,self.root/'news.sqlite3',self.manager)
        item=dict(id='fixture',name='fixture',status='ready',models=['deepseek-v4-pro'],
                  bmk=['backtesting-v1'],strategy_mode='independent-actions',
                  evaluation_runs={'backtesting-v1':[dict(self.record,model='deepseek-v4-pro')]})
        store._data=dict(items=[item]);thread=Mock();thread.is_alive.return_value=True
        self.manager._threads[self.run_id]=thread
        with patch.object(self.manager,'interrupt_stalled_run') as interrupt, \
             patch.object(self.manager,'get_run',return_value=dict(self.record,status='failed')), \
             patch.object(store,'_restart_evaluation',return_value=True) as restart, \
             patch('strategy.experiments.os.kill') as kill:
            store._watch_experiments()
            interrupt.assert_called_once()
            restart.assert_called_once()
            kill.assert_not_called()


if __name__=='__main__':unittest.main()
