from fastapi import APIRouter, HTTPException, Query

from text2sql_harness.api.schemas import RegressionSuiteCreateRequest, RegressionSuiteRunRequest
from text2sql_harness.experiments.regression import compare_suite_runs, create_suite, get_suite, list_suites, run_suite

router = APIRouter(prefix="/regression")


@router.get("/suites")
def suites() -> list[dict]:
    return list_suites()


@router.post("/suites")
def create(request: RegressionSuiteCreateRequest) -> dict:
    return create_suite(request.name, request.description, request.benchmark_id, request.case_ids, request.filters)


@router.get("/suites/{suite_id}")
def suite(suite_id: str) -> dict:
    item = get_suite(suite_id)
    if not item:
        raise HTTPException(status_code=404, detail="Regression suite not found")
    return item


@router.post("/suites/{suite_id}/run")
def run(suite_id: str, request: RegressionSuiteRunRequest) -> dict:
    try:
        return run_suite(suite_id, request.template_id, request.schema_retrieval_strategy, request.generation_adapter, request.self_correction)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/suites/{suite_id}/compare")
def compare(suite_id: str, before: str = Query(""), after: str = Query("")) -> dict:
    try:
        return compare_suite_runs(suite_id, before, after)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
