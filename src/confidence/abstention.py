def decide(
    confidence
):

    if confidence >= 0.75:

        return "ANSWER"

    elif confidence >= 0.50:

        return "LOW_CONFIDENCE"

    else:

        return "ABSTAIN"