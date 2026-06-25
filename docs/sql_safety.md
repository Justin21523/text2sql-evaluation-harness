# SQL Safety

## Blocked statements
DROP, DELETE, UPDATE, INSERT, ALTER, TRUNCATE, CREATE, MERGE, GRANT, REVOKE, PRAGMA, ATTACH, and COPY are blocked.

## Sandbox rules
Only read-only SELECT statements are allowed. Multiple statements and semicolon injection are rejected before execution.

## Whitelist logic
Referenced tables must exist in the selected schema catalog. Referenced columns must exist on the referenced tables or in the selected database.

## Row limit
`SELECT *` on larger tables requires `LIMIT`.

## Timeout
The executor configures a DuckDB statement timeout from environment settings.

## Unsafe examples
```sql
DROP TABLE orders;
SELECT * FROM orders; DELETE FROM orders;
COPY orders TO '/tmp/orders.csv';
```

## Safe examples
```sql
SELECT order_id FROM orders LIMIT 5;
SELECT COUNT(*) FROM orders WHERE order_date >= DATE '2024-05-01';
```
