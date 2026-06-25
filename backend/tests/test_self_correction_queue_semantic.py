import time

from fastapi.testclient import TestClient

from text2sql_harness.api.main import app
from text2sql_harness.evaluation.semantic_classifier import semantic_diff
from text2sql_harness.experiments.persistence import get_predictions
from text2sql_harness.experiments.runner import run_evaluation


def test_semantic_classifier_detects_filter_and_aggregation_errors():
    filter_diff = semantic_diff(
        "SELECT COUNT(*) FROM orders WHERE order_date >= DATE '2024-04-01'",
        "SELECT COUNT(*) FROM orders WHERE order_date >= DATE '2024-05-01'",
    )
    assert filter_diff["semantic_error_type"] == "wrong_filter"

    aggregation_diff = semantic_diff(
        "SELECT customer_id FROM orders GROUP BY customer_id",
        "SELECT customer_id, COUNT(*) FROM orders GROUP BY customer_id",
    )
    assert aggregation_diff["semantic_error_type"] == "wrong_aggregation"


def test_self_correction_records_corrected_prediction():
    result = run_evaluation("sample", "zero_shot", "keyword", "mock", 1, self_correction=True)
    assert result["status"] == "completed"
    assert result["metrics"]["valid_sql_rate"] == 1

    predictions = get_predictions(result["run_id"])
    assert predictions[0]["correction_used"] is True
    assert predictions[0]["correction_reason"]


def test_async_queue_progress_events_and_matrix_endpoint():
    client = TestClient(app)
    response = client.post(
        "/api/v1/evaluate/run",
        json={
            "benchmark_id": "sample",
            "template_id": "schema_only",
            "schema_retrieval_strategy": "keyword",
            "generation_adapter": "mock",
            "limit": 1,
            "self_correction": True,
        },
    )
    assert response.status_code == 200
    run_id = response.json()["run_id"]

    progress = {}
    for _ in range(20):
        progress = client.get(f"/api/v1/runs/{run_id}/progress").json()
        if progress["status"] in {"completed", "failed", "cancelled"}:
            break
        time.sleep(0.1)
    assert progress["status"] == "completed"
    assert progress["completed_questions"] == 1

    events = client.get(f"/api/v1/runs/{run_id}/events")
    assert events.status_code == 200
    assert any(event["event_type"] == "run_completed" for event in events.json())

    matrix = client.post(
        "/api/v1/experiments/matrix",
        json={
            "benchmark_ids": ["sample"],
            "template_ids": ["schema_only"],
            "schema_retrieval_strategies": ["keyword"],
            "generation_adapters": ["mock"],
            "limit": 1,
            "self_correction": False,
        },
    )
    assert matrix.status_code == 200
    assert len(matrix.json()["run_ids"]) == 1
