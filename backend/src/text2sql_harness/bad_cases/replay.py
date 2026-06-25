import csv
import io
import json

from text2sql_harness.db.connection import connect
from text2sql_harness.execution.result_comparator import execution_matches
from text2sql_harness.experiments.persistence import get_predictions


REVIEW_STATUSES = {"open", "reviewed", "ignored", "fixed", "needs_prompt", "needs_schema", "needs_model"}


def list_bad_cases(run_id: str | None = None, case_type: str | None = None, replay_status: str | None = None, difficulty: str | None = None, tag: str | None = None, table: str | None = None, semantic_error_type: str | None = None) -> list[dict]:
    conn = connect()
    query = "SELECT case_id, run_id, question_id, case_type, description, prompt_text, generated_sql, gold_sql, error_message, replay_status, review_status, notes, root_cause, review_history_json, is_regression, regression_suite_id FROM bad_cases"
    params: list[str] = []
    clauses: list[str] = []
    if run_id:
        clauses.append("run_id = ?")
        params.append(run_id)
    if case_type:
        clauses.append("case_type = ?")
        params.append(case_type)
    if replay_status:
        clauses.append("replay_status = ?")
        params.append(replay_status)
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    rows = conn.execute(query + " ORDER BY case_id", params).fetchall()
    conn.close()
    keys = ["case_id", "run_id", "question_id", "case_type", "description", "prompt_text", "generated_sql", "gold_sql", "error_message", "replay_status", "review_status", "notes", "root_cause", "review_history_json", "is_regression", "regression_suite_id"]
    items = []
    for row in rows:
        item = dict(zip(keys, row))
        item["review_history"] = json.loads(item.pop("review_history_json") or "[]")
        items.append(item)
    by_run: dict[str, dict[str, dict]] = {}
    enriched = []
    for item in items:
        run_predictions = by_run.setdefault(item["run_id"], {prediction["question_id"]: prediction for prediction in get_predictions(item["run_id"])})
        prediction = run_predictions.get(item["question_id"], {})
        merged = {
            **item,
            "difficulty": prediction.get("difficulty", ""),
            "tags": prediction.get("tags", []),
            "retrieved_tables": prediction.get("retrieved_tables", []),
            "retrieved_columns": prediction.get("retrieved_columns", []),
            "semantic_error": prediction.get("semantic_error", {}),
        }
        enriched.append(merged)
    if difficulty:
        enriched = [item for item in enriched if item.get("difficulty") == difficulty]
    if tag:
        enriched = [item for item in enriched if tag in item.get("tags", [])]
    if table:
        enriched = [item for item in enriched if table in item.get("retrieved_tables", [])]
    if semantic_error_type:
        enriched = [item for item in enriched if (item.get("semantic_error") or {}).get("semantic_error_type") == semantic_error_type]
    return enriched


def get_bad_case(case_id: str) -> dict | None:
    return next((case for case in list_bad_cases() if case["case_id"] == case_id), None)


def replay_bad_case(case_id: str) -> dict:
    case = get_bad_case(case_id)
    if not case:
        raise ValueError("Bad case not found")
    matched, status, error = execution_matches(case["generated_sql"], case["gold_sql"])
    replay_status = "passed" if matched else "failed"
    conn = connect()
    conn.execute("UPDATE bad_cases SET replay_status = ? WHERE case_id = ?", [replay_status, case_id])
    conn.close()
    return {"case_id": case_id, "replay_status": replay_status, "execution_status": status, "error": error}


def update_review(case_id: str, review_status: str, notes: str, root_cause: str = "") -> dict:
    if review_status not in REVIEW_STATUSES:
        raise ValueError(f"Unsupported review status: {review_status}")
    existing = get_bad_case(case_id)
    if not existing:
        raise ValueError("Bad case not found")
    history = list(existing.get("review_history") or [])
    history.append({"review_status": review_status, "notes": notes, "root_cause": root_cause, "event": "review_updated"})
    conn = connect()
    conn.execute(
        "UPDATE bad_cases SET review_status = ?, notes = ?, root_cause = ?, review_history_json = ? WHERE case_id = ?",
        [review_status, notes, root_cause, json.dumps(history), case_id],
    )
    conn.close()
    return get_bad_case(case_id) or {"case_id": case_id, "review_status": review_status, "notes": notes}


def mark_regression(case_id: str, is_regression: bool = True, regression_suite_id: str = "") -> dict:
    existing = get_bad_case(case_id)
    if not existing:
        raise ValueError("Bad case not found")
    conn = connect()
    conn.execute(
        "UPDATE bad_cases SET is_regression = ?, regression_suite_id = ? WHERE case_id = ?",
        [is_regression, regression_suite_id, case_id],
    )
    conn.close()
    return get_bad_case(case_id) or {"case_id": case_id, "is_regression": is_regression}


def reviewed_cases_csv() -> str:
    output = io.StringIO()
    fields = ["case_id", "run_id", "question_id", "case_type", "review_status", "root_cause", "notes", "is_regression"]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for case in list_bad_cases():
        if case.get("review_status") and case.get("review_status") != "open":
            writer.writerow({field: case.get(field, "") for field in fields})
    return output.getvalue()


def bad_case_analytics() -> dict:
    cases = list_bad_cases()
    by_type: dict[str, int] = {}
    by_review: dict[str, int] = {}
    for case in cases:
        by_type[case["case_type"]] = by_type.get(case["case_type"], 0) + 1
        by_review[case.get("review_status") or "open"] = by_review.get(case.get("review_status") or "open", 0) + 1
    return {"total": len(cases), "by_error_type": by_type, "by_review_status": by_review}
