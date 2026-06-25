from pathlib import Path

from text2sql_harness.benchmarks.loader import BenchmarkQuestion, load_jsonl


def load_duckdb_text2sql_sample(path: Path) -> list[BenchmarkQuestion]:
    return load_jsonl(path)
