import re


def detect_language(text):
    """
    Detect the likely language of the given text.

    Supported:
    - English
    - Marathi
    - Hindi
    - Hinglish
    """

    if not text or not text.strip():
        return "English"

    text = text.strip()

    # Count Devanagari characters
    devanagari_count = len(
        re.findall(r"[\u0900-\u097F]", text)
    )

    # Count Latin alphabet characters
    english_count = len(
        re.findall(r"[A-Za-z]", text)
    )

    # If Devanagari is present
    if devanagari_count > 0:

        # Marathi-specific characters/words
        marathi_patterns = [
            "आहे",
            "आणि",
            "तुम्ही",
            "तुमचा",
            "तुमचे",
            "कृपया",
            "पैसे",
            "बक्षीस",
            "लॉटरी",
            "खाते",
            "शासन",
            "सरकार",
            "योजना",
            "तुम्हाला",
            "मिळाले"
        ]

        hindi_patterns = [
            "है",
            "और",
            "आप",
            "आपका",
            "आपके",
            "कृपया",
            "पैसे",
            "इनाम",
            "लॉटरी",
            "खाता",
            "सरकार",
            "योजना",
            "आपको",
            "मिला"
        ]

        marathi_score = sum(
            1 for pattern in marathi_patterns
            if pattern in text
        )

        hindi_score = sum(
            1 for pattern in hindi_patterns
            if pattern in text
        )

        if marathi_score > hindi_score:
            return "Marathi"

        if hindi_score > marathi_score:
            return "Hindi"

        # If Devanagari is present but exact language
        # cannot be confidently determined
        return "Hindi"

    # Check for common Hinglish patterns
    lower_text = text.lower()

    hinglish_patterns = [
        "aap",
        "apka",
        "apko",
        "hai",
        "hain",
        "karo",
        "karna",
        "milega",
        "mil gaya",
        "paisa",
        "paise",
        "account",
        "otp",
        "bhejo",
        "turant",
        "abhi",
        "nahi",
        "kyu",
        "kyon",
        "job",
        "lottery",
        "inaam",
        "sarkar"
    ]

    hinglish_score = sum(
        1 for pattern in hinglish_patterns
        if re.search(
            r"\b" + re.escape(pattern) + r"\b",
            lower_text
        )
    )

    # If Latin text contains several Hindi-style
    # transliterated words, classify as Hinglish
    if hinglish_score >= 2:
        return "Hinglish"

    # Default language
    return "English"


def get_language_label(language):
    """
    Return a clean display label for the detected language.
    """

    labels = {
        "english": "English",
        "marathi": "Marathi",
        "hindi": "Hindi",
        "hinglish": "Hinglish"
    }

    return labels.get(
        str(language).lower(),
        "English"
    )