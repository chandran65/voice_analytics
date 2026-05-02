import uuid

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.utils import aggregate_metrics, category_scores


def get_country_level_metrics(df, country):
    st.header(f"Country level: {country}")
    country_df = df[df["country"] == country].copy()
    aggregate_metrics(country_df)
    st.divider()

    avg_score_df = (
    country_df.groupby("agent_id", as_index=False)["total_score"].mean()
      .rename(columns={"total_score": "avg_total_score"})
    .sort_values(by="avg_total_score", ascending=False)
    )

    avg_score_df = avg_score_df.merge(
    df[["agent_id","branch", "region", "zone", "agent_name"]].drop_duplicates(),
    on="agent_id",
    how="left"
    )
    avg_score_df = avg_score_df[["agent_name", "zone", "region", "branch", "avg_total_score"]]
    avg_score_df.columns = ["Agent Name","Zone", "Region", "Branch", "Score"]
    
    avg_score_df.insert(0, "Rank", range(1, len(avg_score_df) + 1))

    st.subheader("Agents Leaderboard")
    col1, col2 = st.columns([3, 1])

    with col1:
        st.dataframe(avg_score_df,hide_index=True, use_container_width=True)

    # t1, t2 = st.columns(2)
    # # with t1:
    # st.dataframe(avg_score_df,hide_index=True)
    # # with t2:
        # pass
        # fig_leaderboard = px.bar(
        #     avg_score_df,
        #     x="Agent Name",
        #     y="Score",
        #     title="Agents Leaderboard",
        #     text="Score",
        # )
        # fig_leaderboard.update_traces(textposition="outside")
        # fig_leaderboard.update_layout(height=400)
        # st.plotly_chart(fig_leaderboard, key=str(uuid.uuid4()))

    # call countby zone
    st.subheader("Zone Level Ranking")
    zone_counts = (
        country_df.groupby("zone")
        .agg(
            {
                "region": "nunique",
                "branch": "nunique",
                "agent_name": "nunique",
                "id": "count",
                "total_score": "mean",
            }
        )
        .reset_index()
    )
    zone_counts.columns = [
        "Zone",
        "Region Count",
        "Branch Count",
        "Agent Count",
        "Call Count",
        "Avg Score",
    ]
    zone_counts = zone_counts.sort_values(by="Avg Score", ascending=False)
    zone_counts.insert(0, "Rank", range(1, len(zone_counts) + 1))

    c1, c2 = st.columns(2)
    with c1:
        st.dataframe(zone_counts, hide_index=True)
    with c2:
        fig_region = px.bar(
            zone_counts,
            x="Zone",
            y="Call Count",
            title="Call Count by Zone",
            text="Call Count",
        )
        fig_region.update_traces(textposition="outside")
        fig_region.update_layout(height=400)
        st.plotly_chart(fig_region, key=str(uuid.uuid4()))

    # call count by region
    st.subheader("Region Level Ranking")
    region_counts = (
        country_df.groupby("region")
        .agg(
            {
                "branch": "nunique",
                "agent_name": "nunique",
                "id": "count",
                "total_score": "mean",
            }
        )
        .reset_index()
    )
    region_counts.columns = [
        "Region",
        "Branch Count",
        "Agent Count",
        "Call Count",
        "Avg Score",
    ]
    region_counts = region_counts.sort_values(by="Avg Score", ascending=False)
    region_counts.insert(0, "Rank", range(1, len(region_counts) + 1))
    
    c1, c2 = st.columns(2)
    with c1:
        st.dataframe(region_counts, hide_index=True)
    with c2:
        fig_region = px.bar(
            region_counts,
            x="Region",
            y="Call Count",
            title="Call Count by Region",
            text="Call Count",
        )
        fig_region.update_traces(textposition="outside")
        fig_region.update_layout(height=400)
        st.plotly_chart(fig_region, key=str(uuid.uuid4()))

    # call count by branch
    st.subheader("Branch Level Ranking")
    branch_counts = (
        country_df.groupby("branch")
        .agg(
            {
                "agent_name": "nunique",
                "id": "count",
                "total_score": "mean",
            }
        )
        .reset_index()
    )
    branch_counts.columns = [
        "Branch",
        "Agent Count",
        "Call Count",
        "Avg Score",
    ]
    branch_counts = branch_counts.sort_values(by="Avg Score", ascending=False)
    branch_counts.insert(0, "Rank", range(1, len(branch_counts) + 1))
    
    c1, c2 = st.columns(2)
    with c1:
        st.dataframe(branch_counts, hide_index=True)
    with c2:
        fig_region = px.bar(
            branch_counts,
            x="Branch",
            y="Call Count",
            title="Call Count by Branch",
            text="Call Count",
        )
        fig_region.update_traces(textposition="outside")
        fig_region.update_layout(height=400)
        st.plotly_chart(fig_region, key=str(uuid.uuid4()))

    # country summary
    st.subheader("Country Summary")
    country_summary = df.groupby("country")[
        ["id", "zone", "region", "branch", "agent_name"]
    ].agg(
        {
            "id": "count",
            "zone": "nunique",
            "region": "nunique",
            "branch": "nunique",
            "agent_name": "nunique",
        }
    )
    country_summary.rename(
        columns={
            "id": "Total Calls",
            "zone": "Total Zone",
            "region": "Total Regions",
            "branch": "Total Branch",
            "agent_name": "Total Agents",
        },
        inplace=True,
    )
    country_summary = country_summary.T.reset_index()
    country_summary.columns = ["Metric", "Counts"]
    st.dataframe(country_summary)

    fig_region = px.bar(
        country_summary,
        x="Metric",
        y="Counts",
        title="Country Summary Metrics",
    )
    fig_region.update_traces(textposition="outside")
    fig_region.update_layout(height=400)
    st.plotly_chart(fig_region, key=str(uuid.uuid4()))

    # conversation metrics
    st.header("Normalized Category Performance")
    st.subheader("Average & Normalized Scores per Category")
    category_scores(country_df, "Country")


