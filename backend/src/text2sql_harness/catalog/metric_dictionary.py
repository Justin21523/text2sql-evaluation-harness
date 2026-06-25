METRIC_DEFINITIONS = {
    "execution_accuracy": "Share of predictions whose result matches the gold SQL result.",
    "exact_match": "Share of normalized SQL strings exactly matching gold SQL.",
    "valid_sql_rate": "Share of generated SQL that passes syntax and safety validation.",
    "unsafe_rejection_rate": "Share of unsafe SQL correctly blocked by the validator.",
    "latency": "Average generation and validation latency in milliseconds.",
    "error_rate": "Share of predictions that fail validation or execution.",
}
