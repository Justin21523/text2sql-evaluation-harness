from text2sql_harness.utils.ids import new_id


def collect_bad_case(conn, run_id: str, question_id: str, case_type: str, description: str, prompt_text: str, generated_sql: str, gold_sql: str, error_message: str) -> str:
    case_id = new_id("case")
    conn.execute(
        """
        INSERT INTO bad_cases (
          case_id, run_id, question_id, case_type, description, prompt_text,
          generated_sql, gold_sql, error_message, replay_status, review_status, notes
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [case_id, run_id, question_id, case_type, description, prompt_text, generated_sql, gold_sql, error_message, "pending", "open", ""],
    )
    return case_id
