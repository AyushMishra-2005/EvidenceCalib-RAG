from src.retrieval.search_scifact import (
    search_evidence
)

from src.reranking.reranker import (
    Reranker
)


query = (
    "Does prematurity affect cerebral "
    "white matter development?"
)


results = search_evidence(
    query,
    top_k=20
)


reranker = Reranker()


results = reranker.rerank(
    query,
    results,
    top_k=5
)


print("\nRERANKED EVIDENCE\n")


for i, result in enumerate(
    results,
    start=1
):

    print(
        f"\n{i}."
    )

    print(
        f"Retrieval: "
        f"{result['retrieval_score']:.4f}"
    )

    print(
        f"Reranker: "
        f"{result['reranker_score']:.4f}"
    )

    print(
        result["metadata"]["text"]
    )