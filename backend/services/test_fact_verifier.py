from backend.services.search_engine import search_evidence
from backend.services.evidence_ranker import rank_evidence
from backend.services.fact_verifier import verify_claim


# ==========================================================
# FACT VERIFICATION TEST SUITE
# ==========================================================

TEST_CLAIMS = [

    # ------------------------------------------------------
    # Test 1: TRUE CLAIM
    # ------------------------------------------------------
    {
        "name": "TRUE CLAIM",
        "claim": "The Earth is the third planet from the Sun."
    },

    # ------------------------------------------------------
    # Test 2: FALSE CLAIM
    # ------------------------------------------------------
    {
        "name": "FALSE CLAIM",
        "claim": "The Earth is the fourth planet from the Sun."
    },

    # ------------------------------------------------------
    # Test 3: LIKELY HALLUCINATION
    # ------------------------------------------------------
    {
        "name": "UNSUPPORTED CLAIM",
        "claim": "The Earth contains exactly 847293 underground cities."
    }
]


# ==========================================================
# RUN TESTS
# ==========================================================

for test in TEST_CLAIMS:

    test_name = test["name"]
    claim = test["claim"]

    print("\n")
    print("=" * 60)
    print(test_name)
    print("=" * 60)

    print("\nClaim:")
    print(claim)

    # ------------------------------------------------------
    # STEP 1: SEARCH
    # ------------------------------------------------------

    print("\nSearching for evidence...\n")

    results = search_evidence(
        claim,
        max_results=5
    )

    if not results:

        print("No evidence found.")

        print("\nVerdict: INSUFFICIENT_EVIDENCE")

        continue

    # ------------------------------------------------------
    # STEP 2: RANK
    # ------------------------------------------------------

    print("Ranking evidence...\n")

    ranked_results = rank_evidence(
        results
    )

    # ------------------------------------------------------
    # STEP 3: VERIFY
    # ------------------------------------------------------

    print("Verifying claim...\n")

    verification = verify_claim(
        claim,
        ranked_results
    )

    # ------------------------------------------------------
    # FINAL RESULT
    # ------------------------------------------------------

    print("=" * 40)
    print("RESULT")
    print("=" * 40)

    print(
        "Verdict:",
        verification.get(
            "verdict",
            "UNKNOWN"
        )
    )

    print(
        "Confidence:",
        verification.get(
            "confidence",
            0.0
        )
    )

    # ------------------------------------------------------
    # BEST EVIDENCE
    # ------------------------------------------------------

    evidence = verification.get(
        "best_evidence"
    )

    if evidence:

        print("\nBest Evidence:")
        print("-" * 40)

        print(
            "Title:",
            evidence.get(
                "title",
                "N/A"
            )
        )

        print(
            "URL:",
            evidence.get(
                "url",
                "N/A"
            )
        )

        print(
            "Relevant Passage:",
            evidence.get(
                "relevant_passage",
                "N/A"
            )
        )

        print(
            "Semantic Similarity:",
            evidence.get(
                "semantic_similarity",
                "N/A"
            )
        )

        print(
            "NLI Label:",
            evidence.get(
                "nli_label",
                "N/A"
            )
        )

        print(
            "NLI Confidence:",
            evidence.get(
                "nli_confidence",
                "N/A"
            )
        )

        print(
            "Entailment Score:",
            evidence.get(
                "entailment_score",
                "N/A"
            )
        )

        print(
            "Contradiction Score:",
            evidence.get(
                "contradiction_score",
                "N/A"
            )
        )

        print(
            "Neutral Score:",
            evidence.get(
                "neutral_score",
                "N/A"
            )
        )

        print(
            "Source Reliability:",
            evidence.get(
                "source_reliability",
                "N/A"
            )
        )

        print(
            "Evidence Score:",
            evidence.get(
                "evidence_score",
                "N/A"
            )
        )

        print(
            "Verification Score:",
            evidence.get(
                "verification_score",
                "N/A"
            )
        )

    else:

        print("\nNo usable evidence found.")


print("\n")
print("=" * 60)
print("ALL FACT VERIFICATION TESTS COMPLETED")
print("=" * 60)