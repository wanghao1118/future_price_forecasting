"""Cross-instance quota accounting without storing prompts or credentials."""
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from env.runtime.request_budget import acquire, defer, estimate_tokens, settle, _namespace


class RequestBudgetTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        self.now=1000.;self.sleeps=[]
        self.config=dict(enabled=True,requests_per_minute=2,tokens_per_minute=100,window_seconds=10)
        self.save()
    def save(self): (self.root/'aihub-request-budget.json').write_text(json.dumps(self.config))
    def sleep(self,seconds):self.sleeps.append(seconds);self.now+=seconds
    def call(self,key='private-fixture-key',remaining=None):
        return acquire(key,'https://fixture.woa.com',{'private':'not persisted'},root=self.root,
                       clock=lambda:self.now,sleep=self.sleep,remaining=remaining)
    def test_two_instances_share_request_window_and_private_inputs_are_not_saved(self):
        with patch('env.runtime.request_budget.estimate_tokens',return_value=1):
            self.call();self.call();self.assertEqual(self.now,1000)
            self.call();self.assertGreaterEqual(self.now,1010)
        saved=''.join(p.read_text() for p in (self.root/'aihub-request-budget').glob('*.json'))
        self.assertNotIn('private-fixture-key',saved);self.assertNotIn('not persisted',saved)
    def test_token_window_applies_even_when_request_count_has_capacity(self):
        self.config['requests_per_minute']=50;self.save()
        with patch('env.runtime.request_budget.estimate_tokens',return_value=60):
            self.call();self.call();self.assertGreaterEqual(self.now,1010)
    def test_budget_can_be_disabled_or_scoped_away_from_an_unrelated_key(self):
        self.config['scope_keys']=['unrelated'];self.save();self.call()
        self.assertFalse((self.root/'aihub-request-budget').exists())
    def test_expired_live_deadline_is_not_allowed_to_wait(self):
        with self.assertRaises(TimeoutError):self.call(remaining=lambda:0)
    def test_output_cap_is_part_of_conservative_token_estimate(self):
        self.assertGreaterEqual(estimate_tokens({'messages':[],'max_tokens':32000}),32000)

    def test_a_smaller_request_cannot_overtake_an_older_large_waiter(self):
        self.config.update(requests_per_minute=50, window_seconds=1)
        self.save()
        _, namespace = _namespace('key', 'https://fixture.woa.com')
        directory = self.root/'aihub-request-budget'
        directory.mkdir()
        (directory/(namespace+'.json')).write_text(json.dumps({'tickets': [[time.time(), 80]]}))
        admitted = []
        def request(label, cost):
            receipt = acquire('key', 'https://fixture.woa.com', {'cost': cost}, root=self.root,
                              sleep=lambda _: time.sleep(.01))
            admitted.append((label, receipt['id']))
        with patch('env.runtime.request_budget.estimate_tokens', side_effect=lambda p: p['cost']):
            first = threading.Thread(target=request, args=('large', 80))
            first.start()
            queue_file = directory/'queues'/(namespace+'.json')
            deadline = time.time()+1
            while not queue_file.exists() and time.time() < deadline:
                time.sleep(.005)
            second = threading.Thread(target=request, args=('small', 10))
            second.start()
            time.sleep(.05)
            self.assertEqual(admitted, [])
            first.join(3)
            second.join(3)
        self.assertFalse(first.is_alive())
        self.assertFalse(second.is_alive())
        # The first reservation may expire from the one-second quota window
        # before both threads finish; the admission history retains its order.
        self.assertEqual([label for label, _ in admitted], ['large', 'small'])

    def test_dead_queue_owners_do_not_block_new_requests(self):
        _, namespace = _namespace('private-fixture-key', 'https://fixture.woa.com')
        directory = self.root/'aihub-request-budget'/'queues'
        directory.mkdir(parents=True)
        (directory/(namespace+'.json')).write_text(json.dumps([
            dict(id='dead', pid=2147483647, updated=self.now)]))
        self.call()
        self.assertEqual(self.sleeps, [])

    def test_deadline_expiring_in_queue_removes_its_ticket(self):
        calls = iter([30, 0])
        with patch('env.runtime.request_budget.estimate_tokens', return_value=100):
            self.call()
            with self.assertRaises(TimeoutError):
                self.call(remaining=lambda: next(calls))
        for file in (self.root/'aihub-request-budget'/'queues').glob('*.json'):
            self.assertEqual(json.loads(file.read_text()), [])

    def reservation(self):
        self.config['settle_actual_usage'] = True
        self.save()
        with patch('env.runtime.request_budget.estimate_tokens', return_value=100):
            ticket = acquire('key', 'https://fixture.woa.com', {'max_tokens': 60}, root=self.root,
                             clock=lambda: self.now, sleep=self.sleep)
        file = self.root/'aihub-request-budget'/(ticket['namespace']+'.json')
        return ticket, file

    def test_successful_usage_releases_only_unused_output_and_keeps_request_count(self):
        ticket, file = self.reservation()
        before = json.loads(file.read_text())['tickets'][0]
        settle(ticket, dict(prompt_tokens=45, completion_tokens=5, total_tokens=50))
        after = json.loads(file.read_text())['tickets']
        self.assertEqual(len(after), 1)
        self.assertEqual(after[0][0], before[0])
        self.assertEqual(after[0][1], 50)

    def test_underestimated_input_is_corrected_upward_from_gateway_usage(self):
        ticket, file = self.reservation()
        settle(ticket, dict(input_tokens=120, output_tokens=5, total_tokens=125))
        self.assertEqual(json.loads(file.read_text())['tickets'][0][1], 125)

    def test_missing_usage_and_expired_tickets_never_refund_new_requests(self):
        ticket, file = self.reservation()
        settle(ticket, dict(total_tokens=10))
        self.assertEqual(json.loads(file.read_text())['tickets'][0][1], 100)
        file.write_text(json.dumps({'tickets': [[1010, 90, 'new']]}))
        settle(ticket, dict(prompt_tokens=1, completion_tokens=1, total_tokens=2))
        self.assertEqual(json.loads(file.read_text())['tickets'], [[1010, 90, 'new']])

    def test_project_throttle_turns_off_usage_refunds_and_shares_cooldown(self):
        ticket, file = self.reservation()
        defer('key', 'https://fixture.woa.com', root=self.root)
        self.assertFalse(json.loads((self.root/'aihub-request-budget.json').read_text())['settle_actual_usage'])
        self.assertGreater(json.loads(file.read_text())['blocked_until'], time.time())
        settle(ticket, dict(prompt_tokens=1, completion_tokens=1, total_tokens=2))
        self.assertEqual(json.loads(file.read_text())['tickets'][0][1], 100)


if __name__=='__main__':unittest.main()
