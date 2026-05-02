import os
from urllib.parse import urljoin

import pandas as pd
import requests
import streamlit as st

st.header("Leads")
backend_url = os.environ.get("BACKEND_URL", "http://localhost:8000")
leads_summary_url = urljoin(backend_url, "/api/v1/analytics/leads_summary")

try:
    response = requests.get(leads_summary_url)
    assert response.ok
    leads_data = response.json()
    df = pd.DataFrame(leads_data)
except (requests.ConnectionError, AssertionError):
    st.error("Could not establish connection to backend")
    df = pd.DataFrame()

if not df.empty:
    st.subheader("Filter Leads")
    col1, col2 = st.columns(2)
    df = df[df["lead_status"] != "no_lead"]

    with col1:
        # Get unique lead statuses, add "All" option
        lead_statuses = ["All"] + sorted(df["lead_status"].dropna().unique().tolist())
        selected_lead_status = st.selectbox(
            "Select Lead Status",
            options=lead_statuses,
            help="Filter by lead status",
        )

    with col2:
        # Get unique zones, add "All" option
        zones = ["All"] + sorted(df["zone"].dropna().unique().tolist())
        selected_zone = st.selectbox(
            "Select Zone",
            options=zones,
            help="Filter by zone",
        )

    # Filter the dataframe based on selections
    filtered_df = df.copy()
    
    if selected_lead_status != "All":
        filtered_df = filtered_df[filtered_df["lead_status"] == selected_lead_status]
    
    if selected_zone != "All":
        filtered_df = filtered_df[filtered_df["zone"] == selected_zone]

    st.subheader(f"Leads Summary ({len(filtered_df)} records)")
    
    # Display the filtered data
    st.dataframe(
        # filtered_df[["agent_name", "zone", "branch", "region", "lead_status", "lead_category", "call_summary"]],
        filtered_df,
        width='stretch',
        hide_index=True,
    )

    # Show summary statistics
    st.subheader("Summary Statistics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Leads", len(filtered_df))
    
    with col2:
        if not filtered_df.empty and "lead_status" in filtered_df.columns:
            status_counts = filtered_df["lead_status"].value_counts()
            st.write("**Lead Status Distribution:**")
            st.dataframe(status_counts, width='stretch')
    
    with col3:
        if not filtered_df.empty and "lead_category" in filtered_df.columns:
            category_counts = filtered_df["lead_category"].value_counts()
            st.write("**Lead Category Distribution:**")
            st.dataframe(category_counts, width='stretch')

else:
    st.warning("No lead data available")
