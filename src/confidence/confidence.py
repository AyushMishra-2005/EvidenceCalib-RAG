def calculate_confidence(
    retrieval_score,
    reranker_score,
    verifier_score
):

    confidence = (

        0.25 * retrieval_score

        + 0.35 * reranker_score

        + 0.40 * verifier_score

    )

    return max(
        0.0,
        min(
            1.0,
            confidence
        )
    )