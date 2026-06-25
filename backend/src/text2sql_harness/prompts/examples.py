def few_shot_examples() -> str:
    return (
        "Question: How many orders are in May 2024?\n"
        "SQL: SELECT COUNT(*) FROM orders WHERE order_date >= DATE '2024-05-01' "
        "AND order_date < DATE '2024-06-01';"
    )
