
import os
import requests


# =========================================================
# NEWS API CONFIGURATION
# =========================================================

API_KEY = os.getenv("REGIONALGUARD_NEWS_API_KEY")

EVERYTHING_URL = "https://newsapi.org/v2/everything"

TIMEOUT = 15


# =========================================================
# NEWS DOMAINS
# =========================================================

HINDI_DOMAINS = (
    "aajtak.in,"
    "amarujala.com,"
    "jagran.com,"
    "ndtv.in"
)

MARATHI_DOMAINS = (
    "loksatta.com,"
    "lokmat.com,"
    "esakal.com,"
    "maharashtratimes.com,"
    "saamtv.com"
)


# =========================================================
# ENGLISH CATEGORY QUERIES
# =========================================================

ENGLISH_QUERIES = {

    "general":
        "India OR Indian",

    "business":
        "business OR finance OR economy OR stock market OR banking",

    "technology":
        "technology OR artificial intelligence OR software OR smartphone OR cybersecurity",

    "health":
        "health OR healthcare OR medical OR hospital OR disease OR medicine",

    "science":
        "science OR research OR space OR ISRO OR NASA OR discovery",

    "entertainment":
        "Bollywood OR cinema OR movie OR entertainment OR actor OR music",

    "sports":
        "cricket OR football OR sports OR tennis OR badminton OR tournament"
}


# =========================================================
# HINDI CATEGORY QUERIES
# =========================================================

HINDI_QUERIES = {

    "general":
        "भारत OR महाराष्ट्र OR मुंबई OR दिल्ली",

    "business":
        "व्यापार OR अर्थव्यवस्था OR बाजार OR बिजनेस",

    "technology":
        "तकनीक OR टेक्नोलॉजी OR मोबाइल OR कृत्रिम बुद्धिमत्ता",

    "health":
        "स्वास्थ्य OR चिकित्सा OR अस्पताल OR बीमारी",

    "science":
        "विज्ञान OR अनुसंधान OR अंतरिक्ष OR इसरो",

    "entertainment":
        "बॉलीवुड OR फिल्म OR मनोरंजन OR अभिनेता",

    "sports":
        "क्रिकेट OR फुटबॉल OR खेल OR टूर्नामेंट"
}


# =========================================================
# MARATHI CATEGORY QUERIES
# =========================================================

MARATHI_QUERIES = {

    "general":
        "महाराष्ट्र OR मुंबई OR पुणे",

    "business":
        "व्यवसाय OR व्यापार OR अर्थव्यवस्था OR बाजार",

    "technology":
        "तंत्रज्ञान OR मोबाईल OR संगणक OR कृत्रिम बुद्धिमत्ता",

    "health":
        "आरोग्य OR वैद्यकीय OR रुग्णालय OR आजार",

    "science":
        "विज्ञान OR संशोधन OR अंतराळ OR इस्रो",

    "entertainment":
        "मनोरंजन OR चित्रपट OR सिनेमा OR अभिनेता",

    "sports":
        "क्रिकेट OR फुटबॉल OR क्रीडा OR स्पर्धा"
}


# =========================================================
# CATEGORY RELEVANCE KEYWORDS
# =========================================================

