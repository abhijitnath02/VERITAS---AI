from urllib.parse import urlparse


# ==========================================================
# VERITASAI SOURCE TIERS
# ==========================================================
#
# Tier 1 = Primary / authoritative
# Tier 2 = Academic / scientific
# Tier 3 = Established reference
# Tier 4 = General websites
# Tier 5 = Social media / user-generated
#
# Lower tier number = higher trust.
#


# ==========================================================
# TIER 1 — PRIMARY / AUTHORITATIVE
# ==========================================================

TIER_1_DOMAINS = {

    "nasa.gov": 1.00,
    "esa.int": 0.98,
    "noaa.gov": 0.98,
    "nih.gov": 0.98,
    "who.int": 0.98,

}


# ==========================================================
# TIER 2 — ACADEMIC / SCIENTIFIC
# ==========================================================

TIER_2_DOMAINS = {

    "nature.com": 0.97,
    "science.org": 0.97,

}


# ==========================================================
# TIER 3 — ESTABLISHED REFERENCE
# ==========================================================

TIER_3_DOMAINS = {

    "britannica.com": 0.92,
    "ck12.org": 0.88,
    "howstuffworks.com": 0.78,
    "wikipedia.org": 0.75,

}


# ==========================================================
# TIER 5 — SOCIAL / USER-GENERATED
# ==========================================================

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


# ==========================================================
# NORMALIZE HOSTNAME
# ==========================================================

def normalize_hostname(
    url: str
) -> str:

    try:

        hostname = urlparse(
            url
        ).hostname

        if not hostname:

            return ""

        hostname = hostname.lower()

        if hostname.startswith(
            "www."
        ):

            hostname = hostname[4:]

        return hostname

    except Exception:

        return ""


# ==========================================================
# CHECK DOMAIN MATCH
# ==========================================================

def domain_matches(
    hostname: str,
    domain: str
) -> bool:

    return (
        hostname == domain
        or
        hostname.endswith(
            "." + domain
        )
    )


# ==========================================================
# GET SOURCE TIER
# ==========================================================

def get_source_tier(
    url: str
) -> int:

    hostname = normalize_hostname(
        url
    )

    if not hostname:

        return 5


    # ------------------------------------------------------
    # Tier 5
    # ------------------------------------------------------

    for domain in TIER_5_DOMAINS:

        if domain_matches(
            hostname,
            domain
        ):

            return 5


    # ------------------------------------------------------
    # Tier 1
    # ------------------------------------------------------

    for domain in TIER_1_DOMAINS:

        if domain_matches(
            hostname,
            domain
        ):

            return 1


    # ------------------------------------------------------
    # Tier 2
    # ------------------------------------------------------

    for domain in TIER_2_DOMAINS:

        if domain_matches(
            hostname,
            domain
        ):

            return 2


    # ------------------------------------------------------
    # Tier 3
    # ------------------------------------------------------

    for domain in TIER_3_DOMAINS:

        if domain_matches(
            hostname,
            domain
        ):

            return 3


    # ------------------------------------------------------
    # Government domains
    # ------------------------------------------------------

    if hostname.endswith(
        ".gov.in"
    ):

        return 1


    if hostname.endswith(
        ".gov"
    ):

        return 1


    # ------------------------------------------------------
    # Academic domains
    # ------------------------------------------------------

    if (
        hostname.endswith(".edu")
        or
        hostname.endswith(".edu.in")
        or
        hostname.endswith(".ac.uk")
        or
        hostname.endswith(".ac.in")
    ):

        return 2


    # ------------------------------------------------------
    # General website
    # ------------------------------------------------------

    return 4


# ==========================================================
# SOURCE RELIABILITY
# ==========================================================

