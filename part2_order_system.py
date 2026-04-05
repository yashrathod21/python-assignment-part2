# part2_order_system.py
# Part 2 Assignment — Restaurant Menu & Order Management System
# Using dictionaries, lists of dicts, and nested data structures throughout

import copy  # I need this for Task 3 — deep copying the inventory before modifying it


# ─────────────────────────────────────────────
# PROVIDED DATA — copied exactly as given, not touching any of the values
# ─────────────────────────────────────────────

# the menu is a dict of dicts — each item maps to its category, price, and availability
menu = {
    "Paneer Tikka":   {"category": "Starters",  "price": 180.0, "available": True},
    "Chicken Wings":  {"category": "Starters",  "price": 220.0, "available": False},
    "Veg Soup":       {"category": "Starters",  "price": 120.0, "available": True},
    "Butter Chicken": {"category": "Mains",     "price": 320.0, "available": True},
    "Dal Tadka":      {"category": "Mains",     "price": 180.0, "available": True},
    "Veg Biryani":    {"category": "Mains",     "price": 250.0, "available": True},
    "Garlic Naan":    {"category": "Mains",     "price":  40.0, "available": True},
    "Gulab Jamun":    {"category": "Desserts",  "price":  90.0, "available": True},
    "Rasgulla":       {"category": "Desserts",  "price":  80.0, "available": True},
    "Ice Cream":      {"category": "Desserts",  "price": 110.0, "available": False},
}

# inventory is also a dict of dicts — stock count and the level at which we should reorder
inventory = {
    "Paneer Tikka":   {"stock": 10, "reorder_level": 3},
    "Chicken Wings":  {"stock":  8, "reorder_level": 2},
    "Veg Soup":       {"stock": 15, "reorder_level": 5},
    "Butter Chicken": {"stock": 12, "reorder_level": 4},
    "Dal Tadka":      {"stock": 20, "reorder_level": 5},
    "Veg Biryani":    {"stock":  6, "reorder_level": 3},
    "Garlic Naan":    {"stock": 30, "reorder_level": 10},
    "Gulab Jamun":    {"stock":  5, "reorder_level": 2},
    "Rasgulla":       {"stock":  4, "reorder_level": 3},
    "Ice Cream":      {"stock":  7, "reorder_level": 4},
}

# sales_log is a dict where each key is a date and the value is a list of orders for that day
# each order is its own dict with an id, list of items, and total price
sales_log = {
    "2025-01-01": [
        {"order_id": 1, "items": ["Paneer Tikka", "Garlic Naan"],       "total": 220.0},
        {"order_id": 2, "items": ["Gulab Jamun", "Veg Soup"],           "total": 210.0},
        {"order_id": 3, "items": ["Butter Chicken", "Garlic Naan"],     "total": 360.0},
    ],
    "2025-01-02": [
        {"order_id": 4, "items": ["Dal Tadka", "Garlic Naan"],          "total": 220.0},
        {"order_id": 5, "items": ["Veg Biryani", "Gulab Jamun"],        "total": 340.0},
    ],
    "2025-01-03": [
        {"order_id": 6, "items": ["Paneer Tikka", "Rasgulla"],          "total": 260.0},
        {"order_id": 7, "items": ["Butter Chicken", "Veg Biryani"],     "total": 570.0},
        {"order_id": 8, "items": ["Garlic Naan", "Gulab Jamun"],        "total": 130.0},
    ],
    "2025-01-04": [
        {"order_id": 9,  "items": ["Dal Tadka", "Garlic Naan", "Rasgulla"], "total": 300.0},
        {"order_id": 10, "items": ["Paneer Tikka", "Gulab Jamun"],          "total": 270.0},
    ],
}


# ─────────────────────────────────────────────
# TASK 1 — Explore the Menu (5 marks)
# ─────────────────────────────────────────────

print("\n" + "=" * 50)
print("TASK 1 — Menu Explorer")
print("=" * 50)

# to group by category I first need to know what categories exist
# using a set comprehension removes duplicates automatically, then I sort for consistent order
categories = sorted(set(details["category"] for details in menu.values()))

# outer loop over categories, inner loop over all menu items
# I filter by category inside the inner loop rather than restructuring the data
for category in categories:
    print(f"\n===== {category} =====")
    for item_name, details in menu.items():
        if details["category"] == category:
            # one-liner ternary — cleaner than a full if/else just to set a label
            status = "[Available]" if details["available"] else "[Unavailable]"
            print(f"{item_name:<20} ₹{details['price']:<8.2f} {status}")

print()

# len() on the dict gives total items — simpler than looping and counting manually
total_items     = len(menu)
# summing 1 for each item where available is True — same idea as counting with a condition
available_items = sum(1 for d in menu.values() if d["available"])

# max() with a lambda lets me find the key (item name) whose price value is highest
most_expensive_name  = max(menu, key=lambda item: menu[item]["price"])
most_expensive_price = menu[most_expensive_name]["price"]

# list comprehension with a condition — only keeps items where price < 150
budget_items = [(name, details["price"]) for name, details in menu.items() if details["price"] < 150]

