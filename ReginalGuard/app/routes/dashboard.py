from flask import Blueprint, render_template

from database.database import get_connection


dashboard = Blueprint("dashboard", __name__)


@dashboard.route("/dashboard")
def dashboard_page():

    connection = get_connection()

    scans = connection.execute("""
        SELECT *
        FROM scan_history
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    # -----------------------------------------
    # TOTAL SCANS
    # -----------------------------------------

    total_scans = len(scans)

    # -----------------------------------------
    # RISK LEVEL COUNTS
    # -----------------------------------------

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

    # -----------------------------------------
    # AVERAGE RISK SCORE
    # -----------------------------------------

    if total_scans > 0:

        risk_score = round(
            sum(
                scan["score"] or 0
                for scan in scans
            ) / total_scans
        )

    else:
        risk_score = 0

    # -----------------------------------------
    # LANGUAGE COUNTS
    # -----------------------------------------

    english_count = 0
    marathi_count = 0
    hindi_count = 0
    hinglish_count = 0

    for scan in scans:

        language = scan["language"]

        if language:

            language = language.lower().strip()

            if language == "english":
                english_count += 1

            elif language == "marathi":
                marathi_count += 1

            elif language == "hindi":
                hindi_count += 1

            elif language == "hinglish":
                hinglish_count += 1

    # -----------------------------------------
    # LANGUAGE PERCENTAGES
    # -----------------------------------------

    if total_scans > 0:

        english_percent = round(
            (english_count / total_scans) * 100
        )

        marathi_percent = round(
            (marathi_count / total_scans) * 100
        )

        hindi_percent = round(
            (hindi_count / total_scans) * 100
        )

        hinglish_percent = round(
            (hinglish_count / total_scans) * 100
        )

    else:

        english_percent = 0
        marathi_percent = 0
        hindi_percent = 0
        hinglish_percent = 0

    # -----------------------------------------
    # THREAT CATEGORY COUNTS
    # -----------------------------------------

    credential_scam_count = sum(
        1
        for scan in scans
        if scan["category"] == "Credential Scam"
    )

    financial_scam_count = sum(
        1
        for scan in scans
        if scan["category"] == "Financial Scam"
    )

    lottery_reward_count = sum(
        1
        for scan in scans
        if scan["category"] == "Lottery / Reward"
    )

    fake_job_count = sum(
        1
        for scan in scans
        if scan["category"] in [
            "Fake Job",
            "Job Scam"
        ]
    )

    # -----------------------------------------
    # SEND DATA TO DASHBOARD
    # -----------------------------------------

    return render_template(
        "dashboard.html",

        scans=scans,

        total_scans=total_scans,

        high_risk=high_risk,

        caution=caution,

        safe=safe,

        risk_score=risk_score,

        english_percent=english_percent,

        marathi_percent=marathi_percent,

        hindi_percent=hindi_percent,

        hinglish_percent=hinglish_percent,

        credential_scam_count=credential_scam_count,

        financial_scam_count=financial_scam_count,

        lottery_reward_count=lottery_reward_count,

        fake_job_count=fake_job_count
    )
