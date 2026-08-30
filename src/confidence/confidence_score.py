import math


class ConfidenceCalculator:

    def __init__(self, threshold=0.70):
        self.threshold = threshold

    def normalize_reranker_scores(self, scores):

        if len(scores) == 0:
            return []

        max_score = max(scores)

        exp_scores = [
            math.exp(score - max_score)
            for score in scores
        ]

        total = sum(exp_scores)

        if total == 0:
            return [0.0 for _ in scores]

        return [
            value / total
            for value in exp_scores
        ]

    def calculate(
        self,
        reranker_scores,
        nli_probabilities,
        gpt_verdict=None
    ):

        if nli_probabilities is None:
            return {
                "confidence": 0.0,
                "decision": "ABSTAIN",
                "reranker_score": 0.0,
                "nli_support": 0.0,
                "gpt_score": 0.0
            }

        if len(nli_probabilities) == 0:
            return {
                "confidence": 0.0,
                "decision": "ABSTAIN",
                "reranker_score": 0.0,
                "nli_support": 0.0,
                "gpt_score": 0.0
            }

        normalized_scores = (
            self.normalize_reranker_scores(
                reranker_scores
            )
        )

        reranker_score = max(
            normalized_scores
        )

        entailment_scores = []

        for probs in nli_probabilities:

            entailment = probs[1].item()

            entailment_scores.append(
                entailment
            )

        strongest_entailment = max(
            entailment_scores
        )

        sorted_entailment = sorted(
            entailment_scores,
            reverse=True
        )

        if len(sorted_entailment) >= 2:

            second_entailment = (
                sorted_entailment[1]
            )

            nli_support = (
                0.7 * strongest_entailment
                +
                0.3 * second_entailment
            )

        else:

            nli_support = (
                strongest_entailment
            )

        if gpt_verdict == "SUPPORT":

            gpt_score = 1.0

        elif gpt_verdict == "CONTRADICT":

            gpt_score = 0.0

        else:

            gpt_score = 0.5

        confidence = (
            0.20 * reranker_score
            +
            0.65 * nli_support
            +
            0.15 * gpt_score
        )

        confidence = max(
            0.0,
            min(
                1.0,
                confidence
            )
        )

        if confidence >= self.threshold:

            decision = "ANSWER"

        else:

            decision = "ABSTAIN"

        return {
            "confidence": confidence,
            "decision": decision,
            "reranker_score": reranker_score,
            "nli_support": nli_support,
            "gpt_score": gpt_score
        }