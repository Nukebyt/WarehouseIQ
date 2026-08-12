# WarehouseIQ: End-to-End Supply Chain Operations & Predictive Analytics Dashboard

![Power BI](https://img.shields.io/badge/Power_BI-Desktop-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Machine Learning](https://img.shields.io/badge/Machine_Learning-Prophet_%26_Random_Forest-FF6F61?style=for-the-badge)
![Data Model](https://img.shields.io/badge/Data_Model-Star_Schema-008080?style=for-the-badge)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

WarehouseIQ is an enterprise-grade analytics solution designed to optimize warehouse fulfillment operations, monitor order status trends, manage inventory thresholds, and leverage machine learning for predictive order demand and delay driver analysis.

---

## 📌 Executive Summary & Key Strategic Insights

1. **Fulfillment Bottleneck & Delay Drivers**: While the overall **On-Time Dispatch Rate stands at 81.92%** across **126K total orders** generating **$185.62M in revenue**, Random Forest feature importance analysis reveals that `picking_time_minutes` is the single primary driver (over 60% importance) of fulfillment delays.
2. **Inventory Stockout Exposure**: Automated DAX triggers identified **157 critical SKUs** that have breached safety stock limits and reorder points out of 505K units on hand.
3. **Balanced Regional Load**: Fulfillment load is evenly distributed across *Central Hub, East Coast Depot, West Fulfillment,* and *South Gateway* (~31K orders each), indicating balanced regional demand but structural operational bottlenecks in item picking efficiency.

---

## 🎯 Key Performance Indicators (KPIs) and Why We Chose Them

* **Total Orders**
  - Tracks overall business volume and gives a baseline for measuring fulfillment efficiency, revenue contribution, and operational workload.
* **Completed Orders**
  - Shows successful fulfillment output, separating actual throughput from orders still pending, delayed, or cancelled.
* **On-Time Dispatch Rate**
  - Measures fulfillment reliability and customer service performance. This KPI is central because reducing delays improves customer satisfaction and lowers expediting costs.
* **Total Revenue**
  - Connects operational performance to financial impact, helping stakeholders quantify the business value of inventory and dispatch improvements.
* **Avg Order Processing Time**
  - Reveals operational efficiency across the warehouse floor. Lower processing time points to better picking, packing, and dispatch coordination.
* **Stockout Alert Count**
  - Identifies inventory risk before it becomes a disruption. We chose this to focus attention on replenishment priorities and avoid lost sales.
* **Forecasted Demand**
  - Supports planning by projecting future order volume, enabling inventory and staffing decisions that align with expected demand.
* **Delay Feature Importance**
  - Highlights the most actionable delay drivers, so operations teams know where to invest process or labor improvements first.

---

## 📊 Dashboard Architecture & Key Visuals

### Page 1: Executive Operations Dashboard
* **KPI Header Cards**: Total Orders (`126K`), Completed Orders (`103K`), Total Revenue (`$185.62M`), Avg Processing Time (`15.01 mins`), On-Time Dispatch Rate (`81.92%`).
* **Order Volume Trend Over Time**: Line chart tracking order velocity across fiscal periods.
* **Order Status Breakdown**: Donut chart detailing Completed, Pending, Delayed, and Cancelled fulfillment states.
* **Order Fulfillment Performance by Warehouse**: Clustered bar chart measuring throughput and order completion across all major distribution hubs.
* **Global Interactive Filters**: Date range slider and warehouse selection slicers.

### Page 2: Inventory & Predictive Analytics
* **Prophet ML 30-Day Demand Forecast**: Time-series predictive line model complete with upper and lower statistical confidence bounds.
* **Random Forest Delay Driver Importance**: Feature importance ranking isolating operational attributes impacting dispatch latency.
* **Stock Level vs. Reorder Thresholds**: Multi-series column chart comparing live `stock_on_hand` against `reorder_point` per product SKU.

---

## 🎥 Live Interactive Preview

![WarehouseIQ Interactive Dashboard Demo](assets/dashboard-demo.gif)

---

## 🤖 Machine Learning & Predictive Analytics

WarehouseIQ pairs the Power BI reporting layer with two purpose-built Python models. Both models are trained on the historical `orders` and `inventory` tables in `database/warehouseiq.db`, and their outputs are written back into the database as first-class tables (`demand_forecast_30days`, `delay_feature_importance`) so Power BI can visualize them without any live Python dependency at report-open time.

### 1. Meta Prophet — 30-Day Demand Forecasting

A time-series forecasting model built on Meta's open-source **Prophet** library, used to project daily order demand 30 days into the future.

* **Model form**: Prophet decomposes the series additively:

  `y(t) = g(t) + s(t) + h(t) + ε_t`

  where `g(t)` is the piecewise-linear (or logistic) trend, `s(t)` captures weekly and yearly seasonality via Fourier terms, `h(t)` accounts for holiday/event effects, and `ε_t` is the irreducible error term.
* **Forecast horizon**: 30 days ahead of the latest date in the `orders` table.
* **Uncertainty intervals**: 95% confidence bounds (`yhat_lower`, `yhat_upper`) are generated from Prophet's Monte Carlo simulation of trend and seasonality uncertainty, and plotted alongside the point forecast (`yhat`) on Page 2.
* **Output**: results are persisted to the `demand_forecast_30days` table (`ds`, `yhat`, `yhat_lower`, `yhat_upper`) for direct consumption by Power BI.

### 2. Random Forest — Delay Driver Classification

A **Random Forest classifier** trained to predict whether an order will be `On-Time` or `Delayed`, and — more importantly for operations — to rank *why* delays happen.

* **Features**: `picking_time_minutes`, `packing_time_minutes`, `distance_to_customer_km`, `warehouse_id`, `order_volume`, `staffing_level`, and `carrier_id`.
* **Feature importance methodology**: importance is computed from the mean decrease in **Gini impurity** each feature contributes across all trees in the forest — i.e., how much each feature improves node purity when used as a split point, averaged and normalized across the ensemble.
* **Key finding**: `picking_time_minutes` alone accounts for **over 60% of total feature importance**, confirming it as the dominant, structural bottleneck in dispatch delays — far ahead of secondary factors like carrier or distance.
* **Output**: ranked importances are persisted to the `delay_feature_importance` table (`feature_name`, `importance_score`) and rendered as a horizontal bar chart on Page 2.

Both models live in `scripts/` and are designed to be re-run on a schedule (or on demand) to refresh predictions as new order data lands in the database.

---

## 🛠️ Data Model & Relational Architecture

The underlying dataset consists of **10 relational tables** arranged in an optimized **Star Schema**, combining transactional order facts, dimensional metadata, and ML model outputs in a single SQLite database (`database/warehouseiq.db`).

```
                                   +---------------+       +---------------+
                                   |   customers   |       |   suppliers   |
                                   +-------+-------+       +-------+-------+
                                           | (1:N)                  | (1:N)
                                           v                        v
                    +---------------+  (1:N) +-------+ (N:1) +---------------+     +---------------+
                    |   products    +--------> orders <-------+   employees   |     |   warehouses  |
                    +-------+-------+        +---+---+       +---------------+     +-------+-------+
                            |                     |                                         |
                      (1:N) |               (1:1) |                              (1:N)       |
                            v                     v                                          v
                    +-------+-------+        +----+-----+                          (linked via orders /
                    |   inventory   |        | shipments |                           inventory FKs)
                    +---------------+        +-----------+

        +----------------------------+          +-------------------------------+
        |  demand_forecast_30days    |          |  delay_feature_importance      |
        |  (Prophet ML output)       |          |  (Random Forest ML output)      |
        +----------------------------+          +-------------------------------+
```

### Table Reference

| Table | Role | Description |
|---|---|---|
| `customers` | Dimension | Customer identity, region, and segment attributes. |
| `products` | Dimension | Product catalog, category, and unit pricing. |
| `warehouses` | Dimension | The four distribution hubs (Central Hub, East Coast Depot, West Fulfillment, South Gateway). |
| `employees` | Dimension | Staff records linked to orders (pickers/packers) and warehouses. |
| `suppliers` | Dimension | Upstream supplier metadata feeding the `inventory` table. |
| `orders` | Fact | Core transactional table — order status, timestamps, revenue, processing time. |
| `inventory` | Fact | Live stock levels, safety stock, and reorder points per SKU. |
| `shipments` | Fact | Dispatch/carrier detail, 1:1 with `orders`. |
| `demand_forecast_30days` | ML Output | Prophet forecast: date, point forecast, and 95% confidence bounds. |
| `delay_feature_importance` | ML Output | Random Forest Gini-based feature importance rankings. |

### Core DAX Measures Included
* **Total Orders**: `Total Orders = COUNT(orders[order_id])`
* **Completed Orders**: `Completed Orders = CALCULATE([Total Orders], orders[order_status] = "Completed")`
* **On-Time Dispatch Rate**: `On-Time Dispatch Rate = DIVIDE([Completed Orders], [Total Orders], 0)`
* **Total Revenue**: `Total Revenue = SUM(orders[total_amount])`
* **Avg Order Processing Time**: `Avg Order Processing Time = AVERAGE(orders[processing_time_minutes])`
* **Stockout Alert Count**: `Stockout Alert Count = CALCULATE(COUNTROWS(inventory), inventory[stock_on_hand] < inventory[reorder_point])`

---

## 🚀 Reproduction Guide: Running WarehouseIQ End-to-End

### 1. Clone the repository
```bash
git clone https://github.com/Nukebyt/WarehouseIQ.git
cd WarehouseIQ
```

### 2. Set up the Python environment
```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Generate/refresh the database
`database/schema.sql` defines the full star schema. If `database/warehouseiq.db` isn't present or needs to be rebuilt from scratch:
```bash
sqlite3 database/warehouseiq.db < database/schema.sql
```

### 4. Run the ML pipeline
From the `scripts/` directory, run the forecasting and classification jobs. These read from `database/warehouseiq.db` and write their outputs back into it:
```bash
python scripts/prophet_forecast.py      # populates demand_forecast_30days
python scripts/delay_classifier.py      # populates delay_feature_importance
```

### 5. Open the Power BI report
Open `pbix/WarehouseIQ.pbix` in **Power BI Desktop**, point the data source connections at your local `database/warehouseiq.db`, and click **Refresh**.

### 6. Reference documentation
See `docs/` for supplementary documentation (data dictionary, DAX measure notes, and model methodology write-ups).

---

## 📁 Repository Structure

```text
WarehouseIQ/
├── assets/                     # Static media (dashboard-demo.gif, screenshots)
├── database/
│   ├── schema.sql              # Full star-schema DDL (10 tables)
│   └── warehouseiq.db          # SQLite database (facts, dimensions, ML outputs)
├── docs/                       # Supplementary documentation & methodology notes
├── pbix/
│   └── WarehouseIQ.pbix        # Power BI Desktop report file
├── scripts/                    # Python scripts (Prophet forecasting & Random Forest delay classifier)
├── .gitignore
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation
```

---
*Created as part of the WarehouseIQ Operations & Predictive Analytics Suite.*
