"""
Retail Sales Analytics -- interactive dashboard
------------------------------------------------
Quick note to future-me (or whoever inherits this): this reads the CLEANED
data + the summary CSVs that get written out at the end of the analysis
notebook (notebook/Retail_Sales_Forecasting_Analysis.ipynb, section 9).
If you change the notebook's feature engineering, re-run it before this
will reflect it -- the dashboard doesn't recompute anything from scratch,
it just visualizes what the notebook already worked out. Kept it that way
on purpose so the "heavy" analysis logic lives in one place.

Run with:  streamlit run app.py
"""

import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Retail Sales Analytics", page_icon="📊", layout="wide")

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_DIR / "cleaned_retail_sales.csv", parse_dates=["Date"])
    monthly = pd.read_csv(DATA_DIR / "monthly_revenue.csv", parse_dates=["YearMonth_dt"])
    store_perf = pd.read_csv(DATA_DIR / "store_performance_summary.csv")
    store_segments = pd.read_csv(DATA_DIR / "store_segments.csv")
    forecast = pd.read_csv(DATA_DIR / "forecast_table.csv", parse_dates=["Month"])
    return df, monthly, store_perf, store_segments, forecast


try:
    df, monthly, store_perf, store_segments, forecast = load_data()
except FileNotFoundError as e:
    st.error(
        "Couldn't find the summary CSVs. Run the analysis notebook first "
        "(notebook/Retail_Sales_Forecasting_Analysis.ipynb) -- it writes "
        f"everything this dashboard needs into /data.\n\nMissing: {e}"
    )
    st.stop()

# ---------------------------------------------------------------- sidebar
st.sidebar.title("Filters")
st.sidebar.caption("Applies to the charts below (KPIs at the top stay whole-dataset).")

regions = st.sidebar.multiselect("Region", sorted(df["Region"].unique()), default=list(sorted(df["Region"].unique())))
categories = st.sidebar.multiselect("Category", sorted(df["Product_Category"].unique()), default=list(sorted(df["Product_Category"].unique())))
date_range = st.sidebar.date_input(
    "Date range",
    value=(df["Date"].min().date(), df["Date"].max().date()),
    min_value=df["Date"].min().date(),
    max_value=df["Date"].max().date(),
)

if len(date_range) == 2:
    start, end = date_range
else:
    start, end = df["Date"].min().date(), df["Date"].max().date()

mask = (
    df["Region"].isin(regions)
    & df["Product_Category"].isin(categories)
    & (df["Date"].dt.date >= start)
    & (df["Date"].dt.date <= end)
)
fdf = df.loc[mask]

st.sidebar.markdown("---")
st.sidebar.caption(
    "Built for the Retail Analytics & AI-Powered Sales Forecasting capstone. "
    "Data: Jan 2023 - Dec 2024, 8 stores, ~73k transactions."
)

# ------------------------------------------------------------------ title
st.title("📊 Retail Sales Analytics Dashboard")
st.caption("National retail chain — store, category and regional performance, 2023-2024")

if fdf.empty:
    st.warning("No rows match the current filters -- widen the date range or selections.")
    st.stop()

# --------------------------------------------------------------- KPI row
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Revenue", f"₹{fdf['Revenue'].sum()/1e7:,.1f} Cr")
k2.metric("Transactions", f"{len(fdf):,}")
k3.metric("Avg Order Value", f"₹{fdf['Revenue'].mean():,.0f}")
k4.metric("Avg Store Rating", f"{fdf['Store_Rating'].mean():.2f} / 5")
promo_share = (fdf["Promotion_Applied"] == "Yes").mean() * 100
k5.metric("Txns w/ Promotion", f"{promo_share:.1f}%")

st.markdown("---")

# --------------------------------------------------------------- tabs
tab_overview, tab_stores, tab_forecast, tab_segments, tab_explore = st.tabs(
    ["Overview", "Store Performance", "Forecast", "Store Segments", "Explore Raw Data"]
)

