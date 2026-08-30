from src.embeddings.embedder import Embedder
from src.retrieval.pinecone_db import index


embedder = Embedder()


def index_document(
    document_id,
    chunks
):

    namespace = f"document_{document_id}"

    embeddings = embedder.encode(
        chunks
    )

    vectors = []

    for i, embedding in enumerate(
        embeddings
    ):

        vectors.append({
            "id": f"{document_id}_chunk_{i}",
            "values": embedding.tolist(),
            "metadata": {
                "doc_id": document_id,
                "sentence_id": i,
                "document_id": document_id,
                "chunk_id": i,
                "text": chunks[i]
            }
        })

    index.upsert(
        vectors=vectors,
        namespace=namespace
    )

    return {
        "namespace": namespace,
        "chunks": len(chunks)
    }