# ============================================================
#   Smart Logistics Platform
#   File: queries.py
# ============================================================


from utils.db_helper import run_query


# ============================================================
# SECTION 1 — KPI FUNCTIONS
# ============================================================

def get_total_shipments():
    df = run_query("SELECT COUNT(*) AS total FROM shipments")
    return int(df["total"][0])


def get_delivered_count():
    df = run_query("SELECT COUNT(*) AS total FROM shipments WHERE status = 'Delivered'")
    return int(df["total"][0])


def get_cancelled_count():
    df = run_query("SELECT COUNT(*) AS total FROM shipments WHERE status = 'Cancelled'")
    return int(df["total"][0])


def get_in_transit_count():
    df = run_query("SELECT COUNT(*) AS total FROM shipments WHERE status = 'In Transit'")
    return int(df["total"][0])


def get_avg_delivery_days():
    df = run_query("""
        SELECT ROUND(AVG(DATEDIFF(delivery_date, order_date)), 1) AS avg_days
        FROM shipments
        WHERE delivery_date IS NOT NULL
    """)
    return float(df["avg_days"][0])


def get_total_cost():
    df = run_query("""
        SELECT ROUND(SUM(fuel_cost + labor_cost + misc_cost), 2) AS total
        FROM costs
    """)
    return float(df["total"][0])


# ============================================================
# SECTION 2 — DELIVERY PERFORMANCE
# ============================================================

def get_shipments_by_status():
    df = run_query("""
        SELECT status, COUNT(*) AS total
        FROM shipments
        GROUP BY status
        ORDER BY total DESC
    """)
    return df


def get_top_delayed_routes():
    df = run_query("""
        SELECT
            CONCAT(origin, ' to ', destination) AS route,
            ROUND(AVG(DATEDIFF(delivery_date, order_date)), 1) AS avg_days
        FROM shipments
        WHERE delivery_date IS NOT NULL
        GROUP BY origin, destination
        ORDER BY avg_days DESC
        LIMIT 10
    """)
    return df


def get_monthly_shipments():
    df = run_query("""
        SELECT
            DATE_FORMAT(order_date, '%Y-%m') AS month,
            COUNT(*) AS total_shipments
        FROM shipments
        GROUP BY month
        ORDER BY month ASC
    """)
    return df


def get_delivery_vs_distance():
    df = run_query("""
        SELECT
            r.origin,
            r.destination,
            r.distance_km,
            ROUND(AVG(DATEDIFF(s.delivery_date, s.order_date)), 1) AS avg_days
        FROM routes r
        JOIN shipments s
            ON r.origin = s.origin AND r.destination = s.destination
        WHERE s.delivery_date IS NOT NULL
        GROUP BY r.origin, r.destination, r.distance_km
        ORDER BY r.distance_km DESC
        LIMIT 15
    """)
    return df


# ============================================================
# SECTION 3 — COURIER PERFORMANCE
# ============================================================

def get_courier_performance():
    df = run_query("""
        SELECT
            c.name           AS courier_name,
            c.vehicle_type,
            c.rating,
            COUNT(s.shipment_id) AS total_shipments,
            SUM(CASE WHEN s.status = 'Delivered' THEN 1 ELSE 0 END) AS delivered,
            ROUND(
                SUM(CASE WHEN s.status = 'Delivered' THEN 1 ELSE 0 END)
                * 100.0 / COUNT(s.shipment_id), 1
            ) AS ontime_pct
        FROM courier_staff c
        LEFT JOIN shipments s ON c.courier_id = s.courier_id
        GROUP BY c.courier_id, c.name, c.vehicle_type, c.rating
        ORDER BY total_shipments DESC
        LIMIT 15
    """)
    return df


def get_ontime_delivery_pct():
    df = run_query("""
        SELECT
            c.name AS courier_name,
            ROUND(
                SUM(CASE WHEN s.status = 'Delivered' THEN 1 ELSE 0 END)
                * 100.0 / COUNT(s.shipment_id), 1
            ) AS ontime_pct
        FROM courier_staff c
        LEFT JOIN shipments s ON c.courier_id = s.courier_id
        GROUP BY c.courier_id, c.name
        ORDER BY ontime_pct DESC
        LIMIT 10
    """)
    return df


def get_avg_rating_by_vehicle():
    df = run_query("""
        SELECT
            vehicle_type,
            ROUND(AVG(rating), 2) AS avg_rating,
            COUNT(*) AS total_couriers
        FROM courier_staff
        GROUP BY vehicle_type
        ORDER BY avg_rating DESC
    """)
    return df


