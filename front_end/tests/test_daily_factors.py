"""Daily P1 thresholds, rolling windows, source identity and publication guards."""

import base64
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import unittest
from unittest.mock import Mock, patch

import front_end.acm_source as acm_source
from front_end.daily_factors import CONFIG, SPECS, normalize
from front_end.public_proxy import oil_allowed_path


AT = datetime(2026, 11, 25, 9, tzinfo=timezone.utc)


def raw(identifier, values, dates=None):
    config = CONFIG[identifier]
    dates = dates or [(date(2026, 1, 2) + timedelta(days=i)).isoformat() for i in range(len(values))]
    records = [dict(indicator_name=config['source_name'], unit=config['source_unit'], value=str(value),
                    end_date=stamp, publish_date=stamp, info_source='fixture source') for stamp, value in zip(dates, values)]
    response = dict(content=[dict(type='text', text=json.dumps(dict(status='success', result=records)))])
    return dict(indicator_name=config['source_name'], batches=[dict(arguments=dict(start_date=config['warmup'], end_date='20261125'), response=response)])


def edit_rows(value, callback):
    part = value['batches'][0]['response']['content'][0]
    body = json.loads(part['text'])
    callback(body['result'])
    part['text'] = json.dumps(body)
    return value


class DailyFactorTests(unittest.TestCase):
    def test_yield_basis_points_and_inclusive_direction_thresholds(self):
        for identifier, threshold, direction in [('us30y', '.03', -1), ('breakeven10y', '.02', 1)]:
            from decimal import Decimal
            for change, score in [(Decimal(threshold), direction), (-Decimal(threshold), -direction), (Decimal('.001'), 0)]:
                result = normalize(raw(identifier, [1, 1 + change]), AT, identifier)
                self.assertEqual(result['reference']['score'], score)
                self.assertAlmostEqual(result['bars'][-1]['change_bp'], float(change * 100))
                self.assertIsNone(result['bars'][-1]['change_pct'])
                self.assertNotIn('open', result['bars'][-1])

    def test_ofr_preserves_negative_values_and_zero_baselines(self):
        for values, expected in [([-1, -.8], 1), ([-.8, -1], -1), ([0, .2], 1), ([-1, -.81], 0)]:
            result = normalize(raw('ofr_fsi', values), AT, 'ofr_fsi')
            self.assertEqual(result['reference']['score'], expected)
            self.assertIsNone(result['bars'][-1]['change_pct'])
        self.assertEqual(CONFIG['ofr_fsi']['source_name'], 'OFR金融压力指数:全球:日')

    def test_vix_relative_change_is_not_point_change(self):
        for end, expected in [(23, 1), (17, -1), (22.99, 0)]:
            result = normalize(raw('vix', [20, end]), AT, 'vix')
            self.assertEqual(result['reference']['score'], expected)
        self.assertEqual(normalize(raw('vix', [0, 20]), AT, 'vix')['reference']['score'], None)

    def test_spdr_compares_five_intervals_not_five_observations(self):
        result = normalize(raw('spdr', [100, 100, 100, 100, 100, 101]), AT, 'spdr')
        latest = result['bars'][-1]
        self.assertEqual(latest['change_5d_pct'], 1)
        self.assertEqual(latest['baseline_5d_date'], '2026-01-02')
        self.assertEqual(result['reference']['score'], 1)
        self.assertIsNone(result['bars'][-2]['reference_score'])
        self.assertEqual(normalize(raw('spdr', [100, 100, 100, 100, 100, 99]), AT, 'spdr')['reference']['score'], -1)

    def test_gpr_warmup_sample_std_and_including_current_observation(self):
        dates = [(date(2025, 11, 3) + timedelta(days=i)).isoformat() for i in range(60)]
        for last, score in [(200, 1), (50, -1), (100, 0)]:
            result = normalize(raw('gpr', [100] * 59 + [last], dates), AT, 'gpr')
            bar = result['bars'][-1]
            self.assertEqual(result['reference']['score'], score)
            self.assertAlmostEqual(bar['mean60'], (5900 + last) / 60)
            if last == 200:
                self.assertAlmostEqual(bar['std60'], 100 / (60 ** .5))
            self.assertEqual(result['history_coverage']['warmup_bars'], 59)
        self.assertIsNone(normalize(raw('gpr', [100, 200]), AT, 'gpr')['reference']['score'])

    def test_future_publication_and_conflicts_cannot_bridge_a_daily_change(self):
        value = raw('us30y', [1, 2, 3])
        def conflict(records):
            records.append(dict(records[1], value='4'))
        result = normalize(edit_rows(value, conflict), AT, 'us30y')
        self.assertEqual(len(result['bars']), 2)
        self.assertIsNone(result['bars'][-1]['change_bp'])
        value = edit_rows(raw('spdr', [100] * 6), lambda records: records[2].update(publish_date='20261126'))
        result = normalize(value, AT, 'spdr')
        self.assertNotIn('2026-01-04', [b['date'] for b in result['bars']])
        self.assertIsNone(result['bars'][-1]['reference_score'])

    def test_exact_name_units_and_row_cap_are_enforced(self):
        value = raw('us30y', [5, 5.1])
        value['indicator_name'] = '国债实际收益率:30年期:美国:日'
        with self.assertRaises(ValueError): normalize(value, AT, 'us30y')
        value = edit_rows(raw('spdr', [100, 101]), lambda records: records[0].update(unit='金衡盎司'))
        with self.assertRaises(ValueError): normalize(value, AT, 'spdr')
        value = raw('gpr', list(range(100)))
        with self.assertRaises(ValueError): normalize(value, AT, 'gpr')

    def test_reference_excludes_current_day_and_retains_source_publication_date(self):
        result = normalize(raw('vix', [20, 30], ['2026-11-24', '2026-11-25']), AT, 'vix')
        self.assertEqual(result['reference']['date'], '2026-11-24')
        self.assertTrue(result['bars'][-1]['is_current_date'])
        self.assertEqual(result['bars'][-1]['published_date'], '2026-11-25')
        self.assertFalse(result['availability']['time_gate_eligible'])
        self.assertFalse(result['availability']['source_publication_dates_verified'])

    def test_publication_before_observation_is_not_repaired_or_used_as_a_release_clock(self):
        value = edit_rows(raw('gpr', [100, 110]), lambda records: records[1].update(publish_date='20260102'))
        result = normalize(value, AT, 'gpr')
        self.assertEqual(result['bars'][-1]['close'], 110)
        self.assertIsNone(result['bars'][-1]['published_date'])
        self.assertEqual(result['bars'][-1]['source_published_date_original'], '2026-01-02')
        self.assertIn('未推算', result['notes'][-1])

    def test_only_explicit_indicator_paths_are_public(self):
        for identifier in SPECS:
            self.assertTrue(oil_allowed_path('/api/indicators/' + identifier))
        self.assertFalse(oil_allowed_path('/api/indicators/gpr/private'))
        self.assertFalse(oil_allowed_path('/api/indicators/multifactor'))


