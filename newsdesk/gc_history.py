"""Auditable same-month GC volatility history for frozen continuous BMKs.

Contract mapping uses the already-known input bar, never the target label.
Archived prices are not claimed to be point-in-time vendor revisions. Their
availability estimates use the exchange close plus a conservative buffer.
"""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import math
import re
from statistics import stdev

from newsdesk.benchmark import _digest
from newsdesk.continuous_market import parse_eastmoney_gold_daily, normalize_gc_trade_dates
from newsdesk.trading_sessions import continuous_daily_session, confirmed_no_separate_trade_date

POLICY = 'gc-same-month-20-before-cutoff-v1'
AVAILABILITY_POLICY = 'exchange-session-close-plus-30m-estimate-not-vendor-publication'
MONTHS = 'FGHJKMNQUVXZ'
PRICE_KEYS = ('open','high','low','close')


def _instant(value):
    stamp = datetime.fromisoformat(value.replace('Z','+00:00'))
    if stamp.tzinfo is None:
        raise ValueError('GC历史时间必须包含时区')
    return stamp.astimezone(timezone.utc)


def _stamp(value):
    return value.isoformat(timespec='seconds').replace('+00:00','Z')


def validate_history(question, known, cutoff):
    code = known.get('volatility_contract_code','')
    if not re.fullmatch(r'GC[FGHJKMNQUVXZ]\d{2}',code) or known.get('history_policy') != POLICY:
        raise ValueError('GC波动历史缺少已核验的具体月份合约和策略')
    history = known.get('history')
    if not isinstance(history,list) or len(history) != 20:
        raise ValueError('GC每题必须冻结20个同月历史样本')
    days=[]
    for row in history:
        day=row.get('date','')
        if (not re.fullmatch(r'\d{4}-\d{2}-\d{2}',day) or day >= question['target_date']
                or day > question['input_date'] or row.get('contract_code') != code):
            raise ValueError('GC历史混入未来日期或其他月份合约')
        if (row.get('availability_policy') != AVAILABILITY_POLICY
                or _instant(row['available_at']) >= _instant(cutoff)):
            raise ValueError('GC历史样本尚未在截止点前完成')
        session=continuous_daily_session(dict(familyId='GC',exchange='COMEX',code=code),day)
        if (not session or session.get('status')!='regular_schedule'
                or _instant(row['available_at'])!=_instant(session['end_utc'])+timedelta(minutes=30)):
            raise ValueError('GC历史可用时间不符合交易所日历')
        if any(isinstance(row.get(key),bool) or not isinstance(row.get(key),(int,float))
               or not math.isfinite(row[key]) or row[key] <= 0 for key in ('open','exit')):
            raise ValueError('GC历史价格无效')
        days.append(day)
    if days != sorted(set(days)):
        raise ValueError('GC历史日期重复或顺序错误')
    if known.get('history_sha256') != _digest(history):
        raise ValueError('GC历史样本哈希校验失败')
    return history


