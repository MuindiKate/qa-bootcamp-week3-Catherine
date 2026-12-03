import requests

API = "https://api.practicesoftwaretesting.com"
HEADERS = {"Accept": "application/json"}


def get_first_product_id():
    response = requests.get(f"{API}/products", headers=HEADERS, timeout=10)
    assert response.status_code == 200
    return response.json()["data"][0]["id"]


def test_adding_a_product_works(cart):
    print("Cart id:", cart)
    product_id = get_first_product_id()

    add = requests.post(
        f"{API}/carts/{cart}",
        json={"product_id": product_id, "quantity": 1},
        headers=HEADERS,
        timeout=10,
    )
    assert add.status_code == 200, add.text

    check = requests.get(f"{API}/carts/{cart}", headers=HEADERS, timeout=10)
    assert check.status_code == 200
    items = check.json()["cart_items"]
    assert any(item["product_id"] == product_id for item in items), "product not in cart"


def test_missing_quantity_is_rejected(cart):
    print("Cart id:", cart)
    product_id = get_first_product_id()

    response = requests.post(
        f"{API}/carts/{cart}",
        json={"product_id": product_id},
        headers=HEADERS,
        timeout=10,
    )
    assert response.status_code == 422, response.text
    assert "quantity" in response.text.lower(), "error message should mention quantity"
    #assert False, "failing on purpose to prove cleanup runs"