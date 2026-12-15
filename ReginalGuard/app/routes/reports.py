
import csv
import io

from datetime import date, datetime
from collections import Counter

from flask import (
    Blueprint,
    render_template,
    request,
    make_response,
    send_file
)

from database.database import get_connection


# =========================================================
# REPORTS BLUEPRINT
# =========================================================

reports = Blueprint(
    "reports",
    __name__
)


# =========================================================
# FETCH SCANS WITH OPTIONAL DATE FILTER
# =========================================================

def get_report_data():

    start_date = request.args.get(
        "start_date", ""
    ).strip()

    end_date = request.args.get(
        "end_date", ""
    ).strip()

    filter_error = None

    # Validate dates
    try:

        if start_date:
            date.fromisoformat(start_date)

        if end_date:
            date.fromisoformat(end_date)

        if start_date and end_date and start_date > end_date:
            raise ValueError

    except ValueError:

        filter_error = "Please enter a valid date range."

        start_date = ""
        end_date = ""

    # Build SQL query
    query = """
        SELECT *
        FROM scan_history
        WHERE 1 = 1
    """

    parameters = []

    if start_date:

        query += """
            AND DATE(created_at) >= ?
        """

        parameters.append(start_date)

    if end_date:

        query += """
            AND DATE(created_at) <= ?
        """

        parameters.append(end_date)

    query += """
        ORDER BY id DESC
    """

    # Database connection
    connection = get_connection()

    try:

        scans = connection.execute(
            query,
            parameters
        ).fetchall()

    finally:

        connection.close()

    return (
        scans,
        start_date,
        end_date,
        filter_error
    )


# =========================================================
# CALCULATE SUMMARY STATISTICS
# =========================================================

def calculate_summary(scans):

    total_scans = len(scans)

    high_risk = sum(
        1
        for scan in scans
        if scan["risk_level"] == "High Risk"
    )

    caution = sum(
        1
        for scan in scans
        if scan["risk_level"] == "Caution"
    )

    safe = sum(
        1
        for scan in scans
        if scan["risk_level"] == "Safe"
    )

    return {
        "total_scans": total_scans,
        "high_risk": high_risk,
        "caution": caution,
        "safe": safe
    }


# =========================================================
# CALCULATE REPORT OVERVIEW
# =========================================================

def calculate_report_overview(
    scans,
    summary,
    start_date,
    end_date
):

    total = summary["total_scans"]

    # Report generation date and time
    generated_at = datetime.now().strftime(
        "%d %B %Y, %I:%M %p"
    )

    # Selected report period
    if start_date or end_date:

        report_period = (
            f"{start_date or 'Beginning'} "
            f"to "
            f"{end_date or 'Present'}"
        )

    else:

        report_period = "All available dates"

    # Risk distribution
    risk_distribution = []

    risk_levels = [
        ("High Risk", summary["high_risk"]),
        ("Caution", summary["caution"]),
        ("Safe", summary["safe"])
    ]

    for name, count in risk_levels:

        percentage = (
            round((count / total) * 100, 1)
            if total > 0
            else 0
        )

        risk_distribution.append({

            "name": name,

            "count": count,

            "percentage": percentage

        })

    # Category distribution
    category_counts = Counter(
        (
            scan["category"]
            if scan["category"]
            else "General"
        )
        for scan in scans
    )

    category_distribution = [

        {
            "name": category,
            "count": count
        }

        for category, count in category_counts.most_common()

    ]

    # Most common category
    if category_counts:

        top_category = category_counts.most_common(1)[0][0]

    else:

        top_category = "No data"

    # Most common risk level
    if total > 0:

        most_common_risk = max(
            risk_levels,
            key=lambda item: item[1]
        )[0]

    else:

        most_common_risk = "No data"

    # Automatic insights
    insights = []

    if total > 0:

        insights.append(
            f"{most_common_risk} is the most frequent risk level "
            f"with {dict(risk_levels)[most_common_risk]} scan records."
        )

        insights.append(
            f"{top_category} is the most frequently detected "
            f"scan category with {category_counts[top_category]} records."
        )

        high_percentage = round(
            (summary["high_risk"] / total) * 100,
            1
        )

        insights.append(
            f"{summary['high_risk']} scans were classified as High Risk, "
            f"representing {high_percentage}% of all records."
        )

    else:

        insights = [

            "No scan records are available for this report.",

            "Category insights will appear when scan records are available.",

            "Risk distribution will be calculated after scans are recorded."

        ]

    return {

        "generated_at": generated_at,

        "report_period": report_period,

        "total_records": total,

        "risk_distribution": risk_distribution,

        "top_category": top_category,

        "most_common_risk": most_common_risk,

        "category_distribution": category_distribution,

        "insights": insights

    }