def build_history_payload(dataset, existing, raw, provider_code, source):
    match = re.fullmatch(r'GC(\d{2})([FGHJKMNQUVXZ])',provider_code)
    if not match:
        raise ValueError('GC历史来源必须为具体月份，不能使用主连')
    year,letter=match.groups()
    name='COMEX黄金{}{:02d}'.format(year,MONTHS.index(letter)+1)
    contract_code='GC'+letter+year
    contract=dict(familyId='GC',exchange='COMEX',code=contract_code)
    bars,notes=parse_eastmoney_gold_daily(raw,provider_code,name)
    if notes:
        raise ValueError('GC同月原始日线包含无效记录，先核实来源')
    bars,date_notes=normalize_gc_trade_dates(bars)
    index={bar['trading_date']:bar for bar in bars}
    usable=[]
    for bar in bars:
        session=continuous_daily_session(contract,bar['trading_date'])
        if (session and session.get('status')=='regular_schedule'
                and session.get('calendar_status')=='verified_2026'):
            # This estimate is deliberately labelled, not a fabricated vendor
            # publication timestamp. A sample equal to the cutoff is rejected.
            available=_instant(session['end_utc'])+timedelta(minutes=30)
            usable.append((bar,available))
    payload=deepcopy(existing)
    if payload.get('dataset_sha256') != dataset['manifest']['sha256']:
        raise ValueError('GC宿主参数与冻结题库不匹配')
    checks=[]
    for q in dataset['questions']:
        if q['family']!='GC':
            raise ValueError('GC历史补录只接受GC题目')
        current=index.get(q['input_date'])
        if current is None or any(current[key] != q['current_bar'][key] for key in PRICE_KEYS):
            raise ValueError('GC已知日线不能与具体月份合约对应：'+q['case_id'])
        cutoff=_instant(q['time_windows']['forecast']['start_utc'])-timedelta(minutes=30)
        eligible=[(bar,at) for bar,at in usable if bar['trading_date']<=q['input_date']
                  and bar['trading_date']<q['target_date'] and at<cutoff]
        selected=eligible[-20:]
        if len(selected)!=20:
            raise ValueError('GC同月历史不足20日：'+q['case_id'])
        # A missing weekday inside the selected window cannot be silently
        # replaced by a much older observation. Known combined dates are fine.
        first,last=selected[0][0]['trading_date'],selected[-1][0]['trading_date']
        day=datetime.fromisoformat(first).date()
        observed={bar['trading_date'] for bar,_ in selected}
        while day.isoformat()<=last:
            if (day.weekday()<5 and day.isoformat() not in observed
                    and not confirmed_no_separate_trade_date('GC',day.isoformat())):
                raise ValueError('GC20日历史窗口内有未核实缺口：'+day.isoformat())
            day+=timedelta(days=1)
        history=[dict(date=bar['trading_date'],contract_code=contract_code,open=bar['open'],exit=bar['close'],
                      available_at=_stamp(at),availability_policy=AVAILABILITY_POLICY) for bar,at in selected]
        known=dict(payload['cases'][q['case_id']].get('known',{}))
        known.update(volatility_contract_code=contract_code,history=history,history_policy=POLICY,
            history_sha256=_digest(history),history_source=source['url'],
            history_source_raw_sha256=source['raw_sha256'],
            contract_mapping=dict(policy='exact-match-to-frozen-known-input-ohlc',date=q['input_date'],
                benchmark_code=q['contract_code'],monthly_code=contract_code,provider_code=provider_code,
                price_fields=list(PRICE_KEYS)),
            deviations=list(dict.fromkeys([*known.get('deviations',[]),
                'historical_vendor_revision_asof_unverified',
                'monthly_daily_close_used_for_volatility_instead_of_settlement'])))
        validate_history(q,known,_stamp(cutoff))
        sigma=stdev([row['exit']-row['open'] for row in history])
        if sigma<=0:
            raise ValueError('GC20日价格差波动为零，不能强行开仓')
        entry=payload['cases'][q['case_id']]
        entry.update(known=known,known_at=_stamp(max(at for _,at in selected)))
        entry['sources']=[*entry['sources'],dict(**source,contract_code=contract_code,
            use='same-month-volatility-history',availability_policy=AVAILABILITY_POLICY,
            vendor_revision_asof_verified=False)]
        checks.append(dict(case_id=q['case_id'],input_date=q['input_date'],target_date=q['target_date'],
            contract_code=contract_code,samples=20,history_start=history[0]['date'],history_end=history[-1]['date'],
            available_at=entry['known_at'],cutoff_utc=_stamp(cutoff),stddev=sigma,
            known_ohlc_exact_match=True,history_sha256=known['history_sha256']))
    return payload,dict(policy=POLICY,provider_code=provider_code,contract_code=contract_code,
        raw_bar_count=len(bars),question_count=len(checks),checks=checks,notes=date_notes,
        limitations=['vendor revision timestamps are unavailable; availability is an explicit exchange-close estimate',
                     'monthly daily close substitutes for official settlement'])
