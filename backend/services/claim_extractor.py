import re


def extract_claims(text: str):
    """
    Extract individual factual claims from an LLM response.

    Current version uses sentence-based extraction.
    Later this will be upgraded with NLP/LLM-based claim detection.
    """

    # Split text into sentences
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())

    claims = []

    for sentence in sentences:

        sentence = sentence.strip()

        # Ignore very short sentences
        if len(sentence) < 10:
            continue

        claims.append(sentence)

    return claims