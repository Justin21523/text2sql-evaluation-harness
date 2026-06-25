from fastapi import APIRouter

from text2sql_harness.api.schemas import EvaluationRunRequest
from text2sql_harness.experiments.queue import enqueue_run

router = APIRouter(prefix="/evaluate")


@router.post("/run")
def run(request: EvaluationRunRequest) -> dict:
    return enqueue_run(request.model_dump())
