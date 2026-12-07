"""Versioned host-only supplements; never rewrite frozen benchmark inputs."""

from copy import deepcopy
from datetime import datetime
import json

PROTOCOL = 'env-v3-host-data-v1'
FILE = 'trading-v3-host-data.json'


def binding(environment):
    if environment not in ('env-v2', 'env-v3', 'env-v4', 'env-v5', 'env-v6', 'env-v7'):
        raise ValueError('仅交易环境接受此宿主参数')
    version = 'v3' if environment in ('env-v4', 'env-v5', 'env-v6', 'env-v7') else environment.removeprefix('env-')
    return 'trading-' + version + '-host-data.json', 'trading_' + version + '_host_data_sha256', 'trading_' + version


def validate(payload, run, dataset):
    from env.runtime.evaluation import digest, retrieval_metadata
    if (payload.get('protocol') != PROTOCOL or payload.get('dataset_snapshot_sha256') != run['dataset_snapshot_sha256']
            or digest(dataset) != run['dataset_snapshot_sha256']):
        raise ValueError('v3 宿主数据与冻结测试集不匹配')
    questions = {q['case_id']: q for q in dataset['questions']}
    entries = payload.get('cases')
    if not isinstance(entries, dict) or set(entries) - questions.keys():
        raise ValueError('v3 宿主数据题目编号无效')
    for case_id, entry in entries.items():
        if not isinstance(entry, dict) or set(entry) - {'known', 'known_at', 'settlement', 'sources', 'simulation'}:
            raise ValueError('v3 宿主数据只能补充交易参数')
        if not isinstance(entry.get('sources'), list) or not entry['sources']:
            raise ValueError('v3 宿主数据缺少来源')
        if any(not isinstance(entry.get(k, {}), dict) for k in ('known', 'settlement', 'simulation')):
            raise ValueError('v3 宿主参数必须是对象')
        simulation = entry.get('simulation', {})
        if set(simulation) - {'account_currency', 'margin', 'deviations'}:
            raise ValueError('v3 固定模拟参数只能设置币种、保证金与偏离说明')
        currency = simulation.get('account_currency')
        expected_currency = 'USD' if questions[case_id]['family'] in ('WTI', 'Brent', 'GC') else 'CNY'
        if currency is not None and currency != expected_currency:
            raise ValueError('v3 模拟账户币种与品种不匹配')
        if simulation.get('margin'):
            margin = simulation['margin']
            if (not isinstance(margin, dict) or margin.get('policy') != 'fixed-reference-snapshot-v1'
                    or not margin.get('reference_date') or not margin.get('source')
                    or not simulation.get('deviations')):
                raise ValueError('v3 固定保证金必须记录参考日期、来源与模拟偏离')
        if any(k in entry.get(part, {}) for part in ('known', 'settlement')
               for k in ('open', 'close', 'high', 'low', 'actual', 'labels', 'direction', 'return_pct')):
            raise ValueError('v3 宿主补充数据不能替换行情标签或交易方向')
        if entry.get('known'):
            at = datetime.fromisoformat(entry['known_at'].replace('Z', '+00:00'))
            cutoff = datetime.fromisoformat(retrieval_metadata(questions[case_id])['cutoff_utc'].replace('Z', '+00:00'))
            if at.tzinfo is None or at >= cutoff:
                raise ValueError('v3 盘前参数尚未在截止点前可见')
            if questions[case_id]['family']=='GC' and entry['known'].get('volatility_contract_code'):
                from front_end.gc_history import validate_history
                history=validate_history(questions[case_id],entry['known'],cutoff.isoformat())
                if any(datetime.fromisoformat(row['available_at'].replace('Z','+00:00'))>at for row in history):
                    raise ValueError('GC历史样本晚于声明的盘前可见时间')
    return payload


def apply(path, question, actual, run=None):
    from env.runtime.evaluation import digest, read_json
    run = run or read_json(path / 'run.json')
    question, actual = deepcopy(question), deepcopy(actual)
    if run.get('trading_environment_id') not in ('env-v2', 'env-v3', 'env-v4', 'env-v5', 'env-v6', 'env-v7'):
        return question, actual
    filename, checksum_field, meta_field = binding(run['trading_environment_id'])
    if not run.get(checksum_field):
        return question, actual
    payload = read_json(path / filename)
    if (digest(payload) != run[checksum_field]
            or payload.get('dataset_snapshot_sha256') != run['dataset_snapshot_sha256']):
        raise ValueError('v3 宿主数据哈希校验失败')
    entry = payload.get('cases', {}).get(question['case_id'], {})
    question.setdefault(meta_field, {}).update(deepcopy(entry.get('known', {})))
    simulation = deepcopy(entry.get('simulation', {}))
    deviations = list(question[meta_field].get('deviations', [])) + simulation.pop('deviations', [])
    question[meta_field].update(simulation)
    if deviations:
        question[meta_field]['deviations'] = list(dict.fromkeys(deviations))
    if actual is not None:
        actual.setdefault(meta_field, {}).update(deepcopy(entry.get('settlement', {})))
    return question, actual


def install(path, payload):
    """Local operator entry point; serialize against inference and keep revisions."""
    import fcntl
    from env.runtime.evaluation import digest, read_json, write_json, now
    with (path / 'execution.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError('运行期间不能更换 v3 宿主参数') from None
        run = read_json(path / 'run.json')
        filename, checksum_field, _ = binding(run.get('trading_environment_id'))
        validate(payload, run, read_json(path / 'dataset.json'))
        checksum = digest(payload)
        archive = path / 'host-data-revisions' / (checksum + '.json')
        write_json(archive, payload)
        write_json(path / filename, payload)
        run[checksum_field] = checksum
        run[checksum_field.replace('_sha256', '_updated_at')] = now()
        write_json(path / 'run.json', run)
        return checksum
