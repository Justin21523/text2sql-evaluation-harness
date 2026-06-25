from text2sql_harness.validation.sql_validator import validate_sql


def test_select_safe_query_passes():
    result = validate_sql("SELECT order_id FROM orders LIMIT 5", "retail_sample")
    assert result.valid


def test_drop_blocked():
    assert not validate_sql("DROP TABLE orders", "retail_sample").valid


def test_delete_blocked():
    assert not validate_sql("DELETE FROM orders", "retail_sample").valid


def test_update_blocked():
    assert not validate_sql("UPDATE orders SET order_id = 'x'", "retail_sample").valid


def test_insert_blocked():
    assert not validate_sql("INSERT INTO orders VALUES ('x', 'c', DATE '2024-01-01')", "retail_sample").valid


def test_multiple_statements_blocked():
    result = validate_sql("SELECT order_id FROM orders LIMIT 1; SELECT * FROM customers", "retail_sample")
    assert not result.valid
    assert "semicolon_injection" in result.blocked_rules or "multiple_statements_blocked" in result.blocked_rules


def test_select_star_without_limit_blocked():
    result = validate_sql("SELECT * FROM orders", "retail_sample")
    assert not result.valid
    assert "select_star_limit_required" in result.blocked_rules


def test_non_whitelisted_table_blocked():
    result = validate_sql("SELECT id FROM secrets LIMIT 5", "retail_sample")
    assert not result.valid
    assert "non_whitelisted_table" in result.blocked_rules


def test_invalid_column_blocked():
    result = validate_sql("SELECT missing_column FROM orders LIMIT 5", "retail_sample")
    assert not result.valid
    assert any("unknown_column" in error for error in result.errors)
