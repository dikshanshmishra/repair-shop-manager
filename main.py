import streamlit as st
import pandas as pd
from supabase import create_client

# --- 0. PAGE CONFIG (Must be the first line) ---
st.set_page_config(page_title="RepairOS", page_icon="🔧", layout="centered")

# --- CSS HACK: HIDE STREAMLIT BRANDING ---
hide_st_style = """
            <style>
            #MainMenu {visibility: hidden !important;}
            footer {visibility: hidden !important;}
            header {visibility: hidden !important;}
            div[data-testid="stToolbar"] {visibility: hidden !important;}
            </style>
            """
st.markdown(hide_st_style, unsafe_allow_html=True)

# --- 1. SETUP: CONNECT TO THE CLOUD ---
try:
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["key"]
    supabase = create_client(url, key)
except Exception as e:
    st.error(f"🚨 Connection failed: {e}")
    st.stop()

# --- 2. BACKEND FUNCTIONS ---
def fetch_jobs():
    response = supabase.table("jobs").select("*").order("id", desc=True).execute()
    return pd.DataFrame(response.data)

def create_job(name, device, issue, price, phone):
    data = {
        "customer_name": name, 
        "device": device, 
        "issue": issue, 
        "price": price, 
        "phone": phone,
        "status": "Pending"
    }
    supabase.table("jobs").insert(data).execute()

def update_status(job_id, new_status):
    supabase.table("jobs").update({"status": new_status}).eq("id", job_id).execute()

# --- 3. THE PROFESSIONAL UI ---

# HEADER
st.title("🔧 RepairOS")
st.caption("Professional Service Management System")

# TABS: This is the Mobile UX Game Changer. 
# It stops the user from scrolling endlessly.
tab1, tab2, tab3 = st.tabs(["➕ New Job", "📋 Dashboard", "📊 Analytics"])

# --- TAB 1: ENTRY (Clean & Focused) ---
with tab1:
    st.header("New Ticket")
    with st.form("entry_form", clear_on_submit=True):
        name = st.text_input("Customer Name")
        col1, col2 = st.columns(2)
        with col1:
            phone = st.text_input("Phone (10 digits)")
            device = st.text_input("Device Model")
        with col2:
            price = st.number_input("Est. Price (₹)", min_value=0, step=100)
            issue = st.selectbox("Issue", ["Screen Replacement", "Battery", "Motherboard", "Software", "General Service"])
        
        submitted = st.form_submit_button("🚀 Create Ticket", use_container_width=True)
        
        if submitted:
            if name and device:
                with st.spinner("Saving..."):
                    create_job(name, device, issue, price, phone)
                st.success("Ticket Created Successfully!")
            else:
                st.warning("Please fill in Name and Device.")

# --- TAB 2: MANAGEMENT (The Control Center) ---
with tab2:
    st.header("Live Jobs")
    
    # Load Real Data
    try:
        df = fetch_jobs()
        if not df.empty:
            # STATUS FILTER (To find jobs fast)
            filter_status = st.radio("Filter:", ["All", "Pending", "Done"], horizontal=True)
            
            if filter_status != "All":
                display_df = df[df['status'] == filter_status]
            else:
                display_df = df

            # SHOW DATA
            # We use a simple table for clarity
            st.dataframe(
                display_df[['customer_name', 'device', 'status', 'price']], 
                use_container_width=True,
                hide_index=True
            )
            
            st.divider()
            
            # FAST UPDATE ACTION
            st.subheader("⚡ Quick Update")
            # Select by ID (Hidden) but show Name + Device
            job_list = df['id'].tolist()
            job_labels = [f"{row['customer_name']} - {row['device']}" for index, row in df.iterrows()]
            
            selected_index = st.selectbox("Select Job:", range(len(job_list)), format_func=lambda x: job_labels[x])
            selected_id = job_list[selected_index]
            
            c1, c2 = st.columns(2)
            with c1:
                new_stat = st.selectbox("New Status", ["Pending", "In Progress", "Done", "Cancelled"])
            with c2:
                st.write("") # Spacer
                st.write("") # Spacer
                if st.button("Update Status", use_container_width=True):
                    update_status(selected_id, new_stat)
                    st.success("Updated!")
                    st.rerun()
        else:
            st.info("No jobs yet. Go to 'New Job' tab to start.")
            
    except Exception as e:
        st.error(f"Error loading: {e}")

# --- TAB 3: MONEY (The Owner's Favorite) ---
with tab3:
    st.header("Business Health")
    if not df.empty:
        total_revenue = df['price'].sum()
        collected = df[df['status'] == 'Done']['price'].sum()
        pending = total_revenue - collected
        
        c1, c2 = st.columns(2)
        with c1:
            st.metric("💰 Collected", f"₹{collected}")
        with c2:
            st.metric("⏳ Pending", f"₹{pending}", delta_color="inverse")
            
        st.progress(min(collected / total_revenue if total_revenue > 0 else 0, 1.0))
        st.caption("Revenue Collection Progress")