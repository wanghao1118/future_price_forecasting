"""Archive CL Final tables from the project's CME collector. No vendor fallback.

python3 -m front_end.news_supplyment.cl_official
A dated inbox can also supply the project's previously captured CME responses.
Each response is checked before publication. No estimates are made for prices.
"""
import argparse
from collections import defaultdict
import csv
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path
import tempfile
from urllib.error import HTTPError
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

from front_end.indicator_archive import write_json, digest
from front_end.paths import OIL_ROOT, MACRO_FACTORS_ROOT, PROJECT_ROOT
from front_end.oil_gap_supplements import ROOT, _append_capture, SPECS
from mcp.macro_factors_search.cl_calendar import CALENDAR, MONTHS, trading_date
from .collect import http, parse_cme_settlements
from .backfill_cl_year import register_publications
from .backfill_oil_gaps import save_dataset

ARCHIVE = ROOT / 'extensions' / 'cme-cl-official'
REPORTS = PROJECT_ROOT / 'outputs' / 'cl_official'
DATASET = 'oil_wti_monthly_market'
LABEL = 'CME Group NYMEX CL Final'
CHICAGO = ZoneInfo('America/Chicago')
RULE = 'CME Final: conservatively imputed at the end of the following settlement day in Chicago. First publication not independently timed.'
URL = 'https://www.cmegroup.com/CmeWS/mvc/Settlements/Futures/Settlements/425/FUT?'
START = date(2026, 1, 1)


def sessions(start, stop):
    while start <= stop:
        if trading_date(start.isoformat()):
            yield start
        start += timedelta(days=1)


def listed(day):
    key = day.isoformat()
    return {c+'.NYMEX' for c, rec in CALENDAR.items() if rec['first_trade'] <= key <= rec['last_trade']}


def url(day):
    return URL + urlencode(dict(tradeDate=day.strftime('%m/%d/%Y'), pageSize=500))


def parse(raw, day):
    if not trading_date(day.isoformat()) or day < START:
        raise ValueError('not_a_cl_session')
    response = json.loads(raw)
    rows = parse_cme_settlements(response, day)
    if not rows:
        return {}
    if set(rows) != listed(day):
        raise ValueError('check_incomplete_table_or_changed_listing_calendar')
    for row in rows.values():
        amount = Decimal(row['settlement'])
        if amount != amount.quantize(Decimal('.01')):
            raise ValueError('settlement_precision')
    return rows


def clock(day):
    release = next(sessions(day+timedelta(days=1), day+timedelta(days=14)))
    local = datetime.combine(release, datetime.max.time().replace(microsecond=0), CHICAGO)
    point = local.astimezone(ZoneInfo('Asia/Shanghai'))
    return dict(published_at=point.isoformat(), published_at_is_imputed=True, published_at_estimated=True,
                published_at_is_sentinel=False, publication_policy_version=7,
                publication_time_kind='source_date_end_of_day_imputation', publication_date=point.date().isoformat(),
                publication_time=point.strftime('%H:%M:%S'), publication_timezone='Asia/Shanghai',
                publication_utc_offset='+08:00', publication_clock_date=point.date().isoformat(),
                publication_time_day_offset=0, publication_source_clock=dict(date=release.isoformat(),
                clock_date=release.isoformat(), time='23:59:59', timezone='America/Chicago',
                source_local_datetime=local.isoformat(), timezone_attribution_estimated=False,
                timezone_resolution_profile=RULE))


def keep(raw, day, storage):
    """Retain empty responses too. Never overwrite a prior version."""
    sha = hashlib.sha256(raw).hexdigest()
    path = storage/'raw'/day.isoformat()/(sha+'.json')
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
            f.write(raw)
        os.replace(f.name, path)
    if path.read_bytes() != raw:
        raise ValueError('archive_digest_mismatch')
    return dict(path=str(path.resolve()), sha256=sha, source_url=url(day))


def get_final(day, raw, storage):
    ref = keep(raw, day, storage)
    rows = parse(raw, day)
    if not rows:
        return None
    return dict(day=day.isoformat(), reference=ref, count=len(rows),
                values_hash=digest({k:v['settlement'] for k,v in rows.items()}),
                archived_at=datetime.now(timezone.utc).isoformat())


