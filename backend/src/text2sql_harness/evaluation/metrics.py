def compute_rates(total: int, valid: int, unsafe: int, accurate: int, errors: int, latencies: list[float]) -> dict[str, float]:
    denominator = total or 1
    return {
        "execution_accuracy": accurate / denominator,
        "exact_match": accurate / denominator,
        "valid_sql_rate": valid / denominator,
        "unsafe_rejection_rate": unsafe / denominator,
        "error_rate": errors / denominator,
        "latency": sum(latencies) / len(latencies) if latencies else 0,
    }
