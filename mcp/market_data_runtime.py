"""Shared stdio/HTTPS mechanics for the two independent market data MCPs.

No SDKs, UI, task runners or production experiment integrations are required.
"""
from datetime import date, datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

PROTOCOLS = ('2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05')
MAX_BYTES = 12 * 1024 * 1024
PRIVATE_KEYS = {'token', 'api_key', 'authorization', 'password', 'phone', 'mobile',
                'email', 'user_id', 'username', 'key_id', 'api_key_id', 'key_prefix'}


class DataError(Exception):
    def __init__(self, code, message, **details):
        self.payload = dict(status='unavailable', error_code=code, message=message, **details)
        super().__init__(message)


def schema(properties, required=()):
    return dict(type='object', additionalProperties=False, properties=properties, required=list(required))


def tool(name, description, properties, required=(), network=False):
    return dict(name=name, description=description, inputSchema=schema(properties, required),
                annotations=dict(readOnlyHint=True, destructiveHint=False, openWorldHint=network))


def validate(arguments, spec):
    if not isinstance(arguments, dict):
        raise DataError('invalid_arguments', 'arguments 必须是对象')
    properties = spec.get('properties', {})
    if set(arguments) - set(properties):
        raise DataError('unknown_parameters', '存在未公开参数', names=sorted(set(arguments) - set(properties)))
    missing = set(spec.get('required', [])) - set(arguments)
    if missing:
        raise DataError('missing_parameters', '缺少必填参数', names=sorted(missing))
    for key, value in arguments.items():
        p = properties[key]
        if value is None and (p.get('nullable') or p.get('x-nullable') or p.get('type') == 'null'):
            continue
        typ = p.get('type')
        types = typ if isinstance(typ, list) else [typ]
        allowed = {'str': 'string', 'int': 'integer', 'float': 'number', 'datetime': 'string'}
        types = [allowed.get(t, t) for t in types]
        matches = {'string': isinstance(value, str), 'integer': type(value) is int,
                   'number': type(value) in (int, float), 'boolean': type(value) is bool,
                   'array': isinstance(value, list), 'object': isinstance(value, dict), 'null': value is None}
        known = [t for t in types if t in matches]
        if known and not any(matches[t] for t in known):
            raise DataError('invalid_type', '参数类型不符合字段合同', field=key, expected=typ)
        if 'enum' in p and value not in p['enum']:
            raise DataError('invalid_enum', '参数值不在公开枚举中', field=key, allowed=p['enum'])
        if isinstance(value, str):
            if len(value) < p.get('minLength', 0) or len(value) > p.get('maxLength', 20000):
                raise DataError('invalid_length', '参数长度超出范围', field=key)
            if p.get('pattern') and not re.search(p['pattern'], value):
                raise DataError('invalid_format', '参数格式不符合合同', field=key)
        if type(value) in (int, float):
            if value < p.get('minimum', float('-inf')) or value > p.get('maximum', float('inf')):
                raise DataError('invalid_range', '数值超出允许范围', field=key)
        if isinstance(value, list):
            if len(value) < p.get('minItems', 0) or len(value) > p.get('maxItems', 1000):
                raise DataError('invalid_array_length', '列表长度超出范围', field=key)
            if p.get('items'):
                for item in value:
                    validate({'item': item}, schema({'item': p['items']}, ['item']))


def load_credentials(path):
    values = {}
    if path and Path(path).is_file():
        for line in Path(path).read_text().splitlines():
            if line.strip() and not line.lstrip().startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                values[key.strip()] = value.strip().strip('\"\'')
    for key in ['TUSHARE_TOKEN', 'TUSHARE_TOKEN_2', 'FINDESK_API_KEY']:
        if os.environ.get(key):
            values[key] = os.environ[key]
    return values


