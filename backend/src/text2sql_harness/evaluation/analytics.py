from __future__ import annotations

from collections import defaultdict

from text2sql_harness.experiments.persistence import get_metrics, get_predictions, list_runs
from text2sql_harness.evaluation.run_analysis import _percentile, run_analysis
from text2sql_harness.bad_cases.replay import list_bad_cases


def _metric_map(run_id: str) -> dict[str, float]:
    return {item["metric_name"]: item["value"] for item in get_metrics(run_id)}


def run_history(benchmark_id: str | None = None, limit: int = 50, include_incomplete: bool = False) -> dict:
    rows = []
    for run in reversed(list_runs()):
        if benchmark_id and run.get("benchmark_id") != benchmark_id:
            continue
        if not include_incomplete and run.get("status") != "completed":
            continue
        metrics = _metric_map(run["run_id"])
        predictions = get_predictions(run["run_id"])
        latencies = [float(item.get("latency_ms") or 0) for item in predictions]
        total = len(predictions)
        rows.append({
            "run_id": run["run_id"],
            "started_at": run.get("started_at"),
            "benchmark_id": run.get("benchmark_id"),
            "template_id": run.get("template_id"),
            "retrieval": run.get("schema_retrieval_strategy"),
            "adapter": run.get("generation_adapter"),
            "status": run.get("status"),
            "execution_accuracy": metrics.get("execution_accuracy", 0),
            "valid_sql_rate": metrics.get("valid_sql_rate", 0),
            "latency_avg": metrics.get("latency", 0),
            "latency_p50": _percentile(latencies, 0.5),
            "latency_p95": _percentile(latencies, 0.95),
            "bad_case_count": len(list_bad_cases(run_id=run["run_id"])),
            "correction_rate": sum(1 for item in predictions if item.get("correction_used")) / total if total else 0,
            "adapter_success_count": sum(1 for item in predictions if item.get("generated_sql")),
            "adapter_failure_count": sum(1 for item in predictions if not item.get("generated_sql")),
            "annotation": run.get("annotation") or "",
            "annotation_updated_at": run.get("annotation_updated_at"),
        })
    rows = rows[-limit:]
    if rows:
        best_accuracy = max(row["execution_accuracy"] for row in rows)
        worst_accuracy = min(row["execution_accuracy"] for row in rows)
        previous = None
        for row in rows:
            row["rank_marker"] = "best" if row["execution_accuracy"] == best_accuracy else "worst" if row["execution_accuracy"] == worst_accuracy else "middle"
            row["delta_execution_accuracy"] = 0 if previous is None else row["execution_accuracy"] - previous["execution_accuracy"]
            row["delta_latency_p95"] = 0 if previous is None else row["latency_p95"] - previous["latency_p95"]
            row["delta_valid_sql_rate"] = 0 if previous is None else row["valid_sql_rate"] - previous["valid_sql_rate"]
            row["regression_flags"] = []
            if previous is not None and row["delta_execution_accuracy"] < -0.05:
                row["regression_flags"].append("accuracy_drop")
            if previous is not None and row["delta_latency_p95"] > max(100, previous["latency_p95"] * 0.2):
                row["regression_flags"].append("latency_rise")
            if previous is not None and row["delta_valid_sql_rate"] < -0.05:
                row["regression_flags"].append("valid_sql_drop")
            previous = row
    return {"runs": rows}


def _matrix(predictions: list[dict], x_key: str, y_key: str, default: str = "unknown") -> dict:
    x_values: list[str] = []
    y_values: list[str] = []
    counts: dict[tuple[str, str], int] = defaultdict(int)
    for item in predictions:
        xs = item.get(x_key) if x_key == "tags" else [item.get(x_key) or default]
        ys = item.get(y_key) if y_key == "tags" else [item.get(y_key) or default]
        for x in xs or [default]:
            for y in ys or [default]:
                x_name = str(x or default)
                y_name = str(y or default)
                if x_name not in x_values:
                    x_values.append(x_name)
                if y_name not in y_values:
                    y_values.append(y_name)
                counts[(x_name, y_name)] += 1
    return {"x": x_values, "y": y_values, "data": [[x_values.index(x), y_values.index(y), value] for (x, y), value in counts.items()]}


