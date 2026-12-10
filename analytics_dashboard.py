
import streamlit as st
import pandas as pd
import plotly.express as px
import json

from database.history import get_history


COLORS = {
    "Static Analysis": "#58A6FF",
    "AI Analysis": "#BC8CFF",
    "Hybrid Analysis": "#3FB950"
}


def style_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#161B22",
        plot_bgcolor="#161B22",
        font_color="#F0F6FC",
        margin=dict(l=20, r=20, t=45, b=20),
        legend_title_text=""
    )

    return fig


def show_analytics():

    st.markdown("""
    <div class="hero-banner">
        <h1>Analysis Analytics</h1>
        <p>Monitor analysis activity and compare
        software detection methods.</p>
    </div>
    """, unsafe_allow_html=True)

    history = get_history()

    if not history:
        st.info(
            "No analysis data available. "
            "Run and save an analysis to get started."
        )
        return

    records = []

    for record in history:

        results = json.loads(record["findings"])

        records.append({
            "Mode": record["analysis_mode"],
            "Findings": record["issue_count"],
            "Duration": results.get("execution_time"),
            "Status": record["status"],
            "Date": record["analysis_date"]
        })

    df = pd.DataFrame(records)

    # Analysis summary
    total_analyses = len(df)
    total_findings = df["Findings"].sum()

    completed = df[df["Status"] == "Completed"]

    completion_rate = (
                              len(completed) / total_analyses
                      ) * 100

    average_time = completed["Duration"].mean()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Analyses",
        total_analyses
    )

    col2.metric(
        "Total Findings",
        total_findings
    )

    col3.metric(
        "Average Duration",
        f"{average_time:.2f} s"
        if pd.notna(average_time)
        else "N/A"
    )

    col4.metric(
        "Completion Rate",
        f"{completion_rate:.1f}%"
    )

    st.divider()

    # Findings and analysis distribution
    left, right = st.columns(2)

    with left:

        st.subheader("Findings by Method")

        findings = df.groupby(
            "Mode", as_index=False
        )["Findings"].sum()

        fig = px.bar(
            findings,
            x="Mode",
            y="Findings",
            color="Mode",
            color_discrete_map=COLORS,
            text_auto=True
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    with right:

        st.subheader("Analysis Distribution")

        distribution = (
            df["Mode"]
            .value_counts()
            .rename_axis("Mode")
            .reset_index(name="Count")
        )

        fig = px.pie(
            distribution,
            names="Mode",
            values="Count",
            hole=0.65,
            color="Mode",
            color_discrete_map=COLORS
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    st.divider()

    # Execution time comparison
    st.subheader("Execution Time Comparison")

    timed = completed.dropna(
        subset=["Duration"]
    )

    if timed.empty:

        st.info(
            "No completed analyses with timing data."
        )

    else:

        average_duration = timed.groupby(
            "Mode", as_index=False
        )["Duration"].mean()

        fig = px.bar(
            average_duration,
            x="Duration",
            y="Mode",
            orientation="h",
            color="Mode",
            color_discrete_map=COLORS,
            text_auto=".2f",
            labels={
                "Duration": "Average Time (seconds)"
            }
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    st.divider()

    # Analysis status chart
    st.subheader("Analysis Reliability")

    status_counts = (
        df["Status"]
        .value_counts()
        .rename_axis("Status")
        .reset_index(name="Count")
    )

    fig = px.pie(
        status_counts,
        names="Status",
        values="Count",
        hole=0.5,
        color="Status",
        color_discrete_map={
            "Completed": "#3FB950",
            "Partial": "#D29922",
            "Failed": "#F85149"
        }
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    st.divider()

    # Analysis records
    st.subheader("Analysis Data")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="Download Analytics Data",
        data=df.to_csv(index=False),
        file_name="analytics_data.csv",
        mime="text/csv"
    )

    st.caption(
        "These statistics describe saved analysis "
        "activity, not verified bug detection accuracy. "
        "Findings may include duplicate reports "
        "and code-quality warnings."
    )
