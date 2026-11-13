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

    # Keep evidence reasonably short for NLI.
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

    # ------------------------------------------------------
    # Run NLI model
    # ------------------------------------------------------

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

    # ------------------------------------------------------
    # Handle Transformers output formats
    # ------------------------------------------------------

    if results and isinstance(results[0], list):
        results = results[0]

    # ------------------------------------------------------
    # Convert labels to scores
    # ------------------------------------------------------

    scores = {}

    for item in results:

        label = item["label"].lower()

        scores[label] = float(
            item["score"]
        )

    # ------------------------------------------------------
    # Individual NLI scores
    # ------------------------------------------------------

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

    # ------------------------------------------------------
    # Determine strongest NLI label
    # ------------------------------------------------------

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
# VERIFICATION SCORE
# ==========================================================

def calculate_verification_score(
    nli,
    similarity,
    evidence_score
):

    entailment = nli["entailment_score"]
    contradiction = nli["contradiction_score"]

    # NLI is the strongest signal.
    nli_confidence = max(
        entailment,
        contradiction
    )

    verification_score = (
        0.65 * nli_confidence
        +
        0.20 * similarity
        +
        0.15 * evidence_score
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

        # --------------------------------------------------
        # Prefer cleaned relevant passage
        # --------------------------------------------------

        evidence_text = result.get(
            "relevant_passage",
            ""
        )

        # --------------------------------------------------
        # Fall back to raw content
        # --------------------------------------------------

        if not evidence_text:

            evidence_text = result.get(
                "content",
                ""
            )

        if not evidence_text:
            continue

        # --------------------------------------------------
        # Prepare evidence
        # --------------------------------------------------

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
        # Verification score
        # --------------------------------------------------

        verification_score = calculate_verification_score(
            nli,
            similarity,
            evidence_score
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

            "verification_score":
                verification_score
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
    # FIND BEST SUPPORTING EVIDENCE
    # ======================================================

    best_entailment = max(
        evaluated_results,
        key=lambda x: (
            x["entailment_score"],
            x["semantic_similarity"],
            x["evidence_score"]
        )
    )

    # ======================================================
    # FIND BEST CONTRADICTING EVIDENCE
    # ======================================================

    best_contradiction = max(
        evaluated_results,
        key=lambda x: (
            x["contradiction_score"],
            x["semantic_similarity"],
            x["evidence_score"]
        )
    )

    # ======================================================
    # THRESHOLDS
    # ======================================================

    MIN_SIMILARITY = 0.50

    STRONG_ENTAILMENT = 0.70

    STRONG_CONTRADICTION = 0.70

    MIN_EVIDENCE_SCORE = 0.30

    # ======================================================
    # SUPPORT SIGNAL
    # ======================================================

    support_is_strong = (
        best_entailment["entailment_score"]
        >= STRONG_ENTAILMENT
        and
        best_entailment["semantic_similarity"]
        >= MIN_SIMILARITY
        and
        best_entailment["evidence_score"]
        >= MIN_EVIDENCE_SCORE
    )

    # ======================================================
    # CONTRADICTION SIGNAL
    # ======================================================

    contradiction_is_strong = (
        best_contradiction["contradiction_score"]
        >= STRONG_CONTRADICTION
        and
        best_contradiction["semantic_similarity"]
        >= MIN_SIMILARITY
        and
        best_contradiction["evidence_score"]
        >= MIN_EVIDENCE_SCORE
    )

    # ======================================================
    # IMPORTANT:
    #
    # Compare SUPPORT vs CONTRADICTION
    #
    # This prevents the system from blindly choosing
    # SUPPORTED just because supporting evidence exists.
    # ======================================================

    if support_is_strong and contradiction_is_strong:

        if (
            best_contradiction["contradiction_score"]
            >
            best_entailment["entailment_score"]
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

    # ======================================================
    # STRONG SUPPORT ONLY
    # ======================================================

    elif support_is_strong:

        verdict = "SUPPORTED"

        confidence = (
            best_entailment[
                "entailment_score"
            ]
        )

        best_result = best_entailment

    # ======================================================
    # STRONG CONTRADICTION ONLY
    # ======================================================

    elif contradiction_is_strong:

        verdict = "CONTRADICTED"

        confidence = (
            best_contradiction[
                "contradiction_score"
            ]
        )

        best_result = best_contradiction

    # ======================================================
    # INSUFFICIENT EVIDENCE
    # ======================================================

    else:

        # Choose the strongest available evidence
        # for reporting purposes.

        best_result = max(
            evaluated_results,
            key=lambda x: (
                x["verification_score"],
                x["semantic_similarity"],
                x["evidence_score"]
            )
        )

        verdict = "INSUFFICIENT_EVIDENCE"

        confidence = (
            best_result[
                "verification_score"
            ]
        )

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