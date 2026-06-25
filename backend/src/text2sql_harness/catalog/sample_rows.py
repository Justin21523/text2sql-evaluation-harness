from text2sql_harness.db.connection import connect


def get_sample_rows(table_name: str, limit: int = 5) -> list[dict]:
    conn = connect()
    result = conn.execute(f"SELECT * FROM {table_name} LIMIT ?", [limit])
    columns = [desc[0] for desc in result.description]
    rows = [dict(zip(columns, row)) for row in result.fetchall()]
    conn.close()
    return rows
