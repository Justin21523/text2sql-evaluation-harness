from fastapi.testclient import TestClient

from text2sql_harness.api.main import app


def test_api_health():
    client = TestClient(app)
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_api_token_accepts_query_param(monkeypatch):
    monkeypatch.setenv("TEXT2SQL_API_TOKEN", "download-token")
    from text2sql_harness.config import get_settings

    get_settings.cache_clear()
    client = TestClient(app)
    unauthorized = client.get("/api/v1/health")
    authorized = client.get("/api/v1/health?api_token=download-token")
    assert unauthorized.status_code == 401
    assert authorized.status_code == 200
    get_settings.cache_clear()
