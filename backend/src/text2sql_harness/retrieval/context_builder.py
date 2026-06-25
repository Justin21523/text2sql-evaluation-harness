from dataclasses import dataclass

from text2sql_harness.catalog.schema_catalog import get_table, list_tables
from text2sql_harness.retrieval.embedding_retriever import retrieve_with_mock_embedding
from text2sql_harness.retrieval.keyword_retriever import retrieve_columns, retrieve_tables, tokenize


@dataclass(frozen=True)
class RetrievalContext:
    strategy: str
    tables: list[str]
    columns: list[str]
    schema_text: str


def build_retrieval_context(question: str, database_id: str, strategy: str) -> RetrievalContext:
    normalized = strategy or "keyword"
    if normalized == "full_schema":
        tables = [table["table_name"] for table in list_tables(database_id)]
        columns = _columns_for_tables(tables)
    elif normalized == "column_keyword":
        columns = retrieve_columns(question, database_id, limit=5)
        tables = sorted({column.split(".", 1)[0] for column in columns})
    elif normalized == "table_keyword":
        tables = retrieve_tables(question, database_id, limit=2)
        columns = _columns_for_tables(tables)
    elif normalized == "mock_embedding":
        tables = retrieve_with_mock_embedding(question, database_id, limit=3)
        columns = _columns_for_tables(tables)
    else:
        tables = retrieve_tables(question, database_id, limit=4)
        columns = retrieve_columns(question, database_id, limit=10)
        tables = sorted(set(tables) | {column.split(".", 1)[0] for column in columns})
    return RetrievalContext(normalized, tables, columns, _render_context_schema(tables, columns))


def _columns_for_tables(tables: list[str]) -> list[str]:
    columns: list[str] = []
    for table_name in tables:
        table = get_table(table_name)
        if not table:
            continue
        columns.extend(f"{table_name}.{column['column_name']}" for column in table["columns"])
    return columns


def _render_context_schema(tables: list[str], columns: list[str]) -> str:
    selected_columns = set(columns)
    lines: list[str] = []
    for table_name in tables:
        table = get_table(table_name)
        if not table:
            continue
        lines.append(f"TABLE {table_name} -- {table.get('description', '')}")
        for column in table["columns"]:
            qualified = f"{table_name}.{column['column_name']}"
            if not selected_columns or qualified in selected_columns or table_name in tables:
                lines.append(f"  {column['column_name']} {column['data_type']} -- {column.get('description', '')}")
    return "\n".join(lines)


def has_required_context(prompt: str, required_tables: set[str]) -> bool:
    present = tokenize(prompt)
    return required_tables <= present
