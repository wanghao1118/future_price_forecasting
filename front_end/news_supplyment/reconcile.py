"""Review observed multi-source coverage without creating unsupported oil totals."""
from datetime import datetime
from decimal import Decimal
import json
from pathlib import Path
from front_end.paths import OPS_RUNTIME_ROOT
REPORT_ROOT = OPS_RUNTIME_ROOT / "source-reports"

from .collect import ROOT, TZ, atomic_json, now, number


def reconcile_origins(parent, children):
    period = parent['period_end']
    available, missing = {}, {}
    for name, records in children.items():
        matching = [row for row in records if row['period_end'] == period]
        if not matching:
            missing[name] = {'latest_period': max((row['period_end'] for row in records), default=None)}
            continue
        if len(matching) != 1 or matching[0]['unit'] != parent['unit']:
            raise ValueError('origin_period_or_unit_ambiguous')
        available[name] = matching[0]
    total = sum((number(row['value']) for row in available.values()), Decimal(0))
    denominator = number(parent['value'])
    return dict(period_end=period, unit=parent['unit'], middle_east_to_japan_total=parent['value'],
        same_period_country_values=available, missing_same_period=missing,
        sum_of_observed_country_components=str(total), unallocated_residual=str(denominator-total),
        observed_components_share_percent=str(total/denominator*100) if denominator else None,
        components_exceed_parent=total>denominator,
        residual_is_qatar_estimate=False, monthly_import_is_weekly_loading=False)


def build_snapshot(root=ROOT):
    root = Path(root)
    manifest = json.loads((root/'latest_manifest.json').read_text())
    def entries(job_id):
        return [(relative,json.loads((root/relative).read_text()))
                for relative in manifest['jobs'].get(job_id,{}).get('files',[])]
    def first(job_id, metric=None):
        return next(((p,d) for p,d in entries(job_id) if metric is None or d['metric']==metric), (None,None))
    def latest(job_id, metric=None):
        path,data = first(job_id,metric)
        if data is None:
            return dict(job=job_id,status='no_successful_capture')
        row = max(data['data']['records'],key=lambda row:row.get('period_end',row.get('trading_day','')))
        return dict(job=job_id,path=path,observation=row,unit=row.get('unit',data['data'].get('unit')),
                    source_observed_at=data['first_observed_at'])
    p,port = first('portwatch_middle_east_tanker_activity')
    _,primary = first('jodi_primary_monthly','middle_east_crude_exports_monthly')
    _,naphtha = first('jodi_naphtha_monthly')
    _,parent = first('japan_naphtha_import_middle_east')
    origins = {}
    for country in ['oman','kuwait','uae','qatar','saudi']:
        _,data = first('japan_naphtha_import_'+country)
        origins[country] = data['data']['records'] if data else []
    reconciliation = reconcile_origins(parent['data']['records'][-1],origins) if parent else None
    return dict(generated_at=now(),frontend=False,news_merge=False,
        source_jobs=len(manifest['jobs']),successful_jobs=sum(x['status']=='ok' for x in manifest['jobs'].values()),
        failures={key:{field:value.get(field) for field in ['status','validation_error','http_status','last_success_at']}
                  for key,value in manifest['jobs'].items() if value['status']!='ok'},
        tanker_activity=dict(path=p,windows=port['data']['windows'],cargo_is_crude_verified=False,
            port_count=port['data']['frozen_port_count']) if port else None,
        national_crude_export_control=primary['data'] if primary else None,
        regional_stock_observations=[latest('eia_weekly','commercial_crude_ex_spr'),latest('sc_port_stocks'),
            latest('japan_commercial_crude_monthly'),latest('europe_commercial_crude_monthly')],
        global_commercial_crude_total_computed=False,
        japan_middle_east_naphtha=reconciliation,
        asian_naphtha_all_origin_imports=naphtha['data'] if naphtha else None,
        strict_weekly_gaps=['Brent-01','Brent-02','SC-05'],
        source_independence_warning='Several channels may reuse the same national statistics. Channel redundancy is not independent evidence; do not double-weight syndicated observations.')


