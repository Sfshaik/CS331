#EXTRA CREDIT MENU INTERFACE - Sumaiya, Shreya, Vishwa
#Created in Streamlit (Python interface for UI/UX)
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="SmartHomeHub",
    layout="wide"
)

#Linking Database to Python Interface to display data
DB_PATH = Path(__file__).resolve().parent / "smarthomehub.db" 


def get_connection():
    # Open the database and turn on foreign key checks.
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


conn = get_connection()


def show_table(sql, params=()):
    # Run a SELECT query and show the results in a table.
    try:
        df = pd.read_sql_query(sql, conn, params=params)

        if len(df) == 0:
            st.info("No records found.")
        else:
            st.dataframe(df, use_container_width=True, hide_index=True)

        return df

    except sqlite3.Error as error:
        st.error("Database error: " + str(error))
        return None


def run_sql(sql, params=()):
    # Run an INSERT, UPDATE, or DELETE query.
    try:
        cursor = conn.execute(sql, params)
        conn.commit()

        if cursor.rowcount == 0:
            st.warning("No matching record was found or changed.")
        else:
            st.success("Operation completed successfully!")

        st.rerun()

    except sqlite3.Error as error:
        conn.rollback()
        st.error("Database error: " + str(error))


def add_form(title, fields, sql):
    # Make a form using the field names passed into this function.
    with st.form(title):
        values = []

        for i, field in enumerate(fields):
            value = st.text_input(field, key=f"{title}_{i}")
            values.append(value)

        submitted = st.form_submit_button("Submit")

        if submitted:
            empty_field = False

            for value in values:
                if value.strip() == "":
                    empty_field = True

            if empty_field:
                st.warning("Please fill in all fields.")
            else:
                run_sql(sql, values)


def dashboard():

    st.title("SmartHomeHub Dashboard")

    st.divider()

    try:
        customers = pd.read_sql_query(
            "SELECT COUNT(*) AS total FROM CUSTOMER",
            conn
        ).iloc[0, 0]

        devices = pd.read_sql_query(
            "SELECT COUNT(*) AS total FROM DEVICE",
            conn
        ).iloc[0, 0]

        hubs = pd.read_sql_query(
            "SELECT COUNT(*) AS total FROM HUB",
            conn
        ).iloc[0, 0]

        events = pd.read_sql_query(
            "SELECT COUNT(*) AS total FROM EVENT",
            conn
        ).iloc[0, 0]

        online = pd.read_sql_query(
            """
            SELECT COUNT(*) AS total
            FROM DEVICE
            WHERE LOWER(STATUS) = 'online'
            """,
            conn
        ).iloc[0, 0]

        offline = pd.read_sql_query(
            """
            SELECT COUNT(*) AS total
            FROM DEVICE
            WHERE LOWER(STATUS) = 'offline'
            """,
            conn
        ).iloc[0, 0]

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Customers", customers)
        c2.metric("Devices", devices)
        c3.metric("Hubs", hubs)
        c4.metric("Events", events)

        st.divider()

        left, right = st.columns(2)

        with left:
            st.subheader("Device Status")

            status_data = pd.DataFrame({
                "Status": ["Online", "Offline"],
                "Devices": [online, offline]
            })

            st.bar_chart(
                status_data.set_index("Status"),
                color="#B69AE0"
            )

        with right:
            st.subheader("Devices by Category")

            category_data = pd.read_sql_query(
                """
                SELECT CATEGORY, COUNT(*) AS TOTAL
                FROM DEVICE
                GROUP BY CATEGORY
                """,
                conn
            )

            if not category_data.empty:
                st.bar_chart(
                    category_data.set_index("CATEGORY"),
                    color="#FFE0A0"
                )

        st.divider()
        st.subheader("Recent Events")

        show_table("""
            SELECT E.EID, E.TIMESTAMP,
                   E.DESCRIPTION, E.DID
            FROM EVENT E
            ORDER BY E.TIMESTAMP DESC
            LIMIT 5
        """)

    except sqlite3.Error as e:
        st.error(f"Could not load dashboard: {e}")



