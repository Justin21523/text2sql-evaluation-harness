from fastapi import APIRouter
from text2sql_harness.deployment import deep_health

router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "text2sql-evaluation-harness"}


@router.get("/health/deep")
def health_deep() -> dict:
    return deep_health()
