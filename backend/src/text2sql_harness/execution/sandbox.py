from text2sql_harness.config import get_settings
from text2sql_harness.db.connection import connect


def execute_readonly(sql: str) -> list[tuple]:
    conn = connect()
    conn.execute("SET enable_progress_bar=false")
    conn.execute("SET threads=1")
    try:
        conn.execute(f"SET statement_timeout='{get_settings().query_timeout_seconds}s'")
    except Exception:
        pass
    rows = conn.execute(sql).fetchall()
    conn.close()
    return rows