def read(table):
    ref = table['reference']
    raw = Path(ref['path']).read_bytes()
    day = date.fromisoformat(table['day'])
    if hashlib.sha256(raw).hexdigest() != ref['sha256'] or ref['source_url'] != url(day):
        raise ValueError('damaged_cme_evidence')
    return parse(raw, day)


def original_files():
    for path in sorted((OIL_ROOT/'WTI/raw').glob('CME_*.json')):
        data = json.loads(path.read_bytes())
        if data.get('dsHeader') == 'Crude Oil Future' and data.get('reportType') == 'Final':
            yield datetime.strptime(data['tradeDate'], '%m/%d/%Y').date(), path
    # Only the CME Final downloads in the original CL import, not any vendor rows.
    receipt = ROOT/'extensions/cl-settlements-20261216/installation-receipt.json'
    if receipt.exists():
        capture = ROOT/json.loads(receipt.read_bytes())['capture']['file']
        for ref in json.loads(capture.read_bytes())['lineage']:
            if ref['source_url'].startswith(URL):
                path = Path(ref['path'])
                if hashlib.sha256(path.read_bytes()).hexdigest() != ref['sha256']:
                    raise ValueError('legacy_source_hash_mismatch')
                yield datetime.strptime(json.loads(path.read_bytes())['tradeDate'], '%m/%d/%Y').date(), path


def collect(stop, inbox=None, bootstrap=False, fetch=True):
    index = ARCHIVE/'index.json'
    tables = json.loads(index.read_bytes()) if index.exists() else {}
    errors, empty = {}, set()

    def ingest(day, raw):
        key = day.isoformat()
        table = get_final(day, raw, ARCHIVE)
        if not table:
            if key not in tables:
                empty.add(key)
            return
        if key in tables and tables[key]['values_hash'] != table['values_hash']:
            raise ValueError('conflicting_final_check_revision')
        tables.setdefault(key, table)
        empty.discard(key)

    if bootstrap:
        for day, path in original_files():
            if day <= stop:
                ingest(day, path.read_bytes())
    if inbox:
        for path in sorted(inbox.glob('????-??-??.json')):
            day = date.fromisoformat(path.stem)
            if day <= stop:
                try:
                    ingest(day, path.read_bytes())
                except (ValueError, KeyError) as exc:
                    errors[path.stem] = str(exc)[:140]
    if fetch:
        # A gap in service should be retried, not silently dropped by a six-row view.
        for day in reversed(list(sessions(max(START, stop-timedelta(days=13)), stop))):
            if day.isoformat() in tables:
                continue
            try:
                ingest(day, http(url(day), 'json')['body'])
            except HTTPError as exc:
                errors[day.isoformat()] = 'HTTP '+str(exc.code)
                if exc.code in (401,403,429):
                    break
            except Exception as exc:
                errors[day.isoformat()] = type(exc).__name__ + ' ' + str(exc)[:120]
    write_json(index, tables)
    return tables, errors, sorted(empty)


def snapshot():
    folder = MACRO_FACTORS_ROOT/'wti_settlement'
    manifest = json.loads((folder/'manifest.json').read_bytes())
    raw = gzip.decompress((folder/manifest['capture']).read_bytes())
    if hashlib.sha256(raw).hexdigest() != manifest['sha256']:
        raise ValueError('factor_hash_mismatch')
    # Old values are counted only to quantify net changes. They cannot supply an import price.
    ready, prior = defaultdict(set), set()
    for row in json.loads(raw)['rows']:
        if row['value'] is None or row.get('provisional'):
            continue
        key = row['period_end'], row['dimensions']['contract']
        prior.add(key)
        if (row['source'] in ('CME', LABEL) and not str(row.get('record_origin')).startswith('FinancialJuice')
                and row.get('published_at') and not row.get('published_at_is_sentinel')):
            ready[key].add(Decimal(str(row['value'])))
    return ready, prior