def get_zone_level_metrics(df, country, zone):
    zone_df = df[(df["country"] == country) & (df["zone"] == zone)].copy()
    aggregate_metrics(zone_df)
    st.divider()


    avg_score_df = (
    zone_df.groupby("agent_id", as_index=False)["total_score"].mean()
      .rename(columns={"total_score": "avg_total_score"})
    .sort_values(by="avg_total_score", ascending=False)
    )

    avg_score_df = avg_score_df.merge(
    df[["agent_id","branch", "region", "zone", "agent_name"]].drop_duplicates(),
    on="agent_id",
    how="left"
    )
    avg_score_df = avg_score_df[["agent_name", "region", "branch",  "avg_total_score"]]
    avg_score_df.columns = ["Agent Name", "Region", "Branch", "Score"]
    avg_score_df.insert(0, "Rank", range(1, len(avg_score_df) + 1))

    st.subheader("Agents Leaderboard")
    col1, col2 = st.columns([3, 1])

    with col1:
        st.dataframe(avg_score_df,hide_index=True, use_container_width=True)

    # call count by region
    st.subheader("Region Level Ranking")
    region_counts = (
        zone_df.groupby("region")
        .agg(
            {
                "branch": "nunique",
                "agent_name": "nunique",
                "id": "count",
                "total_score": "mean",
            }
        )
        .reset_index()
    )
    region_counts.columns = [
        "Region",
        "Branch Count",
        "Agent Count",
        "Call Count",
        "Avg Score",
    ]
    region_counts = region_counts.sort_values(by="Avg Score", ascending=False)
    region_counts.insert(0, "Rank", range(1, len(region_counts) + 1))
    
    c1, c2 = st.columns(2)
    with c1:
        st.dataframe(region_counts, hide_index=True)
    with c2:
        fig_region = px.bar(
            region_counts,
            x="Region",
            y="Call Count",
            title="Call Count by Region",
            text="Call Count",
        )
        fig_region.update_traces(textposition="outside")
        fig_region.update_layout(height=400)
        st.plotly_chart(fig_region, key=str(uuid.uuid4()))

    # call count by branch
    st.subheader("Branch Level Ranking")
    branch_counts = (
        zone_df.groupby("branch")
        .agg(
            {
                "agent_name": "nunique",
                "id": "count",
                "total_score": "mean",
            }
        )
        .reset_index()
    )
    branch_counts.columns = [
        "Branch",
        "Agent Count",
        "Call Count",
        "Avg Score",
    ]
    branch_counts = branch_counts.sort_values(by="Avg Score", ascending=False)
    branch_counts.insert(0, "Rank", range(1, len(branch_counts) + 1))
    
    c1, c2 = st.columns(2)
    with c1:
        st.dataframe(branch_counts, hide_index=True)
    with c2:
        fig_region = px.bar(
            branch_counts,
            x="Branch",
            y="Call Count",
            title="Call Count by Branch",
            text="Call Count",
        )
        fig_region.update_traces(textposition="outside")
        fig_region.update_layout(height=400)
        st.plotly_chart(fig_region, key=str(uuid.uuid4()))

    # country summary
    st.subheader("Zone Summary")
    zone_summary = pd.DataFrame(
        zone_df.agg(
            {
                "id": "count",
                "region": "nunique",
                "branch": "nunique",
                "agent_name": "nunique",
            }
        ).reset_index()
    )
    zone_summary.columns = ["Metric", "Counts"]
    zone_summary["Metric"] = [
        "Total Calls",
        "Total Regions",
        "Total Branches",
        "Total Agents",
    ]

    st.dataframe(zone_summary)

    fig_region = px.bar(
        zone_summary,
        x="Metric",
        y="Counts",
        title="Zone Summary Metrics",
    )
    fig_region.update_traces(textposition="outside")
    fig_region.update_layout(height=400)
    st.plotly_chart(fig_region, key=str(uuid.uuid4()))

    # conversation metrics
    st.header("Normalized Category Performance")
    st.subheader("Average & Normalized Scores per Category")
    category_scores(zone_df, "Zone")


