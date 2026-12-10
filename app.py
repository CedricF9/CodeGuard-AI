
import streamlit as st
import json
import time

from analyzers.static_analyzer import analyze_code
from analyzers.ai_analyzer import analyze_ai
from analyzers.hybrid_analyzer import analyze_hybrid

from database.history import (
    initialize_database,
    save_analysis,
    get_history,
    delete_analysis
)
from analytics_dashboard import show_analytics
from streamlit_ace import st_ace
from findings_display import display_findings
from report_generator import generate_pdf
from datetime import datetime
from bug_hunter import show_bug_hunter
from streamlit_option_menu import option_menu

# Application configuration
st.set_page_config(
    page_title="AI-Assisted Bug Detection",
    page_icon="🐛",
    layout="wide"
)

initialize_database()

st.markdown("""
<style>

    .block-container {
        max-width: 1250px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] {
        background-color: #161B22;
        border-right: 1px solid #30363D;
    }

    [data-testid="stMetric"] {
        background-color: #161B22;
        border: 1px solid #30363D;
        padding: 20px;
        border-radius: 12px;
    }

    [data-testid="stMetricValue"] {
        color: #58A6FF;
        font-weight: 700;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(
            90deg, #1F6FEB, #8957E5
        );
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        min-height: 48px;
    }

    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(
            90deg, #388BFD, #A371F7
        );
        color: white;
    }

    [data-testid="stExpander"] {
        background-color: #161B22;
        border: 1px solid #30363D;
        border-radius: 10px;
    }

    .stTextArea textarea {
        font-family: Consolas, monospace;
        font-size: 14px;
        border-radius: 10px;
    }

    [data-testid="stFileUploaderDropzone"] {
        border: 1px dashed #58A6FF;
        border-radius: 12px;
    }

    h1, h2, h3 {
        letter-spacing: -0.5px;
    }

    .hero-banner {
        background: linear-gradient(
            120deg, #12233D, #211633
        );
        border: 1px solid #30363D;
        border-radius: 16px;
        padding: 28px;
        margin-bottom: 25px;
    }

    .hero-banner h1 {
        color: #F0F6FC;
        font-size: 36px;
        margin: 0;
    }

    .hero-banner p {
        color: #8B949E;
        margin-top: 10px;
        margin-bottom: 0;
    }

</style>
""", unsafe_allow_html=True)


# Sidebar navigation
st.sidebar.title("🛡️ CodeGuard AI")
st.sidebar.caption("Intelligent Software Analysis")

with st.sidebar:

    page = option_menu(
        menu_title="WORKSPACE",

        options=[
            "Code Analysis",
            "Analysis History",
            "Analytics",
            "Bug Hunter",
            "About"
        ],

        icons=[
            "code-slash",
            "clock-history",
            "bar-chart-line",
            "controller",
            "info-circle"
        ],

        menu_icon="grid",
        default_index=0,
        orientation="vertical",

        styles={
            "container": {
                "padding": "0px",
                "background-color": "#161B22"
            },

            "icon": {
                "color": "#8B949E",
                "font-size": "19px"
            },

            "nav-link": {
                "font-size": "15px",
                "font-weight": "500",
                "text-align": "left",
                "margin": "5px 0px",
                "padding": "12px 14px",
                "border-radius": "8px",
                "color": "#C9D1D9",
                "--hover-color": "#21262D"
            },

            "nav-link-selected": {
                "background": (
                    "linear-gradient("
                    "90deg, #1F6FEB, #8957E5)"
                ),
                "color": "#FFFFFF",
                "font-weight": "600"
            },

            "menu-title": {
                "font-size": "12px",
                "font-weight": "600",
                "color": "#8B949E"
            }
        }
    )


st.sidebar.divider()

st.sidebar.markdown("### Technologies")
st.sidebar.write("Python")
st.sidebar.write("Streamlit")
st.sidebar.write("Pylint")
st.sidebar.write("Groq AI")
st.sidebar.write("SQLite")

st.sidebar.divider()
st.sidebar.caption("CSCI 4490 - Capstone Project")

