from src.embeddings.embedder import Embedder
from src.retrieval.pinecone_db import index


embedder = Embedder()


def search_multimodal(
    query,
    document_id,
    top_k=20
):

    query_embedding = embedder.encode(
        [query]
    )[0]

    namespace = (
        f"document_{document_id}"
    )

    results = index.query(

        vector=query_embedding.tolist(),

        top_k=top_k,

        namespace=namespace,

        include_metadata=True

    )

    return results