def device_page():

    st.title("Device & Event Management")

    tabs = st.tabs([
        "View Devices",
        "Add Device",
        "Update Device",
        "Delete Device",
        "Event History"
    ])

    # Show all devices
    with tabs[0]:

        st.subheader("All Devices")

        show_table("""
            SELECT D.DID, D.DEVNAME, D.CATEGORY,
                   D.STATUS, D.HID, H.LOCATION
            FROM DEVICE D
            LEFT JOIN HUB H ON D.HID = H.HID
            ORDER BY D.DID
        """)

        st.subheader("Search Devices")

        did = st.text_input("Enter Device ID", key="search_device")

        if did.strip():
            show_table(
                """
                SELECT *
                FROM DEVICE
                WHERE DID = ?
                """,
                (did.strip(),)
            )

        category = st.text_input(
            "Filter by Category",
            key="filter_category"
        )

        if category.strip():
            show_table(
                """
                SELECT *
                FROM DEVICE
                WHERE CATEGORY LIKE ?
                """,
                (f"%{category.strip()}%",)
            )

        status = st.selectbox(
            "Filter by Status",
            ["All", "Online", "Offline"]
        )

        if status != "All":
            show_table(
                """
                SELECT *
                FROM DEVICE
                WHERE LOWER(STATUS) = LOWER(?)
                """,
                (status,)
            )

    # Add a device
    with tabs[1]:

        st.subheader("Add a New Device")

        add_form(
            "Add Device",
            [
                "Device ID",
                "Status",
                "Category",
                "Device Name",
                "Hub ID"
            ],
            """
            INSERT INTO DEVICE
            (DID, STATUS, CATEGORY, DEVNAME, HID)
            VALUES (?, ?, ?, ?, ?)
            """
        )

    # Update a device
    with tabs[2]:

        st.subheader("Update Device Information")

        with st.form("Update Device"):

            did = st.text_input("Device ID")
            name = st.text_input("New Device Name")
            category = st.text_input("New Category")

            status = st.selectbox(
                "New Status",
                ["Online", "Offline"]
            )

            submitted = st.form_submit_button("Update Device")

            if submitted:

                if not did.strip():
                    st.warning("Enter a Device ID.")
                else:
                    run_sql(
                        """
                        UPDATE DEVICE
                        SET DEVNAME=?, CATEGORY=?, STATUS=?
                        WHERE DID=?
                        """,
                        (name, category, status, did)
                    )

    # Delete a device
    with tabs[3]:

        st.subheader("Delete Device")

        with st.form("Delete Device"):

            did = st.text_input("Device ID to Delete")

            submitted = st.form_submit_button("Delete Device")

            if submitted:

                if not did.strip():
                    st.warning("Enter a Device ID.")
                else:
                    run_sql(
                        "DELETE FROM DEVICE WHERE DID=?",
                        (did,)
                    )

    # Show device events
    with tabs[4]:

        st.subheader("Events Generated by Devices")

        show_table("""
            SELECT E.EID, E.TIMESTAMP, E.DESCRIPTION,
                   D.DID, D.DEVNAME, D.CATEGORY
            FROM EVENT E
            JOIN DEVICE D ON E.DID = D.DID
            ORDER BY E.TIMESTAMP DESC
        """)

        st.subheader("Search Events by Device")

        event_did = st.text_input(
            "Enter Device ID",
            key="event_device_search"
        )

        if event_did.strip():

            show_table(
                """
                SELECT E.EID, E.TIMESTAMP, E.DESCRIPTION,
                       E.DID, D.DEVNAME
                FROM EVENT E
                JOIN DEVICE D ON E.DID = D.DID
                WHERE E.DID = ?
                ORDER BY E.TIMESTAMP DESC
                """,
                (event_did.strip(),)
            )



