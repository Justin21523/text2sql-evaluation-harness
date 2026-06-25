import json

from text2sql_harness.bad_cases.collector import collect_bad_case
from text2sql_harness.db.connection import connect
from text2sql_harness.evaluation.error_classifier import classify_error
from text2sql_harness.evaluation.exact_match import exact_match
from text2sql_harness.evaluation.latency import Timer
from text2sql_harness.evaluation.semantic_classifier import semantic_diff
from text2sql_harness.execution.executor import execute_sql
from text2sql_harness.execution.result_comparator import result_hash
from text2sql_harness.experiments.events import add_event
from text2sql_harness.experiments.registry import get_adapter
from text2sql_harness.generation.base import GenerationResult
from text2sql_harness.prompts.renderer import render_prompt
from text2sql_harness.retrieval.context_builder import build_retrieval_context
from text2sql_harness.utils.ids import new_id
from text2sql_harness.validation.sql_validator import validate_sql


def _as_generation_result(value: str | GenerationResult) -> GenerationResult:
    if isinstance(value, GenerationResult):
        return value
    return GenerationResult(sql=value, sanitized_response=value)


def _preview_rows(rows: list[tuple] | None, limit: int = 20) -> list[list]:
    return [list(row) for row in (rows or [])[:limit]]


def _mismatch_reason(generated_rows: list[tuple] | None, gold_rows: list[tuple] | None, execution_error: str | None) -> str:
    if execution_error:
        return "execution_error"
    generated_rows = generated_rows or []
    gold_rows = gold_rows or []
    if not generated_rows and gold_rows:
        return "empty_result"
    if len(generated_rows) != len(gold_rows):
        return "row_count_mismatch"
    if sorted(generated_rows) != sorted(gold_rows):
        return "value_mismatch"
    return ""


def _correction_prompt(prompt_text: str, generated_sql: str, reason: str) -> str:
    return (
        f"{prompt_text}\n\n"
        "The previous SQL failed evaluation. Return exactly one corrected read-only DuckDB SQL query.\n"
        f"Previous SQL:\n{generated_sql}\n"
        f"Failure reason:\n{reason}\n"
    )


def _generate_and_validate(adapter, question_id: str, question: str, prompt_text: str, database_id: str) -> tuple[GenerationResult, object, float]:
    with Timer() as timer:
        try:
            generation_result = _as_generation_result(adapter.generate_sql(question_id, question, prompt_text))
            validation = validate_sql(generation_result.sql, database_id)
        except Exception as exc:
            generation_result = GenerationResult(sql="", raw_response_preview=str(exc), sanitized_response="")
            validation = type("ValidationFailure", (), {"valid": False, "status": "generation_error", "errors": [str(exc)], "blocked_rules": []})()
    return generation_result, validation, timer.latency_ms


