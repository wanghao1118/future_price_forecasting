"""NYMEX WTI monthly futures. The listing calendar is independent of price coverage."""
import csv
from datetime import date, timedelta
from pathlib import Path
import re

CALENDAR_FILE = Path(__file__).with_name('factors') / 'cl_calendar.csv'
MONTHS = 'FGHJKMNQUVXZ'
FACTORS = frozenset({
    'wti_open', 'wti_high', 'wti_low', 'wti_close', 'wti_settlement',
    'wti_volume', 'wti_volume_rank_all_months', 'wti_last_trading_date',
    'oil_wti_monthly_market', 'oil_wti_selection_panel',
})
# 2026 exchange trade dates that have no regular NYMEX CL daily settlement.
# This is not a holiday calendar for intraday trading or other commodities.
NO_SETTLEMENT = frozenset('2026-' + md for md in (
    '01-01', '01-19', '02-16', '04-03', '05-25', '06-19', '07-03', '09-07', '11-26', '12-25'))
RULE = ('WTI 分月行情用 contract 指定 CL 合约（如 CLZ26），按交易日取挂牌首日至最后交易日的交集，含两端。'
        '非主力月份也可查。区间外或非结算日不计缺口；区间内未取到不等于不存在。'
        '按月筛选后再分页。结算用 wti_settlement，核对来源及发布时间，不用收盘价、主连或其他月份替代。')


def _calendar():
    result = {}
    with CALENDAR_FILE.open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            code = r['contract']
            first, last = (date.fromisoformat(r[k]) for k in ('first_trade', 'last_trade'))
            if code in result or not re.fullmatch('CL[' + MONTHS + '][0-9]{2}', code):
                raise ValueError('invalid_cl_contract_code')
            delivery = date(2000 + int(code[3:]), MONTHS.index(code[2])+1, 1)
            if first >= last or not 1 <= (delivery - last).days <= 31:
                raise ValueError('invalid_cl_calendar')
            result[code] = r
    return result


CALENDAR = _calendar()


def trading_date(day, settlement=True):
    return date.fromisoformat(day).weekday() < 5 and (not settlement or day not in NO_SETTLEMENT)


def legacy_code(identifier):
    match = re.fullmatch(r'(CL[A-Z][0-9]{2})\.NYMEX_settlements', identifier)
    return match[1] if match else None


def bind(identifier, request, arguments):
    """Normalize an explicit or legacy month. Do not widen the validated host interval."""
    fixed = legacy_code(identifier)
    if 'contract' not in arguments and not fixed:
        return None
    if not fixed and identifier not in FACTORS:
        raise ValueError('contract_not_supported_for_factor')
    value = arguments.get('contract', fixed)
    if not isinstance(value, str) or not value.isascii():
        raise ValueError('invalid_cl_contract')
    code = value.strip().upper().removesuffix('.NYMEX')
    if code not in CALENDAR:
        raise ValueError('unknown_cl_contract')
    if fixed and fixed != code:
        raise ValueError('cl_contract_mismatch')
    request['contract'] = code + '.NYMEX'
    info = CALENDAR[code]
    start = max(info['first_trade'], request['start_date'])
    end = min(info['last_trade'], request['end_date'])
    gate = dict(info, effective_start=None, effective_end=None)
    if start > end:
        gate['reason'] = 'before_first_trade' if end < info['first_trade'] else 'after_last_trade'
    else:
        settlement = bool(fixed) or identifier == 'wti_settlement'
        left, right = date.fromisoformat(start), date.fromisoformat(end)
        while left <= right and not trading_date(left.isoformat(), settlement):
            left += timedelta(days=1)
        while right >= left and not trading_date(right.isoformat(), settlement):
            right -= timedelta(days=1)
        if left > right:
            gate['reason'] = 'no_cl_trade_date'
        else:
            gate.update(effective_start=left.isoformat(), effective_end=right.isoformat())
    return gate


def eligible(identifier, request, row):
    """Apply even to multi-month requests, before pagination and model review."""
    fixed = legacy_code(identifier)
    if identifier not in FACTORS and not fixed:
        return True
    contract = row.get('dimensions', {}).get('contract') or row.get('contract')
    if request.get('contract') and contract != request['contract']:
        return False
    if contract in (None, 'CL.NYM'):
        return not fixed and not request.get('contract')
    if not isinstance(contract, str):
        return False
    info = CALENDAR.get(contract.removesuffix('.NYMEX'))
    day = row['period_end']
    return bool(info and info['first_trade'] <= day <= info['last_trade']
                and trading_date(day, bool(fixed) or identifier == 'wti_settlement'))
