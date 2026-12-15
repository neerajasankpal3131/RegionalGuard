from flask import Blueprint, render_template, request

from app.services.news_service import get_current_news
from app.services.risk_analyzer import analyze_message
from app.services.news_verification import verify_news_claim

from database.database import get_connection


news_verification = Blueprint("news_verification", __name__)


# =========================================================
# NEWS VERIFICATION PAGE
# =========================================================

@news_verification.route("/real-world-news")
def real_world_news():

    category = request.args.get("category", "general")
    language = request.args.get("language", "en")

    news = get_current_news(
        category=category,
        language=language,
        page_size=12
    )

    return render_template(
        "real_world_news.html",
        news=news,
        selected_category=category,
        selected_language=language
    )


# =========================================================
# ANALYZE NEWS / CLAIM
# =========================================================

@news_verification.route("/analyze-news", methods=["POST"])
def analyze_news():

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    source_url = request.form.get("url", "").strip()

    article_text = f"{title}. {description}"

    # -----------------------------------------------------
    # Risk Analysis
    # -----------------------------------------------------

    result = analyze_message(
        article_text,
        "detect"
    )

    result["source"] = "Real-World News"
    result["article_title"] = title
    result["article_url"] = source_url

    # -----------------------------------------------------
    # News Verification
    # -----------------------------------------------------

    try:

        verification = verify_news_claim(
            title,
            description
        )

        result["verification"] = verification

    except Exception as error:

        print("News Verification Error:", error)

        result["verification"] = {
            "claim": title,
            "related_articles": [],
            "source_agreement": 0,
            "status": "Needs Verification",
            "level": "caution",
            "message": (
                "Claim verification could not be completed. "
                "Please verify this information using an official "
                "or trusted source."
            ),
            "sources_found": 0
        }

    # -----------------------------------------------------
    # Save to Scan History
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
            "News",
            result.get("language", "detect"),
            result.get("category", ""),
            result.get("risk_level", ""),
            result.get("score", 0),
            result.get("confidence", 0),
            article_text
        ))

        connection.commit()
        connection.close()

    except Exception as error:

        print("News Analysis Database Error:", error)

    # -----------------------------------------------------
    # Show Result
    # -----------------------------------------------------

    return render_template(
        "result.html",
        result=result
    )