# Demo Walkthrough

## 5-minute flow

```bash
make install
make demo-data
make api
make frontend
```

Open the frontend and walk through:

1. Overview: show deployment readiness, evaluation quality, and LLM effectiveness.
2. Ablation Dashboard: compare prompt and schema retrieval strategies.
3. Evaluation Results: click error charts and inspect filtered predictions.
4. Model Observability: compare mock vs llama.cpp, parse failures, repair rate, and latency.
5. Bad Case Replay: inspect generated SQL, gold SQL, root cause, and replay result.
6. Regression Suites: show how bad cases become repeatable regression tests.
7. Report Builder: export the report with bad case and LLM appendix.

## Interview script

Text2SQL in Agentic BI is not a chat demo problem. It is an evaluation problem:

- Can the model generate safe read-only SQL?
- Does schema retrieval improve execution accuracy?
- Which prompt template is more reliable?
- What errors recur, and can they become regression tests?
- Does a local model such as llama.cpp produce valid SQL often enough for production use?

This project answers those questions with benchmark runs, SQL safety validation, execution accuracy, bad case replay, LLM observability, and report export.

## Product pitch

Text2SQL Evaluation Harness helps a BI or data platform team measure model behavior before exposing SQL generation to users. It stores every run, prediction, prompt, retrieved schema, generated SQL, validation result, execution result, latency, and bad case. The dashboard turns those artifacts into drilldown analysis and repeatable reports.

## Demo data expectations

`make demo-data` creates:

- A deterministic retail sample benchmark.
- A mock baseline run.
- Retrieval ablation runs.
- llama.cpp before/after runs when llama.cpp is reachable.
- A regression suite from bad cases.
- An HTML report in `data/reports`.

If llama.cpp is offline, the demo still works with mock and ablation runs.

## LLM quality story

Use Model Observability to compare:

- execution accuracy
- valid SQL rate
- parse failure rate
- repair success rate
- self-correction rate
- latency p50/p95
- bad case count

The intended story is not that one prompt always wins. The story is that the platform can measure whether a prompt/model/retrieval change actually improved Text2SQL reliability.
