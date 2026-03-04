# 🚚 Smart Logistics Management & Analytics Platform

A end-to-end logistics analytics platform built with **Python**, **MySQL**, and **Streamlit**.  
It loads shipment, courier, route, warehouse and cost data into a MySQL database and presents an interactive dashboard with live filters, KPI cards, and charts.

---

## 📁 Project Structure

```
smart_logistics/
├── main.py                     ← Single entry point — run this
├── requirements.txt            ← Python dependencies
├── .env                        ← DB credentials (never commit this)
├── .env_sample                 ← Template with placeholder values (safe to commit)
├── .gitignore
│
├── data/                       ← Raw data files (replace files here if data changes)                      
│   ├── courier_staff.csv
│   ├── warehouses.json
│   ├── routes.csv
│   ├── shipments.json
│   ├── shipment_tracking.csv
│   └── costs.csv
│
├── utils/                      ← Application modules
│   ├── __init__.py
│   ├── db_helper.py            ← DB connection, run_query, table ops
│   ├── load_data.py            ← Creates tables and loads data
│   ├── queries.py              ← All SQL query functions
│   └── streamlit_app.py        ← Streamlit dashboard UI
│

```

---

## ⚙️ Prerequisites

- Python 3.9 or higher
- MySQL 8.0 or higher (running locally or remotely)
- pip

---

## 🚀 Setup & Installation

### 1. Clone 

```bash
git clone https://github.com/your-username/smart_logistics.git
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure your database credentials

A sample file `.env_sample` is included in the project root. Copy it and rename it to `.env`, then fill in your MySQL credentials:

```bash
# Windows
copy .env_sample .env

# macOS / Linux
cp .env_sample .env
```

Then open `.env` and update the values:

```env

| Variable | Description | Default |
|----------|-------------|---------|
| `DB_HOST` | MySQL server host | `localhost` |
| `DB_PORT` | MySQL server port | `3306` |
| `DB_USER` | MySQL username | `root` |
| `DB_PASSWORD` | MySQL password | *(your password)* |
| `DB_NAME` | Database name to create/use | `smart_logistics` |

> The `.env` file is listed in `.gitignore` and will never be committed to Git. Only `.env_sample` (which contains no real credentials) should be committed.

### 5. Run the project

```bash
python main.py
```

This will automatically:

| Step | Action |
|------|--------|
| Step 1 | Test the MySQL connection |
| Step 2 | Create the database + tables and load all data *(skipped if data already exists)* |
| Step 3 | Launch the Streamlit dashboard at `http://localhost:8501` |

---

## Database Schema

The platform uses 6 tables inside the `smart_logistics` MySQL database:

| Table | Primary Key | Description |
|-------|-------------|-------------|
| `courier_staff` | `courier_id` | Courier name, vehicle type, rating |
| `warehouses` | `warehouse_id` | City, state, storage capacity |
| `routes` | `route_id` | Origin, destination, distance, avg time |
| `shipments` | `shipment_id` | Order date, weight, status, delivery date |
| `shipment_tracking` | `tracking_id` | Per-shipment status history with timestamps |
| `costs` | `shipment_id` | Fuel, labour and misc costs per shipment |

---

## Dashboard Features

### Sidebar — Search & Filters
- **Search by Shipment ID** — look up any individual shipment and its tracking history
- **Status** filter — Delivered / In Transit / Cancelled
- **Origin City** filter
- **Destination** filter
- **Courier** filter
- **Date Range** picker (From / To)
- **Reset Filters** button — clears all filters back to default in one click

All filters update KPI cards, charts and tables instantly across every tab.

### Tab 1 — Delivery Performance
- Shipments by status (bar chart)
- Top 10 most delayed routes
- Monthly shipment trend (line chart)
- Delivery time vs distance comparison table

### Tab 2 — Courier Performance
- Shipments handled per courier
- On-time delivery % per courier (bar chart)
- Average rating by vehicle type

### Tab 3 — Cost Analytics
- Fuel vs Labour vs Misc cost breakdown
- Top 10 highest-cost shipments
- Average cost per route (bar chart)
- Cost vs weight analysis

### Tab 4 — Cancellation Analysis
- Cancellations by origin city (bar chart)
- Cancellation rate by courier
- Monthly cancellation trend (line chart)

### Tab 5 — Warehouse Insights
- Warehouse capacity comparison
- High-traffic warehouse cities

---

## File Responsibilities

| File | Responsibility |
|------|---------------|
| `main.py` | Entry point — orchestrates all 3 steps |
| `db_helper.py` | MySQL connection, generic `run_query()`, table create/insert helpers |
| `load_data.py` | Reads CSV/JSON files and loads them into MySQL |
| `queries.py` | All named SQL query functions — imports `run_query` from `db_helper` |
| `streamlit_app.py` | Full dashboard UI — filters, KPIs, charts, search |

---
