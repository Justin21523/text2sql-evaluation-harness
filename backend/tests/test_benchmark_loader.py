from pathlib import Path

from text2sql_harness.benchmarks.loader import load_jsonl


def test_load_jsonl_sample():
    questions = load_jsonl(Path("../data/sample/questions.jsonl"))
    assert questions[0].question_id == "q_001"
    assert questions[0].database_id == "retail_sample"
