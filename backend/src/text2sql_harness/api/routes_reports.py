import csv
import io
import json
import zipfile
from pathlib import Path

from fastapi import APIRouter, Response

from text2sql_harness.api.schemas import ReportBuildRequest
from text2sql_harness.bad_cases.replay import list_bad_cases
from text2sql_harness.db.connection import connect
from text2sql_harness.experiments.persistence import get_metrics, get_predictions, get_run
from text2sql_harness.evaluation.analytics import impact_analysis, llm_effectiveness
from text2sql_harness.evaluation.run_analysis import run_analysis
from text2sql_harness.utils.ids import new_id
from text2sql_harness.utils.paths import repo_root

router = APIRouter(prefix="/reports")


def _reports_dir() -> Path:
    path = repo_root() / "data" / "reports"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _record_report(request: ReportBuildRequest, content: bytes | str) -> dict:
    report_id = new_id("report")
    suffix = "zip" if request.format == "zip" else "md" if request.format == "markdown" else "html"
    output_path = _reports_dir() / f"{report_id}.{suffix}"
    if isinstance(content, bytes):
        output_path.write_bytes(content)
    else:
        output_path.write_text(content)
    conn = connect()
    conn.execute(
        "INSERT INTO report_history VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)",
        [report_id, json.dumps(request.run_ids), request.format, json.dumps(request.include_sections), json.dumps(request.chart_ids), str(output_path)],
    )
    row = conn.execute("SELECT report_id, run_ids_json, format, sections_json, chart_ids_json, output_path, created_at FROM report_history WHERE report_id = ?", [report_id]).fetchone()
    conn.close()
    keys = ["report_id", "run_ids_json", "format", "sections_json", "chart_ids_json", "output_path", "created_at"]
    item = dict(zip(keys, row))
    item["run_ids"] = json.loads(item.pop("run_ids_json") or "[]")
    item["sections"] = json.loads(item.pop("sections_json") or "[]")
    item["chart_ids"] = json.loads(item.pop("chart_ids_json") or "[]")
    item["download_url"] = f"/api/v1/reports/history/{report_id}/download"
    return item


@router.get("/history")
def report_history() -> list[dict]:
    conn = connect()
    rows = conn.execute("SELECT report_id, run_ids_json, format, sections_json, chart_ids_json, output_path, created_at FROM report_history ORDER BY created_at DESC LIMIT 50").fetchall()
    conn.close()
    keys = ["report_id", "run_ids_json", "format", "sections_json", "chart_ids_json", "output_path", "created_at"]
    items = []
    for row in rows:
        item = dict(zip(keys, row))
        item["run_ids"] = json.loads(item.pop("run_ids_json") or "[]")
        item["sections"] = json.loads(item.pop("sections_json") or "[]")
        item["chart_ids"] = json.loads(item.pop("chart_ids_json") or "[]")
        item["download_url"] = f"/api/v1/reports/history/{item['report_id']}/download"
        items.append(item)
    return items


@router.get("/history/{report_id}/download")
def report_download(report_id: str) -> Response:
    item = next((entry for entry in report_history() if entry["report_id"] == report_id), None)
    if not item:
        return Response("Report not found", status_code=404)
    path = Path(item["output_path"])
    media_type = "application/zip" if item["format"] == "zip" else "text/markdown" if item["format"] == "markdown" else "text/html"
    content = path.read_bytes()
    return Response(content, media_type=media_type, headers={"Content-Disposition": f"attachment; filename={path.name}"})


@router.get("/runs/{run_id}.md")
def run_markdown(run_id: str) -> Response:
    run = get_run(run_id)
    metrics = get_metrics(run_id)
    bad_cases = list_bad_cases(run_id=run_id)
    predictions = get_predictions(run_id)
    lines = [f"# Text2SQL Run Report: {run_id}", "", "## Summary", ""]
    lines.append(f"- Benchmark: {run.get('benchmark_id') if run else '-'}")
    lines.append(f"- Template: {run.get('template_id') if run else '-'}")
    lines.append(f"- Retrieval: {run.get('schema_retrieval_strategy') if run else '-'}")
    lines.append("")
    lines.append("## Metrics")
    for metric in metrics:
        lines.append(f"- {metric['metric_name']}: {metric['value']:.4f}")
    lines.append("")
    lines.append("## Bad Case Appendix")
    for case in bad_cases:
        lines.append(f"- {case['question_id']} `{case['case_type']}`: {case['error_message']}")
    lines.append("")
    lines.append("## Mismatch Examples")
    for prediction in predictions:
        if prediction.get("mismatch_reason"):
            lines.append(f"- {prediction['question_id']}: {prediction['mismatch_reason']}")
    return Response("\n".join(lines), media_type="text/markdown")


@router.get("/runs/{run_id}.json")
def run_json(run_id: str) -> dict:
    return {
        "run": get_run(run_id),
        "metrics": get_metrics(run_id),
        "predictions": get_predictions(run_id),
        "bad_cases": list_bad_cases(run_id=run_id),
    }


@router.get("/runs/{run_id}/predictions.csv")
def predictions_csv(run_id: str) -> Response:
    output = io.StringIO()
    fields = ["question_id", "validation_status", "execution_status", "latency_ms", "error_type", "mismatch_reason"]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for prediction in get_predictions(run_id):
        writer.writerow({field: prediction.get(field, "") for field in fields})
    return Response(output.getvalue(), media_type="text/csv")


