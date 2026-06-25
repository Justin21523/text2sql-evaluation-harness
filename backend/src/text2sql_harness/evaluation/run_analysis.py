from __future__ import annotations

from statistics import median

from text2sql_harness.bad_cases.replay import list_bad_cases
from text2sql_harness.experiments.ablation import compare_runs
from text2sql_harness.experiments.persistence import get_metrics, get_predictions, get_run


def _count(items: list[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in items:
        key = item or "unknown"
        counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items(), key=lambda pair: (-pair[1], pair[0])))


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, round((len(ordered) - 1) * pct))
    return ordered[idx]


def _latency_histogram(values: list[float]) -> list[dict]:
    buckets = [(0, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 5000), (5000, float("inf"))]
    rows = []
    for start, end in buckets:
        label = f"{start}-{int(end)}ms" if end != float("inf") else "5000ms+"
        rows.append({"bucket": label, "count": sum(1 for value in values if start <= value < end)})
    return rows


def _sample_ids(predictions: list[dict], limit: int = 5) -> list[str]:
    return [str(item.get("question_id")) for item in predictions[:limit]]


def _group_rate(predictions: list[dict], key: str) -> list[dict]:
    grouped: dict[str, dict[str, int]] = {}
    samples: dict[str, list[dict]] = {}
    for prediction in predictions:
        values = prediction.get(key) if key == "tags" else [prediction.get(key) or "unknown"]
        for value in values or ["unknown"]:
            group_key = str(value)
            item = grouped.setdefault(group_key, {"total": 0, "correct": 0})
            samples.setdefault(group_key, []).append(prediction)
            item["total"] += 1
            if not prediction.get("error_type"):
                item["correct"] += 1
    return [
        {"name": name, "total": stats["total"], "accuracy": stats["correct"] / stats["total"] if stats["total"] else 0, "sample_question_ids": _sample_ids(samples.get(name, []))}
        for name, stats in sorted(grouped.items(), key=lambda pair: pair[0])
    ]


def _table_rate(predictions: list[dict]) -> list[dict]:
    grouped: dict[str, dict[str, int]] = {}
    samples: dict[str, list[dict]] = {}
    for prediction in predictions:
        for table in prediction.get("retrieved_tables") or ["none"]:
            group_key = str(table)
            item = grouped.setdefault(group_key, {"total": 0, "correct": 0})
            samples.setdefault(group_key, []).append(prediction)
            item["total"] += 1
            if not prediction.get("error_type"):
                item["correct"] += 1
    return [
        {"name": name, "total": stats["total"], "accuracy": stats["correct"] / stats["total"] if stats["total"] else 0, "sample_question_ids": _sample_ids(samples.get(name, []))}
        for name, stats in sorted(grouped.items(), key=lambda pair: (-pair[1]["total"], pair[0]))
    ]


def _distribution_with_samples(predictions: list[dict], key: str, default: str = "unknown") -> list[dict]:
    grouped: dict[str, list[dict]] = {}
    for prediction in predictions:
        values = prediction.get(key) if key == "tags" else [prediction.get(key) or default]
        for value in values or [default]:
            grouped.setdefault(str(value or default), []).append(prediction)
    return [
        {"name": name, "value": len(items), "sample_question_ids": _sample_ids(items)}
        for name, items in sorted(grouped.items(), key=lambda pair: (-len(pair[1]), pair[0]))
    ]


