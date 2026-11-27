import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Page Configuration
st.set_page_config(
    page_title="Davao City Retail Sales Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Custom CSS for Modern UI Polish
st.markdown("""
<style>
    /* Main background & padding */
    .stApp {
        background-color: #F8FAFC;
    }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    /* Style KPI metric cards */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.85rem;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.75rem;
        font-weight: 700;
        color: #0F172A;
    }
    /* Style bordered containers (chart cards) */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 8px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
    }
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }
    /* Hide default Streamlit hamburger & footer clutter */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# 3. Dataset
data = {
    "Product": ["Rice", "Milk", "Bread", "Coffee", "Sugar", "Shampoo", "Soap", "Juice", "Biscuits", "Bottled Water"],
    "Category": ["Grocery", "Grocery", "Grocery", "Beverages", "Grocery", "Personal Care", "Personal Care", "Beverages", "Grocery", "Beverages"],
    "Sales": [25000, 18000, 12000, 30000, 15000, 22000, 10000, 16000, 14000, 8000],
    "Units Sold": [250, 180, 240, 150, 150, 110, 200, 160, 280, 400]
}
df = pd.DataFrame(data)
df["Unit Price"] = df["Sales"] / df["Units Sold"]

# Consistent Color Palette across ALL charts
COLOR_MAP = {
    "Grocery": "#10B981",       # Emerald Green
    "Beverages": "#6366F1",     # Indigo
    "Personal Care": "#F59E0B"  # Warm Amber
}

# 4. Sidebar Controls
with st.sidebar:
    st.markdown("### 🏪 Store Controls")
    st.caption("Module 3: Lesson 1 — Visualizing Retail Sales Data")
    st.divider()
    selected_categories = st.multiselect(
        "Filter by Category",
        options=df["Category"].unique(),
        default=df["Category"].unique()
    )
    st.divider()
    st.markdown(
        "**Category Legend**\n"
        "- 🟢 **Grocery** (Staples & Snacks)\n"
        "- 🟣 **Beverages** (Drinks)\n"
        "- 🟠 **Personal Care** (Hygiene)"
    )

filtered_df = df[df["Category"].isin(selected_categories)]

# 5. Header Banner
st.markdown("## 📊 Davao City Retail Sales Performance")
st.caption("Interactive executive dashboard analyzing product revenue, category share, and volume-to-revenue dynamics.")

if filtered_df.empty:
    st.warning("Please select at least one category in the sidebar to display the dashboard.")
    st.stop()

# 6. Top KPI Row
top_prod = filtered_df.loc[filtered_df["Sales"].idxmax()]
cat_totals = filtered_df.groupby("Category")["Sales"].sum()
top_cat = cat_totals.idxmax()
top_cat_val = cat_totals.max()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Revenue", f"₱{filtered_df['Sales'].sum():,}", "10 Products Tracked" if len(filtered_df) == 10 else f"{len(filtered_df)} Products")
k2.metric("Total Units Sold", f"{filtered_df['Units Sold'].sum():,}", f"Avg ₱{filtered_df['Unit Price'].mean():.0f}/unit")
k3.metric("Top Product", top_prod["Product"], f"₱{top_prod['Sales']:,} ({top_prod['Units Sold']} units)")
k4.metric("Leading Category", top_cat, f"₱{top_cat_val:,} ({top_cat_val / filtered_df['Sales'].sum() * 100:.1f}%)")

st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

# 7. Charts Row 1: Bar Chart & Donut Chart inside clean cards
col_left, col_right = st.columns([1.3, 1], gap="medium")

with col_left:
    with st.container(border=True):
        st.markdown("#### Task 1: Sales Revenue by Product")
        st.caption("Ranked from highest-earning to lowest-earning product")
        sorted_df = filtered_df.sort_values("Sales", ascending=True)
        fig_bar = px.bar(
            sorted_df,
            x="Sales",
            y="Product",
            color="Category",
            color_discrete_map=COLOR_MAP,
            orientation="h",
            text=sorted_df["Sales"].apply(lambda x: f"₱{x:,}"),
            hover_data={"Sales": ":,.0f", "Units Sold": True, "Unit Price": ":.2f", "Category": True}
        )
        fig_bar.update_traces(
            textposition="outside",
            cliponaxis=False,
            marker_line_width=0
        )
        fig_bar.update_layout(
            height=380,
            margin=dict(l=10, r=55, t=10, b=10),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=True, gridcolor="#F1F5F9", title="", tickprefix="₱", range=[0, sorted_df["Sales"].max() * 1.18]),
            yaxis=dict(title="", tickfont=dict(size=12, color="#334155")),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title="")
        )
        st.plotly_chart(fig_bar, use_container_width=True)

with col_right:
    with st.container(border=True):
        st.markdown("#### Task 2: Sales Share by Category")
        st.caption("Percentage contribution to total store revenue")
        cat_df = filtered_df.groupby("Category", as_index=False)["Sales"].sum()
        fig_pie = px.pie(
            cat_df,
            names="Category",
            values="Sales",
            color="Category",
            color_discrete_map=COLOR_MAP,
            hole=0.52
        )
        fig_pie.update_traces(
            textposition="inside",
            textinfo="percent+label",
            textfont_size=12,
            marker=dict(line=dict(color="#FFFFFF", width=2.5)),
            hovertemplate="<b>%{label}</b><br>Sales: ₱%{value:,}<br>Share: %{percent}<extra></extra>"
        )
        fig_pie.update_layout(
            height=380,
            margin=dict(l=10, r=10, t=20, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            annotations=[dict(
                text=f"<b>₱{filtered_df['Sales'].sum():,}</b><br><span style='font-size:11px;color:#64748B'>Total Sales</span>",
                x=0.5, y=0.5, font_size=16, showarrow=False
            )]
        )
        st.plotly_chart(fig_pie, use_container_width=True)

st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

# 8. Charts Row 2: Scatter Plot + Data Table
col_scat, col_tbl = st.columns([1.3, 1], gap="medium")

with col_scat:
    with st.container(border=True):
        st.markdown("#### Task 3: Units Sold vs. Sales Revenue")
        st.caption("Bubble size reflects unit price — high volume does not guarantee high revenue")
        fig_scatter = px.scatter(
            filtered_df,
            x="Units Sold",
            y="Sales",
            color="Category",
            color_discrete_map=COLOR_MAP,
            size="Unit Price",
            size_max=28,
            text="Product",
            hover_name="Product",
            hover_data={"Sales": ":,.0f", "Units Sold": True, "Unit Price": ":.2f", "Category": True}
        )
        fig_scatter.update_traces(
            textposition="top center",
            textfont=dict(size=11, color="#334155"),
            marker=dict(opacity=0.88, line=dict(width=1.5, color="#FFFFFF"))
        )
        fig_scatter.update_layout(
            height=360,
            margin=dict(l=10, r=20, t=20, b=10),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=True, gridcolor="#F1F5F9", title="Units Sold", range=[70, 445]),
            yaxis=dict(showgrid=True, gridcolor="#F1F5F9", title="Sales Revenue (₱)", tickprefix="₱", range=[4000, 34500]),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title="")
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

with col_tbl:
    with st.container(border=True):
        st.markdown("#### 📋 Product Breakdown")
        st.caption("Complete dataset sorted by revenue")
        display_df = filtered_df.sort_values("Sales", ascending=False)[["Product", "Category", "Units Sold", "Unit Price", "Sales"]]
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            height=345,
            column_config={
                "Sales": st.column_config.NumberColumn("Sales (₱)", format="₱%d"),
                "Unit Price": st.column_config.NumberColumn("Unit Price", format="₱%.0f"),
                "Units Sold": st.column_config.NumberColumn("Units")
            }
        )

st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

# 9. Tasks 4 & 5: Insights & Data Story Cards
c_obs, c_story = st.columns(2, gap="medium")

with c_obs:
    with st.container(border=True):
        st.markdown("#### 🔍 Task 4: Key Analytical Observations")
        st.markdown("""
        1. **Highest Revenue Product:** **Coffee** generates the highest sales at **₱30,000** from just 150 units (₱200/unit), while **Bottled Water** earns the least at **₱8,000**.
        2. **Dominant Category:** **Grocery** leads total store revenue at **₱84,000** (**49.4%**), followed by **Beverages** at **₱54,000** (**31.8%**) and **Personal Care** at **₱32,000** (**18.8%**).
        3. **Weak Volume-to-Revenue Link:** Selling more units does not guarantee higher revenue because unit prices vary widely (e.g., Bottled Water sold **400 units** at ₱20 each vs. Coffee's **150 units** at ₱200 each).
        """)

with c_story:
    with st.container(border=True):
        st.markdown("#### 📖 Task 5: Executive Data Story")
        st.info(
            "**Finding:** High unit sales volume does not automatically translate into high revenue, as store earnings are driven by higher-priced items and staple grocery goods.\n\n"
            "**Evidence:** Across ₱170,000 in total sales, Grocery contributes ₱84,000 (49.4%) and Coffee is the top individual earner at ₱30,000 (150 units), whereas Bottled Water earned only ₱8,000 despite selling the highest volume (400 units).\n\n"
            "**Recommendation:** Maintain strict stock availability for high-margin items like Coffee and Shampoo while introducing bundle promotions (pairing Bottled Water or Biscuits with higher-margin items) to raise average transaction value."
        )
