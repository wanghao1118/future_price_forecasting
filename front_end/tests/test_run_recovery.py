"""Scoped execution overrides and bounded retries after successful progress."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

from env.runtime.evaluation import generation_overrides
from strategy.experiments import ExperimentStore, _run_stale_seconds


class RunRecoveryTests(unittest.TestCase):
    def test_generation_settings_are_opt_in_bounded_and_not_strategy_fields(self):
        self.assertEqual(generation_overrides({}),{})
        values=dict(max_output_tokens=32768,timeout=660,gateway_timeout=600)
        self.assertEqual(generation_overrides(dict(generation_overrides=values)),values)
        for values in [dict(max_output_tokens=True),dict(max_output_tokens=65537),dict(timeout=0),
                       dict(model='different-model'),dict(timeout=300,gateway_timeout=600)]:
            with self.assertRaises(ValueError):generation_overrides(dict(generation_overrides=values))

    def test_watchdog_waits_longer_than_the_explicit_request_timeout(self):
        self.assertEqual(_run_stale_seconds({}),600)
        self.assertEqual(_run_stale_seconds(dict(generation_overrides=dict(timeout=660))),780)
        self.assertEqual(_run_stale_seconds(dict(generation_overrides='invalid')),600)

    def test_progress_resets_retry_scope_but_same_stall_stays_bounded(self):
        with tempfile.TemporaryDirectory() as directory:
            data=Path(directory);run_path=data/'run';run_path.mkdir();(run_path/'execution.lock').touch()
            manager=Mock();manager._path.return_value=run_path
            store=ExperimentStore(data,None,data/'news.sqlite3',manager)
            item=dict(id='gc-fixture',name='GC',watchdog=dict(restart_counts={'run-fixture':3}))
            store._data=dict(version=1,items=[item])
            record=dict(run_id='run-fixture',succeeded=28)
            self.assertFalse(store._restart_evaluation(item,record,'same old limit'))
            record['retry_scope_by_progress']=True
            for _ in range(3):self.assertTrue(store._restart_evaluation(item,record,'retry current stall'))
            self.assertFalse(store._restart_evaluation(item,record,'limit still applies'))
            record['succeeded']=29
            self.assertTrue(store._restart_evaluation(item,record,'next stall after progress'))
            self.assertEqual(item['watchdog']['restart_counts']['run-fixture'],1)
            self.assertEqual(manager.resume.call_count,4)
            for call in manager.resume.call_args_list:
                self.assertEqual(call.kwargs,dict(workers=1,retry_failed=True))


if __name__=='__main__':unittest.main()