def rule_page():

    st.title("Rule & Automation Management")

    tabs = st.tabs([
        "View Rules",
        "Add Rule",
        "Update Rule",
        "Delete Rule",
        "Triggers",
        "Actions",
        "Rules by Customer"
    ])

    # Show all rules
    with tabs[0]:

        st.subheader("All Automation Rules")

        show_table("""
            SELECT R.RID, R.RNAME, R.HID, H.LOCATION
            FROM RULE R
            LEFT JOIN HUB H ON R.HID = H.HID
            ORDER BY R.RID
        """)

        st.subheader("Search Rules by Hub")

        hid = st.text_input("Enter Hub ID", key="rule_hub_search")

        if hid.strip():

            show_table(
                """
                SELECT *
                FROM RULE
                WHERE HID = ?
                """,
                (hid.strip(),)
            )

    # Add a rule
    with tabs[1]:

        add_form(
            "Add Rule",
            ["Rule ID", "Rule Name", "Hub ID"],
            """
            INSERT INTO RULE (RID, RNAME, HID)
            VALUES (?, ?, ?)
            """
        )

    # Update a rule
    with tabs[2]:

        with st.form("Update Rule"):

            rid = st.text_input("Rule ID")
            name = st.text_input("New Rule Name")
            hid = st.text_input("New Hub ID")

            submitted = st.form_submit_button("Update Rule")

            if submitted:

                if not rid.strip():
                    st.warning("Enter a Rule ID.")
                else:
                    run_sql(
                        """
                        UPDATE RULE
                        SET RNAME=?, HID=?
                        WHERE RID=?
                        """,
                        (name, hid, rid)
                    )

    # Delete a rule
    with tabs[3]:

        with st.form("Delete Rule"):

            rid = st.text_input("Rule ID to Delete")

            submitted = st.form_submit_button("Delete Rule")

            if submitted:

                if not rid.strip():
                    st.warning("Enter a Rule ID.")
                else:
                    run_sql(
                        "DELETE FROM RULE WHERE RID=?",
                        (rid,)
                    )

    # Work with triggers
    with tabs[4]:

        st.subheader("All Triggers")

        show_table("""
            SELECT T.TID, T.CONDITION, T.DID, D.DEVNAME
            FROM "TRIGGER" T
            LEFT JOIN DEVICE D ON T.DID = D.DID
        """)

        st.divider()
        st.subheader("Add Trigger")

        add_form(
            "Add Trigger",
            ["Trigger ID", "Condition", "Device ID"],
            """
            INSERT INTO "TRIGGER"
            (TID, CONDITION, DID)
            VALUES (?, ?, ?)
            """
        )

        st.divider()
        st.subheader("Update Trigger")

        with st.form("Update Trigger"):

            tid = st.text_input("Trigger ID")
            condition = st.text_input("New Condition")
            did = st.text_input("New Device ID")

            submitted = st.form_submit_button("Update Trigger")

            if submitted:

                if not tid.strip():
                    st.warning("Enter a Trigger ID.")
                else:
                    run_sql(
                        """
                        UPDATE "TRIGGER"
                        SET CONDITION=?, DID=?
                        WHERE TID=?
                        """,
                        (condition, did, tid)
                    )

        st.divider()
        st.subheader("Connect Trigger to Rule")

        add_form(
            "Link Trigger to Rule",
            ["Trigger ID", "Rule ID"],
            """
            INSERT INTO IS_ACTIVATED_BY (TID, RID)
            VALUES (?, ?)
            """
        )

        st.subheader("Trigger-to-Rule Relationships")

        show_table("""
            SELECT T.TID, T.CONDITION, R.RID, R.RNAME
            FROM IS_ACTIVATED_BY I
            JOIN "TRIGGER" T ON I.TID = T.TID
            JOIN RULE R ON I.RID = R.RID
        """)

        st.subheader("Remove Trigger Relationship")

        with st.form("Remove Trigger Relationship"):

            tid = st.text_input("Trigger ID", key="unlink_tid")
            rid = st.text_input("Rule ID", key="unlink_rid")

            submitted = st.form_submit_button("Unlink Trigger")

            if submitted:

                run_sql(
                    """
                    DELETE FROM IS_ACTIVATED_BY
                    WHERE TID=? AND RID=?
                    """,
                    (tid, rid)
                )

        st.subheader("Delete Trigger")

        with st.form("Delete Trigger"):

            tid = st.text_input(
                "Trigger ID to Delete",
                key="delete_tid"
            )

            submitted = st.form_submit_button("Delete Trigger")

            if submitted:

                run_sql(
                    'DELETE FROM "TRIGGER" WHERE TID=?',
                    (tid,)
                )

    # Work with actions
    with tabs[5]:

        st.subheader("All Actions")

        show_table("""
            SELECT A.AID, A.ACTIONTYPE, A.DID, D.DEVNAME
            FROM ACTION A
            LEFT JOIN DEVICE D ON A.DID = D.DID
        """)

        st.divider()
        st.subheader("Add Action")

        add_form(
            "Add Action",
            ["Action ID", "Action Type", "Device ID"],
            """
            INSERT INTO ACTION (AID, ACTIONTYPE, DID)
            VALUES (?, ?, ?)
            """
        )

        st.divider()
        st.subheader("Update Action")

        with st.form("Update Action"):

            aid = st.text_input("Action ID")
            actiontype = st.text_input("New Action Type")
            did = st.text_input("New Device ID")

            submitted = st.form_submit_button("Update Action")

            if submitted:

                if not aid.strip():
                    st.warning("Enter an Action ID.")
                else:
                    run_sql(
                        """
                        UPDATE ACTION
                        SET ACTIONTYPE=?, DID=?
                        WHERE AID=?
                        """,
                        (actiontype, did, aid)
                    )

        st.divider()
        st.subheader("Connect Action to Rule")

        add_form(
            "Link Action to Rule",
            ["Action ID", "Rule ID"],
            """
            INSERT INTO EXECUTES (AID, RID)
            VALUES (?, ?)
            """
        )

        st.subheader("Action-to-Rule Relationships")

        show_table("""
            SELECT A.AID, A.ACTIONTYPE, R.RID, R.RNAME
            FROM EXECUTES X
            JOIN ACTION A ON X.AID = A.AID
            JOIN RULE R ON X.RID = R.RID
        """)

        st.subheader("Remove Action Relationship")

        with st.form("Remove Action Relationship"):

            aid = st.text_input("Action ID", key="unlink_aid")
            rid = st.text_input("Rule ID", key="unlink_action_rid")

            submitted = st.form_submit_button("Unlink Action")

            if submitted:

                run_sql(
                    """
                    DELETE FROM EXECUTES
                    WHERE AID=? AND RID=?
                    """,
                    (aid, rid)
                )

        st.subheader("Delete Action")

        with st.form("Delete Action"):

            aid = st.text_input(
                "Action ID to Delete",
                key="delete_aid"
            )

            submitted = st.form_submit_button("Delete Action")

            if submitted:

                run_sql(
                    "DELETE FROM ACTION WHERE AID=?",
                    (aid,)
                )

    # Show rules for each customer
    with tabs[6]:

        st.subheader("Rules Associated With Customers")

        show_table("""
            SELECT C.CID, C.NAME, R.RID, R.RNAME,
                   H.HID, H.LOCATION
            FROM CUSTOMER C
            JOIN HUB H ON C.CID = H.CID
            JOIN RULE R ON H.HID = R.HID
            ORDER BY C.CID
        """)

        cid = st.text_input(
            "Search by Customer ID",
            key="customer_rule_search"
        )

        if cid.strip():

            show_table(
                """
                SELECT C.CID, C.NAME, R.RID,
                       R.RNAME, H.HID
                FROM CUSTOMER C
                JOIN HUB H ON C.CID = H.CID
                JOIN RULE R ON H.HID = R.HID
                WHERE C.CID = ?
                """,
                (cid.strip(),)
            )


