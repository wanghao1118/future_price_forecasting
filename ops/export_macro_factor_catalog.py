"""Export the same live, requestable canonical identities exposed by the MCP."""
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def main():
    from mcp.macro_factors_search.service import MacroFactorsSearch
    from mcp.macro_factors_search.factors.registry import resolve
    result=MacroFactorsSearch().list()
    factors=result['factors']
    for factor in factors:
        for name in [factor['id'],factor['name']]:
            if resolve(name)['id']!=factor['id']:
                raise ValueError('factor_identity_not_resolvable:'+factor['id'])
    generated=datetime.now(ZoneInfo('Asia/Shanghai')).isoformat(timespec='seconds')
    folder=ROOT/'mcp/macro_factors_search'
    manifest_path=folder/'manifest.json'
    manifest=json.loads(manifest_path.read_text())
    if manifest.get('factor_count')!=len(factors):
        manifest['factor_count']=len(factors)
        temporary=manifest_path.with_suffix('.json.tmp')
        temporary.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n');temporary.replace(manifest_path)
    payload=dict(result,generated_at=generated)
    target=folder/'factors/available_factors.json'
    temporary=target.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n');temporary.replace(target)
    lines=['# Macro Factors 可请求因子清单','',
           '生成时间：'+generated+'。共 '+str(len(factors))+' 个独立因子。',
           '', '模型先调用 `list_macro_factors` 获取实时目录，再以 `factor_name` 传入下表 ID 或英文名称；此文件是生成时的目录快照。',
           '', '每次列出或解析因子均同步前端的独立因子索引。`coverage` 只描述当前存档；已登记不代表已有数值、历史完整或通过特定截止时间。来源口径、合约及国家等维度保留。',
           '', '| 类别 | 数量 |','| --- | --- |']
    order=['WTI','SC','Brent','金融与宏观']
    groups=Counter(r['family'] for r in factors)
    lines += ['| '+family+' | '+str(groups[family])+' |' for family in order]
    lines += ['', '必填参数：`factor_name`、`start_date`、`end_date`；可选参数包括 `data_cutoff`、`limit`、`offset`。WTI 分月查询还可用 `contract` 指定合约。见 [CL 合约日历](factors/cl_calendar.csv) 和 [请求规则](docs/API.md#cl)。日期范围包括两端，截止时间及独立审核规则保持不变。',
              '', '每个因子声明 `observation_value_field` 和 `observation_date_field`。石油独立因子的数值通常在 `rows[].observation.value`；金融数值在 `rows[].observation.close`；经济日历只返回截止前已知日程。单位在 `rows[].unit`。',
              '', '| 类别 | Factor ID | 可请求英文名称 | 单位 | 频率 | 当前存档状态 |','| --- | --- | --- | --- | --- | --- |']
    statuses={'available':'有观测值','partial':'部分 / 有缺口','missing':'无有效数值'}
    frequencies={'daily':'日','weekly':'周','monthly':'月','quarterly':'季','event':'日程'}
    for r in sorted(factors,key=lambda x:(order.index(x['family']) if x['family'] in order else 9,x['id'])):
        cells=[r['family'],'`'+r['id']+'`',r['name'],r['unit'],frequencies.get(r['frequency'],r['frequency']),statuses.get(r.get('coverage'),r.get('coverage','未核实'))]
        lines.append('| '+' | '.join(str(c).replace('|','／') for c in cells)+' |')
    lines += ['', '完整机器目录：[available_factors.json](factors/available_factors.json)。保留逐因子的来源绑定、数据区间、有效/缺失计数、缺口和检索函数。重新生成：`python3 ops/export_macro_factor_catalog.py`。','']
    target=folder/'FACTOR_LIST.md';temporary=target.with_suffix('.md.tmp');temporary.write_text('\n'.join(lines));temporary.replace(target)
    print(json.dumps(dict(total=result['total'],groups=dict(groups),list=str(target)),ensure_ascii=False))
    return payload


if __name__=='__main__':main()
