-- Drop tables if they exist (Order matters due to Foreign Keys)
DROP TABLE IF EXISTS shipments;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS inventory;
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS suppliers;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS warehouses;

-- 1. Warehouses Table
CREATE TABLE warehouses (
    warehouse_id VARCHAR(10) PRIMARY KEY,
    warehouse_name VARCHAR(100) NOT NULL,
    location VARCHAR(100) NOT NULL,
    capacity_sqft INT NOT NULL
);

-- 2. Suppliers Table
CREATE TABLE suppliers (
    supplier_id VARCHAR(10) PRIMARY KEY,
    supplier_name VARCHAR(100) NOT NULL,
    contact_person VARCHAR(100),
    lead_time_days INT,
    reliability_rating NUMERIC(3, 2)
);

-- 3. Products Table
CREATE TABLE products (
    product_id VARCHAR(10) PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    unit_cost NUMERIC(10, 2) NOT NULL,
    unit_price NUMERIC(10, 2) NOT NULL,
    supplier_id VARCHAR(10) REFERENCES suppliers(supplier_id),
    weight_kg NUMERIC(6, 2)
);

-- 4. Customers Table
CREATE TABLE customers (
    customer_id VARCHAR(10) PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    city VARCHAR(50),
    state VARCHAR(10),
    customer_segment VARCHAR(30)
);

-- 5. Employees Table
CREATE TABLE employees (
    employee_id VARCHAR(10) PRIMARY KEY,
    employee_name VARCHAR(100) NOT NULL,
    warehouse_id VARCHAR(10) REFERENCES warehouses(warehouse_id),
    role VARCHAR(50) NOT NULL,
    shift VARCHAR(20) NOT NULL,
    hourly_rate NUMERIC(6, 2)
);

-- 6. Inventory Table
CREATE TABLE inventory (
    warehouse_id VARCHAR(10) REFERENCES warehouses(warehouse_id),
    product_id VARCHAR(10) REFERENCES products(product_id),
    stock_on_hand INT NOT NULL,
    reorder_point INT NOT NULL,
    safety_stock INT NOT NULL,
    last_restock_date DATE,
    PRIMARY KEY (warehouse_id, product_id)
);

-- 7. Orders Table
CREATE TABLE orders (
    order_id VARCHAR(20) PRIMARY KEY,
    customer_id VARCHAR(10) REFERENCES customers(customer_id),
    warehouse_id VARCHAR(10) REFERENCES warehouses(warehouse_id),
    product_id VARCHAR(10) REFERENCES products(product_id),
    employee_id VARCHAR(10) REFERENCES employees(employee_id),
    order_datetime TIMESTAMP NOT NULL,
    quantity INT NOT NULL,
    unit_price NUMERIC(10, 2) NOT NULL,
    total_amount NUMERIC(12, 2) NOT NULL,
    picking_time_minutes NUMERIC(5, 2),
    order_status VARCHAR(20) NOT NULL
);

-- 8. Shipments Table
CREATE TABLE shipments (
    shipment_id VARCHAR(20) PRIMARY KEY,
    order_id VARCHAR(20) REFERENCES orders(order_id),
    carrier VARCHAR(50) NOT NULL,
    dispatch_datetime TIMESTAMP NOT NULL,
    delivery_status VARCHAR(30) NOT NULL,
    shipping_cost NUMERIC(8, 2) NOT NULL
);