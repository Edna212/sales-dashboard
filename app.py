import os
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sales Dashboard",
    page_icon="📊",
    layout="wide",
)

# ── DB connection ─────────────────────────────────────────────────────────────
DB_PATH = r"C:\portfolio projects\sales-dashboard\data\sales_dashboard.db"

@st.cache_resource
def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

@st.cache_data
def load_filters():
    conn = get_conn()
    regions    = pd.read_sql("SELECT DISTINCT region   FROM monthly_sales ORDER BY region",    conn)["region"].tolist()
    categories = pd.read_sql("SELECT DISTINCT category FROM monthly_sales ORDER BY category",  conn)["category"].tolist()
    years      = pd.read_sql("SELECT DISTINCT substr(year_month,1,4) AS y FROM monthly_sales ORDER BY y", conn)["y"].tolist()
    return regions, categories, years

def load_data(region, category, year):
    conn   = get_conn()
    where  = []
    params = []
    if region:   where.append("region = ?");   params.append(region)
    if category: where.append("category = ?"); params.append(category)
    if year:     where.append("year_month LIKE ?"); params.append(f"{year}-%")
    clause = ("WHERE " + " AND ".join(where)) if where else ""

    kpis = pd.read_sql(f"""
        SELECT
            ROUND(SUM(total_sales),  2) AS total_revenue,
            ROUND(SUM(total_profit), 2) AS total_profit,
            SUM(total_orders)           AS total_orders,
            ROUND(AVG(avg_discount)*100,1) AS avg_discount_pct
        FROM monthly_sales {clause}
    """, conn, params=params).iloc[0]

    sales = pd.read_sql(f"""
        SELECT year_month,
               ROUND(SUM(total_sales),  2) AS revenue,
               ROUND(SUM(total_profit), 2) AS profit
        FROM monthly_sales {clause}
        GROUP BY year_month ORDER BY year_month
    """, conn, params=params)

    by_region = pd.read_sql("""
        SELECT region,
               ROUND(SUM(total_sales),  2) AS revenue,
               ROUND(SUM(total_profit), 2) AS profit
        FROM monthly_sales GROUP BY region ORDER BY revenue DESC
    """, conn)

    by_category = pd.read_sql("""
        SELECT category,
               ROUND(SUM(total_sales),  2) AS revenue,
               ROUND(SUM(total_profit), 2) AS profit
        FROM monthly_sales GROUP BY category ORDER BY revenue DESC
    """, conn)

    forecast = pd.read_sql("""
        SELECT ds AS date, year_month,
               ROUND(yhat,       2) AS yhat,
               ROUND(yhat_lower, 2) AS yhat_lower,
               ROUND(yhat_upper, 2) AS yhat_upper,
               is_forecast
        FROM sales_forecast ORDER BY date
    """, conn)

    return kpis, sales, by_region, by_category, forecast


# ── Sidebar filters ───────────────────────────────────────────────────────────
st.sidebar.title("Filters")
regions, categories, years = load_filters()

region   = st.sidebar.selectbox("Region",   ["All"] + regions)
category = st.sidebar.selectbox("Category", ["All"] + categories)
year     = st.sidebar.selectbox("Year",     ["All"] + years)

region   = "" if region   == "All" else region
category = "" if category == "All" else category
year     = "" if year     == "All" else year

# ── Load data ─────────────────────────────────────────────────────────────────
kpis, sales, by_region, by_category, forecast = load_data(region, category, year)

# ── Title ─────────────────────────────────────────────────────────────────────
st.title("📊 Sales Dashboard")
st.caption("Superstore Sales · 2014 – 2017 · ML forecast for 2018 Q1")

# ── KPI cards ─────────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total revenue",  f"${kpis.total_revenue:,.0f}")
c2.metric("Total profit",   f"${kpis.total_profit:,.0f}")
c3.metric("Total orders",   f"{int(kpis.total_orders):,}")
c4.metric("Avg discount",   f"{kpis.avg_discount_pct}%")

