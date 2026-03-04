# ============================================================
#   Smart Logistics Platform
#   File: streamlit_app.py
#   Run with: streamlit run utils/streamlit_app.py
# ============================================================

import streamlit as st
import pandas as pd
import altair as alt
import datetime

from utils.db_helper import run_query

from utils.queries import (
    get_total_shipments, get_delivered_count, get_cancelled_count,
    get_in_transit_count, get_avg_delivery_days, get_total_cost,
    get_shipments_by_status, get_top_delayed_routes, get_monthly_shipments,
    get_delivery_vs_distance, get_courier_performance, get_ontime_delivery_pct,
    get_avg_rating_by_vehicle, get_cost_breakdown, get_top_expensive_shipments,
    get_avg_cost_per_route, get_cost_vs_weight, get_cancellations_by_city,
    get_cancellation_rate_by_courier, get_monthly_cancellations,
    get_warehouse_capacity, get_high_traffic_warehouses,
    search_shipment, get_tracking_history
)


# ============================================================
# PAGE SETTINGS
# ============================================================
st.set_page_config(
    page_title = "Smart Logistics Dashboard",
    page_icon  = "🚚",
    layout     = "wide"
)


# ============================================================
# BLACK BACKGROUND + STYLING
# ============================================================
st.markdown("""
    <style>
        /* ── Main app + header + sidebar ── */
        .stApp, section[data-testid="stSidebar"] {
            background-color: #000000 !important;
        }

        /* ── Top header toolbar (the white strip) ── */
        header[data-testid="stHeader"],
        header[data-testid="stHeader"] > div,
        .stAppHeader,
        .stAppToolbar,
        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        [data-testid="stStatusWidget"] {
            background-color: #000000 !important;
            background: #000000 !important;
            border-bottom: 1px solid #222222 !important;
        }

        /* ── Deployed app top decoration bar ── */
        #stDecoration {
            background-color: #000000 !important;
            background-image: none !important;
        }

        section[data-testid="stSidebar"] > div:first-child {
            background-color: #0d0d0d !important;
        }
        html, body, [class*="css"], .stMarkdown, .stText,
        label, .stSelectbox label, .stTextInput label,
        .stDateInput label, p, h1, h2, h3, h4, span {
            color: #ffffff !important;
        }
        [data-testid="metric-container"] {
            background-color: #1a1a1a;
            border: 1px solid #333333;
            border-radius: 8px;
            padding: 10px;
        }
        [data-testid="metric-container"] label,
        [data-testid="metric-container"] div { color: #ffffff !important; }
        .stTabs [data-baseweb="tab-list"]    { background-color: #111111; }
        .stTabs [data-baseweb="tab"]         { color: #aaaaaa !important; }
        .stTabs [aria-selected="true"]       { color: #ffffff !important; border-bottom: 2px solid #ffffff; }
        input, .stTextInput input, .stDateInput input {
            background-color: #1a1a1a !important;
            color: #ffffff !important;
            border: 1px solid #444 !important;
        }
        .stSelectbox div[data-baseweb="select"] > div {
            background-color: #1a1a1a !important;
            color: #ffffff !important;
            border: 1px solid #444 !important;
        }
        .stDataFrame, .dataframe, iframe { background-color: #111111 !important; }
        .stButton > button {
            background-color: #1a1a1a !important;
            color: #ffffff !important;
            border: 1px solid #555555 !important;
            border-radius: 6px !important;
            width: 100% !important;
        }
        .stButton > button:hover  { background-color: #2d2d2d !important; border-color: #888888 !important; }
        .stButton > button:active { background-color: #333333 !important; }
        .stButton > button p, .stButton > button span { color: #ffffff !important; }
        hr { border-color: #333333 !important; }
        ::-webkit-scrollbar       { width: 6px; }
        ::-webkit-scrollbar-track { background: #000000; }
        ::-webkit-scrollbar-thumb { background: #444444; border-radius: 3px; }
    </style>
""", unsafe_allow_html=True)


