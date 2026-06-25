from text2sql_harness.evaluation.execution_accuracy import is_execution_accurate


def test_execution_accuracy_matches_equivalent_query():
    sql = "SELECT COUNT(*) FROM orders"
    assert is_execution_accurate(sql, sql)
