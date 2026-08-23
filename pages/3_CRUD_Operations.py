import streamlit as st
import mysql.connector
import pandas as pd
from datetime import date


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="CRUD Operations - BrickView",
    page_icon="🛠️",
    layout="wide"
)


# ============================================================
# PAGE TITLE
# ============================================================

st.title("🛠️ CRUD Operations")
st.write("Create, Read, Update and Delete database records")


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

cursor = conn.cursor(dictionary=True)

# Create a dictionary cursor so columns can be accessed by name
cursor = conn.cursor(dictionary=True)

# ============================================================
# TABLE SELECTION
# ============================================================

tables = [
    "agents",
    "buyers",
    "listings",
    "property_attributes",
    "sales"
]

selected_table = st.selectbox(
    "Select Table",
    tables
)


# ============================================================
# GET TABLE COLUMNS
# ============================================================

cursor.execute(f"""
    SELECT
        COLUMN_NAME,
        DATA_TYPE,
        COLUMN_KEY,
        IS_NULLABLE
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_SCHEMA = 'brickview'
    AND TABLE_NAME = '{selected_table}'
    ORDER BY ORDINAL_POSITION
""")

columns_info = cursor.fetchall()


# Column names
columns = [
    col["COLUMN_NAME"]
    for col in columns_info
]

# Primary key
primary_keys = [
    col["COLUMN_NAME"]
    for col in columns_info
    if col["COLUMN_KEY"] == "PRI"
]

primary_key = primary_keys[0] if primary_keys else None


# ============================================================
# TABS
# ============================================================

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "📋 View Records",
        "➕ Add Record",
        "✏️ Update Record",
        "🗑️ Delete Record"
    ]
)


# ============================================================
# 1. READ / VIEW RECORDS
# ============================================================

with tab1:

    st.subheader(f"📋 {selected_table} Records")

    cursor.execute(
        f"SELECT * FROM `{selected_table}`"
    )

    records = cursor.fetchall()

    if records:

        df = pd.DataFrame(records)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.write(
            f"Total Records: **{len(df)}**"
        )

    else:

        st.info("No records found.")


# ============================================================
# FUNCTION TO CREATE INPUT
# ============================================================

def create_input(column_info, default_value=None):

    column_name = column_info["COLUMN_NAME"]
    data_type = column_info["DATA_TYPE"]
    nullable = column_info["IS_NULLABLE"]

    label = column_name.replace("_", " ").title()

    # --------------------------------------------------------
    # INTEGER
    # --------------------------------------------------------

    if data_type in ["int", "bigint", "smallint", "mediumint"]:

        value = st.number_input(
            label,
            value=int(default_value)
            if default_value is not None
            else 0,
            step=1
        )

        return value


    # --------------------------------------------------------
    # DECIMAL / FLOAT
    # --------------------------------------------------------

    elif data_type in [
        "decimal",
        "float",
        "double"
    ]:

        value = st.number_input(
            label,
            value=float(default_value)
            if default_value is not None
            else 0.0
        )

        return value


    # --------------------------------------------------------
    # BOOLEAN / TINYINT
    # --------------------------------------------------------

    elif data_type == "tinyint":

        value = st.checkbox(
            label,
            value=bool(default_value)
            if default_value is not None
            else False
        )

        return 1 if value else 0


    # --------------------------------------------------------
    # DATE
    # --------------------------------------------------------

    elif data_type == "date":

        if default_value:

            if isinstance(default_value, str):

                default_value = date.fromisoformat(
                    str(default_value)
                )

            elif hasattr(default_value, "date"):

                default_value = default_value.date()

        else:

            default_value = date.today()

        value = st.date_input(
            label,
            value=default_value
        )

        return value


    # --------------------------------------------------------
    # DATETIME
    # --------------------------------------------------------

    elif data_type in [
        "datetime",
        "timestamp"
    ]:

        value = st.text_input(
            label,
            value=str(default_value)
            if default_value is not None
            else ""
        )

        return value


    # --------------------------------------------------------
    # TEXT / VARCHAR
    # --------------------------------------------------------

    else:

        value = st.text_input(
            label,
            value=str(default_value)
            if default_value is not None
            else ""
        )

        return value


# ============================================================
# 2. CREATE / ADD RECORD
# ============================================================

