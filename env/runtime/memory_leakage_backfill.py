"""Resumable provenance reviews of saved experiment records; never rerun trades."""

from front_end.paths import PROJECT_ROOT

import argparse
from collections import Counter, defaultdict, deque
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from copy import deepcopy
from datetime import datetime, timezone
import fcntl
import json
from pathlib import Path
import re
import threading
import time
import uuid

from env.runtime.evaluation import _contained_file, _safe_trace, digest, now, read_json, write_json
from env.env_v3.agents.memory_leakage import (AGENT_ID, MODEL, PROTOCOL, SCORE_RUBRIC,
    MAX_INPUT_CHARACTERS, MemoryLeakageAgent, build_input, read_check, source_binding)

AUDIT_FIELDS = {'memory_leakage_check', 'memory_leakage_backfill'}


def protected(record):
    return {key: value for key, value in record.items() if key not in AUDIT_FIELDS}


def evidence(run_path, record):
    """Only the canonical attempt's saved, model-visible inputs and responses."""
    root = run_path / 'cases' / record['case_id']
    attempt = record.get('attempt')
    if not isinstance(attempt, str) or not re.fullmatch(r'attempt-[a-f0-9]{10}', attempt):
        return {}, {}, 'missing_attempt', '原记录没有可核验的作答尝试，无法执行审核。'
    directory = root / attempt
    if not (directory / 'input.json').is_file():
        return {}, {}, 'missing_input', '原作答输入文件缺失，无法确认模型实际已见资料。'
    material = read_json(_contained_file(root, directory / 'input.json'))
    if record.get('input_sha256') and digest(material) != record['input_sha256']:
        return {}, {}, 'input_hash_mismatch', '原作答输入文件哈希不匹配，不能给出审核结论。'
    pointer = record.get('trace_file')
    candidate = run_path / pointer if isinstance(pointer, str) else directory / 'model' / 'conversation.json'
    if not candidate.is_file():
        return material, {}, 'missing_trace', '原作答对话或工具返回记录缺失，无法核对实际使用的新闻。'
    trace_path = _contained_file(root, candidate)
    if trace_path.name != 'conversation.json' or trace_path.parent.name != 'model':
        return material, {}, 'invalid_trace_path', '原作答公开轨迹路径无效。'
    trace = read_json(trace_path)
    if not record.get('predicted'):
        return material, trace, 'no_final_decision', '原作答未保存最终输出，不能评估无来源数据对最终决策的影响。'
    corpus = build_input(record['case_id'], material, trace, record['predicted'])
    analysis = corpus['analysis_process']
    if not analysis['public_analysis'] and not analysis['visible_analysis']:
        return material, trace, 'no_public_analysis', '原记录没有保存可审核的公开分析过程。'
    if trace.get('validation_errors'):
        return material, trace, 'invalid_evidence', '原公开轨迹未通过来源校验，不能视为完整证据。'
    if len(json.dumps(corpus, ensure_ascii=False, separators=(',', ':'))) > MAX_INPUT_CHARACTERS:
        return material, trace, 'evidence_too_large', '完整证据超过检查器输入上限；未截断资料或生成无疑似结论。'
    return material, trace, None, None


