from backend.services.evidence_cleaner import clean_evidence


raw_text = """
Earth is the third planet from the Sun and the only astronomical
object known to harbor life.

### Related

Simplify the expression 3×3−473×7−3.

There are 7 characteristics of living things?

Solve 2x+3<7.

Find the volume of a sphere radius 7 cm.

Solve 3(x + 7) = 15.
"""


print("\n==============================")
print("EVIDENCE CLEANING TEST")
print("==============================")

print("\nOriginal Evidence:")
print(raw_text)

cleaned = clean_evidence(raw_text)

print("\nCleaned Evidence:")
print(cleaned)