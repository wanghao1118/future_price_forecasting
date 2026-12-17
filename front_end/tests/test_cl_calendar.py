"""NYMEX CL contract windows and publication boundaries are independent."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

from front_end.tests.test_macro_factors_search import observation, review
from mcp.macro_factors_search import cl_calendar as cl
from mcp.macro_factors_search.service import MacroFactorsSearch, TOOL


class CLCalendarTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.bundle = {'rows': []}
        self.check = Mock(side_effect=review)
        self.service = MacroFactorsSearch(directory=temp.name, offline=True, reviewer=self.check,
                                          petroleum_bundle=self.bundle)

    def search(self, **changes):
        return self.service.call(dict(dict(factor_name='wti_settlement', contract='CLZ26',
            start_date='2026-11-18', end_date='2026-11-25', data_cutoff='2026-12-01T02:00:00Z'), **changes))

    def test_calendar_and_tool(self):
        expected = {'CL'+cl.MONTHS[i%12]+str(26+i//12) for i in range(1,146)}
        self.assertEqual(set(cl.CALENDAR),expected)
        self.assertEqual(len(self.service.list()['cl_calendar']),145)
        self.assertEqual(cl.CALENDAR['CLG37']['first_trade'],'2025-11-21')
        self.assertEqual(cl.CALENDAR['CLH37']['first_trade'],'2026-11-23')
        self.assertEqual(cl.CALENDAR['CLX26']['last_trade'],'2026-10-20')
        self.assertEqual(cl.CALENDAR['CLZ26']['last_trade'],'2026-11-20')
        manifest = json.loads((cl.CALENDAR_FILE.parents[1]/'manifest.json').read_text())
        self.assertEqual(manifest['input_schema'],TOOL['inputSchema'])
        self.assertEqual(manifest['public_contract']['prompt'],TOOL['description'])

    def test_outside_vs_inside_without_data(self):
        for options,reason in [
            ({'contract':'CLH37','end_date':'2026-11-20'}, 'before_first_trade'),
            ({'contract':'CLX26'}, 'after_last_trade'),
            ({'contract':'CLF27','start_date':'2026-11-26','end_date':'2026-11-26'}, 'no_cl_trade_date'),
            ({'contract':'CLF27','start_date':'2026-11-21','end_date':'2026-11-22'}, 'no_cl_trade_date'),
            ({'contract':'CLZ26','end_date':'2026-11-20'}, 'no_verified_observations_in_requested_interval')]:
            result=self.search(**options)
            self.assertEqual((result['status'],result['reason']),('no_results',reason))
        self.check.assert_not_called()

    def test_exact_contract_and_partial_overlap_before_limit(self):
        rows=[observation('oil_wti_monthly_market',period_end=day,contract=name,dimensions={'contract':name},
                          settlement=82,unit='USD/barrel',published_at='2026-11-30T10:00:00Z')
              for day in ['2026-11-18','2026-11-20','2026-11-23']
              for name in ['CL.NYM','CLF27.NYMEX','CLZ26.NYMEX','CLH37.NYMEX']]
        self.bundle['rows']=rows
        for offset,day in [(0,'2026-11-18'),(1,'2026-11-20')]:
            r=self.search(contract='clz26.nymex',limit=1,offset=offset)
            self.assertEqual(r['interval_gate']['cl_contract']['effective_end'],'2026-11-20')
            self.assertEqual(r['pagination']['eligible_count'],2,r.get('reason'))
            self.assertEqual(r['rows'][0]['observation']['period_end'],day)
            self.assertEqual(r['rows'][0]['observation']['dimensions']['contract'],'CLZ26.NYMEX')
        result=self.search(contract='CLH37')
        self.assertEqual(result['interval_gate']['cl_contract']['effective_start'],'2026-11-23')
        self.assertEqual(result['returned_count'],1)
        result=self.service.call(dict(factor_name='wti_settlement',start_date='2026-11-18',end_date='2026-11-25',
                                      data_cutoff='2026-12-01T02:00:00Z'))
        self.assertEqual(result['returned_count'],9)
        self.assertEqual(self.search(data_cutoff='2026-11-30T09:59:59Z')['rows'],[])
        self.assertEqual(self.search(data_cutoff='2026-11-30T10:00:00Z')['returned_count'],2)

    def test_host_and_factor_binding(self):
        for opts,code in [
            ({'factor_name':'dxy'},'contract_not_supported_for_factor'),
            ({'factor_name':'CLF27.NYMEX_settlements'},'cl_contract_mismatch'),
            ({'contract':'CL.NYM'},'unknown_cl_contract'),
            ({'contract':'CLZ99'},'unknown_cl_contract'),
            ({'data_cutoff':'2026-11-19T00:00:00Z'},'date_range_after_cutoff')]:
            self.assertEqual(self.search(**opts)['error']['code'],code)
        self.check.assert_not_called()