# ============================================================== OVERVIEW
with tab_overview:
    c1, c2 = st.columns((2, 1))

    with c1:
        monthly_f = fdf.groupby(fdf["Date"].dt.to_period("M").astype(str))["Revenue"].sum().reset_index()
        monthly_f.columns = ["Month", "Revenue"]
        monthly_f["Month"] = pd.to_datetime(monthly_f["Month"])
        monthly_f = monthly_f.sort_values("Month")
        fig = px.line(monthly_f, x="Month", y="Revenue", markers=True, title="Monthly Revenue Trend")
        fig.update_layout(yaxis_title="Revenue (₹)")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        cat_rev = fdf.groupby("Product_Category")["Revenue"].sum().sort_values(ascending=False)
        fig2 = px.pie(cat_rev, values=cat_rev.values, names=cat_rev.index, title="Revenue Share by Category", hole=0.4)
        st.plotly_chart(fig2, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        region_rev = fdf.groupby("Region")["Revenue"].sum().sort_values(ascending=False)
        fig3 = px.bar(region_rev, x=region_rev.index, y=region_rev.values, title="Revenue by Region",
                      labels={"y": "Revenue (₹)", "x": "Region"})
        st.plotly_chart(fig3, use_container_width=True)
    with c4:
        disc_bins = pd.cut(fdf["Discount_Percentage"], bins=[-1, 0, 5, 10, 15, 20],
                            labels=["0%", "1-5%", "6-10%", "11-15%", "16-20%"])
        disc_avg = fdf.groupby(disc_bins)["Revenue"].mean()
        fig4 = px.bar(disc_avg, x=disc_avg.index.astype(str), y=disc_avg.values,
                      title="Avg Revenue per Txn by Discount Bucket",
                      labels={"y": "Avg Revenue (₹)", "x": "Discount bucket"})
        st.plotly_chart(fig4, use_container_width=True)

    st.caption(
        "Heads up: the discount-effect chart looks flatter than you might expect going in — "
        "promotions in this dataset correlate more with footfall/units than with a big per-transaction "
        "revenue bump. See the notebook (section 4.4) for the full breakdown."
    )

# =========================================================== STORE PERF
with tab_stores:
    st.subheader("Store-level performance (whole dataset, not filtered)")
    st.dataframe(
        store_perf.sort_values("Total_Revenue", ascending=False).style.format(
            {"Total_Revenue": "₹{:,.0f}", "Avg_Order_Value": "₹{:,.0f}", "Total_Revenue_Cr": "{:.1f} Cr"}
        ),
        use_container_width=True,
    )

    fig5 = px.bar(
        store_perf.sort_values("Total_Revenue"),
        x="Total_Revenue", y="Store_Location", orientation="h",
        title="Total Revenue by Store", labels={"Total_Revenue": "Revenue (₹)"},
    )
    st.plotly_chart(fig5, use_container_width=True)

    st.info(
        "Stores are within ~10% of each other on total revenue — the more interesting differences "
        "between them show up in *behaviour* (discounting, promo usage, repeat-customer rate), which "
        "is what the Store Segments tab digs into."
    )

# ============================================================= FORECAST
with tab_forecast:
    st.subheader("Revenue Forecast — next 6 months")
    st.caption(
        "Holt-Winters exponential smoothing, fit on the full 24-month history. "
        "Treat as directional, not a committed number — 24 months is a thin base for seasonal "
        "forecasting. See notebook section 7 for the backtest and the caveats."
    )

    hist = monthly[["YearMonth_dt", "Revenue"]].rename(columns={"YearMonth_dt": "Month"})
    hist["Type"] = "Actual"
    fc = forecast[["Month", "Forecasted_Revenue"]].rename(columns={"Forecasted_Revenue": "Revenue"})
    fc["Type"] = "Forecast"
    combined = pd.concat([hist, fc], ignore_index=True)

    fig6 = px.line(combined, x="Month", y="Revenue", color="Type", markers=True,
                   title="Actuals vs. 6-Month Forecast", color_discrete_map={"Actual": "#4C78A8", "Forecast": "#E45756"})
    st.plotly_chart(fig6, use_container_width=True)

    st.dataframe(
        forecast[["Month", "Forecasted_Revenue_Cr"]].rename(
            columns={"Forecasted_Revenue_Cr": "Forecasted Revenue (₹ Cr)"}
        ),
        use_container_width=True,
    )

# ============================================================= SEGMENTS
with tab_segments:
    st.subheader("Store Segmentation (KMeans, k=3)")
    st.caption(
        "Segmented on behaviour (avg discount, promo rate, returning-customer rate, avg stock, "
        "avg revenue/txn) rather than raw revenue, since revenue alone barely separates these 8 stores."
    )

    fig7 = px.scatter(
        store_segments, x="PC1", y="PC2", color="Segment_Label", text="Store_ID",
        title="Store Segments (PCA-reduced view)",
    )
    fig7.update_traces(textposition="top center", marker=dict(size=16))
    st.plotly_chart(fig7, use_container_width=True)

    st.dataframe(
        store_segments[
            ["Store_ID", "Segment_Label", "Avg_Revenue_Per_Txn", "Avg_Discount",
             "Promo_Rate", "Returning_Cust_Rate", "Avg_Rating", "Total_Revenue"]
        ].style.format({
            "Avg_Revenue_Per_Txn": "₹{:,.0f}", "Avg_Discount": "{:.1f}%",
            "Promo_Rate": "{:.1%}", "Returning_Cust_Rate": "{:.1%}",
            "Avg_Rating": "{:.2f}", "Total_Revenue": "₹{:,.0f}",
        }),
        use_container_width=True,
    )

# =============================================================== EXPLORE
with tab_explore:
    st.subheader("Filtered transaction data")
    st.caption(f"{len(fdf):,} rows match the current filters (out of {len(df):,} total).")
    st.dataframe(fdf.head(2000), use_container_width=True)
    st.download_button(
        "Download filtered data as CSV",
        fdf.to_csv(index=False).encode("utf-8"),
        file_name="filtered_retail_sales.csv",
        mime="text/csv",
    )

st.markdown("---")
st.caption("Retail Analytics & AI-Powered Sales Forecasting — capstone project dashboard.")
