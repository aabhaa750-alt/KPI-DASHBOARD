"""
Business KPI Dashboard
======================
An interactive Streamlit dashboard showing Revenue, Profit, and Customer
Growth KPIs with monthly trends and cross-filterable Plotly charts.

Run with:
    streamlit run app.py
"""

import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# --------------------------------------------------------------------------
# Page configuration
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="Business KPI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

PRIMARY_COLOR = "#4C6EF5"
SUCCESS_COLOR = "#2F9E44"
DANGER_COLOR = "#E03131"
CHART_TEMPLATE = "plotly_white"


# --------------------------------------------------------------------------
# Data loading
# --------------------------------------------------------------------------
@st.cache_data
def load_data(path: str = "data/sample_data.csv") -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"])
    df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()
    df["year"] = df["date"].dt.year
    df["month_name"] = df["date"].dt.strftime("%b %Y")
    return df


df = load_data()

# --------------------------------------------------------------------------
# Sidebar filters
# --------------------------------------------------------------------------
st.sidebar.title("🔎 Filters")

min_date, max_date = df["date"].min().date(), df["date"].max().date()

date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

regions = st.sidebar.multiselect(
    "Region", options=sorted(df["region"].unique()), default=sorted(df["region"].unique())
)
products = st.sidebar.multiselect(
    "Product", options=sorted(df["product"].unique()), default=sorted(df["product"].unique())
)
segments = st.sidebar.multiselect(
    "Customer segment",
    options=sorted(df["segment"].unique()),
    default=sorted(df["segment"].unique()),
)

st.sidebar.markdown("---")
st.sidebar.caption("Dashboard built with Streamlit + Plotly")

# --------------------------------------------------------------------------
# Apply filters
# --------------------------------------------------------------------------
mask = (
    (df["date"].dt.date >= start_date)
    & (df["date"].dt.date <= end_date)
    & (df["region"].isin(regions))
    & (df["product"].isin(products))
    & (df["segment"].isin(segments))
)
fdf = df.loc[mask].copy()

if fdf.empty:
    st.warning("No data matches the selected filters. Please broaden your selection.")
    st.stop()

# --------------------------------------------------------------------------
# Helper: previous period comparison (for delta arrows)
# --------------------------------------------------------------------------
period_days = (end_date - start_date).days + 1
prev_start = start_date - datetime.timedelta(days=period_days)
prev_end = start_date - datetime.timedelta(days=1)

prev_mask = (
    (df["date"].dt.date >= prev_start)
    & (df["date"].dt.date <= prev_end)
    & (df["region"].isin(regions))
    & (df["product"].isin(products))
    & (df["segment"].isin(segments))
)
pdf = df.loc[prev_mask].copy()


def pct_change(current: float, previous: float) -> float:
    if previous == 0 or pd.isna(previous):
        return 0.0
    return (current - previous) / previous * 100


# --------------------------------------------------------------------------
# Header
# --------------------------------------------------------------------------
st.title("📊 Business KPI Dashboard")
st.caption(
    f"Showing data from **{start_date}** to **{end_date}** · "
    f"{len(fdf):,} transactions across {fdf['region'].nunique()} regions"
)

# --------------------------------------------------------------------------
# KPI Row
# --------------------------------------------------------------------------
total_revenue = fdf["revenue"].sum()
total_profit = fdf["profit"].sum()
profit_margin = (total_profit / total_revenue * 100) if total_revenue else 0
new_customers = fdf.loc[fdf["is_new_customer"], "customer_id"].nunique()
total_customers = fdf["customer_id"].nunique()
avg_deal_size = fdf["revenue"].mean() if len(fdf) else 0

prev_revenue = pdf["revenue"].sum()
prev_profit = pdf["profit"].sum()
prev_new_customers = pdf.loc[pdf["is_new_customer"], "customer_id"].nunique() if len(pdf) else 0
prev_total_customers = pdf["customer_id"].nunique() if len(pdf) else 0

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "💰 Total Revenue",
    f"${total_revenue:,.0f}",
    f"{pct_change(total_revenue, prev_revenue):+.1f}% vs prev. period",
)
col2.metric(
    "📈 Total Profit",
    f"${total_profit:,.0f}",
    f"{pct_change(total_profit, prev_profit):+.1f}% vs prev. period",
)
col3.metric(
    "🧮 Profit Margin",
    f"{profit_margin:.1f}%",
)
col4.metric(
    "👥 New Customers",
    f"{new_customers:,}",
    f"{pct_change(new_customers, prev_new_customers):+.1f}% vs prev. period",
)

st.markdown("---")

# --------------------------------------------------------------------------
# Monthly Trends: Revenue & Profit
# --------------------------------------------------------------------------
st.subheader("📅 Monthly Revenue & Profit Trend")

monthly = (
    fdf.groupby("month")
    .agg(revenue=("revenue", "sum"), profit=("profit", "sum"))
    .reset_index()
    .sort_values("month")
)
monthly["margin_pct"] = (monthly["profit"] / monthly["revenue"] * 100).round(1)

