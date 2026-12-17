"""Frozen-source adapter for the independent contract Indicator Search MCP."""

import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from env.runtime.results_layout import resolve_saved_path
from front_end.indicator_archive import digest, timestamp, utc_now, write_json
from front_end.market_data import CONTRACTS, PERIODS, MarketData, MarketDataError
from mcp.indicator_search.service import IndicatorSearch, LIST_TOOL, TOOL, parse_request
from mcp.indicator_search.agents.time_gate import VERSION as GATE_VERSION, temporal_reason, validate_interval
from mcp.time_gate_agent.local import LocalTimeGate


VERSION = 'frozen-experiment-contract-indicator-search-v1'
CONTEXT_KEYS = ('contract_indicator_manifest', 'contract_indicator_manifest_sha256', 'contract_indicator_protocol')


def _hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def install(run_path, material, provider=None):
    """Freeze existing exact-contract caches; neither refresh nor change the source."""
    provider = provider or MarketData()
    root = Path(run_path) / 'contract-indicator-bundle'
    files, series = {}, {}
    captured = utc_now().isoformat()
    for contract_id, contract in CONTRACTS.items():
        for period in PERIODS:
            source = provider.cache_dir / (contract_id + '-' + period + '.json')
            if not source.is_file():
                continue
            try:
                raw = source.read_bytes()
                entry = json.loads(raw)
                value = entry['normalized']
                if (entry.get('kind') != 'real_market_response' or entry.get('version') != 1
                        or value['contract']['id'] != contract_id or value['contract']['code'] != contract['code']
                        or value['period'] != period or not isinstance(value['bars'], list)
                        or not isinstance(entry['raw_response'], str)
                        or timestamp(value['fetched_at']) > timestamp(captured)):
                    continue
            except (OSError, ValueError, KeyError, TypeError):
                continue
            relative = 'sources/' + source.name
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
            files[relative] = _hash(target)
            series[contract_id + '/' + period] = relative
    manifest = dict(version=VERSION, gate_version=GATE_VERSION, captured_at=captured,
                    contracts=CONTRACTS, periods=list(PERIODS), files=files, series=series,
                    source_policy='existing_exact_contract_caches_only; no_network_refresh; original_vintage_unverified')
    write_json(root / 'manifest.json', manifest)
    write_json(Path(run_path) / 'experiment-material.json', material)
    return dict(contract_indicator_manifest=str((root / 'manifest.json').resolve()),
                contract_indicator_manifest_sha256=digest(manifest), contract_indicator_protocol=VERSION,
                experiment_material_sha256=digest(material))


def verify(context):
    path = resolve_saved_path(context['contract_indicator_manifest'])
    manifest = json.loads(path.read_text())
    if (context.get('contract_indicator_protocol') != VERSION or manifest.get('version') != VERSION
            or manifest.get('gate_version') != GATE_VERSION or manifest.get('contracts') != CONTRACTS
            or manifest.get('periods') != list(PERIODS)
            or digest(manifest) != context['contract_indicator_manifest_sha256']):
        raise ValueError('contract_indicator_manifest_mismatch')
    root = path.parent.resolve()
    actual = {str(p.relative_to(root)) for p in root.rglob('*.json') if p != path}
    if actual != set(manifest['files']):
        raise ValueError('contract_indicator_snapshot_set_changed')
    for relative, checksum in manifest['files'].items():
        target = (root / relative).resolve()
        if root not in target.parents or _hash(target) != checksum:
            raise ValueError('contract_indicator_snapshot_changed')
    if set(manifest['series'].values()) != set(manifest['files']):
        raise ValueError('contract_indicator_series_mismatch')
    return root, manifest


class FrozenMarketData:
    def __init__(self, context):
        self.root, self.manifest = verify(context)

    def get(self, contract_id, period):
        relative = self.manifest['series'].get(contract_id + '/' + period)
        if relative is None:
            raise MarketDataError('frozen_exact_contract_series_unavailable')
        value = copy.deepcopy(json.loads((self.root / relative).read_text())['normalized'])
        age = max(0, (timestamp(self.manifest['captured_at']) - timestamp(value['fetched_at'])).total_seconds())
        value['cache'] = dict(hit=True, stale=age > 600, age_seconds=round(age, 2), frozen=True)
        return value


def tool_names(context):
    verify(context)
    return (LIST_TOOL['name'], TOOL['name'])


