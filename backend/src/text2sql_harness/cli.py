import argparse

from text2sql_harness.bad_cases.report import write_report
from text2sql_harness.benchmarks.sample_generator import load_sample_data
from text2sql_harness.experiments.runner import run_evaluation


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("sample-data")
    eval_parser = sub.add_parser("evaluate")
    eval_parser.add_argument("--benchmark-id", default="sample")
    eval_parser.add_argument("--template-id", default="schema_only")
    eval_parser.add_argument("--strategy", default="keyword")
    eval_parser.add_argument("--adapter", default="mock")
    eval_parser.add_argument("--limit", type=int, default=20)
    sub.add_parser("report")
    args = parser.parse_args()
    if args.command == "sample-data":
        print(load_sample_data())
    elif args.command == "evaluate":
        print(run_evaluation(args.benchmark_id, args.template_id, args.strategy, args.adapter, args.limit))
    elif args.command == "report":
        print(write_report())
