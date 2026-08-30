import json
import os
import numpy as np

from src.retrieval.search_scifact import search_evidence
from src.reranking.reranker import Reranker
from src.generation.groq_llm import generate_answer
from src.verification.nli_verifier import NLIVerifier
from src.confidence.confidence_score import ConfidenceCalculator


TEST_FILE = "data/benchmarks/scifact/claims_test.jsonl"

TOP_K_RETRIEVAL = 20
TOP_K_RERANK = 5
NUM_TEST_CLAIMS = 20


def load_test_claims():

    claims = []

    with open(
        TEST_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        for line in f:

            line = line.strip()

            if not line:
                continue

            claims.append(
                json.loads(line)
            )

            if len(claims) >= NUM_TEST_CLAIMS:
                break

    return claims

def main():

    claims = load_test_claims()

    print(
        f"Evaluating {len(claims)} "
        f"unlabeled test claims..."
    )

    reranker = Reranker()

    verifier = NLIVerifier()

    confidence_calculator = (
        ConfidenceCalculator(
            threshold=0.34
        )
    )

    results = []

    answer_count = 0
    abstain_count = 0

    support_count = 0
    contradict_count = 0
    insufficient_count = 0

    confidence_values = []

    for i, claim_data in enumerate(
        claims,
        start=1
    ):

        claim = claim_data["claim"]

        try:

            retrieval_results = search_evidence(
                claim,
                top_k=TOP_K_RETRIEVAL
            )

            top_evidence = reranker.rerank(
                claim,
                retrieval_results,
                top_k=TOP_K_RERANK
            )

            if not top_evidence:

                abstain_count += 1

                results.append({
                    "id": claim_data["id"],
                    "claim": claim,
                    "verdict": "INSUFFICIENT",
                    "confidence": 0.0,
                    "decision": "ABSTAIN"
                })

                continue

            generation_result = generate_answer(
                claim,
                top_evidence
            )

            verdict = generation_result.get(
                "verdict",
                "INSUFFICIENT"
            )

            answer = generation_result.get(
                "answer",
                ""
            )

            evidence_ids = generation_result.get(
                "evidence_ids",
                []
            )

            evidence_text = [
                item["metadata"]["text"]
                for item in top_evidence
            ]

            nli_probabilities = verifier.verify(
                claim,
                evidence_text
            )

            reranker_scores = [
                item["reranker_score"]
                for item in top_evidence
            ]

            confidence_result = (
                confidence_calculator.calculate(
                    reranker_scores=reranker_scores,
                    nli_probabilities=nli_probabilities,
                    gpt_verdict=verdict
                )
            )

            confidence = float(
                confidence_result["confidence"]
            )

            decision = confidence_result[
                "decision"
            ]

            confidence_values.append(
                confidence
            )

            if decision == "ANSWER":

                answer_count += 1

            else:

                abstain_count += 1

            if verdict == "SUPPORT":

                support_count += 1

            elif verdict == "CONTRADICT":

                contradict_count += 1

            else:

                insufficient_count += 1

            results.append({

                "id": claim_data["id"],

                "claim": claim,

                "verdict": verdict,

                "answer": answer,

                "evidence_ids": evidence_ids,

                "confidence": confidence,

                "decision": decision,

                "reranker_score":
                    confidence_result[
                        "reranker_score"
                    ],

                "nli_support":
                    confidence_result[
                        "nli_support"
                    ],

                "gpt_score":
                    confidence_result[
                        "gpt_score"
                    ]

            })

            if i % 5 == 0:

                print(
                    f"Processed "
                    f"{i}/{len(claims)}"
                )

        except Exception as e:

            print(
                f"Error processing claim "
                f"{claim_data['id']}: {e}"
            )

            abstain_count += 1

            results.append({

                "id": claim_data["id"],

                "claim": claim,

                "verdict": "ERROR",

                "confidence": 0.0,

                "decision": "ABSTAIN",

                "error": str(e)

            })

    total = len(claims)

    coverage = (
        answer_count / total
        if total > 0
        else 0.0
    )

    abstention_rate = (
        abstain_count / total
        if total > 0
        else 0.0
    )

    average_confidence = (
        float(
            np.mean(
                confidence_values
            )
        )
        if confidence_values
        else 0.0
    )

    print(
        "\n"
        "========================================"
    )

    print(
        "FINAL UNLABELED TEST RESULTS"
    )

    print(
        "========================================"
    )

    print(
        f"Total test claims:      {total}"
    )

    print(
        f"Answered:               {answer_count}"
    )

    print(
        f"Abstained:              {abstain_count}"
    )

    print(
        f"Coverage:               "
        f"{coverage:.4f}"
    )

    print(
        f"Abstention rate:        "
        f"{abstention_rate:.4f}"
    )

    print(
        f"Average confidence:     "
        f"{average_confidence:.4f}"
    )

    print(
        "\n"
        "========================================"
    )

    print(
        "VERDICT DISTRIBUTION"
    )

    print(
        "========================================"
    )

    print(
        f"SUPPORT:                "
        f"{support_count}"
    )

    print(
        f"CONTRADICT:             "
        f"{contradict_count}"
    )

    print(
        f"INSUFFICIENT:           "
        f"{insufficient_count}"
    )

    output_file = (
        "experiments/"
        "scifact_test_results.json"
    )

    os.makedirs(
        "experiments",
        exist_ok=True
    )

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            results,
            f,
            indent=4,
            ensure_ascii=False
        )

    print(
        "\nResults saved to:"
    )

    print(
        output_file
    )


if __name__ == "__main__":
    main()