fig_trend = go.Figure()
fig_trend.add_trace(
    go.Bar(
        x=monthly["month"],
        y=monthly["revenue"],
        name="Revenue",
        marker_color=PRIMARY_COLOR,
        opacity=0.85,
    )
)
fig_trend.add_trace(
    go.Scatter(
        x=monthly["month"],
        y=monthly["profit"],
        name="Profit",
        mode="lines+markers",
        line=dict(color=SUCCESS_COLOR, width=3),
        yaxis="y",
    )
)
fig_trend.update_layout(
    template=CHART_TEMPLATE,
    barmode="overlay",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    xaxis_title="Month",
    yaxis_title="USD ($)",
    height=420,
    margin=dict(t=30, l=10, r=10, b=10),
)
st.plotly_chart(fig_trend, use_container_width=True)

# --------------------------------------------------------------------------
# Customer Growth
# --------------------------------------------------------------------------
st.subheader("👥 Customer Growth Over Time")

cust_growth = (
    fdf[fdf["is_new_customer"]]
    .groupby("month")["customer_id"]
    .nunique()
    .reset_index(name="new_customers")
    .sort_values("month")
)
cust_growth["cumulative_customers"] = cust_growth["new_customers"].cumsum()

col_a, col_b = st.columns(2)

with col_a:
    fig_new = px.bar(
        cust_growth,
        x="month",
        y="new_customers",
        title="New Customers per Month",
        template=CHART_TEMPLATE,
        color_discrete_sequence=[PRIMARY_COLOR],
    )
    fig_new.update_layout(height=380, margin=dict(t=50, l=10, r=10, b=10), xaxis_title="Month", yaxis_title="New Customers")
    st.plotly_chart(fig_new, use_container_width=True)

with col_b:
    fig_cum = px.area(
        cust_growth,
        x="month",
        y="cumulative_customers",
        title="Cumulative Customer Growth",
        template=CHART_TEMPLATE,
        color_discrete_sequence=[SUCCESS_COLOR],
    )
    fig_cum.update_layout(height=380, margin=dict(t=50, l=10, r=10, b=10), xaxis_title="Month", yaxis_title="Total Customers")
    st.plotly_chart(fig_cum, use_container_width=True)

st.markdown("---")

# --------------------------------------------------------------------------
# Breakdown: Region / Product / Segment
# --------------------------------------------------------------------------
st.subheader("🌍 Performance Breakdown")

tab1, tab2, tab3 = st.tabs(["By Region", "By Product", "By Segment"])

with tab1:
    region_df = fdf.groupby("region").agg(revenue=("revenue", "sum"), profit=("profit", "sum")).reset_index()
    c1, c2 = st.columns([1.3, 1])
    with c1:
        fig_region = px.bar(
            region_df.sort_values("revenue", ascending=True),
            x="revenue",
            y="region",
            orientation="h",
            title="Revenue by Region",
            template=CHART_TEMPLATE,
            color="revenue",
            color_continuous_scale="Blues",
        )
        fig_region.update_layout(height=380, margin=dict(t=50, l=10, r=10, b=10), coloraxis_showscale=False)
        st.plotly_chart(fig_region, use_container_width=True)
    with c2:
        fig_region_pie = px.pie(
            region_df, names="region", values="profit", title="Profit Share by Region", template=CHART_TEMPLATE, hole=0.45
        )
        fig_region_pie.update_layout(height=380, margin=dict(t=50, l=10, r=10, b=10))
        st.plotly_chart(fig_region_pie, use_container_width=True)

with tab2:
    product_df = fdf.groupby("product").agg(revenue=("revenue", "sum"), profit=("profit", "sum")).reset_index()
    fig_product = go.Figure()
    fig_product.add_trace(go.Bar(x=product_df["product"], y=product_df["revenue"], name="Revenue", marker_color=PRIMARY_COLOR))
    fig_product.add_trace(go.Bar(x=product_df["product"], y=product_df["profit"], name="Profit", marker_color=SUCCESS_COLOR))
    fig_product.update_layout(
        barmode="group", template=CHART_TEMPLATE, title="Revenue vs Profit by Product",
        height=420, margin=dict(t=50, l=10, r=10, b=10),
    )
    st.plotly_chart(fig_product, use_container_width=True)

with tab3:
    segment_df = fdf.groupby("segment").agg(
        revenue=("revenue", "sum"), profit=("profit", "sum"), customers=("customer_id", "nunique")
    ).reset_index()
    fig_segment = px.scatter(
        segment_df,
        x="revenue",
        y="profit",
        size="customers",
        color="segment",
        text="segment",
        title="Segment Positioning: Revenue vs Profit (bubble size = customers)",
        template=CHART_TEMPLATE,
        size_max=60,
    )
    fig_segment.update_traces(textposition="top center")
    fig_segment.update_layout(height=450, margin=dict(t=50, l=10, r=10, b=10))
    st.plotly_chart(fig_segment, use_container_width=True)

st.markdown("---")

# --------------------------------------------------------------------------
# Raw data (optional expander)
# --------------------------------------------------------------------------
with st.expander("🔍 View filtered raw data"):
    st.dataframe(
        fdf[
            ["date", "customer_id", "region", "product", "segment", "revenue", "cost", "profit", "is_new_customer"]
        ].sort_values("date", ascending=False),
        use_container_width=True,
        height=350,
    )
    csv = fdf.to_csv(index=False).encode("utf-8")
    st.download_button("Download filtered data as CSV", csv, "filtered_kpi_data.csv", "text/csv")

st.caption("Built with Streamlit & Plotly · Sample data is synthetically generated for demo purposes.")
