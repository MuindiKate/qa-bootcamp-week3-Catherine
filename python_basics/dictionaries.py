# Dictionaries: store data as key -> value pairs (like a JSON object)

user = {
    "name": "Kat",
    "email": "kat@example.com",
    "age": 23,
    "notifications": True,
}

# Read a value by its key
print("Name:", user["name"])

# .get() is safer: it returns a default instead of crashing if the key is missing
print("Phone:", user.get("phone", "not provided"))

# Change a value and add a new key
user["age"] = 24
user["country"] = "Kenya"

# Check whether a key exists
if "email" in user:
    print("Email is set:", user["email"])

# Loop through every key and value
for key, value in user.items():
    print(f"{key}: {value}")

# A list of dictionaries, like rows coming back from the database
customers = [
    {"id": 1, "name": "Faraji", "country": "Kenya"},
    {"id": 2, "name": "Neema", "country": "Tanzania"},
]
for c in customers:
    print(c["id"], c["name"], "-", c["country"])
