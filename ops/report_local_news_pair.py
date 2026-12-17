"""Audit paired Local News trials, compare released evidence and summarize full results."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone, timedelta
import json
from pathlib import Path
from statistics import median
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from front_end.paths import RESULTS_ROOT
from mcp.loca_lembedding_search import SERVICE_ID
from mcp.loca_lembedding_search.support import _utc_timestamp, digest
from mcp.loca_lembedding_search.index import snapshot_path

CN = timezone(timedelta(hours=8))


def read(path):
    return json.loads(path.read_text())


def collect(entry, manifest, articles):
    folder = RESULTS_ROOT / entry["results_folder"]
    config = read(folder / "config.json")
    service, = entry["mcp"]
    assert config["mcp"] == [service] and config["strategy_enabled"] is False
    run_id = config["evaluation_runs"][entry["bmk"]][-1]["run_id"]
    path = folder / "runs" / run_id
    run = read(path / "run.json")
    assert run["search_snapshot_sha256"] == run["news_snapshot_sha256"] == manifest["local_news_snapshot"]
    assert run["model"] == "deepseek-v4-pro" and run["trading_environment_id"] == "env-v8"
    assert run["total"] == 30
    ages, results, tools = [], [], Counter()
    for result_file in sorted(path.glob("cases/*/result.json")):
        record = read(result_file)
        if record["status"] != "success" or record["search_evaluation"]["status"] != "graded":
            continue
        cid = record["case_id"]
        assert record["news_service"] == service
        trace = read(path / record["trace_file"])
        cutoff = _utc_timestamp(run["retrieval_boundaries"][cid]["cutoff_utc"])
        summary = read(result_file.parent / record["attempt"] / "model/search/summary.json")
        calls = {r["response_sha256"]: r for r in summary["receipts"]}
        published = {}
        queries = 0
        for event in trace["conversation"]:
            if event.get("type") != "tool_result":
                continue
            tool = event["tool"]
            assert tool in {"search_news", "search_indicators"}
            tools[tool] += 1
            if tool != "search_news":
                continue
            result = event["result"]
            receipt = calls[digest(result)]
            assert _utc_timestamp(result["cutoff_utc"]) == cutoff
            if result["status"] not in ("ok", "no_results"):
                assert not result["articles"]
                continue
            queries += 1
            directory = result_file.parent / record["attempt"] / "model/search" / receipt["call_id"]
            gate = read(directory / "time-gate.json")
            assert digest(gate) == receipt["files"]["time_gate"]["sha256"]
            decision = gate["semantic_review"]
            assert decision["status"] in ("ok", "skipped")
            assert [r["id"] for r in result["articles"]] == decision["accepted_ids"]
            assert decision["checked"] == decision["rejected"] + decision["accepted"]
            for row in result["articles"]:
                pub = _utc_timestamp(row["published_at"])
                assert pub <= cutoff
                for key in ("source_modified_at", "article_modified_at", "modified_at"):
                    if row.get(key):
                        assert _utc_timestamp(row[key]) <= cutoff
                if service == SERVICE_ID:
                    assert row["id"] == row["chunk_id"] and row["provided_content_scope"] == "stored_paragraph"
                    source = articles[row["article_id"]]
                    assert row["body"] == source["body"][row["start_char"]:row["end_char"]]
                else:
                    source = articles[row["id"]]
                    assert row["body"] == source["body"] and row["provided_content_scope"] == "stored_body"
                assert pub == _utc_timestamp(source["published_at"])
                published[row["id"]] = (cutoff - pub).total_seconds()/86400
        assert queries and len(published) == trace["news_count"]
        ages.extend(published.values())
        results.append(dict(service=service, benchmark=entry["bmk"], family=entry["family"], case_id=cid,
                            input_date=record["input_date"], target_date=record["target_date"],
                            cutoff_utc=record["cutoff_utc"], queries=queries, unique_evidence=len(published),
                            within_72h=sum(v <= 3 for v in published.values()),
                            search_score=record["search_evaluation"]["score"],
                            direction=record["predicted"]["signal_direction"],
                            next_day_direction=record["predicted"]["next_day_direction"],
                            direction_correct=record["direction_evaluation"]["correct"],
                            experiment_id=entry["id"], run_id=run_id, attempt=record["attempt"]))
    return dict(entry=entry, run=run, results=results, ages=ages, tools=tools)


def report(directory):
    manifest = read(directory / "manifest.json")
    snapshot = snapshot_path(manifest["local_news_snapshot"])
    source = read(snapshot / "news.json")
    assert digest(source) == snapshot.name
    articles = {row["id"]: row for row in source}
    groups = [collect(row, manifest, articles) for row in manifest["experiments"]]
    assert len(groups) == 6
    for first, second in zip(groups[:3], groups[3:]):
        assert first["entry"]["bmk"] == second["entry"]["bmk"]
        for key in ("dataset_snapshot_sha256", "technical_snapshot_sha256",
                    "search_rubric_manifest_sha256", "retrieval_boundaries"):
            assert first["run"][key] == second["run"][key]
    status = read(directory / "status.json")
    count = sum(len(g["results"]) for g in groups)
    print("verified cases", count, "evidence", sum(len(g["ages"]) for g in groups))
    if count != 180 or status["status"] != "complete":
        return
    assert status["search_audited"] == 180 and all(g["run"]["status"] == "completed" for g in groups)
    with (directory / "cases.csv").open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(groups[0]["results"][0]))
        writer.writeheader()
        for g in groups:
            writer.writerows(g["results"])
    start = min(_utc_timestamp(g["run"]["started_at"]) for g in groups)
    end = max(_utc_timestamp(g["run"]["finished_at"]) for g in groups)
    lines = [
        "# Local News 检索对照 · Env v8",
        "",
        f"北京时间 {start.astimezone(CN):%Y-%m-%d %H:%M} 至 {end.astimezone(CN):%m-%d %H:%M}，六组并行共 {(end-start).total_seconds()/60:.0f} 分钟。180 题均完成预测、结算、搜索评分和回执核对。",
        "",
        "两组均使用 DeepSeek V4 Pro、Env v8 内置技术指标及同一份冻结新闻快照，未注入策略文档。对应品种的题目、技术数据、评分标准和截止时点均已逐组核对。每个品种有 30 题。",
        "",
        "| 检索方式 | 品种 | 搜索分 / 100 | 涨跌命中 | 风险仓位基准 | 风险仓位压力 | 固定仓位基准 | 固定仓位压力 |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for g in groups:
        e, rows, metrics = g["entry"], g["results"], g["run"]["metrics"]
        paths = {row["path"]: row["total_return_pct"] for row in metrics if row["metric"] == "trading_environment"}
        score = sum(r["search_score"] for r in rows) / len(rows)
        hits = sum(r["direction_correct"] for r in rows)
        for key, expected in (("search_rubric",score), ("next_day_direction",hits/len(rows))):
            metric = next(m for m in metrics if m["metric"] == key and m.get("scope") == "overall")
            assert abs(metric.get("search_score",metric.get("direction_accuracy")) - expected) < 0.001
        cells = [e["label"], e["family"], f"{score:.2f}", f"{hits}/30 ({hits/30:.1%})"]
        cells.extend(f"{paths[k]:+.3f}%" for k in ("risk-base","risk-stress","fixed-base","fixed-stress"))
        lines.append("| " + " | ".join(cells) + " |")
    lines.extend(["", "## 召回与时效", "",
                  "| 检索方式 | 搜索均分 | 涨跌准确率 | 每题有效查询 | 去重证据数 | 发布时间距截止时点中位数 | 截止前 72 小时内占比 |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for batch in (groups[:3],groups[3:]):
        rows = [r for g in batch for r in g["results"]]
        ages = [age for g in batch for age in g["ages"]]
        label = batch[0]["entry"]["label"]
        lines.append(f"| {label} | {sum(r['search_score'] for r in rows)/90:.2f} | {sum(r['direction_correct'] for r in rows)/90:.1%} | {sum(r['queries'] for r in rows)/90:.2f} | {len(ages)} | {median(ages):.1f} 天 | {sum(v <= 3 for v in ages)/len(ages):.1%} |")
    lines += ["", "查询次数仅统计通过参数校验的新闻查询。关键词组在每题内按新闻 ID 去重，向量组按段落 ID 去重。时效按返回证据的发布时间计算，历史回补版本保留原标记。每组各 90 题，收益率按品种分别报告。",
              "", "向量组按相似度排序，时间门控制最晚可用时点，未对较近新闻另加权。两组均由语义审核模型复核后返回证据。", "",
              "[逐题记录](cases.csv) · [运行与核验记录](README.md) · [实验清单](manifest.json)", ""]
    (directory / "comparison.md").write_text("\n".join(lines),encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    report(parser.parse_args().directory)
