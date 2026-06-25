from text2sql_harness.execution.result_comparator import execution_matches


def is_execution_accurate(generated_sql: str, gold_sql: str) -> bool:
    matched, _, _ = execution_matches(generated_sql, gold_sql)
    return matched
