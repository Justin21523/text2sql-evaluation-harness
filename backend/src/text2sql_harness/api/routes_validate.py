import sqlglot
from sqlglot import exp
from fastapi import APIRouter

from text2sql_harness.api.schemas import SqlValidationRequest, SqlValidationResponse
from text2sql_harness.catalog.schema_catalog import allowed_tables
from text2sql_harness.config import get_settings
from text2sql_harness.validation.sql_validator import validate_sql

router = APIRouter(prefix="/sql")


@router.post("/validate", response_model=SqlValidationResponse)
def validate(request: SqlValidationRequest) -> SqlValidationResponse:
    result = validate_sql(request.sql, request.database_id)
    return SqlValidationResponse(valid=result.valid, status=result.status, errors=result.errors, blocked_rules=result.blocked_rules)


@router.post("/debug")
def debug_validate(request: SqlValidationRequest) -> dict:
    result = validate_sql(request.sql, request.database_id)
    parsed_sql = ""
    referenced_tables: list[str] = []
    referenced_columns: list[str] = []
    try:
        tree = sqlglot.parse_one(request.sql, read="duckdb")
        parsed_sql = tree.sql(dialect="duckdb", pretty=True)
        referenced_tables = sorted({table.name for table in tree.find_all(exp.Table)})
        referenced_columns = sorted({column.sql() for column in tree.find_all(exp.Column)})
    except Exception:
        pass
    rule_ids = [
        "drop_blocked", "delete_blocked", "update_blocked", "insert_blocked",
        "multiple_statements_blocked", "select_star_limit_required", "non_whitelisted_table",
        "read_only_select_required", "suspicious_comment",
    ]
    return {
        "valid": result.valid,
        "status": result.status,
        "errors": result.errors,
        "blocked_rules": result.blocked_rules,
        "parsed_sql": parsed_sql,
        "referenced_tables": referenced_tables,
        "referenced_columns": referenced_columns,
        "rule_matrix": [{"rule_id": rule, "passed": rule not in result.blocked_rules} for rule in rule_ids],
        "whitelist_tables": sorted(allowed_tables(request.database_id)),
        "row_limit": get_settings().default_row_limit,
        "timeout_seconds": get_settings().query_timeout_seconds,
    }