# ============================================================
# CHART HELPERS — Altair with pure black background
# Using Altair gives full control over inner plot area colour
# ============================================================
BG    = "#000000"   # chart background (outer)
FILL  = "#000000"   # inner plot area fill
GRID  = "#2a2a2a"   # gridline colour
LABEL = "#aaaaaa"   # axis label colour
BAR   = "#3b82f6"   # bar colour (blue)
LINE  = "#38bdf8"   # line colour (light blue)


def dark_bar(df, x_col, y_col, x_type="N", y_type="Q", height=300):
    """Render a dark-themed bar chart with data labels using Altair."""
    base = alt.Chart(df).encode(
        x=alt.X(f"{x_col}:{x_type}", sort="-y",
                axis=alt.Axis(labelColor=LABEL, titleColor=LABEL,
                              tickColor=GRID, domainColor=GRID,
                              labelAngle=-40, labelLimit=120)),
        y=alt.Y(f"{y_col}:{y_type}",
                axis=alt.Axis(labelColor=LABEL, titleColor=LABEL,
                              gridColor=GRID, tickColor=GRID, domainColor=GRID)),
        tooltip=[x_col, y_col]
    )

    bars = base.mark_bar(
        color=BAR, cornerRadiusTopLeft=3, cornerRadiusTopRight=3
    )

    # Data labels — shown just above each bar in white
    labels = base.mark_text(
        align="center",
        baseline="bottom",
        dy=-4,
        fontSize=11,
        fontWeight="bold",
        color="#ffffff"
    ).encode(
        text=alt.Text(f"{y_col}:{y_type}", format=".1f")
    )

    chart = (
        (bars + labels)
        .properties(background=BG, height=height,
                    padding={"left": 10, "right": 10, "top": 24, "bottom": 10})
        .configure_view(stroke="transparent", fill=FILL)
        .configure_axis(gridColor=GRID)
    )
    st.altair_chart(chart, use_container_width=True)


def dark_line(df, x_col, y_col, x_type="O", y_type="Q", height=300):
    """Render a dark-themed line chart with data labels using Altair."""
    base = alt.Chart(df).encode(
        x=alt.X(f"{x_col}:{x_type}",
                axis=alt.Axis(labelColor=LABEL, titleColor=LABEL,
                              tickColor=GRID, domainColor=GRID,
                              labelAngle=-40, labelLimit=120)),
        y=alt.Y(f"{y_col}:{y_type}",
                axis=alt.Axis(labelColor=LABEL, titleColor=LABEL,
                              gridColor=GRID, tickColor=GRID, domainColor=GRID)),
        tooltip=[x_col, y_col]
    )

    line = base.mark_line(color=LINE, strokeWidth=2)

    points = base.mark_point(color=LINE, size=50, filled=True)

    # Data labels — shown above each data point
    labels = base.mark_text(
        align="center",
        baseline="bottom",
        dy=-10,
        fontSize=11,
        fontWeight="bold",
        color="#ffffff"
    ).encode(
        text=alt.Text(f"{y_col}:{y_type}", format=".0f")
    )

    chart = (
        (line + points + labels)
        .properties(background=BG, height=height,
                    padding={"left": 10, "right": 10, "top": 24, "bottom": 10})
        .configure_view(stroke="transparent", fill=FILL)
        .configure_axis(gridColor=GRID)
    )
    st.altair_chart(chart, use_container_width=True)


# ============================================================
# TITLE
# ============================================================
st.title("🚚 Smart Logistics Management & Analytics Platform")
st.markdown("Real-time analytics for shipments, couriers, costs and warehouses.")
st.markdown("---")


# ============================================================
# SIDEBAR — FILTERS
# ============================================================
st.sidebar.title("🔎 Search & Filters")

st.sidebar.markdown("### 🔍 Search by Shipment ID")
shipment_search = st.sidebar.text_input("Enter Shipment ID")

st.sidebar.markdown("---")
st.sidebar.markdown("### 📋 Filter Data")

origin_df  = run_query("SELECT DISTINCT origin      FROM shipments     ORDER BY origin")
dest_df    = run_query("SELECT DISTINCT destination  FROM shipments     ORDER BY destination")
courier_df = run_query("SELECT DISTINCT name         FROM courier_staff ORDER BY name")

