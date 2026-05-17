"""Sample data generator for DataForge demo.

Generates CSV files with intentionally introduced quality issues:
- Null values, duplicates, type mismatches, format inconsistencies.

Usage:
    python -m demo.sample_data

This creates a demo_data/ directory with sample CSV files.
"""

import csv
import os
import random
from datetime import datetime, timedelta


def generate_demo_data(output_dir: str = "demo_data"):
    """Generate sample data files with quality issues for demo purposes."""
    os.makedirs(output_dir, exist_ok=True)

    random.seed(42)
    base_date = datetime(2024, 1, 1)

    # --- Table 1: users.csv ---
    users_path = os.path.join(output_dir, "users.csv")
    users = []
    for i in range(1, 52):
        row = {
            "user_id": i if i != 15 else "",  # null user_id
            "name": random.choice(["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", None]),
            "email": f"user{i}@example.com" if i != 8 else "invalid-email",  # format issue
            "age": random.randint(18, 70) if i != 22 else "unknown",  # type mismatch
            "signup_date": (base_date + timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d"),
            "city": random.choice(["Beijing", "Shanghai", "Shenzhen", "Guangzhou", "Hangzhou"]),
        }
        users.append(row)
    # Add exact duplicate rows
    users.append(users[5].copy())  # Duplicate of row 6
    users.append(users[10].copy())  # Duplicate of row 11
    users.append(users[20].copy())  # Duplicate of row 21

    with open(users_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["user_id", "name", "email", "age", "signup_date", "city"])
        writer.writeheader()
        writer.writerows(users)

    # --- Table 2: orders.csv ---
    orders_path = os.path.join(output_dir, "orders.csv")
    orders = []
    for i in range(1, 83):
        order_date = base_date + timedelta(days=random.randint(0, 365))
        # Inconsistent date formats
        if i % 5 == 0:
            date_str = order_date.strftime("%m/%d/%Y")
        elif i % 7 == 0:
            date_str = order_date.strftime("%d-%m-%Y")
        else:
            date_str = order_date.strftime("%Y-%m-%d")

        row = {
            "order_id": i,
            "user_id": random.randint(1, 50) if i != 30 else None,  # null foreign key
            "product_id": random.randint(100, 150),
            "amount": round(random.uniform(10, 500), 2) if i != 45 else -100.0,  # negative amount
            "quantity": random.randint(1, 10) if i != 55 else 0,  # zero quantity
            "order_date": date_str,
            "status": random.choice(["completed", "pending", "cancelled", "COMPLETED", "Pending"]),  # inconsistent case
        }
        orders.append(row)

    with open(orders_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["order_id", "user_id", "product_id", "amount", "quantity", "order_date", "status"])
        writer.writeheader()
        writer.writerows(orders)

    # --- Table 3: products.csv ---
    products_path = os.path.join(output_dir, "products.csv")
    products = []
    for i in range(100, 151):
        row = {
            "product_id": i if i != 110 else None,  # null product_id
            "product_name": random.choice(["Widget A", "Widget B", "Gadget X", "Gadget Y", "Tool Z", None]),
            "category": random.choice(["electronics", "clothing", "food", "Electronics"]),  # inconsistent casing
            "price": round(random.uniform(5, 1000), 2),
            "stock": random.randint(0, 500),
            "created_at": (base_date + timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d %H:%M:%S"),
        }
        products.append(row)

    with open(products_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["product_id", "product_name", "category", "price", "stock", "created_at"])
        writer.writeheader()
        writer.writerows(products)

    # --- Table 4: interactions.csv (high null rate) ---
    interactions_path = os.path.join(output_dir, "interactions.csv")
    interactions = []
    for i in range(1, 102):
        row = {
            "interaction_id": i,
            "user_id": random.randint(1, 50) if random.random() > 0.3 else None,  # 30% null
            "action": random.choice(["click", "view", "purchase", "add_to_cart", None]),
            "page_url": f"/page/{random.randint(1, 20)}" if random.random() > 0.2 else None,
            "timestamp": (base_date + timedelta(seconds=random.randint(0, 86400 * 365))).strftime("%Y-%m-%d %H:%M:%S"),
            "duration_seconds": round(random.uniform(0.5, 300), 1) if random.random() > 0.15 else None,
        }
        interactions.append(row)

    with open(interactions_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["interaction_id", "user_id", "action", "page_url", "timestamp", "duration_seconds"])
        writer.writeheader()
        writer.writerows(interactions)

    # --- Table 5: payments.csv (mixed formats) ---
    payments_path = os.path.join(output_dir, "payments.csv")
    payments = []
    for i in range(1, 62):
        amount = round(random.uniform(10, 2000), 2)
        # Inconsistent currency formatting
        if i % 4 == 0:
            amount_str = f"${amount}"
        elif i % 6 == 0:
            amount_str = f"{amount} CNY"
        else:
            amount_str = str(amount)

        row = {
            "payment_id": i,
            "order_id": random.randint(1, 80) if i != 35 else None,
            "amount": amount_str,
            "payment_method": random.choice(["credit_card", "alipay", "wechat", "Credit Card"]),
            "payment_date": random.choice([
                (base_date + timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d"),
                (base_date + timedelta(days=random.randint(0, 365))).strftime("%Y/%m/%d"),
            ]),
            "status": random.choice(["success", "pending", "failed", "SUCCESS"]),
        }
        payments.append(row)

    with open(payments_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["payment_id", "order_id", "amount", "payment_method", "payment_date", "status"])
        writer.writeheader()
        writer.writerows(payments)

    print(f"Demo data generated in {output_dir}/:")
    print(f"  - users.csv: {len(users)} rows (with nulls, duplicates, type mismatches)")
    print(f"  - orders.csv: {len(orders)} rows (with inconsistent dates, negative amounts)")
    print(f"  - products.csv: {len(products)} rows (with nulls, inconsistent casing)")
    print(f"  - interactions.csv: {len(interactions)} rows (with 30%+ null rates)")
    print(f"  - payments.csv: {len(payments)} rows (with mixed formats)")


if __name__ == "__main__":
    generate_demo_data()
