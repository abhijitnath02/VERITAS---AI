from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from transformers import pipeline


# ==========================================================
# MODEL INITIALIZATION
# ==========================================================

print("Loading semantic similarity model...")

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

print("Semantic similarity model loaded successfully!")


print("Loading NLI model...")

nli_model = pipeline(
    "text-classification",
    model="cross-encoder/nli-deberta-v3-base"
)

print("NLI model loaded successfully!")


# ==========================================================
# SEMANTIC SIMILARITY
# ==========================================================

def calculate_similarity(
    claim: str,
    evidence: str
) -> float:

    if not claim or not evidence:
        return 0.0

    embeddings = embedding_model.encode(
        [claim, evidence],
        convert_to_numpy=True
    )

    similarity = cosine_similarity(
        [embeddings[0]],
        [embeddings[1]]
    )[0][0]

    return float(similarity)


# ==========================================================
# PREPARE EVIDENCE
# ==========================================================

def prepare_evidence(
    evidence: str
) -> str:

    if not evidence:
        return ""

    words = evidence.split()

    if len(words) > 350:
        words = words[:350]

    return " ".join(words)


# ==========================================================
# NLI PREDICTION
# ==========================================================

def nli_prediction(
    claim: str,
    evidence: str
):

    evidence = prepare_evidence(evidence)

    if not evidence:
        return {
            "label": "neutral",
            "score": 0.0,
            "entailment_score": 0.0,
            "contradiction_score": 0.0,
            "neutral_score": 0.0
        }

    results = nli_model(
        {
            "text": evidence,
            "text_pair": claim
        },
        truncation=True,
        padding=True,
        max_length=512,
        top_k=None
    )

    if results and isinstance(results[0], list):
        results = results[0]

    scores = {}

    for item in results:

        label = item["label"].lower()

        scores[label] = float(
            item["score"]
        )

    entailment_score = scores.get(
        "entailment",
        0.0
    )

    contradiction_score = scores.get(
        "contradiction",
        0.0
    )

    neutral_score = scores.get(
        "neutral",
        0.0
    )

    label_scores = {
        "entailment": entailment_score,
        "contradiction": contradiction_score,
        "neutral": neutral_score
    }

    label = max(
        label_scores,
        key=label_scores.get
    )

    return {
        "label": label,
        "score": label_scores[label],
        "entailment_score": entailment_score,
        "contradiction_score": contradiction_score,
        "neutral_score": neutral_score
    }


# ==========================================================
# DIRECTIONAL RELATIONSHIP CHECK
# ==========================================================

def detect_reversed_relationship(
    claim: str,
    evidence: str
) -> bool:

    """
    Detect simple reversed relationships.

    Example:

        Claim:
        The Sun revolves around the Earth.

        Evidence:
        Earth revolves around the Sun.

    These statements describe the same entities and
    relationship but with the subject and object reversed.

    This helps prevent NLI from incorrectly treating
    strong word overlap as entailment.
    """

    if not claim or not evidence:
        return False

    claim_lower = claim.lower()
    evidence_lower = evidence.lower()

    relationships = [
        "revolves around",
        "orbits",
        "moves around",
        "circles",
        "rotates around"
    ]

    for relationship in relationships:

        if relationship not in claim_lower:
            continue

        if relationship not in evidence_lower:
            continue

        claim_parts = claim_lower.split(
            relationship,
            1
        )

        evidence_parts = evidence_lower.split(
            relationship,
            1
        )

        if len(claim_parts) != 2:
            continue

        if len(evidence_parts) != 2:
            continue

        claim_subject = claim_parts[0].strip()
        claim_object = claim_parts[1].strip()

        evidence_subject = evidence_parts[0].strip()
        evidence_object = evidence_parts[1].strip()

        # --------------------------------------------------
        # Check whether the main entities are reversed.
        # --------------------------------------------------

        entity_pairs = [
            ("sun", "earth"),
            ("earth", "sun"),
            ("mercury", "sun"),
            ("venus", "sun"),
            ("mars", "sun"),
            ("jupiter", "sun"),
            ("saturn", "sun"),
            ("uranus", "sun"),
            ("neptune", "sun")
        ]

        for entity_a, entity_b in entity_pairs:

            claim_reversed = (
                entity_a in claim_subject
                and
                entity_b in claim_object
            )

            evidence_reversed = (
                entity_b in evidence_subject
                and
                entity_a in evidence_object
            )

            if claim_reversed and evidence_reversed:
                return True

    return False