def plan(data_root, environment='env-v2'):
    data_root = Path(data_root).resolve()
    index = read_json(data_root / 'experiments' / 'experiments.json')
    experiments = {row['id']: row for row in index['items']
                   if row.get('environment', row.get('evaluator')) == environment and row.get('status') != 'deleted'}
    linked = defaultdict(set)
    for item in experiments.values():
        for rows in item.get('evaluation_runs', {}).values():
            for row in rows if isinstance(rows, list) else [rows]:
                if isinstance(row, dict) and row.get('run_id'):
                    linked[row['run_id']].add(item['id'])
    batch_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ-') + uuid.uuid4().hex[:8]
    batch = data_root / 'evaluations' / 'memory-leakage-backfills' / batch_id
    tasks, runs, counts = [], [], Counter()
    for file in sorted((data_root / 'evaluations' / 'runs').glob('*/run.json')):
        run = read_json(file)
        owners = set(linked.get(file.parent.name, ()))
        if run.get('experiment_id') in experiments:
            owners.add(run['experiment_id'])
        if not owners:
            continue
        runs.append(dict(run_id=file.parent.name, sha256=digest(run), status=run.get('status')))
        for result_path in sorted((file.parent / 'cases').glob('*/result.json')):
            record = read_json(result_path)
            if record.get('case_id') != result_path.parent.name:
                raise ValueError('题目目录与记录编号不一致')
            reason, message = None, None
            try:
                _, _, reason, message = evidence(file.parent, record)
            except (OSError, ValueError, TypeError, KeyError):
                reason, message = 'invalid_saved_evidence', '原保存资料不完整或校验失败，不能执行审核。'
            task = dict(run_id=file.parent.name, case_id=record['case_id'], experiment_ids=sorted(owners),
                        run_environment=run.get('trading_environment_id', 'env-v1'),
                        original_sha256=digest(protected(record)),
                        reason=reason, message=message,
                        storage_directory='memory-leakage-backfills/check-' + uuid.uuid4().hex[:16])
            tasks.append(task)
            counts[reason or 'auditable'] += 1
    buckets = defaultdict(deque)
    immediate = [task for task in tasks if task['reason']]
    for task in tasks:
        if not task['reason']:
            buckets[task['experiment_ids'][0]].append(task)
    ordered = []
    while any(buckets.values()):
        for key in sorted(buckets):
            if buckets[key]:
                ordered.append(buckets[key].popleft())
    tasks = immediate + ordered
    manifest = dict(batch_id=batch_id, created_at=now(), environment=environment, protocol=PROTOCOL,
                    model=MODEL, experiment_ids=sorted(experiments),
                    experiment_names={key: row.get('name') for key, row in experiments.items()},
                    total=len(tasks), counts=dict(counts), runs=runs, tasks=tasks)
    write_json(batch / 'manifest.json', manifest)
    return batch, manifest