def get_region_level_metrics(df, country, zone, region):
    region_df = df[
        (df["country"] == country)
        & (df["zone"] == zone)
        & (df["region"] == region)
    ].copy()
    aggregate_metrics(region_df)
    st.divider()

    avg_score_df = (
    region_df.groupby("agent_id", as_index=False)["total_score"].mean()
      .rename(columns={"total_score": "avg_total_score"})
    .sort_values(by="avg_total_score", ascending=False)
    )

    avg_score_df = avg_score_df.merge(
    df[["agent_id","branch", "region", "zone", "agent_name"]].drop_duplicates(),
    on="agent_id",
    how="left"
    )
    avg_score_df = avg_score_df[["agent_name",  "branch", "avg_total_score"]]
    avg_score_df.columns = ["Agent Name", "Branch", "Score"]
    avg_score_df.insert(0, "Rank", range(1, len(avg_score_df) + 1))

    st.subheader("Agents Leaderboard")
    col1, col2 = st.columns(2)

    with col1:
        st.dataframe(avg_score_df,hide_index=True, use_container_width=True)

    # call count by branch
    st.subheader("Branch Level Ranking")
    branch_counts = (
        region_df.groupby("branch")
        .agg(
            {
                "agent_name": "nunique",
                "id": "count",
                "total_score": "mean",
            }
        )
        .reset_index()
    )
    branch_counts.columns = [
        "Branch",
        "Agent Count",
        "Call Count",
        "Avg Score",
    ]
    branch_counts = branch_counts.sort_values(by="Avg Score", ascending=False)
    branch_counts.insert(0, "Rank", range(1, len(branch_counts) + 1))
    
    c1, c2 = st.columns(2)
    with c1:
        st.dataframe(branch_counts, hide_index=True)
    with c2:
        fig_region = px.bar(
            branch_counts,
            x="Branch",
            y="Call Count",
            title="Call Count by Branch",
            text="Call Count",
        )
        fig_region.update_traces(textposition="outside")
        fig_region.update_layout(height=400)
        st.plotly_chart(fig_region, key=str(uuid.uuid4()))

    # Branch summary
    st.subheader("Branch Summary")
    region_summary = pd.DataFrame(
        region_df.agg(
            {
                "id": "count",
                "branch": "nunique",
                "agent_name": "nunique",
            }
        ).reset_index()
    )
    region_summary.columns = ["Metric", "Counts"]
    region_summary["Metric"] = [
        "Total Calls",
        "Total Branches",
        "Total Agents",
    ]

    st.dataframe(region_summary)

    fig_region = px.bar(
        region_summary,
        x="Metric",
        y="Counts",
        title="Region Summary Metrics",
    )
    fig_region.update_traces(textposition="outside")
    fig_region.update_layout(height=400)
    st.plotly_chart(fig_region, key=str(uuid.uuid4()))

    # conversation metrics
    st.header("Normalized Category Performance")
    st.subheader("Average & Normalized Scores per Category")
    category_scores(region_df, "Region")


