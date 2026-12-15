from flask import Blueprint, render_template, request

from app.services.risk_analyzer import analyze_message
from app.services.language_service import detect_language
from app.services.news_verification import verify_news_claim

from database.database import get_connection


# =========================================================
# SOCIAL MEDIA BLUEPRINT
# =========================================================

social_media = Blueprint(
    "social_media",
    __name__
)


# =========================================================
# SOCIAL MEDIA PAGE
# =========================================================

@social_media.route("/social-post")
def social_post():

    return render_template(
        "social_media.html"
    )


# =========================================================
# ANALYZE SOCIAL MEDIA POST
# =========================================================

@social_media.route(
    "/analyze-social-post",
    methods=["POST"]
)
def analyze_social_post():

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
            "social_media.html",
            error="Please enter a social media post to analyze."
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
        print("LANGUAGE DETECTION ERROR")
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
        print("SOCIAL MEDIA ANALYSIS ERROR")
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
    # ADD SOCIAL MEDIA INFORMATION
    # =====================================================

    result["source"] = "Social Media"

    result["platform"] = platform

    result["social_media_message"] = message


    # =====================================================
    # NEWS / CLAIM VERIFICATION
    # =====================================================

    try:

        verification = verify_news_claim(
            message,
            ""
        )

        result["verification"] = verification

    except Exception as error:

        print()
        print("===================================")
        print("SOCIAL MEDIA NEWS VERIFICATION ERROR")
        print("===================================")
        print(error)
        print("===================================")

        result["verification"] = {

            "claim": message,

            "related_articles": [],

            "source_agreement": 0,

            "claim_match": 0,

            "status": "Needs Verification",

            "level": "caution",

            "message": (
                "RegionalGuard could not complete "
                "related-news verification. "
                "Please verify this claim using "
                "an official or trusted source."
            ),

            "sources_found": 0
        }


    # =====================================================
    # SAVE SOCIAL MEDIA SCAN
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
                "Social Media",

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
        print("SOCIAL MEDIA SCAN SAVED")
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
        print("SOCIAL MEDIA DATABASE ERROR")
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