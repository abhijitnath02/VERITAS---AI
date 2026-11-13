from urllib.parse import urlparse


# ==================================================
# VERITASAI SOURCE RELIABILITY FRAMEWORK
# ==================================================
#
# Tier 1 = Primary / Authoritative Sources
# Tier 2 = Academic / Scientific Sources
# Tier 3 = Established Reference Sources
# Tier 4 = General Websites
# Tier 5 = Social Media / User Generated
#
# Higher reliability = stronger evidence source
# ==================================================


# ==================================================
# TIER 1 — PRIMARY / AUTHORITATIVE
# ==================================================

TIER_1_DOMAINS = {

    "nasa.gov": 1.00,
    "esa.int": 0.98,
    "noaa.gov": 0.98,
    "who.int": 0.98,
    "nih.gov": 0.98,

}


# ==================================================
# TIER 2 — ACADEMIC / SCIENTIFIC
# ==================================================

TIER_2_DOMAINS = {

    "nature.com": 0.94,
    "science.org": 0.94,

}


# ==================================================
# TIER 3 — ESTABLISHED REFERENCE SOURCES
# ==================================================

TIER_3_DOMAINS = {

    "britannica.com": 0.82,
    "howstuffworks.com": 0.78,
    "wikipedia.org": 0.75,

}


# ==================================================
# TIER 5 — SOCIAL MEDIA / USER GENERATED
# ==================================================

TIER_5_DOMAINS = {

    "facebook.com",
    "instagram.com",
    "twitter.com",
    "x.com",
    "tiktok.com",
    "reddit.com",
    "quora.com",
    "youtube.com",

}


# ==================================================
# SOURCE TIER
# ==================================================

def get_source_tier(url: str) -> int:

    try:

        hostname = urlparse(url).hostname

        if not hostname:
            return 5

        hostname = hostname.lower()

        # Remove www.
        if hostname.startswith("www."):
            hostname = hostname[4:]


        # ------------------------------------------
        # Tier 1
        # ------------------------------------------

        for domain in TIER_1_DOMAINS:

            if (
                hostname == domain
                or hostname.endswith("." + domain)
            ):

                return 1


        # ------------------------------------------
        # Tier 2
        # ------------------------------------------

        for domain in TIER_2_DOMAINS:

            if (
                hostname == domain
                or hostname.endswith("." + domain)
            ):

                return 2


        # ------------------------------------------
        # Tier 3
        # ------------------------------------------

        for domain in TIER_3_DOMAINS:

            if (
                hostname == domain
                or hostname.endswith("." + domain)
            ):

                return 3


        # ------------------------------------------
        # Government domains
        # ------------------------------------------

        if hostname.endswith(".gov.in"):
            return 1

        if hostname.endswith(".gov"):
            return 1


        # ------------------------------------------
        # Academic domains
        # ------------------------------------------

        if hostname.endswith(".edu"):
            return 2

        if hostname.endswith(".ac.in"):
            return 2

        if hostname.endswith(".ac.uk"):
            return 2


        # ------------------------------------------
        # Tier 5
        # ------------------------------------------

        for domain in TIER_5_DOMAINS:

            if (
                hostname == domain
                or hostname.endswith("." + domain)
            ):

                return 5


        # ------------------------------------------
        # Default
        # ------------------------------------------

        return 4


    except Exception:

        return 5


# ==================================================
# SOURCE RELIABILITY
# ==================================================

def get_source_reliability(url: str) -> float:

    try:

        hostname = urlparse(url).hostname

        if not hostname:
            return 0.20

        hostname = hostname.lower()

        if hostname.startswith("www."):
            hostname = hostname[4:]


        # ------------------------------------------
        # Tier 1
        # ------------------------------------------

        for domain, reliability in TIER_1_DOMAINS.items():

            if (
                hostname == domain
                or hostname.endswith("." + domain)
            ):

                return reliability


        # ------------------------------------------
        # Tier 2
        # ------------------------------------------

        for domain, reliability in TIER_2_DOMAINS.items():

            if (
                hostname == domain
                or hostname.endswith("." + domain)
            ):

                return reliability


        # ------------------------------------------
        # Tier 3
        # ------------------------------------------

        for domain, reliability in TIER_3_DOMAINS.items():

            if (
                hostname == domain
                or hostname.endswith("." + domain)
            ):

                return reliability


        # ------------------------------------------
        # Government
        # ------------------------------------------

        if hostname.endswith(".gov.in"):
            return 0.95

        if hostname.endswith(".gov"):
            return 0.95


        # ------------------------------------------
        # Academic
        # ------------------------------------------

        if hostname.endswith(".edu"):
            return 0.90

        if hostname.endswith(".ac.in"):
            return 0.90

        if hostname.endswith(".ac.uk"):
            return 0.90


        # ------------------------------------------
        # Tier 5
        # ------------------------------------------

        for domain in TIER_5_DOMAINS:

            if (
                hostname == domain
                or hostname.endswith("." + domain)
            ):

                return 0.20


        # ------------------------------------------
        # Tier 4
        # ------------------------------------------

        return 0.50


    except Exception:

        return 0.20


# ==================================================
# EVIDENCE SCORE
# ==================================================
#
# 60% = Search relevance
# 40% = Source reliability
#
# This combines:
#
#   "How relevant is this evidence?"
#               +
#   "How trustworthy is the source?"
#
# ==================================================

def calculate_evidence_score(
    search_score: float,
    source_reliability: float
):

    score = (
        0.60 * search_score
        +
        0.40 * source_reliability
    )

    return round(score, 4)


# ==================================================
# RANK EVIDENCE
# ==================================================

def rank_evidence(results):

    ranked_results = []


    for result in results:

        # ------------------------------------------
        # Tavily search relevance
        # ------------------------------------------

        search_score = result.get(
            "score",
            0.0
        )


        # ------------------------------------------
        # URL
        # ------------------------------------------

        url = result.get(
            "url",
            ""
        )


        # ------------------------------------------
        # Source Tier
        # ------------------------------------------

        source_tier = get_source_tier(
            url
        )


        # ------------------------------------------
        # Source Reliability
        # ------------------------------------------

        source_reliability = get_source_reliability(
            url
        )


        # ------------------------------------------
        # Evidence Score
        # ------------------------------------------

        evidence_score = calculate_evidence_score(
            search_score,
            source_reliability
        )


        # ------------------------------------------
        # Store ranking information
        # ------------------------------------------

        ranked_results.append({

            **result,

            "source_tier":
                source_tier,

            "source_reliability":
                source_reliability,

            "evidence_score":
                evidence_score

        })


    # ------------------------------------------
    # Highest evidence score first
    # ------------------------------------------

    ranked_results.sort(

        key=lambda x:
            x["evidence_score"],

        reverse=True

    )


    return ranked_results