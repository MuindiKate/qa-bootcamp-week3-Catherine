import sqlite3
from pathlib import Path

import pytest
import requests

API = "https://api.practicesoftwaretesting.com"
HEADERS = {"Accept": "application/json"}
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "shop.db"


@pytest.fixture
def cart():
    # Setup: create a fresh cart
    response = requests.post(f"{API}/carts", headers=HEADERS, timeout=10)
    assert response.status_code == 201, f"could not create cart: {response.status_code}"
    cart_id = response.json()["id"]

    # Hand the cart id to the test
    yield cart_id

    # Cleanup: runs after the test, even if it failed
    response = requests.delete(f"{API}/carts/{cart_id}", headers=HEADERS, timeout=10)
    assert response.status_code in (200, 204), f"Cart cleanup failed: DELETE returned {response.status_code}"


@pytest.fixture
def db():
    # Setup: open shop.db READ-ONLY (mode=ro), so a test can never change it
    con = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True)

    # Hand the connection to the test
    yield con

    # Cleanup: always close the connection
    con.close()