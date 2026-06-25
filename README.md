Text2SQL Evaluation Harness 是一個支援 Agentic BI 的 Text2SQL 評估工具。它能載入 Spider、DuckDB Text2SQL 25k 或自建 warehouse benchmark，比較 prompt templates、schema retrieval 策略、SQL validation、execution accuracy、unsafe SQL blocking、latency 與 bad case replay。

# Text2SQL Evaluation Harness

## Project Overview
This repository is a reproducible Text2SQL evaluation harness, not a chatbot. It focuses on benchmark loading, schema catalogs, prompt and retrieval ablations, SQL safety, execution accuracy, latency, and bad case replay for Agentic BI systems.

## Why this is an evaluation harness, not a chatbot
- It evaluates fixed benchmark questions against gold SQL and warehouse data.
- It stores runs, predictions, metrics, and bad cases for repeatable analysis.
- It blocks unsafe SQL and reports validation failures instead of executing arbitrary conversational requests.

## Supported datasets
- Spider sample loader adapter.
- DuckDB Text2SQL 25k sample loader adapter.
- Built-in retail warehouse benchmark.
- Custom Text2SQL benchmark JSONL.

Large benchmark raw data is not redistributed. Check Spider and DuckDB Text2SQL 25k licenses before downloading or sharing their full datasets.

## Architecture
```mermaid
flowchart LR
  UI[React TypeScript Dashboard] --> API[FastAPI /api/v1]
  API --> DB[(DuckDB Harness DB)]
  API --> Warehouse[(DuckDB Sample Warehouse)]
  API --> Loader[Benchmark Loaders]
  API --> Prompt[Prompt Renderer]
  API --> Retrieval[Schema Retrieval]
  API --> Adapter[Generation Adapters]
  API --> Safety[SQLGlot Safety Validator]
  Safety --> Exec[Sandboxed Executor]
  Exec --> Metrics[Metrics + Bad Cases]
```

## Benchmark format
```json
{"question_id":"q_001","database_id":"retail_sample","question":"What were the top 5 products by revenue last month?","gold_sql":"SELECT ...","difficulty":"easy","tags":["aggregation","order_by"]}
```

## Prompt template design
Templates cover zero-shot, schema-only, schema with descriptions, schema with sample rows, few-shot, and schema retrieval ablations. See `docs/prompt_templates.md`.

## Schema retrieval design
The harness includes keyword table retrieval, keyword column retrieval, deterministic mock embedding retrieval, and optional sample-row-aware retrieval.

## SQL safety rules
SQL is parsed with SQLGlot and guarded by denylist prechecks. Mutating statements, multiple statements, non-whitelisted tables, sandbox escape commands, and risky `SELECT *` queries are blocked. See `docs/sql_safety.md`.

## Execution evaluation design
Runs compute execution accuracy, exact match, valid SQL rate, unsafe rejection rate, execution error rate, latency, and error taxonomy. API-triggered runs use an async queue with progress/events, optional LLM self-correction, and final-SQL-only scoring. Predictions store correction metadata, adapter observability, result previews, and semantic error classification.

## Error taxonomy
`syntax_error`, `schema_linking_error`, `wrong_aggregation`, `wrong_filter`, `wrong_join`, `wrong_group_by`, `wrong_order_by`, `wrong_limit`, `unsafe_sql`, `execution_timeout`, `empty_result`, `unknown_error`.

## Backend API endpoint table
All endpoints use `/api/v1`: health, benchmarks, catalog, prompts, SQL validation, evaluation, runs, bad cases, and metric definitions. See `docs/api_contract.md`.

## React frontend page map
Overview, Benchmark Runner, Schema Explorer, Prompt Templates, SQL Safety Lab, Evaluation Results, Ablation Dashboard, Bad Case Replay, and Metric Glossary.

## Bilingual UI design
The UI defaults to Traditional Chinese (`zh-TW`) and supports English (`en-US`). All user-facing strings live in locale JSON files and the selected locale is stored in localStorage.

## Dark analytics dashboard
The React UI uses an Agentic BI Terminal dark theme with Apache ECharts visualizations. Evaluation Results includes radar, latency histogram, error treemap, grouped accuracy, and prediction scatter charts; Ablation Dashboard includes model x prompt x retrieval heatmap and accuracy/latency comparison.

Frontend bundle size is controlled with route-level lazy loading, ECharts core imports, manual vendor chunks, and `make frontend-size`.

## Example experiment
```bash
make install
make sample-data
make evaluate
make report
make api
make frontend
```

For ablation and reporting, open the Ablation Dashboard to run a model x prompt x retrieval matrix, then compare runs and download Markdown, JSON, ZIP, or predictions CSV from Evaluation Results.

## Bad case replay example
Open Bad Case Replay, choose a failed prediction, inspect prompt/gold/generated SQL, and replay with the same adapter and retrieval settings.

## How this supports Agentic BI
Agentic BI systems need reliable SQL generation, safety boundaries, schema grounding, and repeatable measurement. This harness provides those evaluation loops before deployment.

## llama.cpp local and remote setup
The backend supports a `llama_cpp` adapter for OpenAI-compatible `llama-server`.

Local default:
```bash
TEXT2SQL_LLAMA_BASE_URL=http://127.0.0.1:8080/v1
TEXT2SQL_LLAMA_MODEL=qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf
```

For VPS/VM deployment that must connect back to a local llama.cpp server, use Tailscale. Join the remote backend host to the same tailnet and set:
```bash
TEXT2SQL_LLAMA_BASE_URL=http://justin-computer:8080/v1
# or
TEXT2SQL_LLAMA_BASE_URL=http://100.111.87.28:8080/v1
```

Keep llama.cpp private on Tailscale rather than exposing it directly to the public internet.

## Showing Agentic BI evaluation with reports
Use the Report Builder links on Evaluation Results to export Markdown, JSON, CSV, or ZIP packages. A good demo flow is: run a mock baseline, run a llama.cpp baseline, compare them in Ablation Dashboard, then export the best run report with bad case appendix and adapter configuration.

## Limitations
- Mock adapter is deterministic and intended for tests/demo.
- OpenAI-compatible and llama.cpp adapters are available; mock remains the deterministic fallback/demo adapter.
- Sample data is intentionally small and not a replacement for full benchmark evaluation.

## Resume bullets
中文：
- 建置支援 Agentic BI 的 Text2SQL 評估平台，涵蓋 benchmark loading、schema retrieval、SQL safety 與 execution accuracy。
- 設計 FastAPI + DuckDB 後端與 React TypeScript 雙語儀表板，支援 bad case replay 與 prompt/retrieval ablation。
- 實作 SQLGlot-based validation，阻擋 unsafe SQL 並追蹤 valid SQL rate、unsafe rejection rate 與 latency。

English:
- Built a Text2SQL evaluation harness for Agentic BI with benchmark loading, schema retrieval, SQL safety, and execution accuracy.
- Designed a FastAPI + DuckDB backend and bilingual React TypeScript dashboard for bad case replay and prompt/retrieval ablation.
- Implemented SQLGlot-based validation to block unsafe SQL and track valid SQL rate, unsafe rejection rate, and latency.
