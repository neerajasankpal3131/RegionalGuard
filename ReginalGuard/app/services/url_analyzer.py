import re
from urllib.parse import urlparse


# ============================================================
# URL ANALYZER
# ============================================================

def analyze_url(url):

    url = url.strip()

    # --------------------------------------------------------
    # Empty URL
    # --------------------------------------------------------

    if not url:
        return {
            "score": 0,
            "risk_level": "Safe",
            "category": "No URL",
            "confidence": 0,
            "indicators": [],
            "url": "",
            "domain": ""
        }


    # --------------------------------------------------------
    # Add scheme if missing
    # --------------------------------------------------------

    original_url = url

    if not re.match(
        r"^https?://",
        url,
        re.IGNORECASE
    ):
        url = "https://" + url


    # --------------------------------------------------------
    # Parse URL
    # --------------------------------------------------------

    try:

        parsed = urlparse(url)

        domain = parsed.netloc.lower()

        path = parsed.path.lower()

        query = parsed.query.lower()

    except Exception:

        return {
            "score": 80,
            "risk_level": "High Risk",
            "category": "Invalid URL",
            "confidence": 95,
            "indicators": [
                {
                    "title": "Invalid URL",
                    "description":
                        "The supplied text could not be interpreted "
                        "as a valid web address."
                }
            ],
            "url": original_url,
            "domain": ""
        }


    score = 0

    indicators = []


    # ========================================================
    # HTTPS CHECK
    # ========================================================

    if parsed.scheme.lower() != "https":

        score += 15

        indicators.append({
            "title": "No HTTPS",
            "description":
                "The URL does not use HTTPS encryption. "
                "Avoid entering sensitive information on "
                "unencrypted pages."
        })


    # ========================================================
    # IP ADDRESS CHECK
    # ========================================================

    ip_pattern = (
        r"^(?:\d{1,3}\.){3}\d{1,3}$"
    )

    clean_domain = domain.split(":")[0]

    if re.match(
        ip_pattern,
        clean_domain
    ):

        score += 25

        indicators.append({
            "title": "IP Address URL",
            "description":
                "The link uses a raw IP address instead "
                "of a normal domain name."
        })


    # ========================================================
    # URL SHORTENER
    # ========================================================

    shortener_domains = [
        "bit.ly",
        "tinyurl.com",
        "t.co",
        "is.gd",
        "cutt.ly",
        "shorturl.at",
        "rb.gy",
        "ow.ly"
    ]

    if any(
        domain == shortener
        or domain.endswith("." + shortener)
        for shortener in shortener_domains
    ):

        score += 20

        indicators.append({
            "title": "Shortened URL",
            "description":
                "This URL uses a link-shortening service, "
                "which can hide the final destination."
        })


    # ========================================================
    # SUSPICIOUS KEYWORDS
    # ========================================================

    suspicious_keywords = [
        "login",
        "verify",
        "verification",
        "secure",
        "account",
        "update",
        "confirm",
        "password",
        "wallet",
        "payment",
        "refund",
        "reward",
        "prize",
        "lottery",
        "claim",
        "bonus",
        "free",
        "gift",
        "offer",
        "urgent",
        "bank",
        "kyc",
        "otp",
        "signin",
        "security"
    ]

    matched_keywords = []

    complete_url = (
        domain + path + query
    )

    for keyword in suspicious_keywords:

        if keyword in complete_url:

            matched_keywords.append(
                keyword
            )


    if matched_keywords:

        score += min(
            len(matched_keywords) * 5,
            25
        )

        indicators.append({
            "title": "Suspicious URL Keywords",
            "description":
                "The URL contains words commonly associated "
                "with account verification, payments, rewards, "
                "or other potentially sensitive actions."
        })


    # ========================================================
    # EXCESSIVE SUBDOMAINS
    # ========================================================

    domain_parts = [
        part
        for part in clean_domain.split(".")
        if part
    ]

    if len(domain_parts) >= 5:

        score += 15

        indicators.append({
            "title": "Complex Domain Structure",
            "description":
                "The domain contains an unusually large "
                "number of subdomain components."
        })


    # ========================================================
    # SUSPICIOUS CHARACTERS / ENCODING
    # ========================================================

    if (
        "@" in url
        or "%40" in url.lower()
    ):

        score += 20

        indicators.append({
            "title": "Suspicious URL Structure",
            "description":
                "The URL contains characters that can sometimes "
                "be used to make a link destination misleading."
        })


    # ========================================================
    # VERY LONG URL
    # ========================================================

    if len(original_url) > 150:

        score += 10

        indicators.append({
            "title": "Unusually Long URL",
            "description":
                "The URL is unusually long and may contain "
                "many parameters or tracking components."
        })


    # ========================================================
    # MULTIPLE HYPHENS IN DOMAIN
    # ========================================================

    if clean_domain.count("-") >= 3:

        score += 10

        indicators.append({
            "title": "Unusual Domain Pattern",
            "description":
                "The domain contains several hyphens, "
                "which can sometimes appear in deceptive "
                "look-alike domains."
        })


    # ========================================================
    # DOMAIN EXTENSION CHECK
    # ========================================================

    uncommon_extensions = [
        ".top",
        ".xyz",
        ".click",
        ".work",
        ".loan",
        ".download",
        ".buzz",
        ".live"
    ]

    if any(
        clean_domain.endswith(extension)
        for extension in uncommon_extensions
    ):

        score += 10

        indicators.append({
            "title": "Uncommon Domain Extension",
            "description":
                "The domain uses an extension that can be "
                "found in suspicious or disposable websites. "
                "This alone does not prove that the URL is malicious."
        })


    # ========================================================
    # SCORE LIMIT
    # ========================================================

    score = min(
        score,
        100
    )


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
        word in complete_url
        for word in [
            "login",
            "signin",
            "verify",
            "account",
            "password",
            "security"
        ]
    ):

        category = "Phishing Risk"

    elif any(
        word in complete_url
        for word in [
            "payment",
            "bank",
            "wallet",
            "refund",
            "kyc"
        ]
    ):

        category = "Financial Risk"

    elif any(
        word in complete_url
        for word in [
            "prize",
            "lottery",
            "reward",
            "bonus",
            "gift"
        ]
    ):

        category = "Reward Scam Risk"

    elif any(
        domain == shortener
        or domain.endswith("." + shortener)
        for shortener in shortener_domains
    ):

        category = "Shortened URL"

    else:

        category = "General URL"


    # ========================================================
    # CONFIDENCE
    # ========================================================

    if score >= 70:

        confidence = 90 + min(
            (score - 70) * 0.3,
            9
        )

    elif score >= 40:

        confidence = 70 + (
            (score - 40) * 0.5
        )

    else:

        confidence = 60 + (
            score * 0.25
        )


    confidence = round(
        confidence,
        1
    )


    # ========================================================
    # FINAL RESULT
    # ========================================================

    return {

        "score": score,

        "risk_level": risk_level,

        "category": category,

        "confidence": confidence,

        "indicators": indicators,

        "url": original_url,

        "domain": clean_domain,

        "matched_keywords": matched_keywords
    }