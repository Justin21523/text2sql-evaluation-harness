from fastapi import APIRouter, HTTPException, Response

from text2sql_harness.api.schemas import BadCaseRegressionRequest, BadCaseReviewRequest
from text2sql_harness.bad_cases.replay import bad_case_analytics, get_bad_case, list_bad_cases, mark_regression, replay_bad_case, reviewed_cases_csv, update_review

router = APIRouter(prefix="/bad-cases")


@router.get("")
def bad_cases(run_id: str | None = None, case_type: str | None = None, replay_status: str | None = None, difficulty: str | None = None, tag: str | None = None, table: str | None = None, semantic_error_type: str | None = None) -> list[dict]:
    return list_bad_cases(run_id, case_type, replay_status, difficulty, tag, table, semantic_error_type)


@router.get("/analytics/summary")
def analytics() -> dict:
    return bad_case_analytics()


@router.get("/reviewed/export.csv")
def export_reviewed() -> Response:
    return Response(reviewed_cases_csv(), media_type="text/csv")


@router.get("/{case_id}")
def bad_case(case_id: str) -> dict:
    item = get_bad_case(case_id)
    if not item:
        raise HTTPException(status_code=404, detail="Bad case not found")
    return item


@router.post("/{case_id}/replay")
def replay(case_id: str) -> dict:
    try:
        return replay_bad_case(case_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.patch("/{case_id}/review")
def review(case_id: str, request: BadCaseReviewRequest) -> dict:
    try:
        return update_review(case_id, request.review_status, request.notes, request.root_cause)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/{case_id}/regression")
def regression(case_id: str, request: BadCaseRegressionRequest) -> dict:
    try:
        return mark_regression(case_id, request.is_regression, request.regression_suite_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
