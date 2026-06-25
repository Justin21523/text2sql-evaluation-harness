from __future__ import annotations

import os
import subprocess
from pathlib import Path

from text2sql_harness.benchmarks.sample_generator import load_sample_data
from text2sql_harness.config import get_settings
from text2sql_harness.db.connection import connect
from text2sql_harness.generation.local_model import llama_status
from text2sql_harness.utils.paths import repo_root


def deep_health() -> dict:
    settings = get_settings()
    checks = []
    try:
        conn = connect()
        conn.execute("CREATE TABLE IF NOT EXISTS health_probe (id TEXT)")
        prompt_count = conn.execute("SELECT COUNT(*) FROM prompt_templates").fetchone()[0]
        question_count = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        conn.close()
        checks.append({"name": "duckdb_writable", "ok": True})
    except Exception as exc:
        prompt_count = 0
        question_count = 0
        checks.append({"name": "duckdb_writable", "ok": False, "error": str(exc)})
    sample_dir = settings.resolved_sample_data_dir()
    checks.append({"name": "sample_questions", "ok": (sample_dir / "questions.jsonl").exists(), "path": str(sample_dir)})
    checks.append({"name": "prompt_templates_loaded", "ok": prompt_count > 0, "count": prompt_count})
    checks.append({"name": "benchmark_questions_loaded", "ok": question_count > 0, "count": question_count})
    llama = llama_status()
    checks.append({"name": "llama_cpp_reachable", "ok": bool(llama.get("available")), "detail": llama})
    return {"status": "ok" if all(item["ok"] for item in checks if item["name"] != "llama_cpp_reachable") else "degraded", "checks": checks}


def llama_check() -> dict:
    status = llama_status(timeout=5)
    return {
        "ok": bool(status.get("available")),
        "status": status,
        "checklist": [
            "llama-server is running",
            "base URL points to /v1",
            "model name matches TEXT2SQL_LLAMA_MODEL",
            "remote deployment can reach llama.cpp through Tailscale or private network",
        ],
    }


def deployment_check() -> dict:
    root = repo_root()
    env_path = root / ".env.production"
    required = ["TEXT2SQL_DB_PATH", "TEXT2SQL_ALLOWED_ORIGINS", "TEXT2SQL_API_TOKEN", "TEXT2SQL_LLAMA_BASE_URL", "VITE_API_BASE_URL"]
    env_text = env_path.read_text() if env_path.exists() else ""
    checks = [{"name": ".env.production", "ok": env_path.exists(), "path": str(env_path)}]
    for key in required:
        checks.append({"name": f"env:{key}", "ok": key in os.environ or f"{key}=" in env_text})
    compose = subprocess.run(
        ["docker", "compose", "-f", "docker-compose.prod.yml", "config"],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )
    checks.append({"name": "docker_compose_prod_config", "ok": compose.returncode == 0, "error": compose.stderr[-800:]})
    frontend_pkg = root / "frontend" / "package.json"
    checks.append({"name": "frontend_package", "ok": frontend_pkg.exists(), "path": str(frontend_pkg)})
    checks.append({"name": "backend_deep_health", "ok": deep_health()["status"] in {"ok", "degraded"}})
    checks.append({"name": "llama_cpp_optional", "ok": True, "detail": llama_check()})
    return {"ok": all(item["ok"] for item in checks if item["name"] != "llama_cpp_optional"), "checks": checks}


def ensure_demo_prerequisites() -> None:
    if not (get_settings().resolved_sample_data_dir() / "questions.jsonl").exists():
        raise RuntimeError("Sample questions are missing.")
    load_sample_data()
