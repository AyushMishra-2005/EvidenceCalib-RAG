import json

from src.embeddings.embedder import Embedder
from src.retrieval.pinecone_db import index


FILE = "data/benchmarks/scifact/corpus.jsonl"

NAMESPACE = "scifact_evidence"

BATCH_SIZE = 100


def load_documents():

    with open(FILE, "r", encoding="utf-8") as f:

        for line in f:

            if line.strip():

                yield json.loads(line)


embedder = Embedder()

print("Reading SciFact corpus...")

documents = list(load_documents())

print(f"Loaded {len(documents)} documents")

texts = []
metadata = []

for document in documents:

    doc_id = document["doc_id"]
    title = document["title"]
    abstract = document["abstract"]

    for sentence_id, sentence in enumerate(abstract):

        if not sentence.strip():
            continue

        texts.append(sentence)

        metadata.append({
            "dataset": "scifact",
            "type": "evidence",
            "doc_id": doc_id,
            "sentence_id": sentence_id,
            "title": title,
            "text": sentence
        })

print(f"Prepared {len(texts)} evidence sentences")

print("Generating embeddings...")

embeddings = embedder.encode(
    texts,
    batch_size=BATCH_SIZE,
    show_progress_bar=True
)

print(f"Generated {len(embeddings)} embeddings")

vectors = []

for embedding, meta in zip(
    embeddings,
    metadata
):

    vectors.append({
        "id": (
            f"scifact_doc_{meta['doc_id']}"
            f"_sentence_{meta['sentence_id']}"
        ),
        "values": embedding.tolist(),
        "metadata": meta
    })

print("Uploading evidence to Pinecone...")

for start in range(
    0,
    len(vectors),
    BATCH_SIZE
):

    batch = vectors[
        start:start + BATCH_SIZE
    ]

    index.upsert(
        vectors=batch,
        namespace=NAMESPACE
    )

    uploaded = min(
        start + BATCH_SIZE,
        len(vectors)
    )

    print(
        f"Uploaded "
        f"{uploaded}/{len(vectors)} vectors"
    )

print(
    f"\nSuccessfully uploaded "
    f"{len(vectors)} evidence vectors."
)