CATEGORY_KEYWORDS = {

    "en": {

        "business": [
            "business", "finance", "financial", "economy",
            "economic", "market", "stock", "shares",
            "bank", "banking", "investment", "investor",
            "company", "trade", "revenue", "profit",
            "budget", "industry", "corporate"
        ],

        "technology": [
            "technology", "tech", "artificial intelligence",
            " AI ", "software", "smartphone", "mobile",
            "computer", "cybersecurity", "digital",
            "internet", "robot", "robotics", "app",
            "innovation", "gadget", "semiconductor",
            "startup", "data", "machine learning"
        ],

        "health": [
            "health", "healthcare", "medical", "medicine",
            "hospital", "doctor", "disease", "patient",
            "treatment", "clinical", "diagnosis",
            "infection", "virus", "vaccine", "nutrition",
            "mental health", "public health"
        ],

        "science": [
            "science", "scientific", "research",
            "discovery", "space", "NASA", "ISRO",
            "scientist", "experiment", "laboratory",
            "physics", "biology", "chemistry",
            "astronomy", "climate research"
        ],

        "entertainment": [
            "entertainment", "Bollywood", "film",
            "movie", "cinema", "actor", "actress",
            "singer", "music", "album", "celebrity",
            "director", "OTT", "series", "box office",
            "television"
        ],

        "sports": [
            "sports", "sport", "cricket", "football",
            "tennis", "badminton", "hockey", "athlete",
            "tournament", "match", "player", "team",
            "championship", "league", "Olympics",
            "IPL", "World Cup", "goal", "wicket"
        ]
    },

    "hi": {

        "business": [
            "व्यापार", "बिजनेस", "अर्थव्यवस्था",
            "बाजार", "शेयर", "बैंक", "निवेश",
            "कंपनी", "मुनाफा", "कारोबार"
        ],

        "technology": [
            "तकनीक", "टेक्नोलॉजी", "मोबाइल",
            "स्मार्टफोन", "कंप्यूटर", "सॉफ्टवेयर",
            "इंटरनेट", "डिजिटल", "एआई"
        ],

        "health": [
            "स्वास्थ्य", "सेहत", "चिकित्सा",
            "अस्पताल", "डॉक्टर", "बीमारी",
            "इलाज", "दवा", "मरीज", "वैक्सीन"
        ],

        "science": [
            "विज्ञान", "वैज्ञानिक", "अनुसंधान",
            "शोध", "अंतरिक्ष", "इसरो",
            "नासा", "खोज", "प्रयोग"
        ],

        "entertainment": [
            "बॉलीवुड", "फिल्म", "सिनेमा",
            "मनोरंजन", "अभिनेता", "अभिनेत्री",
            "गायक", "संगीत", "टीवी"
        ],

        "sports": [
            "क्रिकेट", "फुटबॉल", "खेल",
            "खिलाड़ी", "मैच", "टूर्नामेंट",
            "हॉकी", "टेनिस", "विश्व कप"
        ]
    },

    "mr": {

        "business": [
            "व्यवसाय", "व्यापार", "अर्थव्यवस्था",
            "बाजार", "शेअर", "बँक", "गुंतवणूक",
            "कंपनी", "नफा", "उद्योग"
        ],

        "technology": [
            "तंत्रज्ञान", "मोबाईल", "संगणक",
            "सॉफ्टवेअर", "इंटरनेट", "डिजिटल",
            "एआय", "कृत्रिम बुद्धिमत्ता"
        ],

        "health": [
            "आरोग्य", "वैद्यकीय", "रुग्णालय",
            "डॉक्टर", "आजार", "उपचार",
            "औषध", "रुग्ण", "लस"
        ],

        "science": [
            "विज्ञान", "वैज्ञानिक", "संशोधन",
            "अंतराळ", "इस्रो", "नासा",
            "शोध", "प्रयोग"
        ],

        "entertainment": [
            "मनोरंजन", "चित्रपट", "सिनेमा",
            "अभिनेता", "अभिनेत्री", "गायक",
            "संगीत", "मालिका"
        ],

        "sports": [
            "क्रिकेट", "फुटबॉल", "क्रीडा",
            "खेळ", "खेळाडू", "सामना",
            "स्पर्धा", "हॉकी", "टेनिस"
        ]
    }
}


# =========================================================
# CATEGORY RELEVANCE FILTER
# =========================================================

def filter_articles_by_category(
    articles,
    category,
    language
):

    if category == "general":
        return articles

    keywords = CATEGORY_KEYWORDS.get(
        language, {}
    ).get(category, [])

    if not keywords:
        return articles

    relevant_articles = []

    for article in articles:

        title = article.get("title") or ""

        description = article.get("description") or ""

        content = (
            f" {title} {description} "
        ).lower()

        matched = any(
            keyword.lower() in content
            for keyword in keywords
        )

        if matched:
            relevant_articles.append(article)

    return relevant_articles


# =========================================================
# REMOVE DUPLICATE AND INVALID ARTICLES
# =========================================================

def clean_articles(articles):

    valid_articles = []

    seen_urls = set()

    for article in articles:

        title = article.get("title")

        url = article.get("url")

        if not title or not url:
            continue

        if url in seen_urls:
            continue

        seen_urls.add(url)

        valid_articles.append(article)

    return valid_articles


# =========================================================
# FETCH NEWS FROM NEWSAPI
# =========================================================

