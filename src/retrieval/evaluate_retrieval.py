import json

from src.embeddings.embedder import Embedder
from src.retrieval.pinecone_db import index


CLAIMS_FILE = (
    "data/benchmarks/scifact/claims_dev.jsonl"
)

embedder = Embedder()


def load_claims():

    with open(
        CLAIMS_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        for line in f:

            if line.strip():

                yield json.loads(line)


def get_gold_evidence(claim):

    gold = set()

    evidence = claim.get(
        "evidence",
        {}
    )

    for doc_id, rationales in evidence.items():

        for rationale in rationales:

            for sentence_id in rationale[
                "sentences"
            ]:

                gold.add(
                    (
                        int(doc_id),
                        int(sentence_id)
                    )
                )

    return gold


def retrieve(
    claim_text,
    top_k
):

    embedding = embedder.encode(
        [claim_text]
    )[0]

    result = index.query(
        vector=embedding.tolist(),
        top_k=top_k,
        namespace="scifact_evidence",
        include_metadata=True
    )

    retrieved = []

    for match in result["matches"]:

        metadata = match["metadata"]

        retrieved.append(
            (
                int(metadata["doc_id"]),
                int(metadata["sentence_id"])
            )
        )

    return retrieved


def recall_at_k(
    claims,
    k
):

    total = 0
    correct = 0

    for claim in claims:

        gold = get_gold_evidence(
            claim
        )

        if not gold:
            continue

        retrieved = retrieve(
            claim["claim"],
            k
        )

        retrieved_set = set(
            retrieved
        )

        if gold.intersection(
            retrieved_set
        ):

            correct += 1

        total += 1

    return correct / total


def mrr(
    claims
):

    reciprocal_ranks = []

    for claim in claims:

        gold = get_gold_evidence(
            claim
        )

        if not gold:
            continue

        retrieved = retrieve(
            claim["claim"],
            20
        )

        rank = None

        for i, item in enumerate(
            retrieved,
            start=1
        ):

            if item in gold:

                rank = i
                break

        if rank:

            reciprocal_ranks.append(
                1 / rank
            )

        else:

            reciprocal_ranks.append(0)

    return sum(
        reciprocal_ranks
    ) / len(reciprocal_ranks)


claims = list(
    load_claims()
)


print(
    f"Evaluating {len(claims)} claims..."
)


for k in [1, 3, 5, 10, 20]:

    score = recall_at_k(
        claims,
        k
    )

    print(
        f"Recall@{k}: {score:.4f}"
    )


mrr_score = mrr(
    claims
)

print(
    f"MRR@20: {mrr_score:.4f}"
)