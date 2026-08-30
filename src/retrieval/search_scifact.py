from src.embeddings.embedder import Embedder
from src.retrieval.pinecone_db import index


embedder = Embedder()


def search_evidence(
    query,
    top_k=20
):
    query_embedding = embedder.encode(
        [query]
    )[0]

    results = index.query(
        vector=query_embedding.tolist(),
        top_k=top_k,
        namespace="scifact_evidence",
        include_metadata=True
    )

    return results