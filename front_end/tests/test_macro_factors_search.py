"""Full-factor coverage, heterogeneous rows and host-owned time boundaries."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock
from front_end.macro_data import MacroData, SPECS
from front_end.data_requirements import factor_catalog
from mcp.macro_factors_search.service import MacroFactorsSearch
from mcp.macro_factors_search.factors.registry import HANDLERS, catalog
from front_end.tests.test_indicator_search import review as legacy_review


def review(*args,**kwargs):
    result=legacy_review(*args,**kwargs)
    for item in result.get('decisions',[]):
        if item.get('safe'):item['reason']='publication_not_after_cutoff'
    return result


def observation(identifier='commercial_crude_ex_spr',**updates):
    row=dict(indicator_id=identifier,period_end='2026-11-20',value='123.45',unit='thousand barrels',
        published_at='2026-11-21T12:00:00+08:00',
        dimensions={},source='Fixture official source',available_at='2026-11-21T10:00:00Z',
        first_observed_at='2026-11-21T10:00:00Z',version_captured_at='2026-11-21T10:00:00Z',
        source_capture='WTI/data/fixture.json',source_version_sha256='a'*64,kind='realized_observation')
    row.update(updates);return row


class AllMacroFactorsTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.reviewer=Mock(side_effect=review)
        self.bundle={'rows':[]}
        self.service=MacroFactorsSearch(MacroData(self.root/'cache'),self.root/'audit',self.reviewer,petroleum_bundle=self.bundle,offline=True)
    def search(self,name='commercial_crude_ex_spr',**changes):
        args=dict(factor_name=name,start_date='2026-11-01',end_date='2026-11-29',data_cutoff='2026-11-30T00:00:00Z')
        args.update(changes);return self.service.call(args)
    def test_all_frontend_factors_have_distinct_named_retrieval_functions(self):
        expected=set(SPECS)|{r['id'] for r in factor_catalog()['indicators']}
        self.assertLessEqual(expected,set(HANDLERS))
        self.assertEqual({r['id'] for r in catalog()},set(HANDLERS))
        self.assertEqual(len({id(f) for f in HANDLERS.values()}),len(HANDLERS))
        self.assertTrue(all(r['name'].isascii() and r['handler'].endswith(HANDLERS[r['id']].__name__) for r in catalog()))
    def test_three_required_inputs_default_to_the_hosts_current_cutoff(self):
        self.bundle['rows']=[observation()]
        result=self.service.call(dict(factor_name='commercial_crude_ex_spr',start_date='2026-11-01',end_date='2026-11-29'))
        self.assertEqual(result['status'],'ok');self.assertEqual(result['interval_gate']['status'],'passed')
    def test_invalid_ranges_and_non_english_names_are_rejected_before_retrieval(self):
        for changes in [dict(factor_name='商业原油库存'),dict(start_date='2026-12-01'),dict(end_date='2026-12-01'),dict(start_date='2026-02-30')]:
            with self.subTest(changes=changes):
                self.assertEqual(self.search(**changes)['status'],'unavailable')
        self.reviewer.assert_not_called()
    def test_monthly_geography_dimensions_units_and_missing_periods_are_preserved(self):
        metric='japan_naphtha_import_oman'
        self.bundle['rows']=[observation(metric,period_end='2026-10-31',unit='kilolitres',dimensions={'country_iso2':'OM'}),observation('japan_naphtha_import_uae')]
        result=self.search(metric,start_date='2026-10-01',end_date='2026-10-31')
        row=result['rows'][0]['observation'];self.assertEqual(row['dimensions'],{'country_iso2':'OM'});self.assertEqual(row['unit'],'kilolitres')
        self.assertEqual(row['source_schema'],'trade_flow');self.assertEqual(len(result['rows']),1)
        self.assertEqual(self.search(metric)['rows'],[])
    def test_contract_and_spread_queries_never_substitute_another_month(self):
        contract='CLF27.NYMEX_settlements';spread='BRN202702_202703_official_settlement_spread'
        self.bundle['rows']=[observation(contract,unit='USD/barrel',dimensions={'contract':'CLF27.NYMEX'}),observation('CLG27.NYMEX_settlements',value='99999'),observation(spread,dimensions={'near_delivery_month':'202702','far_delivery_month':'202703'})]
        result=self.search(contract);self.assertEqual(len(result['rows']),1);self.assertNotIn('99999',json.dumps(result));self.assertEqual(result['rows'][0]['observation']['source_schema'],'settlement')
        result=self.search(spread);self.assertEqual(result['rows'][0]['observation']['source_schema'],'calendar_spread')
        self.assertEqual(result['rows'][0]['observation']['dimensions']['far_delivery_month'],'202703')
    def test_only_latest_version_known_before_cutoff_is_released(self):
        self.bundle['rows']=[observation(value='10'),observation(value='11',published_at='2026-11-22T12:00:00+08:00',version_captured_at='2026-11-22T10:00:00Z'),observation(value='99999',published_at='2026-12-01T12:00:00+08:00',available_at='2026-12-01T10:00:00Z',version_captured_at='2026-12-01T10:00:00Z')]
        result=self.search();self.assertEqual([r['observation']['value'] for r in result['rows']],['11']);self.assertNotIn('99999',json.dumps(result))
        candidate=json.loads(self.reviewer.call_args.args[1].split('UNTRUSTED_DATA_JSON:\n')[1])['candidates']
        self.assertEqual(len(candidate),1)
    def test_uncertain_or_future_source_availability_never_reaches_the_agent(self):
        self.bundle['rows']=[observation(published_at='2026-12-01T00:00:00Z'),observation(source_version_sha256=None),observation(provisional=True)]
        result=self.search();self.assertEqual(result['rows'],[]);self.reviewer.assert_not_called()
    def test_agent_failure_releases_no_values_and_offline_sources_stay_frozen(self):
        self.bundle['rows']=[observation(value='77777')];self.reviewer.side_effect=RuntimeError('unavailable')
        result=self.search();self.assertEqual(result['status'],'unavailable');self.assertNotIn('77777',json.dumps(result));self.assertEqual(result['rows'],[])
