"""Refresh documented data/field catalogs. Standard library; no API credentials.

Generated catalogs are self-contained: the running MCPs never depend on tmp/.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import urllib.request

ROOT = Path(__file__).resolve().parent
TS = ROOT / 'tushare_search_mcp'
FD = ROOT / 'findesk_search_mcp'


def download(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'market-field-catalog/1.0'})
    with urllib.request.urlopen(req, timeout=40) as response:
        return response.read()


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text, self.tables = [], []
        self.rows = self.row = self.cell = None
        self.context = ''

    def handle_starttag(self, tag, attrs):
        if tag == 'table':
            self.rows = []
            self.context = ''.join(self.text)[-250:]
        elif tag == 'tr' and self.rows is not None:
            self.row = []
        elif tag in ('th', 'td') and self.row is not None:
            self.cell = []
        elif tag in ('p', 'br', 'h1', 'h2', 'h3', 'pre'):
            self.text.append('\n')

    def handle_data(self, data):
        self.text.append(data)
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ('td', 'th') and self.cell is not None:
            self.row.append(re.sub(r'\s+', ' ', ''.join(self.cell)).strip())
            self.cell = None
        elif tag == 'tr' and self.row is not None:
            self.rows.append(self.row)
            self.row = None
        elif tag == 'table' and self.rows is not None:
            self.tables.append((self.context, self.rows))
            self.rows = None


def parse_ts(entry, raw):
    html = raw.decode()
    start = re.search(r'<h[12]\b', html)
    body = html[start.start():].split('<footer', 1)[0] if start else ''
    parser = Tables()
    parser.feed(body)
    text = re.sub(r'[ \t]+', ' ', ''.join(parser.text))
    intro = text.split('输入参数', 1)[0][:4500]
    api = re.search(r'接口\s*[:：]\s*([a-zA-Z][a-zA-Z0-9_]*)', intro)
    params, fields = [], []
    for context, rows in parser.tables:
        if len(rows) < 2:
            continue
        header = rows[0]
        is_input = '必选' in header or '必填' in header
        is_output = (any('默认' in x and ('显示' in x or '输出' in x) for x in header)
                     or ('输出' in context and not is_input))
        if not is_input and not is_output:
            continue
        for row in rows[1:]:
            if len(row) < 2 or not re.fullmatch(r'[A-Za-z0-9_][\w.]*', row[0]):
                continue
            item = {'name': row[0], 'type': row[1], 'description': row[-1],
                    'evidence': 'official_parameter_table'}
            if is_input:
                item['required'] = row[2].upper() == 'Y' if len(row) >= 4 else False
                params.append(item)
            else:
                item['default_selected'] = row[2].upper() == 'Y' if len(row) >= 4 else None
                fields.append(item)
    # Read-only data tools only. SDK aggregators and file-only products remain discoverable.
    name = api.group(1) if api else None
    blocked = name in {'pro_bar', 'set_token', 'pro_api', 'portfolio', 'portfolio_save', 'portfolio_delete', 'p_save', 'p_delete',
                       'get_realtime_quotes', 'get_realtime_ticks', 'get_tick_data'}
    stopped = bool(re.search(r'[（(]停[)）]|停止更新|已停用|已下线', entry['name'] + intro))
    callable_ = bool(name and fields and not blocked and not stopped)
    return {**entry, 'id': name or 'doc_' + entry['url'].split('doc_id=')[-1],
            'api_name': name, 'callable': callable_, 'parameters': params,
            'fields': fields, 'summary': intro.strip()[:1800],
            'permission_verified': False,
            'boundary': '按账号积分/独立权限及具体证券、日期和字段交付；目录不证明覆盖。',
            'source_sha256': hashlib.sha256(raw).hexdigest()}


def ts_catalog():
    # Use the maintained source-backed directory, or fetch a fresh official menu.
    html = download('https://tushare.pro/document/2').decode()
    menu = html.split('id="jstree">', 1)[1].split('</div>', 1)[0]
    entries = []
    for href, title in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>([^<>]+)</a>', menu):
        if 'doc_id=' in href:
            entries.append({'name': title, 'url': 'https://tushare.pro' + href,
                            'category': '官方数据目录'})
    # Preserve the previous category paths where available, without depending on tmp at runtime.
    previous = ROOT.parent / 'tmp/platform_data_probe/interface_inventory.json'
    if previous.exists():
        categories = {x['url']: x['category'] for x in json.loads(previous.read_text())['tushare_catalog']}
        for entry in entries:
            entry['category'] = categories.get(entry['url'], entry['category'])
    def fetch(entry):
        try:
            return parse_ts(entry, download(entry['url']))
        except Exception as exc:
            return {**entry, 'id': 'doc_' + entry['url'].split('doc_id=')[-1],
                    'api_name': None, 'callable': False, 'parameters': [], 'fields': [],
                    'summary': '文档未成功解析，不能推定字段或调用接口。', 'fetch_error': type(exc).__name__}
    with ThreadPoolExecutor(max_workers=6) as pool:
        data = list(pool.map(fetch, entries))
    by_id = {}
    for item in data:
        if item['id'] not in by_id or len(item['fields']) > len(by_id[item['id']]['fields']):
            by_id[item['id']] = item
    obj = {'provider': 'tushare', 'captured_at': datetime.now(timezone.utc).isoformat(),
           'source_url': 'https://tushare.pro/document/2', 'datasets': list(by_id.values())}
    save(TS / 'catalog.json', obj)
    print(json.dumps({'provider': 'tushare', 'datasets': len(by_id),
                      'callable': sum(x['callable'] for x in by_id.values()),
                      'fields': sum(len(x['fields']) for x in by_id.values()),
                      'fetch_errors': sum('fetch_error' in x for x in data)}, ensure_ascii=False))


def schema_fields(schema, prefix='', result=None):
    result = result if result is not None else {}
    if not isinstance(schema, dict):
        return result
    for key, value in schema.get('properties', {}).items():
        path = prefix + '.' + key if prefix else key
        result.setdefault(path, {'name': path, 'type': value.get('type', 'unspecified'),
            'description': value.get('description', ''), 'unit': value.get('x-unit'),
            'evidence': 'official_response_schema', 'guaranteed_each_request': False})
        schema_fields(value, path, result)
    if isinstance(schema.get('items'), dict):
        schema_fields(schema['items'], prefix + '[]', result)
    for keyword in ['anyOf', 'oneOf', 'allOf']:
        for part in schema.get(keyword, []):
            schema_fields(part, prefix, result)
    return result


def fd_catalog():
    urls = {'rest': 'https://ffd.findesk.cn/ffd-rest-endpoint-contracts.json',
            'capabilities': 'https://ffd.findesk.cn/api/v1/catalog/public-capabilities',
            'macro': 'https://ffd.findesk.cn/ffd-macro-series-dictionary.json'}
    source = {key: download(url) for key, url in urls.items()}
    contracts, caps, macro = [json.loads(source[k]) for k in ['rest', 'capabilities', 'macro']]
    datasets = []
    def compact_contract(e):
        return {k: e['response_contract'].get(k) for k in
                ['shape_policy', 'empty', 'field_dictionary_links', 'unit_policy']}

    def add_observed(fields, e, function=None):
        by_name = {f['name']: f for f in fields}
        def visit(value, path=''):
            if isinstance(value, dict):
                for key, val in value.items():
                    name = path + '.' + key if path else key
                    typ = ('object' if isinstance(val, dict) else 'array' if isinstance(val, list)
                           else 'boolean' if type(val) is bool else 'number' if type(val) in (int, float)
                           else 'null' if val is None else 'string')
                    by_name.setdefault(name, dict(name=name, type=typ,
                        description='该字段曾出现在官方保存的实际样本中；不保证每次请求均返回。',
                        evidence='official_observed_example', guaranteed_each_request=False))
                    visit(val, name)
            elif isinstance(value, list):
                for val in value[:1]:
                    if isinstance(val, dict):
                        visit(val, path + '[]')
        for observed in e['response_contract'].get('example_responses', {}).get('observed', []):
            request = observed.get('request', {})
            request = request.get('body', request)
            if function and request.get('function') != function:
                continue
            visit(observed.get('body', {}))
        return list(by_name.values())

    for e in contracts['endpoints']:
        if e['path'] == '/api/query':
            query_endpoint = e
            continue
        disabled = ('options' in e['path'] or 'l2-radar' in e['path'] or 'download' in e['path'])
        callable_ = e['method'] in ['GET', 'POST'] and not disabled
        fields = add_observed(list(schema_fields(e.get('response_contract', {}).get('json_schema', {})).values()), e)
        datasets.append({'id': e['name'], 'name': e.get('summary', e['name']),
            'category': e.get('group', ''), 'method': e['method'], 'path': e['path'],
            'callable': callable_, 'parameters': e['parameter_contract']['parameters'],
            'fields': fields, 'response_contract': compact_contract(e),
            'tools': e.get('mcp_tools', []), 'status': e.get('status'),
            'coverage': e.get('coverage_contract'), 'billing': e.get('billing'),
            'source_url': urls['rest'], 'example': e.get('example_request'),
            'blocked_reason': '期权通道暂停、L2专项或二进制下载不由本只读JSON封装执行' if disabled else None})
    tool = next(t for t in caps['tools'] if t['name'] == 'ffd_query')
    function_names = tool['input_schema']['properties']['function']['enum']
    for fn in function_names:
        # Only the public, read-only generic function allowlist, never portfolio/account operations.
        datasets.append({'id': fn, 'name': '统一查询 / ' + fn, 'category': 'query_function',
            'method': 'POST', 'path': '/api/query', 'function': fn, 'callable': True,
            'parameters': [p for p in query_endpoint['parameter_contract']['parameters'] if p['name'] != 'function'],
            'fields': add_observed(list(schema_fields(query_endpoint['response_contract']['json_schema']).values()), query_endpoint, fn),
            'response_contract': compact_contract(query_endpoint),
            'status': 'coverage_dependent', 'source_url': urls['rest'],
            'coverage': query_endpoint.get('coverage_contract'), 'billing': query_endpoint.get('billing')})
    # Stable field names explicitly documented for history; availability remains market-dependent.
    history = next(x for x in datasets if x['id'] == 'history')
    for name, meaning in [('open', '开盘价'), ('high', '最高价'), ('low', '最低价'),
                          ('close', '收盘价'), ('volume', '成交量'), ('amt', '成交额'),
                          ('pct_chg', '涨跌幅'), ('open_interest', '期货持仓量')]:
        history['fields'].append(dict(name='data.' + name, request_field=name, type='array',
            description=meaning + '；具体证券/市场是否提供、单位及价格定义按字典与响应，不补缺失。',
            evidence='official_history_and_futures_indicator_documentation', guaranteed_each_request=False))
    for item in datasets:
        if item.get('function') in ['intraday', 'minute']:
            item['parameters'].append(dict(name='interval', type='integer', required=False,
                enum=[1, 5, 15, 30, 60], description='分钟周期；来源：官方智能体文档的分钟周期合同。'))
        # Merge an observed field with a documented request indicator, retaining both facts.
        unique = {}
        for field in item['fields']:
            unique.setdefault(field['name'], {}).update(field)
        item['fields'] = list(unique.values())
    # IDs must be unambiguous even when an endpoint and function share a name.
    seen = set()
    for item in datasets:
        if item['id'] in seen:
            item['id'] = 'rest_' + item['id']
        seen.add(item['id'])
    obj = {'provider': 'findesk', 'captured_at': datetime.now(timezone.utc).isoformat(),
        'contract_version': caps['contract_version'], 'source_urls': urls,
        'source_sha256': {k: hashlib.sha256(v).hexdigest() for k, v in source.items()},
        'macro_series': macro['series'], 'official_tools': caps['tools'], 'datasets': datasets}
    save(FD / 'catalog.json', obj)
    print(json.dumps({'provider': 'findesk', 'datasets': len(datasets),
        'callable': sum(x['callable'] for x in datasets),
        'response_field_paths': sum(len(x['fields']) for x in datasets)}, ensure_ascii=False))


def docs():
    for folder in [TS, FD]:
        c = json.loads((folder / 'catalog.json').read_text())
        lines = ['# 模型可检索的数据字段', '', '由官方文档生成的快照；账户权限及历史覆盖仍按实际响应判断。', '',
                 '优先调用目录和 describe 工具分页发现字段，不把整份文档一次塞入模型上下文。', '']
        for d in c['datasets']:
            lines += [f"## {d['id']} · {d['name']}", '',
                      f"可查询：{d['callable']}；字段数：{len(d['fields'])}。", '',
                      '| 字段 | 类型 | 含义 / 单位 |', '| --- | --- | --- |']
            for f in d['fields']:
                desc = str(f.get('description', '')).replace('|', '/').replace('\n', ' ')
                lines.append(f"| `{f['name']}` | {f.get('type', '')} | {desc} |")
            lines.append('')
        (folder / 'FIELDS.md').write_text('\n'.join(lines))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--provider', choices=['tushare', 'findesk', 'docs', 'all'], default='all')
    a = p.parse_args()
    if a.provider in ['tushare', 'all']:
        ts_catalog()
    if a.provider in ['findesk', 'all']:
        fd_catalog()
    if a.provider in ['docs', 'all']:
        docs()
