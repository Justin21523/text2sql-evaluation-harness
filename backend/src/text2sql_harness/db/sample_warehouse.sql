CREATE OR REPLACE TABLE customers (
  customer_id TEXT,
  region TEXT
);

CREATE OR REPLACE TABLE products (
  product_id TEXT,
  product_name TEXT,
  category TEXT
);

CREATE OR REPLACE TABLE orders (
  order_id TEXT,
  customer_id TEXT,
  order_date DATE
);

CREATE OR REPLACE TABLE order_items (
  order_id TEXT,
  product_id TEXT,
  quantity INTEGER,
  unit_price DOUBLE
);

INSERT INTO customers VALUES
  ('c_001', 'North'),
  ('c_002', 'South'),
  ('c_003', 'North'),
  ('c_004', 'West');

INSERT INTO products VALUES
  ('p_001', 'Notebook', 'Stationery'),
  ('p_002', 'Coffee Beans', 'Grocery'),
  ('p_003', 'Desk Lamp', 'Home'),
  ('p_004', 'Water Bottle', 'Outdoor'),
  ('p_005', 'Keyboard', 'Electronics'),
  ('p_006', 'Mouse', 'Electronics');

INSERT INTO orders VALUES
  ('o_001', 'c_001', DATE '2024-05-02'),
  ('o_002', 'c_002', DATE '2024-05-10'),
  ('o_003', 'c_003', DATE '2024-05-22'),
  ('o_004', 'c_004', DATE '2024-04-15'),
  ('o_005', 'c_001', DATE '2024-05-28');

INSERT INTO order_items VALUES
  ('o_001', 'p_001', 10, 3.50),
  ('o_001', 'p_002', 2, 18.00),
  ('o_002', 'p_003', 3, 28.00),
  ('o_002', 'p_005', 1, 80.00),
  ('o_003', 'p_004', 8, 12.00),
  ('o_003', 'p_006', 2, 25.00),
  ('o_004', 'p_005', 2, 75.00),
  ('o_005', 'p_002', 4, 18.00),
  ('o_005', 'p_005', 1, 82.00);