if "filter_status"  not in st.session_state: st.session_state["filter_status"]  = "All"
if "filter_origin"  not in st.session_state: st.session_state["filter_origin"]  = "All"
if "filter_dest"    not in st.session_state: st.session_state["filter_dest"]    = "All"
if "filter_courier" not in st.session_state: st.session_state["filter_courier"] = "All"
if "filter_start"   not in st.session_state: st.session_state["filter_start"]   = datetime.date.today().replace(month=1, day=1)
if "filter_end"     not in st.session_state: st.session_state["filter_end"]     = datetime.date.today()

def reset_filters():
    st.session_state["filter_status"]  = "All"
    st.session_state["filter_origin"]  = "All"
    st.session_state["filter_dest"]    = "All"
    st.session_state["filter_courier"] = "All"
    st.session_state["filter_start"]   = datetime.date.today().replace(month=1, day=1)
    st.session_state["filter_end"]     = datetime.date.today()

st.sidebar.button("🔄 Reset Filters", on_click=reset_filters, use_container_width=True)
st.sidebar.markdown("")

selected_status  = st.sidebar.selectbox("Status",      ["All", "Delivered", "In Transit", "Cancelled"], key="filter_status")
selected_origin  = st.sidebar.selectbox("Origin City", ["All"] + list(origin_df["origin"]),             key="filter_origin")
selected_dest    = st.sidebar.selectbox("Destination", ["All"] + list(dest_df["destination"]),          key="filter_dest")
selected_courier = st.sidebar.selectbox("Courier",     ["All"] + list(courier_df["name"]),              key="filter_courier")

st.sidebar.markdown("**Date Range**")
start_date = st.sidebar.date_input("From Date", key="filter_start")
end_date   = st.sidebar.date_input("To Date",   key="filter_end")


# ============================================================
# LOAD + FILTER BASE SHIPMENTS
# ============================================================
@st.cache_data(ttl=60)
def load_base_shipments():
    return run_query("""
        SELECT s.shipment_id, s.order_date, s.origin, s.destination,
               s.weight, s.status, s.delivery_date,
               c.name AS courier_name, c.vehicle_type, c.rating
        FROM shipments s
        LEFT JOIN courier_staff c ON s.courier_id = c.courier_id
    """)

base_df     = load_base_shipments()
filtered_df = base_df.copy()

if selected_status  != "All": filtered_df = filtered_df[filtered_df["status"]       == selected_status]
if selected_origin  != "All": filtered_df = filtered_df[filtered_df["origin"]       == selected_origin]
if selected_dest    != "All": filtered_df = filtered_df[filtered_df["destination"]  == selected_dest]
if selected_courier != "All": filtered_df = filtered_df[filtered_df["courier_name"] == selected_courier]

if start_date and end_date:
    filtered_df["order_date"] = pd.to_datetime(filtered_df["order_date"])
    filtered_df = filtered_df[
        (filtered_df["order_date"] >= pd.Timestamp(start_date)) &
        (filtered_df["order_date"] <= pd.Timestamp(end_date))
    ]

active_filters = sum([selected_status != "All", selected_origin != "All",
                      selected_dest != "All", selected_courier != "All"])
if active_filters > 0:
    st.sidebar.success(f"✅ {active_filters} filter(s) active — {len(filtered_df)} shipments shown")
else:
    st.sidebar.info(f"Showing all {len(filtered_df)} shipments")


# ============================================================
# SECTION A — SHIPMENT SEARCH
# ============================================================
if shipment_search:
    st.subheader("🔍 Shipment Search Result")
    result = search_shipment(shipment_search)

    if len(result) > 0:
        st.success("✅ Shipment Found!")
        row = result.iloc[0]
        col1, col2, col3 = st.columns(3)
        col1.write("**Shipment ID:** " + str(row["shipment_id"]))
        col1.write("**Status:** "      + str(row["status"]))
        col1.write("**Weight:** "      + str(row["weight"]) + " kg")
        col2.write("**Origin:** "      + str(row["origin"]))
        col2.write("**Destination:** " + str(row["destination"]))
        col2.write("**Order Date:** "  + str(row["order_date"]))
        col3.write("**Courier:** "     + str(row["courier_name"]))
        col3.write("**Vehicle:** "     + str(row["vehicle_type"]))
        col3.write("**Rating:** "      + str(row["rating"]))

        st.markdown("**📍 Tracking History**")
        tracking = get_tracking_history(shipment_search)
        st.dataframe(tracking, use_container_width=True) if len(tracking) > 0 else st.info("No tracking events found.")
    else:
        st.error("❌ Shipment ID not found. Please check and try again.")
    st.markdown("---")


