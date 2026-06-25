from fastapi import APIRouter, HTTPException, Response

from text2sql_harness.api.schemas import PromptDuplicateRequest, PromptRenderRequest, PromptTemplateUpsertRequest
from text2sql_harness.prompts.renderer import render_prompt
from text2sql_harness.prompts.templates import duplicate_template, export_template_yaml, get_template, lint_template, list_template_versions, rollback_template, upsert_template

router = APIRouter(prefix="/prompts")


@router.get("/templates")
def templates() -> list[dict]:
    return list_templates()


@router.get("/templates/{template_id}")
def template(template_id: str) -> dict:
    item = get_template(template_id)
    if not item:
        raise HTTPException(status_code=404, detail="Template not found")
    return item


@router.post("/render")
def render(request: PromptRenderRequest) -> dict:
    return {"prompt": render_prompt(request.template_id, request.question, request.database_id)}


@router.post("/templates")
def create_or_update_template(request: PromptTemplateUpsertRequest) -> dict:
    return upsert_template(request.model_dump())


@router.put("/templates/{template_id}")
def update_template(template_id: str, request: PromptTemplateUpsertRequest) -> dict:
    payload = request.model_dump()
    payload["template_id"] = template_id
    return upsert_template(payload)


@router.get("/templates/{template_id}/export.yaml")
def export_yaml(template_id: str) -> Response:
    try:
        return Response(export_template_yaml(template_id), media_type="application/x-yaml")
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/templates/{template_id}/versions")
def versions(template_id: str) -> list[dict]:
    return list_template_versions(template_id)


@router.post("/templates/{template_id}/duplicate")
def duplicate(template_id: str, request: PromptDuplicateRequest) -> dict:
    try:
        return duplicate_template(template_id, request.new_template_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/templates/{template_id}/rollback")
def rollback(template_id: str, version: int) -> dict:
    try:
        return rollback_template(template_id, version)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/templates/{template_id}/lint")
def lint(template_id: str) -> dict:
    try:
        return lint_template(template_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
