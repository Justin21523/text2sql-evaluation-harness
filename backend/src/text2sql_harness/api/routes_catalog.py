from fastapi import APIRouter, HTTPException

from text2sql_harness.catalog.schema_catalog import get_database, get_table, list_databases, list_tables

router = APIRouter(prefix="/catalog")


@router.get("/databases")
def databases() -> list[dict]:
    return list_databases()


@router.get("/databases/{database_id}")
def database(database_id: str) -> dict:
    item = get_database(database_id)
    if not item:
        raise HTTPException(status_code=404, detail="Database not found")
    return item


@router.get("/databases/{database_id}/tables")
def tables(database_id: str) -> list[dict]:
    return list_tables(database_id)


@router.get("/tables/{table_name}")
def table(table_name: str) -> dict:
    item = get_table(table_name)
    if not item:
        raise HTTPException(status_code=404, detail="Table not found")
    return item