# ==========================================================
# VERIFICATION SCORE
# ==========================================================

def calculate_verification_score(
    nli,
    similarity,
    evidence_score,
    source_reliability
):

    entailment = nli["entailment_score"]
    contradiction = nli["contradiction_score"]

    nli_confidence = max(
        entailment,
        contradiction
    )

    verification_score = (
        0.55 * nli_confidence
        +
        0.20 * similarity
        +
        0.15 * evidence_score
        +
        0.10 * source_reliability
    )

    return round(
        verification_score,
        4
    )


# ==========================================================
# FACT VERIFICATION
# ==========================================================

def verify_claim(
    claim: str,
    evidence_results: list
):

    # ======================================================
    # NO EVIDENCE
    # ======================================================

    if not evidence_results:

        return {
            "verdict": "INSUFFICIENT_EVIDENCE",
            "confidence": 0.0,
            "best_evidence": None
        }

    evaluated_results = []

    # ======================================================
    # EVALUATE EVERY EVIDENCE RESULT
    # ======================================================

    for result in evidence_results:

        evidence_text = result.get(
            "relevant_passage",
            ""
        )

        if not evidence_text:

            evidence_text = result.get(
                "content",
                ""
            )

        if not evidence_text:
            continue

        evidence_text = prepare_evidence(
            evidence_text
        )

        if not evidence_text:
            continue

        # --------------------------------------------------
        # Semantic similarity
        # --------------------------------------------------

        similarity = calculate_similarity(
            claim,
            evidence_text
        )

        # --------------------------------------------------
        # NLI
        # --------------------------------------------------

        nli = nli_prediction(
            claim,
            evidence_text
        )

        # --------------------------------------------------
        # Evidence quality
        # --------------------------------------------------

        evidence_score = float(
            result.get(
                "evidence_score",
                0.0
            )
        )

        # --------------------------------------------------
        # Source reliability
        # --------------------------------------------------

        source_reliability = float(
            result.get(
                "source_reliability",
                0.0
            )
        )

        # --------------------------------------------------
        # Source tier
        # --------------------------------------------------

        source_tier = result.get(
            "source_tier",
            5
        )

        # --------------------------------------------------
        # Directional contradiction
        # --------------------------------------------------

        reversed_relationship = (
            detect_reversed_relationship(
                claim,
                evidence_text
            )
        )

        # --------------------------------------------------
        # If a reversed relationship is detected,
        # override the misleading NLI entailment.
        # --------------------------------------------------

        if reversed_relationship:

            nli["label"] = "contradiction"

            nli["contradiction_score"] = max(
                nli["contradiction_score"],
                0.90
            )

            nli["entailment_score"] = min(
                nli["entailment_score"],
                0.05
            )

            nli["score"] = (
                nli["contradiction_score"]
            )

        # --------------------------------------------------
        # Verification score
        # --------------------------------------------------

        verification_score = calculate_verification_score(
            nli,
            similarity,
            evidence_score,
            source_reliability
        )

        # --------------------------------------------------
        # Store evaluated result
        # --------------------------------------------------

        current_result = {

            **result,

            "relevant_passage":
                evidence_text,

            "semantic_similarity":
                round(
                    similarity,
                    4
                ),

            "nli_label":
                nli["label"],

            "nli_confidence":
                round(
                    nli["score"],
                    4
                ),

            "entailment_score":
                round(
                    nli["entailment_score"],
                    4
                ),

            "contradiction_score":
                round(
                    nli["contradiction_score"],
                    4
                ),

            "neutral_score":
                round(
                    nli["neutral_score"],
                    4
                ),

            "source_reliability":
                source_reliability,

            "source_tier":
                source_tier,

            "verification_score":
                verification_score,

            "reversed_relationship":
                reversed_relationship
        }

        evaluated_results.append(
            current_result
        )

    # ======================================================
    # NO USABLE EVIDENCE
    # ======================================================

    if not evaluated_results:

        return {
            "verdict": "INSUFFICIENT_EVIDENCE",
            "confidence": 0.0,
            "best_evidence": None
        }

    # ======================================================
    # THRESHOLDS
    # ======================================================

    MIN_SIMILARITY = 0.50

    STRONG_ENTAILMENT = 0.70

    STRONG_CONTRADICTION = 0.70

    MIN_EVIDENCE_SCORE = 0.30

    MIN_SOURCE_RELIABILITY = 0.65

    # ======================================================
    # SUPPORTING EVIDENCE
    # ======================================================

    supporting_candidates = [

        result

        for result in evaluated_results

        if (
            result["entailment_score"]
            >= STRONG_ENTAILMENT
            and
            result["semantic_similarity"]
            >= MIN_SIMILARITY
            and
            result["evidence_score"]
            >= MIN_EVIDENCE_SCORE
            and
            result["source_reliability"]
            >= MIN_SOURCE_RELIABILITY
            and
            not result["reversed_relationship"]
        )

    ]

    # ======================================================
    # CONTRADICTING EVIDENCE
    # ======================================================

    contradicting_candidates = [

        result

        for result in evaluated_results

        if (
            result["contradiction_score"]
            >= STRONG_CONTRADICTION
            and
            result["semantic_similarity"]
            >= MIN_SIMILARITY
            and
            result["evidence_score"]
            >= MIN_EVIDENCE_SCORE
            and
            result["source_reliability"]
            >= MIN_SOURCE_RELIABILITY
        )

    ]

    # ======================================================
    # BEST SUPPORTING RESULT
    # ======================================================

    best_entailment = None

    if supporting_candidates:

        best_entailment = max(

            supporting_candidates,

            key=lambda x: (

                x["verification_score"],

                x["entailment_score"],

                x["source_reliability"],

                x["semantic_similarity"]

            )

        )

    # ======================================================
    # BEST CONTRADICTING RESULT
    # ======================================================

    best_contradiction = None

    if contradicting_candidates:

        best_contradiction = max(

            contradicting_candidates,

            key=lambda x: (

                x["verification_score"],

                x["contradiction_score"],

                x["source_reliability"],

                x["semantic_similarity"]

            )

        )

    # ======================================================
    # FINAL VERDICT
    # ======================================================

    if (
        best_entailment is not None
        and
        best_contradiction is not None
    ):

        if (
            best_contradiction["verification_score"]
            >
            best_entailment["verification_score"]
        ):

            verdict = "CONTRADICTED"

            confidence = (
                best_contradiction[
                    "contradiction_score"
                ]
            )

            best_result = best_contradiction

        else:

            verdict = "SUPPORTED"

            confidence = (
                best_entailment[
                    "entailment_score"
                ]
            )

            best_result = best_entailment

    elif best_entailment is not None:

        verdict = "SUPPORTED"

        confidence = (
            best_entailment[
                "entailment_score"
            ]
        )

        best_result = best_entailment

    elif best_contradiction is not None:

        verdict = "CONTRADICTED"

        confidence = (
            best_contradiction[
                "contradiction_score"
            ]
        )

        best_result = best_contradiction

    else:

        # --------------------------------------------------
        # No sufficiently strong supporting or contradicting
        # evidence was found.
        #
        # Even if an evidence result has a relatively high
        # verification score, it must NOT be treated as
        # proof unless it passes the strict thresholds above.
        # --------------------------------------------------

        best_result = max(

            evaluated_results,

            key=lambda x: (

                x["verification_score"],

                x["semantic_similarity"],

                x["evidence_score"],

                x["source_reliability"]

            )

        )

        verdict = "INSUFFICIENT_EVIDENCE"

        confidence = 0.0

    # ======================================================
    # FINAL RESULT
    # ======================================================

    return {

        "verdict":
            verdict,

        "confidence":
            round(
                confidence,
                4
            ),

        "best_evidence":
            best_result
    }