# ============================================================
# SECTION 4 — COST ANALYTICS
# ============================================================

def get_cost_breakdown():
    df = run_query("""
        SELECT
            ROUND(SUM(fuel_cost), 2)  AS fuel_cost,
            ROUND(SUM(labor_cost), 2) AS labor_cost,
            ROUND(SUM(misc_cost), 2)  AS misc_cost
        FROM costs
    """)
    return df


def get_top_expensive_shipments():
    df = run_query("""
        SELECT
            shipment_id,
            ROUND(fuel_cost + labor_cost + misc_cost, 2) AS total_cost,
            fuel_cost,
            labor_cost,
            misc_cost
        FROM costs
        ORDER BY total_cost DESC
        LIMIT 10
    """)
    return df


def get_avg_cost_per_route():
    df = run_query("""
        SELECT
            CONCAT(s.origin, ' to ', s.destination) AS route,
            ROUND(AVG(c.fuel_cost + c.labor_cost + c.misc_cost), 2) AS avg_cost
        FROM shipments s
        JOIN costs c ON s.shipment_id = c.shipment_id
        GROUP BY s.origin, s.destination
        ORDER BY avg_cost DESC
        LIMIT 10
    """)
    return df


def get_cost_vs_weight():
    df = run_query("""
        SELECT
            s.weight,
            ROUND(c.fuel_cost + c.labor_cost + c.misc_cost, 2) AS total_cost
        FROM shipments s
        JOIN costs c ON s.shipment_id = c.shipment_id
        ORDER BY s.weight DESC
        LIMIT 100
    """)
    return df


# ============================================================
# SECTION 5 — CANCELLATION ANALYSIS
# ============================================================

def get_cancellations_by_city():
    df = run_query("""
        SELECT
            origin,
            COUNT(*) AS cancellations
        FROM shipments
        WHERE status = 'Cancelled'
        GROUP BY origin
        ORDER BY cancellations DESC
        LIMIT 10
    """)
    return df


def get_cancellation_rate_by_courier():
    df = run_query("""
        SELECT
            c.name AS courier_name,
            COUNT(s.shipment_id) AS total_shipments,
            SUM(CASE WHEN s.status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled,
            ROUND(
                SUM(CASE WHEN s.status = 'Cancelled' THEN 1 ELSE 0 END)
                * 100.0 / COUNT(s.shipment_id), 1
            ) AS cancel_pct
        FROM courier_staff c
        LEFT JOIN shipments s ON c.courier_id = s.courier_id
        GROUP BY c.courier_id, c.name
        ORDER BY cancel_pct DESC
        LIMIT 10
    """)
    return df


def get_monthly_cancellations():
    df = run_query("""
        SELECT
            DATE_FORMAT(order_date, '%Y-%m') AS month,
            COUNT(*) AS cancellations
        FROM shipments
        WHERE status = 'Cancelled'
        GROUP BY month
        ORDER BY month ASC
    """)
    return df


# ============================================================
# SECTION 6 — WAREHOUSE INSIGHTS
# ============================================================

def get_warehouse_capacity():
    df = run_query("""
        SELECT city, state, capacity
        FROM warehouses
        ORDER BY capacity DESC
    """)
    return df


def get_high_traffic_warehouses():
    df = run_query("""
        SELECT
            w.city,
            w.capacity,
            COUNT(s.shipment_id) AS total_shipments
        FROM warehouses w
        LEFT JOIN shipments s
            ON w.city = s.origin OR w.city = s.destination
        GROUP BY w.city, w.capacity
        ORDER BY total_shipments DESC
        LIMIT 10
    """)
    return df


# ============================================================
# SECTION 7 — SHIPMENT SEARCH
# ============================================================

def search_shipment(shipment_id):
    # Uses parameterised query — safe against SQL injection
    return run_query("""
        SELECT
            s.shipment_id,
            s.order_date,
            s.origin,
            s.destination,
            s.weight,
            s.status,
            s.delivery_date,
            c.name         AS courier_name,
            c.vehicle_type,
            c.rating
        FROM shipments s
        LEFT JOIN courier_staff c ON s.courier_id = c.courier_id
        WHERE s.shipment_id = %s
    """, params=(shipment_id,))


def get_tracking_history(shipment_id):
    # Uses parameterised query — safe against SQL injection
    return run_query("""
        SELECT status, timestamp
        FROM shipment_tracking
        WHERE shipment_id = %s
        ORDER BY timestamp ASC
    """, params=(shipment_id,))