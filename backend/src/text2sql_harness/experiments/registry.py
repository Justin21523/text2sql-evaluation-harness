from text2sql_harness.generation.base import SQLGenerationAdapter
from text2sql_harness.generation.local_model import LocalModelAdapter
from text2sql_harness.generation.mock_llm import MockLLMAdapter
from text2sql_harness.generation.openai_compatible import OpenAICompatibleAdapter


def get_adapter(name: str) -> SQLGenerationAdapter:
    if name == "openai_compatible":
        return OpenAICompatibleAdapter()
    if name == "local":
        return LocalModelAdapter()
    if name == "llama_cpp":
        return LocalModelAdapter()
    return MockLLMAdapter()
