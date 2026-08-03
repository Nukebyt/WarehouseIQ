import os
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from prophet import Prophet
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

try:
    import plotly.express as px
except ImportError:
    px = None
    print("Warning: Plotly is not installed. Interactive plots will not work. Install plotly with pip install plotly.")

# Ensure processed directory exists
PROCESSED_DIR = "data/processed"
os.makedirs(PROCESSED_DIR, exist_ok=True)

# 1. Connect to SQLite Database
DB_PATH = "database/warehouseiq.db"
engine = create_engine(f"sqlite:///{DB_PATH}")

print("--- Starting Predictive Analytics Pipeline ---")

# -------------------------------------------------------------
# PART 1: Demand Forecasting with Prophet
# -------------------------------------------------------------
print("\n[1/2] Training Demand Forecasting Model (Prophet)...")
query_orders = """
SELECT DATE(order_datetime) as ds, COUNT(order_id) as y
FROM orders
GROUP BY DATE(order_datetime)
ORDER BY ds;
"""
df_daily_orders = pd.read_sql(query_orders, engine)
df_daily_orders['ds'] = pd.to_datetime(df_daily_orders['ds'])

# Initialize and fit Prophet model
model_prophet = Prophet(yearly_seasonality=True, weekly_seasonality=True, daily_seasonality=False)
model_prophet.fit(df_daily_orders)

# Forecast next 30 days
future = model_prophet.make_future_dataframe(periods=30)
forecast = model_prophet.predict(future)

# Save predictions to CSV for Power BI ingestion
forecast_output = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail(30)
forecast_output.columns = ['date', 'forecasted_orders', 'lower_bound', 'upper_bound']
forecast_output.to_csv(os.path.join(PROCESSED_DIR, "demand_forecast_30days.csv"), index=False)
print(f" Success: 30-day demand forecast generated and saved to '{PROCESSED_DIR}/demand_forecast_30days.csv'")

# -------------------------------------------------------------
# PART 2: Delay Prediction with Machine Learning
# -------------------------------------------------------------
print("\n[2/2] Training Delay Prediction Model (Random Forest)...")
query_ml = """
SELECT 
    o.quantity,
    o.unit_price,
    o.total_amount,
    o.picking_time_minutes,
    p.weight_kg,
    o.order_status
FROM orders o
JOIN products p ON o.product_id = p.product_id;
"""
df_ml = pd.read_sql(query_ml, engine)

# Target variable: 1 if Delayed, 0 otherwise
df_ml['is_delayed'] = (df_ml['order_status'] == 'Delayed').astype(int)

# Feature selection
features = ['quantity', 'unit_price', 'total_amount', 'picking_time_minutes', 'weight_kg']
X = df_ml[features]
y = df_ml['is_delayed']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(X_train, y_train)

y_pred = clf.predict(X_test)
acc = accuracy_score(y_test, y_pred)

print(f" Success: Delay Prediction Model trained with Accuracy: {acc * 100:.2f}%")

# Feature Importance Summary
importance_df = pd.DataFrame({
    'Feature': features,
    'Importance': clf.feature_importances_
}).sort_values(by='Importance', ascending=False)

importance_df.to_csv(os.path.join(PROCESSED_DIR, "delay_feature_importance.csv"), index=False)
print(f" Success: Feature importances saved to '{PROCESSED_DIR}/delay_feature_importance.csv'")
print("\nAnalytics pipeline completed successfully!")