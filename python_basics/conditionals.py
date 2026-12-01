# Conditionals: run different code depending on whether something is true

def check_stock(stock):
    if stock < 0:
        return "INVALID: negative stock"
    elif stock == 0:
        return "Out of stock"
    elif stock < 10:
        return "Low stock"
    else:
        return "In stock"

for s in [-1, 0, 5, 50]:
    print(s, "->", check_stock(s))

# Combining conditions with and / or / not
def can_checkout(cart_items, logged_in):
    return cart_items > 0 and logged_in

print("Empty cart, logged in:", can_checkout(0, True))
print("2 items, logged in:", can_checkout(2, True))
print("2 items, logged out:", can_checkout(2, False))

# Truthy / falsy: empty strings, 0 and None count as False
email = ""
if not email:
    print("Email is missing")
