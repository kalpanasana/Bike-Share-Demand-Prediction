import streamlit as st
import pandas as pd
import pickle
import os
from src.database import init_db, verify_user, add_user, save_bike_data, get_db_bike_data
import src.visuals as vis

# Setup
st.set_page_config(page_title="EcoBike Intelligence", layout="wide", page_icon="🚲")
init_db()

# Styling
st.markdown("""<style>
    .stApp { background-color: #f8fafc; }
    .main-card { background: white; padding: 25px; border-radius: 15px; box-shadow: 0 4px 12px rgba(0,0,0,0.05); }
</style>""", unsafe_allow_html=True)

if 'auth' not in st.session_state: 
    st.session_state.auth = False

# --- 1. AUTHENTICATION ---
if not st.session_state.auth:
    _, col, _ = st.columns([1, 1.2, 1])
    with col:
        st.markdown('<div class="main-card">', unsafe_allow_html=True)
        st.title("🚲 EcoBike Portal")
        mode = st.radio("Choose Action", ["Login", "Register"], horizontal=True)
        u, p = st.text_input("Username"), st.text_input("Password", type="password")
        if mode == "Login":
            if st.button("Sign In", use_container_width=True):
                if verify_user(u, p):
                    st.session_state.auth, st.session_state.username = True, u
                    st.rerun()
                else: st.error("Invalid credentials")
        else:
            if st.button("Create Account", use_container_width=True):
                if add_user(u, p): st.success("Success! Now switch to Login.")
                else: st.error("User already exists!")
        st.markdown('</div>', unsafe_allow_html=True)

