from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class GenerationResult:
    sql: str
    raw_response_preview: str = ""
    sanitized_response: str = ""
    adapter_latency_ms: float = 0
    token_usage: dict = field(default_factory=dict)
    cost_estimate: float = 0
    adapter_config: dict = field(default_factory=dict)


class SQLGenerationAdapter(ABC):
    @abstractmethod
    def generate_sql(self, question_id: str, question: str, prompt: str) -> str | GenerationResult:
        raise NotImplementedError