def redact(value, secrets):
    if isinstance(value, dict):
        return {k: '[REDACTED]' if k.lower() in PRIVATE_KEYS else redact(v, secrets)
                for k, v in value.items()}
    if isinstance(value, list):
        return [redact(x, secrets) for x in value]
    if isinstance(value, str):
        for secret in secrets.values():
            if secret:
                value = value.replace(secret, '[REDACTED]')
    return value


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class HTTPS:
    def __init__(self, secrets):
        self.secrets = secrets
        self.opener = urllib.request.build_opener(NoRedirect)

    def request(self, provider, path='', body=None, query=None, account=1):
        key = ('TUSHARE_TOKEN_2' if account == 2 else 'TUSHARE_TOKEN') if provider == 'tushare' else 'FINDESK_API_KEY'
        if not self.secrets.get(key):
            raise DataError('credentials_not_configured', '请通过本地 .env 或进程环境配置凭据', variable=key)
        headers = {'User-Agent': 'future-signal-market-mcp/1.0', 'Accept': 'application/json'}
        if provider == 'tushare':
            url = 'https://api.tushare.pro'
            body = dict(body, token=self.secrets[key])
        else:
            url = 'https://ffd.findesk.cn' + path
            headers['Authorization'] = 'Bearer ' + self.secrets[key]
        if query:
            url += '?' + urllib.parse.urlencode(query, doseq=True)
        if body is not None:
            headers['Content-Type'] = 'application/json'
        request = urllib.request.Request(url, headers=headers,
            data=json.dumps(body).encode() if body is not None else None)
        try:
            try:
                response = self.opener.open(request, timeout=55)
            except urllib.error.HTTPError as exc:
                response = exc
            with response:
                raw = response.read(MAX_BYTES + 1)
                http_status = response.code
            if len(raw) > MAX_BYTES:
                raise DataError('response_too_large', '响应超出本地大小限制；不要自动重试',
                                data_charge_status='unknown', request_outcome='unknown')
            try:
                payload = json.loads(raw)
            except (ValueError, UnicodeDecodeError):
                raise DataError('non_json_response', '该端点未返回 JSON；未尝试下载或解析二进制内容',
                                http_status=http_status, data_charge_status='unknown')
            return http_status, redact(payload, self.secrets)
        except DataError:
            raise
        except Exception:
            raise DataError('transport_failed', '请求未获得可核实终态；先核对服务端记录，不自动重复 POST',
                            data_charge_status='unknown', request_outcome='unknown')


def paginate(items, offset=0, limit=30):
    part = items[offset:offset + limit]
    next_offset = offset + len(part) if offset + len(part) < len(items) else None
    return dict(items=part, total=len(items), offset=offset, next_offset=next_offset,
                has_more=next_offset is not None)


def bounded(value, max_rows=100, path='', cuts=None):
    """Explicit previews; no fabricated provider pagination or full-coverage claim."""
    cuts = cuts if cuts is not None else []
    if isinstance(value, list):
        if len(value) > max_rows:
            cuts.append(dict(path=path, provider_count=len(value), returned_count=max_rows))
        return [bounded(v, max_rows, path + '[]', cuts) for v in value[:max_rows]]
    if isinstance(value, dict):
        return {k: bounded(v, max_rows, path + '.' + k, cuts) for k, v in value.items()}
    return value


def iso_day(value):
    if not isinstance(value, str):
        return None
    if re.match(r'^\d{8}$', value):
        return date(int(value[:4]), int(value[4:6]), int(value[6:8])).isoformat()
    if re.match(r'^\d{4}-\d{2}-\d{2}', value):
        return date.fromisoformat(value[:10]).isoformat()
    return None


def validate_date_window(parameters):
    start, end = parameters.get('start_date'), parameters.get('end_date')
    if start is None or end is None:
        return
    try:
        a, b = iso_day(start), iso_day(end)
    except (ValueError, TypeError):
        raise DataError('invalid_date', '起止日期不是有效日历日期')
    if not a or not b:
        raise DataError('invalid_date_format', '日期须使用此接口公开的完整日期格式')
    if a > b:
        raise DataError('invalid_date_range', '开始日期不能晚于结束日期')


def date_mismatches(payload, parameters):
    """Used only for daily/history/macroeconomic endpoints with known date semantics."""
    start, end = iso_day(parameters.get('start_date')), iso_day(parameters.get('end_date'))
    if not start or not end:
        return []
    data = payload.get('data', {}) if isinstance(payload, dict) else {}
    dates = []
    if isinstance(data, dict):
        if isinstance(data.get('time'), list):
            dates.extend(data['time'])
        for row in data.get('rows', []):
            if isinstance(row, dict):
                dates.append(row.get('date', row.get('time')))
    return sorted({d for d in dates if iso_day(d) and not start <= iso_day(d) <= end})


