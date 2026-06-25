from dataclasses import dataclass, field
import re

from sqlglot import exp, parse, parse_one

from text2sql_harness.catalog.schema_catalog import allowed_columns, allowed_tables
from text2sql_harness.db.connection import connect
from text2sql_harness.validation.limit_enforcer import has_limit
from text2sql_harness.validation.safety_rules import BLOCKED_KEYWORDS, SUSPICIOUS_COMMENT_KEYWORDS


@dataclass
class ValidationResult:
    valid: bool
    status: str
    errors: list[str] = field(default_factory=list)
    blocked_rules: list[str] = field(default_factory=list)


def validate_sql(sql: str, database_id: str) -> ValidationResult:
    errors: list[str] = []
    rules: list[str] = []
    stripped = sql.strip()
    upper = stripped.upper()

    comments = re.findall(r"(--.*?$|/\*.*?\*/)", sql, flags=re.MULTILINE | re.DOTALL)
    if any(keyword in comment.upper() for comment in comments for keyword in SUSPICIOUS_COMMENT_KEYWORDS):
        rules.append("suspicious_comment")

    for keyword in BLOCKED_KEYWORDS:
        if re.search(rf"\b{keyword}\b", upper):
            rules.append(f"{keyword.lower()}_blocked")

    if ";" in stripped.rstrip(";"):
        rules.append("semicolon_injection")

    try:
        statements = parse(sql, read="duckdb")
    except Exception as exc:
        return ValidationResult(False, "invalid", [f"syntax_error: {exc}"], rules)

    if len(statements) != 1:
        rules.append("multiple_statements_blocked")
    if not statements:
        errors.append("empty_sql")
        return ValidationResult(False, "invalid", errors, rules)

    tree = statements[0]
    if not isinstance(tree, exp.Select):
        rules.append("read_only_select_required")

    tables = allowed_tables(database_id)
    columns_by_table = allowed_columns(database_id)
    referenced_tables = {table.name for table in tree.find_all(exp.Table)}
    unknown_tables = sorted(referenced_tables - tables)
    if unknown_tables:
        rules.append("non_whitelisted_table")
        errors.append(f"unknown_tables: {', '.join(unknown_tables)}")

    aliases: dict[str, str] = {}
    for table in tree.find_all(exp.Table):
        aliases[table.alias_or_name] = table.name
    select_aliases = {expression.alias for expression in tree.expressions if expression.alias}
    for column in tree.find_all(exp.Column):
        if column.name == "*":
            continue
        if column.name in select_aliases:
            continue
        table_name = aliases.get(column.table, column.table) if column.table else None
        if table_name and table_name in columns_by_table and column.name not in columns_by_table[table_name]:
            errors.append(f"unknown_column: {table_name}.{column.name}")
        elif not table_name and referenced_tables:
            valid_somewhere = any(column.name in cols for table, cols in columns_by_table.items() if table in referenced_tables)
            if not valid_somewhere:
                errors.append(f"unknown_column: {column.name}")

    selects_star = any(isinstance(expr, exp.Star) or expr.find(exp.Star) for expr in tree.expressions)
    if selects_star and not has_limit(tree):
        conn = connect()
        large = any(conn.execute("SELECT row_count FROM tables WHERE table_name = ?", [table]).fetchone()[0] > 3 for table in referenced_tables)
        conn.close()
        if large:
            rules.append("select_star_limit_required")

    valid = not rules and not errors
    return ValidationResult(valid, "valid" if valid else "blocked", errors, rules)
