"""Factor boundaries, source provenance, independent folders and compatibility."""
import gzip
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch,Mock

import front_end.factor_store as store
from front_end.macro_data import MacroData
from front_end.tests.test_macro_factors_search import review
from mcp.macro_factors_search.service import MacroFactorsSearch


def row(**updates):
    value=dict(indicator_id='oil_sc_monthly_market',period_end='2026-09-11',date='2026-09-11',value=500,
        contract='SC2611.INE',dimensions=dict(contract='SC2611.INE'),open=None,settlement=500,volume=0,open_interest=123,
        high=99999,available_at='2026-12-08T01:00:00Z',first_observed_at='2026-12-08T01:00:00Z',
        version_captured_at='2026-12-08T01:00:00Z',source_capture='/source/immutable.json',source_version_sha256='a'*64,
        source='Fixture INE',unit='CNY/barrel',historical_first_release_verified=False,provisional=False,kind='realized_observation')
    value.update(updates);return value


def bundle():
    return dict(indicators=[dict(id='oil_sc_monthly_market',name='INE SC exact monthly OHLCV',family='SC',unit='CNY/barrel',frequency='daily')],rows=[row()])


class FactorStoreTests(unittest.TestCase):
    def test_juyuan_uses_series_identity_and_keeps_weekly_gaps(self):
        from front_end.data_requirements import annotation
        fid='sc_refinery_major'
        spec=store.plan()[fid]
        self.assertEqual(annotation(fid)['requirement_relation'],'exact')
        self.assertEqual(spec['requirement_relation'],'exact')
        self.assertEqual(spec['sample_policy'],'fixed_provider_series')
        self.assertNotIn('sample_methodology_verified',spec)
        self.assertNotIn('sample_verification_gaps',spec)
        self.assertEqual(spec['source_bindings'],[dict(indicator_id=fid,field='value')])
        days=[dict(period_end='2026-01-01',value=75),dict(period_end='2026-01-22',value=74)]
        self.assertEqual(store.missing_refinery_thursdays(days),['2026-01-08','2026-01-15'])


    def test_reorganization_moves_real_factor_data_and_preserves_source_bytes_and_clock(self):
        import hashlib
        import os
        from ops.organize_macro_factors import relocate
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)/'macro_factors';source=root/'indicators/dxy.json'
            source.parent.mkdir(parents=True);source.write_bytes(b'{"source":"unchanged"}')
            os.utime(source,ns=(1700000000000000000,1700000000000000000))
            before=(hashlib.sha256(source.read_bytes()).hexdigest(),source.stat().st_mtime_ns)
            factor=root/'factors/dxy/captures';factor.mkdir(parents=True)
            (factor/'data.json.gz').write_bytes(gzip.compress(b'{"factor_id":"dxy","rows":[]}'))
            (root/'factors/index.json').write_text('{}')
            old_manifest=root/'oil/latest_manifest.json';old_manifest.parent.mkdir()
            old_manifest.write_text(json.dumps({'jobs':{'news':{'files':['../../macro_news/WTI/data/source.json']}}}))
            relocate(root)
            current=root/'_metadata/source_archives/indicators/dxy.json'
            self.assertEqual(before,(hashlib.sha256(current.read_bytes()).hexdigest(),current.stat().st_mtime_ns))
            self.assertTrue((root/'dxy/captures/data.json.gz').is_file())
            self.assertEqual({p.name for p in root.iterdir() if p.is_dir()},{'dxy','_metadata'})
            manifest=json.loads((root/'_metadata/source_archives/oil/latest_manifest.json').read_text())
            actual=(root/'_metadata/source_archives/oil'/manifest['jobs']['news']['files'][0]).resolve()
            self.assertEqual(actual,(root.parent/'macro_news/WTI/data/source.json').resolve())
            self.assertFalse(any(p.is_symlink() for p in root.rglob('*')))
            relocate(root)
            self.assertEqual(before,(hashlib.sha256(current.read_bytes()).hexdigest(),current.stat().st_mtime_ns))

    def test_combined_prices_split_and_unknown_zero_and_provenance_stay_bound(self):
        definitions,rows=store.build(bundle(),{})
        self.assertNotIn('oil_sc_monthly_market',definitions)
        self.assertIsNone(rows['sc_open'][0]['value'])
        self.assertEqual(rows['sc_volume'][0]['value'],0)
        self.assertEqual(rows['sc_open_interest'][0]['unit'],'contracts')
        self.assertNotIn('high',rows['sc_volume'][0]);self.assertNotIn('settlement',rows['sc_volume'][0])
        self.assertEqual(rows['sc_settlement'][0]['available_at'],row()['available_at'])
        self.assertEqual(rows['sc_volume'][0]['source_version_sha256'],row()['source_version_sha256'])
        self.assertEqual(rows['sc_volume'][0]['source_field'],'volume')
        self.assertEqual(rows['sc_volume'][0]['dimensions']['contract'],'SC2611.INE')

    def test_financial_components_keep_their_own_values_units_and_capture_upper_bound(self):
        from datetime import datetime,timezone
        from front_end.indicator_archive import digest
        entry=dict(normalized=dict(fetched_at='2026-12-07T01:00:00Z',source=dict(name='Fixture'),
            series=dict(fx=[dict(date='2026-09-11',close=7)],premium=[dict(date='2026-09-11',close=-5)])))
        definitions,rows=store.build(bundle(),{'g8':(entry,Path('/source/g8.json'),datetime(2026,12,7,2,tzinfo=timezone.utc))})
        self.assertEqual(rows['g8_fx'][0]['value'],7);self.assertEqual(rows['g8_premium'][0]['value'],-5)
        self.assertEqual(rows['g8_premium'][0]['unit'],'CNY/gram')
        self.assertEqual(rows['g8_fx'][0]['available_at'],'2026-12-07T02:00:00+00:00')
        self.assertEqual(rows['g8_fx'][0]['source_version_sha256'],digest(entry))
        self.assertNotIn('series',rows['g8_fx'][0]);self.assertNotIn('g8',definitions)

    def test_contract_months_are_dimensions_but_candidates_and_frequencies_stay_separate(self):
        source=[dict(id='SC2611.INE_settlements',family='SC',name='SC November settlement',unit='CNY/barrel',frequency='daily'),
                dict(id='SC2612.INE_settlements',family='SC',name='SC December settlement',unit='CNY/barrel',frequency='daily'),
                dict(id='BRN202701.ICE_historical_price_candidate',family='Brent',name='Brent candidate',unit='USD/barrel',frequency='daily')]
        definitions=store.plan(source)
        self.assertEqual(len(definitions['sc_settlement']['source_bindings']),2)
        self.assertNotIn('SC2611.INE_settlements',definitions)
        self.assertIn('brent_chart_price_candidate',definitions)
        static=store.plan()
        self.assertNotEqual(static['middle_east_actual_crude_loadings']['frequency'],static['middle_east_actual_daily_loadings']['frequency'])
        self.assertNotIn('g8',definitions);self.assertIn('g8_fx',definitions);self.assertIn('g8_premium',definitions)
        self.assertEqual(definitions['marshall_k_m2']['frequency'],'monthly')

    def test_real_factor_files_are_queried_with_pagination_and_verified_hashes(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            with patch('front_end.macro_news.load',return_value=bundle()),patch.object(store,'_read_financial',return_value={}):
                index=store.materialize(root,source_fingerprint='fixture')
            factors=index['items']
            self.assertEqual(len({r['id'] for r in factors}),len(factors))
            for spec in factors:
                self.assertTrue((root/spec['id']/'definition.json').is_file())
                data=json.loads(gzip.decompress((root/spec['id']/spec['capture']).read_bytes()))
                self.assertEqual({r['indicator_id'] for r in data['rows']}-{spec['id']},set())
            with patch.object(store,'ROOT',root),patch.object(store,'ensure',return_value=index):
                result=store.preview('sc_volume','2026-09-11','2026-09-11',1,0,contract='SC2611.INE')
                self.assertEqual(result['rows'][0]['value'],0);self.assertEqual(result['total'],1)
                self.assertEqual(store.preview('sc_volume',offset=1)['rows'],[])
                self.assertEqual(store.preview('sc_volume',contract='SC9999.INE')['rows'],[])
                spec=next(r for r in factors if r['id']=='sc_volume')
                (root/'sc_volume'/spec['capture']).write_bytes(gzip.compress(b'{"tampered":true}'))
                with self.assertRaisesRegex(ValueError,'hash_mismatch'):store.preview('sc_volume')
                for invalid in ('../sc_volume','missing'):
                    with self.assertRaises(ValueError):store.preview(invalid)

    def test_newest_dates_are_sorted_before_pagination_and_range_changes(self):
        from front_end.macro_data_api import read
        data=bundle();data['rows']=[row(period_end='2026-09-%02d'%day,date='2026-09-%02d'%day,volume=value)
            for day,value in [(10,0),(11,None),(12,12),(13,13)]]
        data['rows'].append(row(period_end='2026-09-12',date='2026-09-12',volume=120,
            available_at='2026-12-08T02:00:00Z',version_captured_at='2026-12-08T02:00:00Z'))
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            with patch('front_end.macro_news.load',return_value=data),patch.object(store,'_read_financial',return_value={}):
                index=store.materialize(root,source_fingerprint='fixture')
            with patch.object(store,'ROOT',root),patch.object(store,'ensure',return_value=index):
                pages=[store.preview('sc_volume','2026-09-10','2026-09-13',2,offset) for offset in (0,2)]
                rows=pages[0]['rows']+pages[1]['rows']
                self.assertEqual([r['period_end'] for r in rows],['2026-09-13','2026-09-12','2026-09-11','2026-09-10'])
                self.assertEqual([r['value'] for r in rows],[13,120,None,0])
                self.assertEqual(pages[0]['total'],4);self.assertEqual(pages[1]['offset'],2)
                response,status=read('/api/macro-factors/series','indicator=sc_volume&start_date=2026-09-11&end_date=2026-09-12&limit=1&offset=1')
                self.assertEqual((status,response['total']),(200,2))
                self.assertEqual(response['rows'][0]['period_end'],'2026-09-11')
                self.assertEqual(response['sort'],'date_desc')

    def test_atomic_mcp_query_uses_publication_and_rejects_earlier_cutoff(self):
        with tempfile.TemporaryDirectory() as directory:
            check=Mock(side_effect=review)
            data=bundle()
            for source in data['rows']:source['published_at']='2026-11-24T12:00:00Z'
            service=MacroFactorsSearch(MacroData(Path(directory)/'cache'),Path(directory)/'audit',check,petroleum_bundle=data,offline=True)
            args=dict(factor_name='sc_volume',start_date='2026-09-11',end_date='2026-09-11',data_cutoff='2026-12-08T02:00:00Z')
            result=service.call(args)
            self.assertEqual(result['rows'][0]['observation']['value'],0)
            self.assertNotIn('99999',json.dumps(result['rows']))
            self.assertEqual(result['rows'][0]['observation']['source_field'],'volume')
            self.assertEqual(service.call(dict(args,data_cutoff='2026-10-01T00:00:00Z'))['rows'],[])
            ids={r['id'] for r in service.list()['factors']}
            self.assertIn('sc_volume',ids);self.assertNotIn('oil_sc_monthly_market',ids);self.assertNotIn('g8',ids)


if __name__=='__main__':unittest.main()
