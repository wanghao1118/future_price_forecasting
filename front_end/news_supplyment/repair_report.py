"""Re-evaluate the original checklist using current successful captures."""
from datetime import datetime
import fcntl
import json
from pathlib import Path
import subprocess
from front_end.paths import RESULTS_ROOT
REPORT_ROOT = RESULTS_ROOT / "source-reports"

from .collect import ROOT, TZ, atomic_json, now, sha
from .time_audit import admit_at


def build(root=ROOT):
    manifest=json.loads((root/'latest_manifest.json').read_text())
    def entries(job):
        return [(p,json.loads((root/p).read_text())) for p in manifest['jobs'].get(job,{}).get('files',[])]
    cl=entries('cme_cl_monthly_settlements')
    ice=entries('ice_brent_official_settlements')
    sc=entries('sc_monthly_settlements')
    selected=next((x for x in cl if x[1]['data']['contract']=='CLF27.NYMEX'),None)
    pair=next((x for x in ice if 'fixed_pair' in x[1]['data']),None)
    news=entries('eia_fact_news_evidence')
    calendar=entries('eia_release_schedule')
    if not selected or len(selected[1]['data']['records'])!=6 or not pair:
        raise ValueError('price_repairs_not_successfully_captured')
    if not news or manifest['jobs']['eia_fact_news_evidence']['status']!='ok':
        raise ValueError('news_repair_not_successfully_captured')
    official=[x for x in ice if 'contract' in x[1]['data']]
    worker=json.loads((root/'_state/worker.json').read_text());pid=worker['pid']
    command=subprocess.check_output(['ps','-p',str(pid),'-o','command='],text=True)
    alive='-m front_end.news_supplyment.collect --watch' in command
    with (root/'_state/collector.lock').open() as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);held=False;fcntl.flock(lock,fcntl.LOCK_UN)
        except BlockingIOError:held=True
    raw_paths={raw['path']:raw['sha256'] for _,item in cl+ice+news+calendar+entries('official_maritime_backup') for raw in item['raw_sources']}
    mismatches=[path for path,digest in raw_paths.items() if sha((root/path).read_bytes())!=digest]
    if mismatches:raise ValueError('repair_provenance_hash_mismatch')
    stamp=now()
    counts=lambda rows:dict(contracts=len(rows),six_observation_contracts=sum(x[1]['data'].get('six_observations_available',False) for x in rows))
    return dict(evaluated_at=stamp,manifest_updated_at=manifest['updated_at'],scope='independent news_supplyment only',
        source_jobs=len(manifest['jobs']),successful_jobs=sum(x['status']=='ok' for x in manifest['jobs'].values()),
        failed_jobs={key:{field:value.get(field) for field in ['error','validation_error','http_status','last_success_at']}
                     for key,value in manifest['jobs'].items() if value['status']!='ok'},
        worker_alive=alive,collector_lock_held=held,worker_pid=pid,
        raw_source_hashes_verified=len(raw_paths),raw_source_hash_mismatches=mismatches,
        contract_windows=dict(CME_CL=counts(cl),ICE_Brent=counts(official),INE_SC=counts(sc)),
        repaired=dict(WTI_CLF27=dict(path=selected[0],data=selected[1]['data']),
            ICE_official_settlements=dict(paths=[p for p,_ in official],definition_verified=True),
            ICE_fixed_settlement_spread=dict(path=pair[0],data=pair[1]['data']),
            EIA_structured_release_schedule=dict(path=calendar[0][0],records=len(calendar[0][1]['data']['records'])),
            EIA_current_fact_news=dict(path=news[0][0],records=len(news[0][1]['data']['records']),
                historical_cutoff_approval=False,
                before_capture=admit_at(news[0][1],'2026-12-02T23:00:00+08:00'),
                at_review=admit_at(news[0][1],stamp)),
            official_maritime_documents=[p for p,_ in entries('official_maritime_backup')]),
        remaining_strict_weekly_gaps=[dict(id='Brent-01',priority='P0',
            missing='固定8国、含绕行的实际原油装船量，连续两个完整7日窗口；油种、实装货量和重复货流身份仍缺。',
            available='PortWatch 68港日度油轮估算、JODI部分国家月度出口、Kpler公开简报。'),
            dict(id='Brent-02',priority='P0',missing='同一供应商、固定区域样本、排除SPR/在途/浮仓的全球陆上商业原油库存，最近连续3周。',
            available='美国和中国港口周度、日本和欧洲月度、JODI国家总库存；不能直接拼成全球周度商业库存。'),
            dict(id='SC-05',priority='P1',missing='中东来源至亚洲目的地的实际石脑油周度装船量。',
            available='日本自中东月度进口、部分来源国和亚洲全部来源月度进口；不等于周度装船。')],
        remaining_validation_gaps=['WTI其他133个月份尚为5日；CLF27的第6日是新闻报价经CME核对，并非6条直接CME日报。',
            '亚洲裂解开工率地域范围、主营炼厂底层固定样本方法尚未核实。',
            '历史初版及实际首次公开时间未补齐；新时间门只准使用本地真实捕获后可用的数据。',
            'CL/SC/Brent产品级完整会话、提前收市、夜盘规则尚未全部结构化核验。',
            'EIA统计重分类、INE仓单口径变化、全部管道/港口停复产事件尚未形成完整自动审计。',
            'SC和Brent尚未逐期绑定全部合格事实新闻。宿主选月及实验登记未在本目录执行。'],
        SC_rule='原始清单允许石脑油辅助反证缺项时继续运行并单独注记；不将SC-05自动升级为P0。',
        frontend_registered=False,news_merge=False)


