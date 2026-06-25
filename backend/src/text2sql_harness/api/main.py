from fastapi import FastAPI
from fastapi import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from text2sql_harness.api import routes_adapters, routes_analytics, routes_bad_cases, routes_benchmarks, routes_catalog, routes_demo, routes_evaluate, routes_experiments, routes_health, routes_prompts, routes_regression, routes_reports, routes_runs, routes_validate
from text2sql_harness.catalog.metric_dictionary import METRIC_DEFINITIONS
from text2sql_harness.config import get_settings
from text2sql_harness.db.connection import connect, init_schema

app = FastAPI(title="Text2SQL Evaluation Harness API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().resolved_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def api_token_middleware(request: Request, call_next):
    settings = get_settings()
    if settings.api_token and request.url.path.startswith("/api/"):
        token = request.headers.get("x-api-token") or request.headers.get("authorization", "").removeprefix("Bearer ").strip() or request.query_params.get("api_token")
        if token != settings.api_token:
            return JSONResponse({"detail": "Unauthorized"}, status_code=401)
    return await call_next(request)


@app.on_event("startup")
def startup() -> None:
    conn = connect()
    init_schema(conn)
    conn.close()


prefix = "/api/v1"
app.include_router(routes_health.router, prefix=prefix)
app.include_router(routes_benchmarks.router, prefix=prefix)
app.include_router(routes_catalog.router, prefix=prefix)
app.include_router(routes_prompts.router, prefix=prefix)
app.include_router(routes_validate.router, prefix=prefix)
app.include_router(routes_evaluate.router, prefix=prefix)
app.include_router(routes_runs.router, prefix=prefix)
app.include_router(routes_bad_cases.router, prefix=prefix)
app.include_router(routes_reports.router, prefix=prefix)
app.include_router(routes_adapters.router, prefix=prefix)
app.include_router(routes_experiments.router, prefix=prefix)
app.include_router(routes_analytics.router, prefix=prefix)
app.include_router(routes_regression.router, prefix=prefix)
app.include_router(routes_demo.router, prefix=prefix)


@app.get(f"{prefix}/metrics/definitions")
def metric_definitions() -> dict:
    return METRIC_DEFINITIONS
