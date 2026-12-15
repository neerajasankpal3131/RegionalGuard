import pytesseract
from PIL import Image


# ============================================================
# TESSERACT CONFIGURATION
# ============================================================

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


# ============================================================
# OCR FUNCTION
# ============================================================

def extract_text_from_image(image_path):

    try:

        # Open uploaded image
        image = Image.open(image_path)

        # Extract English + Hindi + Marathi text
        text = pytesseract.image_to_string(
            image,
            lang="eng+hin+mar"
        )

        return text.strip()

    except Exception as error:

        print("OCR Error:", error)

        return ""