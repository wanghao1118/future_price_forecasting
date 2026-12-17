"""Create one resumable set of six paired Env v8 trials through the workspace API."""
import argparse
import fcntl
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from front_end.paths import OPS_RUNTIME_ROOT
from mcp.loca_lembedding_search import SERVICE_ID
from mcp.loca_lembedding_search.index import snapshot_path
from mcp.loca_lembedding_search.support import _now, _write_json

HOST = "http://127.0.0.1:8765"
BENCHMARKS = [("backtesting-v1", "WTI"), ("backtesting-v2", "SC"), ("backtestingv3", "Brent")]
PROMPT = ("根据本题的冻结新闻快照及 Env 内置技术指标独立作答。主动调用 search_news 和 search_indicators，"
          "自主设计英文新闻查询，区分已知事实和推断，引用实际返回的证据 ID 及时点。遵守宿主时间门，"
          "资料不足时明确未知。按 Env v8 契约分别给出交易决策和独立的次日涨跌判断。")


def create(directory, tag):
    path = directory / "manifest.json"
    if path.exists():
        manifest = json.loads(path.read_text())
    else:
        index = snapshot_path()
        manifest = dict(created_at=_now(), model="deepseek-v4-pro", environment="env-v8",
                        local_news_snapshot=index.name, dispatch_limit=6, expected_experiments=6,
                        expected_case_evaluations=180, title="Local Search 与 BGE-M3 段落检索",
                        experiments=[])
        _write_json(path, manifest)
    for service, label in [("local-search", "Local Search"), (SERVICE_ID, "Local Embedding Search")]:
        for number, (bmk, family) in enumerate(BENCHMARKS, 1):
            key = f"btv{number}-{service}"
            name = f"Env v8 · DeepSeek V4 Pro · BT v{number} · {family} · {label} · {tag}"
            payload = dict(name=name, submitter="Codex", models=[manifest["model"]], mcp=[service],
                           environment=manifest["environment"], bmk=[bmk], strategy_enabled=False,
                           strategy_mode="independent-actions", prompt=PROMPT,
                           generation_overrides=dict(max_output_tokens=32768, max_rounds=32, timeout=660,
                                                     gateway_timeout=600),
                           retry_scope_by_progress=True, dispatch_group="local-embedding-" + tag,
                           dispatch_limit=6, local_news_snapshot=manifest["local_news_snapshot"])
            _write_json(directory / (key + "-request.json"), payload)
            existing = json.loads((OPS_RUNTIME_ROOT / "experiments.json").read_text())["items"]
            matches = [row for row in existing if row["name"] == name and row.get("submitter") == "Codex"]
            if len(matches) > 1:
                raise ValueError("duplicate_assignment")
            if matches:
                record = matches[0]
            else:
                request = Request(HOST + "/api/trading-return/experiments", data=json.dumps(payload).encode(),
                                  headers={"Content-Type": "application/json", "Origin": HOST})
                with urlopen(request, timeout=120) as response:
                    record = json.load(response)
            if any(record.get(k) != v for k, v in payload.items()):
                raise ValueError("configuration_mismatch")
            entry = dict(key=key, bmk=bmk, family=family, use_search_skill=False, expected_cases=30,
                         label=label, **{k:record[k] for k in ("id", "name", "mcp", "results_folder")})
            known = [row for row in manifest["experiments"] if row["key"] == key]
            if not known:
                manifest["experiments"].append(entry)
                _write_json(path, manifest)
            elif known != [entry]:
                raise ValueError("experiment_binding_conflict")
            print(key, record["id"], record["status"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True, type=lambda t: str(int(t)))
    args = parser.parse_args()
    directory = OPS_RUNTIME_ROOT / ("local-embedding-" + args.tag)
    directory.mkdir(exist_ok=True, mode=0o700)
    with (directory / "launch.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        create(directory, args.tag)
