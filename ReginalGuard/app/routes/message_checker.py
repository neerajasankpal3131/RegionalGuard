from flask import Blueprint, render_template, request

from app.services.risk_analyzer import analyze_message
from app.services.language_service import detect_language
from database.database import get_connection


message_checker = Blueprint(
    "message_checker",
    __name__
)


# =========================================================
# CHECK MESSAGE PAGE
# =========================================================

@message_checker.route("/check-message")
def check_message():

    return render_template(
        "message_checker.html"
    )


# =========================================================
# ANALYZE MESSAGE
# =========================================================

@message_checker.route(
    "/analyze-message",
    methods=["POST"]
)
def analyze_message_route():

    message_text = request.form.get(
        "message",
        ""
    ).strip()

    # -----------------------------------------------------
    # EMPTY MESSAGE CHECK
    # -----------------------------------------------------

    if not message_text:

        return render_template(
            "message_checker.html",
            error="Please enter a message to analyze."
        )

    # -----------------------------------------------------
    # AUTOMATIC LANGUAGE DETECTION
    # -----------------------------------------------------

    detected_language = detect_language(
        message_text
    )

    # -----------------------------------------------------
    # MESSAGE ANALYSIS
    # -----------------------------------------------------

    result = analyze_message(
        message_text,
        detected_language
    )

    # Make sure the detected language
    # is shown in the final result.

    result["language"] = detected_language

    # -----------------------------------------------------
    # SAVE SCAN TO DATABASE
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
            "Message",
            detected_language,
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
            message_text
        ))

        connection.commit()

        connection.close()

    except Exception as error:

        print(
            "MESSAGE DATABASE ERROR:",
            error
        )

    # -----------------------------------------------------
    # SHOW ANALYSIS RESULT
    # -----------------------------------------------------

    return render_template(
        "result.html",
        result=result
    )
