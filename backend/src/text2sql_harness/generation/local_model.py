import re
from dataclasses import dataclass
from time import perf_counter

import httpx

from text2sql_harness.config import get_settings
from text2sql_harness.generation.base import GenerationResult, SQLGenerationAdapter


class LocalModelAdapter(SQLGenerationAdapter):
    def __init__(self) -> None:
        self.settings = get_settings()

    def generate_sql(self, question_id: str, question: str, prompt: str) -> GenerationResult:
        base_url = self.settings.resolved_llama_base_url.rstrip("/")
        guarded_prompt = (
            "You are evaluating Text2SQL. Output exactly one DuckDB read-only SQL query.\n"
            "Do not include markdown, explanations, comments, or multiple statements.\n\n"
            f"{prompt}"
        )
        payload = {
            "model": self.settings.resolved_llama_model,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": "Return only one read-only DuckDB SQL query. Never explain."},
                {"role": "user", "content": guarded_prompt},
            ],
        }
        start = perf_counter()
        last_error: Exception | None = None
        data = None
        for attempt in range(max(1, self.settings.llama_retries + 1)):
            try:
                response = httpx.post(f"{base_url}/chat/completions", json=payload, timeout=self.settings.llama_timeout_seconds)
                response.raise_for_status()
                data = response.json()
                break
            except Exception as exc:
                last_error = exc
                if attempt >= self.settings.llama_retries:
                    elapsed = (perf_counter() - start) * 1000
                    return GenerationResult(
                        sql="",
                        raw_response_preview=str(exc),
                        sanitized_response="",
                        adapter_latency_ms=elapsed,
                        adapter_config={"base_url": base_url, "model": self.settings.resolved_llama_model, "error": str(exc), "timeout_seconds": self.settings.llama_timeout_seconds, "retries": self.settings.llama_retries},
                    )
        elapsed = (perf_counter() - start) * 1000
        content = data["choices"][0]["message"]["content"] if data else str(last_error)
        sql = extract_sql(content, repair_enabled=self.settings.llama_repair_enabled)
        return GenerationResult(
            sql=sql,
            raw_response_preview=content[:2000],
            sanitized_response=sql,
            adapter_latency_ms=elapsed,
            token_usage=data.get("usage") or {},
            adapter_config={"base_url": base_url, "model": self.settings.resolved_llama_model, "timeout_seconds": self.settings.llama_timeout_seconds, "retries": self.settings.llama_retries, "repair_enabled": self.settings.llama_repair_enabled},
        )


def llama_status() -> dict:
    settings = get_settings()
    base_url = settings.resolved_llama_base_url.rstrip("/")
    try:
        response = httpx.get(f"{base_url}/models", timeout=2)
        return {"adapter": "llama_cpp", "available": response.is_success, "base_url": base_url, "models": response.json() if response.is_success else None}
    except Exception as exc:
        return {"adapter": "llama_cpp", "available": False, "base_url": base_url, "error": str(exc)}


def extract_sql(content: str, repair_enabled: bool = True) -> str:
    fenced = re.search(r"```(?:sql)?\s*(.*?)```", content, flags=re.IGNORECASE | re.DOTALL)
    candidate = fenced.group(1) if fenced else content
    if repair_enabled:
        match = re.search(r"\b(SELECT|WITH)\b[\s\S]*", candidate, flags=re.IGNORECASE)
        if match:
            candidate = match.group(0)
        candidate = re.split(r"\n\s*(Explanation|Reasoning|Notes?)\s*:", candidate, flags=re.IGNORECASE)[0]
        if ";" in candidate:
            candidate = candidate.split(";", 1)[0]
    return candidate.strip().rstrip(";")
