# Capstone area B: my own data integrity rules for shop.db.
# Each query returns the rows that BREAK the rule, so every rule expects 0 rows.
# Uses the read-only `db` fixture from conftest.py.
import pytest

RULES = [
    pytest.param(
        """
        SELECT o.id, ROUND(o.total, 2), ROUND(SUM(oi.quantity * oi.unit_price), 2)
        FROM orders o JOIN order_items oi ON oi.order_id = o.id
        GROUP BY o.id
        HAVING ROUND(o.total, 2) <> ROUND(SUM(oi.quantity * oi.unit_price), 2)
        """,
        id="order-total-matches-items",
        marks=pytest.mark.xfail(strict=True, reason="Data defect: order 57 total is 477.90 but its items add up to 467.90 (found Day 12 stretch query)"),
    ),
    pytest.param(
        """
        SELECT oi.id, oi.product_id
        FROM order_items oi LEFT JOIN products p ON p.id = oi.product_id
        WHERE p.id IS NULL
        """,
        id="every-item-has-a-real-product",
    ),
    pytest.param(
        """
        SELECT 'product', id, price FROM products WHERE price <= 0
        UNION ALL
        SELECT 'order_item', id, unit_price FROM order_items WHERE unit_price <= 0
        """,
        id="prices-above-zero",
    ),
    pytest.param(
        """
        SELECT id, email FROM customers
        WHERE email IS NULL OR email NOT LIKE '%_@_%._%'
        """,
        id="email-has-valid-shape",
    ),
    pytest.param(
        """
        SELECT o.id, o.created_at, c.created_at
        FROM orders o JOIN customers c ON c.id = o.customer_id
        WHERE o.created_at < c.created_at
        """,
        id="order-not-before-customer-signup",
    ),
]


@pytest.mark.parametrize("sql", RULES)
def test_data_rule_has_no_violations(db, sql):
    rows = db.execute(sql).fetchall()
    assert rows == [], f"{len(rows)} rows break this rule: {rows}"