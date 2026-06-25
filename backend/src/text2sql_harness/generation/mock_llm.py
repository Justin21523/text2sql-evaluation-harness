from text2sql_harness.generation.base import SQLGenerationAdapter
from text2sql_harness.retrieval.context_builder import has_required_context


class MockLLMAdapter(SQLGenerationAdapter):
    fixtures = {
        "q_001": "SELECT p.product_name, SUM(oi.quantity * oi.unit_price) AS revenue FROM orders o JOIN order_items oi ON o.order_id = oi.order_id JOIN products p ON oi.product_id = p.product_id WHERE o.order_date >= DATE '2024-05-01' AND o.order_date < DATE '2024-06-01' GROUP BY p.product_name ORDER BY revenue DESC LIMIT 5",
        "q_002": "SELECT COUNT(DISTINCT customer_id) AS customer_count FROM orders WHERE order_date >= DATE '2024-05-01' AND order_date < DATE '2024-06-01'",
        "q_003": "SELECT c.region, SUM(oi.quantity * oi.unit_price) AS revenue FROM orders o JOIN customers c ON o.customer_id = c.customer_id JOIN order_items oi ON o.order_id = oi.order_id WHERE o.order_date >= DATE '2024-05-01' AND o.order_date < DATE '2024-06-01' GROUP BY c.region ORDER BY revenue DESC LIMIT 1",
    }

    def generate_sql(self, question_id: str, question: str, prompt: str) -> str:
        if "Previous SQL:" in prompt and "Failure reason:" in prompt:
            return self.fixtures.get(question_id, "SELECT 1 AS value")
        required = {
            "q_001": {"orders", "order_items", "products"},
            "q_002": {"orders"},
            "q_003": {"orders", "order_items", "customers"},
        }
        if question_id in required and not has_required_context(prompt, required[question_id]):
            return "SELECT missing_column FROM orders LIMIT 5"
        return self.fixtures.get(question_id, "SELECT 1 AS value")
