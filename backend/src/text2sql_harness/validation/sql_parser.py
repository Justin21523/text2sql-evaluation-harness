import sqlglot


def parse_one(sql: str):
    return sqlglot.parse_one(sql, read="duckdb")
