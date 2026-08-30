from src.retrieval.search_scifact import search_evidence


query = (
    "Does prematurity affect cerebral "
    "white matter development?"
)


results = search_evidence(
    query,
    top_k=5
)


print("\nTOP EVIDENCE\n")


for i, match in enumerate(
    results["matches"],
    start=1
):

    metadata = match["metadata"]

    print(
        f"\n{i}. Score: {match['score']:.4f}"
    )

    print(
        f"Document: {metadata['doc_id']}"
    )

    print(
        f"Sentence: {metadata['sentence_id']}"
    )

    print(
        f"Text: {metadata['text']}"
    )