print(f"Total items on menu    : {total_items}")
print(f"Available items        : {available_items}")
print(f"Most expensive item    : {most_expensive_name} (₹{most_expensive_price})")
print("Items priced under ₹150:")
for name, price in budget_items:
    print(f"  {name} — ₹{price}")


# ─────────────────────────────────────────────
# TASK 2 — Cart Operations (8 marks)
# ─────────────────────────────────────────────

print("\n" + "=" * 50)
print("TASK 2 — Cart Operations")
print("=" * 50)

# the cart is a list of dicts — each dict represents one line item in the order
# starting empty and building it up through add/remove operations
cart = []

def add_to_cart(item_name, quantity):
    """Try to add an item to the cart. Updates quantity if already there."""
    # check 1: item has to actually exist on the menu before anything else
    if item_name not in menu:
        print(f"  ✗ '{item_name}' does not exist in the menu.")
        return

    # check 2: even if it exists, it might be marked unavailable
    if not menu[item_name]["available"]:
        print(f"  ✗ '{item_name}' is currently unavailable.")
        return

    # check 3: scan the cart — if it's already in there, just increase the quantity
    # this prevents duplicate entries for the same item
    for entry in cart:
        if entry["item"] == item_name:
            entry["quantity"] += quantity
            print(f"  ↑ '{item_name}' already in cart — quantity updated to {entry['quantity']}.")
            return

    # if we reach here, all checks passed and the item isn't in the cart yet
    cart.append({
        "item":     item_name,
        "quantity": quantity,
        "price":    menu[item_name]["price"]
    })
    print(f"  ✓ Added '{item_name}' x{quantity} to cart.")


def remove_from_cart(item_name):
    """Remove an item from the cart by name, or warn if it's not there."""
    for entry in cart:
        if entry["item"] == item_name:
            cart.remove(entry)
            print(f"  ✓ Removed '{item_name}' from cart.")
            return
    # if we looped through without finding it, the item just isn't in the cart
    print(f"  ✗ '{item_name}' is not in the cart.")


def update_quantity(item_name, new_quantity):
    """Change the quantity of an item that's already in the cart."""
    for entry in cart:
        if entry["item"] == item_name:
            entry["quantity"] = new_quantity
            print(f"  ✓ Updated '{item_name}' quantity to {new_quantity}.")
            return
    print(f"  ✗ '{item_name}' is not in the cart.")


def print_cart():
    """Print every item in the cart with its line total."""
    if not cart:
        print("  (cart is empty)")
    else:
        for entry in cart:
            print(f"  {entry['item']:<20} x{entry['quantity']}  ₹{entry['price'] * entry['quantity']:.2f}")
    print()


# running through the exact sequence the assignment asked for
print("\n--- Step 1: Add Paneer Tikka x2 ---")
add_to_cart("Paneer Tikka", 2)
print_cart()

print("--- Step 2: Add Gulab Jamun x1 ---")
add_to_cart("Gulab Jamun", 1)
print_cart()

print("--- Step 3: Add Paneer Tikka x1 (should update quantity to 3, not duplicate) ---")
add_to_cart("Paneer Tikka", 1)
print_cart()

print("--- Step 4: Try to add Mystery Burger (doesn't exist) ---")
add_to_cart("Mystery Burger", 1)
print_cart()

print("--- Step 5: Try to add Chicken Wings (unavailable) ---")
add_to_cart("Chicken Wings", 1)
print_cart()

print("--- Step 6: Remove Gulab Jamun ---")
remove_from_cart("Gulab Jamun")
print_cart()

# calculating the order total — subtotal from cart, then adding 5% GST on top
print("========== Order Summary ==========")
subtotal = sum(entry["price"] * entry["quantity"] for entry in cart)
gst      = subtotal * 0.05
total    = subtotal + gst

for entry in cart:
    line_total = entry["price"] * entry["quantity"]
    print(f"{entry['item']:<20} x{entry['quantity']}  ₹{line_total:.2f}")

print("-----------------------------------")
print(f"{'Subtotal:':<20} ₹{subtotal:.2f}")
print(f"{'GST (5%):':<20} ₹{gst:.2f}")
print(f"{'Total Payable:':<20} ₹{total:.2f}")
print("===================================")


# ─────────────────────────────────────────────
# TASK 3 — Inventory Tracker with Deep Copy (6 marks)
# ─────────────────────────────────────────────

print("\n" + "=" * 50)
print("TASK 3 — Inventory Tracker + Deep Copy")
print("=" * 50)

# deepcopy is important here because inventory is a nested dict
# a regular assignment (inventory_backup = inventory) would just copy the reference —
# both variables would point to the same object, so changes to one would affect the other
# copy.deepcopy() creates a brand new independent copy all the way down
inventory_backup = copy.deepcopy(inventory)

