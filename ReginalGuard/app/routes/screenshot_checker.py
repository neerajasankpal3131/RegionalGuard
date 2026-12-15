from flask import Blueprint, render_template, request

from app.services.ocr_service import extract_text_from_image
from app.services.risk_analyzer import analyze_message
from app.services.language_service import detect_language

from database.database import get_connection


screenshot_checker = Blueprint(
    "screenshot_checker",
    __name__
)


# =========================================================
# SCREENSHOT OCR PAGE
# =========================================================

@screenshot_checker.route("/screenshot-ocr")
def screenshot_ocr():

    return render_template(
        "screenshot_ocr.html"
    )


# =========================================================
# ANALYZE SCREENSHOT
# =========================================================

@screenshot_checker.route(
    "/analyze-screenshot",
    methods=["POST"]
)
def analyze_screenshot():

    screenshot = request.files.get(
        "screenshot"
    )

    # -----------------------------------------------------
    # CHECK FILE
    # -----------------------------------------------------

    if not screenshot or screenshot.filename == "":

        return render_template(
            "screenshot_ocr.html",
            error="Please upload a screenshot to analyze."
        )

    # -----------------------------------------------------
    # SAVE UPLOADED SCREENSHOT
    # -----------------------------------------------------

    import os
    from werkzeug.utils import secure_filename

    upload_folder = "uploads"

    os.makedirs(
        upload_folder,
        exist_ok=True
    )

    filename = secure_filename(
        screenshot.filename
    )

    file_path = os.path.join(
        upload_folder,
        filename
    )

    screenshot.save(
        file_path
    )

    # -----------------------------------------------------
    # EXTRACT TEXT USING OCR
    # -----------------------------------------------------

    extracted_text = extract_text_from_image(
        file_path
    )

    # -----------------------------------------------------
    # CHECK OCR RESULT
    # -----------------------------------------------------

    if not extracted_text:

        return render_template(
            "screenshot_ocr.html",
            error=(
                "No readable text was detected "
                "in the uploaded screenshot."
            )
        )

    # -----------------------------------------------------
    # AUTOMATIC LANGUAGE DETECTION
    # -----------------------------------------------------

    detected_language = detect_language(
        extracted_text
    )

    # -----------------------------------------------------
    # ANALYZE EXTRACTED TEXT
    # -----------------------------------------------------

    result = analyze_message(
        extracted_text,
        detected_language
    )

    # -----------------------------------------------------
    # ADD OCR INFORMATION TO RESULT
    # -----------------------------------------------------

    result["language"] = detected_language

    result["ocr_text"] = extracted_text

    result["source"] = "Screenshot OCR"

    result["screenshot_filename"] = filename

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
            "Screenshot",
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
            extracted_text
        ))

        connection.commit()

        connection.close()

    except Exception as error:

        print(
            "SCREENSHOT DATABASE ERROR:",
            error
        )

    # -----------------------------------------------------
    # SHOW RESULT
    # -----------------------------------------------------

    return render_template(
        "result.html",
        result=result
    )
