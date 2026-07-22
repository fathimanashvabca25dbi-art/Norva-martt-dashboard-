"""
NovaMart Sales Dashboard — Version 4
Customer Segment & Order Behaviour

Business question: How do Consumer, Corporate and Home Office segments
behave, and who are the top customers?

Run with:  streamlit run dashboard.py
Loads data/novamart_clean.csv (created by 01_data_prep.ipynb)
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# Page config
# ---------------------------------------------------------
st.set_page_config(page_title="NovaMart Dashboard", layout="wide")

st.title("NovaMart Dashboard — <Fathima Nashva>")

# ---------------------------------------------------------
# Load data (cached so it isn't re-read on every interaction)
# ---------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv(r"C:\Users\fathi\Downloads\Data - External Evaluation\Data\Project2_NovaMart_Streamlit\novamart_clean.csv", parse_dates=["order_date", "ship_date"])
    return df

df = load_data()

# The clean file has both raw (_x) and lookup-enriched (_y) versions of
# category/sub_category/region. We use the lookup-enriched ones since
# they are the canonical, cleaned values.
df["category"] = df["category_y"]
df["region"] = df["region_y"]

# ---------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------
st.sidebar.header("Filters")

segments = sorted(df["segment"].dropna().unique())
regions = sorted(df["region"].dropna().unique())

selected_segments = st.sidebar.multiselect("Segment", segments, default=segments)
selected_regions = st.sidebar.multiselect("Region", regions, default=regions)

filtered_df = df[
    df["segment"].isin(selected_segments) & df["region"].isin(selected_regions)
]

if filtered_df.empty:
    st.warning("No data matches the selected filters.")
    st.stop()

# ---------------------------------------------------------
# KPI cards
# ---------------------------------------------------------
total_sales = filtered_df["sales"].sum()
customer_count = filtered_df["customer_id"].nunique()
order_count = filtered_df["order_id"].nunique()
avg_order_value = total_sales / order_count if order_count > 0 else 0

col1, col2, col3 = st.columns(3)
col1.metric("Total Sales", f"${total_sales:,.2f}")
col2.metric("Customer Count", f"{customer_count:,}")
col3.metric("Average Order Value", f"${avg_order_value:,.2f}")

st.markdown("---")

# ---------------------------------------------------------
# Chart 1: Bar chart — Sales by Segment
# ---------------------------------------------------------
st.subheader("Sales by Segment")
sales_by_segment = filtered_df.groupby("segment")["sales"].sum().sort_values(ascending=False)
st.bar_chart(sales_by_segment)

# ---------------------------------------------------------
# Chart 2: Donut — Segment share of Sales (matplotlib)
# ---------------------------------------------------------
st.subheader("Segment Share of Sales")
fig1, ax1 = plt.subplots()
ax1.pie(
    sales_by_segment,
    labels=list(sales_by_segment.index),
    autopct="%1.1f%%",
    startangle=90,
    wedgeprops={"width": 0.4},  # width < 1 turns the pie into a donut
)
ax1.axis("equal")
st.pyplot(fig1)

# ---------------------------------------------------------
# Chart 3: Line chart — Monthly orders per Segment
# ---------------------------------------------------------
st.subheader("Monthly Orders per Segment")

# order_month is already a text column (e.g. "January"); keep months in
# calendar order rather than alphabetical order for a readable line chart
month_order = ["January", "February", "March", "April", "May", "June"]

orders_per_month_segment = (
    filtered_df.groupby(["order_month", "segment"])["order_id"]
    .nunique()
    .reset_index(name="orders")
)
pivot_orders = orders_per_month_segment.pivot(
    index="order_month", columns="segment", values="orders"
).reindex(month_order)

st.line_chart(pivot_orders)

# char 4: bar chart — Sales by Region
st.subheader("Sales by Region")
sales_by_region = filtered_df.groupby("region")["sales"].sum().sort_values(ascending=False)
st.bar_chart(sales_by_region)   

# ---------------------------------------------------------
# Table: Top 10 customers by Sales
# ---------------------------------------------------------
st.subheader("Top 10 Customers by Sales")
top_customers = (
    filtered_df.groupby(["customer_id", "customer_name"])["sales"]
    .sum()
    .reset_index()
    .sort_values("sales", ascending=False)
    .head(10)
)
top_customers["sales"] = top_customers["sales"].round(2)
st.table(top_customers.reset_index(drop=True))

# ---------------------------------------------------------
# NumPy analysis: flag top-spender customers (top 10% by total sales)
# ---------------------------------------------------------
st.subheader("Top-Spender Alert")

customer_sales = filtered_df.groupby("customer_id")["sales"].sum()
threshold = np.percentile(customer_sales, 90)
top_spenders = customer_sales[customer_sales >= threshold]

st.success(
    f"{len(top_spenders)} customers ({len(top_spenders) / len(customer_sales):.1%} "
    f"of {len(customer_sales)} customers) are top spenders, with total sales "
    f"at or above the 90th percentile threshold of ${threshold:,.2f}."
)

# ---------------------------------------------------------
# Download button for the filtered data
# ---------------------------------------------------------
st.markdown("---")
csv_data = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download filtered data as CSV",
    data=csv_data,
    file_name="novamart_filtered.csv",
    mime="text/csv",
)
