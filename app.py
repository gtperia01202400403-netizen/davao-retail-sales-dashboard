import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Davao Retail Sales Dashboard", layout="wide")
st.title("Davao City Retail Sales Performance")

# 1. Dataset
data = {
    "Product": ["Rice", "Milk", "Bread", "Coffee", "Sugar", "Shampoo", "Soap", "Juice", "Biscuits", "Bottled Water"],
    "Category": ["Grocery", "Grocery", "Grocery", "Beverages", "Grocery", "Personal Care", "Personal Care", "Beverages", "Grocery", "Beverages"],
    "Sales": [25000, 18000, 12000, 30000, 15000, 22000, 10000, 16000, 14000, 8000],
    "Units Sold": [250, 180, 240, 150, 150, 110, 200, 160, 280, 400]
}
df = pd.DataFrame(data)
df["Unit Price"] = df["Sales"] / df["Units Sold"]

# Sidebar Filter
selected_categories = st.sidebar.multiselect(
    "Filter by Category", options=df["Category"].unique(), default=df["Category"].unique()
)
filtered_df = df[df["Category"].isin(selected_categories)]

# Top KPI Cards
col1, col2, col3 = st.columns(3)
col1.metric("Total Revenue", f"₱{filtered_df['Sales'].sum():,}")
col2.metric("Total Units Sold", f"{filtered_df['Units Sold'].sum():,}")
if not filtered_df.empty:
    top_prod = filtered_df.loc[filtered_df["Sales"].idxmax()]
    col3.metric("Top Product", f"{top_prod['Product']} (₱{top_prod['Sales']:,})")

# Charts Row 1: Bar Chart & Pie Chart
c1, c2 = st.columns(2)

with c1:
    st.subheader("Task 1: Sales by Product")
    fig_bar = px.bar(
        filtered_df.sort_values("Sales", ascending=True),
        x="Sales", y="Product", color="Category", orientation="h", text_auto=True
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with c2:
    st.subheader("Task 2: Sales Share by Category")
    cat_df = filtered_df.groupby("Category", as_index=False)["Sales"].sum()
    fig_pie = px.pie(cat_df, names="Category", values="Sales", hole=0.35)
    fig_pie.update_traces(textinfo="percent+label")
    st.plotly_chart(fig_pie, use_container_width=True)

# Charts Row 2: Scatter Plot
st.subheader("Task 3: Units Sold vs. Sales Revenue")
fig_scatter = px.scatter(
    filtered_df,
    x="Units Sold",
    y="Sales",
    color="Category",
    size="Sales",
    hover_name="Product",
    hover_data=["Unit Price"],
    labels={"Sales": "Sales Revenue (₱)"}
)
st.plotly_chart(fig_scatter, use_container_width=True)

# Tasks 4 & 5: Written Analysis
with st.expander("View Key Observations & Data Story (Tasks 4 & 5)", expanded=True):
    st.markdown("""
    **Key Observations:**
    1. **Highest Revenue:** Coffee generates the highest sales at **₱30,000** despite selling only 150 units.
    2. **Top Category:** Grocery leads total sales at **₱84,000** (49.4% of total revenue).
    3. **Volume vs. Revenue:** The relationship is weak because unit prices vary widely—Bottled Water sold 400 units (₱20 each) for ₱8,000, while Coffee sold 150 units (₱200 each) for ₱30,000.

    **Data Story:**
    High sales volume does not automatically translate into high revenue, as store earnings are driven by higher-priced items and staple groceries. Across ₱170,000 in total sales, Grocery leads at ₱84,000 and Coffee is the top individual earner at ₱30,000, whereas Bottled Water earned only ₱8,000 despite leading in unit volume (400 units). The store should prioritize stock availability for high-margin items like Coffee and Shampoo while bundling high-volume items like Bottled Water or Biscuits to boost average transaction value.
    """)
