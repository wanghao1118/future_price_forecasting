"""Frozen indicator-search MCP adapter for AIHub prediction experiments."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import uuid

from front_end.indicator_archive import IndicatorArchive, canonical, digest, timestamp, write_json
from mcp.macro_factors_search.service import MacroFactorsSearch, TOOL, catalog, temporal_reason
from front_end.macro_data import MacroData, SPECS
from mcp.time_gate_agent.local import LocalTimeGate

VERSION = 'frozen-experiment-macro-factors-search-v2'
SUPPORTED_VERSIONS = {VERSION, 'frozen-experiment-indicator-search-v1'}


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def install(run_path, material, provider=None):
    provider = provider or MacroData()
    source = IndicatorArchive(provider.cache_dir.parent / 'macro-factors-search' / 'snapshots')
    for identifier, spec in SPECS.items():
        try:
            source.capture(provider.cache_dir / (identifier + '.json'), spec)
        except (OSError, ValueError, TypeError, KeyError):
            pass
    root = Path(run_path) / 'macro-indicator-bundle'
    files = {}
    for folder, paths in [('cache', provider.cache_dir.glob('*.json')), ('snapshots', source.directory.glob('*/*.json'))]:
        for path in paths:
            relative = Path(folder) / path.relative_to(provider.cache_dir if folder == 'cache' else source.directory)
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
            files[str(relative)] = file_hash(target)
    from front_end.macro_news import load as load_petroleum
    petroleum_path=root/'petroleum.json'
    write_json(petroleum_path,load_petroleum())
    files['petroleum.json']=file_hash(petroleum_path)
    manifest = dict(version=VERSION, files=files, indicators=catalog())
    write_json(root / 'manifest.json', manifest)
    write_json(Path(run_path) / 'experiment-material.json', material)
    return dict(macro_indicator_manifest=str((root / 'manifest.json').resolve()),
                macro_indicator_manifest_sha256=digest(manifest),
                experiment_material_sha256=digest(material), macro_indicator_protocol=VERSION)


def verify_bundle(context):
    manifest_path = Path(context['macro_indicator_manifest'])
    manifest = json.loads(manifest_path.read_text())
    if manifest.get('version') not in SUPPORTED_VERSIONS or digest(manifest) != context['macro_indicator_manifest_sha256']:
        raise ValueError('macro_indicator_manifest_mismatch')
    root = manifest_path.parent.resolve()
    actual = {str(p.relative_to(root)) for p in root.glob('**/*.json') if p.name != 'manifest.json'}
    if actual != set(manifest['files']):
        raise ValueError('macro_indicator_snapshot_set_changed')
    for relative, expected in manifest['files'].items():
        path = (root / relative).resolve()
        if root not in path.parents or file_hash(path) != expected:
            raise ValueError('macro_indicator_snapshot_changed')
    return root, manifest


class BoundMacroFactorsSearch:
    def __init__(self, context, work, reviewer=None):
        self.context = context
        self.case = context['case']
        boundary = LocalTimeGate.retrieval_boundary(self.case)
        if not boundary['allowed']:
            raise ValueError('verified_host_cutoff_required')
        self.cutoff = boundary['cutoff_utc']
        self.work = Path(work)
        self.calls = 0
        self.successful = False
        self.reviewer = reviewer
        self.tool = copy.deepcopy(TOOL)
        self.tool['inputSchema']['properties']['data_cutoff']['enum'] = [self.cutoff]
        self.tool['inputSchema']['properties']['data_cutoff']['default'] = self.cutoff
        self.tool['description'] += ' 本题截止时间由宿主冻结为 ' + self.cutoff + '，必须原样传入。至少调用一次；缺失值必须标记未知，不得填零。'

    def call(self, arguments):
        self.calls += 1
        if isinstance(arguments,dict):arguments=dict(arguments,data_cutoff=arguments.get('data_cutoff',self.cutoff))
        call_id = uuid.uuid4().hex
        base = self.work / 'macro-indicators'
        valid = (isinstance(arguments, dict) and self.calls <= 8)
        if valid:
            try:
                valid = timestamp(arguments.get('data_cutoff')) == timestamp(self.cutoff)
            except (ValueError, TypeError):
                valid = False
        request = dict(case_id=self.case['case_id'], cutoff_utc=self.cutoff, arguments=arguments,
                       bundle_sha256=self.context['macro_indicator_manifest_sha256'])
        if not valid:
            result = dict(status='unavailable', rows=[], returned_count=0, reason='host_cutoff_or_call_limit_violation')
        else:
            root, _ = verify_bundle(self.context)
            service = MacroFactorsSearch(MacroData(root / 'cache'), base / call_id, reviewer=self.reviewer,
                                      max_cutoff=self.cutoff, archive_directory=root / 'snapshots', offline=True,
                                      petroleum_bundle=json.loads((root/'petroleum.json').read_text()) if (root/'petroleum.json').is_file() else {'rows':[]})
            result = service.call(arguments)
        self.successful = self.successful or result['status'] in {'ok', 'no_results'}
        receipt = dict(version=VERSION, call_id=call_id, request=request, response=result,
                       request_sha256=digest(request), response_sha256=digest(result),
                       status=result['status'], returned_count=result.get('returned_count', 0))
        write_json(base / (call_id + '.json'), receipt)
        return result


def receipts(work, context):
    if not context.get('macro_indicator_manifest'):
        return []
    root, manifest = verify_bundle(context)
    case = context['case']
    cutoff = LocalTimeGate.retrieval_boundary(case)['cutoff_utc']
    result = []
    for path in sorted((Path(work) / 'macro-indicators').glob('*.json')):
        row = json.loads(path.read_text())
        request, response = row['request'], row['response']
        if (digest(request) != row['request_sha256'] or digest(response) != row['response_sha256']
                or request['case_id'] != case['case_id'] or request['cutoff_utc'] != cutoff
                or request['bundle_sha256'] != context['macro_indicator_manifest_sha256']):
            raise ValueError('macro_receipt_binding_mismatch')
        for candidate in response.get('rows', []):
            evidence = candidate['evidence']
            identifier = candidate['indicator_id']
            if 'snapshot_id' in evidence:
                relative = 'snapshots/' + identifier + '/' + evidence['snapshot_id'] + '.json'
                if relative not in manifest['files'] or timestamp(evidence['captured_at']) >= timestamp(cutoff):
                    raise ValueError('macro_temporal_evidence_mismatch')
                snapshot = json.loads((root / relative).read_text())
                if temporal_reason(candidate['observation'], snapshot, response['request'], identifier == 'economic_calendar'):
                    raise ValueError('macro_temporal_replay_failed')
            else:
                from mcp.macro_factors_search.factors.registry import HANDLERS
                from mcp.macro_factors_search.agents.time_gate import petroleum_temporal_reason
                if 'petroleum.json' not in manifest['files']:raise ValueError('frozen_petroleum_bundle_required')
                bundle=json.loads((root/'petroleum.json').read_text())
                source_rows=HANDLERS[identifier](bundle,response['request']['start_date'],response['request']['end_date'])
                actual=candidate['observation']
                if not any(digest(r)==candidate['row_id'] and r==actual for r in source_rows) or petroleum_temporal_reason(actual,response['request']):
                    raise ValueError('macro_petroleum_replay_failed')
        # Bind any released values to the actual independent agent's frozen
        # input/decision receipts, without re-querying a model during replay.
        if response.get('rows'):
            audit = path.parent / row['call_id'] / 'requests' / response['request_id']
            stored = json.loads((audit / 'response.json').read_text())
            candidates = json.loads((audit / 'retrieval.json').read_text())['candidates']
            agent = json.loads((audit / 'agent/agent-receipt.json').read_text())
            from mcp.macro_factors_search.agents.time_gate import VERSION as AGENT_VERSION
            expected = digest(dict(request=stored['request'], candidates=candidates, version=agent.get('version',AGENT_VERSION)))
            if digest(stored) != row['response_sha256'] or agent['request_sha256'] != expected or agent['status'] != 'passed':
                raise ValueError('macro_agent_receipt_mismatch')
            accepted = {r['row_id'] for r in agent['decisions'] if r['safe']}
            if {r['row_id'] for r in response['rows']} != accepted:
                raise ValueError('macro_agent_release_mismatch')
        result.append(row)
    return result
