import json

from fastapi import APIRouter

from text2sql_harness.api.schemas import ExperimentMatrixRequest
from text2sql_harness.db.connection import connect
from text2sql_harness.experiments.queue import enqueue_run
from text2sql_harness.utils.ids import new_id

router = APIRouter(prefix="/experiments")


@router.post("/matrix")
def create_matrix(request: ExperimentMatrixRequest) -> dict:
    matrix_id = new_id("matrix")
    run_ids: list[str] = []
    for benchmark_id in request.benchmark_ids:
        for template_id in request.template_ids:
            for strategy in request.schema_retrieval_strategies:
                for adapter in request.generation_adapters:
                    result = enqueue_run({
                        "benchmark_id": benchmark_id,
                        "template_id": template_id,
                        "schema_retrieval_strategy": strategy,
                        "generation_adapter": adapter,
                        "limit": request.limit,
                        "self_correction": request.self_correction,
                    })
                    run_ids.append(result["run_id"])
    conn = connect()
    conn.execute(
        "INSERT INTO experiment_matrices VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)",
        [matrix_id, json.dumps(request.model_dump()), json.dumps(run_ids), "queued"],
    )
    conn.close()
    return {"matrix_id": matrix_id, "run_ids": run_ids, "status": "queued"}