def error_taxonomy(run_ids: list[str] | None = None, benchmark_id: str | None = None) -> dict:
    selected = []
    for run in list_runs():
        if run_ids and run["run_id"] not in run_ids:
            continue
        if benchmark_id and run.get("benchmark_id") != benchmark_id:
            continue
        selected.extend(get_predictions(run["run_id"]))
    predictions = [{**item, "error_type": item.get("error_type") or "correct", "retrieval": run_analysis(item["run_id"]).get("run", {}).get("schema_retrieval_strategy", "")} for item in selected]
    failed = [item for item in predictions if item.get("error_type") != "correct"]
    table_counts: dict[str, int] = defaultdict(int)
    column_counts: dict[str, int] = defaultdict(int)
    for item in failed:
        for table in item.get("retrieved_tables") or []:
            table_counts[str(table)] += 1
        for column in item.get("retrieved_columns") or []:
            column_counts[str(column)] += 1
    schema_miss = [item for item in failed if item.get("error_type") == "schema_linking_error" or "unknown_column" in " ".join(item.get("validation_errors") or [])]
    return {
        "error_by_difficulty": _matrix(predictions, "error_type", "difficulty"),
        "error_by_tag": _matrix(predictions, "error_type", "tags"),
        "error_by_retrieval": _matrix(predictions, "error_type", "retrieval"),
        "semantic_error_breakdown": _matrix([{**item, "semantic": (item.get("semantic_error") or {}).get("semantic_error_type") or "none"} for item in predictions], "semantic", "difficulty"),
        "top_failed_tables": [{"name": key, "value": value} for key, value in sorted(table_counts.items(), key=lambda pair: -pair[1])[:10]],
        "top_failed_columns": [{"name": key, "value": value} for key, value in sorted(column_counts.items(), key=lambda pair: -pair[1])[:10]],
        "schema_linking_miss_analysis": [{"question_id": item["question_id"], "error_type": item.get("error_type"), "validation_errors": item.get("validation_errors", [])} for item in schema_miss[:50]],
    }


def impact_analysis(run_ids: list[str]) -> dict:
    rows = []
    for run_id in run_ids:
        analysis = run_analysis(run_id)
        run = analysis.get("run") or {}
        rows.append({**analysis["kpis"], "run_id": run_id, "template_id": run.get("template_id", ""), "retrieval": run.get("schema_retrieval_strategy", ""), "adapter": run.get("generation_adapter", ""), "self_correction": bool((run.get("run_config") or {}).get("self_correction"))})
    def rank(key: str) -> list[dict]:
        grouped: dict[str, list[dict]] = defaultdict(list)
        for row in rows:
            grouped[str(row.get(key) or "unknown")].append(row)
        return [{"name": name, "runs": len(items), "execution_accuracy": sum(item["execution_accuracy"] for item in items) / len(items), "avg_latency": sum(item["avg_latency"] for item in items) / len(items)} for name, items in grouped.items()]
    sorted_rows = sorted(rows, key=lambda item: item["execution_accuracy"])
    previous = sorted_rows[0]["execution_accuracy"] if sorted_rows else 0
    waterfall = []
    for row in sorted_rows:
        waterfall.append({"run_id": row["run_id"], "value": row["execution_accuracy"] - previous, "execution_accuracy": row["execution_accuracy"]})
        previous = row["execution_accuracy"]
    return {
        "prompt_template_ranking": sorted(rank("template_id"), key=lambda item: -item["execution_accuracy"]),
        "retrieval_strategy_ranking": sorted(rank("retrieval"), key=lambda item: -item["execution_accuracy"]),
        "adapter_ranking": sorted(rank("adapter"), key=lambda item: -item["execution_accuracy"]),
        "self_correction_comparison": rank("self_correction"),
        "accuracy_waterfall": waterfall,
        "pareto": [{"run_id": row["run_id"], "latency": row["avg_latency"], "accuracy": row["execution_accuracy"], "template_id": row["template_id"], "retrieval": row["retrieval"], "adapter": row["adapter"]} for row in rows],
    }


