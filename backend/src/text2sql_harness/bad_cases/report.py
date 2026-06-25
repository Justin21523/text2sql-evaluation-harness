from pathlib import Path

from text2sql_harness.bad_cases.replay import list_bad_cases
from text2sql_harness.experiments.persistence import list_runs, get_metrics


def write_report(path: Path = Path("../data/reports/latest_report.md")) -> Path:
    path = path.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Text2SQL Evaluation Report", ""]
    for run in list_runs()[:5]:
        lines.append(f"## Run {run['run_id']}")
        for metric in get_metrics(run["run_id"]):
            lines.append(f"- {metric['metric_name']}: {metric['value']:.4f}")
    lines.append("")
    lines.append("## Bad Cases")
    for case in list_bad_cases():
        lines.append(f"- {case['case_id']} `{case['case_type']}`: {case['description']}")
    path.write_text("\n".join(lines))
    return path
