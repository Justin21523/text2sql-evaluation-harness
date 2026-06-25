from text2sql_harness.bad_cases.replay import list_bad_cases
from text2sql_harness.experiments.persistence import get_metrics, get_run
from text2sql_harness.experiments.runner import run_evaluation


def compare_runs(ids: list[str]) -> list[dict]:
    rows: list[dict] = []
    for run_id in ids:
        run = get_run(run_id)
        metric_items = get_metrics(run_id)
        metrics = {item["metric_name"]: item["value"] for item in metric_items}
        rows.append({
            "run_id": run_id,
            "run": run,
            "metrics": metric_items,
            "metric_map": metrics,
            "bad_case_count": len(list_bad_cases(run_id=run_id)),
        })
    if rows:
        best = max(rows, key=lambda item: item["metric_map"].get("execution_accuracy", 0))["run_id"]
        worst = min(rows, key=lambda item: item["metric_map"].get("execution_accuracy", 0))["run_id"]
        for row in rows:
            row["rank_label"] = "best" if row["run_id"] == best else "worst" if row["run_id"] == worst else "middle"
    return rows


def run_ablation_matrix(benchmark_id: str, template_ids: list[str], strategies: list[str], generation_adapter: str, limit: int, self_correction: bool = False) -> list[dict]:
    results: list[dict] = []
    for template_id in template_ids:
        for strategy in strategies:
            results.append(run_evaluation(benchmark_id, template_id, strategy, generation_adapter, limit, self_correction))
    return results
