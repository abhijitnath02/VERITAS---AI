from fastapi import APIRouter, HTTPException
from bson import ObjectId

from backend.database.mongodb import responses_collection

router = APIRouter(
    prefix="/api/history",
    tags=["History"]
)


# ==========================================================
# GET ALL ANALYSIS HISTORY
# ==========================================================

@router.get("/")
def get_history():

    documents = responses_collection.find().sort(
        "created_at",
        -1
    )

    analyses = []

    for doc in documents:

        analyses.append({
            "analysis_id": str(doc["_id"]),
            "response": doc.get("response", ""),
            "claim_count": doc.get("claim_count", 0),
            "overall_status": doc.get(
                "overall_status",
                "INSUFFICIENT_EVIDENCE"
            ),
            "created_at": doc.get("created_at"),
            "status": doc.get("status", "unknown")
        })

    return {
        "count": len(analyses),
        "analyses": analyses
    }


# ==========================================================
# GET SINGLE ANALYSIS
# ==========================================================

@router.get("/{analysis_id}")
def get_analysis(analysis_id: str):

    # Validate MongoDB ObjectId
    if not ObjectId.is_valid(analysis_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid analysis ID"
        )

    document = responses_collection.find_one(
        {"_id": ObjectId(analysis_id)}
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found"
        )

    return {
        "analysis_id": str(document["_id"]),
        "response": document.get("response", ""),
        "claims": document.get("claims", []),
        "claim_count": document.get("claim_count", 0),
        "verified_claims": document.get(
            "verified_claims",
            []
        ),
        "overall_status": document.get(
            "overall_status",
            "INSUFFICIENT_EVIDENCE"
        ),
        "created_at": document.get("created_at"),
        "status": document.get("status", "unknown")
    }