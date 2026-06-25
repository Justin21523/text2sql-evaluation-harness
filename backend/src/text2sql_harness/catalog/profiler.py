from text2sql_harness.catalog.schema_catalog import list_tables


def profile_database(database_id: str) -> dict:
    tables = list_tables(database_id)
    return {"database_id": database_id, "table_count": len(tables), "row_count": sum(t["row_count"] for t in tables)}
