import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Executive Retail BI", page_icon="📊", layout="wide")
DATA_PATH = Path(__file__).parent / "data" / "retail_sample.csv"

@st.cache_data
def load_data():
    # Try the public UCI Online Retail dataset first; fall back to included demo data.
    url = "https://archive.ics.uci.edu/ml/machine-learning-databases/00352/Online%20Retail.xlsx"
    try:
        raw = pd.read_excel(url)
        raw = raw.dropna(subset=["InvoiceDate", "Description", "Quantity", "UnitPrice"])
        raw = raw[(raw["Quantity"] > 0) & (raw["UnitPrice"] > 0)]
        raw["InvoiceDate"] = pd.to_datetime(raw["InvoiceDate"])
        raw["Revenue"] = raw["Quantity"] * raw["UnitPrice"]
        raw["Country"] = raw["Country"].fillna("Unknown")
        raw["Description"] = raw["Description"].fillna("Unknown")
        raw["Product"] = raw["Description"]
        raw["OrderID"] = raw["InvoiceNo"].astype(str)
        raw["CustomerID"] = raw["CustomerID"].fillna(0).astype(str)
        return raw[["InvoiceDate", "Revenue", "Quantity", "Country", "Product", "OrderID", "CustomerID"]], "UCI Online Retail"
    except Exception:
        demo = pd.read_csv(DATA_PATH, parse_dates=["InvoiceDate"])
        return demo, "Included demo dataset"

df, source_name = load_data()
st.title("📊 Executive Retail BI Dashboard")
st.caption(f"Retail performance overview · Data source: {source_name}")

st.sidebar.header("Dashboard Filters")
min_date, max_date = df["InvoiceDate"].min().date(), df["InvoiceDate"].max().date()
date_range = st.sidebar.date_input("Date range", (min_date, max_date), min_value=min_date, max_value=max_date)
countries = sorted(df["Country"].dropna().unique().tolist())
selected_countries = st.sidebar.multiselect("Country", countries, default=countries[:min(5, len(countries))])
products = sorted(df["Product"].dropna().unique().tolist())
selected_products = st.sidebar.multiselect("Product", products, default=products[:min(10, len(products))])
min_revenue = st.sidebar.slider("Minimum order revenue", 0.0, float(max(1, df["Revenue"].max())), 0.0)

filtered = df.copy()
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1]) + pd.Timedelta(days=1)
    filtered = filtered[(filtered["InvoiceDate"] >= start) & (filtered["InvoiceDate"] < end)]
if selected_countries:
    filtered = filtered[filtered["Country"].isin(selected_countries)]
else:
    filtered = filtered.iloc[0:0]
if selected_products:
    filtered = filtered[filtered["Product"].isin(selected_products)]
else:
    filtered = filtered.iloc[0:0]
filtered = filtered[filtered["Revenue"] >= min_revenue]

if filtered.empty:
    st.warning("No records match the selected filters. Please widen your filters.")
    st.stop()

revenue = filtered["Revenue"].sum()
orders = filtered["OrderID"].nunique()
customers = filtered["CustomerID"].nunique()
units = filtered["Quantity"].sum()
avg_order = revenue / max(orders, 1)

prev_start = filtered["InvoiceDate"].min() - (filtered["InvoiceDate"].max() - filtered["InvoiceDate"].min() + pd.Timedelta(days=1))
prev_end = filtered["InvoiceDate"].min()
previous = df[(df["InvoiceDate"] >= prev_start) & (df["InvoiceDate"] < prev_end)]
prev_revenue = previous["Revenue"].sum()
delta = ((revenue - prev_revenue) / prev_revenue * 100) if prev_revenue else 0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Revenue", f"£{revenue:,.0f}", f"{delta:+.1f}% vs prior period")
k2.metric("Orders", f"{orders:,}")
k3.metric("Customers", f"{customers:,}")
k4.metric("Units Sold", f"{units:,.0f}")
k5.metric("Avg. Order Value", f"£{avg_order:,.2f}")

st.divider()
daily = filtered.assign(Period=filtered["InvoiceDate"].dt.to_period("M").astype(str)).groupby("Period", as_index=False).agg(Revenue=("Revenue","sum"), Orders=("OrderID","nunique"))
left, right = st.columns(2)
with left:
    st.subheader("Revenue Trend")
    fig = px.line(daily, x="Period", y="Revenue", markers=True, title="Monthly revenue")
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Revenue by Country")
    country = filtered.groupby("Country", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False).head(10)
    fig = px.bar(country, x="Country", y="Revenue", title="Top countries")
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Product Performance")
    product = filtered.groupby("Product", as_index=False).agg(Revenue=("Revenue","sum"), Quantity=("Quantity","sum")).sort_values("Revenue", ascending=False).head(15)
    fig = px.scatter(product, x="Quantity", y="Revenue", size="Revenue", hover_name="Product", title="Product revenue vs units")
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Order Revenue Distribution")
    orders_df = filtered.groupby("OrderID", as_index=False)["Revenue"].sum()
    fig = px.histogram(orders_df, x="Revenue", nbins=25, title="Order value distribution")
    st.plotly_chart(fig, use_container_width=True)

top_country = country.iloc[0]["Country"] if not country.empty else "N/A"
top_product = product.iloc[0]["Product"] if not product.empty else "N/A"
st.info(f"💡 **Automated insight:** {top_country} is the leading country by revenue in the current selection. The top product by revenue is **{top_product}**.")
st.subheader("Filtered Data")
st.dataframe(filtered.head(500), use_container_width=True)
st.download_button("⬇️ Download filtered data (CSV)", filtered.to_csv(index=False).encode("utf-8"), "filtered_retail_data.csv", "text/csv")
st.caption("For learning and demonstration. Currency and dataset fields follow the selected source.")
