"""Native period alignment, conversions, rolling rules and combined inputs."""

import csv
from datetime import date, datetime, timedelta, timezone
import hashlib
import io
import json
import tempfile
import unittest
from unittest.mock import patch

from front_end.imf_cofer import IDENTITY, URL, observations
from front_end.macro_data import MacroData
from front_end.public_proxy import oil_allowed_path
from front_end.slow_factors import SOURCES, SPECS, normalize, period_end, period_index


AT = datetime(2026, 11, 26, 6, tzinfo=timezone.utc)


def source(key, items, unit=None):
    config = SOURCES[key]
    records = []
    for stamp, value in items:
        published = (date.fromisoformat(stamp) + timedelta(days=10)).strftime('%Y%m%d')
        records.append(dict(indicator_name=config['name'], value=str(value), unit=unit or next(iter(config['units'])),
                            end_date=stamp.replace('-', '') + '000000', publish_date=published, info_source='fixture source'))
    result = dict(content=[dict(type='text', text=json.dumps(dict(status='success', result=records)))])
    return dict(indicator_name=config['name'], batches=[dict(arguments=dict(start_date='20180101', end_date='20261126'), response=result)])


def raw(key, items, unit=None):
    return dict(sources={key: source(key, items, unit)})


def update_rows(value, key, callback):
    part = value['sources'][key]['batches'][0]['response']['content'][0]
    body = json.loads(part['text']);callback(body['result']);part['text'] = json.dumps(body)
    return value


def composite_physical():
    first = 2018 * 4
    dates = [period_end(first + i, 'quarterly') for i in range(10)]
    result = {}
    for key, default in [('central_banks', 50), ('etf', 20), ('bars_coins', 30), ('mine', 100)]:
        values = [default] * 10
        if key == 'central_banks':values[-1] = 100
        if key == 'etf':values[-1] = -10
        if key == 'bars_coins':values[-1] = 60
        result[key] = source(key, list(zip(dates, values)))
    return dict(sources=result)


def composite_marshall():
    months = []
    quarters = []
    for year in (2018, 2019, 2020):
        for quarter in range(4 if year < 2020 else 2):
            level = 90 if year == 2018 else 100 if year == 2019 else 110
            quarters.append((period_end(year * 4 + quarter, 'quarterly'), level))
            monthly = [level] * 3 if year < 2020 else [110 + quarter * 10, 120 + quarter * 10, 130 + quarter * 10]
            for offset, value in enumerate(monthly):
                months.append((period_end(year * 12 + quarter * 3 + offset, 'monthly'), value))
    return dict(sources={'m2': source('m2', months), 'gdp': source('gdp', quarters)})


