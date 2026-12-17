"""Publication/source binding, conservative aliases, sentinel and cutoff contracts."""
from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock

from front_end.factor_publications import PublicationTimes, POLICY, SENTINEL, identity, _CACHE
from front_end.indicator_archive import canonical, digest
from mcp.macro_factors_search.agents.time_gate import petroleum_temporal_reason
from mcp.macro_factors_search.service import temporal_reason
from mcp.macro_factors_search.publication import financial_publication, petroleum_publication


def observation(value=0):
    return dict(date='2026-01-02',period_end='2026-01-02',value=value,dimensions={'contract':'SC2602.INE'},
        source='INE test',source_indicator='sc_test',source_field='volume',source_version_sha256='a'*64,
        source_capture='/source/capture.json',available_at='2026-01-03T00:00:00Z',
        first_observed_at='2026-01-03T00:00:00Z',version_captured_at='2026-01-03T00:00:00Z',provisional=False)


def registry(root,fid,row,published_at='2026-01-02T23:59:59+08:00'):
    directory=Path(root)/'_metadata/publication_times';directory.mkdir(parents=True,exist_ok=True)
    metadata=dict(published_at=published_at,published_at_is_imputed=True,published_at_is_sentinel=row['value'] is None,
        published_at_estimated=True,publication_policy_version=7,publication_time_kind='test_label')
    entry=dict(semantic_key=identity(fid,row,False),metadata=metadata,source_record_ids=['fixture'])
    raw=canonical(dict(factor_id=fid,entries={identity(fid,row):entry})).encode()
    (directory/'fixture.gz').write_bytes(gzip.compress(raw))
    manifest=dict(version=1,policy=POLICY,evidence_directory='versions/test/evidence',factors={fid:dict(file='fixture.gz',sha256=hashlib.sha256(raw).hexdigest())})
    (directory/'index.json').write_text(json.dumps(manifest))
    return directory


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);_CACHE.clear()

    def tearDown(self):
        self.temp.cleanup();_CACHE.clear()

    def test_exact_zero_keeps_source_evidence_and_enriches_clock(self):
        row=observation();registry(self.root,'sc_volume',row);before=deepcopy(row)
        enriched=PublicationTimes(self.root).enrich('sc_volume',row)
        self.assertEqual(row,before);self.assertEqual(enriched['value'],0)
        self.assertEqual(enriched['version_captured_at'],row['version_captured_at'])
        self.assertEqual(enriched['publication_metadata_ref']['binding'],'exact_source_version')
        self.assertTrue(enriched['published_at'].endswith('+08:00'))

    def test_alias_requires_identical_value_dimensions_and_source(self):
        row=observation();registry(self.root,'sc_volume',row);store=PublicationTimes(self.root)
        updated=dict(row,source_version_sha256='b'*64)
        self.assertEqual(store.metadata('sc_volume',updated)['publication_metadata_ref']['binding'],'same_value_source_identity')
        for different in [dict(updated,value=1),dict(updated,source='Other'),dict(updated,dimensions={'contract':'SC2603.INE'})]:
            self.assertIsNone(store.metadata('sc_volume',different))

    def test_empty_sentinel_is_filtered_and_equal_cutoff_is_not_available(self):
        row=observation();registry(self.root,'sc_volume',row);store=PublicationTimes(self.root)
        empty=store.enrich('sc_volume',dict(row,value=None))
        self.assertEqual(empty['published_at'],SENTINEL)
        self.assertEqual(petroleum_temporal_reason(empty,{'cutoff_utc':'2026-02-01T00:00:00Z'}),'publication_after_cutoff')
        enriched=store.enrich('sc_volume',row)
        self.assertIsNone(petroleum_temporal_reason(enriched,{'cutoff_utc':enriched['published_at']}))
        self.assertIsNone(petroleum_temporal_reason(enriched,{'cutoff_utc':'2026-01-02T23:59:59Z'}))

    def test_bad_metadata_hash_rejects_before_exposing_label(self):
        directory=registry(self.root,'sc_volume',observation());(directory/'fixture.gz').write_bytes(gzip.compress(b'{}'))
        with self.assertRaisesRegex(ValueError,'hash_mismatch'):PublicationTimes(self.root).metadata('sc_volume',observation())

    def test_financial_snapshot_binding_and_boolean_flags_are_not_timestamps(self):
        payload={'source':{'name':'provider'}};snapshot={'entry':{'normalized':payload},'captured_at':'2026-01-03T00:00:00Z'}
        raw=dict(date='2026-01-02',period_end='2026-01-02',value=0,dimensions={},source='provider',
            source_indicator='dxy',source_field='value',source_version_sha256=digest(snapshot['entry']))
        registry(self.root,'dxy',raw)
        row=financial_publication(PublicationTimes(self.root),{'id':'dxy'},dict(date='2026-01-02',close=0,is_current_date=False),
            snapshot,payload,'dxy','value')
        self.assertEqual(row['close'],0);self.assertTrue(row['published_at_is_imputed'])
        self.assertIsNone(temporal_reason(row,snapshot,{'cutoff_utc':'2026-01-04T00:00:00Z'}))

    def test_legacy_eia_handler_uses_formal_publication_and_keeps_original_fields(self):
        from front_end.factor_store import plan, project_oil
        from front_end.tests.test_macro_factors_search import review
        from mcp.macro_factors_search.service import MacroFactorsSearch
        fid='commercial_crude_ex_spr';spec=plan()[fid]
        row=observation();row.update(indicator_id=fid,dimensions={},unit='thousand barrels',
            comparison_value_in_current_report='unchanged')
        row.pop('source_indicator');row.pop('source_field')
        normalized=project_oil(row,spec,spec['source_bindings'][0])
        registry(self.root,fid,normalized)
        service=MacroFactorsSearch(directory=self.root/'audit',reviewer=review,offline=True,petroleum_bundle={'rows':[row]})
        with patch('mcp.macro_factors_search.service.PublicationTimes',return_value=PublicationTimes(self.root)):
            result=service.call(dict(factor_name=fid,start_date='2026-01-02',end_date='2026-01-02',data_cutoff='2026-01-04T00:00:00Z'))
        self.assertEqual(result['status'],'ok')
        candidate=result['rows'][0]
        self.assertEqual(candidate['published_at'],'2026-01-02T23:59:59+08:00')
        self.assertEqual(candidate['observation']['comparison_value_in_current_report'],'unchanged')

    def test_named_brent_contract_uses_registered_clock_and_enforces_cutoff(self):
        from front_end.factor_store import plan, project_oil
        from front_end.tests.test_macro_factors_search import review
        from mcp.macro_factors_search.service import MacroFactorsSearch
        from mcp.macro_factors_search.factors.registry import resolve
        fid='BRN202612.ICE_official_settlements'
        row=dict(indicator_id=fid,period_end='2026-10-15',value='105.92',unit='USD/barrel',
            dimensions={'contract':'BRN202612.ICE'},source='ICE_Final_SPAN_history',source_version_sha256='a'*64,
            available_at='2026-12-06T07:34:53Z',kind='realized_observation')
        definition=plan()['brent_settlement']
        normalized=project_oil(row,definition,dict(indicator_id=fid,field='value'))
        clock='2026-10-16T06:17:28+08:00'
        registry(self.root,'brent_settlement',normalized,clock)
        before=deepcopy(row)
        with patch('mcp.macro_factors_search.service.PublicationTimes',return_value=PublicationTimes(self.root)):
            service=MacroFactorsSearch(directory=self.root/'named',reviewer=review,offline=True,petroleum_bundle={'rows':[row]})
            args=dict(factor_name=fid,start_date='2026-10-15',end_date='2026-10-15')
            self.assertEqual(service.call(dict(args,data_cutoff='2026-10-16T06:17:27+08:00'))['rows'],[])
            result=service.call(dict(args,data_cutoff=clock))
        self.assertEqual(row,before)
        self.assertEqual(result['returned_count'],1)
        self.assertEqual(result['rows'][0]['published_at'],clock)
        self.assertEqual(result['rows'][0]['observation']['value'],'105.92')
        self.assertEqual(result['rows'][0]['observation']['dimensions']['contract'],'BRN202612.ICE')
        self.assertNotIn('available_at',result['rows'][0]['observation'])
        store=PublicationTimes(self.root)
        spec=resolve(fid)
        for change in [dict(value='106.00'),dict(dimensions={'contract':'BRN202701.ICE'}),dict(source='other')]:
            self.assertNotIn('published_at',petroleum_publication(store,spec,dict(row,**change)))

    def test_monthly_market_waits_for_all_populated_field_clocks(self):
        from front_end.factor_store import plan, project_oil
        from mcp.macro_factors_search.factors.registry import resolve
        fid='oil_brent_monthly_market'
        row=dict(indicator_id=fid,period_end='2026-10-15',contract='BRN202612.ICE',delivery_month='2026-12',
            dimensions={'contract':'BRN202612.ICE'},source='ICE_Final_SPAN_history',source_version_sha256='a'*64,
            settlement='105.92',volume=0,open=None,last_trading_date=None,unit='USD/barrel')
        definitions=plan()
        settlement=project_oil(row,definitions['brent_settlement'],dict(indicator_id=fid,field='settlement'))
        registry(self.root,'brent_settlement',settlement,'2026-10-16T06:17:28+08:00')
        spec=resolve(fid)
        self.assertNotIn('published_at',petroleum_publication(PublicationTimes(self.root),spec,row))
        # A single registry fixture for both factors, with independent evidence files.
        volume=project_oil(row,definitions['brent_volume'],dict(indicator_id=fid,field='volume'))
        directory=self.root/'_metadata/publication_times'
        manifest=json.loads((directory/'index.json').read_text())
        (directory/'fixture.gz').rename(directory/'settlement.gz')
        manifest['factors']['brent_settlement']['file']='settlement.gz'
        registry(self.root,'brent_volume',volume,'2026-10-16T06:59:59+08:00')
        second=json.loads((directory/'index.json').read_text())
        manifest['factors'].update(second['factors'])
        (directory/'index.json').write_text(json.dumps(manifest))
        _CACHE.clear()
        result=petroleum_publication(PublicationTimes(self.root),spec,row)
        self.assertEqual(result['published_at'],'2026-10-16T06:59:59+08:00')
        self.assertEqual(result['settlement'],'105.92')
        self.assertEqual(result['volume'],0)
        self.assertIsNone(result['open'])
        self.assertEqual(set(result['publication_metadata_ref']['field_bindings']),{'settlement','volume'})
        self.assertEqual(petroleum_temporal_reason(result,{'cutoff_utc':'2026-10-16T06:30:00+08:00'}),'publication_after_cutoff')

    def test_legacy_explicit_clock_is_preserved_for_existing_receipts(self):
        row=dict(indicator_id='BRN202612.ICE_official_settlements',value='105.92',
            period_end='2026-10-15',published_at='2026-10-15T23:00:00Z')
        store=Mock()
        self.assertEqual(petroleum_publication(store,{'canonical_factor':False},row),row)
        store.metadata.assert_not_called()


if __name__=='__main__':unittest.main()
