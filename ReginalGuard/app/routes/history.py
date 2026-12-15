from flask import Blueprint, render_template, redirect, url_for
from database.database import get_connection


history = Blueprint("history", __name__)


# ============================================================
# SCAN HISTORY PAGE
# ============================================================

@history.route("/history")
def history_page():

    connection = get_connection()

    scans = connection.execute("""
        SELECT *
        FROM scan_history
        ORDER BY id DESC
    """).fetchall()

    connection.close()


    # ========================================================
    # STATISTICS
    # ========================================================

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


    # ========================================================
    # RENDER HISTORY PAGE
    # ========================================================

    return render_template(
        "history.html",
        scans=scans,
        total_scans=total_scans,
        high_risk=high_risk,
        caution=caution,
        safe=safe
    )


# ============================================================
# CLEAR SCAN HISTORY
# ============================================================

@history.route("/clear-history", methods=["POST"])
def clear_history():

    connection = get_connection()

    connection.execute("""
        DELETE FROM scan_history
    """)

    connection.commit()
    connection.close()

    return redirect(url_for("history.history_page"))