# Code analysis page
if page == "Code Analysis":

    st.markdown("""
<div class="hero-banner">
    <h1>🛡️ CodeGuard AI</h1>
    <p>Detect bugs. Understand vulnerabilities.
    Build better software.</p>
</div>
""", unsafe_allow_html=True)

    st.divider()

    st.subheader("1. Submit Python Code")


    uploaded_file = st.file_uploader(
        "Upload a Python file",
        type=["py"]
    )

    initial_code = ""
    editor_key = "python_editor"

    if uploaded_file is not None:

        try:
            initial_code = uploaded_file.getvalue().decode("utf-8")

            import hashlib

            file_hash = hashlib.sha256(
                uploaded_file.getvalue()
            ).hexdigest()

            editor_key = f"editor_{file_hash}"

            st.success(
                f"Loaded {uploaded_file.name}"
            )

        except UnicodeDecodeError:
            st.error("Unable to read the uploaded file.")

    st.markdown("### Source Code Editor")

    col1, col2 = st.columns(2)

    with col1:
        editor_theme = st.selectbox(
            "Editor Theme",
            ["monokai", "github", "dracula",
             "tomorrow_night", "twilight"]
        )

    with col2:
        font_size = st.slider(
            "Font Size",
            min_value=12,
            max_value=24,
            value=16
        )

    code = st_ace(
        value=initial_code,
        language="python",
        theme=editor_theme,
        height=400,
        font_size=font_size,
        tab_size=4,
        show_gutter=True,
        show_print_margin=False,
        wrap=True,
        auto_update=True,
        key=editor_key
    ) or ""

    st.caption(
        f"{len(code.splitlines())} lines | "
        f"{len(code)} characters"
    )

    if uploaded_file is not None:

        try:
            code = uploaded_file.getvalue().decode("utf-8")
            st.success("Python file uploaded successfully.")

            with st.expander("Preview Uploaded Code"):
                st.code(code, language="python")

        except UnicodeDecodeError:
            code = ""
            st.error("Unable to read the uploaded file.")

    st.divider()

    st.subheader("2. Analysis Settings")

    analysis_mode = st.selectbox(
        "Select Analysis Method",
        [
            "Static Analysis",
            "AI Analysis",
            "Hybrid Analysis"
        ]
    )

    descriptions = {
        "Static Analysis":
            "Uses Pylint to identify programming errors "
            "and code-quality issues.",

        "AI Analysis":
            "Uses a large language model to identify "
            "potential bugs and explain possible fixes.",

        "Hybrid Analysis":
            "Combines static analysis and AI analysis."
    }

    st.info(descriptions[analysis_mode])

    if analysis_mode != "Static Analysis":
        st.caption(
            "Submitted code will be sent to the Groq API. "
            "Do not submit confidential information."
        )

    save_history = st.checkbox(
        "Save this analysis to local history",
        value=True
    )

    if st.button(
            "Run Analysis",
            type="primary",
            use_container_width=True
    ):

        if not code.strip():
            st.warning("Please enter or upload Python code.")

        else:

            with st.spinner("Analyzing source code..."):

                start_time = time.perf_counter()

                if analysis_mode == "Static Analysis":
                    results = analyze_code(code)

                elif analysis_mode == "AI Analysis":
                    results = analyze_ai(code)

                else:
                    results = analyze_hybrid(code)

                end_time = time.perf_counter()

                results["execution_time"] = round(
                    end_time - start_time, 3
                )

                if save_history:
                    save_analysis(
                        code,
                        analysis_mode,
                        results
                    )

                st.session_state["last_results"] = results
                st.session_state["last_mode"] = analysis_mode
                st.session_state["last_date"] = datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

    # Keep results visible after interface updates
    if "last_results" in st.session_state:

        results = st.session_state["last_results"]
        mode = st.session_state["last_mode"]

        st.divider()
        st.subheader("3. Analysis Results")
        st.caption(f"Analysis Method: {mode}")

        findings = results.get("findings", [])

        if not results["success"]:
            status = "Failed"
        elif results.get("errors"):
            status = "Partial"
        else:
            status = "Completed"

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Findings", len(findings))

        col2.metric(
            "Execution Time",
            f'{results["execution_time"]:.3f} s'
        )

        col3.metric("Status", status)

        if mode == "Hybrid Analysis":

            col4, col5 = st.columns(2)

            col4.metric(
                "Static Findings",
                results.get("static_count", 0)
            )

            col5.metric(
                "AI Findings",
                results.get("ai_count", 0)
            )

        if status == "Completed":
            st.success("Analysis completed successfully.")

        elif status == "Partial":
            st.warning("Only part of the analysis completed.")

        else:
            st.error("Analysis failed.")

        if results.get("error"):
            st.error(results["error"])

        for error in results.get("errors", []):
            st.warning(error)

        if findings:

            st.subheader("Detected Issues")

            display_findings(findings)

        elif status == "Completed":
            st.success("No potential issues were reported.")

        st.caption(
            "Findings may include false positives, "
            "code-quality warnings, and duplicate reports. "
            "Review suggested fixes before applying them."
        )

        st.download_button(
            label="Download Analysis Report",
            data=json.dumps(
                {
                    "analysis_mode": mode,
                    "results": results
                },
                indent=4
            ),
            file_name="analysis_report.json",
            mime="application/json"
        )

        st.download_button(
            label="Download PDF Report",
            data=generate_pdf(
                mode,
                results,
                st.session_state.get("last_date")
            ),
            file_name="CodeGuard_Analysis_Report.pdf",
            mime="application/pdf",
            use_container_width=True
        )




