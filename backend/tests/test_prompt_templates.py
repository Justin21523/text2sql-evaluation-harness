from text2sql_harness.prompts.renderer import render_prompt
from text2sql_harness.prompts.templates import list_templates


def test_templates_loaded_and_renderable():
    templates = list_templates()
    assert {template["template_id"] for template in templates} >= {"zero_shot", "schema_only"}
    rendered = render_prompt("schema_only", "How many orders?", "retail_sample")
    assert "orders" in rendered
    assert "How many orders?" in rendered