def additions(tables, ready):
    rows, refs = [], []
    for ds, table in sorted(tables.items()):
        reference = table['reference']
        label = clock(date.fromisoformat(ds))
        for code, rec in read(table).items():
            value = rec['settlement']
            present = ready.get((ds,code))
            if present:
                if present != {Decimal(value)}:
                    raise ValueError('conflicting_cme_value:'+ds+':'+code)
                continue
            if reference not in refs:
                refs.append(reference)
            rows.append(dict(date=ds, contract=code, delivery_month=rec['delivery_month'], value=value,
                settlement=value, price_field='settle', factor_fields=['settlement'],
                field_units={'settlement':'USD/barrel'}, missing_fields=[], provisional=False,
                record_origin='CME 425 FUT Final, settle column. Update label: '+str(rec['source_update_time']),
                lineage_provider=LABEL, source_url=reference['source_url'], lineage_capture=reference['path'],
                lineage_sha256=reference['sha256'], official_exchange_original=True, session_semantics_verified=True,
                settlement_semantics_verified=True, historical_first_release_verified=False,
                original_release_version_verified=False, **label))
    return rows, refs


def install(rows, refs):
    if not rows:
        return
    path = ROOT/'manifest.json'
    before = path.read_bytes()
    manifest = json.loads(before)
    dataset = manifest['datasets'][DATASET]
    key = 'cl-final-'+digest(rows)[:20]
    receipt = ARCHIVE/'batches'/key
    receipt.mkdir(parents=True, exist_ok=True)
    if any(x.get('backfill_batch') == key for x in dataset.get('additional_captures', [])):
        return
    gap = ['Only exact, verified CME Final settle fields. Missing contract days remain absent.']
    pending = receipt/'entry.json'
    if pending.exists():
        entry = json.loads(pending.read_bytes())
    else:
        entry = save_dataset(DATASET, rows, datetime.now(timezone.utc).isoformat(), gap, refs, root=ROOT)
        entry.update(source=LABEL, backfill_batch=key)
        write_json(pending, entry)
    checked = []
    _append_capture(ROOT, DATASET, SPECS[DATASET], entry, checked)
    if len(checked) != len(rows) or any(r.get('provisional') or not r.get('official_exchange_original')
                                       or r['source'] != LABEL for r in checked):
        raise ValueError('invalid_batch')
    backup = receipt/'previous-manifest.json'
    if not backup.exists():
        backup.write_bytes(before)
    reg = register_publications(rows, entry, MACRO_FACTORS_ROOT, key, publication_rule=RULE)
    if path.read_bytes() != before:
        raise RuntimeError('concurrent_manifest_update')
    dataset.setdefault('additional_captures', []).append(entry)
    manifest['updated_at'] = datetime.now(timezone.utc).isoformat()
    write_json(path, manifest)
    write_json(receipt/'receipt.json', dict(batch=key, entry=entry, publication=reg))


def csv_file(name, records):
    REPORTS.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=REPORTS, mode='w', encoding='utf-8-sig', newline='',delete=False) as stream:
        csv.writer(stream).writerows(records)
    os.replace(stream.name, REPORTS/name)