# --- 2. DASHBOARD ---
else:
    with open("models/random_forest.pkl", "rb") as f:
        model = pickle.load(f)

    st.sidebar.title(f"Welcome, {st.session_state.username}")
    menu = st.sidebar.radio("Navigation", ["Market Insights", "Data Explorer", "Demand Predictor"])
    
    if st.sidebar.button("Logout"):
        st.session_state.auth = False
        st.rerun()

    if menu == "Market Insights":
        st.title("📊 Advanced Analytics Dashboard")
        
        # --- PROFESSIONAL PROJECT SUMMARY ---
       # --- PROJECT ABSTRACT SECTION ---
        st.markdown("""
        <div class="main-card">
            <h2 style='color: #1e293b; text-align: center;'>🚲 Bike Sharing Demand Prediction</h2>
            <p style='color: #475569; font-size: 1.1em; line-height: 1.6; text-align: center;'>
                "Making city travel <b>smarter</b>, <b>greener</b>, and more <b>reliable</b>."
            </p>
            <hr style='border: 0.5px solid #e2e8f0;'>
            <p style='color: #334155;'>
                By using <b>Machine Learning</b>, we've built a system that predicts exactly how 
                many bikes are needed at any given time. This helps city planners keep 
                the bike racks full and helps riders plan their trips safely.
            </p>
            <div style='display: flex; gap: 10px; margin-top: 20px;'>
                <div style='flex: 1; background: #f8fafc; padding: 10px; border-radius: 8px; border-top: 4px solid #3b82f6;'>
                    <b>📍 Smarter</b><br><small>Predicts peaks before they happen.</small>
                </div>
                <div style='flex: 1; background: #f8fafc; padding: 10px; border-radius: 8px; border-top: 4px solid #22c55e;'>
                    <b>🌿 Greener</b><br><small>Promotes carbon-free travel.</small>
                </div>
                <div style='flex: 1; background: #f8fafc; padding: 10px; border-radius: 8px; border-top: 4px solid #f59e0b;'>
                    <b>🛡️ Safer</b><br><small>Weather-aware safety alerts.</small>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.write("") 

        # Load Data once
        all_df = pd.read_csv("data/train.csv", sep='\t')
        if os.path.exists("data/guntur_2026.csv") and os.path.getsize("data/guntur_2026.csv") > 0:
            new_df = pd.read_csv("data/guntur_2026.csv")
            all_df = pd.concat([all_df, new_df], ignore_index=True)

        # Metrics
        m1, m2, m3 = st.columns(3)
        m1.metric("Total System Rides", f"{all_df['cnt'].sum():,}")
        m2.metric("CO2 Offset (kg)", f"{vis.get_co2_savings(all_df):,} 🌿")
        m3.metric("Avg Hourly Demand", f"{int(all_df['cnt'].mean())} bikes")

        # Charts - Row 1
        c1, c2 = st.columns(2)
        c1.plotly_chart(vis.get_yoy_trend(all_df), use_container_width=True, key="yoy_chart")
        c2.plotly_chart(vis.get_hourly_heatmap(all_df), use_container_width=True, key="hourly_chart")
        
        # Charts - Row 2
        st.subheader("👥 User Base Segmentation")
        c3, c4 = st.columns([1, 2]) 
        with c3:
            st.plotly_chart(vis.get_user_distribution(all_df), use_container_width=True, key="user_pie")
        with c4:
            st.plotly_chart(vis.get_humidity_vs_demand(all_df), use_container_width=True, key="humidity_line")

        # --- 4. TRAVELER’S SMART GUIDE ---
        st.divider()
        st.subheader("🚲 Traveler’s Guide: Tips for a Better Ride")
        st.info("Based on our 2026 Urban Mobility Study, we recommend the following for our riders:")
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.success("#### 🕒 Planning Your Trip")
            st.markdown("""
            * **The 'Golden Hour' (10 AM - 3 PM):** Highest bike availability and lowest traffic stress.
            * **The Comfort Zone:** Aim for times when normalized temperatures are between **0.35 and 0.65**.
            * **Off-Peak Strategy:** Casual riders should target weekday mid-days to avoid commuter rushes.
            """)

        with col_b:
            st.error("#### 🛡️ Safety & Precautions")
            st.markdown("""
            * **Heat Alert:** When temperature index > **0.75**, limit trips to under 15 minutes and hydrate.
            * **Traction Warning:** Braking distance increases by **40%** in rain; reduce speed.
            * **Visibility:** High traffic during **5 PM - 7 PM**; ensure lights are active.
            """)

    elif menu == "Data Explorer":
        st.title("📂 Dataset Repository")
        t1, t2, t3 = st.tabs(["📈 Train Set", "🧪 Test Set", "➕ Add Manual Entry"])
        
        with t1: st.dataframe(pd.read_csv("data/train.csv", sep='\t').head(50))
        with t2: st.dataframe(pd.read_csv("data/test.csv", sep='\t').head(50))
        with t3:
            st.subheader("📝 Guntur 2026 Data Entry")
            with st.form("manual_entry_form"):
                f1, f2, f3 = st.columns(3)
                with f1:
                    s = st.selectbox("Season", [1, 2, 3, 4], format_func=lambda x: {1:"Spring", 2:"Summer", 3:"Fall", 4:"Winter"}[x])
                    y_val = st.selectbox("Year", ["2011", "2012", "2026"])
                    h = st.slider("Hour", 0, 23, 12) 
                with f2:
                    hol = st.radio("Holiday?", [0, 1], format_func=lambda x: "Yes" if x==1 else "No")
                    wd = st.selectbox("Weekday", [0, 1, 2, 3, 4, 5, 6], format_func=lambda x: ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"][x])
                    work = st.radio("Workday?", [1, 0], format_func=lambda x: "Yes" if x==1 else "No")
                    ws = st.selectbox("Weather", [1, 2, 3, 4], format_func=lambda x: {1:"Clear", 2:"Mist", 3:"Light Rain", 4:"Heavy Rain"}[x])
                with f3:
                    tmp = st.number_input("Normalized Temp", 0.0, 1.0, 0.5)
                    atmp = st.number_input("Normalized ATemp", 0.0, 1.0, 0.5)
                    hum = st.number_input("Normalized Humidity", 0.0, 1.0, 0.5)
                    wind = st.number_input("Normalized Wind", 0.0, 1.0, 0.1)
                
                cas = st.number_input("Casual User Count", min_value=0, value=0)
                reg = st.number_input("Registered User Count", min_value=0, value=0)
                total_cnt = st.number_input("Total Count (cnt)", min_value=0, value=0)
                submit_button = st.form_submit_button("📥 Save Record to Database", use_container_width=True)

            if submit_button:
                year_map = {"2011": 0, "2012": 1, "2026": 15}
                data_to_save = (s, year_map[y_val], h, hol, wd, work, ws, tmp, atmp, hum, wind, cas, reg, total_cnt)
                try:
                    save_bike_data(data_to_save)
                    st.balloons()
                    st.success("Saved successfully!")
                except Exception as e: st.error(f"Error: {e}")

    elif menu == "Demand Predictor":
        st.title("🚀 Smart Demand Predictor")
        with st.form("pred_form"):
            p1, p2 = st.columns(2)
            with p1:
                p_hr = st.slider("Select Hour", 0, 23, 12)
                p_tmp = st.slider("Temperature", 0.0, 1.0, 0.5)
                p_hum = st.slider("Humidity", 0.0, 1.0, 0.5)
            with p2:
                p_seas = st.selectbox("Season", [1,2,3,4])
                p_work = st.radio("Working Day?", [1,0])
                p_mnth = st.selectbox("Month", range(1,13), index=2)
            
            if st.form_submit_button("Run Prediction", use_container_width=True):
                feats = [[p_seas, 1, p_mnth, p_hr, 0, 1, p_work, 1, p_tmp, p_tmp, p_hum, 0.1]]
                pred = int(model.predict(feats)[0])
                st.balloons()
                st.markdown(f"### Predicted Demand: **{pred} Bikes**")