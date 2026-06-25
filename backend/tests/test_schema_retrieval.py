from text2sql_harness.retrieval.embedding_retriever import mock_embedding, retrieve_with_mock_embedding
from text2sql_harness.retrieval.context_builder import build_retrieval_context
from text2sql_harness.retrieval.keyword_retriever import retrieve_columns, retrieve_tables


def test_keyword_table_retrieval():
    assert "products" in retrieve_tables("top products by revenue", "retail_sample")


def test_keyword_column_retrieval():
    assert any(column.endswith(".region") for column in retrieve_columns("highest revenue by region", "retail_sample"))


def test_mock_embedding_is_deterministic():
    assert mock_embedding("abc") == mock_embedding("abc")
    assert retrieve_with_mock_embedding("orders", "retail_sample")


def test_retrieval_context_differs_by_strategy():
    full = build_retrieval_context("top products by revenue", "retail_sample", "keyword")
    table_only = build_retrieval_context("top products by revenue", "retail_sample", "table_keyword")
    assert full.schema_text
    assert table_only.schema_text
    assert full.tables != table_only.tables or full.columns != table_only.columns
