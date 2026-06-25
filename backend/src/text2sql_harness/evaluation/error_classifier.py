def classify_error(validation_errors: list[str], blocked_rules: list[str], execution_error: str | None, semantic_error: str | None = None) -> str:
    if blocked_rules:
        return "unsafe_sql"
    joined = " ".join(validation_errors).lower()
    if "syntax" in joined:
        return "syntax_error"
    if "unknown_table" in joined or "unknown_column" in joined:
        return "schema_linking_error"
    if execution_error and "timeout" in execution_error.lower():
        return "execution_timeout"
    if execution_error:
        return "unknown_error"
    if semantic_error:
        return semantic_error
    return "unknown_error"
