import streamlit as st
import pandas as pd
from supabase import create_client

# --- 1. SETUP: CONNECT TO THE CLOUD ---
try:
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["key"]
    supabase = create_client(url, key)
except Exception as e:
    st.error(f"🚨 connection failed: {e}")
    st.stop()

# --- 2. BACKEND FUNCTIONS (The Engine) ---

def fetch_jobs():
    """Gets all jobs from the Cloud and converts to a DataFrame."""
    response = supabase.table("jobs").select("*").execute()
    # Convert the list of dictionaries to a Pandas DataFrame for the UI
    df = pd.DataFrame(response.data)
    return df

def create_job(name, device, issue, price, phone):
    """Sends a new job to the Cloud."""
    data = {
        "customer_name": name, 
        "device": device, 
        "issue": issue, 
        "price": price, 
        "phone": phone,
        "status": "Pending"
    }
    # This sends the data to Supabase
    supabase.table("jobs").insert(data).execute()

# --- 3. THE UI (The Dashboard) ---
st.title("🛠️ Service Center Manager")

# INPUT SECTION
with st.expander("➕ Add New Job", expanded=True): 
    col1, col2, col3 = st.columns(3)
    with col1:
        name = st.text_input("Customer Name")
        phone = st.text_input("Phone Number")
    with col2:
        device = st.text_input("Device Model")
        issue = st.selectbox("Issue Type", ["Power Issue", "Broken Part", "Software", "General Service"])
    with col3:
        price = st.number_input("Estimated Cost (₹)", min_value=0, step=100)
    
    if st.button("Create Job Ticket"):
        if name and device:
            with st.spinner("Sending to Cloud..."):
                try:
                    create_job(name, device, issue, price, phone)
                    st.success("✅ Job Saved to Cloud Database!")
                    st.rerun() # Refresh to show new data
                except Exception as e:
                    st.error(f"Error saving to cloud: {e}")
                    st.info("⚠️ Ensure your Supabase table has columns: customer_name, device, issue, price, phone")

# DASHBOARD SECTION
# --- DASHBOARD SECTION ---
st.markdown("---")
st.subheader("📋 Live Operations Floor")

# Load data from Cloud
try:
    df = fetch_jobs()
    
    if not df.empty:
        # 1. THE ACTION CENTER (New Feature)
        # This lets you select a job and mark it as DONE
        c1, c2 = st.columns([2, 1])
        with c1:
            st.dataframe(df, use_container_width=True)
        
        with c2:
            st.write("### 🛠 Update Status")
            # Create a dropdown to pick a Job ID (we use the row index or phone number)
            # Ideally, use a unique ID, but for now, we use the Customer Name to keep it simple
            job_to_edit = st.selectbox("Select Customer to Update", df["customer_name"])
            
            new_status = st.selectbox("Set New Status", ["Pending", "In Progress", "Done", "Cancelled"])
            
            if st.button("Update Job"):
                # The Update Query
                supabase.table("jobs").update({"status": new_status}).eq("customer_name", job_to_edit).execute()
                st.success(f"Status updated to {new_status}!")
                st.rerun()

        # METRICS (Real-Time)
        st.markdown("---")
        total_jobs = len(df)
        completed_jobs = len(df[df['status'] == 'Done'])
        pending_revenue = df[df['status'] != 'Done']['price'].sum()
        realized_revenue = df[df['status'] == 'Done']['price'].sum()
        
        m1, m2, m3 = st.columns(3)
        m1.metric("Active Jobs", total_jobs)
        m2.metric("💰 Realized Revenue", f"₹{realized_revenue}")
        m3.metric("⏳ Potential Revenue", f"₹{pending_revenue}")
        
    else:
        st.info("No active jobs found in the database.")

except Exception as e:
    st.error(f"Could not load data: {e}")

# Load data from Cloud
try:
    df = fetch_jobs()
    
    if not df.empty:
        # Show the data
        st.dataframe(df, use_container_width=True)
        
        # METRICS
        st.markdown("---")
        total_jobs = len(df)
        pending_jobs = len(df[df['status'] == 'Pending'])
        # Handle cases where price might be None
        revenue = df['price'].sum() if 'price' in df.columns else 0
        
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Jobs", total_jobs)
        c2.metric("Pending Work", pending_jobs)
        c3.metric("Projected Revenue", f"₹{revenue}")
    else:
        st.info("No active jobs found in the database.")

except Exception as e:
    st.error(f"Could not load data: {e}")