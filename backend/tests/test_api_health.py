from fastapi.testclient import TestClient

from text2sql_harness.api.main import app


def test_api_health():
    client = TestClient(app)
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