def get_current_news(
    category="general",
    language="en",
    page_size=12
):

    # -----------------------------------------------------
    # API KEY CHECK
    # -----------------------------------------------------

    if not API_KEY:

        print(
            "News API Error: API key is missing. "
            "Set REGIONALGUARD_NEWS_API_KEY."
        )

        return []


    # -----------------------------------------------------
    # NORMALIZE INPUT
    # -----------------------------------------------------

    category = (
        category or "general"
    ).strip().lower()

    language = (
        language or "en"
    ).strip().lower()

    try:

        page_size = max(
            1,
            min(int(page_size), 100)
        )

    except (ValueError, TypeError):

        page_size = 12


    # -----------------------------------------------------
    # SELECT LANGUAGE QUERIES
    # -----------------------------------------------------

    if language == "en":

        queries = ENGLISH_QUERIES

        domains = None

    elif language == "hi":

        queries = HINDI_QUERIES

        domains = HINDI_DOMAINS

    elif language == "mr":

        queries = MARATHI_QUERIES

        domains = MARATHI_DOMAINS

    else:

        print(
            "Unsupported news language:",
            language
        )

        return []


    query = queries.get(
        category,
        queries["general"]
    )


    # -----------------------------------------------------
    # REQUEST HEADERS
    # -----------------------------------------------------

    headers = {

        "X-Api-Key": API_KEY,

        "User-Agent": "RegionalGuard/1.0"
    }


    # -----------------------------------------------------
    # REQUEST PARAMETERS
    # -----------------------------------------------------

    params = {

        "q": query,

        "sortBy": "publishedAt",

        "pageSize": page_size,

        "page": 1
    }

    if language == "en":

        params["language"] = "en"

    else:

        params["domains"] = domains


    # -----------------------------------------------------
    # API REQUEST
    # -----------------------------------------------------

    try:

        print(
            f"Fetching {language.upper()} "
            f"{category.upper()} news..."
        )

        response = requests.get(

            EVERYTHING_URL,

            headers=headers,

            params=params,

            timeout=TIMEOUT
        )


        # -------------------------------------------------
        # HANDLE HTTP ERRORS
        # -------------------------------------------------

        if not response.ok:

            try:

                error_data = response.json()

            except ValueError:

                error_data = {}

            print(
                "News API HTTP Error:",
                response.status_code
            )

            print(
                "Error:",
                error_data.get(
                    "message",
                    response.text[:300]
                )
            )

            return []


        data = response.json()


        if data.get("status") != "ok":

            print(
                "News API Error:",
                data.get(
                    "message",
                    "Unknown API error"
                )
            )

            return []


        # -------------------------------------------------
        # EXTRACT ARTICLES
        # -------------------------------------------------

        articles = data.get(
            "articles",
            []
        )


        print(
            "Articles received from API:",
            len(articles)
        )


        # -------------------------------------------------
        # CATEGORY RELEVANCE FILTER
        # -------------------------------------------------

        articles = filter_articles_by_category(
            articles,
            category,
            language
        )


        # -------------------------------------------------
        # FALLBACK SEARCH
        # -------------------------------------------------

        if not articles and category != "general":

            print(
                "No relevant articles found. "
                "Trying fallback search..."
            )

            fallback_params = params.copy()

            fallback_params["q"] = queries["general"]

            fallback_response = requests.get(

                EVERYTHING_URL,

                headers=headers,

                params=fallback_params,

                timeout=TIMEOUT
            )


            if fallback_response.ok:

                fallback_data = fallback_response.json()

                if fallback_data.get("status") == "ok":

                    fallback_articles = fallback_data.get(
                        "articles",
                        []
                    )

                    fallback_articles = filter_articles_by_category(
                        fallback_articles,
                        category,
                        language
                    )

                    articles.extend(fallback_articles)


        # -------------------------------------------------
        # CLEAN ARTICLES
        # -------------------------------------------------

        articles = clean_articles(articles)


        # -------------------------------------------------
        # FINAL RESULTS
        # -------------------------------------------------

        articles = articles[:page_size]

        print(
            "Relevant articles returned:",
            len(articles)
        )

        return articles


    # -----------------------------------------------------
    # ERROR HANDLING
    # -----------------------------------------------------

    except requests.exceptions.Timeout:

        print(
            "News API Error: Request timed out."
        )

        return []


    except requests.exceptions.ConnectionError:

        print(
            "News API Error: Connection failed."
        )

        return []


    except requests.exceptions.RequestException as error:

        print(
            "News API Request Error:",
            error
        )

        return []


    except ValueError as error:

        print(
            "News API Response Error:",
            error
        )

        return []


# =========================================================
# TEST NEWS SERVICE
# =========================================================

if __name__ == "__main__":

    print()
    print("===================================")
    print("REGIONALGUARD NEWS API TEST")
    print("===================================")

    test_cases = [

        ("English General", "general", "en"),

        ("English Business", "business", "en"),

        ("English Technology", "technology", "en"),

        ("English Health", "health", "en"),

        ("English Science", "science", "en"),

        ("English Entertainment", "entertainment", "en"),

        ("English Sports", "sports", "en"),

        ("Hindi General", "general", "hi"),

        ("Hindi Sports", "sports", "hi"),

        ("Marathi General", "general", "mr"),

        ("Marathi Sports", "sports", "mr")

    ]


    for test_name, category, language in test_cases:

        print()
        print("-----------------------------------")
        print(test_name.upper())
        print("-----------------------------------")

        articles = get_current_news(

            category=category,

            language=language,

            page_size=3
        )


        if articles:

            for index, article in enumerate(
                articles,
                start=1
            ):

                print()
                print(
                    f"{index}. {article.get('title')}"
                )

                source = article.get(
                    "source", {}
                )

                print(
                    "Source:",
                    source.get("name", "Unknown")
                )

        else:

            print(
                "No relevant articles returned."
            )
