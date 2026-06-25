# API Contract

All endpoints use `/api/v1`: health, benchmarks, catalog, prompts, SQL validation, evaluation, runs, bad cases, and metrics definitions.

## Evaluation Queue

`POST /api/v1/evaluate/run` enqueues an evaluation job and returns immediately:

```json
{
  "benchmark_id": "sample",
  "template_id": "schema_only",
  "schema_retrieval_strategy": "keyword",
  "generation_adapter": "mock",
  "limit": 20,
  "self_correction": true
}
```

Response:

```json
{"run_id": "run_xxx", "status": "queued"}
```

The worker records `queued`, `run_started`, `correction_attempt`, `question_completed`, `run_completed`, `run_cancelled`, and `failed` events.

## Run Tracking

- `GET /api/v1/runs`: list runs with status, progress counters, run config, and error message.
- `GET /api/v1/runs/{run_id}/progress`: return current status and progress ratio.
- `GET /api/v1/runs/{run_id}/events`: return ordered run events.
- `POST /api/v1/runs/{run_id}/cancel`: request cancellation. The worker stops after the current question.
- `GET /api/v1/runs/{run_id}/predictions`: include generated/gold result previews, adapter observability, correction metadata, and semantic error classification.

## Experiment Matrix

`POST /api/v1/experiments/matrix` enqueues every combination of benchmark, prompt template, retrieval strategy, and generation adapter:

```json
{
  "benchmark_ids": ["sample"],
  "template_ids": ["schema_only", "schema_with_descriptions"],
  "schema_retrieval_strategies": ["keyword", "mock_embedding"],
  "generation_adapters": ["mock", "llama_cpp"],
  "limit": 20,
  "self_correction": true
}
```

Response:

```json
{"matrix_id": "matrix_xxx", "run_ids": ["run_a", "run_b"], "status": "queued"}
```
