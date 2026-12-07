from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

from env.runtime.evaluation import EvaluationManager, digest, read_json, write_json
from env.env_v3.agents.memory_leakage import read_check
from env.runtime.memory_leakage_backfill import Backfill, plan, protected
from front_end.tests.test_evaluation import FakeBenchmark, FakeNews
from front_end.tests.test_memory_leakage_agent import evidence
from front_end.tests.test_trading_v3 import action


class MemoryBackfillTest(unittest.TestCase):
    def fixture(self, root):
        write_json(root / 'experiments/experiments.json', {'items': [dict(id='old', name='old v2', environment='env-v2',
            status='completed', evaluation_runs={'backtesting-v1': [dict(run_id='old-run')]})]})
        run = root / 'evaluations/runs/old-run'
        run_record = dict(experiment_id='old', trading_environment_id='env-v2', status='completed', total=2,
                          metrics=[dict(profit=777)])
        write_json(run / 'run.json', run_record)
        material, trace = evidence()
        attempt = run / 'cases/case-one/attempt-0123456789'
        write_json(attempt / 'input.json', material)
        write_json(attempt / 'model/conversation.json', trace)
        original = dict(case_id='case-one', attempt=attempt.name, status='success', predicted=action(),
            actual={'private_future_label': 999}, trade_metrics={'profit': 777}, input_sha256=digest(material),
            trace_file=str((attempt / 'model/conversation.json').relative_to(run)))
        write_json(run / 'cases/case-one/result.json', original)
        missing = dict(case_id='missing', status='failed', error='original failure', actual={'private_future_label': 999})
        write_json(run / 'cases/missing/result.json', missing)
        return run, run_record, original, missing

    def test_backfill_adds_results_without_changing_trades_and_is_resumable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            run, metadata, original, missing = self.fixture(root)
            calls = []
            def checker(model, prompt, **kwargs):
                calls.append(prompt)
                self.assertNotIn('private_future_label', prompt)
                self.assertIn('420 万桶', prompt)
                return {'case-one': [{'库存下降 420 万桶': 4}]}
            batch, manifest = plan(root)
            self.assertEqual(manifest['total'], 2)
            result = Backfill(root, batch, checker).run(workers=2, retry_failed=0)
            self.assertEqual(result['statuses'], {'completed': 1, 'not_available': 1})
            self.assertEqual(result['cases_with_findings'], 1)
            merged_audit = read_json(batch / 'runs/old-run/memory-leakage-audit.json')
            self.assertEqual(merged_audit['missing']['status'], 'not_available')
            self.assertEqual(read_json(run / 'run.json'), metadata)
            for case_id, before in [('case-one', original), ('missing', missing)]:
                record = read_json(run / 'cases' / case_id / 'result.json')
                self.assertEqual(protected(record), before)
                report = read_check(run, record)
                self.assertEqual(report['status'], 'completed' if case_id == 'case-one' else 'not_available')
                self.assertEqual(read_json(run / 'cases' / case_id / 'memory-leakage.json'), report['result'])
            manager = EvaluationManager(root / 'evaluations', FakeBenchmark(), FakeNews())
            self.assertEqual(manager.get_case_trace('old-run', 'missing')['memory_leakage_check']['status'], 'not_available')
            Backfill(root, batch, checker).run(workers=2, retry_failed=0)
            self.assertEqual(len(calls), 1)
            altered = read_json(run / 'cases/case-one/result.json')
            altered['predicted']['buy_long'] = 2
            self.assertEqual(read_check(run, altered)['status'], 'failed')

    def test_changed_saved_input_is_not_presented_as_clean(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            run, _, _, _ = self.fixture(root)
            batch, _ = plan(root)
            write_json(run / 'cases/case-one/attempt-0123456789/input.json', {'tampered': True})
            def forbidden(*args, **kwargs):
                self.fail('Invalid original inputs must never be sent to the checker')
            summary = Backfill(root, batch, forbidden).run(workers=1, retry_failed=0)
            self.assertEqual(summary['statuses'], {'not_available': 2})
            record = read_json(run / 'cases/case-one/result.json')
            self.assertEqual(record['memory_leakage_check']['reason'], 'input_hash_mismatch')
