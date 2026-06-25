from fastapi import APIRouter

from text2sql_harness.config import get_settings
from text2sql_harness.generation.local_model import llama_status

router = APIRouter(prefix="/adapters")


@router.get("/status")
def adapter_status() -> dict:
    settings = get_settings()
    return {
        "mock": {"adapter": "mock", "available": True},
        "openai_compatible": {
            "adapter": "openai_compatible",
            "available": bool(settings.resolved_openai_api_key),
            "base_url": settings.resolved_openai_base_url,
            "model": settings.resolved_openai_model,
        },
        "llama_cpp": llama_status(),
    }
