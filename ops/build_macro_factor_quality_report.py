"""Profile the current factor captures without changing the factor store.

The selected grain matches front_end.factor_store.preview: latest available_at
per observation period, dimensions and source. Publication dates in 2099 are
undated by the user's reporting rule. This measures stored-record nulls, not
the absence of expected calendar observations.
"""
import argparse
from collections import Counter
from datetime import datetime
import gzip
import hashlib
import json
import math
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]


def missing_value(value):
    return value is None or (isinstance(value, str) and not value.strip()) or (
        isinstance(value, float) and not math.isfinite(value))


def publication_state(row):
    value = row.get('published_at')
    if value is None or not str(value).strip():
        return 'empty'
    try:
        clock = datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    except (TypeError, ValueError):
        return 'invalid'
    return 'sentinel_2099' if clock.year == 2099 else 'dated'


def clock(value):
    return datetime.fromisoformat(value.replace('Z', '+00:00'))


def profile(start, end, output):
    output.mkdir(parents=True, exist_ok=True)
    lake = ROOT / 'data_lake/macro_factors'
    index_raw = (lake / '_metadata/index.json').read_bytes()
    index = json.loads(index_raw)
    items = index['items']
    assert len({r['id'] for r in items}) == len(items)
    rows, sources, totals = [], [], Counter()
    for spec in items:
        relative = Path('data_lake/macro_factors') / spec['id'] / spec['capture']
        raw = gzip.decompress((ROOT / relative).read_bytes())
        assert hashlib.sha256(raw).hexdigest() == spec['sha256'], spec['id']
        content = json.loads(raw)
        assert content['factor_id'] == spec['id']
        original = content['rows']
        assert len(original) == spec['versioned_observation_count']
        assert sum(r.get('value') is not None for r in original) == spec['available_value_count']
        selected = [r for r in original if start <= r.get('period_end', '') <= end]
        latest = {}
        for row in selected:
            key = (row['period_end'], json.dumps(row['dimensions'], sort_keys=True,
                ensure_ascii=False, separators=(',', ':')), row['source'])
            if key not in latest or clock(row['available_at']) > clock(latest[key]['available_at']):
                latest[key] = row
        current = list(latest.values())
        count = len(current)
        missing = sum(missing_value(r.get('value')) for r in current)
        dates = Counter(publication_state(r) for r in current)
        dated = dates['dated']
        undated = count - dated
        periods = sorted({r['period_end'] for r in current})
        populated_periods = sorted({r['period_end'] for r in current if not missing_value(r.get('value'))})
        status = '完全缺失' if not count or missing == count else '不缺失' if not missing else '部分缺失'
        notes = []
        if not count:
            notes.append('本期无入库记录；缺失比例、日期比例无统计分母。')
        if count and missing == count:
            notes.append('已有占位记录，但全部无值。')
        if dates['empty']:
            notes.append(f"另有{dates['empty']}条发布时间为空，计入无日期。")
        if dates['invalid']:
            notes.append(f"另有{dates['invalid']}条日期无效，计入无日期。")
        if spec.get('gap_detail'):
            notes.append('来源另有覆盖限制，详见来源说明。')
        rows.append(dict(factor_id=spec['id'], factor_name=spec['name'], english_name=spec['english_name'],
            family=spec['family'], frequency=spec['frequency'], unit=spec['unit'],
            status=status, record_count=count, available_count=count-missing, missing_count=missing,
            missing_ratio=missing/count if count else None,
            dated_count=dated, undated_count=undated,
            dated_ratio=dated/count if count else None, undated_ratio=undated/count if count else None,
            sentinel_2099_count=dates['sentinel_2099'], empty_date_count=dates['empty'], invalid_date_count=dates['invalid'],
            first_period=periods[0] if periods else None, last_period=periods[-1] if periods else None,
            unique_period_count=len(periods), first_populated_period=populated_periods[0] if populated_periods else None,
            last_populated_period=populated_periods[-1] if populated_periods else None,
            raw_selected_count=len(selected), removed_version_count=len(selected)-count,
            registered_coverage=spec['coverage'], notes=' '.join(notes),
            source_names=spec.get('source', ''), source_gap_detail=spec.get('gap_detail', [])))
        sources.append(dict(factor_id=spec['id'], capture=str(relative), sha256=spec['sha256'],
            raw_records=len(original), selected_raw_records=len(selected), current_records=count))
        totals.update(raw_records=len(original), selected_raw_records=len(selected), records=count,
            removed_versions=len(selected)-count, missing=missing, dated=dated, undated=undated,
            sentinel_2099=dates['sentinel_2099'], empty_dates=dates['empty'], invalid_dates=dates['invalid'])
        assert missing <= count and dated + undated == count
        if count:
            assert abs(rows[-1]['dated_ratio'] + rows[-1]['undated_ratio'] - 1) < 1e-12
    assert (lake / '_metadata/index.json').read_bytes() == index_raw, 'source_index_changed_during_analysis'
    counts = Counter(r['status'] for r in rows)
    generated = datetime.now(ZoneInfo('Asia/Shanghai')).isoformat(timespec='seconds')
    scope = dict(start=start, end=end, timezone='Asia/Shanghai', generated_at=generated,
        source_index_updated_at=index['updated_at'], source_index_sha256=hashlib.sha256(index_raw).hexdigest(),
        date_field='published_at', undated_rule='published_at has year 2099, is empty, or is invalid',
        grain='Latest available_at per period_end, dimensions and source; matches current frontend preview',
        missing_ratio_denominator='Current stored records in the selected observation period; not a complete calendar panel',
        zero_record_policy='Completely missing; percentages null because there is no denominator',
        totals=dict(totals), status_counts=dict(counts), factor_count=len(rows))
    source = dict(label='Macro Factors 当前独立因子存档', type='local-file',
        files=['data_lake/macro_factors/_metadata/index.json', 'data_lake/macro_factors/<factor_id>/captures/<sha256>.json.gz'],
        refreshedAt=index['updated_at'],
        caveats=[
            '缺失率只衡量当前已入库记录，不代表2026年全部应有时点或合约已补齐。',
            '日期统计使用published_at；2099年占位日期、空值和无效日期均为无日期。',
            '有日期包括现有规则补注或估计日期，不等于首发日期已经核验。',
            '0条记录的因子标为完全缺失，比例为—，不把0/0伪造为0%或100%。'],
        metricDefinitions=[
            dict(label='数值缺失比例', definition='缺失值记录数 ÷ 当前去重记录数；空值、空字符串及非有限数为缺失，0为有效值。', componentIds=['factor-quality-table']),
            dict(label='有日期比例', definition='published_at可解析且年份不是2099的记录数 ÷ 当前去重记录数。', componentIds=['factor-quality-table']),
            dict(label='无日期比例', definition='2099年占位、空或无效published_at的记录数 ÷ 当前去重记录数。', componentIds=['factor-quality-table'])],
        evidenceFlow=[dict(title='读取当前存档', detail='冻结索引并逐因子核对capture身份、SHA256、原始记录数及有效值计数。'),
            dict(title='筛选与去重', detail=f'按period_end筛选{start}至{end}，对日期×维度×来源保留available_at最新版本，与前端当前预览一致。'),
            dict(title='统计规则', detail='按当前记录计算value缺失率和published_at日期比例；2099年、空日期和无效日期都视为无日期。')])
    snapshot = dict(title='Macro Factors 因子完整性与日期标注', status='reviewed', buildStatus='creating',
        updatedAt=index['updated_at'], filters=[], report=dict(asOf=end), scope=scope,
        exportPreferences=dict(selected=None, destinations=[]),
        queries=dict(factor_quality=dict(rows=rows, source=source, methods=[dict(language='python',
            code='python3 ops/build_macro_factor_quality_report.py --start '+start+' --end '+end+' --output outputs/macro_factor_quality_20261211')])) )
    (output/'reviewed_snapshot.json').write_text(json.dumps(snapshot, ensure_ascii=False, indent=2)+'\n')
    (output/'source_receipt.json').write_text(json.dumps(dict(scope=scope, captures=sources), ensure_ascii=False, indent=2)+'\n')
    print(json.dumps(scope, ensure_ascii=False))
    return snapshot


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', default='2026-01-01')
    parser.add_argument('--end', default='2026-12-11')
    parser.add_argument('--output', type=Path, default=ROOT/'outputs/macro_factor_quality_20261211')
    args = parser.parse_args()
    profile(args.start, args.end, args.output)
