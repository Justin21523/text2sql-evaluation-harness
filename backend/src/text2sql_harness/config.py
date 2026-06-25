from functools import lru_cache
import os
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    db_path: Path = Path("data/harness.duckdb")
    sample_data_dir: Path = Path("data/sample")
    default_row_limit: int = 100
    query_timeout_seconds: int = 5
    openai_api_key: str | None = None
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4.1-mini"
    llama_base_url: str = "http://127.0.0.1:8080/v1"
    llama_model: str = "qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf"
    remote_llama_base_url: str = "http://justin-computer:8080/v1"
    llama_timeout_seconds: int = 120
    llama_retries: int = 2
    llama_repair_enabled: bool = True
    allowed_origins: str = "*"
    api_token: str | None = None

    model_config = SettingsConfigDict(
        env_prefix="TEXT2SQL_",
        env_file="../.env",
        extra="ignore",
        env_parse_none_str="",
    )

    def resolved_db_path(self) -> Path:
        return self._resolve(self.db_path)

    def resolved_sample_data_dir(self) -> Path:
        return self._resolve(self.sample_data_dir)

    @property
    def resolved_openai_api_key(self) -> str | None:
        return self.openai_api_key or os.getenv("OPENAI_API_KEY")

    @property
    def resolved_openai_base_url(self) -> str:
        return os.getenv("OPENAI_BASE_URL") or self.openai_base_url

    @property
    def resolved_openai_model(self) -> str:
        return os.getenv("OPENAI_MODEL") or self.openai_model

    @property
    def resolved_llama_base_url(self) -> str:
        return os.getenv("LLAMA_BASE_URL") or self.llama_base_url

    @property
    def resolved_llama_model(self) -> str:
        return os.getenv("LLAMA_MODEL") or self.llama_model

    @property
    def resolved_allowed_origins(self) -> list[str]:
        if self.allowed_origins.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]

    @staticmethod
    def _resolve(path: Path) -> Path:
        if path.is_absolute():
            return path
        repo_root = Path(__file__).resolve().parents[3]
        return (repo_root / path).resolve()


@lru_cache
def get_settings() -> Settings:
    return Settings()