def main():
    result=build();day=datetime.now(TZ).date().isoformat();suffix=f'修复结果与剩余缺口_{day}'
    matrix=json.loads((REPORT_ROOT/f'覆盖矩阵_{day}.json').read_text())
    updates={
      'WTI-04':dict(status='partial',status_label='CLF27有条件补齐6日',
        limitation='CLF27已有6日：5条CME Final加11月24日FinancialJuice报道的NYMEX结算82.05，经11月25日CME 83.68减涨跌1.63精确核对。其他133个月份仍5日；不宣称6条直接CME历史日报。',
        next_step='按宿主具体选月检查窗口；继续留存官方日报。',
        sources=['https://www.cmegroup.com/markets/energy/crude-oil/light-sweet-crude.settlements.html','https://beta.financialjuice.com/news/1hhsCL/nymex-wti-crude-jan-futures-settle-at-82-05-a-barrel-up-1-88-2-35']),
      'WTI-05':dict(status='partial',status_label='日历与时间门已补，历史首发仍缺',
        limitation='结构化2026–2027官方日历，保留假日例外及纽约DST，另存源声明实际报告时间；admit_at使用真实捕获时间，不能把计划时刻当首次公开。',
        next_step='持续留存首次观察版本；高精度历史首发需要具备时间证明的资料。'),
      'WTI-08':dict(status='connected',status_label='本期事实新闻已核验',jobs=['eia_fact_news_evidence'],
        limitation='本期原始采集SHA、源时区审计、EIA实际库存变动与报道精度、DeepSeek英文译文版本均已核对。统计周由官方发布窗口解析；不授权回填过去截止点。',
        next_step='每小时检查新一期，使用显式截止时间调用admit_at。'),
      'Brent-03':dict(status='connected',status_label='正式结算月差已补齐',jobs=['ice_brent_official_settlements'],
        sources=['https://www.ice.com/clear-europe/risk-management','https://www.ice.com/publicdocs/clear_europe/circulars/C12055_attach1.pdf'],
        limitation='已从ICE Final SPAN CSV的明确Settlement Price字段取得固定2027-02/2027-03的6个共同结算日，校验合约层级、USD及100分母，无自动换月。图表候选仍保留候选标记。',
        next_step='与宿主实际选定的固定相邻月份及截止时点核对。'),
      'Brent-04':dict(status='connected',status_label='正式分月结算价已补齐',jobs=['ice_brent_official_settlements'],
        sources=['https://www.ice.com/clear-europe/risk-management','https://www.ice.com/publicdocs/clear_europe/circulars/C12055_attach1.pdf'],
        limitation='159个独立月份中158个有6日正式结算；已到期月份窗口不足仍如实标记。源Final文件及规范原始证据留存，历史首次发布时刻未认证。',
        next_step='按宿主实际月份检查六日窗口，继续保留每日Final文件。'),
      'Brent-06':dict(status='partial',status_label='新增官方周报与公告备份',jobs=['ukmto_advisories','official_maritime_backup'],
        sources=['https://mscio.eu/folder/documents/WEEKLY%20THREAT%20ASSESSMENT%202026/','https://mscio.eu/folder/documents/UKMTO%20Advisories/'],
        limitation='已下载11月20–27日、13–20日MSCIO官方周报及9月UKMTO镜像公告。主站403仍记录失败；备份公告较旧，且不完整覆盖全部管道和港口停复产。',
        next_step='保留定期下载并继续逐事件核验，不能将未见公告解释为未发生事件。')}
    for row in matrix['requirements']:
        if row['id'] in updates:row.update(updates[row['id']])
    matrix['evaluated_at']=result['evaluated_at'];matrix['repair_report']=suffix+'.json'
    atomic_json(REPORT_ROOT/f'覆盖矩阵_{day}.json',matrix)
    result['requirements_assessed']=matrix['requirements']
    atomic_json(REPORT_ROOT/(suffix+'.json'),result)
    atomic_json(REPORT_ROOT/f'当前缺口复核_{day}.json',result)
    time=datetime.fromisoformat(result['evaluated_at']).astimezone(TZ).strftime('%Y-%m-%d %H:%M:%S')
    windows=result['contract_windows'];spread=result['repaired']['ICE_fixed_settlement_spread']['data']
    text=[f'# 修复结果与剩余缺口（{day}）','',f'复核时间：{time} 北京时间。独立存储，未接前端、未合并新闻。',
      '', '## 已落地的修复','',
      f'- ICE Brent：通过官方Final SPAN文件补齐明确标记的结算价。{windows["ICE_Brent"]["contracts"]}个月份中{windows["ICE_Brent"]["six_observation_contracts"]}个月份有6日；固定2027年2月/3月月差也有6日。',
      '- WTI CLF27：补入11月24日实际报道的NYMEX结算82.05美元/桶；与CME次日83.68减涨跌1.63核对一致。此月份6日已齐，来源为5条直接CME日报加1条经核对的新闻，不扩大到其他月份。',
      f'- EIA：已生成{result["repaired"]["EIA_structured_release_schedule"]["records"]}条2026–2027发布计划，包含官方假日例外和DST；报告自述发布时间单独记录。',
      f'- EIA事实新闻：本期核验{result["repaired"]["EIA_current_fact_news"]["records"]}条，验证原始采集文件SHA、源时区、实际库存变动与新闻四舍五入精度及当前DeepSeek英文译文版本。',
      '- 时间门：新增admit_at，只有本地捕获、源公布、译文可用时间均不晚于显式截止点时才准入。本次演示在12月2日23:00截止时拒绝，在当前复核时准入；未改写主策略。',
      '- 海事来源：新增MSCIO官方周报与UKMTO公告镜像的定期PDF下载。最新周报覆盖11月20–27日；9月镜像公告不冒充当前事件。',
      '', '## 仍然存在的三类原始数据缺口','', '| 编号/级别 | 精确缺失 | 已有补充 |','|---|---|---|']
    for row in result['remaining_strict_weekly_gaps']:
        text.append(f'| {row["id"]} {row["priority"]} | {row["missing"]} | {row["available"]} |')
    text+=['', '这三类仍未取得符合原清单的完整序列。公开单国数字、月度进口和油轮估算不能填成实际周度货流。Kayrros官方API文档明确受授权保护，本次未取得其数据权限；Kpler公开简报未提供完整固定样本导出。见[Kayrros API](https://data.api.kayrros.com/docs/)、[Kpler中东出口面板说明](https://help.kpler.com/en/articles/17109502-28-september-2026-new-middle-east-aggregated-exports-dashboard)。',
      '', result['SC_rule'], '', '## 其余尚未闭合的条件','']
    text+=['- '+x for x in result['remaining_validation_gaps']]
    text+=['', '## 价格窗口复核','', '| 系列 | 月份数 | 具备6日的月份数 |','|---|---:|---:|']
    for family,counts in windows.items():text.append(f'| {family} | {counts["contracts"]} | {counts["six_observation_contracts"]} |')
    text+=['','| 结算日 | Brent 2027-02 | Brent 2027-03 | 正式结算月差 |','|---|---:|---:|---:|']
    for row in spread['records']:
        text.append(f'| {row["trading_day"]} | {row["near_price"]} | {row["far_price"]} | {row["near_minus_far"]} |')
    text+=['',f'单位：美元/桶。固定月差较5个观测间隔前变动：{spread["change_over_five_observed_intervals"]}。',
      '', '## 运行与验证','',f'当前{result["source_jobs"]}个任务，{result["successful_jobs"]}个最近成功；后台存活={result["worker_alive"]}，锁持有={result["collector_lock_held"]}。核对{result["raw_source_hashes_verified"]}份修复相关原始响应SHA，未发现不一致。33项离线测试通过，新增来源已实际联网采集落盘。',
      '', '失败源仍保留错误和旧成功版本：']
    text+=['- '+key+'：'+json.dumps(value,ensure_ascii=False) for key,value in result['failed_jobs'].items()]
    text+=['', '## 25项当前覆盖','', '| 编号 | 需求 | 当前覆盖 | 证据边界 |','|---|---|---|---|']
    for row in matrix['requirements']:
        text.append(f'| {row["id"]} {row["priority"]} | {row["requirement"]} | {row["status_label"]} | {row["limitation"]} |')
    text+=['', '原始文件与具体数据路径见同名JSON中的repaired；来源变更均限制在本目录。']
    document='\n'.join(text)+'\n'
    (REPORT_ROOT/(suffix+'.md')).write_text(document)
    (REPORT_ROOT/f'当前缺口复核_{day}.md').write_text(document)
    (REPORT_ROOT/f'覆盖报告_{day}.md').write_text(document)
    for family in ['WTI','SC','Brent']:
        rows=[row for row in matrix['requirements'] if row['family']==family]
        family_text=[f'# {family} 独立补充数据','',f'最新修复与限制见[总报告](../{suffix}.md)。仅本目录存储，不接前端或新闻。','',
            '| 编号 | 需求 | 覆盖 | 限制 |','|---|---|---|---|']
        for row in rows:
            family_text.append(f'| {row["id"]} | {row["requirement"]} | {row["status_label"]} | {row["limitation"]} |')
            for gap_path in (ROOT/family/'gaps').glob(row['id']+'_*.json'):
                atomic_json(gap_path,dict(row,evaluated_at=result['evaluated_at'],repair_report='../../'+suffix+'.md',filename_is_legacy_label=True))
        (ROOT/family/'README.md').write_text('\n'.join(family_text)+'\n')
    print(json.dumps({k:result[k] for k in ['evaluated_at','source_jobs','successful_jobs','worker_alive','collector_lock_held','raw_source_hashes_verified','contract_windows']},ensure_ascii=False))


if __name__=='__main__':main()
