import requests

API = "https://api.practicesoftwaretesting.com"

response = requests.get(
    f"{API}/products",
    headers={"Accept": "application/json"},
    timeout=10,
)

print("Status code:", response.status_code)
print("Total products:", response.json()["total"])