def main():
    snapshot = build_snapshot()
    day = datetime.now(TZ).date().isoformat()
    atomic_json(REPORT_ROOT/f'多渠道补充评估_{day}.json',snapshot)
    n = snapshot['japan_middle_east_naphtha']
    text = [f'# 三类缺口的多渠道补充评估（{day}）','',
        '三类均已找到并保存可持续更新的辅助观测，但尚未取得符合原始精确口径的完整周度序列。已继续保持独立目录，不接入前端或新闻库。',
        '',f'当前共 {snapshot["source_jobs"]} 个采集任务，最近状态 {snapshot["successful_jobs"]} 个成功。逐源失败原因见 JSON 和 latest_manifest.json。',
        '', '## 中东实际原油装船','',
        '- IMF PortWatch：冻结8个国家的68个港口样本，含延布和富查伊拉；取日度油轮估算出口吨数及靠港活动，并核对连续两个7日窗口。',
        '- JODI：取得各国原油月度出口作为滞后校验。本次截至2026年9月；固定8国中只有沙特、科威特有该月数值，其余国家缺报不记零。',
        '- Kpler公开简报：辅助核对部分实际国家货流和绕行事件。',
        '- 仍缺：油轮的具体货种、每船实装量、完整目的地及未被AIS观察的货流；港口估算包含其他液货和可能的转运重复，不能当纯原油桶/日。',
        '', '| PortWatch统计窗口 | 油轮估算出口吨数 | 港口日记录完整度 |','|---|---:|---|']
    if snapshot['tanker_activity']:
        for window in snapshot['tanker_activity']['windows']:
            text.append(f'| {window["period_start"]}至{window["period_end"]} | {window["observed_tanker_export_tonnes"]} | {window["observed_port_days"]}/{window["expected_port_days"]} |')
    text += ['', '记录完整度只衡量选定港口的日期记录齐全程度，不表示覆盖了中东全部原油出口。',
        '', '## 全球陆上商业原油库存','',
        '已组成多区域观察集合：美国EIA商业原油周度库存、中国港口商业原油周度库存、日本和欧洲含挪威的OPEC商业原油月度序列，以及JODI各国月末总库存作口径检查。',
        '', '| 观察区域/边界 | 最近统计期 | 数值 | 单位 |','|---|---|---:|---|']
    for stock in snapshot['regional_stock_observations']:
        row = stock.get('observation',{})
        text.append(f'| {stock["job"]} | {row.get("period_end","尚无有效数据")} | {row.get("value","")} | {stock.get("unit","")} |')
    text += ['', '不把这些序列直接加成全球总量：统计日不齐、地域样本不全，中国港口不是中国全部陆上库存，JODI总库存还包含政府等储备组织库存。吨与桶也不作无依据换算。',
        '', '## 中东至亚洲石脑油装船','',
        '- 已取得日本自中东进口石脑油的月度母项和若干来源国子项（PAJ资料，经现有NeoData渠道）。',
        '- 已取得JODI日本、韩国、新加坡、台湾等进口国的石脑油月度进口量；这是全部来源，不能全部算为中东货物。',
        '- 港口油轮活动和供应商航线简报只作旁证，不能识别每条船装的是石脑油。']
    if n:
        text += ['',f'同月核对：{n["period_end"]} 日本自中东进口母项 **{n["middle_east_to_japan_total"]} {n["unit"]}**。',
            f'同月可获取的来源国子项合计 {n["sum_of_observed_country_components"]}，占母项约 {number(n["observed_components_share_percent"]):.1f}%；未分配差额 {n["unallocated_residual"]}。',
            '沙特序列最新仍为8月，卡塔尔当前没有返回数值，因此不把旧月份前推，也不把差额直接认定为卡塔尔。',
            '', '进口月份对应到货/统计清关，不对应离港周；日本也不代表整个亚洲。仍需逐船货种、装船日期及目的地配对，才能补齐原要求。']
    text += ['', '## 更新与追溯','',
        '新增PortWatch、JODI和月度指标每天检查；原周度指标按小时检查，公开简报每6小时检查。所有捕获保留来源、统计期、原始响应哈希和首次观察时间；报告本身是本次评估快照，可用 `python3 -m front_end.news_supplyment.reconcile` 重新生成。',
        '', '多渠道中可能存在同一国家统计被多次转引。来源数量不等于独立样本数量，不将重复转引累加为更高置信度。',
        '', '## 可核验的来源','',
        '- [IMF PortWatch方法说明](https://portwatch.imf.org/pages/data-and-methodology)，[世界银行官方API使用示例](https://worldbank.github.io/alternative-data-for-crisis/notebooks/disruptions-business-trade/port-calls-trends-monitor.html)。',
        '- [JODI官方数据下载](https://www.jodidata.org/oil/database/data-downloads.aspx)，[产品与流量定义](https://www.jodidata.org/oil/support/user-guide/data-available-in-the-jodi-oil-world-database.aspx)。',
        '- [PAJ统计入口](https://stats.paj.gr.jp/en/index)，数值通道为现有NeoData精确指标。',
        '- [IEA库存口径说明](https://www.iea.org/articles/oil-market-report-glossary)：用于区分地域、行业与政府库存，不将月报当周报。',
        '', '三个原始核心需求在覆盖矩阵中继续保留未完整覆盖状态；新增数据用于补充观察和交叉核验。']
    (REPORT_ROOT/f'多渠道补充评估_{day}.md').write_text('\n'.join(text)+'\n')
    print(json.dumps(dict(source_jobs=snapshot['source_jobs'],successful_jobs=snapshot['successful_jobs'],
                          strict_weekly_gaps=snapshot['strict_weekly_gaps']),ensure_ascii=False))


if __name__ == '__main__':
    main()