class Backfill:
    def __init__(self, data_root, batch_path, checker=None):
        self.root, self.batch = Path(data_root).resolve(), Path(batch_path).resolve()
        self.manifest = read_json(self.batch / 'manifest.json')
        if self.manifest['protocol'] != PROTOCOL:
            raise ValueError('审核协议已改变，请另建审核批次')
        self.checker = checker
        self.lock = threading.Lock()
        self.next_request = 0.0

    def pace_request(self, prompt):
        # Smooth submissions against the gateway's project token-per-minute
        # quota. Larger full-evidence requests reserve more spacing.
        interval = max(2.5, len(prompt) / 30_000)
        with self.lock:
            start = max(time.monotonic(), self.next_request)
            self.next_request = start + interval
        delay = start - time.monotonic()
        if delay > 0:
            time.sleep(delay)

    def paths(self, task):
        run = self.root / 'evaluations' / 'runs' / task['run_id']
        case = run / 'cases' / task['case_id']
        return run, case, case / task['storage_directory']

    def existing(self, task):
        run, case, _ = self.paths(task)
        record = read_json(case / 'result.json')
        if digest(protected(record)) != task['original_sha256']:
            raise ValueError('原交易或模型记录发生变化，停止覆盖审核结果')
        report = read_check(run, record)
        if (report.get('protocol') == PROTOCOL and report.get('status') in ('completed', 'not_available')
                and report.get('source_binding_sha256') == digest(source_binding(record))):
            if report['status'] == 'completed':
                material, trace, reason, _ = evidence(run, record)
                if reason or report.get('input_sha256') != digest(_safe_trace(build_input(record['case_id'], material, trace, record['predicted']))):
                    return None
            return report
        return None

    def persist(self, task, report, result):
        _, case, directory = self.paths(task)
        record = read_json(case / 'result.json')
        if digest(protected(record)) != task['original_sha256']:
            raise ValueError('原交易或模型记录发生变化，停止覆盖审核结果')
        report = deepcopy(report)
        report.update(storage_directory=task['storage_directory'], batch_id=self.manifest['batch_id'],
                      source_binding_sha256=digest(source_binding(record)),
                      experiment_ids=task['experiment_ids'], original_case_sha256=task['original_sha256'],
                      run_environment=task['run_environment'])
        report['result_sha256'] = digest(result)
        if not (directory / 'result-before-backfill.json').exists():
            write_json(directory / 'result-before-backfill.json', record)
        record['memory_leakage_check'] = report
        record['memory_leakage_backfill'] = dict(batch_id=self.manifest['batch_id'], protocol=PROTOCOL,
            original_case_sha256=task['original_sha256'], completed_at=report.get('finished_at'))
        write_json(directory / 'memory-leakage.json', result)
        write_json(directory / 'memory-leakage-audit.json', report)
        write_json(case / 'memory-leakage.json', result)
        write_json(case / 'memory-leakage-audit.json', report)
        write_json(case / 'result.json', record)
        return dict(report, result=result)

    def unavailable(self, task, reason, message):
        return self.persist(task, dict(agent_id=AGENT_ID, protocol=PROTOCOL, model=MODEL,
            case_id=task['case_id'], status='not_available', reason=reason, message=message,
            started_at=now(), finished_at=now(), score_rubric=SCORE_RUBRIC,
            result_file='memory-leakage.json', audit_file='memory-leakage-audit.json',
            limitation='原记录缺少可核验资料；空数组不表示未发现疑似泄漏。'), {task['case_id']: []})

    def check(self, task):
        report = self.existing(task)
        if report:
            return dict(run_id=task['run_id'], case_id=task['case_id'], status=report['status'], reused=True)
        run, case, directory = self.paths(task)
        record = read_json(case / 'result.json')
        try:
            material, trace, reason, message = evidence(run, record)
        except (OSError, ValueError, TypeError, KeyError):
            material, trace, reason, message = {}, {}, 'invalid_saved_evidence', '原保存资料不完整或校验失败，不能执行审核。'
        if reason:
            report = self.unavailable(task, reason, message)
        else:
            queued = dict(agent_id=AGENT_ID, protocol=PROTOCOL, model=MODEL, case_id=task['case_id'],
                status='running', started_at=now(), score_rubric=SCORE_RUBRIC,
                message='正在审核原公开分析与当时实际提供的资料。')
            self.persist(task, queued, {task['case_id']: []})
            report = MemoryLeakageAgent(self.checker, before_request=None if self.checker else self.pace_request).check(
                task['case_id'], material, trace, record['predicted'], directory)
            result = report.pop('result')
            report = self.persist(task, report, result)
        return dict(run_id=task['run_id'], case_id=task['case_id'], status=report['status'],
                    reason=report.get('reason'), findings=report.get('finding_count', 0))

    def summarize(self):
        counts, reasons, scores = Counter(), Counter(), Counter()
        by_experiment = defaultdict(Counter)
        merged = defaultdict(dict)
        audits = defaultdict(dict)
        affected = 0
        protected_ok = 0
        for task in self.manifest['tasks']:
            run, case, _ = self.paths(task)
            record = read_json(case / 'result.json')
            if digest(protected(record)) != task['original_sha256']:
                raise ValueError('审核期间原交易记录发生变化')
            protected_ok += 1
            report = read_check(run, record)
            status = report.get('status', 'not_checked')
            counts[status] += 1
            if report.get('reason'):
                reasons[report['reason']] += 1
            findings = (report.get('result') or {}).get(task['case_id'], [])
            if status == 'completed':
                affected += bool(findings)
                for item in findings:
                    for score in item.values():
                        scores[str(score)] += 1
            for eid in task['experiment_ids']:
                by_experiment[eid][status] += 1
                if status == 'completed':
                    by_experiment[eid]['cases_with_findings'] += bool(findings)
                    by_experiment[eid]['findings'] += len(findings)
            merged[task['run_id']][task['case_id']] = findings
            audits[task['run_id']][task['case_id']] = {key: value for key, value in report.items() if key != 'result'}
        for source in self.manifest['runs']:
            run = read_json(self.root / 'evaluations' / 'runs' / source['run_id'] / 'run.json')
            if digest(run) != source['sha256']:
                raise ValueError('审核期间原运行状态或收益汇总发生变化')
        for run_id, result in merged.items():
            write_json(self.batch / 'runs' / run_id / 'memory-leakage.json', result)
            write_json(self.batch / 'runs' / run_id / 'memory-leakage-audit.json', audits[run_id])
        summary = dict(batch_id=self.manifest['batch_id'], protocol=PROTOCOL, checked_at=now(),
            experiments=len(self.manifest['experiment_ids']), runs=len(self.manifest['runs']),
            total=self.manifest['total'], statuses=dict(counts), unavailable_reasons=dict(reasons),
            cases_with_findings=affected, no_finding_cases=counts['completed'] - affected,
            score_distribution={str(k): scores[str(k)] for k in range(1, 6)},
            original_cases_unchanged=protected_ok, original_run_summaries_unchanged=len(self.manifest['runs']),
            by_experiment={key: dict(name=self.manifest['experiment_names'].get(key), **value)
                           for key, value in by_experiment.items()})
        write_json(self.batch / 'summary.json', summary)
        return summary

    def run(self, workers=8, retry_failed=3):
        if not 1 <= workers <= 12:
            raise ValueError('审核并发范围为 1 至 12')
        held = []
        try:
            for source in self.manifest['runs']:
                handle = (self.root / 'evaluations' / 'runs' / source['run_id'] / 'execution.lock').open('a')
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                held.append(handle)
            pending = list(self.manifest['tasks'])
            finished = 0
            for round_number in range(retry_failed + 1):
                failed = []
                queue = deque(pending)
                failure_streak = 0
                with ThreadPoolExecutor(max_workers=workers) as pool:
                    active = {}
                    while queue or active:
                        while queue and len(active) < workers and failure_streak < 12:
                            task = queue.popleft()
                            active[pool.submit(self.check, task)] = task
                        if not active:
                            failed.extend(queue)
                            queue.clear()
                            break
                        done, _ = wait(active, return_when=FIRST_COMPLETED)
                        for future in done:
                            task = active.pop(future)
                            result = future.result()
                            if result['status'] == 'failed':
                                failed.append(task)
                                failure_streak += 1
                            else:
                                finished += 1
                                failure_streak = 0
                            with (self.batch / 'events.jsonl').open('a', encoding='utf-8') as stream:
                                stream.write(json.dumps(dict(at=now(), round=round_number, **result), ensure_ascii=False) + '\n')
                            if finished % 25 == 0 or result['status'] == 'failed' or finished == self.manifest['total']:
                                print(json.dumps(dict(at=now(), processed_records=finished, total=self.manifest['total'],
                                                      round=round_number, **result), ensure_ascii=False), flush=True)
                if not failed:
                    break
                pending = failed
                if round_number < retry_failed:
                    time.sleep(30)
            return self.summarize()
        finally:
            for handle in held:
                handle.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', default=str(PROJECT_ROOT / 'results'))
    parser.add_argument('--batch')
    parser.add_argument('--plan-only', action='store_true')
    parser.add_argument('--workers', type=int, default=8)
    args = parser.parse_args()
    if args.batch:
        batch = Path(args.batch)
        manifest = read_json(batch / 'manifest.json')
    else:
        batch, manifest = plan(args.data_root)
    print(json.dumps(dict(batch=str(batch), total=manifest['total'], counts=manifest['counts']), ensure_ascii=False), flush=True)
    if not args.plan_only:
        with (batch / 'batch.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            print(json.dumps(Backfill(args.data_root, batch).run(args.workers), ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
