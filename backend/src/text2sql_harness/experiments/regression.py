import json

from text2sql_harness.bad_cases.replay import list_bad_cases, mark_regression
from text2sql_harness.db.connection import connect
from text2sql_harness.experiments.persistence import get_predictions
from text2sql_harness.experiments.queue import enqueue_run
from text2sql_harness.utils.ids import new_id


def create_suite(name: str, description: str = "", benchmark_id: str = "sample", case_ids: list[str] | None = None, filters: dict | None = None) -> dict:
    filters = filters or {}
    selected = case_ids or [case["case_id"] for case in list_bad_cases(
        filters.get("run_id"),
        filters.get("case_type"),
        filters.get("replay_status"),
        filters.get("difficulty"),
        filters.get("tag"),
        filters.get("table"),
        filters.get("semantic_error_type"),
    )]
    suite_id = new_id("suite")
    conn = connect()
    conn.execute(
        "INSERT INTO regression_suites VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)",
        [suite_id, name, description, benchmark_id, json.dumps(selected)],
    )
    conn.close()
    for case_id in selected:
        mark_regression(case_id, True, suite_id)
    return get_suite(suite_id) or {"suite_id": suite_id, "case_ids": selected}


def list_suites() -> list[dict]:
    conn = connect()
    rows = conn.execute(
        "SELECT suite_id, name, description, benchmark_id, case_ids_json, created_at FROM regression_suites ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    keys = ["suite_id", "name", "description", "benchmark_id", "case_ids_json", "created_at"]
    items = []
    for row in rows:
        item = dict(zip(keys, row))
        item["case_ids"] = json.loads(item.pop("case_ids_json") or "[]")
        item["case_count"] = len(item["case_ids"])
        items.append(item)
    return items


def get_suite(suite_id: str) -> dict | None:
    return next((suite for suite in list_suites() if suite["suite_id"] == suite_id), None)


def run_suite(suite_id: str, template_id: str, schema_retrieval_strategy: str, generation_adapter: str, self_correction: bool = False) -> dict:
    suite = get_suite(suite_id)
    if not suite:
        raise ValueError("Regression suite not found")
    cases = [case for case in list_bad_cases() if case["case_id"] in set(suite["case_ids"])]
    benchmark_id = f"regression_{suite_id}"
    conn = connect()
    conn.execute("INSERT OR REPLACE INTO benchmarks VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)", [benchmark_id, f"Regression {suite['name']}", "regression_suite", f"Generated from {suite_id}."])
    for case in cases:
        row = conn.execute(
            "SELECT question_id, database_id, question, gold_sql, difficulty, tags_json FROM questions WHERE question_id = ?",
            [case["question_id"]],
        ).fetchone()
        if row:
            conn.execute(
                "INSERT OR REPLACE INTO questions VALUES (?, ?, ?, ?, ?, ?, ?)",
                [row[0], benchmark_id, row[1], row[2], row[3], row[4], row[5]],
            )
    conn.close()
    return enqueue_run({
        "benchmark_id": benchmark_id,
        "template_id": template_id,
        "schema_retrieval_strategy": schema_retrieval_strategy,
        "generation_adapter": generation_adapter,
        "limit": len(cases) or 1,
        "self_correction": self_correction,
        "regression_suite_id": suite_id,
    })


def compare_suite_runs(suite_id: str, before: str, after: str) -> dict:
    suite = get_suite(suite_id)
    if not suite:
        raise ValueError("Regression suite not found")
    before_predictions = {item["question_id"]: item for item in get_predictions(before)}
    after_predictions = {item["question_id"]: item for item in get_predictions(after)}
    fixed = []
    still_failing = []
    newly_broken = []
    for question_id, after_item in after_predictions.items():
        before_ok = before_predictions.get(question_id, {}).get("execution_status") == "success" and not before_predictions.get(question_id, {}).get("error_type")
        after_ok = after_item.get("execution_status") == "success" and not after_item.get("error_type")
        if not before_ok and after_ok:
            fixed.append(question_id)
        elif not before_ok and not after_ok:
            still_failing.append(question_id)
        elif before_ok and not after_ok:
            newly_broken.append(question_id)
    return {"suite_id": suite_id, "before": before, "after": after, "fixed": fixed, "still_failing": still_failing, "newly_broken": newly_broken}
