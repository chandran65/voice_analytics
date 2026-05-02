import uuid

import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


def aggregate_metrics(geo_df):
    if len(geo_df) > 0:
        total_calls = len(geo_df)
        total_zones = geo_df["zone"].nunique()
        total_regions = geo_df["region"].nunique()
        total_branches = geo_df["branch"].nunique()
        total_agents = geo_df["agent_name"].nunique()
        average_score = geo_df["total_score"].mean()

        # Display summary metrics
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        with col1:
            st.metric("Total Calls", total_calls)
        with col2:
            st.metric("Total Zones", total_zones)
        with col3:
            st.metric("Total Regions", total_regions)
        with col4:
            st.metric("Total Branches", total_branches)
        with col5:
            st.metric("Total Agents", total_agents)
        with col6:
            st.metric("Overall Avg Score", round(average_score, 2))
    else:
        st.error("No Data Available")


def user_level_aggregate_metrics(geo_df):
    if len(geo_df) > 0:
        total_calls = len(geo_df)
        average_score = geo_df["total_score"].mean()

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Calls", total_calls)
        with col2:
            st.metric("Overall Avg Score", average_score)
    else:
        st.error("No Data Available")


def call_count_metrics(
    df, country=None, zone=None, region=None, branch=None, agent=None
):
    keys = ["country", "zone", "region", "branch", "agent_name"]
    columns = [country, zone, region, branch, agent]
    columns = list(filter(None, columns))

    aggregate = {"id": "count"}
    conditions = []
    for key, value in zip(keys, columns):
        aggregate[key] = "nunique"
        conditions.append((df[key] == value).tolist())

    if len(conditions) == 1:
        return df[conditions[0]]
    res_df = df[np.logical_and(*conditions)]
    return res_df


def category_scores(df, key):
    score_cols = [
        "opening_and_introduction_score",
        "active_listening_and_understanding_score",
        "product_or_process_knowledge_score",
        "tone_and_attitude_score",
        "problem_resolution_score",
        "object_handling_score",
        "professionalism_and_etiquette_score",
        "cross_selling_score",
        "wrap_up_and_next_steps_score",
    ]
    max_score_cols = [
        "opening_and_introduction_max_score",
        "active_listening_and_understanding_max_score",
        "product_or_process_knowledge_max_score",
        "tone_and_attitude_max_score",
        "problem_resolution_max_score",
        "object_handling_max_score",
        "professionalism_and_etiquette_max_score",
        "cross_selling_max_score",
        "wrap_up_and_next_steps_max_score",
    ]

    fmt_names = [
        "Opening and introduction",
        "Active listening and understanding",
        "Product or process knowledge",
        "Tone and attitude",
        "Problem resolution",
        "Object handling",
        "Professionalism and etiquette",
        "Cross selling",
        "Wrap up and next steps",
    ]
    summary = df[score_cols].agg("mean").reset_index()
    max_scores = df[max_score_cols].agg("max").reset_index()[0]
    summary.columns = ["Metric", "Average Score"]
    summary["Max Score"] = max_scores
    summary["Normalized Score"] = (
        summary["Average Score"] / summary["Max Score"]
    ) * 100
    summary["Metric"] = fmt_names

    st.dataframe(summary)

    fig_region = px.bar(
        summary,
        x="Metric",
        y="Normalized Score",
        title="Country Summary Metrics",
    )
    fig_region.update_traces(textposition="outside")
    fig_region.update_layout(height=400)
    st.plotly_chart(fig_region, key=str(uuid.uuid4()))

    fig_radar = go.Figure()
    fig_radar.add_trace(
        go.Scatterpolar(
            r=summary["Normalized Score"],
            theta=summary["Metric"],
            fill="toself",
            name="Normalized Score (%)",
        )
    )
    fig_radar.update_layout(
        title="Normalized Category Radar",
        polar=dict(radialaxis=dict(visible=True)),
        showlegend=False,
        height=500,
    )
    st.plotly_chart(fig_radar, key=str(uuid.uuid4()))