# =========================================================
# REPORTS PAGE
# =========================================================

@reports.route("/reports")
def reports_page():

    (
        scans,
        start_date,
        end_date,
        filter_error
    ) = get_report_data()

    summary = calculate_summary(scans)

    overview = calculate_report_overview(
        scans,
        summary,
        start_date,
        end_date
    )

    return render_template(

        "reports.html",

        scans=scans,

        start_date=start_date,

        end_date=end_date,

        filter_error=filter_error,

        total_scans=summary["total_scans"],

        high_risk=summary["high_risk"],

        caution=summary["caution"],

        safe=summary["safe"],

        overview=overview

    )


# =========================================================
# CSV EXPORT
# =========================================================

@reports.route("/reports/export/csv")
def export_reports_csv():

    (
        scans,
        start_date,
        end_date,
        filter_error
    ) = get_report_data()

    if filter_error:

        return (
            "Invalid date range. Please try again.",
            400
        )

    output = io.StringIO()

    writer = csv.writer(output)

    # CSV heading
    writer.writerow([

        "Scan ID",
        "Scan Type",
        "Language",
        "Category",
        "Risk Level",
        "Score",
        "Confidence",
        "Date"

    ])

    # CSV records
    for scan in scans:

        writer.writerow([

            scan["id"],

            scan["scan_type"],

            scan["language"] or "",

            scan["category"] or "General",

            scan["risk_level"] or "",

            (
                scan["score"]
                if scan["score"] is not None
                else ""
            ),

            (
                scan["confidence"]
                if scan["confidence"] is not None
                else ""
            ),

            scan["created_at"] or ""

        ])

    # UTF-8 BOM helps Excel recognize Unicode text
    response = make_response(
        "\ufeff" + output.getvalue()
    )

    response.headers["Content-Disposition"] = (
        "attachment; filename=RegionalGuard_Security_Report.csv"
    )

    response.headers["Content-Type"] = (
        "text/csv; charset=utf-8"
    )

    return response


# =========================================================
# PDF EXPORT
# =========================================================