# I'll prove the deep copy works by manually changing a value and checking both dicts
print("\nProving deep copy works — changing Paneer Tikka stock to 99 in inventory:")
inventory["Paneer Tikka"]["stock"] = 99
print(f"  inventory['Paneer Tikka']['stock']        = {inventory['Paneer Tikka']['stock']}")
print(f"  inventory_backup['Paneer Tikka']['stock'] = {inventory_backup['Paneer Tikka']['stock']}")
print("  ✓ Backup stayed at 10 — deep copy is working correctly.\n")

# restoring the original value before I do the real order fulfilment
inventory["Paneer Tikka"]["stock"] = 10
print("Inventory restored.\n")

# deducting stock based on the cart we built in Task 2
# the cart only has Paneer Tikka x3 at this point
print("--- Simulating order fulfilment ---")
for entry in cart:
    item_name  = entry["item"]
    qty_needed = entry["quantity"]

    if item_name in inventory:
        available_stock = inventory[item_name]["stock"]

        if available_stock >= qty_needed:
            inventory[item_name]["stock"] -= qty_needed
            print(f"  ✓ Deducted {qty_needed} of '{item_name}'. Remaining: {inventory[item_name]['stock']}")
        else:
            # can't go below 0 — deduct only what's there and warn
            print(f"  ⚠ Only {available_stock} left for '{item_name}', needed {qty_needed}. Deducting {available_stock}.")
            inventory[item_name]["stock"] = 0

print()

# looping through inventory and flagging anything at or below its reorder threshold
print("--- Reorder Alerts ---")
for item_name, data in inventory.items():
    if data["stock"] <= data["reorder_level"]:
        print(f"  △ Reorder Alert: {item_name} — Only {data['stock']} unit(s) left (reorder level: {data['reorder_level']})")

print()

# printing both dicts side by side to show the backup wasn't touched by fulfilment
print("--- inventory vs inventory_backup (Paneer Tikka) ---")
print(f"  inventory        : {inventory['Paneer Tikka']}")
print(f"  inventory_backup : {inventory_backup['Paneer Tikka']}")
print("  ✓ The backup still has the original stock — deep copy protected it.")


# ─────────────────────────────────────────────
# TASK 4 — Daily Sales Log Analysis (6 marks)
# ─────────────────────────────────────────────

print("\n" + "=" * 50)
print("TASK 4 — Daily Sales Log Analysis")
print("=" * 50)

# 1. total revenue per day — looping through sales_log and summing the "total" field
# for each list of orders on that date
print("\n--- Revenue Per Day ---")
daily_revenue = {}
for date, orders in sales_log.items():
    daily_revenue[date] = sum(order["total"] for order in orders)
    print(f"  {date} : ₹{daily_revenue[date]:.2f}")

# 2. max() with a lambda finds the date key that maps to the highest revenue
best_day = max(daily_revenue, key=lambda d: daily_revenue[d])
print(f"\nBest-selling day: {best_day} (₹{daily_revenue[best_day]:.2f})")

# 3. counting how many individual orders each item appears in across all days
# .get(item, 0) is a safe way to increment — returns 0 if the key doesn't exist yet
item_order_count = {}
for date, orders in sales_log.items():
    for order in orders:
        for item in order["items"]:
            item_order_count[item] = item_order_count.get(item, 0) + 1

most_ordered_item = max(item_order_count, key=lambda i: item_order_count[i])
print(f"Most ordered item : {most_ordered_item} (appeared in {item_order_count[most_ordered_item]} orders)")

# 4. adding the new day using .update() — it merges the new key-value pair into the dict
new_day_data = {
    "2025-01-05": [
        {"order_id": 11, "items": ["Butter Chicken", "Gulab Jamun", "Garlic Naan"], "total": 450.0},
        {"order_id": 12, "items": ["Paneer Tikka", "Rasgulla"],                      "total": 260.0},
    ]
}
sales_log.update(new_day_data)

# recomputing everything from scratch now that the new day is in the log
print("\n--- Revenue Per Day (updated with 2025-01-05) ---")
daily_revenue = {}
for date, orders in sales_log.items():
    daily_revenue[date] = sum(order["total"] for order in orders)
    print(f"  {date} : ₹{daily_revenue[date]:.2f}")

best_day = max(daily_revenue, key=lambda d: daily_revenue[d])
print(f"\nBest-selling day (updated): {best_day} (₹{daily_revenue[best_day]:.2f})")

item_order_count = {}
for date, orders in sales_log.items():
    for order in orders:
        for item in order["items"]:
            item_order_count[item] = item_order_count.get(item, 0) + 1

most_ordered_item = max(item_order_count, key=lambda i: item_order_count[i])
print(f"Most ordered item (updated): {most_ordered_item} (appeared in {item_order_count[most_ordered_item]} orders)")

# 5. numbered list of all orders — I'm using a manual counter here because
# enumerate() works on one iterable at a time and I'm looping through nested structures
print("\n--- All Orders (numbered) ---")
counter = 1
for date, orders in sales_log.items():
    for order in orders:
        items_str = ", ".join(order["items"])
        print(f"  {counter}. [{date}] Order #{order['order_id']} — ₹{order['total']:.2f} — Items: {items_str}")
        counter += 1
