import streamlit as st
import mysql.connector
import pandas as pd


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="SQL Queries - BrickView",
    page_icon="🔍",
    layout="wide"
)


# ============================================================
# PAGE TITLE
# ============================================================

st.title("🔍 SQL Queries Display Page")
st.write("Select a question to view its SQL query and output.")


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
# SQL QUERIES
# ============================================================

queries = {
    'What is the average listing price by city?': """\
SELECT city, AVG(Price) AS Avg_Price
    FROM listings
    GROUP BY city
""",

    'What is the average price per square foot by property type?': """\
SELECT Property_Type, AVG(Price / Sqft) AS Avg_Price_Per_Sqft
    FROM listings
    GROUP BY Property_Type
""",

    'How does furnishing status impact property prices?': """\
SELECT pa.furnishing_status,
           AVG(l.Price) AS Avg_Price
    FROM property_attributes AS pa
    JOIN listings AS l
        ON pa.listing_id = l.Listing_ID
    GROUP BY pa.furnishing_status
    ORDER BY AVG(l.Price) DESC
""",

    'Do properties closer to metro stations command higher prices?': """\
SELECT pa.metro_distance_km as metro_Dis, AVG(l.Price) as Avg_Price from 
        property_attributes AS pa JOIN listings AS l on 
    pa.listing_ID = l.Listing_id
        GROUP BY pa.metro_distance_km
        ORDER BY AVG(l.Price) DESC
""",

    'Are rented properties priced differently from non-rented ones?': """\
SELECT 
        pa.is_rented,
        AVG(l.Price) AS Avg_Price
    FROM property_attributes AS pa
    JOIN listings AS l
        ON pa.listing_id = l.Listing_ID
    GROUP BY pa.is_rented
""",

    'How do bedrooms and bathrooms affect pricing?': """\
SELECT 
        pa.bedrooms,
        pa.bathrooms,
        AVG(l.Price) AS Avg_Price
    FROM property_attributes AS pa
    JOIN listings AS l
        ON pa.listing_id = l.Listing_ID
    GROUP BY pa.bedrooms, pa.bathrooms
    ORDER BY pa.bedrooms, pa.bathrooms
""",

    'Do properties with parking and power backup sell at higher prices?': """\
SELECT 
        pa.parking_available,
        pa.power_backup,
        AVG(l.Price) AS Avg_Price
    FROM property_attributes AS pa
    JOIN listings AS l
        ON pa.listing_id = l.Listing_ID
    GROUP BY pa.parking_available, pa.power_backup
    ORDER BY Avg_Price DESC
""",

    'How does year built influence listing price?': """\
SELECT 
        pa.year_built,
        AVG(l.Price) AS Avg_Price
    FROM property_attributes AS pa
    JOIN listings AS l
        ON pa.listing_id = l.Listing_ID
    GROUP BY pa.year_built
    ORDER BY pa.year_built
""",

    'Which cities have the highest average property prices?': """\
SELECT city, AVG(Price) AS Avg_Price
    FROM listings
    GROUP BY city
    ORDER BY AVG(Price) DESC
""",

    'How are properties distributed across price buckets?': """\
SELECT
        CASE
            WHEN Price < 1000000 THEN 'Below 10 Lakh'
            WHEN Price < 2000000 THEN '10 - 20 Lakh'
            WHEN Price < 3000000 THEN '20 - 30 Lakh'
            WHEN Price < 4000000 THEN '30 - 40 Lakh'
            ELSE '40 Lakh+'
        END AS Price_Bucket,
        COUNT(*) AS Property_Count
    FROM listings
    GROUP BY Price_Bucket
    ORDER BY MIN(Price)
""",

    'What is the average days on market by city?': """\
SELECT 
        l.City,
        AVG(s.Days_on_Market) AS Avg_Days_on_Market
    FROM listings AS l
    JOIN sales AS s
        ON l.Listing_ID = s.Listing_ID
    GROUP BY l.City
    ORDER BY Avg_Days_on_Market DESC
""",

    'Which property types sell the fastest?': """\
SELECT 
        l.Property_Type,
        AVG(s.Days_on_Market) AS Avg_Days_on_Market
    FROM listings AS l
    JOIN sales AS s
        ON l.Listing_ID = s.Listing_ID
    GROUP BY l.Property_Type
    ORDER BY Avg_Days_on_Market ASC
""",

    'What percentage of properties are sold above listing price?': """\
SELECT 
        COUNT(CASE WHEN s.Sale_Price > l.Price THEN 1 END) * 100.0
        / COUNT(*) AS Percentage_Above_Listing_Price
    FROM listings AS l
    JOIN sales AS s
        ON l.Listing_ID = s.Listing_ID
""",

    'What is the sale-to-list price ratio by city?': """\
SELECT 
        l.City,
        AVG(s.Sale_Price / l.Price) * 100 AS Sale_to_List_Ratio
    FROM listings AS l
    JOIN sales AS s
        ON l.Listing_ID = s.Listing_ID
    GROUP BY l.City
    ORDER BY Sale_to_List_Ratio DESC
""",

    'Which listings took more than 90 days to sell?': """\
SELECT 
        l.Listing_ID,
        l.City,
        l.Property_Type,
        s.Days_on_Market
    FROM listings AS l
    JOIN sales AS s
        ON l.Listing_ID = s.Listing_ID
    WHERE s.Days_on_Market > 90
    ORDER BY s.Days_on_Market DESC
""",

    'How does metro distance affect time on market?': """\
SELECT 
        pa.metro_distance_km,
        AVG(s.Days_on_Market) AS Avg_Days_on_Market
    FROM property_attributes AS pa
    JOIN sales AS s
        ON pa.listing_id = s.Listing_ID
    GROUP BY pa.metro_distance_km
    ORDER BY pa.metro_distance_km
""",

    'What is the monthly sales trend?': """\
SELECT 
        YEAR(Date_Sold) AS Sale_Year,
        MONTH(Date_Sold) AS Sale_Month,
        COUNT(*) AS Total_Sales
    FROM sales
    GROUP BY YEAR(Date_Sold), MONTH(Date_Sold)
    ORDER BY Sale_Year, Sale_Month
""",

    'Which properties are currently unsold?': """\
SELECT 
        l.Listing_ID,
        l.City,
        l.Property_Type,
        l.Price
    FROM listings AS l
    LEFT JOIN sales AS s
        ON l.Listing_ID = s.Listing_ID
    WHERE s.Listing_ID IS NULL
    ORDER BY l.City
""",

    'Which agents have closed the most sales?': """\
SELECT 
        a.Agent_ID,
        a.Name,
        COUNT(s.Listing_ID) AS Total_Sales
    FROM agents AS a
    JOIN listings AS l
        ON a.Agent_ID = l.Agent_ID
    JOIN sales AS s
        ON l.Listing_ID = s.Listing_ID
    GROUP BY a.Agent_ID, a.Name
    ORDER BY Total_Sales DESC
""",

    'Who are the top agents by total sales revenue?': """\
SELECT 
        a.Agent_ID,
        a.Name,
        SUM(s.Sale_Price) AS Total_Sales_Revenue
    FROM agents AS a
    JOIN listings AS l
        ON a.Agent_ID = l.Agent_ID
    JOIN sales AS s
        ON l.Listing_ID = s.Listing_ID
    GROUP BY a.Agent_ID, a.Name
    ORDER BY Total_Sales_Revenue DESC
""",

    'Which agents close deals fastest?': """\
SELECT 
        a.Agent_ID,
        a.Name,
        AVG(s.Days_on_Market) AS Avg_Days
    FROM agents AS a
    JOIN listings AS l
        ON a.Agent_ID = l.Agent_ID
    JOIN sales AS s
        ON l.Listing_ID = s.Listing_ID
    GROUP BY a.Agent_ID, a.Name
    ORDER BY Avg_Days ASC
""",

    'Does experience correlate with deals closed?': """\
SELECT 
        experience_years,
        deals_closed
    FROM agents
    ORDER BY experience_years DESC
""",

    'Do agents with higher ratings close deals faster?': """\
SELECT 
        a.Agent_ID,
        a.Name,
        a.rating,
        AVG(s.Days_on_Market) AS Avg_Days
    FROM agents AS a
    JOIN listings AS l
        ON a.Agent_ID = l.Agent_ID
    JOIN sales AS s
        ON l.Listing_ID = s.Listing_ID
    GROUP BY a.Agent_ID, a.Name, a.rating
    ORDER BY a.rating DESC, Avg_Days ASC
""",

    'What is the average commission earned by each agent?': """\
SELECT 
        a.Agent_ID,
        a.Name,
        AVG(s.Sale_Price * a.commission_rate / 100) AS Avg_Commission
    FROM agents AS a
    JOIN listings AS l
        ON a.Agent_ID = l.Agent_ID
    JOIN sales AS s
        ON l.Listing_ID = s.Listing_ID
    GROUP BY a.Agent_ID, a.Name
    ORDER BY Avg_Commission DESC
""",

    'Which agents currently have the most active listings?': """\
SELECT 
        a.Agent_ID,
        a.Name,
        COUNT(l.Listing_ID) AS Active_Listings
    FROM agents AS a
    JOIN listings AS l
        ON a.Agent_ID = l.Agent_ID
    LEFT JOIN sales AS s
        ON l.Listing_ID = s.Listing_ID
    WHERE s.Listing_ID IS NULL
    GROUP BY a.Agent_ID, a.Name
    ORDER BY Active_Listings DESC
""",

    'What percentage of buyers are investors vs end users?': """\
SELECT 
        Buyer_Type,
        COUNT(*) * 100.0 / (SELECT COUNT(*) FROM buyers) AS Percentage
    FROM buyers
    GROUP BY Buyer_Type
""",

    'Which cities have the highest loan uptake rate?': """\
SELECT 
        l.City,
        COUNT(CASE WHEN b.loan_taken = TRUE THEN 1 END) * 100.0
        / COUNT(*) AS Loan_Uptake_Rate
    FROM buyers AS b
    JOIN sales AS s
        ON b.sale_id = s.Listing_ID
    JOIN listings AS l
        ON s.Listing_ID = l.Listing_ID
    GROUP BY l.City
    ORDER BY Loan_Uptake_Rate DESC
""",

    'What is the average loan amount by buyer type?': """\
SELECT 
        buyer_type,
        AVG(loan_amount) AS Avg_Loan_Amount
    FROM buyers
    GROUP BY buyer_type
    ORDER BY Avg_Loan_Amount DESC
""",

    'Which payment mode is most commonly used?': """\
SELECT 
        payment_mode,
        COUNT(*) AS Total_Users
    FROM buyers
    GROUP BY payment_mode
    ORDER BY Total_Users DESC
""",

    'Do loan-backed purchases take longer to close?': """\
SELECT 
        b.loan_taken,
        AVG(s.Days_on_Market) AS Avg_Days_on_Market
    FROM buyers AS b
    JOIN sales AS s
        ON b.sale_id = s.Listing_ID
    GROUP BY b.loan_taken
    ORDER BY Avg_Days_on_Market DESC
""",

}


# ============================================================
# QUESTION DROPDOWN
# ============================================================

selected_question = st.selectbox(
    "Select Question",
    list(queries.keys())
)


# ============================================================
# SELECTED QUESTION
# ============================================================

st.subheader("Question")
st.write(selected_question)


# ============================================================
# SQL QUERY
# ============================================================

selected_sql = queries[selected_question]

st.subheader("SQL Query")

st.code(
    selected_sql,
    language="sql"
)


# ============================================================
# QUERY OUTPUT
# ============================================================

st.subheader("Query Output")

try:

    result_df = pd.read_sql(
        selected_sql,
        conn
    )

    if result_df.empty:

        st.info("No records found.")

    else:

        st.dataframe(
            result_df,
            use_container_width=True,
            hide_index=True
        )

except Exception as e:

    st.error(
        f"Error executing query: {e}"
    )


# ============================================================
# CLOSE CONNECTION
# ============================================================

conn.close()