@reports.route("/reports/export/pdf")
def export_reports_pdf():

    (
        scans,
        start_date,
        end_date,
        filter_error
    ) = get_report_data()

    if filter_error:

        return (
            "Invalid date range. Please try again.",
            400
        )

    # Import ReportLab
    try:

        from reportlab.lib import colors

        from reportlab.lib.pagesizes import (
            A4,
            landscape
        )

        from reportlab.lib.styles import (
            getSampleStyleSheet,
            ParagraphStyle
        )

        from reportlab.lib.enums import TA_CENTER

        from reportlab.lib.units import mm

        from reportlab.platypus import (
            SimpleDocTemplate,
            Paragraph,
            Spacer,
            Table,
            TableStyle
        )

    except ImportError:

        return (
            "PDF export requires ReportLab. "
            "Install it using: pip install reportlab",
            500
        )

    # Calculate summary
    summary = calculate_summary(scans)

    overview = calculate_report_overview(
        scans,
        summary,
        start_date,
        end_date
    )

    # PDF buffer
    pdf_buffer = io.BytesIO()

    document = SimpleDocTemplate(

        pdf_buffer,

        pagesize=landscape(A4),

        rightMargin=12 * mm,
        leftMargin=12 * mm,

        topMargin=12 * mm,
        bottomMargin=12 * mm

    )

    styles = getSampleStyleSheet()

    # =====================================================
    # PDF STYLES
    # =====================================================

    title_style = ParagraphStyle(

        "ReportTitle",

        parent=styles["Title"],

        fontSize=21,

        textColor=colors.HexColor("#111827"),

        alignment=TA_CENTER,

        spaceAfter=8

    )

    subtitle_style = ParagraphStyle(

        "ReportSubtitle",

        parent=styles["Normal"],

        fontSize=9,

        textColor=colors.HexColor("#6B7280"),

        alignment=TA_CENTER,

        spaceAfter=14

    )

    cell_style = ParagraphStyle(

        "TableCell",

        parent=styles["Normal"],

        fontSize=7,

        leading=9,

        wordWrap="CJK"

    )

    # =====================================================
    # PDF CONTENT
    # =====================================================

    story = []

    story.append(
        Paragraph(
            "RegionalGuard Security Report",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Scan history and digital threat analysis summary",
            subtitle_style
        )
    )

    # Report information
    story.append(
        Paragraph(
            f"<b>Report period:</b> {overview['report_period']}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Generated on:</b> {overview['generated_at']}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 10))

    # =====================================================
    # SUMMARY TABLE
    # =====================================================

    summary_data = [

        [
            "Total Scans",
            "High Risk",
            "Caution",
            "Safe"
        ],

        [
            str(summary["total_scans"]),
            str(summary["high_risk"]),
            str(summary["caution"]),
            str(summary["safe"])
        ]

    ]

    summary_table = Table(

        summary_data,

        colWidths=[65 * mm] * 4

    )

    summary_table.setStyle(

        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#EEF2FF")
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.HexColor("#374151")
            ),

            (
                "FONTNAME",
                (0, 0),
                (-1, -1),
                "Helvetica-Bold"
            ),

            (
                "FONTSIZE",
                (0, 0),
                (-1, -1),
                9
            ),

            (
                "ALIGN",
                (0, 0),
                (-1, -1),
                "CENTER"
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.HexColor("#E5E7EB")
            ),

            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                9
            ),

            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                9
            )

        ])

    )

    story.append(summary_table)

    story.append(Spacer(1, 16))

    # =====================================================
    # REPORT INSIGHTS
    # =====================================================

    story.append(
        Paragraph(
            "Report Insights",
            styles["Heading2"]
        )
    )

    for insight in overview["insights"]:

        story.append(
            Paragraph(
                f"• {insight}",
                styles["Normal"]
            )
        )

        story.append(Spacer(1, 5))

    story.append(Spacer(1, 10))

    # =====================================================
    # CATEGORY DISTRIBUTION
    # =====================================================

    story.append(
        Paragraph(
            "Category Distribution",
            styles["Heading2"]
        )
    )

    category_data = [
        ["Category", "Number of Scans"]
    ]

    for category in overview["category_distribution"]:

        category_data.append([

            str(category["name"]),

            str(category["count"])

        ])

    if not overview["category_distribution"]:

        category_data.append([
            "No category data",
            "0"
        ])

    category_table = Table(
        category_data,
        colWidths=[100 * mm, 45 * mm]
    )

    category_table.setStyle(

        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#EEF2FF")
            ),

            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),

            (
                "FONTSIZE",
                (0, 0),
                (-1, -1),
                8
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.4,
                colors.HexColor("#E5E7EB")
            ),

            (
                "PADDING",
                (0, 0),
                (-1, -1),
                7
            )

        ])

    )

    story.append(category_table)

    story.append(Spacer(1, 18))

    # =====================================================
    # DETAILED SCAN RECORDS
    # =====================================================

    story.append(
        Paragraph(
            "Detailed Scan Records",
            styles["Heading2"]
        )
    )

    table_data = [[

        "ID",
        "Type",
        "Language",
        "Category",
        "Risk Level",
        "Score",
        "Confidence",
        "Date"

    ]]

    for scan in scans:

        table_data.append([

            str(scan["id"]),

            Paragraph(
                str(scan["scan_type"] or "—"),
                cell_style
            ),

            Paragraph(
                str(scan["language"] or "—"),
                cell_style
            ),

            Paragraph(
                str(scan["category"] or "General"),
                cell_style
            ),

            Paragraph(
                str(scan["risk_level"] or "—"),
                cell_style
            ),

            str(
                scan["score"]
                if scan["score"] is not None
                else "—"
            ),

            str(
                f'{scan["confidence"]}%'
                if scan["confidence"] is not None
                else "—"
            ),

            Paragraph(
                str(scan["created_at"] or "—"),
                cell_style
            )

        ])

    if not scans:

        table_data.append([

            "—",
            "No scan records",
            "—",
            "—",
            "—",
            "—",
            "—",
            "—"

        ])

    report_table = Table(

        table_data,

        colWidths=[

            13 * mm,
            28 * mm,
            25 * mm,
            35 * mm,
            27 * mm,
            18 * mm,
            23 * mm,
            48 * mm

        ],

        repeatRows=1

    )

    report_table.setStyle(

        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#111827")
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),

            (
                "FONTSIZE",
                (0, 0),
                (-1, -1),
                7
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.4,
                colors.HexColor("#E5E7EB")
            ),

            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),

            (
                "ROWBACKGROUNDS",
                (0, 1),
                (-1, -1),
                [
                    colors.white,
                    colors.HexColor("#F9FAFB")
                ]
            ),

            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                6
            ),

            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                6
            )

        ])

    )

    story.append(report_table)

    # =====================================================
    # BUILD PDF
    # =====================================================

    document.build(story)

    pdf_buffer.seek(0)

    return send_file(

        pdf_buffer,

        mimetype="application/pdf",

        as_attachment=True,

        download_name="RegionalGuard_Security_Report.pdf"

    )
