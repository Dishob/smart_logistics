import mysql.connector
from dotenv import load_dotenv
import pandas as pd
import os

# ============================================================
# LOAD CREDENTIALS FROM .env FILE
# ============================================================
load_dotenv()   # ← reads .env file automatically

HOST     = os.getenv("DB_HOST")
PORT     = int(os.getenv("DB_PORT"))
USER     = os.getenv("DB_USER")
PASSWORD = os.getenv("DB_PASSWORD")
DATABASE = os.getenv("DB_NAME")

# Global connection and cursor
connection = None
cursor     = None


# ============================================================
# FUNCTION — get_connection()
# Returns connection WITH database
# Used by queries.py and app.py
# ============================================================
def get_connection():
    conn = mysql.connector.connect(
        host     = HOST,
        port     = PORT,
        user     = USER,
        password = PASSWORD,
        database = DATABASE
    )
    return conn


# ============================================================
# FUNCTION — connect_to_mysql()
# Connects WITHOUT database
# Used by load_data.py before database exists
# ============================================================
def connect_to_mysql():
    global connection, cursor

    connection = mysql.connector.connect(
        host     = HOST,
        port     = PORT,
        user     = USER,
        password = PASSWORD
    )
    cursor = connection.cursor()
    print("Connected to MySQL successfully!\n")


# ============================================================
# FUNCTION  — create_database()
# Creates smart_logistics database
# Reconnects WITH database after creating
# ============================================================
def create_database():
    global connection, cursor

    cursor.execute("CREATE DATABASE IF NOT EXISTS " + DATABASE)
    print("Database '" + DATABASE + "' created!\n")

    connection.close()
    connection = mysql.connector.connect(
        host     = HOST,
        port     = PORT,
        user     = USER,
        password = PASSWORD,
        database = DATABASE
    )
    cursor = connection.cursor()
    print("Switched into '" + DATABASE + "' database!\n")

# ============================================================
# FUNCTION — create_table()  ← GENERIC FUNCTION
# Pass table name + column definitions
# ============================================================
def create_table(table_name, columns):
    columns_sql = ",\n        ".join(columns)
    sql = """
        CREATE TABLE IF NOT EXISTS {table} (
            {columns}
        )
    """.format(table=table_name, columns=columns_sql)

    cursor.execute(sql)
    connection.commit()
    print("Table created:", table_name)

# ============================================================
# FUNCTION — insert_data()   ← GENERIC FUNCTION
# Pass table name + column names + values
# ============================================================
def insert_data(table_name, columns, values):
    cols_str     = ", ".join(columns)
    placeholders = ", ".join(["%s"] * len(columns))

    sql = "INSERT IGNORE INTO {table} ({cols}) VALUES ({vals})".format(
        table = table_name,
        cols  = cols_str,
        vals  = placeholders
    )
    cursor.execute(sql, values)

# ============================================================
# FUNCTION — commit()
# Saves all inserts to database
# ============================================================
def commit():
    connection.commit()

# ============================================================
# FUNCTION — verify_row_counts()
# Checks row count in all 6 tables
# ============================================================
def verify_row_counts():
    print("\nVerifying row count")

    all_tables = [
        "courier_staff",
        "warehouses",
        "routes",
        "shipments",
        "shipment_tracking",
        "costs"
    ]

    print("Table Name                Rows")
    print("──────────────────────────────────")
    for table in all_tables:
        cursor.execute("SELECT COUNT(*) FROM " + table)
        count = cursor.fetchone()[0]
        print(table.ljust(25), count)
    print("──────────────────────────────────")


# ============================================================
# FUNCTION — close_connection()
# Always close at the very end
# ============================================================
def close_connection():
    cursor.close()
    connection.close()
    print("\nConnection closed!")


# ============================================================
# FUNCTION — run_query()   ← GENERIC FUNCTION
# Accepts any SQL string, returns a pandas DataFrame
# Optionally accepts params tuple for parameterised queries
# Used by queries.py for all SELECT operations
# ============================================================
def run_query(sql, params=None):
    conn = get_connection()
    df   = pd.read_sql(sql, conn, params=params)
    conn.close()
    return df


# ============================================================
# FUNCTION — test_connection()
# ============================================================
def test_connection():
    try:
        conn = get_connection()
        if conn.is_connected():
            print("Connected successfully!")
            print("MySQL version:", conn.server_info)
            print("Host         :", HOST)
            print("Database     :", DATABASE)
        conn.close()
    except Exception as e:
        print("Connection failed! Error:", e)

if __name__ == "__main__":
    test_connection()