with tab2:

    st.subheader("➕ Add New Record")

    st.write(
        f"Adding record to **{selected_table}** table"
    )

    with st.form("add_record_form"):

        new_values = {}

        for column_info in columns_info:

            column_name = column_info["COLUMN_NAME"]

            new_values[column_name] = create_input(
                column_info
            )


        submitted = st.form_submit_button(
            "➕ Add Record"
        )


    if submitted:

        try:

            column_names = list(new_values.keys())

            values = list(new_values.values())

            placeholders = ", ".join(
                ["%s"] * len(values)
            )

            column_sql = ", ".join(
                [f"`{col}`" for col in column_names]
            )

            insert_query = f"""
                INSERT INTO `{selected_table}`
                ({column_sql})
                VALUES ({placeholders})
            """

            cursor.execute(
                insert_query,
                values
            )

            conn.commit()

            st.success(
                "Record added successfully! ✅"
            )

        except Exception as e:

            conn.rollback()

            st.error(
                f"Error while adding record: {e}"
            )


# ============================================================
# 3. UPDATE RECORD
# ============================================================

with tab3:

    st.subheader("✏️ Update Record")


    if primary_key is None:

        st.error(
            "No Primary Key found for this table."
        )

    else:

        st.write(
            f"Primary Key: **{primary_key}**"
        )

        # Get existing records
        cursor.execute(
            f"""
            SELECT *
            FROM `{selected_table}`
            ORDER BY `{primary_key}`
            """
        )

        existing_records = cursor.fetchall()


        if not existing_records:

            st.info(
                "No records available for update."
            )

        else:

            # Create dictionary for selection

            record_options = {}

            for record in existing_records:

                key_value = record[primary_key]

                record_options[
                    str(key_value)
                ] = record


            selected_key = st.selectbox(
                f"Select {primary_key}",
                list(record_options.keys())
            )


            selected_record = record_options[
                selected_key
            ]


            st.write("### Edit Record")


            with st.form("update_record_form"):

                updated_values = {}


                for column_info in columns_info:

                    column_name = column_info[
                        "COLUMN_NAME"
                    ]


                    # Primary key should not be changed

                    if column_name == primary_key:

                        st.text_input(
                            column_name.replace(
                                "_", " "
                            ).title(),
                            value=str(
                                selected_record[
                                    column_name
                                ]
                            ),
                            disabled=True
                        )

                        updated_values[
                            column_name
                        ] = selected_record[
                            column_name
                        ]

                    else:

                        updated_values[
                            column_name
                        ] = create_input(
                            column_info,
                            selected_record[
                                column_name
                            ]
                        )


                update_button = st.form_submit_button(
                    "💾 Update Record"
                )


            if update_button:

                try:

                    update_columns = [
                        col
                        for col in columns
                        if col != primary_key
                    ]


                    set_clause = ", ".join(
                        [
                            f"`{col}` = %s"
                            for col in update_columns
                        ]
                    )


                    update_values = [
                        updated_values[col]
                        for col in update_columns
                    ]


                    update_values.append(
                        selected_record[
                            primary_key
                        ]
                    )


                    update_query = f"""
                        UPDATE `{selected_table}`
                        SET {set_clause}
                        WHERE `{primary_key}` = %s
                    """


                    cursor.execute(
                        update_query,
                        update_values
                    )

                    conn.commit()

                    st.success(
                        "Record updated successfully! ✅"
                    )

                except Exception as e:

                    conn.rollback()

                    st.error(
                        f"Error while updating record: {e}"
                    )


# ============================================================
# 4. DELETE RECORD
# ============================================================

with tab4:

    st.subheader("🗑️ Delete Record")


    if primary_key is None:

        st.error(
            "No Primary Key found for this table."
        )

    else:

        cursor.execute(
            f"""
            SELECT *
            FROM `{selected_table}`
            ORDER BY `{primary_key}`
            """
        )

        delete_records = cursor.fetchall()


        if not delete_records:

            st.info(
                "No records available for deletion."
            )

        else:

            delete_options = [
                str(record[primary_key])
                for record in delete_records
            ]


            selected_delete = st.selectbox(
                f"Select {primary_key} to Delete",
                delete_options
            )


            st.warning(
                f"You are about to delete "
                f"{primary_key} = {selected_delete}"
            )


            confirm_delete = st.checkbox(
                "I confirm that I want to delete this record"
            )


            if st.button(
                "🗑️ Delete Record",
                type="primary"
            ):

                if not confirm_delete:

                    st.warning(
                        "Please confirm deletion first."
                    )

                else:

                    try:

                        delete_query = f"""
                            DELETE FROM `{selected_table}`
                            WHERE `{primary_key}` = %s
                        """

                        cursor.execute(
                            delete_query,
                            (selected_delete,)
                        )

                        conn.commit()

                        st.success(
                            "Record deleted successfully! ✅"
                        )

                    except Exception as e:

                        conn.rollback()

                        st.error(
                            f"Error while deleting record: {e}"
                        )


# ============================================================
# CLOSE CONNECTION
# ============================================================

cursor.close()
conn.close()