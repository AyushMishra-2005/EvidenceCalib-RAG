import json

from src.embeddings.embedder import Embedder
from src.retrieval.pinecone_db import index

embedder = Embedder()

FILE = "data/benchmarks/scifact/claims_train.jsonl"


def load_claims():
    with open(FILE, "r", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


# Load claims
claims = list(load_claims())

print(f"Loaded {len(claims)} claims")

texts = [
    claim["claim"]
    for claim in claims
]

print("Generating embeddings...")

embeddings = embedder.encode(texts)

print(f"Generated {len(embeddings)} embeddings")

vectors = []

for claim, embedding in zip(claims, embeddings):

    vectors.append({
        "id": f"scifact_claim_{claim['id']}",

        "values": embedding.tolist(),

        "metadata": {
            "dataset": "scifact",
            "type": "claim",
            "claim": claim["claim"]
        }
    })


BATCH_SIZE = 100

print("Uploading vectors to Pinecone...")

for start in range(0, len(vectors), BATCH_SIZE):

    batch = vectors[start:start + BATCH_SIZE]

    index.upsert(
        vectors=batch,
        namespace="scifact"
    )

    uploaded = min(
        start + BATCH_SIZE,
        len(vectors)
    )

    print(
        f"Uploaded {uploaded}/{len(vectors)} vectors"
    )


print(
    f"Successfully uploaded {len(vectors)} vectors to Pinecone."
)