from pathlib import Path
from time import sleep

import duckdb

from text2sql_harness.config import get_settings


def connect(db_path: Path | None = None) -> duckdb.DuckDBPyConnection:
    path = db_path or get_settings().resolved_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    last_error: Exception | None = None
    for _ in range(5):
        try:
            return duckdb.connect(str(path))
        except duckdb.IOException as exc:
            last_error = exc
            if "Conflicting lock" not in str(exc):
                raise
            sleep(0.2)
    raise last_error  # type: ignore[misc]


def init_schema(conn: duckdb.DuckDBPyConnection) -> None:
    schema_path = Path(__file__).with_name("schema.sql")
    conn.execute(schema_path.read_text())


def init_sample_warehouse(conn: duckdb.DuckDBPyConnection) -> None:
    warehouse_path = Path(__file__).with_name("sample_warehouse.sql")
    conn.execute(warehouse_path.read_text())
