import hashlib
import json

from text2sql_harness.execution.executor import execute_sql


def result_hash(rows: list[tuple] | None) -> str:
    payload = json.dumps(rows or [], default=str, sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()


def execution_matches(generated_sql: str, gold_sql: str) -> tuple[bool, str, str | None]:
    gen_status, gen_rows, gen_error = execute_sql(generated_sql)
    if gen_status != "success":
        return False, "error", gen_error
    gold_status, gold_rows, gold_error = execute_sql(gold_sql)
    if gold_status != "success":
        return False, "gold_error", gold_error
    return sorted(gen_rows or []) == sorted(gold_rows or []), "success", None
