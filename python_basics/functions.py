# Functions: reusable blocks of code that take inputs and return a result

def greet(name):
    return f"Hello, {name}!"

def add(a, b):
    return a + b

# Default value: used when the caller doesn't pass one
def order_total(price, quantity=1):
    return price * quantity

# A function that works on a dictionary
def full_label(product):
    return f"{product['name']} (${product['price']:.2f})"

print(greet("Kat"))
print("2 + 3 =", add(2, 3))
print("Total, default qty:", order_total(14.15))
print("Total, qty 2:", order_total(14.15, 2))
print(full_label({"name": "Claw Hammer", "price": 14.15}))