class BoundContractIndicators:
    def __init__(self, context, work, reviewer=None):
        self.context = context
        self.provider = FrozenMarketData(context)
        boundary = LocalTimeGate.retrieval_boundary(context['case'])
        if not boundary['allowed']:
            raise ValueError('contract_indicator_host_cutoff_required')
        self.cutoff = boundary['cutoff_utc']
        self.work = Path(work) / 'contract-indicators'
        self.calls = 0
        self.queried = False
        self.tools = copy.deepcopy([LIST_TOOL, TOOL])
        self.tools[1]['inputSchema']['properties']['data_cutoff'].update(enum=[self.cutoff], default=self.cutoff)
        self.tools[1]['description'] += (' 实验使用冻结具体月份行情；截止时间固定为 ' + self.cutoff
            + '。先查 list_indicator_contracts，再实际调用 indicator_search；缺失数据保持未知。')
        self.reviewer = reviewer

    def call(self, name, arguments):
        self.calls += 1
        directory = self.work / ('call-%03d' % self.calls)
        request = dict(tool=name, arguments=arguments, cutoff_utc=self.cutoff,
                       bundle_sha256=self.context['contract_indicator_manifest_sha256'])
        attempted = False
        service_request = None
        try:
            verify(self.context)
            if self.calls > 10:
                raise ValueError('contract_indicator_call_limit')
            if name not in {LIST_TOOL['name'], TOOL['name']} or not isinstance(arguments, dict):
                raise ValueError('invalid_contract_indicator_tool')
            service = IndicatorSearch(self.provider, directory, reviewer=self.reviewer, max_cutoff=self.cutoff)
            if name == LIST_TOOL['name']:
                if arguments:
                    raise ValueError('invalid_contract_catalogue_arguments')
                response = service.list()
                for contract in response['contracts']:
                    contract['available_periods'] = [period for period in PERIODS
                        if contract['id'] + '/' + period in self.provider.manifest['series']]
            else:
                parsed = parse_request(arguments)
                if timestamp(parsed['cutoff_utc']) != timestamp(self.cutoff):
                    raise ValueError('contract_indicator_host_cutoff_mismatch')
                family = CONTRACTS[parsed['contract_id']]['familyId']
                validate_interval(parsed, 'Asia/Shanghai' if family in {'SC', 'AU'} else 'America/New_York', self.cutoff)
                attempted = True
                response = service.call(arguments)
                service_request = response['request_id']
                self.queried = True
        except (ValueError, OSError, KeyError, TypeError) as error:
            response = dict(status='unavailable', rows=[], returned_count=0, reason=str(error))
        receipt = dict(request=request, response=response, request_sha256=digest(request),
                       response_sha256=digest(response), query_attempted=attempted,
                       service_request_id=service_request, status=response['status'],
                       returned_count=response.get('returned_count', 0))
        write_json(directory / 'receipt.json', receipt)
        return response


def receipts(work, context):
    if not context.get('contract_indicator_manifest'):
        return []
    provider = FrozenMarketData(context)
    cutoff = LocalTimeGate.retrieval_boundary(context['case'])['cutoff_utc']
    result = []
    for path in sorted((Path(work) / 'contract-indicators').glob('call-*/receipt.json')):
        receipt = json.loads(path.read_text())
        request, response = receipt['request'], receipt['response']
        if (digest(request) != receipt['request_sha256'] or digest(response) != receipt['response_sha256']
                or request['bundle_sha256'] != context['contract_indicator_manifest_sha256']
                or timestamp(request['cutoff_utc']) != timestamp(cutoff)
                or receipt['status'] != response['status']
                or receipt['returned_count'] != response.get('returned_count', 0)):
            raise ValueError('contract_indicator_receipt_mismatch')
        if receipt['query_attempted']:
            parsed = parse_request(request['arguments'])
            if request['tool'] != TOOL['name'] or timestamp(parsed['cutoff_utc']) != timestamp(cutoff):
                raise ValueError('contract_indicator_query_mismatch')
            identifier = receipt['service_request_id']
            if not isinstance(identifier, str) or len(identifier) != 32 or any(c not in '0123456789abcdef' for c in identifier):
                raise ValueError('contract_indicator_request_identity')
            audit = path.parent / 'requests' / identifier
            if json.loads((audit / 'response.json').read_text()) != response:
                raise ValueError('contract_indicator_response_changed')
            family = CONTRACTS[parsed['contract_id']]['familyId']
            zone = 'Asia/Shanghai' if family in {'SC', 'AU'} else 'America/New_York'
            validate_interval(parsed, zone, cutoff)
            if response.get('rows'):
                source = json.loads((audit / 'source.json').read_text())
                if source != provider.get(parsed['contract_id'], parsed['period']):
                    raise ValueError('contract_indicator_source_changed')
                retrieval = json.loads((audit / 'retrieval.json').read_text())
                candidates = retrieval['candidates']
                review = json.loads((audit / 'agent/agent-receipt.json').read_text())
                binding = digest(dict(request=parsed, candidates=candidates, version=GATE_VERSION))
                if review['request_sha256'] != binding or review['status'] != 'passed':
                    raise ValueError('contract_indicator_agent_binding')
                accepted = {row['row_id'] for row in review['decisions'] if row['safe']}
                expected = []
                for candidate in candidates:
                    observation = candidate['observation']
                    if (candidate['contract_id'] != parsed['contract_id']
                            or candidate['contract_code'] != parsed['contract_code']
                            or candidate['period'] != parsed['period']):
                        raise ValueError('contract_indicator_identity_replay')
                    original = next((bar for bar in source['bars']
                        if bar['trading_date'] == observation['date'] and
                        (parsed['period'] != '1h' or
                         datetime.fromtimestamp(bar['time'] / 1000, timezone.utc).isoformat() == observation['time_utc'])), None)
                    if original is None:
                        raise ValueError('contract_indicator_temporal_replay')
                    reason, bound = temporal_reason(original, parsed, source['fetched_at'], zone)
                    if reason or bound != candidate['temporal_evidence']['completion_bound_utc']:
                        raise ValueError('contract_indicator_temporal_replay')
                    if any(observation.get(field) != original.get(field) for field in parsed['indicators']):
                        raise ValueError('contract_indicator_value_replay')
                    value = {k:v for k,v in candidate.items() if k != 'row_id'}
                    if digest(value) != candidate['row_id'] or candidate['temporal_evidence']['source_capture_sha256'] != digest(source):
                        raise ValueError('contract_indicator_row_binding')
                    if candidate['row_id'] in accepted:
                        expected.append(dict(row_id=candidate['row_id'], **observation,
                            completion_bound_utc=candidate['temporal_evidence']['completion_bound_utc']))
                if (response['rows'] != expected or response.get('returned_count') != len(expected)
                        or response['source']['capture_sha256'] != digest(source)):
                    raise ValueError('contract_indicator_release_replay')
        result.append(receipt)
    return result
