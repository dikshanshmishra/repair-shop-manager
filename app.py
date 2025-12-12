import streamlit as st
import pandas as pd
import os

FILE_FILE = 'jobs.csv'

def load_data():
    if os.path.exists(FILE_FILE):
        return pd.read_csv(FILE_FILE)
    else:
        # Added 'Price' column
        return pd.DataFrame(columns=["Customer Name", "Device", "Issue", "Status", "Phone", "Price"])

def save_data(df):
    df.to_csv(FILE_FILE, index=False)

st.set_page_config(layout="wide") # Use full screen width
st.title("💰 Service Center Revenue Tracker")

df = load_data()

# --- INPUT SECTION ---
with st.expander("➕ Add New Job", expanded=True): # Collapsable menu to save space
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
            new_data = pd.DataFrame({
                "Customer Name": [name], 
                "Device": [device], 
                "Issue": [issue], 
                "Status": ["Pending"], 
                "Phone": [phone],
                "Price": [price]
            })
            df = pd.concat([df, new_data], ignore_index=True)
            save_data(df)
            st.success("Job Added!")
            st.rerun()

# --- DASHBOARD & EDITING SECTION ---
st.markdown("---")
st.subheader("📋 Operations Floor")
st.info("💡 Tip: Click on cells below to edit Status or Price, then press Enter.")

# The Magic Command: Data Editor
# This allows you to edit the table directly!
edited_df = st.data_editor(
    df,
    num_rows="dynamic",
    column_config={
        "Status": st.column_config.SelectboxColumn(
            "Status",
            options=["Pending", "In Progress", "Done", "Cancelled"],
            required=True,
        ),
        "Price": st.column_config.NumberColumn(
            "Price (₹)",
            format="₹%d",
        )
    },
    use_container_width=True,
    key="editor"
)

# Save changes automatically if data changed
if not df.equals(edited_df):
    save_data(edited_df)
    st.rerun()

# --- REVENUE ANALYTICS ---
st.markdown("---")
col_a, col_b, col_c = st.columns(3)

# Metrics Logic
total_jobs = len(edited_df)
pending_jobs = len(edited_df[edited_df['Status'] != 'Done'])
# Calculate Revenue only for 'Done' jobs
realized_revenue = edited_df[edited_df['Status'] == 'Done']['Price'].sum()
projected_revenue = edited_df['Price'].sum()

with col_a:
    st.metric("Total Jobs", total_jobs)
with col_b:
    st.metric("Pending Work", pending_jobs, delta_color="inverse")
with col_c:
    st.metric("💰 Realized Revenue", f"₹{realized_revenue}", delta=f"Potential: ₹{projected_revenue}")