def get_source_reliability(
    url: str
) -> float:

    hostname = normalize_hostname(
        url
    )

    if not hostname:

        return 0.20


    # ------------------------------------------------------
    # Tier 5
    # ------------------------------------------------------

    for domain in TIER_5_DOMAINS:

        if domain_matches(
            hostname,
            domain
        ):

            return 0.20


    # ------------------------------------------------------
    # Tier 1
    # ------------------------------------------------------

    for domain, reliability in TIER_1_DOMAINS.items():

        if domain_matches(
            hostname,
            domain
        ):

            return reliability


    # ------------------------------------------------------
    # Tier 2
    # ------------------------------------------------------

    for domain, reliability in TIER_2_DOMAINS.items():

        if domain_matches(
            hostname,
            domain
        ):

            return reliability


    # ------------------------------------------------------
    # Tier 3
    # ------------------------------------------------------

    for domain, reliability in TIER_3_DOMAINS.items():

        if domain_matches(
            hostname,
            domain
        ):

            return reliability


    # ------------------------------------------------------
    # Government
    # ------------------------------------------------------

    if (
        hostname.endswith(".gov")
        or
        hostname.endswith(".gov.in")
    ):

        return 0.95


    # ------------------------------------------------------
    # Academic
    # ------------------------------------------------------

    if (
        hostname.endswith(".edu")
        or
        hostname.endswith(".edu.in")
        or
        hostname.endswith(".ac.uk")
        or
        hostname.endswith(".ac.in")
    ):

        return 0.90


    # ------------------------------------------------------
    # General websites
    # ------------------------------------------------------

    return 0.30


# ==========================================================
# EVIDENCE SCORE
# ==========================================================

def calculate_evidence_score(
    search_score: float,
    source_reliability: float,
    source_tier: int
) -> float:

    # ------------------------------------------------------
    # Normalize search score
    # ------------------------------------------------------

    search_score = max(
        0.0,
        min(
            float(search_score),
            1.0
        )
    )


    # ------------------------------------------------------
    # Normalize reliability
    # ------------------------------------------------------

    source_reliability = max(
        0.0,
        min(
            float(source_reliability),
            1.0
        )
    )


    # ------------------------------------------------------
    # Base score
    #
    # Reliability has more influence than raw search
    # ranking because trustworthy sources are important
    # for factual verification.
    # ------------------------------------------------------

    base_score = (
        0.40 * search_score
        +
        0.50 * source_reliability
    )


    # ------------------------------------------------------
    # Tier adjustment
    # ------------------------------------------------------

    tier_bonus = {

        1: 0.10,

        2: 0.07,

        3: 0.03,

        4: 0.00,

        5: -0.10

    }.get(
        source_tier,
        0.00
    )


    # ------------------------------------------------------
    # Final evidence score
    # ------------------------------------------------------

    score = (
        base_score
        +
        tier_bonus
    )


    # ------------------------------------------------------
    # Keep score between 0 and 1
    # ------------------------------------------------------

    score = max(
        0.0,
        min(
            score,
            1.0
        )
    )


    return round(
        score,
        4
    )


# ==========================================================
# RANK EVIDENCE
# ==========================================================

def rank_evidence(
    results
):

    ranked_results = []


    # ------------------------------------------------------
    # Handle empty search results safely
    # ------------------------------------------------------

    if not results:

        return []


    # ======================================================
    # PROCESS EACH SEARCH RESULT
    # ======================================================

    for result in results:

        # --------------------------------------------------
        # Tavily search score
        # --------------------------------------------------

        search_score = float(
            result.get(
                "score",
                0.0
            )
        )


        # --------------------------------------------------
        # URL
        # --------------------------------------------------

        url = result.get(
            "url",
            ""
        )


        # --------------------------------------------------
        # Source tier
        # --------------------------------------------------

        source_tier = get_source_tier(
            url
        )


        # --------------------------------------------------
        # Source reliability
        # --------------------------------------------------

        source_reliability = (
            get_source_reliability(
                url
            )
        )


        # --------------------------------------------------
        # Evidence score
        # --------------------------------------------------

        evidence_score = (
            calculate_evidence_score(

                search_score,

                source_reliability,

                source_tier

            )
        )


        # --------------------------------------------------
        # Store enriched result
        # --------------------------------------------------

        ranked_results.append({

            **result,

            "source_tier":
                source_tier,

            "source_reliability":
                source_reliability,

            "evidence_score":
                evidence_score

        })


    # ======================================================
    # SORT RESULTS
    # ======================================================
    #
    # Primary:
    #   Evidence quality
    #
    # Secondary:
    #   Source reliability
    #
    # Tertiary:
    #   Search relevance
    #
    # Final:
    #   Better source tier
    #

    ranked_results.sort(

        key=lambda x: (

            x.get(
                "evidence_score",
                0.0
            ),

            x.get(
                "source_reliability",
                0.0
            ),

            x.get(
                "score",
                0.0
            ),

            -x.get(
                "source_tier",
                5
            )

        ),

        reverse=True

    )


    return ranked_results

