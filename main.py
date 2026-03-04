# ============================================================
#   Smart Logistics Platform
#   File: main.py  ← SINGLE ENTRY POINT
#
#   Project Structure:
#   ├── main.py                   ← run this!
#   ├── .env                      ← credentials
#   ├── .gitignore
#   ├── data/                     ← CSV and JSON files
#   └── utils/                    ← all sub files here
#       ├── __init__.py
#       ├── db_helper.py          ← DB connection + run_query + operations
#       ├── load_data.py          ← create tables + load data
#       ├── queries.py            ← all SQL query functions
#       └── streamlit_app.py      ← Streamlit dashboard
#
#   Runs in this order:
#   STEP 1 → utils/db_helper.py      (test connection)
#   STEP 2 → utils/load_data.py      (create tables + load data, skipped if data exists)
#   STEP 3 → utils/streamlit_app.py  (open dashboard)
#
#   Run with: python main.py
# ============================================================

import sys
import subprocess

from utils import db_helper    # DB connection + operations
from utils import load_data    # create tables + load data


# ============================================================
# STEP 1 — Test Connection
# ============================================================
def test_db():
    print("   Testing MySQL Connection...")
    print("============================================")

    try:
        conn = db_helper.get_connection()
        if conn.is_connected():
            print("Connected successfully!")
            print("   Host    :", db_helper.HOST)
            print("   Database:", db_helper.DATABASE)
            conn.close()
    except Exception as e:
        print("Connection FAILED! Error:", e)
        print("   Fix: Check credentials in .env file")
        sys.exit(1)


# ============================================================
# STEP 2 — Check if data already exists, load only if needed
#
# Uses run_query() from db_helper to count rows in shipments.
# If rows already exist → skip loading (avoids duplicates).
# If table is empty or missing → run full load.
# ============================================================
def import_data():
    print("   Checking if data already exists...")
    print("============================================")

    try:
        # Check row count in the largest table (shipments)
        df = db_helper.run_query("SELECT COUNT(*) AS total FROM shipments")
        existing_rows = int(df["total"][0])

        if existing_rows > 0:
            print(f"   Data already loaded — {existing_rows} shipments found.")
            print("   Skipping data load to avoid duplicates.\n")
            return

    except Exception:
        # Table likely doesn't exist yet — proceed with full load
        print("   No existing data found. Proceeding with full load...")

    print("   Creating Tables + Loading Data...")
    try:
        load_data.main()
        print("")
        print("Data loaded successfully!")
    except Exception as e:
        print("Data loading FAILED! Error:", e)
        sys.exit(1)


# ============================================================
# STEP 3 — Launch Streamlit Dashboard
# ============================================================
def launch_dashboard():
    print("   Launching Streamlit Dashboard...")
    print("============================================")
    print("")
    print("   Opening → http://localhost:8501")
    print("   Press CTRL+C to stop")
    print("")

    subprocess.run([
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "utils/streamlit_app.py"
    ])


# ============================================================
# MAIN — Runs all 3 steps automatically
# ============================================================
if __name__ == "__main__":
    print("")
    print("============================================")
    print("   Smart Logistics Management Platform")
    print("============================================")
    test_db()           # STEP 1 — test connection
    import_data()       # STEP 2 — load data only if not already loaded
    launch_dashboard()  # STEP 3 — streamlit dashboard
