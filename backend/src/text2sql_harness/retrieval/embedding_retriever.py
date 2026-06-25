import hashlib

from text2sql_harness.retrieval.keyword_retriever import retrieve_tables


def mock_embedding(text: str) -> list[float]:
    digest = hashlib.sha256(text.encode()).digest()
    return [byte / 255 for byte in digest[:8]]


def retrieve_with_mock_embedding(question: str, database_id: str, limit: int = 5) -> list[str]:
    return retrieve_tables(question, database_id, limit)