class NativeFactorTests(unittest.TestCase):
    def test_gold_physical_ounce_conversion_and_native_months(self):
        value = raw('cn_gold', [('2020-01-31', 72000000), ('2020-02-29', 72010000)])
        result = normalize(value, AT, 'cn_gold_reserves')
        self.assertEqual([b['close'] for b in result['bars']], [7200, 7201])
        self.assertEqual(result['reference']['score'], 1)
        self.assertEqual(result['bars'][-1]['period'], '2020-02')
        self.assertFalse(result['availability']['time_gate_eligible'])
        self.assertNotIn('open', result['bars'][-1])

    def test_epu_twelve_consecutive_months_and_sample_std(self):
        months = [period_end(2019 * 12 + i + 1, 'monthly') for i in range(12)]
        result = normalize(raw('epu', list(zip(months, [100] * 11 + [200]))), AT, 'us_epu')
        latest = result['bars'][-1]
        self.assertAlmostEqual(latest['mean12'], 1300 / 12)
        self.assertAlmostEqual(latest['std12'], 100 / 12 ** .5)
        self.assertEqual(result['reference']['score'], 1)
        value = raw('epu', list(zip(months[1:], [100] * 10 + [200])))
        self.assertIsNone(normalize(value, AT, 'us_epu')['reference']['score'])

    def test_housing_signed_yoy_is_not_a_base_100_index(self):
        for levels, score in [([-3, -2], 1), ([1, 2], -1), ([2, 1], 0), ([0], 0)]:
            months = [period_end(2020 * 12 + i, 'monthly') for i in range(len(levels))]
            result = normalize(raw('housing', list(zip(months, levels))), AT, 'cn_house_yoy')
            self.assertEqual(result['reference']['score'], score)
            self.assertEqual(result['bars'][-1]['close'], levels[-1])

    def test_quarter_reserve_share_directions(self):
        result = normalize(raw('gold_share', [('2026-06-30', 27.85), ('2026-09-30', 27.72)]), AT, 'gold_reserve_share')
        self.assertEqual(result['reference']['score'], -1)
        self.assertEqual(result['bars'][-1]['period'], '2026Q3')
        self.assertAlmostEqual(result['bars'][-1]['change'], -.13)

    def test_marshall_uses_three_month_mean_and_same_quarter_yoy(self):
        result = normalize(composite_marshall(), AT, 'marshall_k')
        self.assertEqual(len(result['bars']), 2)
        self.assertAlmostEqual(result['bars'][0]['close'], 10)
        self.assertAlmostEqual(result['bars'][1]['close'], 20)
        self.assertEqual(result['bars'][1]['inputs']['m2_quarter_average'], 130)
        self.assertEqual(result['reference']['score'], 1)
        self.assertEqual({v['id']:v['frequency'] for v in result['views']}, {'value':'quarterly','m2':'monthly','gdp':'quarterly'})

    def test_missing_month_does_not_produce_an_incomplete_quarter(self):
        value = composite_marshall()
        def remove(records):records[:] = [r for r in records if not r['end_date'].startswith('202005')]
        update_rows(value, 'm2', remove)
        result = normalize(value, AT, 'marshall_k')
        self.assertEqual([b['period'] for b in result['bars']], ['2020Q1'])

    def test_physical_ratio_signed_etf_and_previous_eight_quarters(self):
        result = normalize(composite_physical(), AT, 'gold_physical_ratio')
        last = result['bars'][-1]
        self.assertEqual(last['close'], 1.5)
        self.assertEqual(last['inputs']['etf'], -10)
        self.assertEqual(last['mean_previous8'], 1)
        self.assertEqual(result['reference']['score'], 1)
        self.assertEqual(len(result['views']), 5)

    def test_zero_mine_and_missing_global_component_stay_missing(self):
        value = composite_physical()
        update_rows(value, 'mine', lambda rows:rows[-1].update(value='0'))
        result = normalize(value, AT, 'gold_physical_ratio')
        self.assertNotIn('2020Q2', [b['period'] for b in result['bars']])
        value = composite_physical();value['sources']['etf'] = dict(error='unavailable')
        result = normalize(value, AT, 'gold_physical_ratio')
        self.assertEqual(result['bars'], [])
        self.assertEqual(result['availability']['missing_components'], ['etf'])
        self.assertTrue(any(v['bars'] for v in result['views']))

    def test_future_period_publication_conflicts_and_country_substitution(self):
        value = raw('cn_gold', [('2026-10-31', 10000), ('2026-11-30', 20000)])
        result = normalize(value, AT, 'cn_gold_reserves')
        self.assertEqual(len(result['bars']), 1)
        value = raw('housing', [('2020-01-31', -3), ('2020-02-29', -2)])
        update_rows(value, 'housing', lambda rows:rows.append(dict(rows[0],value='-4')))
        result = normalize(value, AT, 'cn_house_yoy')
        self.assertIsNone(result['bars'][-1]['prev_close'])
        value = raw('gold_share', [('2026-09-30', 27.72)])
        update_rows(value, 'gold_share', lambda rows:rows[0].update(indicator_name='黄金储备占外汇储备比重:中国:季(%)'))
        with self.assertRaises(ValueError):normalize(value, AT, 'gold_reserve_share')

    def test_partial_native_cache_is_reused_and_failed_refresh_is_stale(self):
        value = composite_physical();value['sources']['etf'] = dict(error='unavailable')
        with tempfile.TemporaryDirectory() as directory:
            provider = MacroData(directory)
            with patch('front_end.macro_data.now',return_value=AT),patch.object(provider,'_fetch',return_value=value) as fetch:
                provider.get('gold_physical_ratio')
                self.assertTrue(provider.get('gold_physical_ratio')['cache']['hit'])
                self.assertEqual(fetch.call_count, 1)
            with patch.object(provider,'_fetch',side_effect=RuntimeError('unavailable')):
                self.assertTrue(provider.get('gold_physical_ratio',refresh=True)['cache']['stale'])
        for identifier in SPECS:self.assertTrue(oil_allowed_path('/api/indicators/' + identifier))
        self.assertFalse(oil_allowed_path('/api/indicators/marshall_k/private'))


class COFERSourceTests(unittest.TestCase):
    def raw(self, **updates):
        fields = list(IDENTITY) + ['TIME_PERIOD','OBS_VALUE']
        row = dict(IDENTITY, TIME_PERIOD='2026-Q2', OBS_VALUE='56.704761505127');row.update(updates)
        output = io.StringIO();writer = csv.DictWriter(output, fieldnames=fields);writer.writeheader();writer.writerow(row)
        text = output.getvalue()
        return dict(source_url=URL, identity=dict(IDENTITY), csv_text=text, csv_sha256=hashlib.sha256(text.encode()).hexdigest())

    def test_exact_imf_world_usd_quarter_share_and_scale(self):
        result = observations(self.raw())
        self.assertEqual(result[0]['end_date'], '2026-06-30')
        self.assertEqual(result[0]['unit'], '%')
        self.assertIsNone(result[0]['publish_date'])
        for update in [dict(COUNTRY='US'),dict(FXR_CURRENCY='CI_EUR'),dict(SCALE='6'),dict(TYPE_OF_TRANSFORMATION='NV_USD')]:
            with self.assertRaises(ValueError):observations(self.raw(**update))

    def test_imf_integrity_and_invalid_quarter(self):
        value = self.raw();value['csv_text'] += 'bad'
        with self.assertRaises(ValueError):observations(value)
        with self.assertRaises(ValueError):observations(self.raw(TIME_PERIOD='2026-Q5'))


if __name__ == '__main__':unittest.main()
