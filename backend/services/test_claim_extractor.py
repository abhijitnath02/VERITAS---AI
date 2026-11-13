from backend.services.claim_extractor import extract_claims


text = """
The Earth is the third planet from the Sun.
Jupiter is the largest planet in the solar system.
The Moon has no atmosphere.
"""


claims = extract_claims(text)

print("\nExtracted Claims:\n")

for index, claim in enumerate(claims, start=1):
    print(f"Claim {index}: {claim}")