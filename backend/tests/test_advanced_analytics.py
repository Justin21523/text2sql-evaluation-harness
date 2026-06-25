from fastapi.testclient import TestClient

from text2sql_harness.api.main import app
from text2sql_harness.experiments.runner import run_evaluation


def test_analytics_coverage_and_report_builder_endpoints():
    first = run_evaluation("sample", "schema_only", "keyword", "mock", 2)
    second = run_evaluation("sample", "zero_shot", "keyword", "mock", 1, self_correction=True)
    client = TestClient(app)

    history = client.get("/api/v1/analytics/runs/history?benchmark_id=sample")
    assert history.status_code == 200
    assert history.json()["runs"]

    taxonomy = client.get(f"/api/v1/analytics/error-taxonomy?run_ids={first['run_id']},{second['run_id']}")
    assert taxonomy.status_code == 200
    assert "error_by_difficulty" in taxonomy.json()

    impact = client.get(f"/api/v1/analytics/impact?run_ids={first['run_id']},{second['run_id']}")
    assert impact.status_code == 200
    assert impact.json()["prompt_template_ranking"]

    observability = client.get(f"/api/v1/analytics/model-observability?run_ids={first['run_id']}")
    assert observability.status_code == 200
    assert observability.json()["runs"]

    coverage = client.get("/api/v1/benchmarks/sample/coverage")
    assert coverage.status_code == 200
    assert "sql_pattern_distribution" in coverage.json()

    report = client.post(
        "/api/v1/reports/build",
        json={"run_ids": [first["run_id"], second["run_id"]], "chart_ids": ["trend"], "include_sections": ["executive_summary", "bad_cases", "config"], "format": "html"},
    )
    assert report.status_code == 200
    assert "Text2SQL Evaluation Report" in report.text
