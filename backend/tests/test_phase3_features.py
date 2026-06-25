from fastapi.testclient import TestClient

from text2sql_harness.api.main import app
from text2sql_harness.experiments.runner import run_evaluation


def test_compare_report_sql_debug_and_adapter_status():
    client = TestClient(app)
    first = run_evaluation("sample", "schema_only", "keyword", "mock", 2)
    second = run_evaluation("sample", "schema_only", "table_keyword", "mock", 2)

    compare = client.get(f"/api/v1/runs/compare?ids={first['run_id']},{second['run_id']}")
    assert compare.status_code == 200
    assert compare.json()[0]["bad_case_count"] >= 0
    assert "rank_label" in compare.json()[0]

    debug = client.post("/api/v1/sql/debug", json={"sql": "SELECT order_id FROM orders LIMIT 5", "database_id": "retail_sample"})
    assert debug.status_code == 200
    assert "rule_matrix" in debug.json()
    assert "orders" in debug.json()["referenced_tables"]

    markdown = client.get(f"/api/v1/reports/runs/{first['run_id']}.md")
    assert markdown.status_code == 200
    assert "Text2SQL Run Report" in markdown.text

    csv_response = client.get(f"/api/v1/reports/runs/{first['run_id']}/predictions.csv")
    assert csv_response.status_code == 200
    assert "question_id" in csv_response.text

    adapters = client.get("/api/v1/adapters/status")
    assert adapters.status_code == 200
    assert "llama_cpp" in adapters.json()

    summary = client.get("/api/v1/benchmarks/sample/summary")
    assert summary.status_code == 200
    assert summary.json()["question_count"] >= 1
