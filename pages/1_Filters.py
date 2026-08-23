import streamlit as st
import mysql.connector
import pandas as pd


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Filters - BrickView",
    page_icon="🔎",
    layout="wide"
)


# ============================================================
# MYSQL CONNECTION
# ============================================================

import streamlit as st
import mysql.connector
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv("MYSQL_HOST"),
    port=int(os.getenv("MYSQL_PORT")),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD"),
    database=os.getenv("MYSQL_DATABASE")
)


# ============================================================
# PAGE TITLE
# ============================================================

st.title("🔎 Filters Page")

st.write("Filter property listings using the options below.")

st.divider()


# ============================================================
# CITY
# ============================================================

cursor = conn.cursor()

cursor.execute("""
    SELECT DISTINCT City
    FROM listings
    WHERE City IS NOT NULL
    ORDER BY City
""")

cities = [row[0] for row in cursor.fetchall()]

selected_city = st.multiselect(
    "City",
    cities
)


# ============================================================
# PROPERTY TYPE
# ============================================================

cursor.execute("""
    SELECT DISTINCT Property_Type
    FROM listings
    WHERE Property_Type IS NOT NULL
    ORDER BY Property_Type
""")

property_types = [row[0] for row in cursor.fetchall()]

selected_property_type = st.selectbox(
    "Property Type",
    ["All"] + property_types
)


# ============================================================
# PRICE RANGE
# ============================================================

cursor.execute("""
    SELECT MIN(Price), MAX(Price)
    FROM listings
    WHERE Price IS NOT NULL
""")

min_price, max_price = cursor.fetchone()

price_range = st.slider(
    "Price Range",
    min_value=float(min_price),
    max_value=float(max_price),
    value=(float(min_price), float(max_price))
)


# ============================================================
# AGENT
# ============================================================

cursor.execute("""
    SELECT Agent_ID, Name
    FROM agents
    ORDER BY Name
""")

agent_data = cursor.fetchall()

agent_options = {
    f"{name} ({agent_id})": agent_id
    for agent_id, name in agent_data
}

selected_agent = st.selectbox(
    "Agent",
    ["All"] + list(agent_options.keys())
)


# ============================================================
# DATE RANGE
# ============================================================

cursor.execute("""
    SELECT MIN(Date_Listed), MAX(Date_Listed)
    FROM listings
    WHERE Date_Listed IS NOT NULL
""")

min_date, max_date = cursor.fetchone()

date_range = st.date_input(
    "Date Range",
    value=(min_date, max_date)
)


# ============================================================
# APPLY FILTERS
# ============================================================

query = """
    SELECT
        Listing_ID,
        City,
        Property_Type,
        Price,
        Sqft,
        Date_Listed,
        Agent_ID,
        Latitude,
        Longitude
    FROM listings
    WHERE Price BETWEEN %s AND %s
"""

params = [
    price_range[0],
    price_range[1]
]


# City filter

if selected_city:

    placeholders = ",".join(["%s"] * len(selected_city))

    query += f"""
        AND City IN ({placeholders})
    """

    params.extend(selected_city)


# Property Type filter

if selected_property_type != "All":

    query += """
        AND Property_Type = %s
    """

    params.append(selected_property_type)


# Agent filter

if selected_agent != "All":

    query += """
        AND Agent_ID = %s
    """

    params.append(agent_options[selected_agent])


# Date filter

if len(date_range) == 2:

    query += """
        AND Date_Listed BETWEEN %s AND %s
    """

    params.extend([
        date_range[0],
        date_range[1]
    ])


# ============================================================
# EXECUTE QUERY
# ============================================================

df = pd.read_sql(
    query,
    conn,
    params=params
)


# ============================================================
# RESULTS
# ============================================================

st.divider()

st.subheader("📋 Filtered Listings")

st.write(f"Total Properties: **{len(df)}**")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)


# ============================================================
# CLOSE CONNECTION
# ============================================================

cursor.close()
conn.close()