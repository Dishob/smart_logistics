# ============================================================
#   File: utils/load_data.py
#   
#   Two clean functions mirror each other:
#   create_all_tables() → creates all 6 tables
#   load_all_tables()   → loads all 6 tables
#
#   main() just calls both in order!
# ============================================================

import pandas as pd
import os
from utils import db_helper as db

# ============================================================
# FIND data/ FOLDER AUTOMATICALLY
# ============================================================
BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FOLDER = os.path.join(BASE_DIR, "data") + "/"


# ============================================================
# HELPER — Read CSV or JSON file
# ============================================================
def read_file(filename):
    filepath = DATA_FOLDER + filename

    if filename.endswith(".json"):
        df = pd.read_json(filepath)
    else:
        df = pd.read_csv(filepath)

    df = df.where(pd.notnull(df), None)
    print(" Read", filename, ":", len(df), "rows")
    return df


# ============================================================
# GENERIC HELPER FUNCTION — load_table()
# Parameters:
#   filename   → file to read (CSV or JSON)
#   table_name → MySQL table to insert into
#   columns    → list of column names
# ============================================================
def load_table(filename, table_name, columns):
    print("Loading",filename, "→", table_name)

    df = read_file(filename)

    for index, row in df.iterrows():
        values = tuple(row[col] for col in columns)
        db.insert_data(table_name, columns, values)

    db.commit()
    print(" Loaded", table_name, ":", len(df), "rows")


# ============================================================
# FUNCTION to create_all_tables()
# Creates all 6 tables using db.create_table()
# ============================================================
def create_all_tables():
    print("Creating all 6 tables")

    db.create_table("courier_staff", [
        "courier_id   VARCHAR(50)  PRIMARY KEY",
        "name         VARCHAR(150)",
        "rating       DECIMAL(3,1)",
        "vehicle_type VARCHAR(50)"
    ])

    db.create_table("warehouses", [
        "warehouse_id VARCHAR(50)  PRIMARY KEY",
        "city         VARCHAR(100)",
        "state        VARCHAR(50)",
        "capacity     INT"
    ])

    db.create_table("routes", [
        "route_id       VARCHAR(50)  PRIMARY KEY",
        "origin         VARCHAR(100)",
        "destination    VARCHAR(100)",
        "distance_km    DECIMAL(10,2)",
        "avg_time_hours DECIMAL(5,2)"
    ])

    db.create_table("shipments", [
        "shipment_id   VARCHAR(50)  PRIMARY KEY",
        "order_date    DATE",
        "origin        VARCHAR(100)",
        "destination   VARCHAR(100)",
        "weight        DECIMAL(10,2)",
        "courier_id    VARCHAR(50)",
        "status        VARCHAR(50)",
        "delivery_date DATE"
    ])

    db.create_table("shipment_tracking", [
        "tracking_id INT AUTO_INCREMENT PRIMARY KEY",
        "shipment_id VARCHAR(50)",
        "status      VARCHAR(50)",
        "timestamp   DATETIME"
    ])

    db.create_table("costs", [
        "shipment_id VARCHAR(50)  PRIMARY KEY",
        "fuel_cost   DECIMAL(15,2)",
        "labor_cost  DECIMAL(15,2)",
        "misc_cost   DECIMAL(15,2)"
    ])

    print("All 6 tables created!\n")

# ============================================================
# FUNCTION to Loads all 6 tables using load_table()
# ============================================================
def load_all_tables():
    print("Start loading all 6 tables")

    # All table configs in one list
    # [ filename, table_name, [columns] ]
    tables = [

        # ── Parent tables first (no dependencies) ──
        [
            "courier_staff.csv",
            "courier_staff",
            ["courier_id", "name", "rating", "vehicle_type"]
        ],
        [
            "warehouses.json",
            "warehouses",
            ["warehouse_id", "city", "state", "capacity"]
        ],
        [
            "routes.csv",
            "routes",
            ["route_id", "origin", "destination",
             "distance_km", "avg_time_hours"]
        ],

        # ── Child tables after (depend on parent tables) ──
        [
            "shipments.json",
            "shipments",
            ["shipment_id", "order_date", "origin", "destination",
             "weight", "courier_id", "status", "delivery_date"]
        ],
        [
            "shipment_tracking.csv",
            "shipment_tracking",
            ["shipment_id", "status", "timestamp"]
        ],
        [
            "costs.csv",
            "costs",
            ["shipment_id", "fuel_cost", "labor_cost", "misc_cost"]
        ],
    ]

    # Loop through every table config and load it
    for table in tables:
        load_table(
            table[0],   # filename
            table[1],   # table_name
            table[2]    # columns
        )
    print("All 6 tables loaded!")


# ============================================================
# MAIN — Calls both functions in order
# ============================================================
def main():
    db.connect_to_mysql()    # connect
    db.create_database()     # create database

    # Create all tables
    create_all_tables()      

    # Load all tables
    load_all_tables()        

    # Verify and close
    db.verify_row_counts()   # check counts
    db.close_connection()    # close connection


    print("All done! Data loaded successfully")

if __name__ == "__main__":
    main()