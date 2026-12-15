
import re


# ============================================================
# AUTOMATIC LANGUAGE DETECTION
# ============================================================

def detect_language(message):

    if not message:
        return "english"

    text = message.strip()

    # --------------------------------------------------------
    # Count Devanagari and English characters
    # --------------------------------------------------------

    devanagari_chars = re.findall(
        r"[\u0900-\u097F]",
        text
    )

    latin_chars = re.findall(
        r"[A-Za-z]",
        text
    )

    devanagari_count = len(devanagari_chars)
    latin_count = len(latin_chars)

    # --------------------------------------------------------
    # Common Marathi words
    # --------------------------------------------------------

    marathi_words = [
        "आहे", "आहेत", "तुम्हाला", "तुमचे", "तुमच्या",
        "मिळणार", "मिळाले", "करा", "कृपया", "पाठवा",
        "शासकीय", "बँक", "बँकेचे", "योजना", "रक्कम",
        "ताबडतोब", "आत्ता", "नोकरीची", "बक्षीस", "अभिनंदन"
    ]

    # --------------------------------------------------------
    # Common Hindi words
    # --------------------------------------------------------

    hindi_words = [
        "है", "हैं", "आपको", "आपका", "आपके", "आपकी",
        "मिलेगा", "मिलेंगे", "करें", "कृपया", "भेजें",
        "सरकारी", "बैंक", "योजना", "राशि", "तुरंत",
        "अभी", "नौकरी", "इनाम", "बधाई"
    ]

    # --------------------------------------------------------
    # Count language-specific words
    # --------------------------------------------------------

    marathi_matches = sum(
        1 for word in marathi_words
        if word in text
    )

    hindi_matches = sum(
        1 for word in hindi_words
        if word in text
    )

    # --------------------------------------------------------
    # Language detection
    # --------------------------------------------------------

    if devanagari_count > 0:

        if marathi_matches > hindi_matches:
            return "marathi"

        if hindi_matches > marathi_matches:
            return "hindi"

        if latin_count > 0:
            return "hinglish"

        return "hindi"

    if latin_count > 0:
        return "english"

    return "english"


# ============================================================
# MAIN MESSAGE ANALYZER
# ============================================================

