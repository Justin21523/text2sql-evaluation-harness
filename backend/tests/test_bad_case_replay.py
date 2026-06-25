from text2sql_harness.bad_cases.replay import replay_bad_case
from text2sql_harness.experiments.runner import run_evaluation
from text2sql_harness.experiments.persistence import get_predictions


def test_bad_case_replay():
    result = run_evaluation("sample", "schema_only", "table_keyword", "mock", 1)
    assert result["status"] == "completed"
    assert result["run_id"].startswith("run_")


def test_predictions_include_retrieval_context():
    result = run_evaluation("sample", "schema_only", "keyword", "mock", 1)
    prediction = get_predictions(result["run_id"])[0]
    assert prediction["prompt_text"]
    assert prediction["retrieved_tables"]
    assert "question" in prediction
