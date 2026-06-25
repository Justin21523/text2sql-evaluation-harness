import json
import yaml

from text2sql_harness.db.connection import connect
from text2sql_harness.utils.ids import new_id


def list_templates() -> list[dict]:
    conn = connect()
    rows = conn.execute(
        "SELECT template_id, name, description, template_text, config_json, version, created_at, updated_at FROM prompt_templates ORDER BY template_id"
    ).fetchall()
    conn.close()
    return [
        {
            "template_id": row[0],
            "name": row[1],
            "description": row[2],
            "template_text": row[3],
            "config": json.loads(row[4] or "{}"),
            "version": row[5],
            "created_at": row[6],
            "updated_at": row[7],
        }
        for row in rows
    ]


def get_template(template_id: str) -> dict | None:
    for template in list_templates():
        if template["template_id"] == template_id:
            return template
    return None


def upsert_template(template: dict) -> dict:
    conn = connect()
    existing = conn.execute("SELECT version FROM prompt_templates WHERE template_id = ?", [template["template_id"]]).fetchone()
    version = (existing[0] + 1) if existing else 1
    conn.execute(
        """
        INSERT OR REPLACE INTO prompt_templates (
          template_id, name, description, template_text, config_json, version, created_at, updated_at
        )
        VALUES (
          ?, ?, ?, ?, ?, ?,
          COALESCE((SELECT created_at FROM prompt_templates WHERE template_id = ?), CURRENT_TIMESTAMP),
          CURRENT_TIMESTAMP
        )
        """,
        [
            template["template_id"],
            template["name"],
            template.get("description", ""),
            template["template_text"],
            json.dumps(template.get("config", {})),
            version,
            template["template_id"],
        ],
    )
    conn.execute(
        """
        INSERT INTO prompt_template_versions VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """,
        [
            new_id("ptv"),
            template["template_id"],
            version,
            template["name"],
            template.get("description", ""),
            template["template_text"],
            json.dumps(template.get("config", {})),
        ],
    )
    conn.close()
    return get_template(template["template_id"]) or template


def export_template_yaml(template_id: str) -> str:
    template = get_template(template_id)
    if not template:
        raise ValueError("Template not found")
    return yaml.safe_dump(
        {
            "template_id": template["template_id"],
            "name": template["name"],
            "description": template["description"],
            "template_text": template["template_text"],
            "config": template["config"],
            "version": template["version"],
        },
        sort_keys=False,
        allow_unicode=True,
    )


def list_template_versions(template_id: str) -> list[dict]:
    conn = connect()
    rows = conn.execute(
        "SELECT version_id, template_id, version, name, description, template_text, config_json, created_at FROM prompt_template_versions WHERE template_id = ? ORDER BY version DESC",
        [template_id],
    ).fetchall()
    conn.close()
    keys = ["version_id", "template_id", "version", "name", "description", "template_text", "config_json", "created_at"]
    result = []
    for row in rows:
        item = dict(zip(keys, row))
        item["config"] = json.loads(item.pop("config_json") or "{}")
        result.append(item)
    return result


def duplicate_template(template_id: str, new_template_id: str | None = None) -> dict:
    template = get_template(template_id)
    if not template:
        raise ValueError("Template not found")
    template["template_id"] = new_template_id or f"{template_id}_copy"
    template["name"] = f"{template['name']} Copy"
    return upsert_template(template)


def rollback_template(template_id: str, version: int) -> dict:
    versions = list_template_versions(template_id)
    selected = next((item for item in versions if item["version"] == version), None)
    if not selected:
        raise ValueError("Template version not found")
    return upsert_template(selected)


def lint_template(template_id: str) -> dict:
    template = get_template(template_id)
    if not template:
        raise ValueError("Template not found")
    text = template["template_text"]
    warnings = []
    if "{{ question }}" not in text and "{{question}}" not in text:
        warnings.append("missing_question_placeholder")
    if "schema" not in text.lower():
        warnings.append("missing_schema_context")
    return {"template_id": template_id, "valid": not warnings, "warnings": warnings}
