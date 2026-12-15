from flask import Blueprint, render_template, redirect

from database.database import get_connection


# =========================================================
# SCAN HISTORY BLUEPRINT
# =========================================================

scan_history = Blueprint(
    "scan_history",
    __name__
)


# =========================================================
# SCAN HISTORY
# =========================================================

@scan_history.route("/scan-history")
def scan_history_page():

    connection = get_connection()

    scans = connection.execute("""
        SELECT *
        FROM scan_history
        ORDER BY id DESC
    """).fetchall()

    connection.close()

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

    return render_template(
        "scan_history.html",
        scans=scans,
        total_scans=total_scans,
        high_risk=high_risk,
        caution=caution,
        safe=safe
    )


# =========================================================
# SCAN DETAILS
# =========================================================

@scan_history.route(
    "/scan-details/<int:scan_id>"
)
def scan_details(scan_id):

    connection = get_connection()

    scan = connection.execute("""
        SELECT *
        FROM scan_history
        WHERE id = ?
    """, (scan_id,)).fetchone()

    connection.close()

    if scan is None:

        return "Scan not found", 404

    indicators = []

    return render_template(
        "scan_details.html",
        scan=scan,
        indicators=indicators
    )


# =========================================================
# CLEAR HISTORY
# =========================================================

@scan_history.route(
    "/clear-history",
    methods=["POST"]
)
def clear_history():

    connection = get_connection()

    connection.execute("""
        DELETE FROM scan_history
    """)

    connection.commit()

    connection.close()

    return redirect(
        "/scan-history"
    )