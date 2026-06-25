import re

from text2sql_harness.catalog.schema_catalog import get_table, list_tables


def tokenize(text: str) -> set[str]:
    tokens = {token.lower() for token in re.findall(r"[a-zA-Z_]+", text)}
    return tokens | {token[:-1] for token in tokens if token.endswith("s") and len(token) > 3}


def retrieve_tables(question: str, database_id: str, limit: int = 5) -> list[str]:
    q = tokenize(question)
    scored: list[tuple[int, str]] = []
    for table in list_tables(database_id):
        haystack = tokenize(f"{table['table_name']} {table.get('description', '')}")
        detail = get_table(table["table_name"])
        for column in detail["columns"]:
            haystack |= tokenize(f"{column['column_name']} {column.get('description', '')}")
        scored.append((len(q & haystack), table["table_name"]))
    scored.sort(key=lambda item: (-item[0], item[1]))
    positives = [name for score, name in scored if score > 0]
    fallback = [name for _, name in scored if name not in positives]
    return (positives + fallback)[:limit]


def retrieve_columns(question: str, database_id: str, limit: int = 10) -> list[str]:
    q = tokenize(question)
    scored: list[tuple[int, str]] = []
    for table in list_tables(database_id):
        detail = get_table(table["table_name"])
        for column in detail["columns"]:
            haystack = tokenize(f"{column['column_name']} {column.get('description', '')}")
            scored.append((len(q & haystack), f"{table['table_name']}.{column['column_name']}"))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [name for score, name in scored[:limit] if score > 0] or [name for _, name in scored[:limit]]
