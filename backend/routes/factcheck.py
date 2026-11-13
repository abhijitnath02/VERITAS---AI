from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime, timezone

from backend.database.mongodb import responses_collection
from backend.services.claim_extractor import extract_claims
from backend.services.search_engine import search_evidence
from backend.services.evidence_ranker import rank_evidence
from backend.services.fact_verifier import verify_claim


# ==========================================================
# ROUTER
# ==========================================================

router = APIRouter(
    prefix="/api/factcheck",
    tags=["Fact Checking"]
)


# ==========================================================
# REQUEST MODEL
# ==========================================================

class FactCheckRequest(BaseModel):

    response: str


# ==========================================================
# FACT CHECK ENDPOINT
# ==========================================================

@router.post("/")
def factcheck(
    request: FactCheckRequest
):

    # ======================================================
    # STEP 1: EXTRACT CLAIMS
    # ======================================================

    claims = extract_claims(
        request.response
    )


    # ======================================================
    # STEP 2: VERIFY EACH CLAIM
    # ======================================================

    verified_claims = []


    for claim in claims:

        # --------------------------------------------------
        # Search for evidence
        # --------------------------------------------------

        search_results = search_evidence(
            claim,
            max_results=5
        )


        # --------------------------------------------------
        # Rank evidence
        # --------------------------------------------------

        ranked_results = rank_evidence(
            search_results
        )


        # --------------------------------------------------
        # Verify claim
        # --------------------------------------------------

        verification = verify_claim(
            claim,
            ranked_results
        )


        # --------------------------------------------------
        # Store claim result
        # --------------------------------------------------

        verified_claims.append({

            "claim":
                claim,

            "verdict":
                verification["verdict"],

            "confidence":
                verification["confidence"],

            "best_evidence":
                verification["best_evidence"]

        })


    # ======================================================
    # STEP 3: DETERMINE OVERALL STATUS
    # ======================================================

    if not verified_claims:

        # --------------------------------------------------
        # No claims were extracted
        # --------------------------------------------------

        overall_status = (
            "INSUFFICIENT_EVIDENCE"
        )

    elif all(
        item["verdict"] == "INSUFFICIENT_EVIDENCE"
        for item in verified_claims
    ):

        # --------------------------------------------------
        # Every claim lacks sufficient evidence.
        #
        # IMPORTANT:
        # Do NOT classify this as PARTIALLY_SUPPORTED.
        # --------------------------------------------------

        overall_status = (
            "INSUFFICIENT_EVIDENCE"
        )

    elif any(
        item["verdict"] == "CONTRADICTED"
        for item in verified_claims
    ):

        # --------------------------------------------------
        # At least one claim is contradicted.
        # --------------------------------------------------

        overall_status = "CONTRADICTED"

    elif all(
        item["verdict"] == "SUPPORTED"
        for item in verified_claims
    ):

        # --------------------------------------------------
        # Every claim is supported.
        # --------------------------------------------------

        overall_status = "SUPPORTED"

    else:

        # --------------------------------------------------
        # Some claims are supported while others lack
        # sufficient evidence.
        #
        # Example:
        #
        # Claim 1 -> SUPPORTED
        # Claim 2 -> INSUFFICIENT_EVIDENCE
        #
        # Therefore:
        # PARTIALLY_SUPPORTED
        # --------------------------------------------------

        overall_status = (
            "PARTIALLY_SUPPORTED"
        )


    # ======================================================
    # STEP 4: STORE COMPLETE ANALYSIS
    # ======================================================

    document = {

        "response":
            request.response,

        "claims":
            claims,

        "claim_count":
            len(claims),

        "verified_claims":
            verified_claims,

        "overall_status":
            overall_status,

        "created_at":
            datetime.now(timezone.utc),

        "status":
            "completed"

    }


    result = responses_collection.insert_one(
        document
    )


    # ======================================================
    # STEP 5: RETURN RESULT
    # ======================================================

    return {

        "message":
            "Response analyzed successfully",

        "analysis_id":
            str(result.inserted_id),

        "status":
            "completed",

        "overall_status":
            overall_status,

        "claim_count":
            len(claims),

        "results":
            verified_claims

    }


# ==========================================================
# ANALYSIS HISTORY ENDPOINT
# ==========================================================

@router.get("/history")
def get_history():

    try:

        analyses = list(
            responses_collection.find(
                {},
                {
                    "response": 1,
                    "claim_count": 1,
                    "overall_status": 1,
                    "created_at": 1,
                    "status": 1
                }
            ).sort(
                "created_at",
                -1
            )
        )


        history = []


        for analysis in analyses:

            history.append({

                "analysis_id":
                    str(analysis["_id"]),

                "response":
                    analysis.get(
                        "response",
                        ""
                    ),

                "claim_count":
                    analysis.get(
                        "claim_count",
                        0
                    ),

                "overall_status":
                    analysis.get(
                        "overall_status",
                        "INSUFFICIENT_EVIDENCE"
                    ),

                "created_at":
                    analysis.get(
                        "created_at"
                    ),

                "status":
                    analysis.get(
                        "status",
                        "completed"
                    )

            })


        return {

            "count":
                len(history),

            "analyses":
                history

        }


    except Exception as e:

        raise HTTPException(

            status_code=500,

            detail=(
                "Failed to retrieve analysis history: "
                f"{str(e)}"
            )

        )

