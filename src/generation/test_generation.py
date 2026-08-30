from src.retrieval.search_scifact import (
    search_evidence
)

from src.reranking.reranker import (
    Reranker
)

from src.generation.groq_llm import (
    generate_answer
)


def main():

    claim = "Preterm infants at term show differences in cerebral white matter development compared with full-term infants."

    print("\nCLAIM:")
    print(claim)

    print(
        "\nRetrieving evidence..."
    )

    retrieval_results = search_evidence(
        claim,
        top_k=20
    )

    print(
        "Reranking evidence..."
    )

    reranker = Reranker()

    evidence = reranker.rerank(
        claim,
        retrieval_results,
        top_k=5
    )


    print(
        "\nTOP EVIDENCE:"
    )


    for i, item in enumerate(
        evidence,
        start=1
    ):

        metadata = item["metadata"]

        print(
            f"\n{i}. "
            f"Document: {metadata['doc_id']}"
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

    print(
        "\nGenerating answer with "
        "GPT-OSS 20B..."
    )


    result = generate_answer(
        claim,
        evidence
    )

    print(
        "\n=============================="
    )

    print(
        "GPT-OSS 20B RESULT"
    )

    print(
        "=============================="
    )


    print(
        f"\nVerdict: "
        f"{result['verdict']}"
    )

    print(
        f"\nAnswer: "
        f"{result['answer']}"
    )

    print(
        "\nEvidence used:"
    )

    for evidence_id in result[
        "evidence_ids"
    ]:

        print(
            f"- {evidence_id}"
        )


if __name__ == "__main__":
    main()