class CatalogServer:
    provider = ''

    def __init__(self, folder, env_file=None, transport=None):
        self.folder = Path(folder)
        self.catalog = json.loads((self.folder / 'catalog.json').read_text())
        self.datasets = {x['id']: x for x in self.catalog['datasets']}
        self.secrets = load_credentials(env_file or self.folder / '.env')
        self.http = transport or HTTPS(self.secrets)

    def dataset(self, identifier):
        if identifier not in self.datasets:
            raise DataError('unknown_dataset', '先查询目录取得精确 dataset_id', dataset_id=identifier)
        return self.datasets[identifier]

    def list_datasets(self, query='', offset=0, limit=30):
        terms = query.lower().split()
        items = []
        for d in self.datasets.values():
            text = json.dumps({k: d.get(k) for k in ['id', 'name', 'category', 'summary', 'fields']}, ensure_ascii=False).lower()
            if all(t in text for t in terms):
                items.append({k: d.get(k) for k in ['id', 'name', 'category', 'callable', 'status']} | {'field_count': len(d['fields'])})
        return dict(status='ok', provider=self.provider, catalog_captured_at=self.catalog['captured_at'],
                    **paginate(items, offset, limit))

    def describe(self, dataset_id, field_query='', offset=0, limit=60):
        d = self.dataset(dataset_id)
        terms = field_query.lower().split()
        fields = [f for f in d['fields'] if all(t in json.dumps(f, ensure_ascii=False).lower() for t in terms)]
        return dict(status='ok', provider=self.provider, dataset_id=dataset_id,
                    name=d['name'], callable=d['callable'], parameters=d['parameters'],
                    source_url=d.get('source_url', d.get('url')), source_status=d.get('status'),
                    notes=d.get('summary'), blocked_reason=d.get('blocked_reason'),
                    coverage=d.get('coverage', d.get('boundary')), billing=d.get('billing'),
                    field_dictionary_links=d.get('response_contract', {}).get('field_dictionary_links', []),
                    field_contract='字段目录不保证每次有值；动态字段须检索对应字典；未声明单位保持未知。',
                    **paginate(fields, offset, limit))

    def call(self, name, arguments):
        spec = next((x for x in self.tools if x['name'] == name), None)
        if not spec:
            raise DataError('unknown_tool', '未知工具')
        validate(arguments, spec['inputSchema'])
        suffix = name.removeprefix(self.provider + '_')
        if suffix == 'list_datasets':
            return self.list_datasets(**arguments)
        if suffix == 'describe_dataset':
            return self.describe(**arguments)
        if suffix == 'health':
            return dict(status='ok', provider=self.provider, catalog_datasets=len(self.datasets),
                        credentials_configured=bool(self.secrets.get('TUSHARE_TOKEN' if self.provider == 'tushare' else 'FINDESK_API_KEY')),
                        checks='本地配置检查；未发送供应商请求', strictly_point_in_time_certified=False)
        return self.execute(suffix, arguments)


def discovery_tools(provider):
    paging = dict(query=dict(type='string', maxLength=160), offset=dict(type='integer', minimum=0),
                  limit=dict(type='integer', minimum=1, maximum=100))
    return [tool(provider + '_list_datasets', '按关键词检索数据集/接口；含可调用状态和字段数。先查目录再查字段。', paging),
            tool(provider + '_describe_dataset', '返回指定数据集的输入参数、字段名称/类型/单位、权限与覆盖限制；字段分页。',
                 dict(dataset_id=dict(type='string'), field_query=dict(type='string', maxLength=160),
                      offset=dict(type='integer', minimum=0), limit=dict(type='integer', minimum=1, maximum=150)), ['dataset_id']),
            tool(provider + '_health', '仅检查本地目录及凭据是否配置，不回显凭据、不请求数据。', {})]


def serve(service, input_stream=None, output_stream=None):
    incoming, outgoing = input_stream or sys.stdin, output_stream or sys.stdout
    initialized = False
    for line in incoming:
        response = {'jsonrpc': '2.0', 'id': None}
        try:
            try:
                message = json.loads(line)
            except ValueError:
                response['error'] = dict(code=-32700, message='Parse error')
                message = None
            if message is None and 'error' in response:
                pass
            elif not isinstance(message, dict) or message.get('jsonrpc') != '2.0' or not isinstance(message.get('method'), str) or not isinstance(message.get('params', {}), dict):
                response['error'] = dict(code=-32600, message='Invalid request')
            elif 'id' not in message:
                continue
            else:
                response['id'] = message['id']
                method, params = message['method'], message.get('params', {})
                if method == 'initialize':
                    initialized = True
                    response['result'] = dict(protocolVersion=params.get('protocolVersion') if params.get('protocolVersion') in PROTOCOLS else PROTOCOLS[0],
                        capabilities=dict(tools=dict(listChanged=False)),
                        serverInfo=dict(name=service.provider + '_search_mcp', version='1.0.0'),
                        instructions=service.instructions)
                elif method == 'ping':
                    response['result'] = {}
                elif not initialized:
                    response['error'] = dict(code=-32002, message='Initialize first')
                elif method == 'tools/list':
                    response['result'] = dict(tools=service.tools)
                elif method == 'tools/call':
                    if set(params) - {'name', 'arguments', '_meta'} or not isinstance(params.get('arguments', {}), dict):
                        response['error'] = dict(code=-32602, message='Invalid tool arguments')
                    else:
                        try:
                            result = service.call(params.get('name'), params.get('arguments', {}))
                        except DataError as exc:
                            result = exc.payload
                        result = redact(result, service.secrets)
                        response['result'] = dict(content=[dict(type='text', text=json.dumps(result, ensure_ascii=False))],
                            structuredContent=result, isError=result.get('status') in ['unavailable', 'date_mismatch'])
                else:
                    response['error'] = dict(code=-32601, message='Method not found')
        except Exception:
            response.pop('result', None)
            response['error'] = dict(code=-32603, message='Internal error; no credentials or raw exception disclosed')
        outgoing.write(json.dumps(response, ensure_ascii=False) + '\n')
        outgoing.flush()