@router.get("/runs/{run_id}.zip")
def run_zip(run_id: str) -> Response:
    payload = run_json(run_id)
    markdown = run_markdown(run_id).body.decode()
    csv_text = predictions_csv(run_id).body.decode()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(f"report_{run_id}.md", markdown)
        archive.writestr(f"metrics_{run_id}.json", json.dumps(payload["metrics"], default=str, indent=2))
        archive.writestr(f"predictions_{run_id}.csv", csv_text)
        archive.writestr(f"bad_cases_{run_id}.json", json.dumps(payload["bad_cases"], default=str, indent=2))
        archive.writestr(f"run_config_{run_id}.json", json.dumps(payload["run"], default=str, indent=2))
    return Response(buffer.getvalue(), media_type="application/zip", headers={"Content-Disposition": f"attachment; filename=report_{run_id}.zip"})


def _report_markdown(request: ReportBuildRequest) -> str:
    lines = ["# Text2SQL Evaluation Report", ""]
    if "executive_summary" in request.include_sections:
        lines += ["## Executive Summary", ""]
        for run_id in request.run_ids:
            analysis = run_analysis(run_id)
            run = analysis.get("run") or {}
            lines.append(f"- `{run_id}` {run.get('template_id', '')}/{run.get('schema_retrieval_strategy', '')}: accuracy={analysis['kpis']['execution_accuracy']:.3f}, valid_sql={analysis['kpis']['valid_sql_rate']:.3f}, latency={analysis['kpis']['avg_latency']:.1f}ms")
        lines.append("")
    if "impact" in request.include_sections and request.run_ids:
        lines += ["## Impact Analysis", "", "```json", json.dumps(impact_analysis(request.run_ids), default=str, indent=2), "```", ""]
    if "llm_appendix" in request.include_sections and request.run_ids:
        lines += ["## LLM Effectiveness Appendix", "", "```json", json.dumps(llm_effectiveness(request.run_ids), default=str, indent=2), "```", ""]
    if "bad_cases" in request.include_sections:
        lines += ["## Bad Case Appendix", ""]
        for run_id in request.run_ids:
            for case in list_bad_cases(run_id=run_id):
                lines.append(f"- `{case['question_id']}` `{case['case_type']}` {case['error_message']}")
        lines.append("")
    if "config" in request.include_sections:
        lines += ["## Run Config Appendix", ""]
        for run_id in request.run_ids:
            lines += [f"### {run_id}", "```json", json.dumps(get_run(run_id), default=str, indent=2), "```", ""]
    return "\n".join(lines)


def _report_html(markdown: str, request: ReportBuildRequest | None = None) -> str:
    escaped = markdown.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    cards = ""
    table = ""
    if request:
        rows = []
        for run_id in request.run_ids:
            analysis = run_analysis(run_id)
            rows.append((run_id, analysis["kpis"].get("execution_accuracy", 0), analysis["kpis"].get("valid_sql_rate", 0), analysis["kpis"].get("avg_latency", 0), analysis["kpis"].get("bad_case_count", 0)))
        cards = "".join(f"<div class='card'><span>{label}</span><strong>{value}</strong></div>" for label, value in [
            ("Runs", len(request.run_ids)),
            ("Sections", len(request.include_sections)),
            ("Charts", len(request.chart_ids)),
        ])
        table = "<table><thead><tr><th>Run</th><th>Accuracy</th><th>Valid SQL</th><th>Latency</th><th>Bad Cases</th></tr></thead><tbody>" + "".join(
            f"<tr><td>{run_id}</td><td>{accuracy:.3f}</td><td>{valid:.3f}</td><td>{latency:.1f}</td><td>{bad_cases}</td></tr>"
            for run_id, accuracy, valid, latency, bad_cases in rows
        ) + "</tbody></table>"
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>Text2SQL Evaluation Report</title>
<style>body{{font-family:Inter,Arial,sans-serif;background:#07111f;color:#e2e8f0;margin:40px;}}.grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:18px 0;}}.card{{border:1px solid #164e63;background:#082f49;padding:16px;border-radius:10px;}}.card span{{display:block;color:#94a3b8;font-size:12px;}}.card strong{{font-size:28px;color:#a5f3fc;}}table{{width:100%;border-collapse:collapse;margin:18px 0;}}th,td{{border:1px solid #1e293b;padding:8px;text-align:left;}}pre{{white-space:pre-wrap;background:#020617;border:1px solid #1e293b;padding:16px;border-radius:8px;}}h1,h2,h3{{color:#a5f3fc;}}code{{color:#6ee7b7;}}.placeholder{{border:1px dashed #38bdf8;color:#67e8f9;padding:18px;border-radius:8px;margin:12px 0;}}</style>
</head><body><h1>Text2SQL Evaluation Report</h1><div class="grid">{cards}</div>{table}<div class="placeholder">Chart placeholders: {', '.join(request.chart_ids) if request else ''}</div><pre>{escaped}</pre></body></html>"""


@router.post("/build")
def build_report(request: ReportBuildRequest) -> Response:
    markdown = _report_markdown(request)
    if request.format == "markdown":
        item = _record_report(request, markdown)
        return Response(markdown, media_type="text/markdown", headers={"X-Report-Id": item["report_id"], "X-Report-Download-Url": item["download_url"]})
    if request.format == "zip":
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("report.md", markdown)
            archive.writestr("report.html", _report_html(markdown, request))
            archive.writestr("analysis.json", json.dumps([run_analysis(run_id) for run_id in request.run_ids], default=str, indent=2))
        content = buffer.getvalue()
        item = _record_report(request, content)
        return Response(content, media_type="application/zip", headers={"Content-Disposition": "attachment; filename=text2sql_report.zip", "X-Report-Id": item["report_id"], "X-Report-Download-Url": item["download_url"]})
    html = _report_html(markdown, request)
    item = _record_report(request, html)
    return Response(html, media_type="text/html", headers={"X-Report-Id": item["report_id"], "X-Report-Download-Url": item["download_url"]})