class ACMDailySourceTests(unittest.TestCase):
    def source(self):
        content = b'fixture workbook bytes'
        return dict(source_url=acm_source.URL, sheet='ACM Daily', column='ACMTP10',
                    file_base64=base64.b64encode(content).decode(), file_sha256=hashlib.sha256(content).hexdigest())

    def test_daily_column_selected_instead_of_yield_or_monthly_series(self):
        sheet = Mock(nrows=3)
        sheet.row_values.return_value = ['DATE', 'ACMY10', 'ACMTP10', 'ACMRNY10']
        cells = {1:['20-Nov-2026', 5, -.03, 5.03], 2:['23-Nov-2026', 5.01, 0, 5.01]}
        sheet.cell_value.side_effect = lambda row, column: cells[row][column]
        book = Mock(); book.sheet_by_name.return_value = sheet
        with patch('xlrd.open_workbook', return_value=book):
            observations = acm_source.observations(self.source())
        book.sheet_by_name.assert_called_once_with('ACM Daily')
        self.assertEqual([row['value'] for row in observations], [-.03, 0])
        with patch('front_end.acm_source.observations', return_value=observations):
            result = normalize(self.source(), AT, 'acm_tp10')
        self.assertEqual(result['reference']['score'], -1)
        self.assertAlmostEqual(result['bars'][-1]['change_bp'], 3)

    def test_missing_daily_sheet_and_tampered_file_fail_closed(self):
        import xlrd
        book = Mock(); book.sheet_by_name.side_effect = xlrd.XLRDError('missing')
        with patch('xlrd.open_workbook', return_value=book), self.assertRaises(ValueError):
            acm_source.observations(self.source())
        value = self.source(); value['sheet'] = 'ACM Monthly'
        with self.assertRaises(ValueError): acm_source.observations(value)
        value = self.source(); value['file_sha256'] = 'bad'
        with self.assertRaises(ValueError): acm_source.observations(value)


if __name__ == '__main__': unittest.main()