st.divider()

# ── Monthly revenue & profit ──────────────────────────────────────────────────
st.subheader("Monthly revenue & profit")
fig_sales = px.line(
    sales, x="year_month", y=["revenue", "profit"],
    color_discrete_map={"revenue": "#378ADD", "profit": "#1D9E75"},
    labels={"year_month": "Month", "value": "Amount ($)", "variable": ""},
)
fig_sales.update_traces(line_width=2)
fig_sales.update_layout(
    hovermode="x unified",
    plot_bgcolor="white",
    paper_bgcolor="white",
    margin=dict(t=20, b=20),
    yaxis_tickprefix="$",
    yaxis_tickformat=",",
    font=dict(color="#1a1a2e"),
    legend=dict(orientation="h", yanchor="bottom", y=1.02),
)
st.plotly_chart(fig_sales, use_container_width=True)

# ── ML Forecast ───────────────────────────────────────────────────────────────
st.subheader("Sales forecast  🤖 ML")

actuals  = forecast[~forecast.is_forecast.astype(bool)]
fcast    = forecast[forecast.is_forecast.astype(bool)]

fig_fc = go.Figure()

# Confidence band (upper → lower, filled)
fig_fc.add_trace(go.Scatter(
    x=pd.concat([fcast["year_month"], fcast["year_month"].iloc[::-1]]),
    y=pd.concat([fcast["yhat_upper"], fcast["yhat_lower"].iloc[::-1]]),
    fill="toself", fillcolor="rgba(29,158,117,0.15)",
    line=dict(color="rgba(0,0,0,0)"),
    hoverinfo="skip", showlegend=False, name="Confidence band",
))

# Actual line
fig_fc.add_trace(go.Scatter(
    x=actuals["year_month"], y=actuals["yhat"],
    mode="lines", line=dict(color="#378ADD", width=2),
    name="Actual",
))

# Forecast line (dashed)
fig_fc.add_trace(go.Scatter(
    x=fcast["year_month"], y=fcast["yhat"],
    mode="lines", line=dict(color="#1D9E75", width=2.5, dash="dash"),
    name="Forecast",
))

# Vertical marker at forecast start
if len(fcast):
    fig_fc.add_vrect(
        x0=fcast["year_month"].iloc[0],
        x1=fcast["year_month"].iloc[0],
        line_dash="dot", line_color="#aaa",
        annotation_text="Forecast start",
        annotation_position="top left",
        annotation_font_size=11,
    )

fig_fc.update_layout(
    hovermode="x unified",
    plot_bgcolor="white",
    paper_bgcolor="white",
    margin=dict(t=20, b=20),
    yaxis_tickprefix="$",
    yaxis_tickformat=",",
    font=dict(color="#1a1a2e"),
    legend=dict(orientation="h", yanchor="bottom", y=1.02),
)
st.plotly_chart(fig_fc, use_container_width=True)

# ── Bar charts ────────────────────────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("Revenue by region")
    fig_reg = px.bar(
        by_region, x="region", y=["revenue", "profit"],
        barmode="group",
        color_discrete_map={"revenue": "#378ADD", "profit": "#1D9E75"},
        labels={"region": "", "value": "Amount ($)", "variable": ""},
    )
    fig_reg.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(t=20, b=20), yaxis_tickprefix="$", yaxis_tickformat=",",font=dict(color="#1a1a2e"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    st.plotly_chart(fig_reg, use_container_width=True)

with col2:
    st.subheader("Revenue by category")
    fig_cat = px.bar(
        by_category, x="category", y=["revenue", "profit"],
        barmode="group",
        color_discrete_map={"revenue": "#EF9F27", "profit": "#1D9E75"},
        labels={"category": "", "value": "Amount ($)", "variable": ""},
    )
    fig_cat.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(t=20, b=20), yaxis_tickprefix="$", yaxis_tickformat=",",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    st.plotly_chart(fig_cat, use_container_width=True)
