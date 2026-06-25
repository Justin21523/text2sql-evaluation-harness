from fastapi.testclient import TestClient

from text2sql_harness.api.main import app
from text2sql_harness.benchmarks.sample_generator import load_sample_data
from text2sql_harness.demo import demo_seed
from text2sql_harness.experiments.runner import run_evaluation
from text2sql_harness.generation.local_model import extraction_outcome


client = TestClient(app)


def test_deep_health_and_llm_effectiveness_endpoint():
    load_sample_data()
    run = run_evaluation("sample", "schema_only", "keyword", "mock", limit=3)
    health = client.get("/api/v1/health/deep")
    assert health.status_code == 200
    assert "checks" in health.json()

    effectiveness = client.get("/api/v1/analytics/llm-effectiveness", params={"run_ids": run["run_id"]})
    assert effectiveness.status_code == 200
    assert effectiveness.json()["summary"]["run_count"] == 1


def test_llama_sql_extraction_outcomes():
    assert extraction_outcome("```sql\nSELECT 1;\n```")[1] in {"fenced_sql", "repaired_sql"}
    assert extraction_outcome("Here is SQL:\nSELECT 1;\nExplanation: ok")[1] == "repaired_sql"
    assert extraction_outcome("I cannot answer")[1] == "failed_extraction"


def test_demo_seed_without_llama_creates_runs_report_and_suite():
    result = demo_seed(include_llama=False)
    assert result["runs"]
    assert result["llama"]["attempted"] is False
    assert result["report"]["report_id"]
