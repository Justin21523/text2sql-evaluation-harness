import httpx

from text2sql_harness.config import get_settings
from text2sql_harness.generation.openai_compatible import OpenAICompatibleAdapter


def test_openai_adapter_falls_back_without_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    get_settings.cache_clear()
    adapter = OpenAICompatibleAdapter()
    assert adapter.generate_sql("q_002", "How many customers placed orders?", "prompt").startswith("SELECT")


def test_openai_adapter_extracts_sql(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    get_settings.cache_clear()

    def fake_post(url, headers, json, timeout):
        assert url.endswith("/chat/completions")
        assert headers["Authorization"] == "Bearer test-key"
        request = httpx.Request("POST", url)
        return httpx.Response(200, json={"choices": [{"message": {"content": "```sql\nSELECT 1\n```"}}]}, request=request)

    monkeypatch.setattr(httpx, "post", fake_post)
    result = OpenAICompatibleAdapter().generate_sql("q_x", "question", "prompt")
    assert result.sql == "SELECT 1"
    assert result.raw_response_preview
