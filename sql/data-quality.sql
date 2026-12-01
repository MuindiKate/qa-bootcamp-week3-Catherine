-- Day 12: Data quality checks on shop.db
-- Each query returns the rows that BREAK the rule. 0 rows = rule holds.

-- Rule 1: Every order belongs to a customer that exists
-- Result: 3 rows (orders 1, 24, 48 -> customers 9001-9003 don't exist)
SELECT o.id, o.customer_id
FROM orders o
LEFT JOIN customers c ON c.id = o.customer_id
WHERE c.id IS NULL;

-- Rule 2: No two customers share an email address
-- Result: 2 rows (faraji.bello and neema.achola used twice each)
SELECT email, COUNT(*) AS how_many
FROM customers
GROUP BY email
HAVING COUNT(*) > 1;

-- Rule 3: Every order item has a quantity of at least 1
-- Result: 4 rows (items 77, 110, 130, 135 with 0 or negative quantity)
SELECT id, order_id, quantity
FROM order_items
WHERE quantity < 1;

-- Rule 4: No product has negative stock
-- Result: 0 rows, rule holds
SELECT id, name, stock
FROM products
WHERE stock < 0;

-- Proof the empty result is real: loosen the condition
-- Result: 4 rows, so the query does find rows when they exist
SELECT id, name, stock
FROM products
WHERE stock < 10;

-- Rule 5: Every order has at least one item
-- Result: 2 rows (order 11 shipped, order 36 pending, both with no items)
SELECT o.id, o.status
FROM orders o
LEFT JOIN order_items oi ON oi.order_id = o.id
WHERE oi.id IS NULL;

-- Stretch: orders whose total doesn't match the sum of their items
-- Result: 1 row (order 57: total 477.90 vs items 467.90)
SELECT o.id, o.total,
       ROUND(SUM(oi.quantity * oi.unit_price), 2) AS items_total
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
GROUP BY o.id
HAVING ROUND(o.total, 2) <> ROUND(SUM(oi.quantity * oi.unit_price), 2);