def report(stop, tables, active, existing, errors, empty, rows, before):
    latest = max(tables, default='')
    prices = [['交易日','合约','CME正式结算价','来源','官方响应SHA256','库内有带发布时间的CME记录']]
    summary = [['交易日','挂牌合约数','CME完整表合约数','缺少CME原始正式表的合约数','现有库仍缺（包含旧来源后）','状态']]
    gaps = [['合约','交割年月','挂牌日','最后交易日','截至正式数据最新日仍缺价格的天数','具体交易日（含原库旧来源后）']]
    missing = defaultdict(list)
    official_missing = defaultdict(list)
    prior_empty = set(empty)
    for path in (ARCHIVE/'checks').glob('*.json'):
        prior_empty.update(json.loads(path.read_bytes()).get('empty_dates',[]))
    for day in sessions(START, stop):
        ds = day.isoformat()
        expected = listed(day)
        valid = read(tables[ds]) if ds in tables else {}
        for code, item in valid.items():
            ok = active.get((ds,code)) == {Decimal(item['settlement'])}
            if not ok:
                raise ValueError('publication_readback_failed:'+code+':'+ds)
            prices.append([ds,code,item['settlement'],url(day),tables[ds]['reference']['sha256'],'是'])
        absent = {code for code in expected if (ds,code) not in existing}
        if ds <= latest:
            for code in absent:
                missing[code].append(ds)
            for code in expected-set(valid):
                official_missing[code].append(ds)
        state = ('CME正式全表' if valid else '请求异常' if ds in errors else
                 '等候正式表' if ds > latest else '官方响应为空' if ds in prior_empty else '无本地官方全表')
        summary.append([ds,len(expected),len(valid),len(expected)-len(valid),len(absent),state])
    official_gaps = [['合约','挂牌日','最后交易日','核查至','CME正式全表缺失天数','CME正式全表缺失交易日（排除全部其他来源）']]
    for c, info in CALENDAR.items():
        official_days = official_missing[c+'.NYMEX']
        if official_days:
            official_gaps.append([c, info['first_trade'],info['last_trade'],latest,len(official_days),'、'.join(official_days)])
        ds = missing[c+'.NYMEX']
        if ds:
            gaps.append([c,'20'+c[3:]+'-'+str(MONTHS.index(c[2])+1).zfill(2),info['first_trade'],
                         info['last_trade'],len(ds),'、'.join(ds)])
    csv_file('CME官方逐合约缺口.csv',official_gaps)
    csv_file('CME正式结算价.csv',prices)
    csv_file('逐日官方覆盖与全库缺口.csv',summary)
    csv_file('全库剩余缺口.csv',gaps)
    added = sum((r['date'],r['contract']) not in before for r in rows)
    info = dict(checked_at=datetime.now(timezone.utc).isoformat(), through=stop.isoformat(),
                latest_final=latest, final_days=sum(bool(r[2]) for r in summary[1:]), official_pairs=len(prices)-1,
                all_sources_missing_through_latest=sum(len(g) for g in missing.values()),
                missing_contracts=len(gaps)-1, added_price_pairs=added, added_official_or_publication=len(rows)-added,
                missing_official_through_latest=sum(r[3] for r in summary[1:] if r[0]<=latest),
                days_pending=[r[0] for r in summary[1:] if r[0]>latest],
                interrupted_days=[r[0] for r in summary[1:] if '2026-12-14'<r[0]<latest and not r[2]],
                errors=errors, empty_count=len(empty))
    write_json(REPORTS/'status.json',info)
    write_json(ARCHIVE/'checks'/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.json'),
               dict(info,empty_dates=empty))
    return info


def run(stop, inbox=None, bootstrap=False, fetch=True):
    from front_end.factor_store import ensure
    ARCHIVE.mkdir(exist_ok=True, parents=True)
    with (ARCHIVE/'update.lock').open('a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        tables, errors, empty = collect(stop, inbox, bootstrap, fetch)
        ensure()
        with (MACRO_FACTORS_ROOT/'_metadata/.refresh.lock').open('a+') as data_lock:
            fcntl.flock(data_lock, fcntl.LOCK_EX)
            ready, before = snapshot()
            rows, refs = additions(tables, ready)
            install(rows, refs)
        if rows:
            from ops.refresh_data_catalogs import main as refresh
            refresh()
        active, existing = snapshot()
        return report(stop,tables,active,existing,errors,empty,rows,before)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bootstrap', action='store_true', help='Index previously retained official tables')
    parser.add_argument('--inbox', type=Path, help='Directory of CME Final raw responses, YYYY-MM-DD.json')
    parser.add_argument('--offline', action='store_true', help='Use only already archived CME responses')
    args = parser.parse_args()
    if args.inbox and not args.inbox.is_dir():
        parser.error('CME inbox not found')
    stop = datetime.now(CHICAGO).date()-timedelta(days=1)
    info = run(stop,args.inbox,args.bootstrap,not args.offline)
    print(json.dumps(info, ensure_ascii=False))
    if info['errors'] or info['interrupted_days'] or len(info['days_pending'])>1:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
