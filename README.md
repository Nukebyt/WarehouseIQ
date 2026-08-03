# WarehouseIQ: End-to-End Supply Chain Operations & Predictive Analytics Dashboard

![Power BI](https://img.shields.io/badge/Power_BI-Desktop-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Machine Learning](https://img.shields.io/badge/Machine_Learning-Prophet_%26_Random_Forest-FF6F61?style=for-the-badge)
![Data Model](https://img.shields.io/badge/Data_Model-Star_Schema-008080?style=for-the-badge)

WarehouseIQ is an enterprise-grade analytics solution designed to optimize warehouse fulfillment operations, monitor order status trends, manage inventory thresholds, and leverage machine learning for predictive order demand and delay driver analysis.

---

## 📌 Executive Summary & Key Strategic Insights

1. **Fulfillment Bottleneck & Delay Drivers**: While the overall **On-Time Dispatch Rate stands at 81.92%** across **126K total orders** generating **$185.62M in revenue**, Random Forest feature importance analysis reveals that `picking_time_minutes` is the single primary driver (over 60% importance) of fulfillment delays.
2. **Inventory Stockout Exposure**: Automated DAX triggers identified **157 critical SKUs** that have breached safety stock limits and reorder points out of 505K units on hand.
3. **Balanced Regional Load**: Fulfillment load is evenly distributed across *Central Hub, East Coast Depot, West Fulfillment,* and *South Gateway* (~31K orders each), indicating balanced regional demand but structural operational bottlenecks in item picking efficiency.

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

## 🛠️ Data Model & Relational Architecture

The underlying dataset consists of 10 relational tables arranged in an optimized **Star Schema**:

```
                  +---------------+
                  |   customers   |
                  +-------+-------+
                          | (1:N)
                          v
+---------------+  (1:N) +-------+ (N:1) +---------------+
|   products    +--------> orders <-------+   employees   |
+-------+-------+        +---+---+       +---------------+
        |                    |
  (1:N) |              (1:1) |
        v                    v
+-------+-------+        +---+---+
|   inventory   |        |shipments|
+---------------+        +-------+
```

### Core DAX Measures Included:
* **Total Orders**: `Total Orders = COUNT(orders[order_id])`
* **Completed Orders**: `Completed Orders = CALCULATE([Total Orders], orders[order_status] = "Completed")`
* **On-Time Dispatch Rate**: `On-Time Dispatch Rate = DIVIDE([Completed Orders], [Total Orders], 0)`
* **Total Revenue**: `Total Revenue = SUM(orders[total_amount])`
* **Stockout Alert Count**: `Stockout Alert Count = CALCULATE(COUNTROWS(inventory), inventory[stock_on_hand] < inventory[reorder_point])`

---

## 📁 Repository Structure

```text
WarehouseIQ/
├── data/                       # CSV datasets (orders, inventory, products, etc.)
├── ml_models/                  # Python scripts (Prophet forecasting & Random Forest delay classifier)
├── pbix/                       # Power BI Desktop report files
│   └── WarehouseIQ.pbix
├── web_demo/                   # Standalone Web Interactive Demo (HTML/CSS/JS)
│   ├── index.html
│   ├── styles.css
│   └── app.js
└── README.md                   # Project documentation
```

---

## 🌐 Live Web Demo (No Power BI Required)

To demonstrate this project on web browsers or devices without Power BI Desktop installed, an interactive lightweight web app replica is included in the `web_demo/` directory.

### Quick Start:
1. Navigate to the `web_demo/` folder.
2. Open `index.html` in any web browser (Chrome, Edge, Firefox, Safari).
3. Experience dynamic KPI updates, chart interactivity, and filter toggles built with **Chart.js** and clean CSS grid design.

---
*Created as part of the WarehouseIQ Operations & Predictive Analytics Suite.*
