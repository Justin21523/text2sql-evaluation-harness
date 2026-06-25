from fastapi.testclient import TestClient

from text2sql_harness.api.main import app
from text2sql_harness.evaluation.run_analysis import run_analysis
from text2sql_harness.experiments.runner import run_evaluation


def test_run_analysis_returns_kpis_and_distributions():
    result = run_evaluation("sample", "schema_only", "keyword", "mock", 2)
    analysis = run_analysis(result["run_id"])

    assert analysis["kpis"]["prediction_count"] == 2
    assert "execution_accuracy" in analysis["kpis"]
    assert "error_type" in analysis["distributions"]
    assert analysis["latency"]["histogram"]
    assert analysis["groups"]["difficulty"]
    assert len(analysis["scatter"]) == 2


def test_run_analysis_api_and_compare_api():
    first = run_evaluation("sample", "schema_only", "keyword", "mock", 1)
    second = run_evaluation("sample", "zero_shot", "keyword", "mock", 1, self_correction=True)
    client = TestClient(app)

    response = client.get(f"/api/v1/runs/{first['run_id']}/analysis")
    assert response.status_code == 200
    assert response.json()["kpis"]["prediction_count"] == 1

    compare = client.get(f"/api/v1/runs/compare/analysis?ids={first['run_id']},{second['run_id']}")
    assert compare.status_code == 200
    assert len(compare.json()["heatmap"]) == 2
