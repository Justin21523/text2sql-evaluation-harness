import sqlglot
from sqlglot import exp


def semantic_diff(generated_sql: str, gold_sql: str) -> dict:
    try:
        generated = sqlglot.parse_one(generated_sql, read="duckdb")
        gold = sqlglot.parse_one(gold_sql, read="duckdb")
    except Exception as exc:
        return {"semantic_error_type": "syntax_error", "details": [str(exc)]}

    details: list[str] = []
    gen_tables = {table.name for table in generated.find_all(exp.Table)}
    gold_tables = {table.name for table in gold.find_all(exp.Table)}
    if gen_tables != gold_tables:
        details.append(f"tables generated={sorted(gen_tables)} gold={sorted(gold_tables)}")
        return {"semantic_error_type": "wrong_join", "details": details}

    gen_aggs = _nodes(generated, (exp.Sum, exp.Count, exp.Avg, exp.Min, exp.Max))
    gold_aggs = _nodes(gold, (exp.Sum, exp.Count, exp.Avg, exp.Min, exp.Max))
    if gen_aggs != gold_aggs:
        details.append(f"aggregations generated={gen_aggs} gold={gold_aggs}")
        return {"semantic_error_type": "wrong_aggregation", "details": details}

    if _where(generated) != _where(gold):
        details.append("where predicate differs")
        return {"semantic_error_type": "wrong_filter", "details": details}

    if _nodes(generated, (exp.Group,)) != _nodes(gold, (exp.Group,)):
        return {"semantic_error_type": "wrong_group_by", "details": ["group by differs"]}
    if _nodes(generated, (exp.Order,)) != _nodes(gold, (exp.Order,)):
        return {"semantic_error_type": "wrong_order_by", "details": ["order by differs"]}
    if _nodes(generated, (exp.Limit,)) != _nodes(gold, (exp.Limit,)):
        return {"semantic_error_type": "wrong_limit", "details": ["limit differs"]}
    return {"semantic_error_type": "", "details": []}


def classify_semantic(generated_sql: str, gold_sql: str) -> str:
    return semantic_diff(generated_sql, gold_sql).get("semantic_error_type") or "unknown_error"


def _nodes(tree: exp.Expression, types: tuple[type, ...]) -> list[str]:
    return sorted(node.sql(dialect="duckdb").lower() for node in tree.find_all(*types))


def _where(tree: exp.Expression) -> str:
    where = tree.find(exp.Where)
    return where.sql(dialect="duckdb").lower() if where else ""
