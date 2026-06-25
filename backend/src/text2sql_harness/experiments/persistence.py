import json

from text2sql_harness.db.connection import connect


def list_runs() -> list[dict]:
    conn = connect()
    rows = conn.execute(
        """
        SELECT
          run_id, benchmark_id, template_id, schema_retrieval_strategy, generation_adapter,
          status, started_at, finished_at, total_questions, completed_questions,
          failed_questions, cancel_requested, run_config_json, error_message,
          annotation, annotation_updated_at
        FROM evaluation_runs
        ORDER BY started_at DESC
        """
    ).fetchall()
    conn.close()
    keys = [
        "run_id", "benchmark_id", "template_id", "schema_retrieval_strategy", "generation_adapter",
        "status", "started_at", "finished_at", "total_questions", "completed_questions",
        "failed_questions", "cancel_requested", "run_config_json", "error_message",
        "annotation", "annotation_updated_at",
    ]
    items = []
    for row in rows:
        item = dict(zip(keys, row))
        item["run_config"] = json.loads(item.pop("run_config_json") or "{}")
        total = item.get("total_questions") or 0
        item["progress"] = (item.get("completed_questions") or 0) / total if total else 0
        items.append(item)
    return items


def get_run(run_id: str) -> dict | None:
    return next((run for run in list_runs() if run["run_id"] == run_id), None)


def update_run_annotation(run_id: str, annotation: str) -> dict:
    conn = connect()
    conn.execute(
        "UPDATE evaluation_runs SET annotation = ?, annotation_updated_at = CURRENT_TIMESTAMP WHERE run_id = ?",
        [annotation, run_id],
    )
    conn.close()
    return get_run(run_id) or {}


def get_metrics(run_id: str) -> list[dict]:
    conn = connect()
    rows = conn.execute("SELECT metric_name, value FROM metrics WHERE run_id = ? ORDER BY metric_name", [run_id]).fetchall()
    conn.close()
    return [{"metric_name": row[0], "value": row[1]} for row in rows]


def get_predictions(run_id: str) -> list[dict]:
    conn = connect()
    rows = conn.execute(
        """
        SELECT
          p.prediction_id, p.run_id, p.question_id, q.question, q.gold_sql, q.difficulty, q.tags_json,
          p.generated_sql, p.validation_status, p.validation_errors_json, p.execution_status,
          p.execution_result_hash, p.latency_ms, p.prompt_text, p.retrieved_tables_json,
          p.retrieved_columns_json, p.error_type, p.execution_error, p.generated_result_json,
          p.gold_result_json, p.generated_row_count, p.gold_row_count, p.mismatch_reason,
          p.adapter_latency_ms, p.raw_response_preview, p.sanitized_response, p.token_usage_json,
          p.cost_estimate, p.adapter_config_json, p.attempt_index, p.correction_used,
          p.correction_reason, p.parent_prediction_id, p.semantic_error_json
        FROM predictions p
        JOIN questions q ON q.question_id = p.question_id
        WHERE p.run_id = ?
        ORDER BY p.question_id
        """,
        [run_id],
    ).fetchall()
    conn.close()
    keys = [
        "prediction_id", "run_id", "question_id", "question", "gold_sql", "difficulty", "tags_json",
        "generated_sql", "validation_status", "validation_errors_json", "execution_status",
        "execution_result_hash", "latency_ms", "prompt_text", "retrieved_tables_json",
        "retrieved_columns_json", "error_type", "execution_error", "generated_result_json",
        "gold_result_json", "generated_row_count", "gold_row_count", "mismatch_reason",
        "adapter_latency_ms", "raw_response_preview", "sanitized_response", "token_usage_json",
        "cost_estimate", "adapter_config_json", "attempt_index", "correction_used",
        "correction_reason", "parent_prediction_id", "semantic_error_json",
    ]
    items = []
    for row in rows:
        item = dict(zip(keys, row))
        item["validation_errors"] = json.loads(item.pop("validation_errors_json") or "[]")
        item["tags"] = json.loads(item.pop("tags_json") or "[]")
        item["retrieved_tables"] = json.loads(item.pop("retrieved_tables_json") or "[]")
        item["retrieved_columns"] = json.loads(item.pop("retrieved_columns_json") or "[]")
        item["generated_result_preview"] = json.loads(item.pop("generated_result_json") or "[]")
        item["gold_result_preview"] = json.loads(item.pop("gold_result_json") or "[]")
        item["token_usage"] = json.loads(item.pop("token_usage_json") or "{}")
        item["adapter_config"] = json.loads(item.pop("adapter_config_json") or "{}")
        item["semantic_error"] = json.loads(item.pop("semantic_error_json") or "{}")
        items.append(item)
    return items
