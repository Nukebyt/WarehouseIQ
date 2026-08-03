import os
import random
import numpy as np
import pandas as pd
from faker import Faker
from datetime import datetime, timedelta

# Initialize Faker with deterministic seed for reproducibility
fake = Faker()
Faker.seed(42)
np.random.seed(42)
random.seed(42)

OUTPUT_DIR = "data/raw"
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("Starting data generation...")

# 1. Warehouses
warehouses = [
    {"warehouse_id": "WH-001", "warehouse_name": "Central Hub", "location": "Chicago, IL", "capacity_sqft": 250000},
    {"warehouse_id": "WH-002", "warehouse_name": "East Coast Depot", "location": "Newark, NJ", "capacity_sqft": 180000},
    {"warehouse_id": "WH-003", "warehouse_name": "West Fulfillment", "location": "Reno, NV", "capacity_sqft": 210000},
    {"warehouse_id": "WH-004", "warehouse_name": "South Gateway", "location": "Dallas, TX", "capacity_sqft": 150000},
]
df_warehouses = pd.DataFrame(warehouses)
df_warehouses.to_csv(f"{OUTPUT_DIR}/warehouses.csv", index=False)

# 2. Suppliers
suppliers = []
for i in range(1, 51):
    suppliers.append({
        "supplier_id": f"SUP-{i:03d}",
        "supplier_name": fake.company(),
        "contact_person": fake.name(),
        "lead_time_days": random.randint(3, 14),
        "reliability_rating": round(random.uniform(3.5, 5.0), 2)
    })
df_suppliers = pd.DataFrame(suppliers)
df_suppliers.to_csv(f"{OUTPUT_DIR}/suppliers.csv", index=False)

# 3. Products
categories = ["Electronics", "Apparel", "Home & Kitchen", "Automotive", "Sports & Outdoors"]
products = []
for i in range(1, 501):
    category = random.choice(categories)
    cost = round(random.uniform(5.0, 300.0), 2)
    products.append({
        "product_id": f"PROD-{i:04d}",
        "product_name": f"{category} Item {i}",
        "category": category,
        "unit_cost": cost,
        "unit_price": round(cost * random.uniform(1.3, 2.2), 2),
        "supplier_id": random.choice(suppliers)["supplier_id"],
        "weight_kg": round(random.uniform(0.1, 25.0), 2)
    })
df_products = pd.DataFrame(products)
df_products.to_csv(f"{OUTPUT_DIR}/products.csv", index=False)

# 4. Customers
customers = []
for i in range(1, 5001):
    customers.append({
        "customer_id": f"CUST-{i:05d}",
        "customer_name": fake.name(),
        "city": fake.city(),
        "state": fake.state_abbr(),
        "customer_segment": random.choice(["Retail", "Wholesale", "Corporate"])
    })
df_customers = pd.DataFrame(customers)
df_customers.to_csv(f"{OUTPUT_DIR}/customers.csv", index=False)

# 5. Employees
roles = ["Picker", "Packer", "Forklift Operator", "Supervisor"]
employees = []
for i in range(1, 101):
    wh = random.choice(warehouses)
    employees.append({
        "employee_id": f"EMP-{i:03d}",
        "employee_name": fake.name(),
        "warehouse_id": wh["warehouse_id"],
        "role": random.choice(roles),
        "shift": random.choice(["Morning", "Evening", "Night"]),
        "hourly_rate": round(random.uniform(18.0, 32.0), 2)
    })
df_employees = pd.DataFrame(employees)
df_employees.to_csv(f"{OUTPUT_DIR}/employees.csv", index=False)

# 6. Inventory
inventory = []
for wh in warehouses:
    for prod in products:
        stock_on_hand = random.randint(10, 500)
        reorder_point = random.randint(20, 80)
        inventory.append({
            "warehouse_id": wh["warehouse_id"],
            "product_id": prod["product_id"],
            "stock_on_hand": stock_on_hand,
            "reorder_point": reorder_point,
            "safety_stock": int(reorder_point * 0.5),
            "last_restock_date": fake.date_between(start_date="-90d", end_date="today")
        })
df_inventory = pd.DataFrame(inventory)
df_inventory.to_csv(f"{OUTPUT_DIR}/inventory.csv", index=False)

# 7. Orders & Shipments (Generating ~100k line items)
print("Generating ~100,000 order items...")
start_date = datetime(2025, 1, 1)
end_date = datetime(2026, 6, 30)
total_days = (end_date - start_date).days

orders = []
shipments = []

order_counter = 1
shipment_counter = 1

# Generate orders across time span
for day in range(total_days):
    current_date = start_date + timedelta(days=day)
    # Seasonal bump in Q4 / holiday season
    daily_volume = random.randint(180, 260)
    if current_date.month in [11, 12]:
        daily_volume = int(daily_volume * 1.5)

    for _ in range(daily_volume):
        order_id = f"ORD-{order_counter:07d}"
        cust = random.choice(customers)
        wh = random.choice(warehouses)
        prod = random.choice(products)
        emp = random.choice([e for e in employees if e["warehouse_id"] == wh["warehouse_id"]])

        order_time = current_date + timedelta(
            hours=random.randint(6, 22),
            minutes=random.randint(0, 59)
        )

        quantity = random.randint(1, 10)
        total_amount = round(quantity * prod["unit_price"], 2)

        # Operational SLAs
        picking_time_min = round(random.normalvariate(15, 5), 2)
        picking_time_min = max(3.0, picking_time_min)
        
        status_weights = ["Completed", "Pending", "Cancelled", "Delayed"]
        status = random.choices(status_weights, weights=[0.82, 0.08, 0.04, 0.06])[0]

        orders.append({
            "order_id": order_id,
            "customer_id": cust["customer_id"],
            "warehouse_id": wh["warehouse_id"],
            "product_id": prod["product_id"],
            "employee_id": emp["employee_id"],
            "order_datetime": order_time.strftime("%Y-%m-%d %H:%M:%S"),
            "quantity": quantity,
            "unit_price": prod["unit_price"],
            "total_amount": total_amount,
            "picking_time_minutes": picking_time_min,
            "order_status": status
        })

        # Generate shipment for completed/delayed orders
        if status in ["Completed", "Delayed"]:
            dispatch_delay_hrs = random.uniform(2, 36) if status == "Completed" else random.uniform(48, 96)
            dispatch_time = order_time + timedelta(hours=dispatch_delay_hrs)
            
            shipments.append({
                "shipment_id": f"SHP-{shipment_counter:07d}",
                "order_id": order_id,
                "carrier": random.choice(["FedEx", "UPS", "DHL", "USPS"]),
                "dispatch_datetime": dispatch_time.strftime("%Y-%m-%d %H:%M:%S"),
                "delivery_status": "Delivered" if status == "Completed" else "In Transit / Late",
                "shipping_cost": round(random.uniform(5.0, 45.0), 2)
            })
            shipment_counter += 1

        order_counter += 1

df_orders = pd.DataFrame(orders)
df_orders.to_csv(f"{OUTPUT_DIR}/orders.csv", index=False)

df_shipments = pd.DataFrame(shipments)
df_shipments.to_csv(f"{OUTPUT_DIR}/shipments.csv", index=False)

print(f"Data generation complete! Exported to '{OUTPUT_DIR}/'.")
print(f"Total Orders Generated: {len(df_orders)}")
print(f"Total Shipments Generated: {len(df_shipments)}")