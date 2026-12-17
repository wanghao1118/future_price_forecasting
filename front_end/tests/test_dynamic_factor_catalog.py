"""A running MCP discovers newly stored factors and keeps retrieval metadata aligned."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock,patch

from front_end.macro_data import MacroData
from front_end.indicator_archive import timestamp
from front_end.tests.test_macro_factors_search import review
from mcp.macro_factors_search.factors import individual,registry
from mcp.macro_factors_search.service import MacroFactorsSearch


def spec(identifier='late_factor',field='volume',**extra):
    return dict(id=identifier,name='新增测试因子',english_name='Late Factor',family='SC',domain='petroleum',
                unit='contracts',frequency='daily',source_bindings=[dict(indicator_id='fixture_source',field=field)],
                coverage='partial',gap_detail=['Incomplete history'],available_value_count=1,
                missing_value_count=0,period_coverage=dict(first_period='2026-09-11',last_period='2026-09-11'),
                **extra)


class DynamicFactorCatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.index=dict(updated_at='2026-12-09T01:00:00Z',items=[])
        self.loader=patch.object(individual,'load_index',side_effect=lambda:deepcopy(self.index))
        self.loader.start()
        self.addCleanup(self.restore)
        row=dict(indicator_id='fixture_source',period_end='2026-09-11',date='2026-09-11',volume=7,open=80,
                 published_at='2026-11-24T12:00:00Z',
                 value=999999,dimensions={},unit='contracts',source='Fixture',
                 source_capture='/immutable/fixture.json',source_version_sha256='a'*64,
                 available_at='2026-12-08T01:00:00Z',first_observed_at='2026-12-08T01:00:00Z',
                 version_captured_at='2026-12-08T01:00:00Z',historical_first_release_verified=False,
                 kind='realized_observation',provisional=False)
        self.service=MacroFactorsSearch(MacroData(Path(self.temp.name)/'cache'),Path(self.temp.name)/'audit',
            Mock(side_effect=review),petroleum_bundle=dict(rows=[row]))
        self.args=dict(factor_name='late_factor',start_date='2026-09-11',end_date='2026-09-11',data_cutoff='2026-12-09T01:00:00Z')

    def restore(self):
        self.loader.stop()
        registry.catalog()

    def test_same_service_lists_and_queries_a_new_factor_without_restart(self):
        self.assertEqual(self.service.list()['total'],0)
        self.index['items']=[spec()]
        catalog=self.service.list()
        self.assertEqual(catalog['total'],1)
        self.assertEqual(catalog['factors'][0]['coverage'],'partial')
        self.assertEqual(catalog['factors'][0]['gap_detail'],['Incomplete history'])
        self.assertEqual(catalog['factors'][0]['observation_value_field'],'value')
        self.assertEqual(registry.resolve('Late Factor')['id'],'late_factor')
        result=self.service.call(self.args)
        self.assertEqual(result['status'],'ok')
        self.assertEqual(result['rows'][0]['observation']['value'],7)
        self.assertNotIn('999999',str(result['rows']))
        self.assertEqual(self.service.call(dict(self.args,data_cutoff='2026-10-01T00:00:00Z'))['rows'],[])

    def test_binding_changes_refresh_the_handler_and_removed_factors_stop_resolving(self):
        self.index['items']=[spec()]
        first=self.service.call(self.args)
        self.index['items']=[spec(field='open')]
        second=self.service.call(self.args)
        self.assertEqual(first['rows'][0]['observation']['value'],7)
        self.assertEqual(second['rows'][0]['observation']['value'],80)
        self.assertEqual(first['factor']['source_bindings'][0]['field'],'volume')
        self.index['items']=[]
        self.assertEqual(self.service.list()['total'],0)
        with self.assertRaises(ValueError):registry.resolve('late_factor')
        self.assertNotIn('late_factor',registry.HANDLERS)

    def test_missing_factor_metadata_is_not_promoted_to_available_or_leaked_as_values(self):
        item=spec();item.update(coverage='missing',available_value_count=0,missing_value_count=15,
                                capture='captures/private.json.gz',sha256='b'*64)
        self.index['items']=[item]
        row=self.service.list()['factors'][0]
        self.assertEqual((row['coverage'],row['available_value_count']),('missing',0))
        self.assertNotIn('capture',row);self.assertNotIn('sha256',row);self.assertNotIn('rows',row)
        self.index['items'].append(deepcopy(item))
        with self.assertRaisesRegex(ValueError,'duplicate_canonical_factor'):self.service.list()

    def test_live_completeness_does_not_enter_frozen_catalogs_or_responses(self):
        item=spec();item.update(available_value_count=987654,period_coverage=dict(last_period='2026-12-09'),
            source_release_date='2026-12-09',source_next_release_date='2026-12-16',latest_source_date='2026-12-08')
        self.index['items']=[item]
        self.service.max_cutoff=timestamp('2026-11-24T12:00:00Z')
        factor=self.service.list()['factors'][0]
        self.assertEqual(factor['coverage'],'not_evaluated_for_frozen_request')
        self.assertNotIn('available_value_count',factor)
        self.assertNotIn('period_coverage',factor)
        for field in ['source_release_date','source_next_release_date','latest_source_date']:
            self.assertNotIn(field,factor)
        result=self.service.call(dict(self.args,data_cutoff='2026-11-24T12:00:00Z'))
        self.assertNotIn('987654',str(result))
        self.assertEqual(len(result['rows']),1)
        self.assertEqual(result['rows'][0]['published_at'],'2026-11-24T20:00:00+08:00')
        self.service.max_cutoff=None
        result=self.service.call(dict(self.args,data_cutoff='2026-11-24T12:00:00Z'))
        self.assertNotIn('available_value_count',result['factor'])
        for field in ['source_release_date','source_next_release_date','latest_source_date']:
            self.assertNotIn(field,result['factor'])
        self.assertNotIn('987654',str(result))


if __name__=='__main__':unittest.main()
