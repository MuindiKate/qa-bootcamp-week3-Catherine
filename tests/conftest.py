import sqlite3
from pathlib import Path

import pytest
import requests

API = "https://api.practicesoftwaretesting.com"
HEADERS = {"Accept": "application/json"}
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "shop.db"


def api_get(url, **kwargs):
    """GET that skips the test if the shared practice API can't be reached at all.
    A wrong status code or wrong data still fails normally."""
    try:
        return requests.get(url, timeout=10, **kwargs)
    except requests.exceptions.RequestException as error:
        pytest.skip(f"Environment: practice API unreachable ({type(error).__name__})")


def api_post(url, **kwargs):
    try:
        return requests.post(url, timeout=10, **kwargs)
    except requests.exceptions.RequestException as error:
        pytest.skip(f"Environment: practice API unreachable ({type(error).__name__})")


@pytest.fixture
def cart():
    # Setup: create a fresh cart (skips if the API can't be reached)
    response = api_post(f"{API}/carts", headers=HEADERS)
    assert response.status_code == 201, f"could not create cart: {response.status_code}"
    cart_id = response.json()["id"]

    yield cart_id

    # Cleanup: runs after the test, even if it failed
    try:
        requests.delete(f"{API}/carts/{cart_id}", headers=HEADERS, timeout=10)
    except requests.exceptions.RequestException:
        pass


@pytest.fixture
def db():
    # Open shop.db READ-ONLY (mode=ro), so a test can never change it
    con = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True)
    yield con
    con.close()