def customer_page():

    st.title("Customer Management")

    tabs = st.tabs([
        "View Customers",
        "Add Customer",
        "Update Customer",
        "Delete Customer",
        "Customer Status"
    ])

    # Show all customers
    with tabs[0]:

        st.subheader("All Customers")

        show_table("SELECT * FROM CUSTOMER")

        name = st.text_input(
            "Search Customer by Name",
            key="customer_name_search"
        )

        if name.strip():

            show_table(
                """
                SELECT *
                FROM CUSTOMER
                WHERE NAME LIKE ?
                """,
                (f"%{name.strip()}%",)
            )

    # Add a customer
    with tabs[1]:

        add_form(
            "Add Customer",
            ["Customer ID", "Name", "Address", "Email"],
            """
            INSERT INTO CUSTOMER
            (CID, NAME, ADDRESS, EMAIL)
            VALUES (?, ?, ?, ?)
            """
        )

    # Update a customer
    with tabs[2]:

        with st.form("Update Customer"):

            cid = st.text_input("Customer ID")
            name = st.text_input("New Name")
            address = st.text_input("New Address")
            email = st.text_input("New Email")

            submitted = st.form_submit_button("Update Customer")

            if submitted:

                if not cid.strip():
                    st.warning("Enter a Customer ID.")
                else:
                    run_sql(
                        """
                        UPDATE CUSTOMER
                        SET NAME=?, ADDRESS=?, EMAIL=?
                        WHERE CID=?
                        """,
                        (name, address, email, cid)
                    )

    # Delete a customer
    with tabs[3]:

        with st.form("Delete Customer"):

            cid = st.text_input("Customer ID to Delete")

            submitted = st.form_submit_button("Delete Customer")

            if submitted:

                if not cid.strip():
                    st.warning("Enter a Customer ID.")
                else:
                    run_sql(
                        "DELETE FROM CUSTOMER WHERE CID=?",
                        (cid,)
                    )

    # Show customer device status
    with tabs[4]:

        st.subheader("Customer Status Overview")

        st.write(
            "Customer status is summarized using the online "
            "and offline devices connected to their hubs."
        )

        show_table("""
            SELECT
                C.CID,
                C.NAME,
                COUNT(D.DID) AS TOTAL_DEVICES,
                SUM(
                    CASE
                        WHEN LOWER(D.STATUS) = 'online'
                        THEN 1 ELSE 0
                    END
                ) AS ONLINE_DEVICES,
                SUM(
                    CASE
                        WHEN LOWER(D.STATUS) = 'offline'
                        THEN 1 ELSE 0
                    END
                ) AS OFFLINE_DEVICES
            FROM CUSTOMER C
            LEFT JOIN HUB H ON C.CID = H.CID
            LEFT JOIN DEVICE D ON H.HID = D.HID
            GROUP BY C.CID, C.NAME
        """)

    st.divider()
    st.subheader("Customer Hub Information")

    show_table("""
        SELECT C.CID, C.NAME, H.HID, H.LOCATION,
               P.PNAME, P.COST
        FROM CUSTOMER C
        JOIN HUB H ON C.CID = H.CID
        JOIN PLAN P ON H.PID = P.PID
    """)