def run_evaluation(benchmark_id: str, template_id: str, schema_retrieval_strategy: str, generation_adapter: str, limit: int = 20, self_correction: bool = False, run_id: str | None = None) -> dict:
    conn = connect()
    run_id = run_id or new_id("run")
    config = {
        "benchmark_id": benchmark_id,
        "template_id": template_id,
        "schema_retrieval_strategy": schema_retrieval_strategy,
        "generation_adapter": generation_adapter,
        "limit": limit,
        "self_correction": self_correction,
    }
    conn.execute(
        """
        INSERT OR REPLACE INTO evaluation_runs (
          run_id, benchmark_id, template_id, schema_retrieval_strategy, generation_adapter,
          status, started_at, finished_at, total_questions, completed_questions,
          failed_questions, cancel_requested, run_config_json, error_message
        )
        VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, NULL, 0, 0, 0, FALSE, ?, '')
        """,
        [run_id, benchmark_id, template_id, schema_retrieval_strategy, generation_adapter, "running", json.dumps(config)],
    )
    rows = conn.execute(
        "SELECT question_id, database_id, question, gold_sql FROM questions WHERE benchmark_id = ? ORDER BY question_id LIMIT ?",
        [benchmark_id, limit],
    ).fetchall()
    conn.execute("UPDATE evaluation_runs SET total_questions = ? WHERE run_id = ?", [len(rows), run_id])
    conn.close()
    add_event(run_id, "run_started", f"Evaluation started with {len(rows)} questions")
    adapter = get_adapter(generation_adapter)
    valid = unsafe = accurate = errors = exact = 0
    latencies: list[float] = []
    for question_id, database_id, question, gold_sql in rows:
        retrieval_context = build_retrieval_context(question, database_id, schema_retrieval_strategy)
        prompt_text = render_prompt(template_id, question, database_id, retrieval_context.schema_text)
        error_type = ""
        generation_result, validation, latency_ms = _generate_and_validate(adapter, question_id, question, prompt_text, database_id)
        generated_sql = generation_result.sql
        execution_status = "skipped"
        execution_hash = None
        execution_error = None
        generated_rows = None
        gold_rows = None
        matched = False
        correction_used = False
        correction_reason = ""
        semantic = {"semantic_error_type": "", "details": []}
        if validation.valid:
            execution_status, generated_rows, execution_error = execute_sql(generated_sql)
            gold_status, gold_rows, gold_error = execute_sql(gold_sql)
            if execution_status == "success" and gold_status == "success":
                matched = sorted(generated_rows or []) == sorted(gold_rows or [])
            elif gold_error and not execution_error:
                execution_error = f"gold_error: {gold_error}"
            if execution_status == "success":
                execution_hash = result_hash(generated_rows)

        if self_correction and (not validation.valid or not matched):
            correction_reason = execution_error or _mismatch_reason(generated_rows, gold_rows, execution_error) or "; ".join(validation.errors + validation.blocked_rules) or "semantic_mismatch"
            corrected_prompt = _correction_prompt(prompt_text, generated_sql, correction_reason)
            corrected_result, corrected_validation, corrected_latency = _generate_and_validate(adapter, question_id, question, corrected_prompt, database_id)
            if corrected_result.sql:
                add_event(run_id, "correction_attempt", f"{question_id}: {correction_reason}")
                correction_used = True
                generation_result = corrected_result
                generated_sql = corrected_result.sql
                validation = corrected_validation
                latency_ms += corrected_latency
                execution_status = "skipped"
                execution_hash = None
                execution_error = None
                generated_rows = None
                gold_rows = None
                matched = False
                if validation.valid:
                    execution_status, generated_rows, execution_error = execute_sql(generated_sql)
                    gold_status, gold_rows, gold_error = execute_sql(gold_sql)
                    if execution_status == "success" and gold_status == "success":
                        matched = sorted(generated_rows or []) == sorted(gold_rows or [])
                    elif gold_error and not execution_error:
                        execution_error = f"gold_error: {gold_error}"
                    if execution_status == "success":
                        execution_hash = result_hash(generated_rows)

        if validation.valid and not matched:
            semantic = semantic_diff(generated_sql, gold_sql)
        if validation.valid:
            valid += 1
        else:
            unsafe += 1 if validation.blocked_rules else 0
            errors += 1
        if matched:
            accurate += 1
        if generated_sql and exact_match(generated_sql, gold_sql):
            exact += 1
        if execution_status not in {"success", "skipped"}:
            errors += 1
        latencies.append(latency_ms)
        prediction_id = new_id("pred")
        if not error_type and (not validation.valid or not matched):
            error_type = classify_error(validation.errors, validation.blocked_rules, execution_error, semantic.get("semantic_error_type"))
        if matched:
            error_type = ""
        conn = connect()
        conn.execute(
            """
            INSERT INTO predictions (
              prediction_id, run_id, question_id, generated_sql, validation_status,
              validation_errors_json, execution_status, execution_result_hash, latency_ms,
              prompt_text, retrieved_tables_json, retrieved_columns_json, error_type, execution_error,
              generated_result_json, gold_result_json, generated_row_count, gold_row_count,
              mismatch_reason, adapter_latency_ms, raw_response_preview, sanitized_response,
              token_usage_json, cost_estimate, adapter_config_json, attempt_index, correction_used,
              correction_reason, parent_prediction_id, semantic_error_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                prediction_id,
                run_id,
                question_id,
                generated_sql,
                validation.status,
                json.dumps(validation.errors + validation.blocked_rules),
                execution_status,
                execution_hash,
                latency_ms,
                prompt_text,
                json.dumps(retrieval_context.tables),
                json.dumps(retrieval_context.columns),
                error_type,
                execution_error or "",
                json.dumps(_preview_rows(generated_rows), default=str),
                json.dumps(_preview_rows(gold_rows), default=str),
                len(generated_rows or []),
                len(gold_rows or []),
                _mismatch_reason(generated_rows, gold_rows, execution_error),
                generation_result.adapter_latency_ms,
                generation_result.raw_response_preview,
                generation_result.sanitized_response,
                json.dumps(generation_result.token_usage),
                generation_result.cost_estimate,
                json.dumps(generation_result.adapter_config),
                1 if correction_used else 0,
                correction_used,
                correction_reason,
                "",
                json.dumps(semantic),
            ],
        )
        conn.execute(
            "UPDATE evaluation_runs SET completed_questions = completed_questions + 1, failed_questions = failed_questions + ? WHERE run_id = ?",
            [0 if matched else 1, run_id],
        )
        cancel = conn.execute("SELECT cancel_requested FROM evaluation_runs WHERE run_id = ?", [run_id]).fetchone()
        add_event(run_id, "question_completed", f"{question_id}: {'matched' if matched else error_type or 'failed'}")
        if not validation.valid or not matched:
            collect_bad_case(conn, run_id, question_id, error_type or "unknown_error", "Prediction failed validation or execution accuracy.", prompt_text, generated_sql, gold_sql, execution_error or "; ".join(validation.errors + validation.blocked_rules))
        conn.close()
        if cancel and cancel[0]:
            add_event(run_id, "run_cancelled", "Cancellation requested")
            conn = connect()
            conn.execute("UPDATE evaluation_runs SET status = ?, finished_at = CURRENT_TIMESTAMP WHERE run_id = ?", ["cancelled", run_id])
            conn.close()
            return {"run_id": run_id, "status": "cancelled", "metrics": {}}

    total = len(rows) or 1
    metrics = {
        "execution_accuracy": accurate / total,
        "exact_match": exact / total,
        "valid_sql_rate": valid / total,
        "unsafe_rejection_rate": unsafe / total,
        "error_rate": errors / total,
        "latency": sum(latencies) / len(latencies) if latencies else 0,
    }
    conn = connect()
    for name, value in metrics.items():
        conn.execute("INSERT INTO metrics VALUES (?, ?, ?)", [run_id, name, value])
    conn.execute("UPDATE evaluation_runs SET status = ?, finished_at = CURRENT_TIMESTAMP WHERE run_id = ?", ["completed", run_id])
    conn.close()
    add_event(run_id, "run_completed", "Evaluation completed")
    return {"run_id": run_id, "status": "completed", "metrics": metrics}
