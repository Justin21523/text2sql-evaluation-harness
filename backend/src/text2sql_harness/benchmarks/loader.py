from dataclasses import dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class BenchmarkQuestion:
    question_id: str
    database_id: str
    question: str
    gold_sql: str
    difficulty: str
    tags: list[str]


def load_jsonl(path: Path) -> list[BenchmarkQuestion]:
    questions: list[BenchmarkQuestion] = []
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        questions.append(
            BenchmarkQuestion(
                question_id=item["question_id"],
                database_id=item["database_id"],
                question=item["question"],
                gold_sql=item["gold_sql"],
                difficulty=item.get("difficulty", "unknown"),
                tags=item.get("tags", []),
            )
        )
    return questions
