"""Real experiment folders; frozen artifact contents remain byte-for-byte intact."""

import hashlib
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import quote
import uuid

from front_end.paths import OPS_RUNTIME_ROOT, PROJECT_ROOT, RESULTS_ROOT, resolve_source_path


def _read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def _component(value, fallback):
    value = unicodedata.normalize('NFC', str(value or fallback))
    value = re.sub(r'[\x00-\x1f\x7f/\\:*?"<>|]', '-', value).strip(' .')
    return value or fallback


def folder_name(name, submitter, suffix=''):
    """Keep the human name and submitter, within common filesystem limits."""
    name = _component(name, '未命名实验')
    submitter = _component(submitter, '未知提交人')
    tail = '_' + submitter + suffix
    # Also bound a maliciously long submitter, retaining a stable distinction.
    if len(tail.encode()) > 100:
        submitter = submitter.encode()[:70].decode('utf-8', errors='ignore') + '-' + hashlib.sha256(submitter.encode()).hexdigest()[:8]
        tail = '_' + submitter + suffix
    budget = 230 - len(tail.encode())
    if len(name.encode()) > budget:
        name = name.encode()[:budget-9].decode('utf-8', errors='ignore') + '-' + hashlib.sha256(name.encode()).hexdigest()[:8]
    return name + tail


