import json

from src.retrieval.search_scifact import (
    search_evidence
)

from src.reranking.reranker import (
    Reranker
)

from src.generation.groq_llm import (
    generate_answer
)

from src.verification.verifier import (
    EvidenceVerifier
)

from src.confidence.confidence import (
    calculate_confidence
)

from src.confidence.abstention import (
    decide
)


class EvidenceCalibratedRAG:

    def __init__(self):

        self.reranker = Reranker()

        self.verifier = EvidenceVerifier()


    def run(
        self,
        claim
    ):

        # ---------------------------------
        # 1. Retrieval
        # ---------------------------------

        retrieval_results = search_evidence(
            claim,
            top_k=20
        )


        # ---------------------------------
        # 2. Reranking
        # ---------------------------------

        evidence = self.reranker.rerank(
            claim,
            retrieval_results,
            top_k=5
        )


        # ---------------------------------
        # 3. LLM generation
        # ---------------------------------

        llm_output = generate_answer(
            claim,
            evidence
        )


        # ---------------------------------
        # 4. Evidence verification
        # ---------------------------------

        verification = self.verifier.verify(
            claim,
            evidence
        )


        # ---------------------------------
        # 5. Calculate confidence
        # ---------------------------------

        top_retrieval = evidence[0][
            "retrieval_score"
        ]

        top_reranker = evidence[0][
            "reranker_score"
        ]

        # Temporary baseline.
        # We'll replace this with calibrated
        # NLI probability.

        verifier_score = 0.5


        confidence = calculate_confidence(
            top_retrieval,
            top_reranker,
            verifier_score
        )


        # ---------------------------------
        # 6. Abstention
        # ---------------------------------

        decision = decide(
            confidence
        )


        # ---------------------------------
        # 7. Final result
        # ---------------------------------

        if decision == "ABSTAIN":

            final_answer = (
                "I cannot provide a reliable "
                "answer because the retrieved "
                "evidence is insufficient."
            )

        else:

            final_answer = llm_output


        return {
            "claim": claim,

            "decision": decision,

            "confidence": confidence,

            "answer": final_answer,

            "evidence": evidence,

            "verification": verification
        }