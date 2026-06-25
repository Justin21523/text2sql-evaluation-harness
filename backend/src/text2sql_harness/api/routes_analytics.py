from fastapi import APIRouter, Query

from text2sql_harness.evaluation.analytics import error_taxonomy, impact_analysis, llm_effectiveness, model_observability, run_history

router = APIRouter(prefix="/analytics")


@router.get("/runs/history")
def runs_history(benchmark_id: str | None = None, limit: int = 50, include_incomplete: bool = False) -> dict:
    return run_history(benchmark_id, limit, include_incomplete)


@router.get("/error-taxonomy")
def taxonomy(run_ids: str = Query(""), benchmark_id: str | None = None) -> dict:
    ids = [item for item in run_ids.split(",") if item]
    return error_taxonomy(ids or None, benchmark_id)


@router.get("/impact")
def impact(run_ids: str = Query("")) -> dict:
    return impact_analysis([item for item in run_ids.split(",") if item])


@router.get("/model-observability")
def observability(run_ids: str = Query("")) -> dict:
    ids = [item for item in run_ids.split(",") if item]
    return model_observability(ids or None)


@router.get("/llm-effectiveness")
def effectiveness(run_ids: str = Query("")) -> dict:
    ids = [item for item in run_ids.split(",") if item]
    return llm_effectiveness(ids or None)
