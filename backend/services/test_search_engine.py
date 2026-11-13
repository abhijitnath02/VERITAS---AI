from backend.services.search_engine import search_evidence


claim = "The Earth is the third planet from the Sun."

results = search_evidence(claim, max_results=5)

print("\nEvidence Results:\n")

for index, result in enumerate(results, start=1):

    print(f"\n--- Result {index} ---")

    print("Title:", result["title"])
    print("URL:", result["url"])
    print("Score:", result["score"])

    print("Content:")
    print(result["content"][:500])