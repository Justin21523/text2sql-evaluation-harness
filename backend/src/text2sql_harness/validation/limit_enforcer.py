import sqlglot
from sqlglot import exp


def has_limit(tree: exp.Expression) -> bool:
    return tree.find(exp.Limit) is not None


def normalized_sql(sql: str) -> str:
    return sqlglot.transpile(sql, read="duckdb", write="duckdb", pretty=False)[0].strip().rstrip(";").lower()
