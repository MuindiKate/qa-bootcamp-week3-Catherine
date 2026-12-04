import requests

API = "https://api.practicesoftwaretesting.com"
HEADERS = {"Accept": "application/json"}


def test_get_products_returns_200_and_a_total():
    response = requests.get(f"{API}/products", headers=HEADERS, timeout=10)

    assert response.status_code == 200
    body = response.json()
    # Don't hard-code the count: the catalogue changes
    assert isinstance(body["total"], int), "total should be a number"
    assert body["total"] > 0, "there should be at least one product"


def test_first_product_has_a_name_and_a_price():
    response = requests.get(f"{API}/products", headers=HEADERS, timeout=10)

    assert response.status_code == 200
    products = response.json()["data"]
    assert len(products) > 0, "the product list is empty"

    first = products[0]
    assert isinstance(first["name"], str) and first["name"].strip() != "", "name should be non-empty text"
    assert isinstance(first["price"], (int, float)), "price should be a number"
    assert first["price"] >= 0, "price should not be negative"