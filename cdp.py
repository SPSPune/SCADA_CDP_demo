'''import streamlit as st
import pandas as pd
import psycopg2
from sqlalchemy import create_engine
from datetime import datetime
import numpy as np
import socket
import qrcode
from PIL import Image
import io

# ------------------------
# Streamlit SCADA Dashboard
# ------------------------

# --- INIT BUTTONS ---
if 'run_analysis' not in st.session_state:
    st.session_state.run_analysis = False

start = st.button("▶️ Start Analysis")
stop = st.button("⏹️ Stop Analysis")

if start:
    st.session_state.run_analysis = True
if stop:
    st.session_state.run_analysis = False

# --- HEADER ---
st.title("🌊 Continuous Distillation SCADA Dashboard")

# --- DATABASE & TABLE SELECTION ---
st.sidebar.subheader("🔌 Connect to Database")
db_name = st.sidebar.text_input("Database Name", value="SCADA DATA analysis_continuous plant")
table_name = st.sidebar.text_input("SCADA Table Name", value="scada_distillation_data")

# --- CONNECTION CONFIG ---
DB_CONFIG = {
    "host": "localhost",
    "dbname": db_name,
    "user": "postgres",
    "password": "admin",
    "port": 5432
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

# --- LOAD RAW DATA ---
def load_data(table):
    conn = get_connection()
    query = f"""
    SELECT * FROM {table}
    WHERE timestamp >= NOW() - interval '30 minutes';
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

# --- CLEANING LOGIC (IQR method) ---
def clean_data(df):
    if df.empty:
        return df

    df = df.dropna()
    numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns

    for col in numeric_cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        df = df[(df[col] >= lower_bound) & (df[col] <= upper_bound)]

    return df

# --- SAVE CLEANED DATA ---
def save_cleaned_data(df):
    if not df.empty:
        engine = create_engine(f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['dbname']}")
        df.to_sql('scada_cleaned', engine, if_exists='append', index=False)

# --- ENGINEER THRESHOLD CONFIGURATION ---
st.sidebar.subheader("⚙️ Engineer Alert Thresholds")
engineer_thresholds = {
    "top_temperature": st.sidebar.number_input("Top Temperature Max (°C)", value=95.0),
    "bottom_temperature": st.sidebar.number_input("Bottom Temperature Max (°C)", value=120.0),
    "reflux_flowrate": st.sidebar.number_input("Reflux Flowrate Max (kg/h)", value=500.0),
    "feed_flowrate": st.sidebar.number_input("Feed Flowrate Max (kg/h)", value=400.0),
}

# --- MAIN LOGIC ---
if st.session_state.run_analysis:
    st.success("✅ Data analysis is running...")

    df = load_data(table_name)

    if df.empty:
        st.warning("⚠️ No data found in last 30 minutes.")
    else:
        st.write("Available columns in your data:")
        st.write(df.columns.tolist())

        df_clean = clean_data(df)
        save_cleaned_data(df_clean)

        if df_clean.empty:
            st.warning("🚫 All rows removed as outliers or nulls.")
        else:
            st.subheader("📊 Cleaned Data Preview")
            st.dataframe(df_clean.tail(10))

            st.subheader("📈 Select Parameters to Plot")
            plot_cols = st.multiselect(
                "Choose SCADA trends:",
                options=[col for col in df_clean.columns if col != 'timestamp'],
                default=['top_temperature', 'bottom_temperature']
            )

            if plot_cols:
                st.line_chart(df_clean.set_index('timestamp')[plot_cols])

            # --- ALERT SYSTEM ---
            for col, threshold in engineer_thresholds.items():
                if col in df_clean.columns:
                    if df_clean[col].max() > threshold:
                        st.error(f"⚠️ ALERT: {col.replace('_', ' ').title()} exceeded threshold ({threshold})!")

            st.markdown("""
            ---
            ⚠️ **Do not change these threshold values or filtering logic without approval from a plant engineer.**
            """)
else:
    st.warning("⏸️ Data analysis is paused. Click Start to begin.")'''
import streamlit as st
import pandas as pd
import psycopg2
from sqlalchemy import create_engine
from datetime import datetime
import numpy as np

# --- INIT BUTTONS ---
if 'run_analysis' not in st.session_state:
    st.session_state.run_analysis = False

start = st.button("▶️ Start Analysis")
stop = st.button("⏹️ Stop Analysis")

if start:
    st.session_state.run_analysis = True
if stop:
    st.session_state.run_analysis = False