# ============================================================
# SECTION B — KPI CARDS
# ============================================================
st.subheader("📊 Operational KPIs")

total      = len(filtered_df)
delivered  = len(filtered_df[filtered_df["status"] == "Delivered"])
cancelled  = len(filtered_df[filtered_df["status"] == "Cancelled"])
in_transit = len(filtered_df[filtered_df["status"] == "In Transit"])
del_pct    = round((delivered / total) * 100, 1) if total > 0 else 0
can_pct    = round((cancelled / total) * 100, 1) if total > 0 else 0
avg_days   = get_avg_delivery_days()
total_cost = get_total_cost()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("📦 Total Shipments",   total)
k2.metric("✅ Delivered %",        str(del_pct) + "%")
k3.metric("❌ Cancelled %",        str(can_pct) + "%")
k4.metric("⏱️ Avg Delivery Days", str(avg_days) + " days")
k5.metric("💰 Total Cost",        "$" + str(total_cost))
st.markdown("---")


# ============================================================
# SECTION C — ANALYTICAL VIEWS (5 Tabs)
# ============================================================
st.subheader("📈 Analytical Views")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "1️⃣ Delivery Performance",
    "2️⃣ Courier Performance",
    "3️⃣ Cost Analytics",
    "4️⃣ Cancellation Analysis",
    "5️⃣ Warehouse Insights"
])


# ── TAB 1 — DELIVERY PERFORMANCE ──────────────────────────
with tab1:
    st.markdown("### 📦 Delivery Performance Insights")

    st.markdown("**Shipments by Status**")
    if len(filtered_df) > 0:
        status_counts = (
            filtered_df.groupby("status").size()
            .reset_index(name="total")
        )
        dark_bar(status_counts, x_col="status", y_col="total")
    else:
        st.info("No shipments match the current filters.")

    st.markdown("---")

    st.markdown("**Top 10 Most Delayed Routes**")
    delayed_df = get_top_delayed_routes()
    dark_bar(delayed_df, x_col="route", y_col="avg_days")

    st.markdown("---")

    st.markdown("**Monthly Shipment Trend**")
    if len(filtered_df) > 0:
        monthly_filtered = (
            filtered_df.assign(month=pd.to_datetime(filtered_df["order_date"]).dt.strftime("%Y-%m"))
            .groupby("month").size()
            .reset_index(name="total_shipments")
            .sort_values("month")
        )
        dark_line(monthly_filtered, x_col="month", y_col="total_shipments")
    else:
        st.info("No data for the selected filters.")

    st.markdown("---")

    st.markdown("**Delivery Time vs Distance Comparison**")
    dist_df = get_delivery_vs_distance()
    st.dataframe(dist_df, use_container_width=True)
    st.caption("Compare distance_km vs avg_days — do longer routes take more time?")


# ── TAB 2 — COURIER PERFORMANCE ───────────────────────────
with tab2:
    st.markdown("### 👷 Courier Performance")

    courier_perf = get_courier_performance()
    if selected_courier != "All":
        courier_perf = courier_perf[courier_perf["courier_name"] == selected_courier]

    st.markdown("**Shipments Handled Per Courier**")
    st.dataframe(courier_perf, use_container_width=True)

    st.markdown("---")

    st.markdown("**On-Time Delivery % Per Courier**")
    ontime_df = get_ontime_delivery_pct()
    if selected_courier != "All":
        ontime_df = ontime_df[ontime_df["courier_name"] == selected_courier]
    if len(ontime_df) > 0:
        dark_bar(ontime_df, x_col="courier_name", y_col="ontime_pct")
    else:
        st.info("No data for the selected courier.")

    st.markdown("---")

    st.markdown("**Average Rating by Vehicle Type**")
    rating_df = get_avg_rating_by_vehicle()
    st.dataframe(rating_df, use_container_width=True)
    dark_bar(rating_df, x_col="vehicle_type", y_col="avg_rating")


