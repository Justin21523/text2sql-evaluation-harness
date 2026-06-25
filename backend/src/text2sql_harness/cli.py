import argparse
import json

from text2sql_harness.bad_cases.report import write_report
from text2sql_harness.benchmarks.sample_generator import load_sample_data
from text2sql_harness.demo import demo_seed
from text2sql_harness.deployment import deployment_check, llama_check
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
    demo_parser = sub.add_parser("demo-seed")
    demo_parser.add_argument("--skip-llama", action="store_true")
    sub.add_parser("deployment-check")
    sub.add_parser("llama-check")
    sub.add_parser("report")
    args = parser.parse_args()
    if args.command == "sample-data":
        print(load_sample_data())
    elif args.command == "evaluate":
        print(run_evaluation(args.benchmark_id, args.template_id, args.strategy, args.adapter, args.limit))
    elif args.command == "demo-seed":
        print(json.dumps(demo_seed(include_llama=not args.skip_llama), default=str, indent=2))
    elif args.command == "deployment-check":
        print(json.dumps(deployment_check(), default=str, indent=2))
    elif args.command == "llama-check":
        print(json.dumps(llama_check(), default=str, indent=2))
    elif args.command == "report":
        print(write_report())
