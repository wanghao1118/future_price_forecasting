"""EIA date mapping, missing cells, spot identities and release-bound metadata."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from front_end.eia_spot_prices import SPECS,parse_history,release_metadata,install
from front_end.factor_publications import PublicationTimes
from front_end.factor_store import build,project_oil,plan
from front_end.macro_news import build as oil_bundle
from mcp.macro_factors_search.agents.time_gate import petroleum_temporal_reason


def html(identifier='eia_wti_fob',first='0'):
    return f'''<title>{SPECS[identifier]['expected_title']} (Dollars per Barrel)</title><table>
      <tr><td>2025 Dec-29 to Jan- 2</td><td></td><td></td><td></td><td></td><td>57.21</td></tr>
      <tr><td>2026 Jan- 5 to Jan- 9</td><td>{first}</td><td>-</td><td>NA</td><td>W</td><td>62.22</td></tr>
      </table><div>Release Date: 1/14/2026</div><div>Next Release Date: 1/21/2026</div>'''.encode()


class EiaSpotPriceTests(unittest.TestCase):
    def test_year_boundary_daily_columns_and_missing_markers_keep_zero(self):
        result=parse_history(html(),'eia_wti_fob')
        self.assertEqual([(r['date'],r['value']) for r in result['records']],
            [('2026-01-02','57.21'),('2026-01-05','0'),('2026-01-09','62.22')])
        self.assertEqual(len(result['source_blank_cells']),4)
        self.assertEqual(result['source_release_date'],'2026-01-14')
        self.assertEqual(result['source_next_release_date'],'2026-01-21')
        self.assertEqual(parse_history(html(first='-37.63'),'eia_wti_fob')['records'][1]['value'],'-37.63')

    def test_wrong_series_bad_cells_and_date_alignment_fail_closed(self):
        for body,error in [(html(),'title_or_unit'),
            (html('eia_brent_fob').replace(b'2026 Jan- 5',b'2026 Jan- 6'),'date_alignment'),
            (html('eia_brent_fob',first='invalid'),'invalid_price_cell')]:
            with self.assertRaisesRegex(ValueError,error):parse_history(body,'eia_brent_fob')
        duplicate=html().replace(b'</table>',html().split(b'<table>')[1].split(b'</table>')[0]+b'</table>')
        with self.assertRaisesRegex(ValueError,'duplicate_daily_cell'):parse_history(duplicate,'eia_wti_fob')

    def test_release_clock_is_current_version_not_the_observation_day(self):
        metadata=release_metadata('2026-01-14')
        self.assertEqual(metadata['published_at'],'2026-01-15T12:59:59+08:00')
        self.assertTrue(metadata['published_at_estimated'])
        self.assertEqual(release_metadata('2026-07-15')['published_at'],'2026-07-16T11:59:59+08:00')

    def prepare(self,root):
        directory=root/'input';directory.mkdir()
        for identifier,spec in SPECS.items():
            raw=html(identifier)
            (directory/(identifier+'.html')).write_bytes(raw)
            (directory/(identifier+'.json')).write_text(json.dumps(dict(status=200,url=spec['url'],
                captured_at='2026-01-15T01:00:00Z',sha256=hashlib.sha256(raw).hexdigest())))
        return directory

    def test_both_sources_are_validated_before_any_archive_is_installed(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);source=self.prepare(root);p=source/'eia_brent_fob.json'
            metadata=json.loads(p.read_text());metadata['sha256']='0'*64;p.write_text(json.dumps(metadata))
            with self.assertRaisesRegex(ValueError,'receipt_mismatch'):
                install(source,oil_root=root/'oil',factor_root=root/'factors')
            self.assertFalse((root/'oil').exists());self.assertFalse((root/'factors').exists())

    def test_import_registry_and_replay_preserve_distinct_spot_factors(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);source=self.prepare(root);oil=root/'oil';factors=root/'factors'
            result=install(source,oil_root=oil,factor_root=factors)
            before=(factors/'_metadata/publication_times/index.json').read_bytes()
            repeated=install(source,oil_root=oil,factor_root=factors)
            self.assertFalse(repeated['publication_registry']['changed'])
            self.assertEqual((factors/'_metadata/publication_times/index.json').read_bytes(),before)
            bundle=oil_bundle(oil);definitions,rows=build(bundle,{})
            self.assertIn('eia_wti_fob',definitions);self.assertIn('eia_brent_fob',definitions)
            self.assertEqual(len(rows['eia_wti_fob']),3);self.assertEqual(len(rows['eia_brent_fob']),3)
            self.assertFalse(rows['wti_settlement']);self.assertFalse(rows['brent_settlement'])
            self.assertEqual(definitions['eia_wti_fob']['unit'],'USD/barrel')
            self.assertEqual(definitions['eia_wti_fob']['price_type'],'spot')
            store=PublicationTimes(factors)
            enriched=store.enrich('eia_wti_fob',rows['eia_wti_fob'][0])
            self.assertEqual(enriched['published_at'],'2026-01-15T12:59:59+08:00')
            self.assertEqual(petroleum_temporal_reason(enriched,dict(cutoff_utc='2026-01-14T23:59:59+08:00')),'publication_after_cutoff')
            self.assertIsNone(petroleum_temporal_reason(enriched,dict(cutoff_utc=enriched['published_at'])))
            evidence=factors/'_metadata/publication_times'/enriched['publication_metadata_ref']['source_evidence']
            self.assertTrue(evidence.is_file())


if __name__=='__main__':unittest.main()
