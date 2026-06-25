import re
from time import perf_counter

import httpx

from text2sql_harness.config import get_settings
from text2sql_harness.generation.base import GenerationResult, SQLGenerationAdapter
from text2sql_harness.generation.mock_llm import MockLLMAdapter


class OpenAICompatibleAdapter(SQLGenerationAdapter):
    def __init__(self) -> None:
        self.settings = get_settings()
        self.fallback = MockLLMAdapter()

    def generate_sql(self, question_id: str, question: str, prompt: str) -> str:
        api_key = self.settings.resolved_openai_api_key
        if not api_key:
            return self.fallback.generate_sql(question_id, question, prompt)
        url = self.settings.resolved_openai_base_url.rstrip("/") + "/chat/completions"
        payload = {
            "model": self.settings.resolved_openai_model,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": "Return only one read-only DuckDB SQL query."},
                {"role": "user", "content": prompt},
            ],
        }
        start = perf_counter()
        response = httpx.post(url, headers={"Authorization": f"Bearer {api_key}"}, json=payload, timeout=30)
        response.raise_for_status()
        elapsed = (perf_counter() - start) * 1000
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        sql = _extract_sql(content)
        usage = data.get("usage") or {}
        outcome = "fenced_sql" if "```" in content else "exact_sql"
        if not re.match(r"^\s*(SELECT|WITH)\b", sql, flags=re.IGNORECASE):
            outcome = "failed_extraction"
        return GenerationResult(
            sql=sql,
            raw_response_preview=content[:2000],
            sanitized_response=sql,
            adapter_latency_ms=elapsed,
            token_usage=usage,
            adapter_config={"base_url": self.settings.resolved_openai_base_url, "model": self.settings.resolved_openai_model, "extraction_outcome": outcome, "guardrail_version": "openai_sql_only_v1"},
        )


def _extract_sql(content: str) -> str:
    fenced = re.search(r"```(?:sql)?\s*(.*?)```", content, flags=re.IGNORECASE | re.DOTALL)
    return (fenced.group(1) if fenced else content).strip().rstrip(";")
