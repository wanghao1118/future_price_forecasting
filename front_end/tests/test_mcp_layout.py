"""Each MCP owns real source files and uses canonical imports."""
from importlib import import_module
import json
from pathlib import Path
import unittest
from front_end.paths import PROJECT_ROOT
from front_end.trading_return import _mcp_rows


class MCPLayoutTests(unittest.TestCase):
    def test_every_registered_service_has_its_own_manifest_agents_and_docs(self):
        manifests=[]
        registered={r["id"] for r in _mcp_rows()}
        for path in (PROJECT_ROOT/'mcp').glob('*/manifest.json'):
            row=json.loads(path.read_text())
            if row.get('service_id') not in registered:continue
            manifests.append(row)
            for agent in row['agents']:
                file=path.parent/agent['file']
                self.assertTrue(file.is_file())
                self.assertFalse(file.is_symlink())
            for name in ['README.md','docs/API.md','prompts/README.md','agents/README.md']:
                self.assertTrue((path.parent/name).is_file())
        self.assertEqual({r['service_id'] for r in manifests},{r['id'] for r in _mcp_rows()})

    def test_gate_classes_and_semantic_functions_are_distinct_between_mcps(self):
        local=import_module('mcp.local_search.agents.local_time_gate')
        copies=[import_module(f'mcp.combined_search_v{n}.agents.local_time_gate') for n in range(1,5)]
        self.assertEqual(len({id(m.LocalTimeGate) for m in [local,*copies]}),5)
        semantic=[import_module('mcp.'+name+'.agents.time_gate') for name in ('local_search','online_search')]
        self.assertIsNot(semantic[0]._apply_aihub_time_gate,semantic[1]._apply_aihub_time_gate)
        gates=[import_module(f'mcp.combined_search_v{n}.agents.time_gate') for n in range(1,5)]
        self.assertEqual(len({id(m.release) for m in gates}),4)

    def test_imported_services_live_inside_their_own_real_directories(self):
        for name in ('local_search.service','macro_factors_search.service','macro_news_search.service',
                     'combined_search_v2.service','macro_factors_search.gateway'):
            path=Path(import_module('mcp.'+name).__file__)
            self.assertTrue(path.is_relative_to(PROJECT_ROOT/'mcp'/name.split('.')[0]))
            self.assertFalse(path.is_symlink())
        for name in ('newsdesk','outputs','analysis','search-strategy','time_gate_agent',
                     'front_end/compat','front_end/data','results/runtime','scripts'):
            self.assertFalse((PROJECT_ROOT/name).exists(),name)