# ── TAB 3 — COST ANALYTICS ────────────────────────────────
with tab3:
    st.markdown("### 💰 Cost Analytics")

    st.markdown("**Fuel vs Labor vs Misc Cost**")
    cost_break = get_cost_breakdown()
    c1, c2, c3 = st.columns(3)
    c1.metric("⛽ Fuel Cost",  "$" + str(cost_break["fuel_cost"][0]))
    c2.metric("👷 Labor Cost", "$" + str(cost_break["labor_cost"][0]))
    c3.metric("📦 Misc Cost",  "$" + str(cost_break["misc_cost"][0]))

    st.markdown("---")

    st.markdown("**High-Cost Shipments (Top 10)**")
    expensive = get_top_expensive_shipments()
    st.dataframe(expensive, use_container_width=True)

    st.markdown("---")

    st.markdown("**Average Cost Per Route**")
    route_cost = get_avg_cost_per_route()
    if selected_origin != "All":
        route_cost = route_cost[route_cost["route"].str.startswith(selected_origin)]
    if selected_dest != "All":
        route_cost = route_cost[route_cost["route"].str.endswith(selected_dest)]
    if len(route_cost) > 0:
        dark_bar(route_cost, x_col="route", y_col="avg_cost")
    else:
        st.info("No route cost data for the selected filters.")

    st.markdown("---")

    st.markdown("**Cost vs Weight**")
    weight_cost = get_cost_vs_weight()
    st.dataframe(weight_cost, use_container_width=True)
    st.caption("Business insight: check if heavier shipments always cost more")


# ── TAB 4 — CANCELLATION ANALYSIS ─────────────────────────
with tab4:
    st.markdown("### 🚫 Cancellation Analysis")

    cancelled_df = filtered_df[filtered_df["status"] == "Cancelled"]

    st.markdown("**Cancellation Rate by Origin City**")
    if len(cancelled_df) > 0:
        cancel_city = (
            cancelled_df.groupby("origin").size()
            .reset_index(name="cancellations")
            .sort_values("cancellations", ascending=False)
            .head(10)
        )
        dark_bar(cancel_city, x_col="origin", y_col="cancellations")
    else:
        st.info("No cancellations match the current filters.")

    st.markdown("---")

    st.markdown("**Cancellation Rate by Courier**")
    cancel_courier = get_cancellation_rate_by_courier()
    if selected_courier != "All":
        cancel_courier = cancel_courier[cancel_courier["courier_name"] == selected_courier]
    st.dataframe(cancel_courier, use_container_width=True)

    st.markdown("---")

    st.markdown("**Monthly Cancellation Trend**")
    if len(cancelled_df) > 0:
        monthly_cancel = (
            cancelled_df.assign(month=pd.to_datetime(cancelled_df["order_date"]).dt.strftime("%Y-%m"))
            .groupby("month").size()
            .reset_index(name="cancellations")
            .sort_values("month")
        )
        dark_line(monthly_cancel, x_col="month", y_col="cancellations")
    else:
        st.info("No cancellation data for the current filters.")


# ── TAB 5 — WAREHOUSE INSIGHTS ────────────────────────────
with tab5:
    st.markdown("### 🏭 Warehouse Insights")

    st.markdown("**Warehouse Capacity Comparison**")
    warehouse_df = get_warehouse_capacity()
    st.dataframe(warehouse_df, use_container_width=True)
    dark_bar(warehouse_df, x_col="city", y_col="capacity")

    st.markdown("---")

    st.markdown("**High-Traffic Warehouse Cities**")
    traffic_df = get_high_traffic_warehouses()
    if selected_origin != "All":
        traffic_df = traffic_df[traffic_df["city"] == selected_origin]
    st.dataframe(traffic_df, use_container_width=True)
    if len(traffic_df) > 0:
        dark_bar(traffic_df, x_col="city", y_col="total_shipments")


# ============================================================
# FOOTER
# ============================================================
st.markdown("---")
st.markdown("🚚 Smart Logistics Platform | Python · MySQL · Streamlit")