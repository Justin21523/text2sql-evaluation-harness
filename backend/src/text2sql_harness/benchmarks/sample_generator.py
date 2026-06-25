import json
from pathlib import Path

import yaml

from text2sql_harness.config import get_settings
from text2sql_harness.db.connection import connect, init_sample_warehouse, init_schema
from text2sql_harness.utils.paths import config_dir


def load_sample_data() -> dict[str, int]:
    settings = get_settings()
    data_dir = settings.resolved_sample_data_dir()
    conn = connect()
    init_schema(conn)
    init_sample_warehouse(conn)

    conn.execute("DELETE FROM bad_cases")
    conn.execute("DELETE FROM metrics")
    conn.execute("DELETE FROM predictions")
    conn.execute("DELETE FROM evaluation_runs")
    conn.execute("DELETE FROM prompt_templates")
    conn.execute("DELETE FROM questions")
    conn.execute("DELETE FROM columns")
    conn.execute("DELETE FROM tables")
    conn.execute("DELETE FROM databases")
    conn.execute("DELETE FROM benchmarks")

    conn.execute(
        "INSERT INTO benchmarks VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)",
        ["sample", "Retail Sample", "built_in", "Small synthetic sample for demo and tests."],
    )
    schema = json.loads((data_dir / "schemas.json").read_text())
    conn.execute(
        "INSERT INTO databases VALUES (?, ?, ?, ?)",
        [schema["database_id"], "sample", "Retail Sample Warehouse", "Synthetic retail warehouse benchmark."],
    )
    table_count = 0
    column_count = 0
    for table in schema["tables"]:
        table_count += 1
        row_count = conn.execute(f"SELECT COUNT(*) FROM {table['table_name']}").fetchone()[0]
        table_id = f"{schema['database_id']}.{table['table_name']}"
        conn.execute(
            "INSERT INTO tables VALUES (?, ?, ?, ?, ?)",
            [table_id, schema["database_id"], table["table_name"], table.get("description", ""), row_count],
        )
        for column in table["columns"]:
            column_count += 1
            sample_rows = conn.execute(
                f"SELECT DISTINCT {column['column_name']} FROM {table['table_name']} LIMIT 5"
            ).fetchall()
            conn.execute(
                "INSERT INTO columns VALUES (?, ?, ?, ?, ?, ?)",
                [
                    f"{table_id}.{column['column_name']}",
                    table_id,
                    column["column_name"],
                    column["data_type"],
                    column.get("description", ""),
                    json.dumps([row[0] for row in sample_rows], default=str),
                ],
            )

    question_count = 0
    for line in (data_dir / "questions.jsonl").read_text().splitlines():
        item = json.loads(line)
        question_count += 1
        conn.execute(
            "INSERT INTO questions VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                item["question_id"],
                "sample",
                item["database_id"],
                item["question"],
                item["gold_sql"],
                item.get("difficulty", "unknown"),
                json.dumps(item.get("tags", [])),
            ],
        )

    for prompt_path in sorted((config_dir() / "prompts").glob("*.yaml")):
        item = yaml.safe_load(prompt_path.read_text())
        conn.execute(
            """
            INSERT INTO prompt_templates (template_id, name, description, template_text, config_json, version, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """,
            [
                item["template_id"],
                item["name"],
                item.get("description", ""),
                item["template_text"],
                json.dumps(item.get("config", {})),
            ],
        )
    conn.close()
    return {"benchmarks": 1, "tables": table_count, "columns": column_count, "questions": question_count}
