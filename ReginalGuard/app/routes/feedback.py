
from flask import Blueprint, render_template, request, jsonify

from database.database import get_connection


# =========================================================
# FEEDBACK BLUEPRINT
# =========================================================

feedback = Blueprint("feedback", __name__)


# =========================================================
# USER FEEDBACK PAGE
# =========================================================

@feedback.route("/feedback")
@feedback.route("/user-feedback")
def user_feedback():

    return render_template("user_feedback.html")


# =========================================================
# SUBMIT USER FEEDBACK
# =========================================================

@feedback.route("/submit-feedback", methods=["POST"])
def submit_feedback():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "success": False,
            "message": "Invalid request. Please submit the form again."
        }), 400

    feedback_type = str(
        data.get("feedback_type", "General Feedback")
    ).strip()

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    feedback_text = str(data.get("feedback", "")).strip()

    rating_value = data.get("rating")

    allowed_types = [
        "General Feedback",
        "Detection Accuracy",
        "User Interface",
        "Bug Report",
        "Feature Request"
    ]

    if feedback_type not in allowed_types:

        return jsonify({
            "success": False,
            "message": "Please select a valid feedback type."
        }), 400

    try:

        rating = int(rating_value)

        if rating < 1 or rating > 5:
            raise ValueError

    except (TypeError, ValueError):

        return jsonify({
            "success": False,
            "message": "Please select a rating between 1 and 5."
        }), 400

    if not name or len(name) > 100:

        return jsonify({
            "success": False,
            "message": "Please enter a valid name."
        }), 400

    if not email or len(email) > 150 or "@" not in email:

        return jsonify({
            "success": False,
            "message": "Please enter a valid email address."
        }), 400

    if not feedback_text:

        return jsonify({
            "success": False,
            "message": "Please enter your feedback."
        }), 400

    if len(feedback_text) > 2000:

        return jsonify({
            "success": False,
            "message": "Feedback must not exceed 2000 characters."
        }), 400

    connection = None

    try:

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO user_feedback
            (
                feedback_type,
                rating,
                name,
                email,
                feedback
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            feedback_type,
            rating,
            name,
            email,
            feedback_text
        ))

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Thank you for your feedback! Your response has been submitted successfully."
        }), 200

    except Exception as error:

        print("FEEDBACK DATABASE ERROR:")
        print(error)

        if connection:
            connection.rollback()

        return jsonify({
            "success": False,
            "message": "Unable to save your feedback. Please try again."
        }), 500

    finally:

        if connection:
            connection.close()


# =========================================================
# CONTACT FORM SUBMISSION
# =========================================================

@feedback.route("/submit-contact", methods=["POST"])
def submit_contact():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "success": False,
            "message": "Invalid request. Please try again."
        }), 400

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    subject = str(data.get("subject", "")).strip()
    message = str(data.get("message", "")).strip()

    # -----------------------------------------------------
    # VALIDATION
    # -----------------------------------------------------

    if not name or len(name) > 100:

        return jsonify({
            "success": False,
            "message": "Please enter a valid name."
        }), 400

    if not email or len(email) > 150 or "@" not in email:

        return jsonify({
            "success": False,
            "message": "Please enter a valid email address."
        }), 400

    if not subject or len(subject) > 150:

        return jsonify({
            "success": False,
            "message": "Please enter a valid subject."
        }), 400

    if not message:

        return jsonify({
            "success": False,
            "message": "Please enter your message."
        }), 400

    if len(message) > 2000:

        return jsonify({
            "success": False,
            "message": "Message must not exceed 2000 characters."
        }), 400

    # -----------------------------------------------------
    # SAVE CONTACT MESSAGE
    # -----------------------------------------------------

    connection = None

    try:

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO contact_messages
            (
                name,
                email,
                subject,
                message
            )
            VALUES (?, ?, ?, ?)
        """, (
            name,
            email,
            subject,
            message
        ))

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Thank you for contacting RegionalGuard! Your message has been submitted successfully."
        }), 200

    except Exception as error:

        print("CONTACT FORM DATABASE ERROR:")
        print(error)

        if connection:
            connection.rollback()

        return jsonify({
            "success": False,
            "message": "Unable to submit your message. Please try again."
        }), 500

    finally:

        if connection:
            connection.close()
