from fastapi import APIRouter, HTTPException, Query

from text2sql_harness.api.schemas import AblationRunRequest, RunAnnotationRequest
from text2sql_harness.experiments.ablation import compare_runs, run_ablation_matrix
from text2sql_harness.experiments.events import list_events
from text2sql_harness.experiments.persistence import get_metrics, get_predictions, get_run, list_runs, update_run_annotation
from text2sql_harness.experiments.queue import cancel_run, run_progress
from text2sql_harness.evaluation.run_analysis import compare_analysis, run_analysis

router = APIRouter(prefix="/runs")


@router.get("")
def runs() -> list[dict]:
    return list_runs()


@router.get("/compare")
def compare(ids: str = Query("")) -> list[dict]:
    return compare_runs([item for item in ids.split(",") if item])


@router.get("/compare/analysis")
def compare_analysis_route(ids: str = Query("")) -> dict:
    return compare_analysis([item for item in ids.split(",") if item])


@router.post("/ablation")
def ablation(request: AblationRunRequest) -> list[dict]:
    return run_ablation_matrix(
        request.benchmark_id,
        request.template_ids,
        request.schema_retrieval_strategies,
        request.generation_adapter,
        request.limit,
        request.self_correction,
    )


@router.get("/{run_id}")
def run(run_id: str) -> dict:
    item = get_run(run_id)
    if not item:
        raise HTTPException(status_code=404, detail="Run not found")
    return item


@router.get("/{run_id}/metrics")
def metrics(run_id: str) -> list[dict]:
    return get_metrics(run_id)


@router.get("/{run_id}/analysis")
def analysis(run_id: str) -> dict:
    item = get_run(run_id)
    if not item:
        raise HTTPException(status_code=404, detail="Run not found")
    return run_analysis(run_id)


@router.get("/{run_id}/predictions")
def predictions(run_id: str) -> list[dict]:
    return get_predictions(run_id)


@router.post("/{run_id}/cancel")
def cancel(run_id: str) -> dict:
    return cancel_run(run_id)


@router.get("/{run_id}/events")
def events(run_id: str) -> list[dict]:
    return list_events(run_id)


@router.get("/{run_id}/progress")
def progress(run_id: str) -> dict:
    item = run_progress(run_id)
    if not item:
        raise HTTPException(status_code=404, detail="Run not found")
    return item


@router.patch("/{run_id}/annotation")
def annotation(run_id: str, request: RunAnnotationRequest) -> dict:
    item = update_run_annotation(run_id, request.annotation)
    if not item:
        raise HTTPException(status_code=404, detail="Run not found")
    return item