def subscription_page():

    st.title("Subscription Management")

    tabs = st.tabs([
        "Available Plans",
        "Customer Subscriptions",
        "Change Subscription"
    ])

    # Show available plans
    with tabs[0]:

        st.subheader("Available Subscription Plans")

        show_table("SELECT * FROM PLAN")

    # Show current subscriptions
    with tabs[1]:

        st.subheader("Current Customer Subscriptions")

        show_table("""
            SELECT C.CID, C.NAME, H.HID, H.LOCATION,
                   P.PID, P.PNAME, P.COST
            FROM CUSTOMER C
            JOIN HUB H ON C.CID = H.CID
            JOIN PLAN P ON H.PID = P.PID
            ORDER BY C.CID
        """)

    # Change a subscription
    with tabs[2]:

        st.subheader("Change a Hub's Subscription")

        with st.form("Change Subscription"):

            hid = st.text_input("Hub ID")
            pid = st.text_input("New Plan ID")

            submitted = st.form_submit_button("Change Plan")

            if submitted:

                if not hid.strip() or not pid.strip():
                    st.warning("Please enter both Hub ID and Plan ID.")
                else:
                    run_sql(
                        """
                        UPDATE HUB
                        SET PID=?
                        WHERE HID=?
                        """,
                        (pid, hid)
                    )


