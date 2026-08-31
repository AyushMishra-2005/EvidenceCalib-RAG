from src.embeddings.embedder import Embedder
from src.retrieval.pinecone_db import index
from src.document.image_captioner import ImageCaptioner


embedder = Embedder()

image_captioner = ImageCaptioner()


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


    for image in images:

        image_path = image["path"]

        print(
            f"Generating image description: "
            f"{image_path}"
        )

        description = (
            image_captioner.generate_caption(
                image_path
            )
        )

        image_embedding = (
            embedder.encode(
                [description]
            )[0]
        )

        vectors.append({

            "id":
                f"{document_id}_image_"
                f"{image['image_id']}",

            "values":
                image_embedding.tolist(),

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
                    image_path,

                "text":
                    description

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