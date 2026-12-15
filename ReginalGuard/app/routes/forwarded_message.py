from flask import Blueprint, render_template, request

from app.services.risk_analyzer import analyze_message
from app.services.language_service import detect_language

from database.database import get_connection


# =========================================================
# FORWARDED MESSAGE BLUEPRINT
# =========================================================

forwarded_message = Blueprint(
    "forwarded_message",
    __name__
)


# =========================================================
# FORWARDED MESSAGE PAGE
# =========================================================

@forwarded_message.route("/forwarded-message")
def forwarded_message_page():

    return render_template(
        "forwarded_message.html"
    )


# =========================================================
# ANALYZE FORWARDED MESSAGE
# =========================================================

@forwarded_message.route(
    "/analyze-forwarded-message",
    methods=["POST"]
)
def analyze_forwarded_message():

    # =====================================================
    # GET FORM DATA
    # =====================================================

    message = request.form.get(
        "message",
        ""
    ).strip()

    platform = request.form.get(
        "platform",
        "Other"
    ).strip()


    # =====================================================
    # EMPTY MESSAGE CHECK
    # =====================================================

    if not message:

        return render_template(
            "forwarded_message.html",
            error=(
                "Please paste a forwarded message "
                "to analyze."
            )
        )


    # =====================================================
    # AUTOMATIC LANGUAGE DETECTION
    # =====================================================

    try:

        detected_language = detect_language(
            message
        )

    except Exception as error:

        print()
        print("===================================")
        print("FORWARDED MESSAGE LANGUAGE ERROR")
        print("===================================")
        print(error)
        print("===================================")

        detected_language = "English"


    # =====================================================
    # AI THREAT ANALYSIS
    # =====================================================

    try:

        result = analyze_message(
            message,
            detected_language
        )

    except Exception as error:

        print()
        print("===================================")
        print("FORWARDED MESSAGE ANALYSIS ERROR")
        print("===================================")
        print(error)
        print("===================================")

        result = {

            "score": 0,

            "risk_level": "Caution",

            "category": "Needs Review",

            "confidence": 0,

            "indicators": [],

            "suspicious_phrases": [],

            "language": detected_language,

            "message": message
        }


    # =====================================================
    # SET FINAL LANGUAGE
    # =====================================================

    result["language"] = detected_language


    # =====================================================
    # ADD FORWARDED MESSAGE INFORMATION
    # =====================================================

    result["source"] = "Forwarded Message"

    result["platform"] = platform

    result["forwarded_message"] = message


    # =====================================================
    # SAVE FORWARDED MESSAGE SCAN
    # =====================================================

    try:

        connection = get_connection()

        cursor = connection.cursor()

        cursor.execute(
            """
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
            """,
            (
                "Forwarded Message",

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

                message
            )
        )

        connection.commit()

        connection.close()

        print()
        print("===================================")
        print("FORWARDED MESSAGE SCAN SAVED")
        print("===================================")
        print(
            "Platform:",
            platform
        )
        print(
            "Language:",
            detected_language
        )
        print(
            "Category:",
            result.get(
                "category",
                ""
            )
        )
        print(
            "Risk:",
            result.get(
                "risk_level",
                ""
            )
        )
        print(
            "Score:",
            result.get(
                "score",
                0
            )
        )
        print("===================================")

    except Exception as error:

        print()
        print("===================================")
        print("FORWARDED MESSAGE DATABASE ERROR")
        print("===================================")
        print(error)
        print("===================================")


    # =====================================================
    # SHOW RESULT PAGE
    # =====================================================

    return render_template(
        "result.html",
        result=result
    )