def report_page():

    st.title(" Reports & Analytics")

    tabs = st.tabs([
        "Events by Category/Month",
        "Average Readings",
        "Top 10 Devices",
        "Customer Costs",
        "Rules by Customer"
    ])

    # Report 1
    with tabs[0]:

        st.subheader(
            "Total Events per Device Category per Month"
        )

        df = show_table("""
            SELECT
                D.CATEGORY,
                strftime('%Y-%m', E.TIMESTAMP) AS MONTH,
                COUNT(E.EID) AS TOTAL_EVENTS
            FROM EVENT E
            JOIN DEVICE D ON E.DID = D.DID
            GROUP BY
                D.CATEGORY,
                strftime('%Y-%m', E.TIMESTAMP)
            ORDER BY MONTH, D.CATEGORY
        """)

        if df is not None and not df.empty:

            chart = df.pivot_table(
                index="MONTH",
                columns="CATEGORY",
                values="TOTAL_EVENTS",
                aggfunc="sum"
            ).fillna(0)

            st.subheader("Monthly Events Chart")
            st.bar_chart(chart)

    # Report 2
    with tabs[1]:

        st.subheader(
            "Average Number of Readings per Device"
        )

        show_table("""
            SELECT ROUND(AVG(READING_COUNT), 2)
                   AS AVG_READINGS_PER_DEVICE
            FROM (
                SELECT
                    D.DID,
                    COUNT(R.READID) AS READING_COUNT
                FROM DEVICE D
                LEFT JOIN READING R ON D.DID = R.DID
                GROUP BY D.DID
            )
        """)

        st.subheader("Readings for Each Device")

        show_table("""
            SELECT
                D.DID,
                D.DEVNAME,
                COUNT(R.READID) AS NUMBER_OF_READINGS
            FROM DEVICE D
            LEFT JOIN READING R ON D.DID = R.DID
            GROUP BY D.DID, D.DEVNAME
            ORDER BY NUMBER_OF_READINGS DESC
        """)

    # Report 3
    with tabs[2]:

        st.subheader(
            "Top 10 Devices Generating the Most Events"
        )

        df = show_table("""
            SELECT
                D.DID,
                D.DEVNAME,
                D.CATEGORY,
                COUNT(E.EID) AS TOTAL_EVENTS
            FROM DEVICE D
            LEFT JOIN EVENT E ON D.DID = E.DID
            GROUP BY D.DID, D.DEVNAME, D.CATEGORY
            ORDER BY TOTAL_EVENTS DESC
            LIMIT 10
        """)

        if df is not None and not df.empty:

            st.bar_chart(
                df.set_index("DEVNAME")["TOTAL_EVENTS"],
                color="#B69AE0"
            )

    # Report 4
    with tabs[3]:

        st.subheader(
            "Customers with the Highest Monthly Cost"
        )

        df = show_table("""
            SELECT
                C.CID,
                C.NAME,
                SUM(P.COST) AS MONTHLY_COST
            FROM CUSTOMER C
            JOIN HUB H ON C.CID = H.CID
            JOIN PLAN P ON H.PID = P.PID
            GROUP BY C.CID, C.NAME
            ORDER BY MONTHLY_COST DESC
        """)

        if df is not None and not df.empty:

            st.bar_chart(
                df.set_index("NAME")["MONTHLY_COST"],
                color="#FFE0A0"
            )

    # Report 5
    with tabs[4]:

        st.subheader(
            "Number of Automation Rules per Customer"
        )

        df = show_table("""
            SELECT
                C.CID,
                C.NAME,
                COUNT(DISTINCT R.RID) AS NUMBER_OF_RULES
            FROM CUSTOMER C
            LEFT JOIN HUB H ON C.CID = H.CID
            LEFT JOIN RULE R ON H.HID = R.HID
            GROUP BY C.CID, C.NAME
            ORDER BY NUMBER_OF_RULES DESC
        """)

        if df is not None and not df.empty:

            st.bar_chart(
                df.set_index("NAME")["NUMBER_OF_RULES"],
                color="#F5B8C9"
            )


st.sidebar.title("SmartHomeHub")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Device & Event Management",
        "Rule & Automation Management",
        "Customer & Subscription Management",
        "Reporting"
    ]
)

st.sidebar.divider()



if page == "Dashboard":

    dashboard()

elif page == "Device & Event Management":

    device_page()

elif page == "Rule & Automation Management":

    rule_page()

elif page == "Customer & Subscription Management":

    customer_page()
    subscription_page()

elif page == "Reporting":

    report_page()

#STREAMLIT UI
st.markdown("""
<style>
@import url(
'https://fonts.googleapis.com/css2?family=Quicksand:wght@400;500;600;700&display=swap'
);

.stApp {
    background-color: #FFF7F2;
    font-family: 'Quicksand', sans-serif;
}

html, body, [class*="css"], button, input {
    font-family: 'Quicksand', sans-serif !important;
}

[data-testid="stSidebar"] {
    background-color: #49345C;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}


h1, h2, h3 {
    color: #49345C;
    font-weight: 700;
}


div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 2px solid #EADFF5;
    padding: 20px;
    border-radius: 18px;
}


.stButton > button {
    background-color: #9274C8;
    color: white;
    border-radius: 14px;
    border: none;
    font-weight: 700;
    padding: 8px 20px;
}

.stButton > button:hover {
    background-color: #7454A8;
    color: white;
    border: none;
}


.stFormSubmitButton > button {
    background-color: #9274C8;
    color: white;
    border-radius: 12px;
    font-weight: 700;
}


.stTextInput input,
.stNumberInput input {
    border-radius: 10px;
}

.stSelectbox div[data-baseweb="select"] {
    border-radius: 10px;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
}

.stTabs [data-baseweb="tab"] {
    background-color: #F0E8F7;
    border-radius: 10px 10px 0 0;
    color: #49345C;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    background-color: #9274C8;
    color: white;
}

[data-testid="stDataFrame"] {
    border-radius: 14px;
}

hr {
    border-color: #EADFF5;
}

</style>
""", unsafe_allow_html=True)
