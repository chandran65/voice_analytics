import os
from urllib.parse import urljoin

import requests
import streamlit as st

st.header("Agents")
backend_url = os.environ.get("BACKEND_URL", "http://localhost:8000")
agent_list_url = urljoin(backend_url, "/api/v1/agent/list")

try:
    response = requests.get(agent_list_url)
    assert response.ok
    agent_data = response.json()
except (requests.ConnectionError, AssertionError):
    st.error("Could not establish connection to backend")
    agent_data = {None: {}}


st.subheader("Add Agent Information")
col1, col2, col3, col4 = st.columns(4)

with col1:
    country = st.selectbox(
        "Select Country",
        options=list(agent_data.keys()),
        help="Select the country",
    )

with col2:
    zone = st.selectbox(
        "Select Zone",
        options=[] if not country else list(agent_data[country].keys()),
        disabled=False if country else True,
    )

with col3:
    region = st.selectbox(
        "Select Region",
        options=[] if not zone else list(agent_data[country][zone].keys()),
        disabled=False if zone else True,
    )

with col4:
    option_list = []
    if region:
        option_list = [
            name for name, _ in agent_data[country][zone][region].items()
        ]
    branch = st.selectbox(
        "Select Branch",
        options=option_list,
        disabled=False if region else True,
    )

agent_name = st.text_input(
    "Agent Name",
    help="Enter the name of te agent here",
    placeholder="Agent Name",
    disabled=False if branch else True,
)
submit_button = st.button("Submit", disabled=False if agent_name else True)

st.subheader("All Agent Information")

agent_table_data = []

for country, zones in agent_data.items():
    for zone, regions in zones.items():
        for region, branches in regions.items():
            for branch, branch_data in branches.items():
                for agent_name, _ in branch_data["agents"]:
                    agent_table_data.append(
                        {
                            "Country": country,
                            "Zone": zone,
                            "Region": region,
                            "Branch": branch,
                            "Agent Name": agent_name,
                        }
                    )

st.dataframe(agent_table_data,hide_index=True)
