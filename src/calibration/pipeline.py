import numpy as np

from src.retrieval.search_scifact import search_evidence
from src.reranking.reranker import Reranker
from src.verification.nli_verifier import NLIVerifier


class CalibrationPipeline:

    def __init__(self):

        self.reranker = Reranker()
        self.verifier = NLIVerifier()

    def run(self, claim):

        retrieval_results = search_evidence(
            claim,
            top_k=20
        )

        top_evidence = self.reranker.rerank(
            claim,
            retrieval_results,
            top_k=5
        )

        if not top_evidence:

            return {
                "confidence": 0.0,
                "prediction": "INSUFFICIENT",
                "reranker_score": 0.0,
                "nli_support": 0.0,
                "nli_contradiction": 0.0
            }

        reranker_scores = [
            item["reranker_score"]
            for item in top_evidence
        ]

        max_reranker = max(
            reranker_scores
        )

        min_reranker = min(
            reranker_scores
        )

        if max_reranker == min_reranker:

            reranker_relevance = 1.0

        else:

            normalized = [
                (
                    score - min_reranker
                )
                /
                (
                    max_reranker
                    - min_reranker
                )
                for score in reranker_scores
            ]

            reranker_relevance = max(
                normalized
            )

        evidence_texts = [
            item["metadata"]["text"]
            for item in top_evidence
        ]

        probabilities = self.verifier.verify(
            claim,
            evidence_texts
        )

        entailments = []
        contradictions = []

        for probs in probabilities:

            entailments.append(
                probs[1].item()
            )

            contradictions.append(
                probs[0].item()
            )

        max_entailment = max(
            entailments
        )

        max_contradiction = max(
            contradictions
        )

        if max_entailment >= max_contradiction:

            prediction = "SUPPORT"
            nli_confidence = max_entailment

        else:

            prediction = "CONTRADICT"
            nli_confidence = max_contradiction

        confidence = (
            0.30 * reranker_relevance
            +
            0.70 * nli_confidence
        )

        confidence = max(
            0.0,
            min(
                1.0,
                confidence
            )
        )

        return {
            "confidence": confidence,
            "prediction": prediction,
            "reranker_score": reranker_relevance,
            "nli_support": max_entailment,
            "nli_contradiction": max_contradiction,
            "evidence": top_evidence
        }