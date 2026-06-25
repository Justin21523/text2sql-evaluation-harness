-- q_001
SELECT p.product_name, SUM(oi.quantity * oi.unit_price) AS revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.order_date >= DATE '2024-05-01' AND o.order_date < DATE '2024-06-01'
GROUP BY p.product_name
ORDER BY revenue DESC
LIMIT 5;
