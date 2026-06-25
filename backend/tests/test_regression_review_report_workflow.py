from fastapi.testclient import TestClient

from text2sql_harness.api.main import app
from text2sql_harness.bad_cases.collector import collect_bad_case
from text2sql_harness.benchmarks.sample_generator import load_sample_data
from text2sql_harness.db.connection import connect
from text2sql_harness.experiments.runner import run_evaluation


client = TestClient(app)


def test_report_history_annotation_review_and_regression_workflow():
    load_sample_data()
    run = run_evaluation("sample", "schema_only", "keyword", "mock", limit=3)
    run_id = run["run_id"]

    annotated = client.patch(f"/api/v1/runs/{run_id}/annotation", json={"annotation": "changed prompt guardrail"})
    assert annotated.status_code == 200
    assert annotated.json()["annotation"] == "changed prompt guardrail"

    report = client.post(
        "/api/v1/reports/build",
        json={"run_ids": [run_id], "chart_ids": ["trend"], "include_sections": ["executive_summary"], "format": "html"},
    )
    assert report.status_code == 200
    assert report.headers["x-report-id"]
    history = client.get("/api/v1/reports/history")
    assert history.status_code == 200
    assert any(item["report_id"] == report.headers["x-report-id"] for item in history.json())

    conn = connect()
    collect_bad_case(conn, run_id, "q_001", "schema_linking_error", "test case", "prompt", "SELECT missing FROM orders", "SELECT 1", "unknown column")
    conn.close()
    cases = client.get("/api/v1/bad-cases", params={"run_id": run_id}).json()
    assert cases
    case_id = cases[0]["case_id"]
    reviewed = client.patch(
        f"/api/v1/bad-cases/{case_id}/review",
        json={"review_status": "needs_prompt", "notes": "prompt missed aggregation", "root_cause": "prompt"},
    )
    assert reviewed.status_code == 200
    assert reviewed.json()["review_history"]

    marked = client.post(f"/api/v1/bad-cases/{case_id}/regression", json={"is_regression": True})
    assert marked.status_code == 200
    assert marked.json()["is_regression"] is True

    suite = client.post("/api/v1/regression/suites", json={"name": "Prompt regressions", "benchmark_id": "sample", "case_ids": [case_id]})
    assert suite.status_code == 200
    assert suite.json()["case_count"] == 1
