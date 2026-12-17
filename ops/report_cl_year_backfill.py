"""Export per-contract/field coverage; never treat all weekdays as trade days."""
import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from front_end.paths import MACRO_FACTORS_ROOT,PROJECT_ROOT

FIELDS={'open':'开盘价','high':'最高价','low':'最低价','close':'收盘价','settlement':'结算价'}
MONTHS='FGHJKMNQUVXZ'


def contract_sort(contract):
    return (contract[3:5],MONTHS.index(contract[2]))


def main():
    root=MACRO_FACTORS_ROOT;output=PROJECT_ROOT/'outputs/cl_contract_prices_20261215';output.mkdir(parents=True,exist_ok=True)
    values=defaultdict(lambda:defaultdict(set));official=defaultdict(set);sources=defaultdict(set);universe=set();calendar=set()
    for field in FIELDS:
        folder=root/('wti_'+field);manifest=json.loads((folder/'manifest.json').read_text())
        rows=json.loads(gzip.decompress((folder/manifest['capture']).read_bytes()))['rows']
        for row in rows:
            contract=row.get('dimensions',{}).get('contract','');day=row['period_end']
            if not (contract.startswith('CL') and contract.endswith('.NYMEX') and '2026-01-01'<=day<='2026-12-15'):continue
            universe.add(contract)
            if row['value'] is None:continue
            values[contract][field].add(day);sources[(contract,field)].add(row['source']);calendar.add(day)
            if field=='settlement' and (row.get('official_exchange_original') is True or row.get('source')=='CME'):
                official[contract].add(day)
    from front_end.oil_gap_supplements import bundle
    expiries={}
    for row in bundle()['rows']:
        if (row.get('source')=='CrudeOilPrice secondary expiry calendar' or (row.get('expiry_evidence') or {}).get('source',{}).get('url')=='https://crudeoilprice.org/oil-futures-expiry-calendar/') and row.get('last_trading_date'):
            expiries[row['contract']]=row['last_trading_date']
    calendar_path=root/'_metadata/source_archives/oil_supplements/extensions/20261209_opening_table/secondary_wti_expiry_calendar.json'
    if calendar_path.exists():
        import hashlib
        reference=json.loads(calendar_path.read_text());evidence=reference['source']
        if hashlib.sha256(Path(evidence['path']).read_bytes()).hexdigest()!=evidence['sha256']:
            raise ValueError('expiry_reference_hash_mismatch')
        expiries.update(reference['contracts'])
    contracts=sorted(universe,key=contract_sort);calendar=sorted(calendar)
    details=[];table=[]
    for contract in contracts:
        end=min('2026-12-11',expiries.get(contract,'2026-12-11'))
        expected=[day for day in calendar if day<=end]
        item=dict(contract=contract,delivery_month='20'+contract[3:5]+'-'+str(MONTHS.index(contract[2])+1).zfill(2),
            reference_days=len(expected),expiry_reference=expiries.get(contract),fields={})
        for field,label in FIELDS.items():
            present=sorted(values[contract][field]);missing=sorted(set(expected)-set(present))
            reason=[]
            if field in {'open','high','low'} and missing:
                reason.append('供应商未返回该字段；部分远月成交不活跃，不能据空值断言当日无成交')
            if missing:reason.append('月合约面板最多100项，部分月份被省略；独立查询亦有空结果；上市前日期尚未逐一确证')
            if contract in {'CLX26.NYMEX','CLZ26.NYMEX'} and field=='settlement':
                reason=['具名月份独立查询为空；本次只取得逐日明确标注其为实际主力合约时的结算，主力期外仍缺']
            if field=='settlement' and not official[contract]:reason.append('尚无该合约的CME原始结算文件；供应商结算不标为交易所原始记录')
            metadata=dict(available_days=len(present),first=present[0] if present else None,last=present[-1] if present else None,
                missing_reference_days=len(missing),missing_dates=missing,sources=sorted(sources[(contract,field)]))
            item['fields'][field]=metadata
            details.append(dict(合约=contract,交割月份=item['delivery_month'],价格字段=label,因子='wti_'+field,
                有值日期数=len(present),首个有值日=metadata['first'] or '',最后有值日=metadata['last'] or '',
                参考交易日数=len(expected),参考日内未取得日期数=len(missing),未取得日期=';'.join(missing),
                其他未取得日期='2026-12-14;2026-12-15' if end=='2026-12-11' else '合约到期后不要求继续报价',
                原因='；'.join(reason) if reason else '参考交易日内已取得',
                来源=';'.join(metadata['sources']),CME原始结算日期数=len(official[contract]) if field=='settlement' else ''))
        table.append(item)
    with (output/'逐合约逐字段缺口.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(details[0]));writer.writeheader();writer.writerows(details)
    totals={field:sum(len(values[c][field]) for c in contracts) for field in FIELDS}
    new=json.loads((root/'_metadata/source_archives/oil_supplements/extensions/cl-year-20261215/installation-receipt.json').read_text())
    report=dict(as_of='2026-12-15',requested_start='2026-01-01',requested_end='2026-12-15',
        latest_source_trade_date='2026-12-11',reference_trade_dates=calendar,contract_count=len(contracts),
        unique_contract_days=totals,new_batch={k:new[k] for k in ['rows','contracts','days','populated_fields','publication_registration']},contracts=table)
    (output/'coverage.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    text=['# CL 合约价格回补及剩余缺口（2026-12-15）','',
        f'请求范围：2026-01-01 至 2026-12-15；本次来源最新交易日为 2026-12-11。现有库共 {len(contracts)} 个具名 CL 合约。',
        '本次新增 23,910 条来源级合约日记录、63,020 个非空价格字段；含 NeoData 23,843 条和 CME 官方日报 67 条。旧快照及原有主连、Yahoo、CME、二手报道均保留。',
        '','| 字段 | 因子 | 全库合约×日期去重后有值数量 |','|---|---|---:|']
    text += [f'| {label} | `{field if field.startswith("wti_") else "wti_"+field}` | {totals[field]:,} |' for field,label in FIELDS.items()]
    text += ['', '注意：不同来源同一合约同一天只计一次；结算与收盘分别计数，不能互相替代。以下数量包括之前已有数据。',
        '', '## 剩余缺口与原因','',
        '| 范围 | 尚缺什么 | 已核实的原因与边界 |','|---|---|---|',
        '| 12月14—15日 | 新日线 | 本次 NeoData 尚未返回；15日纽约交易时段尚未完成，不能以即时价当日终价格。 |',
        '| CLX26、CLZ26 | 主力期以外的全年结算；部分尾段 OHLC | 独立月合约调用为空。仅将未复权主连中明确的实际合约逐日归属；Yahoo 归档停在10月8日。 |',
        '| 远月合约 | 开、高、低，或部分日期全部价格 | 面板单日最多100项，远月常省略；有些返回行开高低为空。空值无法证明没有成交，未推算补值。 |',
        '| CME原始全年数据 | 大部分日期的交易所原始结算 | 公开历史结算接口实测403；历史原始资料通过CME DataMine提供，当前无完整授权历史文件。供应商结算保持非交易所原始标记。 |',
        '| FinDesk补查 | CLZ26结算和OHLC | 普通history及官方0.8.102原生ffd_futures_market_data均返回400 DATA_UPSTREAM_ERROR。原生工具的字段和options也已复核；此错误不足以区分代码/字段支持与覆盖，不能宣称整个CL品种无权限或无数据。 |',
        '', '## 统计口径','',
        '- 日历参考集是本次实际返回的238个CL价格交易日，不按所有自然日计算缺失。周末及未返回的节假日不制造价格。',
        '- 对已有二手到期日参考的2026合约，参考期止于到期日；到期后不算缺失。远月上市日未逐一确证，“未取得”不等同于交易所本就有数据。',
        '- 逐字段缺失的具体日期见同目录 CSV 的“未取得日期”列，12月14—15日另列；未以邻日、现货、其他月份或主连整段替代。',
        '- NeoData按既有v7规则用纽约源日期日末推定发布时间；CME FINAL日报按下一工作日的芝加哥日期日末推定。历史首发版本与精确发布时间仍未认证，MCP继续执行截止时间审核。',
        '- CME高低栏中的B/A分别是买价/卖价，未作为成交最高/最低写入；该日报无收盘列。',
        '', '## 逐合约覆盖','',
        '各价格列为有值的不同日期数。详细首尾日期、所有未取得日期、来源与原因见CSV。',
        '', '| 合约 | 月份 | 开 | 高 | 低 | 收 | 结算 | CME原始结算天数 |','|---|---|---:|---:|---:|---:|---:|---:|']
    text += ['| '+ ' | '.join([c['contract'],c['delivery_month'],*[str(c['fields'][f]['available_days']) for f in FIELDS],str(len(official[c['contract']]))])+' |' for c in table]
    text += ['', '## 来源与调用','',
        '- NeoData：`get_futures_quote_entry(codes="CL.NYM", contract_kind="真实", kline_type="day", start_date=单日, end_date=同日)`；核对 `contract_list[].trade_date`，保留逐行真实月份代码。',
        '- [CME 12月11日 FINAL官方日报](https://www.cmegroup.com/daily_bulletin/current/Section61_Energy_Futures_Products.pdf)；保存了当次读取的文本证据，动态链接将随日期更新。',
        '- [CME日报发布时刻说明](https://www.cmegroup.com/market-data/daily-bulletin.html)；[历史结算访问说明](https://www.cmegroup.com/articles/faqs/access-to-cme-group-settlement-data-faq.html)。',
        '- MCP：分别请求 `wti_open / wti_high / wti_low / wti_close / wti_settlement`，读取 `observation.dimensions.contract` 和 `delivery_month`；区间结果跨多合约，须按目标月份选取并分页。',
        '- 现有长连接如仍使用更新前的Python模块，需要重新连接MCP；磁盘stdio入口与工作台HTTP网关均已更新。', '']
    (output/'回补报告.md').write_text('\n'.join(text))
    print(json.dumps(dict(contracts=len(contracts),totals=totals,report=str(output/'回补报告.md')),ensure_ascii=False))
    return report


if __name__=='__main__':main()