def model_observability(run_ids: list[str] | None = None) -> dict:
    rows = []
    for run in list_runs():
        if run_ids and run["run_id"] not in run_ids:
            continue
        analysis = run_analysis(run["run_id"])
        predictions = get_predictions(run["run_id"])
        parse_failures = [item for item in predictions if item.get("raw_response_preview") and not item.get("generated_sql")]
        extraction_failures = [item for item in predictions if item.get("raw_response_preview") and item.get("validation_status") == "generation_error"]
        timeout_rows = [item for item in predictions if "timeout" in (item.get("execution_error") or "").lower()]
        rows.append({
            "run_id": run["run_id"],
            "adapter": run.get("generation_adapter"),
            "template_id": run.get("template_id"),
            "retrieval": run.get("schema_retrieval_strategy"),
            "started_at": run.get("started_at"),
            "status": run.get("status"),
            **analysis["adapter_observability"],
            "health": "healthy" if run.get("status") == "completed" and not parse_failures else "degraded",
            "parse_failure_examples": [{"question_id": item["question_id"], "raw_response_preview": item.get("raw_response_preview", "")} for item in parse_failures[:5]],
            "sql_extraction_failure_examples": [{"question_id": item["question_id"], "raw_response_preview": item.get("raw_response_preview", ""), "errors": item.get("validation_errors", [])} for item in extraction_failures[:5]],
            "timeout_retry_details": [{"question_id": item["question_id"], "execution_error": item.get("execution_error", ""), "attempt_index": item.get("attempt_index", 0)} for item in timeout_rows[:20]],
            "adapter_config_sample": predictions[0].get("adapter_config", {}) if predictions else {},
            "token_usage_total": sum(int((item.get("token_usage") or {}).get("total_tokens") or 0) for item in predictions),
            "cost_estimate": sum(float(item.get("cost_estimate") or 0) for item in predictions),
        })
    config_keys = sorted({key for row in rows for key in (row.get("adapter_config_sample") or {}).keys()})
    return {
        "runs": rows,
        "health_timeline": [{"run_id": row["run_id"], "started_at": row.get("started_at"), "adapter": row.get("adapter"), "health": row.get("health")} for row in rows],
        "adapter_config_diff": [{"run_id": row["run_id"], **{key: (row.get("adapter_config_sample") or {}).get(key, "") for key in config_keys}} for row in rows],
    }


def llm_effectiveness(run_ids: list[str] | None = None) -> dict:
    rows = []
    examples = {"parse_failures": [], "repair_examples": [], "self_correction_examples": []}
    for run in list_runs():
        if run_ids and run["run_id"] not in run_ids:
            continue
        predictions = get_predictions(run["run_id"])
        total = len(predictions)
        metrics = _metric_map(run["run_id"])
        outcomes = [(item.get("adapter_config") or {}).get("extraction_outcome") or "unknown" for item in predictions]
        repaired = sum(1 for outcome in outcomes if outcome == "repaired_sql")
        failed = sum(1 for outcome in outcomes if outcome == "failed_extraction")
        corrected = [item for item in predictions if item.get("correction_used")]
        latencies = [float(item.get("latency_ms") or 0) for item in predictions]
        row = {
            "run_id": run["run_id"],
            "adapter": run.get("generation_adapter"),
            "template_id": run.get("template_id"),
            "retrieval": run.get("schema_retrieval_strategy"),
            "execution_accuracy": metrics.get("execution_accuracy", 0),
            "valid_sql_rate": metrics.get("valid_sql_rate", 0),
            "parse_failure_rate": failed / total if total else 0,
            "repair_success_rate": repaired / total if total else 0,
            "self_correction_rate": len(corrected) / total if total else 0,
            "latency_p50": _percentile(latencies, 0.5),
            "latency_p95": _percentile(latencies, 0.95),
            "bad_case_count": len(list_bad_cases(run_id=run["run_id"])),
            "extraction_outcomes": {name: outcomes.count(name) for name in sorted(set(outcomes))},
        }
        rows.append(row)
        examples["parse_failures"].extend([
            {"run_id": run["run_id"], "question_id": item["question_id"], "raw_response_preview": item.get("raw_response_preview", "")}
            for item in predictions
            if (item.get("adapter_config") or {}).get("extraction_outcome") == "failed_extraction"
        ][:5])
        examples["repair_examples"].extend([
            {"run_id": run["run_id"], "question_id": item["question_id"], "raw_response_preview": item.get("raw_response_preview", ""), "sanitized_response": item.get("sanitized_response", "")}
            for item in predictions
            if (item.get("adapter_config") or {}).get("extraction_outcome") == "repaired_sql"
        ][:5])
        examples["self_correction_examples"].extend([
            {"run_id": run["run_id"], "question_id": item["question_id"], "correction_reason": item.get("correction_reason", "")}
            for item in corrected[:5]
        ])
    best = max(rows, key=lambda item: item["execution_accuracy"], default=None)
    return {
        "runs": rows,
        "best_run_id": best["run_id"] if best else "",
        "summary": {
            "run_count": len(rows),
            "avg_execution_accuracy": sum(item["execution_accuracy"] for item in rows) / len(rows) if rows else 0,
            "avg_valid_sql_rate": sum(item["valid_sql_rate"] for item in rows) / len(rows) if rows else 0,
            "avg_parse_failure_rate": sum(item["parse_failure_rate"] for item in rows) / len(rows) if rows else 0,
            "avg_repair_success_rate": sum(item["repair_success_rate"] for item in rows) / len(rows) if rows else 0,
        },
        "examples": examples,
        "pareto": [{"run_id": item["run_id"], "latency": item["latency_p95"], "accuracy": item["execution_accuracy"], "adapter": item["adapter"]} for item in rows],
    }
