import requests
import re
from difflib import SequenceMatcher


# =========================================================
# NEWS API CONFIGURATION
# =========================================================

API_KEY = "307ef6f32bbe447aad885491aad4c4d9"

EVERYTHING_URL = "https://newsapi.org/v2/everything"


# =========================================================
# STOP WORDS
# =========================================================

STOP_WORDS = {
    "the", "a", "an", "and", "or", "but",
    "is", "are", "was", "were", "be", "been",
    "being", "has", "have", "had",
    "this", "that", "these", "those",
    "with", "from", "for", "into", "about",
    "after", "before", "over", "under",
    "their", "they", "them", "will",
    "would", "could", "should",
    "said", "says", "say",
    "according", "new", "latest",
    "news", "government", "announces",
    "announced"
}


# =========================================================
# TEXT NORMALIZATION
# =========================================================

def normalize_text(text):
    if not text:
        return ""

    text = text.lower()

    text = re.sub(
        r"https?://\S+|www\.\S+",
        "",
        text
    )

    text = re.sub(
        r"[^\w\s]",
        " ",
        text,
        flags=re.UNICODE
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# =========================================================
# EXTRACT SEARCH TERMS
# =========================================================

def extract_search_terms(title):

    if not title:
        return ""

    text = title.strip()

    text = re.sub(
        r"https?://\S+|www\.\S+",
        "",
        text
    )

    text = re.sub(
        r"[^\w\s₹$.-]",
        " ",
        text,
        flags=re.UNICODE
    )

    words = text.split()

    useful_words = []

    for word in words:

        word = word.strip(
            ".,!?;:'\"()[]{}"
        )

        if not word:
            continue

        if len(word) <= 2:
            continue

        if word.lower() in STOP_WORDS:
            continue

        if word not in useful_words:
            useful_words.append(word)

    useful_words = useful_words[:6]

    return " ".join(useful_words)


# =========================================================
# SEARCH RELATED NEWS
# =========================================================

def search_related_news(
    title,
    description="",
    page_size=5
):

    search_terms = extract_search_terms(title)

    if not search_terms:

        print(
            "News Verification: "
            "No useful headline terms found."
        )

        return []


    headers = {
        "X-Api-Key": API_KEY
    }


    params = {

        "q": search_terms,

        "searchIn": "title,description",

        "sortBy": "relevancy",

        "pageSize": page_size
    }


    try:

        response = requests.get(
            EVERYTHING_URL,
            headers=headers,
            params=params,
            timeout=10
        )


        if response.status_code != 200:

            print(
                "News Verification API Error:",
                response.status_code
            )

            try:

                error_data = response.json()

                print(
                    "Message:",
                    error_data.get(
                        "message",
                        "Unknown error"
                    )
                )

            except Exception:
                pass

            return []


        data = response.json()


        if data.get("status") != "ok":

            print(
                "News Verification API Error:",
                data.get(
                    "message",
                    "Unknown News API error"
                )
            )

            return []


        articles = data.get(
            "articles",
            []
        )


        related_articles = []

        original_title = (
            title.strip().lower()
        )


        for article in articles:

            article_title = (
                article.get("title") or ""
            ).strip()


            if not article_title:
                continue


            if (
                article_title.lower()
                == original_title
            ):
                continue


            source = article.get(
                "source",
                {}
            )


            related_articles.append({

                "title": article_title,

                "description":
                    article.get(
                        "description"
                    ) or "",

                "url":
                    article.get(
                        "url"
                    ) or "",

                "source":
                    source.get(
                        "name"
                    ) or "Unknown Source",

                "publishedAt":
                    article.get(
                        "publishedAt"
                    ) or "",

                "urlToImage":
                    article.get(
                        "urlToImage"
                    ) or ""

            })


        # -------------------------------------------------
        # FALLBACK SEARCH
        # -------------------------------------------------

        if not related_articles:

            fallback_words = (
                search_terms.split()
            )


            if len(fallback_words) > 2:

                fallback_query = (
                    " OR ".join(
                        fallback_words[:3]
                    )
                )


                fallback_params = {

                    "q": fallback_query,

                    "searchIn":
                        "title,description",

                    "sortBy":
                        "publishedAt",

                    "pageSize":
                        page_size
                }


                fallback_response = requests.get(

                    EVERYTHING_URL,

                    headers=headers,

                    params=fallback_params,

                    timeout=10
                )


                if (
                    fallback_response.status_code
                    == 200
                ):

                    fallback_data = (
                        fallback_response.json()
                    )


                    if (
                        fallback_data.get(
                            "status"
                        )
                        == "ok"
                    ):

                        fallback_articles = (
                            fallback_data.get(
                                "articles",
                                []
                            )
                        )


                        for article in fallback_articles:

                            article_title = (
                                article.get(
                                    "title"
                                ) or ""
                            ).strip()


                            if not article_title:
                                continue


                            if (
                                article_title.lower()
                                == original_title
                            ):
                                continue


                            source = article.get(
                                "source",
                                {}
                            )


                            related_articles.append({

                                "title":
                                    article_title,

                                "description":
                                    article.get(
                                        "description"
                                    ) or "",

                                "url":
                                    article.get(
                                        "url"
                                    ) or "",

                                "source":
                                    source.get(
                                        "name"
                                    ) or "Unknown Source",

                                "publishedAt":
                                    article.get(
                                        "publishedAt"
                                    ) or "",

                                "urlToImage":
                                    article.get(
                                        "urlToImage"
                                    ) or ""

                            })


                            if (
                                len(
                                    related_articles
                                )
                                >= page_size
                            ):
                                break


        return related_articles[
            :page_size
        ]


    except requests.exceptions.RequestException as error:

        print(
            "News Verification "
            "Connection Error:",
            error
        )

        return []


    except Exception as error:

        print(
            "News Verification Error:",
            error
        )

        return []


# =========================================================
# CLAIM MATCH SCORE
# =========================================================

def calculate_claim_match(
    original_title,
    related_title
):

    original = normalize_text(
        original_title
    )

    related = normalize_text(
        related_title
    )


    if not original or not related:
        return 0


    # ---------------------------------------------
    # Overall text similarity
    # ---------------------------------------------

    sequence_score = (
        SequenceMatcher(
            None,
            original,
            related
        ).ratio()
        * 100
    )


    # ---------------------------------------------
    # Keyword overlap
    # ---------------------------------------------

    original_words = set(
        word
        for word in original.split()
        if len(word) > 2
        and word not in STOP_WORDS
    )


    related_words = set(
        word
        for word in related.split()
        if len(word) > 2
        and word not in STOP_WORDS
    )


    if original_words:

        overlap = (
            len(
                original_words
                & related_words
            )
            / len(original_words)
        ) * 100

    else:

        overlap = 0


    # ---------------------------------------------
    # Combined score
    # ---------------------------------------------

    claim_match = round(
        (sequence_score * 0.45)
        +
        (overlap * 0.55)
    )


    if claim_match > 100:
        claim_match = 100

    if claim_match < 0:
        claim_match = 0


    return claim_match


# =========================================================
# ADD MATCH SCORES TO ARTICLES
# =========================================================

def score_related_articles(
    original_title,
    articles
):

    scored_articles = []


    for article in articles:

        match_score = calculate_claim_match(

            original_title,

            article.get(
                "title",
                ""
            )
        )


        article["claim_match"] = (
            match_score
        )


        scored_articles.append(
            article
        )


    scored_articles.sort(
        key=lambda article:
            article.get(
                "claim_match",
                0
            ),
        reverse=True
    )


    return scored_articles


# =========================================================
# SOURCE AGREEMENT
# =========================================================

def calculate_source_agreement(
    articles
):

    sources = set()


    for article in articles:

        source = (
            article.get(
                "source"
            ) or ""
        ).strip().lower()


        if source:

            sources.add(source)


    source_count = len(sources)


    if source_count == 0:
        return 0

    if source_count == 1:
        return 35

    if source_count == 2:
        return 55

    if source_count == 3:
        return 70

    if source_count == 4:
        return 80

    return 90


# =========================================================
# AVERAGE CLAIM MATCH
# =========================================================

def calculate_average_claim_match(
    articles
):

    scores = []


    for article in articles:

        score = article.get(
            "claim_match",
            0
        )

        if score > 0:

            scores.append(score)


    if not scores:
        return 0


    return round(
        sum(scores)
        / len(scores)
    )


# =========================================================
# VERIFICATION STATUS
# =========================================================

def get_verification_status(
    articles,
    source_agreement,
    claim_match
):

    sources = set()


    for article in articles:

        source = (
            article.get(
                "source"
            ) or ""
        ).strip().lower()


        if source:

            sources.add(source)


    source_count = len(sources)


    # -------------------------------------------------
    # NO COVERAGE
    # -------------------------------------------------

    if source_count == 0:

        return {

            "status":
                "Needs Verification",

            "level":
                "caution",

            "message":
                "RegionalGuard could not find "
                "sufficient related coverage "
                "for this claim. Verify the "
                "information using an official "
                "or trusted source."

        }


    # -------------------------------------------------
    # HIGH MATCH + MULTIPLE SOURCES
    # -------------------------------------------------

    if (
        source_count >= 2
        and claim_match >= 65
    ):

        return {

            "status":
                "Supported",

            "level":
                "supporting",

            "message":
                "Related coverage from multiple "
                "independent news sources closely "
                "matches the selected claim. "
                "This provides supporting evidence, "
                "but does not guarantee that the "
                "claim is completely true."

        }


    # -------------------------------------------------
    # MULTIPLE SOURCES + MODERATE MATCH
    # -------------------------------------------------

    if (
        source_count >= 2
        and claim_match >= 40
    ):

        return {

            "status":
                "Partially Supported",

            "level":
                "caution",

            "message":
                "Multiple sources discuss a related "
                "topic, but the available coverage "
                "does not closely match every part "
                "of the original claim. Additional "
                "verification is recommended."

        }


    # -------------------------------------------------
    # ONE SOURCE
    # -------------------------------------------------

    if source_count == 1:

        return {

            "status":
                "Limited Coverage",

            "level":
                "caution",

            "message":
                "Related coverage was found from "
                "only one source. Independent "
                "confirmation is recommended "
                "before treating the claim as "
                "verified."

        }


    # -------------------------------------------------
    # LOW MATCH
    # -------------------------------------------------

    return {

        "status":
            "Needs Verification",

        "level":
            "caution",

        "message":
            "Some related news coverage was found, "
            "but the available articles do not "
            "provide enough evidence to confidently "
            "support the original claim."

    }


# =========================================================
# MAIN VERIFICATION FUNCTION
# =========================================================

def verify_news_claim(
    title,
    description=""
):

    related_articles = search_related_news(

        title,

        description,

        page_size=5

    )


    # Add claim-match score

    related_articles = score_related_articles(

        title,

        related_articles

    )


    # Source agreement

    source_agreement = (
        calculate_source_agreement(
            related_articles
        )
    )


    # Average claim match

    claim_match = (
        calculate_average_claim_match(
            related_articles
        )
    )


    # Verification status

    verification = (
        get_verification_status(

            related_articles,

            source_agreement,

            claim_match

        )
    )


    # Unique sources

    sources = set()


    for article in related_articles:

        source = (
            article.get(
                "source"
            ) or ""
        ).strip()


        if source:

            sources.add(source)


    return {

        "claim":
            title,

        "related_articles":
            related_articles,

        "source_agreement":
            source_agreement,

        "claim_match":
            claim_match,

        "status":
            verification[
                "status"
            ],

        "level":
            verification[
                "level"
            ],

        "message":
            verification[
                "message"
            ],

        "sources_found":
            len(sources)

    }


# =========================================================
# TEST
# =========================================================

if __name__ == "__main__":

    print()

    print(
        "==================================="
    )

    print(
        "REGIONALGUARD NEWS VERIFICATION TEST"
    )

    print(
        "==================================="
    )


    test_title = (
        "Government announces new scheme "
        "for farmers"
    )


    test_description = (

        "The government has announced "
        "a new scheme to provide "
        "financial support to farmers."

    )


    print()

    print(
        "SEARCH TERMS"
    )

    print(
        "-----------------------------------"
    )

    print(
        extract_search_terms(
            test_title
        )
    )


    print()

    print(
        "SEARCHING RELATED NEWS..."
    )

    print(
        "-----------------------------------"
    )


    result = verify_news_claim(

        test_title,

        test_description

    )


    print()

    print(
        "CLAIM"
    )

    print(
        "-----------------------------------"
    )

    print(
        result["claim"]
    )


    print()

    print(
        "VERIFICATION STATUS"
    )

    print(
        "-----------------------------------"
    )

    print(
        result["status"]
    )


    print()

    print(
        "SOURCE AGREEMENT"
    )

    print(
        "-----------------------------------"
    )

    print(
        str(
            result[
                "source_agreement"
            ]
        )
        + "%"
    )


    print()

    print(
        "CLAIM MATCH"
    )

    print(
        "-----------------------------------"
    )

    print(
        str(
            result[
                "claim_match"
            ]
        )
        + "%"
    )


    print()

    print(
        "SOURCES FOUND"
    )

    print(
        "-----------------------------------"
    )

    print(
        result[
            "sources_found"
        ]
    )


    print()

    print(
        "RELATED ARTICLES"
    )

    print(
        "-----------------------------------"
    )


    if result[
        "related_articles"
    ]:

        for index, article in enumerate(

            result[
                "related_articles"
            ],

            start=1

        ):

            print(
                f"{index}. "
                f"{article['title']}"
            )

            print(
                "   Source:",
                article[
                    "source"
                ]
            )

            print(
                "   Claim Match:",
                str(
                    article.get(
                        "claim_match",
                        0
                    )
                )
                + "%"
            )

            print(
                "   URL:",
                article[
                    "url"
                ]
            )

            print()

    else:

        print(
            "No related articles found."
        )


    print()

    print(
        "VERIFICATION MESSAGE"
    )

    print(
        "-----------------------------------"
    )

    print(
        result[
            "message"
        ]
    )


    print()

    print(
        "==================================="
    )