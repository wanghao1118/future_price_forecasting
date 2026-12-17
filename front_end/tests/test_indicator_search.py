"""As-of version selection and independent model output must both fail closed."""
import copy
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from front_end.indicator_archive import digest, timestamp, write_json
from mcp.macro_factors_search.service import MacroFactorsSearch, SPECS, resolve, serve, parse_request, service_row

CUTOFF = '2026-11-24T12:00:00Z'
CAPTURE = '2026-11-23T12:00:00Z'


def review(model, prompt, **kwargs):
    payload = json.loads(prompt.split('UNTRUSTED_DATA_JSON:\n', 1)[1])
    return dict(request_sha256=payload['request_sha256'], decisions=[
        dict(row_id=row['row_id'], safe=True, reason='snapshot_before_cutoff') for row in payload['candidates']])


class MacroFactorsSearchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        from front_end.macro_data import MacroData
        self.provider = MacroData(self.root / 'cache')
        self.reviewer = Mock(side_effect=review)
        self.search = MacroFactorsSearch(self.provider, self.root / 'mcp', self.reviewer)

    def cache(self, identifier='dxy', rows=None, captured=CAPTURE, **extra):
        rows = rows if rows is not None else [dict(date='2026-11-20', close=103.25, is_current_date=False, published_date=None)]
        normalized = dict(indicator=SPECS[identifier], bars=rows, fetched_at=timestamp(captured).isoformat(),
                          source=dict(name='Fixture source', url='https://example.invalid'), **extra)
        raw = dict(fixture=rows)
        entry = dict(kind='real_macro_indicator_response', normalized=normalized, raw_response=raw,
                     normalized_sha256=digest(normalized), raw_sha256=digest(raw))
        path = self.provider.cache_dir / (identifier + '.json')
        write_json(path, entry)
        epoch = timestamp(captured).timestamp()
        os.utime(path, (epoch, epoch))
        return path

    def call(self, **changes):
        args = dict(factor_name='US Dollar Index', start_date='2026-11-01', end_date='2026-11-24', data_cutoff=CUTOFF)
        args.update(changes)
        return self.search.call(args)

    def test_full_catalog_aliases_and_shared_factor_codes(self):
        from mcp.macro_factors_search.factors.individual import DEFINITIONS
        self.assertEqual({r['id'] for r in self.search.list()['indicators']},set(DEFINITIONS))
        self.assertNotIn('oil_sc_monthly_market',DEFINITIONS)
        self.assertEqual(resolve('US Dollar Index'), ('dxy', None))
        self.assertEqual(resolve('美国10年TIPS名义收益率'), ('us10y', None))
        for name in ['G2', 'G3', 'G6', 'B3', 'CPI', 'NFP']:
            with self.assertRaises(ValueError):
                resolve(name)
        self.assertTrue(service_row()['experiment_selectable'])

    def test_snapshot_before_cutoff_and_actual_agent_hash_binding(self):
        self.cache()
        result = self.call()
        self.assertEqual(result['status'], 'ok')
        self.assertEqual(result['rows'][0]['observation']['close'], 103.25)
        self.assertEqual(self.reviewer.call_args.args[0], 'gpt-6.1-sol')
        evidence = result['rows'][0]['evidence']
        self.assertEqual(evidence['captured_at'], timestamp(CAPTURE).isoformat())
        self.assertFalse(evidence['historical_publication_times_verified'])
        receipt = self.root / 'mcp' / 'requests' / result['request_id'] / 'receipt.json'
        self.assertEqual(json.loads(receipt.read_text())['response_sha256'], digest(result))

    def test_equal_or_later_capture_never_released_even_if_old_release_date(self):
        for captured in [CUTOFF, '2026-11-25T10:00:00Z']:
            self.cache(captured=captured, rows=[dict(date='2026-11-20', close=987654321,
                is_current_date=False, published_date='2026-11-20')])
            result = self.call()
            self.assertEqual(result['rows'], [])
            self.assertEqual(result['reason'], 'no_verified_capture_before_cutoff')
            self.assertNotIn('987654321', json.dumps(result))
        self.reviewer.assert_not_called()

    def test_date_only_is_not_a_release_timestamp_and_timezone_required(self):
        self.cache(captured='2026-11-25T12:00:00Z')
        self.assertEqual(self.call()['rows'], [])
        for cutoff in ['2026-11-24', '2026-11-24T12:00:00']:
            self.assertEqual(self.call(data_cutoff=cutoff)['status'], 'unavailable')
        self.assertEqual(self.call(data_cutoff='2026-11-24T20:00:00+08:00')['rows'], [])

    def test_immutable_old_version_is_selected_after_new_revision(self):
        self.cache()
        first = self.call()
        self.cache(captured='2026-11-25T12:00:00Z', rows=[dict(date='2026-11-20', close=99999, is_current_date=False)])
        second = self.call()
        self.assertEqual(first['snapshot']['snapshot_id'], second['snapshot']['snapshot_id'])
        self.assertEqual(second['rows'][0]['observation']['close'], 103.25)
        self.assertNotIn('99999', json.dumps(second))

    def test_capture_uses_file_completion_upper_bound_not_only_fetched_at(self):
        path = self.cache()
        epoch = timestamp(CUTOFF).timestamp()
        os.utime(path, (epoch, epoch))
        self.assertEqual(self.call()['rows'], [])

    def test_source_and_archive_tampering_fail_closed(self):
        path = self.cache()
        entry = json.loads(path.read_text())
        entry['normalized']['bars'][0]['close'] = 8888
        path.write_text(json.dumps(entry))
        self.assertEqual(self.call()['rows'], [])
        self.cache()
        result = self.call()
        archive = self.search.archive.directory / 'dxy' / (result['snapshot']['snapshot_id'] + '.json')
        data = json.loads(archive.read_text()); data['entry']['normalized']['bars'][0]['close'] = 7777
        archive.write_text(json.dumps(data)); path.unlink()
        with patch.object(self.provider, 'get', side_effect=RuntimeError('offline')):
            self.assertEqual(self.call()['rows'], [])

    def test_provisional_future_and_conflicting_publication_excluded_before_agent(self):
        rows = [dict(date='2026-11-20', close=1, is_current_date=True),
                dict(date='2026-11-24', close=2, is_current_date=False),
                dict(date='2026-11-21', close=3, is_current_date=False, published_at=CUTOFF),
                dict(date='2026-11-21', close=4, is_current_date=False, source_published_at='20261125')]
        self.cache(rows=rows)
        result = self.call()
        self.assertEqual(result['rows'], [])
        self.reviewer.assert_not_called()
        self.assertEqual(sum(result['rejected']['hard'].values()), 4)

    def test_agent_rejection_and_missing_duplicate_or_corrupt_output_are_closed(self):
        self.cache()
        def reject(model, prompt, **kwargs):
            value = review(model, prompt, **kwargs)
            value['decisions'][0].update(safe=False, reason='unverifiable_dependency')
            return value
        self.reviewer.side_effect = reject
        self.assertEqual(self.call()['rows'], [])
        for mode in ['hash', 'missing', 'duplicate', 'contradictory', 'raise']:
            def bad(model, prompt, **kwargs):
                if mode == 'raise':
                    raise RuntimeError('test provider unavailable')
                value = review(model, prompt, **kwargs)
                if mode == 'hash': value['request_sha256'] = 'unbound'
                if mode == 'missing': value['decisions'] = []
                if mode == 'duplicate': value['decisions'] *= 2
                if mode == 'contradictory': value['decisions'][0]['reason'] = 'unknown'
                return value
            self.reviewer.side_effect = bad
            result = self.call()
            self.assertEqual(result['status'], 'unavailable')
            self.assertEqual(result['rows'], [])
            self.assertEqual(result['reason'], 'independent_agent_failed_closed')

    def test_calendar_future_event_schedule_can_be_known_before_cutoff(self):
        event = dict(id='CPI-test', name='美国 CPI', kind='CPI', scheduled_at='2026-11-30T13:30:00Z',
                     schedule_observed_at='2026-11-22T12:00:00Z', source_url='https://example.invalid', time_verified=True)
        self.cache('economic_calendar', rows=[], events=[event])
        result = self.call(factor_name='US Economic Release Calendar',end_date='2026-11-30')
        self.assertEqual(result['status'], 'ok')
        self.assertEqual(result['rows'][0]['evidence']['kind'], 'known_event_schedule')
        for field, value in [('schedule_observed_at', CUTOFF), ('time_verified', False), ('actual', 3.5)]:
            self.cache('economic_calendar', rows=[], events=[dict(event, **{field:value})])
            # The previous safe snapshot has the same completion time. Isolate
            # this adversarial capture instead of depending on digest ordering.
            import shutil
            shutil.rmtree(self.search.archive.directory)
            self.assertEqual(self.call(factor_name='US Economic Release Calendar')['rows'], [])

    def test_calendar_query_day_is_beijing_date_and_g8_children_resolve(self):
        event = dict(id='FOMC-test', name='FOMC', kind='FOMC', scheduled_at='2026-11-23T19:00:00Z',
                     schedule_observed_at='2026-11-22T12:00:00Z', source_url='https://example.invalid', time_verified=True)
        self.cache('economic_calendar', rows=[], events=[event])
        result = self.call(factor_name='US Economic Release Calendar', start_date='2026-11-24',end_date='2026-11-24')
        self.assertEqual(result['returned_count'], 1)
        self.assertEqual(self.call(factor_name='US Economic Release Calendar',start_date='2026-11-23',end_date='2026-11-23')['rows'], [])
        self.cache('g8', series=dict(fx=[dict(date='2026-11-20',close=7,is_current_date=False)],
                                   premium=[dict(date='2026-11-20',close=1,is_current_date=False)]))
        self.assertEqual(self.call(factor_name='g8:fx')['rows'][0]['series_id'], 'fx')
        self.assertEqual(self.call(factor_name='g8:premium')['rows'][0]['series_id'], 'premium')

    def test_period_end_range_and_no_global_latest_reference(self):
        row = dict(date='2026-09-30', period='2026Q3', close=.75, is_current_date=False)
        self.cache('gold_physical_ratio', rows=[row], reference={'future_secret_value':123456789},
                   views=[dict(id='value', name=SPECS['gold_physical_ratio']['name'], unit='倍', bars=[row])])
        self.assertEqual(self.call(factor_name='R4',start_date='2026-10-01')['rows'], [])
        result = self.call(factor_name='R4',start_date='2026-09-01',end_date='2026-09-30')
        self.assertEqual(result['returned_count'], 1)
        self.assertNotIn('future_secret_value', json.dumps(result))

    def test_pagination_has_no_unaudited_rows_and_exact_subseries(self):
        rows = [dict(date='2026-11-%02d' % day, close=day, is_current_date=False) for day in range(1, 21)]
        self.cache('sofr_iorb', rows=rows, views=[dict(id='value',name='G7 美元流动性',bars=rows),
                   dict(id='sofr', name='SOFR', unit='%', bars=rows)])
        first = self.call(factor_name='SOFR', limit=3, offset=2)
        self.assertEqual([r['observation']['close'] for r in first['rows']], [3,4,5])
        self.assertEqual(first['pagination']['next_offset'], 5)
        self.assertTrue(all(r['series_id'] == 'sofr' for r in first['rows']))
        self.assertEqual(first['time_gate']['checked'], 3)

    def test_primary_and_component_queries_each_return_one_factor_stream(self):
        self.cache('sofr_iorb',views=[
            dict(id='value',name='Liquidity spread',unit='bp',bars=[dict(date='2026-11-20',close=10,is_current_date=False)]),
            dict(id='sofr',name='SOFR',unit='%',bars=[dict(date='2026-11-20',close=4,is_current_date=False)]),
            dict(id='iorb',name='IORB',unit='%',bars=[dict(date='2026-11-20',close=3.9,is_current_date=False)])])
        primary=self.call(factor_name='sofr_iorb')
        self.assertEqual({r['series_id'] for r in primary['rows']},{'value'})
        component=self.call(factor_name='sofr_iorb_sofr')
        self.assertEqual({r['series_id'] for r in component['rows']},{'sofr'})
        self.assertEqual(component['rows'][0]['observation']['close'],4)
        self.assertEqual(component['rows'][0]['unit'],'%')

    def test_stdio_initialize_list_call_notification_and_invalid_protocol(self):
        self.cache()
        messages = [dict(jsonrpc='2.0',id=1,method='initialize',params={'protocolVersion':'unknown'}),
                    dict(jsonrpc='2.0',method='notifications/initialized'),
                    dict(jsonrpc='2.0',id=2,method='tools/list'),
                    dict(jsonrpc='2.0',id=3,method='tools/call',params={'name':'list_macro_factors'}),
                    dict(jsonrpc='2.0',id=4,method='tools/call',params={'name':'unauthorized'})]
        output = io.StringIO()
        serve(self.search, io.StringIO('\n'.join(json.dumps(m) for m in messages)+'\n{\n'), output)
        replies = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(len(replies), 5)
        self.assertEqual(replies[0]['result']['protocolVersion'], '2025-11-25')
        self.assertEqual(replies[0]['result']['serverInfo']['name'], 'Macro Factors Search')
        self.assertEqual([t['name'] for t in replies[1]['result']['tools']], ['macro_factors_search','list_macro_factors'])
        self.assertEqual({r['id'] for r in replies[2]['result']['structuredContent']['indicators']},{r['id'] for r in self.search.list()['indicators']})
        self.assertEqual(replies[3]['error']['code'], -32602)
        self.assertEqual(replies[4]['error']['code'], -32700)

    def test_request_validation_and_no_network_for_past_cached_query(self):
        self.cache()
        for changes in [dict(start_date='2026-12-01'),dict(limit=True),dict(offset=-1),dict(end_date='20261130')]:
            self.assertEqual(self.call(**changes)['status'], 'unavailable')
        with patch.object(self.provider,'get',side_effect=AssertionError('no historical refetch')) as fetch:
            self.assertEqual(self.call()['status'], 'ok')
            fetch.assert_not_called()

    def test_host_owned_cutoff_cannot_be_relaxed_by_caller(self):
        self.cache()
        self.search.max_cutoff = timestamp('2026-11-24T11:00:00Z')
        self.assertEqual(self.call()['status'], 'unavailable')
        self.assertEqual(self.call(data_cutoff='2026-11-24T11:00:00Z')['status'], 'ok')

    def test_provider_refresh_archives_old_version_without_a_prior_mcp_query(self):
        path = self.cache()
        entry = json.loads(path.read_text())
        normalized = copy.deepcopy(entry['normalized'])
        from mcp.macro_factors_search.service import utc_now
        normalized['fetched_at'] = utc_now().isoformat()
        normalized['bars'][0]['close'] = 99999
        self.provider._write(dict(revised=True), normalized)
        result = self.call()
        self.assertEqual(result['rows'][0]['observation']['close'], 103.25)
        self.assertNotIn('99999', json.dumps(result))

    def test_second_agent_batch_failure_withholds_the_whole_page(self):
        rows = [dict(date='2026-10-%02d' % day, close=day, is_current_date=False) for day in range(1, 31)]
        self.cache(rows=rows)
        count = 0
        def fail_second(model, prompt, **kwargs):
            nonlocal count
            count += 1
            if count == 2:
                raise RuntimeError('second batch unavailable')
            return review(model, prompt, **kwargs)
        self.reviewer.side_effect = fail_second
        result = self.call(start_date='2026-10-01')
        self.assertEqual(count, 2)
        self.assertEqual(result['status'], 'unavailable')
        self.assertEqual(result['rows'], [])


if __name__ == '__main__':
    unittest.main()
