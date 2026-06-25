from concurrent.futures import ThreadPoolExecutor
import json

from text2sql_harness.db.connection import connect, init_schema
from text2sql_harness.experiments.events import add_event
from text2sql_harness.experiments.runner import run_evaluation
from text2sql_harness.utils.ids import new_id

executor = ThreadPoolExecutor(max_workers=1)


def enqueue_run(config: dict) -> dict:
    conn = connect()
    init_schema(conn)
    run_id = new_id("run")
    conn.execute(
        """
        INSERT INTO evaluation_runs (
          run_id, benchmark_id, template_id, schema_retrieval_strategy, generation_adapter,
          status, started_at, finished_at, total_questions, completed_questions,
          failed_questions, cancel_requested, run_config_json, error_message
        )
        VALUES (?, ?, ?, ?, ?, 'queued', CURRENT_TIMESTAMP, NULL, 0, 0, 0, FALSE, ?, '')
        """,
        [
            run_id,
            config["benchmark_id"],
            config["template_id"],
            config["schema_retrieval_strategy"],
            config["generation_adapter"],
            json.dumps(config),
        ],
    )
    conn.close()
    add_event(run_id, "queued", "Run queued")
    executor.submit(_run_worker, run_id, config)
    return {"run_id": run_id, "status": "queued"}


def _run_worker(run_id: str, config: dict) -> None:
    try:
        run_evaluation(
            config["benchmark_id"],
            config["template_id"],
            config["schema_retrieval_strategy"],
            config["generation_adapter"],
            config.get("limit", 20),
            config.get("self_correction", False),
            run_id=run_id,
        )
    except Exception as exc:
        conn = connect()
        conn.execute("UPDATE evaluation_runs SET status = 'failed', error_message = ?, finished_at = CURRENT_TIMESTAMP WHERE run_id = ?", [str(exc), run_id])
        conn.close()
        add_event(run_id, "failed", str(exc))


def cancel_run(run_id: str) -> dict:
    conn = connect()
    conn.execute("UPDATE evaluation_runs SET cancel_requested = TRUE, status = CASE WHEN status = 'queued' THEN 'cancelled' ELSE status END WHERE run_id = ?", [run_id])
    conn.close()
    add_event(run_id, "cancel_requested", "Cancellation requested")
    return {"run_id": run_id, "cancel_requested": True}


def run_progress(run_id: str) -> dict:
    conn = connect()
    row = conn.execute(
        "SELECT run_id, status, total_questions, completed_questions, failed_questions, cancel_requested, error_message FROM evaluation_runs WHERE run_id = ?",
        [run_id],
    ).fetchone()
    conn.close()
    if not row:
        return {}
    keys = ["run_id", "status", "total_questions", "completed_questions", "failed_questions", "cancel_requested", "error_message"]
    item = dict(zip(keys, row))
    total = item["total_questions"] or 0
    item["progress"] = (item["completed_questions"] / total) if total else 0
    return item
