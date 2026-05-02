import os
from urllib.parse import urljoin

import pandas as pd
import requests
import streamlit as st

from src.country_level import (
    get_agent_level_metrics,
    get_branch_level_metrics,
    get_country_level_metrics,
    get_region_level_metrics,
    get_zone_level_metrics,
)

st.set_page_config(layout="wide")
st.header("Unimoni Analytics Dashboard")

backend_url = os.environ.get("BACKEND_URL", "http://localhost:8000")
url = urljoin(backend_url, "/api/v1/agent/list")
data_dump_url = urljoin(backend_url, "/api/v1/analytics/full_dump")
data = {None: {}}
agent_map = {}
data_dump = None

try:
    response = requests.get(url)
    assert response.ok
    data = response.json()
    for country, zones in data.items():
        for zone, regions in zones.items():
            for region, branches in regions.items():
                for branch_name, branch_data in branches.items():
                    for agent_name, agent_id in branch_data["agents"]:
                        agent_map[agent_name] = agent_id

    response = requests.get(data_dump_url)
    assert response.ok
    data_dump = response.json()
    if len(data_dump) == 0:
        data_dump = None

except (requests.ConnectionError, AssertionError):
    st.error("Could not establish connection to backend")

# st.dataframe(data_dump, use_container_width=True)
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    country = st.selectbox(
        "Select Country",
        options=list(data.keys()),
        help="Select the country",
    )

with col2:
    zone = st.selectbox(
        "Select Zone",
        options=[] if not country else list(data[country].keys()),
        disabled=False if country else True,
    )

with col3:
    region = st.selectbox(
        "Select Region",
        options=[] if not zone else list(data[country][zone].keys()),
        disabled=False if zone else True,
    )

with col4:
    option_list = []
    if region:
        option_list = list(data[country][zone][region].keys())
    branch = st.selectbox(
        "Select Branch",
        options=option_list,
        disabled=False if region else True,
    )

with col5:
    option_list = []
    if region:
        option_list = [
            agent_name
            for agent_name, _ in data[country][zone][region][branch]["agents"]
        ]
    agent_name = st.selectbox(
        "Select Agent",
        options=option_list,
        disabled=False if region else True,
    )

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "Country Level",
        "Zone Level",
        "Region Level",
        "Branch Level",
        "Agent Level",
    ]
)


if data_dump is None:
    st.error("No Data Available")
else:
    df = pd.DataFrame(data_dump)
    with tab1:
        if country:
            get_country_level_metrics(df, country)
        else:
            st.error("Please select the country from the list")

    with tab2:
        if country and zone:
            st.header(f"Zone level: {zone}")
            get_zone_level_metrics(df, country, zone)
            st.divider()
        else:
            st.error("Please select the zone from the list")

    with tab3:
        if country and zone and region:
            st.header(f"Region level: {region}")
            get_region_level_metrics(df, country, zone, region)
            st.divider()
        else:
            st.error("Please select the region from the list")

    with tab4:
        if country and zone and region and branch:
            st.header(f"Branch level: {branch}")
            get_branch_level_metrics(df, country, zone, region, branch)
            st.divider()
        else:
            st.error("Please select the branch from the list")

    with tab5:
        if country and zone and region and agent_name:
            st.header(f"Agent level: {agent_name}")
            get_agent_level_metrics(
                df, country, zone, region, branch, agent_name
            )
            st.divider()
        else:
            st.error("Please select the agent from the list")
