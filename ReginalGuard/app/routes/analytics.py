
from flask import Blueprint, render_template, request
from database.database import get_connection
from datetime import date, datetime, timedelta


# =========================================================
# ANALYTICS BLUEPRINT
# =========================================================

analytics = Blueprint("analytics", __name__)


# =========================================================
# ANALYTICS PAGE
# =========================================================

@analytics.route("/analytics")
def analytics_page():

    # -----------------------------------------------------
    # READ DATE FILTERS
    # -----------------------------------------------------

    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    error = None
    valid_start = None
    valid_end = None

    try:
        if start_date:
            valid_start = datetime.strptime(
                start_date, "%Y-%m-%d"
            ).date()

        if end_date:
            valid_end = datetime.strptime(
                end_date, "%Y-%m-%d"
            ).date()

        if valid_start and valid_end and valid_start > valid_end:
            error = "Start date cannot be later than end date."
            valid_start = None
            valid_end = None
            start_date = ""
            end_date = ""

    except ValueError:
        error = "Please enter valid dates."
        valid_start = None
        valid_end = None
        start_date = ""
        end_date = ""

    # -----------------------------------------------------
    # DATABASE QUERY
    # -----------------------------------------------------

    connection = get_connection()

    try:

        query = """
            SELECT *
            FROM scan_history
            WHERE 1 = 1
        """

        parameters = []

        if valid_start:
            query += " AND DATE(created_at) >= ?"
            parameters.append(valid_start.isoformat())

        if valid_end:
            query += " AND DATE(created_at) <= ?"
            parameters.append(valid_end.isoformat())

        query += " ORDER BY id DESC"

        scans = connection.execute(
            query, parameters
        ).fetchall()

    finally:
        connection.close()

    # -----------------------------------------------------
    # BASIC STATISTICS
    # -----------------------------------------------------

    total_scans = len(scans)

    high_risk = sum(
        1 for scan in scans
        if scan["risk_level"] == "High Risk"
    )

    caution = sum(
        1 for scan in scans
        if scan["risk_level"] == "Caution"
    )

    safe = sum(
        1 for scan in scans
        if scan["risk_level"] == "Safe"
    )

    # -----------------------------------------------------
    # RISK DISTRIBUTION
    # -----------------------------------------------------

    risk_distribution = {
        "Safe": safe,
        "Caution": caution,
        "High Risk": high_risk
    }

    # -----------------------------------------------------
    # SCAN TYPE DISTRIBUTION
    # -----------------------------------------------------

    scan_types = [
        "Message",
        "Screenshot",
        "URL",
        "News",
        "Social Media",
        "Forwarded Message"
    ]

    scan_type_distribution = {
        scan_type: sum(
            1 for scan in scans
            if scan["scan_type"] == scan_type
        )
        for scan_type in scan_types
    }

    # -----------------------------------------------------
    # LANGUAGE DISTRIBUTION
    # -----------------------------------------------------

    languages = [
        "English",
        "Hindi",
        "Marathi",
        "Hinglish"
    ]

    language_distribution = {
        language: sum(
            1 for scan in scans
            if scan["language"] == language
        )
        for language in languages
    }

    # -----------------------------------------------------
    # ACTIVITY DATA PREPARATION
    # -----------------------------------------------------

    today = date.today()

    daily_counts = {}
    weekly_counts = {}
    monthly_counts = {}

    for scan in scans:

        created_at = scan["created_at"]

        if not created_at:
            continue

        try:
            scan_date = datetime.strptime(
                str(created_at)[:10], "%Y-%m-%d"
            ).date()
        except ValueError:
            continue

        # Daily
        daily_key = scan_date.isoformat()
        daily_counts[daily_key] = (
            daily_counts.get(daily_key, 0) + 1
        )

        # Weekly
        weekly_key = scan_date.strftime("%Y-%W")
        weekly_counts[weekly_key] = (
            weekly_counts.get(weekly_key, 0) + 1
        )

        # Monthly
        monthly_key = scan_date.strftime("%Y-%m")
        monthly_counts[monthly_key] = (
            monthly_counts.get(monthly_key, 0) + 1
        )

    # -----------------------------------------------------
    # DAILY ACTIVITY
    # -----------------------------------------------------

    if valid_start or valid_end:

        activity_start = (
            valid_start
            or min(
                (
                    datetime.strptime(key, "%Y-%m-%d").date()
                    for key in daily_counts
                ),
                default=today
            )
        )

        activity_end = (
            valid_end
            or max(
                (
                    datetime.strptime(key, "%Y-%m-%d").date()
                    for key in daily_counts
                ),
                default=today
            )
        )

        # Avoid an unnecessarily large daily chart.
        # For ranges longer than 90 days, show the most recent
        # 90 days within the selected range.
        if (activity_end - activity_start).days > 89:
            activity_start = activity_end - timedelta(days=89)

        daily_labels = []
        daily_values = []

        current_date = activity_start

        while current_date <= activity_end:

            key = current_date.isoformat()

            daily_labels.append(
                current_date.strftime("%d %b")
            )

            daily_values.append(
                daily_counts.get(key, 0)
            )

            current_date += timedelta(days=1)

    else:

        daily_labels = []
        daily_values = []

        for i in range(6, -1, -1):

            current_date = today - timedelta(days=i)
            key = current_date.isoformat()

            daily_labels.append(
                current_date.strftime("%d %b")
            )

            daily_values.append(
                daily_counts.get(key, 0)
            )

    # -----------------------------------------------------
    # WEEKLY ACTIVITY
    # -----------------------------------------------------

    if valid_start or valid_end:

        weekly_labels = []
        weekly_values = []

        for key in sorted(weekly_counts):

            week_date = datetime.strptime(
                key + "-1", "%Y-%W-%w"
            ).date()

            weekly_labels.append(
                week_date.strftime("%d %b")
            )

            weekly_values.append(
                weekly_counts[key]
            )

    else:

        weekly_labels = []
        weekly_values = []

        current_week = today - timedelta(
            days=today.weekday()
        )

        for i in range(7, -1, -1):

            week_start = current_week - timedelta(weeks=i)
            key = week_start.strftime("%Y-%W")

            weekly_labels.append(
                week_start.strftime("%d %b")
            )

            weekly_values.append(
                weekly_counts.get(key, 0)
            )

    # -----------------------------------------------------
    # MONTHLY ACTIVITY
    # -----------------------------------------------------

    if valid_start or valid_end:

        monthly_labels = []
        monthly_values = []

        for key in sorted(monthly_counts):

            month_date = datetime.strptime(
                key, "%Y-%m"
            ).date()

            monthly_labels.append(
                month_date.strftime("%b %Y")
            )

            monthly_values.append(
                monthly_counts[key]
            )

    else:

        monthly_labels = []
        monthly_values = []

        current_month = today.replace(day=1)

        for i in range(11, -1, -1):

            month_number = current_month.month - i
            year = current_month.year

            while month_number <= 0:
                month_number += 12
                year -= 1

            month_key = f"{year}-{month_number:02d}"

            monthly_labels.append(
                date(year, month_number, 1).strftime("%b %Y")
            )

            monthly_values.append(
                monthly_counts.get(month_key, 0)
            )

    # -----------------------------------------------------
    # SCAN ACTIVITY CHART DATA
    # -----------------------------------------------------

    scan_activity = {
        "daily": {
            "labels": daily_labels,
            "values": daily_values
        },
        "weekly": {
            "labels": weekly_labels,
            "values": weekly_values
        },
        "monthly": {
            "labels": monthly_labels,
            "values": monthly_values
        }
    }

    # -----------------------------------------------------
    # RENDER ANALYTICS
    # -----------------------------------------------------

    return render_template(
        "scan_insights.html",

        scans=scans,

        total_scans=total_scans,
        high_risk=high_risk,
        caution=caution,
        safe=safe,

        risk_distribution=risk_distribution,
        scan_type_distribution=scan_type_distribution,
        language_distribution=language_distribution,

        scan_activity=scan_activity,

        start_date=start_date,
        end_date=end_date,
        filter_error=error
    )
