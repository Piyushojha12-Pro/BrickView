import streamlit as st
import mysql.connector
import pandas as pd
import plotly.express as px


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Visualizations - BrickView",
    page_icon="📊",
    layout="wide"
)


# ============================================================
# PAGE TITLE
# ============================================================

st.title("📊 Visualizations Page")
st.write("Real Estate Sales Analytics")


# ============================================================
# MYSQL CONNECTION
# ============================================================

import os
from dotenv import load_dotenv
import mysql.connector

load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv("MYSQL_HOST"),
    port=int(os.getenv("MYSQL_PORT")),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD"),
    database=os.getenv("MYSQL_DATABASE")
)

# ============================================================
# GET SALES + LISTINGS DATA
# ============================================================

query = """
SELECT
    l.Listing_ID,
    l.City,
    l.Property_Type,
    l.Price,
    l.Sqft,
    l.Date_Listed,
    l.Latitude,
    l.Longitude,
    s.Sale_Price,
    s.Date_Sold,
    s.Days_on_Market
FROM listings l
INNER JOIN sales s
    ON l.Listing_ID = s.Listing_ID
"""

df = pd.read_sql(query, conn)


# ============================================================
# CHECK DATA
# ============================================================

if df.empty:

    st.warning("No sales data found.")

else:

    # ========================================================
    # 1. CITY-WISE REVENUE SCATTER CHART
    # ========================================================

    st.subheader("💰 City-wise Revenue")

    city_revenue = (
        df
        .groupby("City", as_index=False)
        .agg(
            Revenue=("Sale_Price", "sum"),
            Number_of_Sales=("Listing_ID", "count")
        )
    )

    fig_scatter = px.scatter(
        city_revenue,
        x="City",
        y="Revenue",
        size="Number_of_Sales",
        hover_name="City",
        hover_data=[
            "Revenue",
            "Number_of_Sales"
        ],
        title="City-wise Revenue",
        labels={
            "Revenue": "Total Revenue",
            "City": "City"
        }
    )

    st.plotly_chart(
        fig_scatter,
        use_container_width=True
    )


    # ========================================================
    # 2. CITY-WISE NUMBER OF SALES
    # ========================================================

    st.subheader("📊 Number of Sales by City")

    sales_by_city = (
        df
        .groupby("City")
        .size()
        .reset_index(name="Number_of_Sales")
        .sort_values(
            "Number_of_Sales",
            ascending=False
        )
    )

    fig_bar = px.bar(
        sales_by_city,
        x="City",
        y="Number_of_Sales",
        title="Number of Property Sales by City",
        text="Number_of_Sales"
    )

    st.plotly_chart(
        fig_bar,
        use_container_width=True
    )


    # ========================================================
    # 3. PROPERTY TYPE DISTRIBUTION
    # ========================================================

    st.subheader("🥧 Property Type Distribution")

    property_type = (
        df["Property_Type"]
        .value_counts()
        .reset_index()
    )

    property_type.columns = [
        "Property_Type",
        "Count"
    ]

    fig_pie = px.pie(
        property_type,
        names="Property_Type",
        values="Count",
        title="Property Type Distribution"
    )

    st.plotly_chart(
        fig_pie,
        use_container_width=True
    )


    # ========================================================
    # 4. MONTHLY SALES TREND
    # ========================================================

    st.subheader("📈 Monthly Sales Trend")

    df["Date_Sold"] = pd.to_datetime(
        df["Date_Sold"]
    )

    monthly_sales = (
        df
        .groupby(
            df["Date_Sold"].dt.to_period("M")
        )
        .agg(
            Number_of_Sales=("Listing_ID", "count"),
            Total_Sales=("Sale_Price", "sum")
        )
        .reset_index()
    )

    monthly_sales["Date_Sold"] = (
        monthly_sales["Date_Sold"]
        .astype(str)
    )

    fig_line = px.line(
        monthly_sales,
        x="Date_Sold",
        y="Total_Sales",
        markers=True,
        title="Monthly Total Revenue"
    )

    st.plotly_chart(
        fig_line,
        use_container_width=True
    )


# ============================================================
# CLOSE CONNECTION
# ============================================================

conn.close()