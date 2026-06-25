import json

from text2sql_harness.db.connection import connect


def list_databases() -> list[dict]:
    conn = connect()
    rows = conn.execute("SELECT database_id, benchmark_id, name, description FROM databases ORDER BY database_id").fetchall()
    conn.close()
    return [dict(zip(["database_id", "benchmark_id", "name", "description"], row)) for row in rows]


def get_database(database_id: str) -> dict | None:
    conn = connect()
    row = conn.execute(
        "SELECT database_id, benchmark_id, name, description FROM databases WHERE database_id = ?", [database_id]
    ).fetchone()
    conn.close()
    if not row:
        return None
    return dict(zip(["database_id", "benchmark_id", "name", "description"], row))


def list_tables(database_id: str) -> list[dict]:
    conn = connect()
    rows = conn.execute(
        "SELECT table_id, database_id, table_name, description, row_count FROM tables WHERE database_id = ? ORDER BY table_name",
        [database_id],
    ).fetchall()
    conn.close()
    return [dict(zip(["table_id", "database_id", "table_name", "description", "row_count"], row)) for row in rows]


def get_table(table_name: str) -> dict | None:
    conn = connect()
    row = conn.execute(
        "SELECT table_id, database_id, table_name, description, row_count FROM tables WHERE table_name = ?", [table_name]
    ).fetchone()
    if not row:
        conn.close()
        return None
    table = dict(zip(["table_id", "database_id", "table_name", "description", "row_count"], row))
    columns = conn.execute(
        "SELECT column_name, data_type, description, sample_values_json FROM columns WHERE table_id = ? ORDER BY column_name",
        [table["table_id"]],
    ).fetchall()
    conn.close()
    table["columns"] = [
        {
            "column_name": c[0],
            "data_type": c[1],
            "description": c[2],
            "sample_values": json.loads(c[3] or "[]"),
        }
        for c in columns
    ]
    return table


def render_schema(database_id: str, include_descriptions: bool = False) -> str:
    lines: list[str] = []
    for table in list_tables(database_id):
        detail = get_table(table["table_name"])
        suffix = f" -- {table['description']}" if include_descriptions and table.get("description") else ""
        lines.append(f"TABLE {table['table_name']}{suffix}")
        for column in detail["columns"]:
            desc = f" -- {column['description']}" if include_descriptions and column.get("description") else ""
            lines.append(f"  {column['column_name']} {column['data_type']}{desc}")
    return "\n".join(lines)


def allowed_tables(database_id: str) -> set[str]:
    return {table["table_name"] for table in list_tables(database_id)}


def allowed_columns(database_id: str) -> dict[str, set[str]]:
    result: dict[str, set[str]] = {}
    for table in list_tables(database_id):
        detail = get_table(table["table_name"])
        result[table["table_name"]] = {column["column_name"] for column in detail["columns"]}
    return result
