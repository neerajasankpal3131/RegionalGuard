from flask import Blueprint, render_template, request, jsonify

from database.database import get_connection


# =========================================================
# SETTINGS BLUEPRINT
# =========================================================

settings = Blueprint(
    "settings",
    __name__
)


# =========================================================
# USER SETTINGS PAGE
# =========================================================

@settings.route("/settings")
@settings.route("/user-settings")
def user_settings():

    return render_template(
        "user_settings.html"
    )


# =========================================================
# SAVE USER SETTINGS
# =========================================================

@settings.route(
    "/save-settings",
    methods=["POST"]
)
def save_settings():

    data = request.get_json()

    name = data.get(
        "name",
        ""
    ).strip()

    email = data.get(
        "email",
        ""
    ).strip()

    language = data.get(
        "language",
        "English"
    )

    scan_notifications = (
        1
        if data.get("scan_notifications")
        else 0
    )

    safety_alerts = (
        1
        if data.get("safety_alerts")
        else 0
    )

    usage_insights = (
        1
        if data.get("usage_insights")
        else 0
    )

    secure_analysis = (
        1
        if data.get("secure_analysis")
        else 0
    )

    analysis_history = (
        1
        if data.get("analysis_history")
        else 0
    )

    connection = get_connection()

    cursor = connection.cursor()

    # -----------------------------------------------------
    # REMOVE PREVIOUS SETTINGS
    # -----------------------------------------------------

    cursor.execute("""
        DELETE FROM user_settings
    """)

    # -----------------------------------------------------
    # SAVE NEW SETTINGS
    # -----------------------------------------------------

    cursor.execute("""
        INSERT INTO user_settings
        (
            name,
            email,
            language,
            scan_notifications,
            safety_alerts,
            usage_insights,
            secure_analysis,
            analysis_history
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        email,
        language,
        scan_notifications,
        safety_alerts,
        usage_insights,
        secure_analysis,
        analysis_history
    ))

    connection.commit()

    connection.close()

    return jsonify({
        "success": True
    })