# --- HEADER ---
st.title("🌊 Continuous Distillation SCADA Dashboard")

# --- DATABASE & TABLE SELECTION ---
st.sidebar.subheader("🔌 Connect to Database")
db_name = st.sidebar.text_input("Database Name", value="SCADA DATA analysis_continuous plant")
table_name = st.sidebar.text_input("SCADA Table Name", value="scada_distillation_data")

# --- CONNECTION CONFIG ---
DB_CONFIG = {
    "host": "localhost",
    "dbname": db_name,
    "user": "postgres",
    "password": "admin",
    "port": 5432
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

# --- LOAD RAW DATA ---
def load_data():
    conn = get_connection()
    query = f"""
    SELECT * FROM {table_name}
    WHERE timestamp >= NOW() - interval '30 minutes';
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

# --- CLEANING LOGIC (IQR method) ---
def clean_data(df):
    if df.empty:
        return df

    df = df.dropna()
    numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns

    for col in numeric_cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        df = df[(df[col] >= lower_bound) & (df[col] <= upper_bound)]

    return df

# --- SAVE CLEANED DATA ---
def save_cleaned_data(df):
    if not df.empty:
        engine = create_engine(f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['dbname']}")
        df.to_sql('scada_cleaned', engine, if_exists='append', index=False)

# --- ENGINEER THRESHOLD CONFIGURATION ---
st.sidebar.subheader("⚙️ Engineer Alert Thresholds")

engineer_thresholds = {
    "top_temperature": st.sidebar.number_input("Top Temperature Max (°C)", value=95.0),
    "bottom_temperature": st.sidebar.number_input("Bottom Temperature Max (°C)", value=120.0),
    "reflux_flowrate": st.sidebar.number_input("Reflux Flowrate Max (kg/h)", value=500.0),
    "feed_flowrate": st.sidebar.number_input("Feed Flowrate Max (kg/h)", value=400.0),
}

# --- MAIN LOGIC ---
if st.session_state.run_analysis:
    st.success("✅ Data analysis is running...")

    df = load_data()
    if df.empty:
        st.warning("⚠️ No data found in last 30 minutes.")
    else:
        df_clean = clean_data(df)
        save_cleaned_data(df_clean)

        with st.expander("📂 Show Cleaned Data (Last 10 Rows)"):
            st.dataframe(df_clean.tail(10))

        st.subheader("📈 Select Parameters to Plot")
        plot_cols = st.multiselect(
            "Choose SCADA trends:",
            options=[col for col in df_clean.columns if col != 'timestamp'],
            default=['top_temperature', 'bottom_temperature']
        )

        if plot_cols:
            st.line_chart(df_clean.set_index('timestamp')[plot_cols])

        # --- ALERT SYSTEM ---
        with st.expander("🚨 Alerts and Threshold Breaches"):
            for col, threshold in engineer_thresholds.items():
                if col in df_clean.columns:
                    max_val = df_clean[col].max()
                    if max_val > threshold:
                        st.error(f"⚠️ ALERT: {col.replace('_', ' ').title()} exceeded threshold ({threshold}). Max observed: {max_val:.2f}")
                    else:
                        st.success(f"✅ {col.replace('_', ' ').title()} within threshold. Max observed: {max_val:.2f}")

        with st.expander("🧠 Data Summary Stats"):
            st.dataframe(df_clean.describe())

else:
    st.warning("⏸️ Data analysis is paused. Click Start to begin.")

# --- FINAL NOTE TO OPERATOR ---
st.markdown("""
---
⚠️ **Do not change alert thresholds or filtering logic without approval from plant engineer.**
""")


# ------------------------
# QR Code for Mobile Access
# ------------------------


import socket

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))  # no internet needed
        IP = s.getsockname()[0]
    except Exception:
        IP = "127.0.0.1"
    finally:
        s.close()
    return IP

# This IP will be used to show correct link and QR
local_ip = get_local_ip()
port = 8501
url = f"http://{local_ip}:8501"


import qrcode
from PIL import Image
import io

def generate_qr_code(url):
    qr = qrcode.make(url)
    buf = io.BytesIO()
    qr.save(buf)
    buf.seek(0)
    return Image.open(buf)

st.title("📱 View This App on Your Phone")
st.write("Make sure your phone is on the same Wi-Fi network.")
st.write(f"Open this link on your phone: [**{url}**]({url})")

qr_img = generate_qr_code(url)
st.image(qr_img, caption="Scan this QR code", width=300)