def reserve_experiment(root, item):
    """mkdir is the reservation: simultaneous identical names cannot overwrite."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    stem = folder_name(item.get('name'), item.get('submitter'))
    candidate = root / stem
    try:
        candidate.mkdir(mode=0o700)
        return candidate
    except FileExistsError:
        pass
    # Put the disambiguator in the experiment-name portion, before _submitter.
    stem = folder_name(str(item.get('name') or '未命名实验') + ' · ' + item['id'], item.get('submitter'))
    candidate = root / stem
    candidate.mkdir(mode=0o700)
    return candidate


def experiment_directory(experiment_id, results_root=None):
    root = Path(results_root) if results_root is not None else RESULTS_ROOT
    # Only config files directly within an experiment may claim its identity.
    for config in root.glob('*/config.json'):
        try:
            if _read(config).get('id') == experiment_id:
                return config.parent
        except (OSError, ValueError, AttributeError):
            continue
    raise KeyError('实验结果目录不存在：' + str(experiment_id))


def uses_experiment_folders(evaluation_root):
    return Path(evaluation_root).resolve() == (OPS_RUNTIME_ROOT / 'evaluations').resolve()


def _real_run(path, base):
    expected = base.resolve() / path.relative_to(base)
    if path.resolve() != expected:
        raise ValueError('评估运行路径不能使用符号链接')
    return path


def run_directories(evaluation_root):
    root = Path(evaluation_root)
    base = RESULTS_ROOT if uses_experiment_folders(root) else root / 'runs'
    pattern = base.glob('*/runs/*/run.json') if uses_experiment_folders(root) else base.glob('*/run.json')
    return [_real_run(file.parent, base) for file in pattern]


def run_directory(evaluation_root, run_id):
    if not isinstance(run_id, str) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,100}', run_id):
        raise ValueError('评估运行编号无效')
    root = Path(evaluation_root)
    if uses_experiment_folders(root):
        matches = list(RESULTS_ROOT.glob('*/runs/' + run_id + '/run.json'))
        if len(matches) > 1:
            raise ValueError('评估运行编号重复')
        if matches:
            return _real_run(matches[0].parent, RESULTS_ROOT)
    elif (root / 'runs' / run_id / 'run.json').is_file():
        return _real_run(root / 'runs' / run_id, root / 'runs')
    raise KeyError('评估运行不存在')


def new_run_directory(evaluation_root, run_id, experiment_id=None, name=None):
    if not isinstance(run_id, str) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,100}', run_id):
        raise ValueError('评估运行编号无效')
    if not uses_experiment_folders(evaluation_root):
        path = Path(evaluation_root) / 'runs' / run_id
    else:
        if experiment_id:
            folder = experiment_directory(experiment_id)
        else:
            item = dict(id=run_id, name=(name or '独立实验') + ' · ' + run_id,
                        submitter='未知提交人', status='独立运行', historical_result_only=True)
            folder = reserve_experiment(RESULTS_ROOT, item)
            (folder / 'config.json').write_text(json.dumps(item, ensure_ascii=False, indent=2) + '\n')
        path = folder / 'runs' / run_id
    path.mkdir(parents=True, mode=0o700)
    return path


def resolve_saved_path(path):
    """Resolve recorded old paths at read time, without altering signed JSON.

    Only this workspace's historical run roots can be relocated. Containment
    checks at public/audit entry points still run against the resolved file.
    """
    path = resolve_source_path(path)
    if path.exists() or not path.is_absolute() or '..' in path.parts:
        return path
    prefixes = (PROJECT_ROOT / 'results' / 'evaluations' / 'runs',
                PROJECT_ROOT / 'newsdesk' / 'data' / 'evaluations' / 'runs')
    for prefix in prefixes:
        try:
            relative = path.relative_to(prefix)
        except ValueError:
            continue
        if len(relative.parts) < 2:
            return path
        try:
            folder = run_directory(OPS_RUNTIME_ROOT / 'evaluations', relative.parts[0])
        except KeyError:
            return path
        candidate = folder.joinpath(*relative.parts[1:]).resolve()
        if folder.resolve() not in candidate.parents:
            raise ValueError('冻结文件路径越界')
        return candidate
    return path


def _write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text(encoding='utf-8') == text:
        return
    temporary = path.with_name('.' + path.name + '-' + uuid.uuid4().hex)
    temporary.write_text(text, encoding='utf-8')
    temporary.replace(path)


def refresh_experiment_readme(folder, item=None):
    folder = Path(folder)
    item = item if item is not None else _read(folder / 'config.json')
    records = [_read(p) for p in sorted((folder / 'runs').glob('*/run.json'))]
    lines = ['# ' + str(item.get('name', folder.name)), '',
             '> 此说明根据实验配置和实际运行记录生成；手工研究笔记可另存 notes.md。', '',
             '## 实验说明', '', item.get('prompt') or (item.get('build_plan') or {}).get('summary') or '历史记录未保存独立的实验目的说明。', '',
             '- 实验编号：`' + str(item.get('id', '未记录')) + '`',
             '- 提交人：' + str(item.get('submitter') or '未知提交人（原始资料未记录）'),
             '- 创建时间：' + str(item.get('created_at') or '未记录'),
             '- 配置状态：' + str(item.get('status') or '未记录'),
             '- 环境：`' + str(item.get('environment') or item.get('evaluator') or '未记录') + '`',
             '- 模型：' + ', '.join(item.get('models') or sorted({r.get('model', '未记录') for r in records})),
             '- MCP：' + ', '.join(item.get('mcp') or []) ,
             '- BMK：' + ', '.join(item.get('bmk') or sorted({r.get('bmk_id') or r.get('dataset_id', '未记录') for r in records})),
             '- 策略：' + ('不使用策略文档' if item.get('strategy_enabled') is False else '[strategy.md](strategy.md)' if (folder / 'strategy.md').is_file() else '原始资料未保留策略文档'), '']
    if item.get('historical_result_only'):
        lines += ['此实验仅保留历史结果，不重新加入前端的活动实验或调度队列。', '']
    lines += ['## 运行与结果', '', '完成数仅表示处理进度；成功数表示作答通过校验，不能等同于预测准确率。', '']
    if records:
        lines += ['| 运行 | 模型 / 模式 | 状态 | 已处理 / 总题数 | 成功 / 失败 |', '| --- | --- | --- | --- | --- |']
        for r in records:
            rid = r['run_id']
            lines.append(f"| [{rid}](runs/{rid}/run.json) | {r.get('model', '')} / {r.get('mode', '')} | {r.get('status', '未知')} | {r.get('completed', 0)} / {r.get('total', 0)} | {r.get('succeeded', 0)} / {r.get('failed', 0)} |")
        lines += ['', '每次运行的 `run.json` 保存原始指标；`cases/` 保存逐题输出、模型对话、检索与时间门审计。冻结数据和历史结果保持原样。', '']
    else:
        lines += ['尚无保存在本目录中的实际运行结果；配置清单中的旧状态不作为实验结论。', '']
    missing = [r.get('run_id') for rows in (item.get('evaluation_runs') or {}).values() for r in rows
               if r.get('run_id') and r['run_id'] not in {v['run_id'] for v in records}]
    if missing:
        lines += ['清单引用但本地未找到的历史运行：' + ', '.join('`' + rid + '`' for rid in missing) + '。未创建空结果代替。', '']
    lines += ['## 文件', '', '- `config.json`：实验配置。', '- `runs/<运行编号>/`：对应运行的完整原始资料。']
    if (folder / 'reports').exists():
        lines.append('- `reports/`：对应实验的分析、对比报告及补充资料。')
    lines.append('')
    _write_text(folder / 'README.md', '\n'.join(lines))


def refresh_results_index():
    rows = []
    for p in sorted(RESULTS_ROOT.glob('*/README.md')):
        config = p.parent / 'config.json'
        if config.exists():
            item = _read(config)
            rows.append(f"| [{item.get('name', p.parent.name)}]({quote(p.parent.name)}/README.md) | {item.get('submitter') or '未知提交人'} | {len(list((p.parent / 'runs').glob('*/run.json')))} |")
        else:
            rows.append(f"| [{p.parent.name}]({quote(p.parent.name)}/README.md) | 见说明 | 分析报告 |")
    _write_text(RESULTS_ROOT / 'README.md', '# 实验结果\n\n每个实验使用真实目录 `实验名称_提交人/`，集中保存配置、策略、各次运行及说明。重名实验会在实验名称中加实验编号。未知信息明确标注，不推测提交人或实验结论。\n\n服务运行状态位于 `../ops/runtime/`；本目录仅存实验结果和实验分析。\n\n| 实验 / 分析 | 提交人 | 运行数 |\n| --- | --- | --- |\n' + '\n'.join(rows) + '\n')
