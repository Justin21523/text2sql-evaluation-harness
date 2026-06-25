import httpx
from fastapi.testclient import TestClient

from text2sql_harness.api.main import app
from text2sql_harness.generation.local_model import extract_sql
from text2sql_harness.prompts.templates import duplicate_template, lint_template, list_template_versions, upsert_template


def test_llama_sql_extraction_repairs_explanations():
    assert extract_sql("```sql\nSELECT 1;\n```\nnotes") == "SELECT 1"
    assert extract_sql("Here is the SQL:\nSELECT order_id FROM orders LIMIT 1;\nExplanation: x") == "SELECT order_id FROM orders LIMIT 1"


def test_prompt_versions_duplicate_and_lint():
    upsert_template({"template_id": "test_template", "name": "Test", "description": "", "template_text": "Question: {{ question }}\nSchema: {{ schema }}", "config": {}})
    upsert_template({"template_id": "test_template", "name": "Test 2", "description": "", "template_text": "Question: {{ question }}\nSchema: {{ schema }}", "config": {}})
    assert len(list_template_versions("test_template")) >= 2
    assert duplicate_template("test_template", "test_template_copy")["template_id"] == "test_template_copy"
    assert lint_template("test_template")["valid"]


def test_phase4_http_endpoints():
    client = TestClient(app)
    health = client.get("/api/v1/benchmarks/sample/health")
    assert health.status_code == 200
    assert "gold_sql_health_score" in health.json()

    questions = client.get("/api/v1/benchmarks/sample/questions?search=revenue")
    assert questions.status_code == 200

    analytics = client.get("/api/v1/bad-cases/analytics/summary")
    assert analytics.status_code == 200
    assert "by_error_type" in analytics.json()
