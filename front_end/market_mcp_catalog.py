"""Publish the installed market-data MCPs without loading provider credentials."""

import json

from front_end.paths import PROJECT_ROOT


def service_rows():
    definitions = (
        ('tushare', 'Tushare', '股票、期货、基金、宏观、新闻与公告', [
            ('list_datasets', '按关键词查数据集与接口'),
            ('describe_dataset', '查看参数、字段、单位和权限说明'),
            ('query', '选择字段，执行只读数据查询'),
            ('health', '检查本地配置，不发送供应商请求'),
        ]),
        ('findesk', 'FinDesk', '全球宏观、行情、产业、新闻与研报', [
            ('list_datasets', '按关键词查公开 REST 数据集'),
            ('describe_dataset', '查看参数、响应字段和覆盖说明'),
            ('query', '执行公开的只读 REST 查询'),
            ('search_fields', '在线查精确指标、产业字段和专题字段'),
            ('list_capabilities', '查看官方 MCP 能力及其 REST 可用范围'),
            ('health', '检查本地配置，不发送供应商请求'),
        ]),
    )
    rows = []
    for provider, label, scope, tools in definitions:
        identifier = provider + '_search_mcp'
        folder = PROJECT_ROOT / 'mcp' / identifier
        snapshot = json.loads((folder / 'catalog.json').read_text(encoding='utf-8'))
        datasets = snapshot['datasets']
        rows.append(dict(
            id=identifier, name=label + ' Search MCP', kind='market-data-stdio',
            transport='stdio', experiment_selectable=True,
            description=f'{scope}的独立只读 MCP，支持数据集发现、字段说明和数据查询。',
            prompt=(folder / 'MODEL_GUIDE.md').read_text(encoding='utf-8'),
            tools=[dict(name=provider + '_' + name, description=description) for name, description in tools],
            catalog_summary=dict(datasets=len(datasets), callable_datasets=sum(bool(d.get('callable')) for d in datasets),
                                 field_definitions=sum(len(d.get('fields', [])) for d in datasets),
                                 captured_at=snapshot.get('captured_at')),
            client_config=dict(command='python3', args=[str(folder / 'main.py')]),
            usage_note='先查数据集，再查看字段，最后执行查询。供应商权限、额度和历史覆盖以实际响应为准。',
            experiment_note='实验使用冻结目录、宿主截止时间和独立内容审核；修订统计缺少历史发布及版本证据时按未知处理。供应商普通历史不宣称严格 PIT。',
        ))
    return rows
