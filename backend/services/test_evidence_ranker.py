from backend.services.search_engine import search_evidence
from backend.services.evidence_ranker import rank_evidence


# ==================================================
# TEST CLAIM
# ==================================================

claim = "The Earth is the third planet from the Sun."


# ==================================================
# SEARCH EVIDENCE
# ==================================================

results = search_evidence(
    claim,
    max_results=5
)


# ==================================================
# RANK EVIDENCE
# ==================================================

ranked_results = rank_evidence(
    results
)


# ==================================================
# DISPLAY RESULTS
# ==================================================

print("\n" + "=" * 60)
print("VERITASAI — EVIDENCE RANKING TEST")
print("=" * 60)

print("\nClaim:")
print(claim)

print("\nRanked Evidence:")


for index, result in enumerate(
    ranked_results,
    start=1
):

    print("\n" + "-" * 60)

    print(f"Evidence {index}")

    print("-" * 60)

    print(
        "Title:",
        result.get("title")
    )

    print(
        "URL:",
        result.get("url")
    )

    print(
        "Search Score:",
        result.get("score")
    )

    print(
        "Source Tier:",
        result.get("source_tier")
    )

    print(
        "Source Reliability:",
        result.get("source_reliability")
    )

    print(
        "Evidence Score:",
        result.get("evidence_score")
    )


print("\n" + "=" * 60)
print("Evidence ranking completed successfully.")
print("=" * 60)