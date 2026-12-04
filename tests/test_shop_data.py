# Data rules from sql/data-quality.sql, turned into tests.
# Each query returns the rows that BREAK the rule, so every test expects 0 rows.
# Known data defects are marked strict xfail: if the data gets fixed, the run tells me.
import pytest


@pytest.mark.xfail(strict=True, reason="Data defect: orders 1, 24, 48 point to customers 9001-9003 that don't exist (found Day 12 in DBeaver)")
def test_every_order_has_a_customer(db):
    rows = db.execute("""
        SELECT o.id, o.customer_id
        FROM orders o
        LEFT JOIN customers c ON c.id = o.customer_id
        WHERE c.id IS NULL
    """).fetchall()
    assert rows == [], f"{len(rows)} orders point to customers that don't exist: {rows}"


@pytest.mark.xfail(strict=True, reason="Data defect: faraji.bello@example.com and neema.achola@example.com are each used by 2 customers (found Day 12)")
def test_no_two_customers_share_an_email(db):
    rows = db.execute("""
        SELECT email, COUNT(*) AS how_many
        FROM customers
        GROUP BY email
        HAVING COUNT(*) > 1
    """).fetchall()
    assert rows == [], f"{len(rows)} emails are used more than once: {rows}"


@pytest.mark.xfail(strict=True, reason="Data defect: order items 77, 110, 130, 135 have quantity 0, -2, -1, 0 (found Day 12)")
def test_every_order_item_has_quantity_of_at_least_1(db):
    rows = db.execute("""
        SELECT id, order_id, quantity
        FROM order_items
        WHERE quantity < 1
    """).fetchall()
    assert rows == [], f"{len(rows)} order items have quantity below 1: {rows}"


def test_no_product_has_negative_stock(db):
    rows = db.execute("""
        SELECT id, name, stock
        FROM products
        WHERE stock < 0
    """).fetchall()
    assert rows == [], f"{len(rows)} products have negative stock: {rows}"


@pytest.mark.xfail(strict=True, reason="Data defect: orders 11 (shipped) and 36 (pending) have no items (found Day 12)")
def test_every_order_has_at_least_one_item(db):
    rows = db.execute("""
        SELECT o.id, o.status
        FROM orders o
        LEFT JOIN order_items oi ON oi.order_id = o.id
        WHERE oi.id IS NULL
    """).fetchall()
    assert rows == [], f"{len(rows)} orders have no items: {rows}"