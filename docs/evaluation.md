# Evaluation

Metrics include execution accuracy, exact match, valid SQL rate, unsafe rejection rate, execution error rate, latency, and error type classification.

Reports can be exported as Markdown, JSON, and predictions CSV. Prediction details include prompt text, retrieved schema context, generated/gold SQL previews, mismatch reason, adapter latency, token usage, and raw response preview where available.

## LLM self-correction

When `self_correction` is enabled, each question uses a two-pass pipeline:

1. Render prompt, call the selected adapter, extract SQL, and validate with SQLGlot safety rules.
2. Execute generated SQL and gold SQL in the DuckDB sandbox.
3. If validation fails or execution does not match, render a correction prompt containing the original prompt, previous SQL, and failure reason.
4. Re-run validation and execution on the corrected SQL.
5. Score only the final SQL, while storing `correction_used`, `correction_reason`, raw response preview, and sanitized response in `predictions`.

The deterministic mock adapter supports this flow for tests. `llama_cpp` and OpenAI-compatible adapters use the same interface.

## Async run queue

API-triggered runs are queued and executed by a single worker. The run table stores progress counters (`total_questions`, `completed_questions`, `failed_questions`), cancellation state, run config, and error message. Run events provide a replayable timeline for UI polling and debugging.

## Model x Prompt x Retrieval matrix

The experiment matrix API expands combinations of:

- benchmark IDs
- prompt template IDs
- schema retrieval strategies
- generation adapters

Each combination becomes a normal queued run, so the existing compare, report export, and bad case replay workflows continue to apply.

## Semantic error classifier

When generated SQL is valid but execution does not match gold SQL, the semantic classifier compares SQLGlot AST features and assigns likely causes such as `wrong_join`, `wrong_aggregation`, `wrong_filter`, `wrong_group_by`, `wrong_order_by`, or `wrong_limit`. These labels feed prediction detail views, bad case classification, and run-level error analysis.
