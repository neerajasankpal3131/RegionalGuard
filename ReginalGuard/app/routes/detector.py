from flask import Blueprint, render_template, request

from app.services.url_analyzer import analyze_url

from database.database import get_connection


detector = Blueprint("detector", __name__)


# =========================================================
# URL ANALYSIS
# =========================================================

@detector.route("/check-url")
def check_url():

    return render_template(
        "url_checker.html"
    )


@detector.route(
    "/analyze-url",
    methods=["POST"]
)
def analyze_url_route():

    url = request.form.get(
        "url",
        ""
    ).strip()

    # -----------------------------------------------------
    # EMPTY URL CHECK
    # -----------------------------------------------------

    if not url:

        return render_template(
            "url_checker.html",
            error="Please enter a URL to analyze."
        )

    # -----------------------------------------------------
    # URL ANALYSIS
    # -----------------------------------------------------

    result = analyze_url(
        url
    )

    result["source"] = "URL Analysis"

    # -----------------------------------------------------
    # SAVE URL SCAN TO DATABASE
    # -----------------------------------------------------

    try:

        connection = get_connection()

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO scan_history
            (
                scan_type,
                language,
                category,
                risk_level,
                score,
                confidence,
                message
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            "URL",
            "English",
            result.get(
                "category",
                ""
            ),
            result.get(
                "risk_level",
                ""
            ),
            result.get(
                "score",
                0
            ),
            result.get(
                "confidence",
                0
            ),
            url
        ))

        connection.commit()

        connection.close()

    except Exception as error:

        print(
            "URL DATABASE ERROR:",
            error
        )

    # -----------------------------------------------------
    # SHOW URL RESULT
    # -----------------------------------------------------

    return render_template(
        "url_analysis.html",
        result=result
    )


# =========================================================
# RESULT PAGE
# =========================================================

@detector.route("/result")
def result():

    return render_template(
        "result.html"
    )
