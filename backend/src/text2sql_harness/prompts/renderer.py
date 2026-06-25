from text2sql_harness.catalog.schema_catalog import render_schema
from text2sql_harness.catalog.sample_rows import get_sample_rows
from text2sql_harness.prompts.examples import few_shot_examples
from text2sql_harness.prompts.templates import get_template


def render_prompt(template_id: str, question: str, database_id: str, schema_context: str | None = None) -> str:
    template = get_template(template_id)
    if template is None:
        raise ValueError(f"Unknown template: {template_id}")
    text = template["template_text"]
    sample_rows = "\n".join(f"{name}: {rows}" for name, rows in {
        "orders": get_sample_rows("orders", 2),
        "order_items": get_sample_rows("order_items", 2),
        "products": get_sample_rows("products", 2),
        "customers": get_sample_rows("customers", 2),
    }.items())
    values = {
        "question": question,
        "schema": schema_context or render_schema(database_id, include_descriptions=False),
        "schema_with_descriptions": schema_context or render_schema(database_id, include_descriptions=True),
        "sample_rows": sample_rows,
        "examples": few_shot_examples(),
    }
    for key, value in values.items():
        text = text.replace("{{ " + key + " }}", value)
        text = text.replace("{{" + key + "}}", value)
    return text
