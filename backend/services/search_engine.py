import os

from dotenv import load_dotenv
from tavily import TavilyClient

from backend.services.evidence_cleaner import clean_evidence


# --------------------------------------------------
# Load Environment Variables
# --------------------------------------------------

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not TAVILY_API_KEY:
    raise ValueError(
        "TAVILY_API_KEY is not configured in .env"
    )


# --------------------------------------------------
# Tavily Client
# --------------------------------------------------

client = TavilyClient(
    api_key=TAVILY_API_KEY
)


# --------------------------------------------------
# Search Evidence
# --------------------------------------------------

def search_evidence(
    query: str,
    max_results: int = 5
):
    """
    Search the web for evidence related to
    a factual claim.

    Raw Tavily content is cleaned before
    being returned to the rest of the pipeline.
    """

    response = client.search(
        query=query,
        search_depth="advanced",
        max_results=max_results,
        include_answer=False
    )


    results = []


    # --------------------------------------------------
    # Process Search Results
    # --------------------------------------------------

    for result in response.get(
        "results",
        []
    ):

        raw_content = result.get(
            "content",
            ""
        )


        # ----------------------------------------------
        # Clean webpage content
        # ----------------------------------------------

        cleaned_content = clean_evidence(
            raw_content,
            query
    )


        # ----------------------------------------------
        # Store result
        # ----------------------------------------------

        results.append({

            "title":
                result.get("title"),

            "url":
                result.get("url"),

            "content":
                cleaned_content,

            "score":
                result.get("score")
        })


    return results