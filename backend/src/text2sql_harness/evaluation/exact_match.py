from text2sql_harness.validation.limit_enforcer import normalized_sql


def exact_match(generated_sql: str, gold_sql: str) -> bool:
    try:
        return normalized_sql(generated_sql) == normalized_sql(gold_sql)
    except Exception:
        return generated_sql.strip().lower().rstrip(";") == gold_sql.strip().lower().rstrip(";")
