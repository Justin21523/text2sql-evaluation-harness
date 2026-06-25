from text2sql_harness.execution.sandbox import execute_readonly


def execute_sql(sql: str) -> tuple[str, list[tuple] | None, str | None]:
    try:
        return "success", execute_readonly(sql), None
    except Exception as exc:
        return "error", None, str(exc)
