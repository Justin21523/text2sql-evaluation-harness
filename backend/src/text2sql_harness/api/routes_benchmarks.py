import json
from collections import Counter
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile
from sqlglot import exp, parse_one

from text2sql_harness.benchmarks.sample_generator import load_sample_data
from text2sql_harness.db.connection import connect
from text2sql_harness.execution.executor import execute_sql

router = APIRouter(prefix="/benchmarks")


@router.get("")
def list_benchmarks() -> list[dict]:
    conn = connect()
    rows = conn.execute("SELECT benchmark_id, name, source, license_note, created_at FROM benchmarks ORDER BY benchmark_id").fetchall()
    conn.close()
    keys = ["benchmark_id", "name", "source", "license_note", "created_at"]
    return [dict(zip(keys, row)) for row in rows]


@router.get("/{benchmark_id}")
def get_benchmark(benchmark_id: str) -> dict:
    item = next((benchmark for benchmark in list_benchmarks() if benchmark["benchmark_id"] == benchmark_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Benchmark not found")
    return item


@router.post("/sample")
def create_sample() -> dict:
    return load_sample_data()


@router.get("/{benchmark_id}/questions")
def list_questions(benchmark_id: str, search: str | None = None, difficulty: str | None = None, tag: str | None = None, database_id: str | None = None) -> list[dict]:
    conn = connect()
    rows = conn.execute(
        "SELECT question_id, benchmark_id, database_id, question, gold_sql, difficulty, tags_json FROM questions WHERE benchmark_id = ? ORDER BY question_id",
        [benchmark_id],
    ).fetchall()
    conn.close()
    keys = ["question_id", "benchmark_id", "database_id", "question", "gold_sql", "difficulty", "tags_json"]
    items = []
    for row in rows:
        item = dict(zip(keys, row))
        item["tags"] = json.loads(item.pop("tags_json") or "[]")
        items.append(item)
    if search:
        items = [item for item in items if search.lower() in item["question"].lower() or search.lower() in item["question_id"].lower()]
    if difficulty:
        items = [item for item in items if item.get("difficulty") == difficulty]
    if tag:
        items = [item for item in items if tag in item.get("tags", [])]
    if database_id:
        items = [item for item in items if item.get("database_id") == database_id]
    return items


@router.get("/{benchmark_id}/summary")
def benchmark_summary(benchmark_id: str) -> dict:
    questions = list_questions(benchmark_id)
    difficulties = Counter(q.get("difficulty") or "unknown" for q in questions)
    tags = Counter(tag for q in questions for tag in q.get("tags", []))
    databases = Counter(q.get("database_id") for q in questions)
    return {
        "benchmark_id": benchmark_id,
        "question_count": len(questions),
        "difficulty_distribution": dict(difficulties),
        "tag_distribution": dict(tags),
        "database_distribution": dict(databases),
    }


@router.get("/{benchmark_id}/validate")
def validate_benchmark(benchmark_id: str) -> dict:
    questions = list_questions(benchmark_id)
    results = []
    for question in questions:
        status, rows, error = execute_sql(question["gold_sql"])
        results.append({
            "question_id": question["question_id"],
            "gold_sql_status": status,
            "row_count": len(rows or []),
            "error": error,
        })
    return {
        "benchmark_id": benchmark_id,
        "valid": all(item["gold_sql_status"] == "success" for item in results),
        "health_score": sum(1 for item in results if item["gold_sql_status"] == "success") / (len(results) or 1),
        "results": results,
    }


@router.get("/{benchmark_id}/health")
def benchmark_health(benchmark_id: str) -> dict:
    summary = benchmark_summary(benchmark_id)
    validation = validate_benchmark(benchmark_id)
    return {
        "benchmark_id": benchmark_id,
        "question_count": summary["question_count"],
        "gold_sql_health_score": validation["health_score"],
        "valid": validation["valid"],
        "difficulty_distribution": summary["difficulty_distribution"],
    }


@router.get("/{benchmark_id}/coverage")
def benchmark_coverage(benchmark_id: str) -> dict:
    questions = list_questions(benchmark_id)
    conn = connect()
    schema_rows = conn.execute(
        """
        SELECT t.table_name, c.column_name
        FROM tables t
        LEFT JOIN columns c ON c.table_id = t.table_id
        WHERE t.database_id IN (SELECT DISTINCT database_id FROM questions WHERE benchmark_id = ?)
        ORDER BY t.table_name, c.column_name
        """,
        [benchmark_id],
    ).fetchall()
    conn.close()
    all_tables = {row[0] for row in schema_rows}
    all_columns = {f"{row[0]}.{row[1]}" for row in schema_rows if row[1]}
    covered_tables: set[str] = set()
    covered_columns: set[str] = set()
    complexity = Counter()
    patterns = Counter()
    table_tag_counts: dict[tuple[str, str], int] = Counter()
    pattern_difficulty_counts: dict[tuple[str, str], int] = Counter()
    for question in questions:
        sql = question["gold_sql"]
        try:
            tree = parse_one(sql, read="duckdb")
        except Exception:
            complexity["parse_error"] += 1
            continue
        tables = {node.name for node in tree.find_all(exp.Table)}
        columns = {node.name for node in tree.find_all(exp.Column)}
        covered_tables.update(tables)
        tags = question.get("tags") or ["untagged"]
        for table in tables:
            for tag in tags:
                table_tag_counts[(table, tag)] += 1
        for table in tables:
            for column in columns:
                covered_columns.add(f"{table}.{column}")
        join_count = len(list(tree.find_all(exp.Join)))
        difficulty = question.get("difficulty") or "unknown"
        if join_count:
            patterns["join"] += 1
            pattern_difficulty_counts[("join", difficulty)] += 1
        if list(tree.find_all(exp.AggFunc)):
            patterns["aggregation"] += 1
            pattern_difficulty_counts[("aggregation", difficulty)] += 1
        if tree.find(exp.Where):
            patterns["filter"] += 1
            pattern_difficulty_counts[("filter", difficulty)] += 1
        if tree.find(exp.Order):
            patterns["order_by"] += 1
            pattern_difficulty_counts[("order_by", difficulty)] += 1
        if tree.find(exp.Limit):
            patterns["limit"] += 1
            pattern_difficulty_counts[("limit", difficulty)] += 1
        complexity["multi_join" if join_count > 1 else "single_join" if join_count == 1 else "single_table"] += 1
    summary = benchmark_summary(benchmark_id)
    uncovered_tables = sorted(all_tables - covered_tables)
    uncovered_columns = sorted(all_columns - covered_columns)
    tags = sorted(summary["tag_distribution"].keys())
    difficulties = sorted(summary["difficulty_distribution"].keys())
    pattern_names = sorted(patterns.keys())
    suggestions = [
        {
            "type": "table",
            "name": table,
            "suggested_question": f"Create a benchmark question that filters, aggregates, or joins data from `{table}`.",
            "recommended_tags": ["schema_coverage", "table_coverage"],
        }
        for table in uncovered_tables[:20]
    ] + [
        {
            "type": "column",
            "name": column,
            "suggested_question": f"Create a benchmark question that references `{column}` explicitly in SELECT, WHERE, or GROUP BY.",
            "recommended_tags": ["schema_coverage", "column_coverage"],
        }
        for column in uncovered_columns[:20]
    ]
    return {
        **summary,
        "gold_sql_complexity_distribution": dict(complexity),
        "sql_pattern_distribution": dict(patterns),
        "covered_tables": sorted(covered_tables),
        "uncovered_tables": uncovered_tables,
        "covered_columns": sorted(covered_columns & all_columns),
        "uncovered_columns": uncovered_columns,
        "coverage_suggestions": suggestions,
        "sql_pattern_coverage_matrix": {
            "x": pattern_names,
            "y": difficulties,
            "data": [[pattern_names.index(pattern), difficulties.index(difficulty), value] for (pattern, difficulty), value in pattern_difficulty_counts.items() if pattern in pattern_names and difficulty in difficulties],
        },
        "schema_table_tag_heatmap": {
            "x": sorted(all_tables),
            "y": tags,
            "data": [[sorted(all_tables).index(table), tags.index(tag), value] for (table, tag), value in table_tag_counts.items() if table in all_tables and tag in tags],
        },
        "gold_sql_complexity_drilldown": [
            {"question_id": question["question_id"], "difficulty": question.get("difficulty"), "tags": question.get("tags", []), "gold_sql": question["gold_sql"]}
            for question in questions[:100]
        ],
        "health_score_breakdown": {
            "gold_sql_health_score": benchmark_health(benchmark_id)["gold_sql_health_score"],
            "table_coverage": len(covered_tables & all_tables) / (len(all_tables) or 1),
            "column_coverage": len(covered_columns & all_columns) / (len(all_columns) or 1),
        },
        "readiness_score_explanation": [
            "Gold SQL health checks whether benchmark answers execute successfully.",
            "Table coverage measures how much of the warehouse schema appears in gold SQL.",
            "Column coverage measures whether benchmark questions exercise important schema details.",
        ],
    }


@router.post("/custom-jsonl")
async def import_custom_jsonl(file: UploadFile = File(...), benchmark_id: str | None = None, name: str = "Custom JSONL") -> dict:
    content = (await file.read()).decode()
    rows = []
    errors = []
    required = {"question_id", "database_id", "question", "gold_sql"}
    for index, line in enumerate(content.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
            missing = sorted(required - set(item))
            if missing:
                errors.append({"line": index, "error": f"missing fields: {', '.join(missing)}"})
            else:
                rows.append(item)
        except Exception as exc:
            errors.append({"line": index, "error": str(exc)})
    if errors:
        return {"imported": 0, "errors": errors}
    new_id = benchmark_id or f"custom_{uuid4().hex[:8]}"
    conn = connect()
    conn.execute("INSERT OR REPLACE INTO benchmarks VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)", [new_id, name, "custom_jsonl", "User provided JSONL benchmark."])
    for item in rows:
        conn.execute(
            "INSERT OR REPLACE INTO questions VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                item["question_id"],
                new_id,
                item["database_id"],
                item["question"],
                item["gold_sql"],
                item.get("difficulty", "unknown"),
                json.dumps(item.get("tags", [])),
            ],
        )
    conn.close()
    return {"benchmark_id": new_id, "imported": len(rows), "errors": []}
