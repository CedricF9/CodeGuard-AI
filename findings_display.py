
import streamlit as st
import html


SEVERITY_COLORS = {
    "High": "#F85149",
    "Medium": "#D29922",
    "Low": "#3FB950",
    "Unknown": "#8B949E"
}


def get_severity(issue):

    severity = str(
        issue.get("severity", issue.get("type", "Unknown"))
    ).lower()

    if severity in ["high", "error", "fatal", "critical"]:
        return "High"

    elif severity in ["medium", "warning"]:
        return "Medium"

    elif severity in ["low", "convention", "refactor", "info"]:
        return "Low"

    return "Unknown"


def get_source(issue):

    if "source" in issue:
        return issue["source"]

    if "symbol" in issue or "message-id" in issue:
        return "Pylint"

    return "AI"


def display_findings(findings, key_prefix="results"):

    if not findings:
        st.info("No findings to display.")
        return

    # Count findings by severity
    high = sum(
        get_severity(issue) == "High"
        for issue in findings
    )

    medium = sum(
        get_severity(issue) == "Medium"
        for issue in findings
    )

    low = sum(
        get_severity(issue) == "Low"
        for issue in findings
    )

    unknown = len(findings) - high - medium - low

    st.markdown("### Severity Overview")

    col1, col2, col3, col4 = st.columns(4)

    cards = [
        (col1, "Total Findings", len(findings), "#58A6FF"),
        (col2, "High Severity", high, "#F85149"),
        (col3, "Medium Severity", medium, "#D29922"),
        (col4, "Low Severity", low, "#3FB950")
    ]


    for column, label, count, color in cards:

        with column:

            st.markdown(
                f'<div style="background-color:#161B22;'
                f'border:1px solid #30363D;'
                f'border-radius:12px;padding:20px;">'
                f'<p style="color:#8B949E;margin:0;'
                f'font-size:14px;">{label}</p>'
                f'<h2 style="color:{color};margin:8px 0 0 0;'
                f'font-size:32px;">{count}</h2>'
                f'</div>',
                unsafe_allow_html=True
            )

    if unknown:
        st.caption(f"Unclassified findings: {unknown}")

    st.caption(
        "Pylint categories are mapped to approximate "
        "severity levels for display purposes."
    )

    st.divider()

    # Search and filter controls
    st.markdown("### Filter Findings")

    search = st.text_input(
        "Search findings",
        placeholder="Search by message or explanation...",
        key=f"{key_prefix}_search"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        severity_filter = st.selectbox(
            "Severity",
            ["All", "High", "Medium", "Low", "Unknown"],
            key=f"{key_prefix}_severity"
        )

    with col2:

        source_filter = st.selectbox(
            "Source",
            ["All", "Pylint", "AI"],
            key=f"{key_prefix}_source"
        )

    with col3:

        sort_option = st.selectbox(
            "Sort By",
            ["Severity", "Line Number"],
            key=f"{key_prefix}_sort"
        )

    filtered = []

    for issue in findings:

        severity = get_severity(issue)
        source = get_source(issue)

        if severity_filter != "All":
            if severity != severity_filter:
                continue

        if source_filter != "All":
            if source != source_filter:
                continue

        searchable_text = " ".join([
            str(issue.get("message", "")),
            str(issue.get("explanation", "")),
            str(issue.get("suggestion", "")),
            str(issue.get("type", ""))
        ]).lower()

        if search.lower() not in searchable_text:
            continue

        filtered.append(issue)

    # Sort the findings
    severity_order = {
        "High": 0,
        "Medium": 1,
        "Low": 2,
        "Unknown": 3
    }

    if sort_option == "Severity":

        filtered.sort(
            key=lambda issue:
            severity_order[get_severity(issue)]
        )

    else:

        def line_number(issue):
            try:
                return int(issue.get("line"))
            except (TypeError, ValueError):
                return float("inf")

        filtered.sort(key=line_number)

    st.caption(
        f"Showing {len(filtered)} of {len(findings)} findings"
    )

    if not filtered:
        st.info("No findings match your filters.")
        return

    # Display individual finding cards
    for issue in filtered:

        severity = get_severity(issue)
        source = get_source(issue)
        color = SEVERITY_COLORS[severity]

        message = html.escape(
            str(issue.get("message", "Unknown issue"))
        )

        line = html.escape(
            str(issue.get("line", "Unknown"))
        )
        safe_source = html.escape(str(source))


        st.markdown(
            f'<div style="'
            f'background-color:#161B22;'
            f'border:1px solid #30363D;'
            f'border-left:5px solid {color};'
            f'border-radius:10px;'
            f'padding:18px;'
            f'margin-top:15px;">'

            f'<span style="'
            f'color:{color};'
            f'font-weight:bold;'
            f'font-size:13px;">'
            f'{severity.upper()} SEVERITY'
            f'</span>'

            f'<span style="'
            f'color:#8B949E;'
            f'float:right;'
            f'font-size:13px;">'
            f'{safe_source} | Line {line}'
            f'</span>'

            f'<h4 style="'
            f'color:#F0F6FC;'
            f'margin-top:12px;'
            f'margin-bottom:0;">'
            f'{message}'
            f'</h4>'

            f'</div>',
            unsafe_allow_html=True
        )

        with st.expander("View Details and Suggested Fix"):

            st.write(
                "Issue Type:",
                issue.get("type", "Unknown")
            )

            st.write("Source:", source)

            st.write(
                "Line:",
                issue.get("line", "Unknown")
            )

            if "column" in issue:
                st.write("Column:", issue["column"])

            if "symbol" in issue:
                st.write("Pylint Symbol:", issue["symbol"])

            if "explanation" in issue:

                st.markdown("**Explanation**")
                st.write(issue["explanation"])

            if "suggestion" in issue:

                st.markdown("**Suggested Fix**")
                st.success(issue["suggestion"])

            elif source == "Pylint":

                st.info(
                    "Review the Pylint diagnostic "
                    "and the affected line of code."
                )
