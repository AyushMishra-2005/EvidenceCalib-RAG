from src.retrieval.search_scifact import search_evidence
from src.reranking.reranker import Reranker
from src.generation.groq_llm import generate_answer
from src.verification.nli_verifier import NLIVerifier
from src.confidence.confidence_score import ConfidenceCalculator


claim = (
    "Preterm infants at term show differences "
    "in cerebral white matter development "
    "compared with full-term infants."
)

print("\nCLAIM")
print(claim)

print("\nRetrieving Top 20 evidence...")

retrieval_results = search_evidence(
    claim,
    top_k=20
)

print(
    f"Retrieved "
    f"{len(retrieval_results['matches'])} "
    f"evidence items."
)

print("\nReranking evidence...")

reranker = Reranker()

top_evidence = reranker.rerank(
    claim,
    retrieval_results,
    top_k=5
)

print(
    f"Selected "
    f"{len(top_evidence)} "
    f"evidence items."
)

print("\nTOP 5 EVIDENCE")

for i, item in enumerate(
    top_evidence,
    start=1
):

    metadata = item["metadata"]

    print(f"\nEvidence {i}")

    print(
        f"Document: "
        f"{metadata['doc_id']}"
    )

    print(
        f"Sentence: "
        f"{metadata['sentence_id']}"
    )

    print(
        f"Reranker score: "
        f"{item['reranker_score']:.4f}"
    )

    print(
        f"Text: "
        f"{metadata['text']}"
    )


print("\nGenerating answer with GPT-OSS 20B...")

gpt_result = generate_answer(
    claim,
    top_evidence
)

print("\nGPT-OSS RESULT")

print(
    f"Verdict: "
    f"{gpt_result['verdict']}"
)

print(
    f"Answer: "
    f"{gpt_result['answer']}"
)

print(
    f"Evidence IDs: "
    f"{gpt_result['evidence_ids']}"
)


print("\nRunning independent NLI verification...")

verifier = NLIVerifier()

evidence_texts = [
    item["metadata"]["text"]
    for item in top_evidence
]

nli_probabilities = verifier.verify(
    claim,
    evidence_texts
)

print("\nNLI VERIFICATION")

for i, probs in enumerate(
    nli_probabilities,
    start=1
):

    contradiction = probs[0].item()
    entailment = probs[1].item()
    neutral = probs[2].item()

    predicted_index = (
        probs.argmax().item()
    )

    predicted_label = (
        verifier.labels[
            predicted_index
        ]
    )

    print(f"\nEvidence {i}")

    print(
        f"Prediction: "
        f"{predicted_label}"
    )

    print(
        f"Contradiction: "
        f"{contradiction:.4f}"
    )

    print(
        f"Entailment: "
        f"{entailment:.4f}"
    )

    print(
        f"Neutral: "
        f"{neutral:.4f}"
    )


print("\nCalculating confidence...")

reranker_scores = [
    item["reranker_score"]
    for item in top_evidence
]

calculator = ConfidenceCalculator(
    threshold=0.70
)

confidence_result = calculator.calculate(
    reranker_scores,
    nli_probabilities,
    gpt_result["verdict"]
)

print("\nFINAL EVIDENCE-CALIBRATED RESULT")

print(
    f"Reranker relevance: "
    f"{confidence_result['reranker_score']:.4f}"
)

print(
    f"NLI evidence support: "
    f"{confidence_result['nli_support']:.4f}"
)

print(
    f"GPT score: "
    f"{confidence_result['gpt_score']:.4f}"
)

print(
    f"Confidence: "
    f"{confidence_result['confidence']:.4f}"
)

print(
    f"Decision: "
    f"{confidence_result['decision']}"
)


if confidence_result["decision"] == "ANSWER":

    print("\nFINAL ANSWER")

    print(
        gpt_result["answer"]
    )

else:

    print("\nSYSTEM ABSTAINED")

    print(
        "The available evidence is not "
        "sufficiently reliable to provide "
        "a confident answer."
    )