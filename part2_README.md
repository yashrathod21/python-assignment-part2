# Restaurant Menu & Order Management System

## Assignment — Part 2: Data Structures

A **Restaurant Order Management System** built entirely using Python's core data structures — lists, dictionaries, and nested combinations of both.

---

## Features

- **Menu Explorer** — Displays the full menu grouped by category with availability status, and computes stats like total items, most expensive item, and items under ₹150.
- **Cart Operations** — Simulates a customer placing an order: add items (with duplicate handling), remove items, update quantities, and prints a formatted Order Summary with GST calculation.
- **Inventory Tracker with Deep Copy** — Demonstrates deep copy behaviour, deducts stock based on cart orders, and prints reorder alerts for low-stock items.
- **Daily Sales Log Analysis** — Analyses the `sales_log` dictionary to compute revenue per day, identify the best-selling day and most ordered item, and prints a numbered list of all orders using `enumerate`.

---

## Folder Structure

```
python-assignment-part2/
├── part2_order_system.py    (or .ipynb)
└── README.md
```

---

## Tasks

| Task | Description | Marks |
|------|-------------|-------|
| 1 | Explore the Menu | 5 |
| 2 | Cart Operations | 8 |
| 3 | Inventory Tracker + Deep Copy | 6 |
| 4 | Daily Sales Log Analysis | 6 |
| **Total** | | **25** |

---

## How to Run

```bash
python part2_order_system.py
```

---

## Tech Stack

- Python 3.x
- `copy` module (for `copy.deepcopy()` in Task 3)
- No external libraries required
