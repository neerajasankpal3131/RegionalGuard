
from flask import Blueprint, render_template, request

from app.services.url_analyzer import analyze_url
from database.database import get_connection


url_checker = Blueprint("url_checker", __name__)


# =========================================================
# URL CHECKER PAGE
# =========================================================

@url_checker.route("/check-url")
def check_url():
    return render_template("url_checker.html")


# =========================================================
# ANALYZE URL
# =========================================================

@url_checker.route("/analyze-url", methods=["POST"])
def analyze_url_route():

    url = request.form.get("url", "").strip()

    if not url:
        return render_template(
            "url_checker.html",
            error="Please enter a URL to analyze."
        )

    # Analyze the submitted URL
    try:
        result = analyze_url(url)

        if not isinstance(result, dict):
            raise ValueError("URL analyzer returned an invalid result.")

    except Exception as error:
        print("URL ANALYSIS ERROR:", error)

        return render_template(
            "url_checker.html",
            error="Unable to analyze this URL. Please try again."
        )

    result["source"] = "URL Analysis"

    # Save the analysis in scan history
    connection = None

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
            result.get("category", "General"),
            result.get("risk_level", "Caution"),
            result.get("score", 0),
            result.get("confidence", 0),
            url
        ))

        connection.commit()

    except Exception as error:
        print("URL DATABASE ERROR:", error)

    finally:
        if connection:
            connection.close()

    # Display analysis result
    return render_template(
        "url_analysis.html",
        result=result
    )