def run_analysis(run_id: str) -> dict:
    run = get_run(run_id)
    predictions = get_predictions(run_id)
    metrics = {item["metric_name"]: item["value"] for item in get_metrics(run_id)}
    bad_cases = list_bad_cases(run_id=run_id)
    latencies = [float(item.get("latency_ms") or 0) for item in predictions]
    failed = [item for item in predictions if item.get("error_type")]
    correction_count = sum(1 for item in predictions if item.get("correction_used"))
    semantic_types = [
        (item.get("semantic_error") or {}).get("semantic_error_type") or ""
        for item in predictions
    ]
    total = len(predictions)
    return {
        "run": run,
        "metrics_map": metrics,
        "kpis": {
            "execution_accuracy": metrics.get("execution_accuracy", 0),
            "valid_sql_rate": metrics.get("valid_sql_rate", 0),
            "unsafe_rejection_rate": metrics.get("unsafe_rejection_rate", 0),
            "error_rate": metrics.get("error_rate", len(failed) / total if total else 0),
            "avg_latency": sum(latencies) / len(latencies) if latencies else 0,
            "correction_rate": correction_count / total if total else 0,
            "bad_case_count": len(bad_cases),
            "prediction_count": total,
        },
        "distributions": {
            "error_type": _count([item.get("error_type") or "correct" for item in predictions]),
            "semantic_error_type": _count([item or "none" for item in semantic_types]),
            "difficulty": _count([item.get("difficulty") or "unknown" for item in predictions]),
            "tags": _count([tag for item in predictions for tag in item.get("tags", [])]),
            "validation_status": _count([item.get("validation_status") or "unknown" for item in predictions]),
            "execution_status": _count([item.get("execution_status") or "unknown" for item in predictions]),
            "mismatch_reason": _count([item.get("mismatch_reason") or "matched" for item in predictions]),
        },
        "distribution_details": {
            "error_type": _distribution_with_samples([{**item, "error_type": item.get("error_type") or "correct"} for item in predictions], "error_type", "correct"),
            "difficulty": _distribution_with_samples(predictions, "difficulty"),
            "tags": _distribution_with_samples(predictions, "tags"),
            "retrieved_tables": [
                {"name": item["name"], "value": item["total"], "sample_question_ids": item.get("sample_question_ids", [])}
                for item in _table_rate(predictions)
            ],
        },
        "adapter_observability": {
            "adapter_latency_p50": _percentile([float(item.get("adapter_latency_ms") or 0) for item in predictions], 0.5),
            "adapter_latency_p95": _percentile([float(item.get("adapter_latency_ms") or 0) for item in predictions], 0.95),
            "generation_error_rate": sum(1 for item in predictions if item.get("validation_status") == "generation_error") / total if total else 0,
            "sql_extraction_failure_rate": sum(1 for item in predictions if not item.get("generated_sql")) / total if total else 0,
            "timeout_count": sum(1 for item in predictions if "timeout" in (item.get("execution_error") or "").lower()),
            "retry_count": sum(1 for item in predictions if int(item.get("attempt_index") or 0) > 0),
            "token_usage": {
                "prompt_tokens": sum(int((item.get("token_usage") or {}).get("prompt_tokens") or 0) for item in predictions),
                "completion_tokens": sum(int((item.get("token_usage") or {}).get("completion_tokens") or 0) for item in predictions),
                "total_tokens": sum(int((item.get("token_usage") or {}).get("total_tokens") or 0) for item in predictions),
            },
            "cost_estimate": sum(float(item.get("cost_estimate") or 0) for item in predictions),
        },
        "latency": {
            "avg": sum(latencies) / len(latencies) if latencies else 0,
            "p50": median(latencies) if latencies else 0,
            "p90": _percentile(latencies, 0.9),
            "p95": _percentile(latencies, 0.95),
            "min": min(latencies) if latencies else 0,
            "max": max(latencies) if latencies else 0,
            "histogram": _latency_histogram(latencies),
        },
        "groups": {
            "difficulty": _group_rate(predictions, "difficulty"),
            "tags": _group_rate(predictions, "tags"),
            "retrieved_tables": _table_rate(predictions),
        },
        "scatter": [
            {
                "question_id": item.get("question_id"),
                "prediction_id": item.get("prediction_id"),
                "run_id": item.get("run_id"),
                "question": item.get("question"),
                "latency_ms": item.get("latency_ms") or 0,
                "correct": not bool(item.get("error_type")),
                "error_type": item.get("error_type") or "correct",
                "difficulty": item.get("difficulty") or "unknown",
                "correction_used": bool(item.get("correction_used")),
            }
            for item in predictions
        ],
    }


def compare_analysis(run_ids: list[str]) -> dict:
    analyses = [run_analysis(run_id) for run_id in run_ids if run_id]
    return {
        "runs": analyses,
        "comparison": compare_runs(run_ids),
        "heatmap": [
            {
                "run_id": analysis["run"]["run_id"] if analysis.get("run") else "",
                "template_id": (analysis.get("run") or {}).get("template_id", ""),
                "retrieval": (analysis.get("run") or {}).get("schema_retrieval_strategy", ""),
                "adapter": (analysis.get("run") or {}).get("generation_adapter", ""),
                "execution_accuracy": analysis["kpis"]["execution_accuracy"],
                "valid_sql_rate": analysis["kpis"]["valid_sql_rate"],
                "avg_latency": analysis["kpis"]["avg_latency"],
                "bad_case_count": analysis["kpis"]["bad_case_count"],
            }
            for analysis in analyses
        ],
    }