def analyze_message(message, language="detect"):

    # --------------------------------------------------------
    # Empty message
    # --------------------------------------------------------

    if not message:
        return {
            "score": 0,
            "risk_level": "Safe",
            "category": "No Message",
            "confidence": 0,
            "indicators": [],
            "suspicious_phrases": [],
            "risk_breakdown": {
                "Sensitive Information": 0,
                "Financial Information": 0,
                "Prize / Lottery": 0,
                "Urgency / Pressure": 0,
                "Payment Request": 0,
                "Job Offer": 0,
                "Government Scheme": 0,
                "Suspicious Link": 0,
                "Money Amount": 0
            },
            "language": "english",
            "message": ""
        }

    # --------------------------------------------------------
    # Automatic language detection
    # --------------------------------------------------------

    if language == "detect":
        language = detect_language(message)

    text = message.lower().strip()

    score = 0

    indicators = []

    suspicious_phrases = []

    # --------------------------------------------------------
    # Actual score contributions by category
    # --------------------------------------------------------

    risk_breakdown = {
        "Sensitive Information": 0,
        "Financial Information": 0,
        "Prize / Lottery": 0,
        "Urgency / Pressure": 0,
        "Payment Request": 0,
        "Job Offer": 0,
        "Government Scheme": 0,
        "Suspicious Link": 0,
        "Money Amount": 0
    }


    # ========================================================
    # SENSITIVE INFORMATION
    # ========================================================

    sensitive_keywords = [
        "otp",
        "one time password",
        "one-time password",
        "password",
        "pin",
        "cvv",
        "verification code",
        "verification",
        "पासवर्ड",
        "ओटीपी",
        "otp कोड",
        "पिन",
        "गुप्त क्रमांक"
    ]

    for keyword in sensitive_keywords:

        if keyword in text:

            score += 22
            risk_breakdown["Sensitive Information"] += 22

            if keyword not in suspicious_phrases:
                suspicious_phrases.append(keyword)

    if any(keyword in text for keyword in sensitive_keywords):

        indicators.append({
            "title": "Sensitive Information Request",
            "description":
                "The message appears to request sensitive "
                "information such as OTP, password or PIN."
        })


    # ========================================================
    # BANKING / FINANCIAL INFORMATION
    # ========================================================

    banking_keywords = [
        "bank details",
        "bank account",
        "account number",
        "account details",
        "upi",
        "upi id",
        "credit card",
        "debit card",
        "card number",
        "ifsc",
        "खाते क्रमांक",
        "बँक खाते",
        "बँक डिटेल्स",
        "बँक माहिती",
        "यूपीआय",
        "खाता नंबर",
        "बैंक डिटेल",
        "बैंक खाता"
    ]

    for keyword in banking_keywords:

        if keyword in text:

            score += 20
            risk_breakdown["Financial Information"] += 20

            if keyword not in suspicious_phrases:
                suspicious_phrases.append(keyword)

    if any(keyword in text for keyword in banking_keywords):

        indicators.append({
            "title": "Financial Information Request",
            "description":
                "The message contains references to bank, "
                "UPI or financial account information."
        })


    # ========================================================
    # PRIZE / LOTTERY
    # ========================================================

    prize_keywords = [
        "you won",
        "you have won",
        "winner",
        "lottery",
        "prize",
        "reward",
        "jackpot",
        "cash prize",
        "congratulations",
        "won ₹",
        "won rs",
        "लॉटरी",
        "बक्षीस",
        "इनाम",
        "तुम्ही जिंकलात",
        "आप जीत गए",
        "इनाम मिळाले",
        "अभिनंदन"
    ]

    for keyword in prize_keywords:

        if keyword in text:

            score += 18
            risk_breakdown["Prize / Lottery"] += 18

            if keyword not in suspicious_phrases:
                suspicious_phrases.append(keyword)

    if any(keyword in text for keyword in prize_keywords):

        indicators.append({
            "title": "Unexpected Reward or Prize",
            "description":
                "The message appears to promise an unexpected "
                "prize, reward or financial benefit."
        })


    # ========================================================
    # URGENCY / PRESSURE
    # ========================================================

    urgency_keywords = [
        "urgent",
        "immediately",
        "act now",
        "hurry",
        "limited time",
        "expires today",
        "last chance",
        "within 24 hours",
        "click now",
        "do it now",
        "ताबडतोब",
        "त्वरित",
        "आत्ताच",
        "लवकर करा",
        "आज शेवटचा दिवस",
        "तुरंत",
        "अभी करें",
        "जल्दी करें",
        "आत्ता करा"
    ]

    for keyword in urgency_keywords:

        if keyword in text:

            score += 10
            risk_breakdown["Urgency / Pressure"] += 10

            if keyword not in suspicious_phrases:
                suspicious_phrases.append(keyword)

    if any(keyword in text for keyword in urgency_keywords):

        indicators.append({
            "title": "Urgency or Pressure",
            "description":
                "The message uses urgency or pressure to "
                "encourage immediate action."
        })


    # ========================================================
    # PAYMENT REQUEST
    # ========================================================

    payment_keywords = [
        "send money",
        "pay now",
        "make payment",
        "payment required",
        "transfer money",
        "deposit",
        "processing fee",
        "registration fee",
        "pay ₹",
        "send ₹",
        "पैसे पाठवा",
        "पैसे भरा",
        "रक्कम भरा",
        "फी भरा",
        "पैसे भेजें",
        "भुगतान करें",
        "फीस जमा करें"
    ]

    for keyword in payment_keywords:

        if keyword in text:

            score += 18
            risk_breakdown["Payment Request"] += 18

            if keyword not in suspicious_phrases:
                suspicious_phrases.append(keyword)

    if any(keyword in text for keyword in payment_keywords):

        indicators.append({
            "title": "Payment Request",
            "description":
                "The message asks the user to make a payment "
                "or transfer money."
        })


    # ========================================================
    # JOB OFFER
    # ========================================================

    job_keywords = [
        "work from home",
        "work from home job",
        "easy job",
        "earn money",
        "earn ₹",
        "daily income",
        "part time job",
        "job offer",
        "selected for job",
        "job vacancy",
        "घरबसल्या काम",
        "घरून काम",
        "नोकरी",
        "नोकरीची संधी",
        "दररोज कमवा",
        "पार्ट टाइम जॉब",
        "घर बैठे काम",
        "नौकरी",
        "नौकरी का ऑफर"
    ]

    for keyword in job_keywords:

        if keyword in text:

            score += 14
            risk_breakdown["Job Offer"] += 14

            if keyword not in suspicious_phrases:
                suspicious_phrases.append(keyword)

    if any(keyword in text for keyword in job_keywords):

        indicators.append({
            "title": "Suspicious Job Offer",
            "description":
                "The message contains patterns commonly "
                "seen in suspicious job or earning offers."
        })


    # ========================================================
    # GOVERNMENT SCHEME
    # ========================================================

    government_keywords = [
        "government scheme",
        "govt scheme",
        "government offer",
        "government benefit",
        "pm scheme",
        "government subsidy",
        "सरकारी योजना",
        "सरकार योजना",
        "शासकीय योजना",
        "सरकारी लाभ",
        "अनुदान",
        "सरकारी सब्सिडी"
    ]

    for keyword in government_keywords:

        if keyword in text:

            score += 15
            risk_breakdown["Government Scheme"] += 15

            if keyword not in suspicious_phrases:
                suspicious_phrases.append(keyword)

    if any(keyword in text for keyword in government_keywords):

        indicators.append({
            "title": "Government Scheme Claim",
            "description":
                "The message claims to provide a government "
                "scheme, subsidy or benefit."
        })


    # ========================================================
    # URL DETECTION
    # ========================================================

    url_pattern = (
        r"(https?://\S+|www\.\S+|"
        r"\bbit\.ly/\S+|\btinyurl\.com/\S+)"
    )

    urls = re.findall(url_pattern, text)

    if urls:

        score += 18
        risk_breakdown["Suspicious Link"] += 18

        for url in urls:

            if url not in suspicious_phrases:
                suspicious_phrases.append(url)

        indicators.append({
            "title": "Suspicious Link",
            "description":
                "The message contains a link that should be "
                "verified before opening."
        })


    # ========================================================
    # MONEY AMOUNT DETECTION
    # ========================================================

    money_pattern = (
        r"(₹\s?\d+(?:,\d+)*(?:\.\d+)?"
        r"|\brs\.?\s?\d+(?:,\d+)*"
        r"|\b\d+\s?(?:lakh|lakhs|crore|crores))"
    )

    money_values = re.findall(
        money_pattern,
        text,
        flags=re.IGNORECASE
    )

    if money_values:

        for money in money_values:

            if money not in suspicious_phrases:
                suspicious_phrases.append(money)

        score += 12
        risk_breakdown["Money Amount"] += 12

        indicators.append({
            "title": "Financial Amount Mentioned",
            "description":
                "The message contains a monetary amount that "
                "may require additional verification."
        })


    # ========================================================
    # LIMIT SCORE
    # ========================================================

    score = min(score, 100)


    # ========================================================
    # RISK LEVEL
    # ========================================================

    if score >= 70:

        risk_level = "High Risk"

    elif score >= 40:

        risk_level = "Caution"

    else:

        risk_level = "Safe"


    # ========================================================
    # CATEGORY
    # ========================================================

    if any(
        word in text
        for word in [
            "lottery",
            "prize",
            "reward",
            "winner",
            "इनाम",
            "लॉटरी",
            "बक्षीस"
        ]
    ):

        category = "Financial Scam"

    elif any(word in text for word in job_keywords):

        category = "Job Scam"

    elif any(word in text for word in government_keywords):

        category = "Government Scheme Scam"

    elif any(word in text for word in payment_keywords):

        category = "Payment Scam"

    elif urls:

        category = "Suspicious Link"

    else:

        category = "General Message"


    # ========================================================
    # CONFIDENCE
    # ========================================================

    if score >= 70:

        confidence = min(
            90 + (score - 70) * 0.3,
            99.5
        )

    elif score >= 40:

        confidence = 70 + (score - 40) * 0.5

    else:

        confidence = 60 + score * 0.25

    confidence = round(confidence, 1)


    # ========================================================
    # REMOVE DUPLICATE INDICATORS
    # ========================================================

    unique_indicators = []

    seen_titles = set()

    for indicator in indicators:

        title = indicator["title"]

        if title not in seen_titles:

            unique_indicators.append(indicator)

            seen_titles.add(title)


    # ========================================================
    # FINAL RESULT
    # ========================================================

    return {

        "score": score,

        "risk_level": risk_level,

        "category": category,

        "confidence": confidence,

        "indicators": unique_indicators,

        "suspicious_phrases": suspicious_phrases,

        "risk_breakdown": risk_breakdown,

        "language": language,

        "message": message
    }