def get_branch_level_metrics(df, country, zone, region, branch):
    branch_df = df[
        (df["country"] == country)
        & (df["zone"] == zone)
        & (df["region"] == region)
        & (df["branch"] == branch)
    ].copy()
    aggregate_metrics(branch_df)
    st.divider()

    
    avg_score_df = (
    branch_df.groupby("agent_id", as_index=False)["total_score"].mean()
      .rename(columns={"total_score": "avg_total_score"})
    .sort_values(by="avg_total_score", ascending=False)
    )

    avg_score_df = avg_score_df.merge(
    df[["agent_id","branch", "region", "zone", "agent_name"]].drop_duplicates(),
    on="agent_id",
    how="left"
    )
    avg_score_df = avg_score_df[["agent_name",  "avg_total_score"]]
    avg_score_df.columns = ["Agent Name", "Score"]
    avg_score_df.insert(0, "Rank", range(1, len(avg_score_df) + 1))

    st.subheader("Agents Leaderboard")
    col1, col2 = st.columns(2)

    with col1:
        st.dataframe(avg_score_df,hide_index=True)

    # call count by agent
    st.subheader("Call count by Agent")
    agent_counts = (
        branch_df.groupby("agent_name")
        .agg(
            {
                "id": "count",
            }
        )
        .reset_index()
    )
    agent_counts.columns = [
        "Agent",
        "Call Count",
    ]
    c1, c2 = st.columns(2)
    with c1:
        st.dataframe(agent_counts, hide_index=True)
    with c2:
        fig_region = px.bar(
            agent_counts,
            x="Agent",
            y="Call Count",
            title="Call Count by Agent",
            text="Call Count",
        )
        fig_region.update_traces(textposition="outside")
        fig_region.update_layout(height=400)
        st.plotly_chart(fig_region, key=str(uuid.uuid4()))

    # country summary
    st.subheader("Branch Summary")
    zone_summary = pd.DataFrame(
        branch_df.agg(
            {
                "id": "count",
                "agent_name": "nunique",
            }
        ).reset_index()
    )
    zone_summary.columns = ["Metric", "Counts"]
    zone_summary["Metric"] = [
        "Total Calls",
        "Total Agents",
    ]

    st.dataframe(zone_summary)

    fig_region = px.bar(
        zone_summary,
        x="Metric",
        y="Counts",
        title="Country Summary Metrics",
    )
    fig_region.update_traces(textposition="outside")
    fig_region.update_layout(height=400)
    st.plotly_chart(fig_region, key=str(uuid.uuid4()))

    # conversation metrics
    st.header("Normalized Category Performance")
    st.subheader("Average & Normalized Scores per Category")
    category_scores(branch_df, "Branch")


def get_agent_level_metrics(df, country, zone, region, branch, agent_name):
    agent_df = df[
        (df["country"] == country)
        & (df["zone"] == zone)
        & (df["region"] == region)
        & (df["branch"] == branch)
        & (df["agent_name"] == agent_name)
    ].copy()
    if len(agent_df) > 0:
        total_calls = len(agent_df)
        average_score = agent_df["total_score"].mean()

        # Display summary metrics
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Calls", total_calls)
        with col2:
            st.metric("Overall Avg Score", average_score)
    else:
        st.error("No Data Available")
    st.divider()

    st.subheader(f"Agent Data: {agent_name}")
    st.dataframe(agent_df)

    st.write(f"Call Timeline - {agent_name}")
    user_df_sorted = agent_df.sort_values("date_time")
    fig_timeline = px.scatter(
        user_df_sorted,
        x="date_time",
        y="total_score",
        title=f"Call Timeline - {agent_name}",
        labels={"datetime": "Date & Time", "total_score": "Total Score"},
    )
    st.plotly_chart(fig_timeline, key=str(uuid.uuid4()))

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
    st.write(f"Quality Scores Over Time - {agent_name}")
    user_df_sorted = agent_df.sort_values("date_time")
    fig_scores = go.Figure()
    for col in score_cols:
        fig_scores.add_trace(
            go.Scatter(
                x=user_df_sorted["date_time"],
                y=user_df_sorted[col],
                mode="lines+markers",
                name=col.replace("_", " ").title(),
            )
        )
    fig_scores.update_layout(
        title=f"Quality Scores Over Time - {agent_name}",
        xaxis_title="Date & Time",
        yaxis_title="Score",
        height=500,
    )
    st.plotly_chart(fig_scores, key=str(uuid.uuid4()))

    # conversation metrics
    st.header("Normalized Category Performance")
    st.subheader("Average & Normalized Scores per Category")
    category_scores(agent_df, "Zone")
