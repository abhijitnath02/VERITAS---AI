import re


# ==================================================
# Evidence Cleaner
# ==================================================

def clean_evidence(
    text: str,
    claim: str = ""
) -> str:
    """
    Clean webpage evidence and extract the most useful
    factual context for claim verification.

    The cleaner:
    1. Removes webpage/navigation noise.
    2. Removes related-question content.
    3. Removes obvious mathematical noise.
    4. Splits evidence into sentences.
    5. Scores sentences against the claim.
    6. Keeps neighboring sentences so NLI receives
       enough factual context.
    """

    if not text:
        return ""


    # ==================================================
    # 1. Normalize whitespace
    # ==================================================

    text = text.replace("\n", " ")

    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    if not text:
        return ""


    # ==================================================
    # 2. Remove webpage noise sections
    # ==================================================

    noise_sections = [
        "### Related",
        "## Related",
        "Related questions",
        "Related articles",
        "You may also like",
        "People also ask",
        "People Also Ask",
        "See also",
        "### References",
        "References",
        "### External Links",
        "### External links",
        "External links"
    ]

    for section in noise_sections:

        position = text.lower().find(
            section.lower()
        )

        if position != -1:

            text = text[:position]


    # ==================================================
    # 3. Remove common webpage noise
    # ==================================================

    noise_patterns = [
        r"\bRead more\b",
        r"\bRead More\b",
        r"\bSign in\b",
        r"\bLog in\b",
        r"\bLogin\b",
        r"\bSubscribe\b",
        r"\bShare\b",
        r"\bCopy link\b",
        r"\bEdit\b",
        r"\bPrint\b",
        r"\bDownload as PDF\b",
        r"\bAdvertisement\b",
        r"\bAdvertisment\b",
        r"\bCookie settings\b",
        r"\bAccept cookies\b",
        r"\bPrivacy policy\b",
        r"\bTerms of use\b"
    ]

    for pattern in noise_patterns:

        text = re.sub(
            pattern,
            " ",
            text,
            flags=re.IGNORECASE
        )


    # ==================================================
    # 4. Remove strange Unicode artifacts
    # ==================================================

    text = re.sub(
        r"[􀀀-􏿿]",
        " ",
        text
    )


    # ==================================================
    # 5. Remove [...] artifacts
    # ==================================================

    text = re.sub(
        r"\[\.\.\.\]",
        " ",
        text
    )

    text = re.sub(
        r"\.\.\.+",
        " ",
        text
    )


    # ==================================================
    # 6. Normalize whitespace again
    # ==================================================

    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    if not text:
        return ""


    # ==================================================
    # 7. Split into sentences
    # ==================================================

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text
    )

    sentences = [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


    # ==================================================
    # 8. Remove obvious noise sentences
    # ==================================================

    filtered_sentences = []

    for sentence in sentences:

        lower = sentence.lower().strip()


        # ----------------------------------------------
        # Skip markdown headings
        # ----------------------------------------------

        if lower.startswith("#"):
            continue


        # ----------------------------------------------
        # Skip question-only sentences
        # ----------------------------------------------

        if (
            "?" in sentence
            and len(sentence.split()) < 40
        ):
            continue


        # ----------------------------------------------
        # Skip extremely short fragments
        # ----------------------------------------------

        if len(sentence.split()) < 4:
            continue


        # ----------------------------------------------
        # Skip obvious mathematical questions
        # ----------------------------------------------

        math_symbols = len(
            re.findall(
                r"[+\-*/×÷=<>]",
                sentence
            )
        )

        digit_count = len(
            re.findall(
                r"\d",
                sentence
            )
        )

        words_count = len(
            sentence.split()
        )


        # Example:
        # "Solve 3(x + 7) = 15."
        #
        # This contains many mathematical symbols
        # and should not become factual evidence.

        if (
            math_symbols >= 2
            and digit_count >= 1
            and words_count <= 25
        ):
            continue


        # ----------------------------------------------
        # Skip common related-question patterns
        # ----------------------------------------------

        mathematical_start = re.match(
            r"^(solve|simplify|evaluate|find the volume|calculate)\b",
            lower
        )

        if mathematical_start:
            continue


        filtered_sentences.append(
            sentence
        )


    sentences = filtered_sentences


    if not sentences:
        return ""


    # ==================================================
    # 9. If no claim is provided
    # ==================================================

    if not claim:

        return " ".join(
            sentences[:10]
        )


    # ==================================================
    # 10. Prepare claim words
    # ==================================================

    claim_words = set(
        re.findall(
            r"\b[a-zA-Z0-9]+\b",
            claim.lower()
        )
    )


    # Remove very common words from comparison

    stop_words = {
        "the",
        "a",
        "an",
        "is",
        "are",
        "was",
        "were",
        "from",
        "of",
        "to",
        "in",
        "on",
        "and",
        "or",
        "that",
        "this",
        "it"
    }

    meaningful_claim_words = (
        claim_words - stop_words
    )


    # ==================================================
    # 11. Score every sentence
    # ==================================================

    scored_sentences = []


    for index, sentence in enumerate(sentences):

        sentence_words = set(
            re.findall(
                r"\b[a-zA-Z0-9]+\b",
                sentence.lower()
            )
        )


        meaningful_sentence_words = (
            sentence_words - stop_words
        )


        # ----------------------------------------------
        # Claim word overlap
        # ----------------------------------------------

        overlap = len(
            meaningful_claim_words
            &
            meaningful_sentence_words
        )


        # ----------------------------------------------
        # Important factual words
        # ----------------------------------------------

        factual_words = {
            "earth",
            "planet",
            "sun",
            "moon",
            "solar",
            "system",
            "third",
            "first",
            "second",
            "fourth",
            "according",
            "therefore",
            "confirm",
            "confirmed",
            "shows",
            "means",
            "known",
            "located",
            "contains",
            "consists",
            "causes",
            "because"
        }


        factual_overlap = len(
            factual_words
            &
            sentence_words
        )


        # ----------------------------------------------
        # Sentence quality
        # ----------------------------------------------

        length_bonus = min(
            len(sentence.split()) / 25,
            1.0
        )


        # ----------------------------------------------
        # Penalize titles/questions
        # ----------------------------------------------

        title_penalty = 0

        if sentence.lower().startswith(
            (
                "solved:",
                "question:",
                "answer:",
                "steps:",
                "related:"
            )
        ):
            title_penalty = 3


        # ----------------------------------------------
        # Final sentence score
        # ----------------------------------------------

        score = (
            overlap * 3.0
            +
            factual_overlap * 0.8
            +
            length_bonus
            -
            title_penalty
        )


        scored_sentences.append(
            (
                score,
                index,
                sentence
            )
        )


    # ==================================================
    # 12. Sort by relevance
    # ==================================================

    scored_sentences.sort(
        key=lambda x: x[0],
        reverse=True
    )


    # ==================================================
    # 13. Select strongest sentence
    # ==================================================

    best_score, best_index, best_sentence = (
        scored_sentences[0]
    )


    # ==================================================
    # 14. Build contextual evidence
    #
    # Keep neighboring sentences.
    #
    # Example:
    #
    # "The planets are Mercury, Venus, Earth..."
    #
    # "Earth is indeed positioned as the third planet..."
    #
    # Keeping both gives NLI better context.
    # ==================================================

    selected_indices = set()

    selected_indices.add(
        best_index
    )


    # Previous sentence

    if best_index > 0:

        previous_sentence = sentences[
            best_index - 1
        ]

        selected_indices.add(
            best_index - 1
        )


    # Next sentence

    if best_index + 1 < len(sentences):

        selected_indices.add(
            best_index + 1
        )


    # ==================================================
    # 15. Also consider another highly relevant sentence
    # ==================================================

    for score, index, sentence in scored_sentences[1:5]:

        if score <= 0:
            continue

        selected_indices.add(
            index
        )

        if len(selected_indices) >= 4:
            break


    # ==================================================
    # 16. Restore original webpage order
    # ==================================================

    selected_indices = sorted(
        selected_indices
    )


    selected_sentences = [
        sentences[index]
        for index in selected_indices
    ]


    # ==================================================
    # 17. Remove duplicate sentences
    # ==================================================

    unique_sentences = []

    seen = set()

    for sentence in selected_sentences:

        normalized = sentence.lower().strip()

        if normalized in seen:
            continue

        seen.add(normalized)

        unique_sentences.append(
            sentence
        )


    selected_sentences = unique_sentences


    # ==================================================
    # 18. Build final evidence
    # ==================================================

    cleaned = " ".join(
        selected_sentences
    )


    # ==================================================
    # 19. Final length limit
    # ==================================================

    words = cleaned.split()

    if len(words) > 250:

        words = words[:250]

        cleaned = " ".join(
            words
        )


    # ==================================================
    # 20. Final cleanup
    # ==================================================

    cleaned = re.sub(
        r"\s+",
        " ",
        cleaned
    ).strip()


    return cleaned