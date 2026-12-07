from collections import defaultdict
from copy import deepcopy
import json
import math
import re
FORECAST_FIELDS = ('direction', 'return_pct', 'high', 'low')

def structured_output(output):
    """Accept one explicit JSON answer, including a fenced answer after prose."""
    if not isinstance(output, str):
        return output
    text = output.strip()
    try:
        return json.loads(text)
    except ValueError:
        pass
    blocks = re.findall(r"```(?:json)?\s*\n?(.*?)```", text, flags=re.S | re.I)
    parsed = []
    for block in blocks:
        try:
            value = json.loads(block.strip())
        except ValueError:
            continue
        if isinstance(value, dict):
            parsed.append(value)
    forecasts = [value for value in parsed if not set(FORECAST_FIELDS) - set(value)]
    if len(forecasts) == 1:
        return forecasts[0]
    if len(parsed) == 1 and not forecasts:
        return parsed[0]
    raise ValueError("模型必须返回唯一、完整的具名 JSON 预测")

def finite_price(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("模型必须输出唯一有限数值价格")
    return float(value)

def extract_price(output):
    """Extract one answer without substituting a baseline for invalid output."""
    if isinstance(output, str):
        text = output.strip()
        if text.startswith("```") and text.endswith("```"):
            text = re.sub(r"^```(?:json)?\s*", "", text, count=1, flags=re.I)[:-3].strip()
        try:
            output = json.loads(text)
        except ValueError:
            tokens = re.findall(r"(?<![\w.])[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?(?![\w.])", text)
            if len(tokens) != 1:
                raise ValueError("无法从模型输出提取唯一价格") from None
            output = float(tokens[0])
    if isinstance(output, dict):
        if "predicted_price" not in output:
            raise ValueError("模型输出缺少 predicted_price")
        output = output["predicted_price"]
    return finite_price(output)

def evaluate_answer(output, actual_price):
    if isinstance(actual_price, dict):
        return evaluate_forecast(output, actual_price)
    predicted = extract_price(output)
    actual = finite_price(actual_price)
    absolute_error = abs(predicted - actual)
    if not math.isfinite(absolute_error):
        raise ValueError("价格误差超出有限数值范围")
    return {"predicted_price": predicted, "actual_price": actual,
            "absolute_error": absolute_error}

def extract_forecast(output, current_price=None):
    """The four answers are named fields; never guess among free-form numbers."""
    if isinstance(output, str):
        try:
            output = structured_output(output)
        except ValueError:
            raise ValueError("模型必须返回四项具名结构化预测") from None
    if not isinstance(output, dict) or set(FORECAST_FIELDS) - set(output):
        raise ValueError("模型输出缺少方向、收盘涨跌幅、最高价或最低价")
    direction = output["direction"]
    if direction not in ("up", "down", "flat"):
        raise ValueError("方向必须为 up、down 或 flat")
    def forecast_number(value):
        # Some otherwise usable providers serialize numeric JSON fields as
        # strings (for example "100.30").  Accept only a bare finite numeric
        # string; prose, units, and ambiguous numbers remain invalid.
        if isinstance(value, str):
            text = value.strip()
            if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", text):
                raise ValueError("预测字段必须是有限数值")
            value = float(text)
        return finite_price(value)
    result = {"direction": direction,
              **{field: forecast_number(output[field]) for field in ("return_pct", "high", "low")}}
    expected_direction = "up" if result["return_pct"] > 0 else "down" if result["return_pct"] < 0 else "flat"
    if direction != expected_direction:
        raise ValueError("预测方向与收盘涨跌幅符号不一致")
    if result["high"] < result["low"]:
        raise ValueError("预测最高价不得低于最低价")
    if current_price is not None:
        close = finite_price(current_price) * (1 + result["return_pct"] / 100)
        margin = max(abs(close), abs(result["high"]), abs(result["low"]), 1) * 1e-9
        if not math.isfinite(close) or close < result["low"] - margin or close > result["high"] + margin:
            raise ValueError("收盘涨跌幅隐含的预测收盘价不在预测高低点之间")
    return result

def evaluate_forecast(output, actual, current_price=None):
    predicted = extract_forecast(output, current_price)
    truth = extract_forecast(actual)
    errors = {field: abs(predicted[field] - truth[field]) for field in ("return_pct", "high", "low")}
    if not all(math.isfinite(value) for value in errors.values()):
        raise ValueError("预测误差超出有限数值范围")
    retained = {**truth, **{key: actual[key] for key in ("close", "target_date") if key in actual}}
    return {"predicted": predicted, "actual": retained,
            "direction_correct": predicted["direction"] == truth["direction"], "absolute_errors": errors,
            **{"predicted_" + key: value for key, value in predicted.items()},
            **{"actual_" + key: value for key, value in retained.items()}}

def aggregate_metrics(cases, questions, protocol):
    expected = defaultdict(list)
    for question in questions:
        expected[(question["family"], question["currency"], question["unit"])].append(question["case_id"])
    rows = {row["case_id"]: row for row in cases}
    metrics = []
    modern = any(question.get("mode") in ("backtest", "live") or question.get("series_type") == "dominant_continuous"
                 for question in questions) or any(isinstance(row.get("predicted"), dict) for row in cases)
    for (family, currency, unit), identifiers in expected.items():
        good = [rows[key] for key in identifiers if key in rows and rows[key].get("status") == "success"]
        failed = sum(key in rows and rows[key].get("status") == "failed" for key in identifiers)
        if modern:
            pending = sum(key in rows and rows[key].get("status") == "predicted_pending" for key in identifiers)
            correct = sum(row.get("direction_correct") is True for row in good)
            metrics.append({"family": family, "currency": currency, "unit": unit,
                            "direction_accuracy": correct / len(good) if good else None, "correct": correct,
                            "return_pct_mae": sum(row["absolute_errors"]["return_pct"] for row in good) / len(good) if good else None,
                            "high_mae": sum(row["absolute_errors"]["high"] for row in good) / len(good) if good else None,
                            "low_mae": sum(row["absolute_errors"]["low"] for row in good) / len(good) if good else None,
                            "return_pct_unit": "百分点", "count": len(good), "total": len(identifiers),
                            "pending": pending, "failed": failed, "coverage": len(good) / len(identifiers),
                            "eligible_for_ranking": len(good) == len(identifiers),
                            "protocol": protocol})
            continue
        metrics.append({"family": family, "currency": currency, "unit": unit,
                        "mae": sum(row["absolute_error"] for row in good) / len(good) if good else None,
                        "count": len(good), "total": len(identifiers), "failed": failed,
                        "coverage": len(good) / len(identifiers),
                        "eligible_for_ranking": len(good) == len(identifiers),
                        "metric": "MAE", "lower_is_better": True})
    return metrics
