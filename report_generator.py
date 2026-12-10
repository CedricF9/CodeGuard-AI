
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)

from findings_display import get_severity, get_source


def generate_pdf(mode, results, analysis_date=None):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=45,
        title="CodeGuard AI - Analysis Report"
    )

    styles = getSampleStyleSheet()

    styles["Title"].textColor = colors.HexColor("#1F6FEB")
    styles["Heading2"].textColor = colors.HexColor("#1F6FEB")

    elements = []

    def safe(value):
        return escape(str(value))

    def add_text(label, value):
        elements.append(
            Paragraph(
                f"<b>{safe(label)}:</b> {safe(value)}",
                styles["BodyText"]
            )
        )

    findings = results.get("findings", [])

    # Report heading
    elements.append(
        Paragraph("CodeGuard AI", styles["Title"])
    )

    elements.append(
        Paragraph(
            "Software Bug Detection Report",
            styles["Heading2"]
        )
    )

    elements.append(
        HRFlowable(
            width="100%",
            thickness=2,
            color=colors.HexColor("#1F6FEB")
        )
    )

    elements.append(Spacer(1, 15))

    # Determine analysis status
    if not results["success"]:
        status = "Failed"
    elif results.get("errors"):
        status = "Partial"
    else:
        status = "Completed"

    add_text("Analysis Method", mode)

    add_text(
        "Analysis Date",
        analysis_date or "Not recorded"
    )

    add_text(
        "Report Generated",
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

    add_text("Status", status)

    duration = results.get("execution_time")

    add_text(
        "Execution Time",
        f"{duration:.3f} seconds"
        if duration is not None
        else "N/A"
    )

    elements.append(Spacer(1, 20))

    # Severity summary
    elements.append(
        Paragraph("Analysis Summary", styles["Heading2"])
    )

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

    summary = [
        ["Total", "High", "Medium", "Low", "Unknown"],
        [len(findings), high, medium, low, unknown]
    ]

    table = Table(
        summary,
        colWidths=[106, 106, 106, 106, 106]
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#161B22")),

        ("TEXTCOLOR", (0, 0), (-1, 0),
         colors.white),

        ("BACKGROUND", (0, 1), (-1, 1),
         colors.HexColor("#F0F4F8")),

        ("TEXTCOLOR", (1, 1), (1, 1),
         colors.HexColor("#C62828")),

        ("TEXTCOLOR", (2, 1), (2, 1),
         colors.HexColor("#B7791F")),

        ("TEXTCOLOR", (3, 1), (3, 1),
         colors.HexColor("#22863A")),

        ("ALIGN", (0, 0), (-1, -1), "CENTER"),

        ("FONTNAME", (0, 0), (-1, -1),
         "Helvetica-Bold"),

        ("FONTSIZE", (0, 1), (-1, 1), 18),

        ("TOPPADDING", (0, 0), (-1, -1), 12),

        ("BOTTOMPADDING", (0, 0), (-1, -1), 12)
    ]))

    elements.append(table)
    elements.append(Spacer(1, 20))

    # Detailed findings
    elements.append(
        Paragraph("Detected Issues", styles["Heading2"])
    )

    if not findings:

        elements.append(
            Paragraph(
                "No findings were returned.",
                styles["BodyText"]
            )
        )

    severity_colors = {
        "High": "#C62828",
        "Medium": "#B7791F",
        "Low": "#22863A",
        "Unknown": "#666666"
    }

    for index, issue in enumerate(findings, start=1):

        severity = get_severity(issue)
        source = get_source(issue)
        color = severity_colors[severity]

        elements.append(
            Paragraph(
                f'<font color="{color}">'
                f'<b>Issue #{index} - {severity} Severity</b>'
                f'</font>',
                styles["Heading3"]
            )
        )

        add_text("Source", source)
        add_text("Line", issue.get("line", "Unknown"))
        add_text("Type", issue.get("type", "Unknown"))
        add_text("Message", issue.get("message", ""))

        if issue.get("explanation"):
            add_text(
                "Explanation",
                issue["explanation"]
            )

        if issue.get("suggestion"):
            add_text(
                "Recommended Fix",
                issue["suggestion"]
            )

        elements.append(Spacer(1, 10))

        elements.append(
            HRFlowable(
                width="100%",
                thickness=0.5,
                color=colors.lightgrey
            )
        )

        elements.append(Spacer(1, 10))

    # Analysis errors
    errors = list(results.get("errors", []))

    if results.get("error"):
        errors.append(results["error"])

    if errors:

        elements.append(
            Paragraph(
                "Analysis Errors",
                styles["Heading2"]
            )
        )

        for error in errors:
            elements.append(
                Paragraph(safe(error), styles["BodyText"])
            )

    # Disclaimer
    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph("Report Limitations", styles["Heading2"])
    )

    elements.append(
        Paragraph(
            "This report contains potential software defects "
            "and code-quality warnings. AI-generated findings "
            "may be inaccurate. Hybrid analysis may contain "
            "duplicate findings. All recommendations should "
            "be reviewed before implementation.",
            styles["BodyText"]
        )
    )

    # Page footer
    def footer(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(colors.grey)

        canvas.drawString(
            40, 25,
            "CodeGuard AI | CSCI 4490 Capstone Project"
        )

        canvas.drawRightString(
            572, 25,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        elements,
        onFirstPage=footer,
        onLaterPages=footer
    )

    pdf_data = buffer.getvalue()
    buffer.close()

    return pdf_data
