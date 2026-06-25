from text2sql_harness.db.connection import connect
from text2sql_harness.utils.ids import new_id


def add_event(run_id: str, event_type: str, message: str) -> None:
    conn = connect()
    conn.execute("INSERT INTO run_events VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)", [new_id("evt"), run_id, event_type, message])
    conn.close()


def list_events(run_id: str) -> list[dict]:
    conn = connect()
    rows = conn.execute("SELECT event_id, run_id, event_type, message, created_at FROM run_events WHERE run_id = ? ORDER BY created_at", [run_id]).fetchall()
    conn.close()
    keys = ["event_id", "run_id", "event_type", "message", "created_at"]
    return [dict(zip(keys, row)) for row in rows]
