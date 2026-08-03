import os
import pandas as pd
from sqlalchemy import create_engine

# Database connection setup (SQLite for lightweight local setup)
DB_PATH = "database/warehouseiq.db"
engine = create_engine(f"sqlite:///{DB_PATH}")

DATA_DIR = "data/raw"

# Define table load order (to avoid relational issues)
tables = [
    "warehouses",
    "suppliers",
    "products",
    "customers",
    "employees",
    "inventory",
    "orders",
    "shipments"
]

print("Starting database ingestion...")

for table in tables:
    csv_file = os.path.join(DATA_DIR, f"{table}.csv")
    if os.path.exists(csv_file):
        df = pd.read_csv(csv_file)
        df.to_sql(table, engine, if_exists="replace", index=False)
        print(f" Loaded {len(df):,} records into table: '{table}'")
    else:
        print(f" Warning: File {csv_file} not found.")

print(f"\nDatabase setup complete! SQLite DB created at '{DB_PATH}'.")