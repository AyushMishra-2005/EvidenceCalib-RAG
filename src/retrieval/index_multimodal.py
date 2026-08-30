from src.embeddings.embedder import Embedder
from src.retrieval.pinecone_db import index


embedder = Embedder()


def index_multimodal_document(
    document_id,
    text_chunks,
    tables,
    images
):

    namespace = (
        f"document_{document_id}"
    )

    vectors = []

    if text_chunks:

        text_embeddings = (
            embedder.encode(
                text_chunks
            )
        )

        for i, embedding in enumerate(
            text_embeddings
        ):

            vectors.append({

                "id":
                    f"{document_id}_text_{i}",

                "values":
                    embedding.tolist(),

                "metadata": {

                    "document_id":
                        document_id,

                    "type":
                        "text",

                    "chunk_id":
                        i,

                    "text":
                        text_chunks[i]

                }

            })

    table_texts = [

        table["text"]

        for table in tables

    ]

    if table_texts:

        table_embeddings = (
            embedder.encode(
                table_texts
            )
        )

        for i, embedding in enumerate(
            table_embeddings
        ):

            table = tables[i]

            vectors.append({

                "id":
                    f"{document_id}_table_{i}",

                "values":
                    embedding.tolist(),

                "metadata": {

                    "document_id":
                        document_id,

                    "type":
                        "table",

                    "table_id":
                        table["table_id"],

                    "page":
                        table["page"],

                    "text":
                        table["text"]

                }

            })


    image_descriptions = []

    for image in images:

        description = (
            f"Figure or image extracted "
            f"from page {image['page']} "
            f"of the document."
        )

        image_descriptions.append(
            description
        )

    if image_descriptions:

        image_embeddings = (
            embedder.encode(
                image_descriptions
            )
        )

        for i, embedding in enumerate(
            image_embeddings
        ):

            image = images[i]

            vectors.append({

                "id":
                    f"{document_id}_image_{i}",

                "values":
                    embedding.tolist(),

                "metadata": {

                    "document_id":
                        document_id,

                    "type":
                        "image",

                    "image_id":
                        image["image_id"],

                    "page":
                        image["page"],

                    "image_path":
                        image["path"],

                    "text":
                        image_descriptions[i]

                }

            })

    if vectors:

        index.upsert(
            vectors=vectors,
            namespace=namespace
        )

    return {

        "namespace":
            namespace,

        "text_chunks":
            len(text_chunks),

        "tables":
            len(tables),

        "images":
            len(images),

        "total_vectors":
            len(vectors)

    }