# Analysis history page
elif page == "Analytics":

    show_analytics()
elif page == "Analysis History":

    st.title("Analysis History")
    st.write("Review previously saved analyses.")

    history = get_history()

    st.metric("Total Saved Analyses", len(history))

    if not history:
        st.info("No previous analyses found.")

    else:

        for record in history:

            with st.expander(
                    f'#{record["id"]} | '
                    f'{record["analysis_mode"]} | '
                    f'{record["analysis_date"]}'
            ):

                results = json.loads(record["findings"])

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Findings",
                    record["issue_count"]
                )

                col2.metric(
                    "Status",
                    record["status"]
                )

                execution_time = results.get("execution_time")

                col3.metric(
                    "Execution Time",
                    f"{execution_time:.3f} s"
                    if execution_time is not None
                    else "N/A"
                )

                st.markdown("**Submitted Source Code**")

                st.code(
                    record["source_code"],
                    language="python"
                )

                st.markdown("**Saved Findings**")

                display_findings(
                    results.get("findings", []),
                    key_prefix=f'history_{record["id"]}'
                )

                if results.get("error"):
                    st.warning(results["error"])

                for error in results.get("errors", []):
                    st.warning(error)

                st.download_button(
                    "Download Report",
                    data=json.dumps(results, indent=4),
                    file_name=f'analysis_{record["id"]}.json',
                    mime="application/json",
                    key=f'download_{record["id"]}'
                )

                st.download_button(
                    label="Download PDF Report",
                    data=generate_pdf(
                        record["analysis_mode"],
                        results,
                        record["analysis_date"]
                    ),
                    file_name=f'CodeGuard_Report_{record["id"]}.pdf',
                    mime="application/pdf",
                    key=f'pdf_{record["id"]}'
                )


                if st.button(
                        "Delete Analysis",
                        key=f'delete_{record["id"]}'
                ):

                    delete_analysis(record["id"])
                    st.rerun()

elif page == "Bug Hunter":

    show_bug_hunter()
# About page
elif page == "About":

    st.title("About the Project")

    st.subheader(
        "AI-Assisted Bug Detection and Explanation System"
    )

    st.write("""
        This application was developed as a software
        engineering capstone project to investigate
        the effectiveness of static analysis,
        large language model analysis, and a hybrid
        approach for detecting software defects.
    """)

    st.subheader("Project Objectives")

    st.markdown("""
        - Detect potential defects in Python source code.
        - Generate explanations and suggested corrections.
        - Compare three software analysis approaches.
        - Measure analysis execution time.
        - Maintain a history of previous analyses.
    """)

    st.subheader("Limitations")

    st.markdown("""
        - Currently supports Python source code only.
        - AI analysis requires an internet connection.
        - AI-generated findings may be inaccurate.
        - Hybrid analysis may report duplicate findings.
        - Local analysis history is not encrypted.
        - Detection of every software defect is not guaranteed.
    """)

    st.divider()

    st.caption(
        "University of Central Arkansas | CSCI 4490"
    )
