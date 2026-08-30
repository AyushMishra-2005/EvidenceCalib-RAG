import json

from src.embeddings.embedder import Embedder
from src.retrieval.pinecone_db import index
from src.reranking.reranker import Reranker


CLAIMS_FILE = "data/benchmarks/scifact/claims_dev.jsonl"

embedder = Embedder()
reranker = Reranker()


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

    evidence = claim.get("evidence", {})

    for doc_id, rationales in evidence.items():

        for rationale in rationales:

            for sentence_id in rationale["sentences"]:

                gold.add(
                    (
                        int(doc_id),
                        int(sentence_id)
                    )
                )

    return gold


def get_evidence_id(match):

    metadata = match["metadata"]

    return (
        int(metadata["doc_id"]),
        int(metadata["sentence_id"])
    )


def retrieve(query, top_k=20):

    embedding = embedder.encode(
        [query]
    )[0]

    result = index.query(
        vector=embedding.tolist(),
        top_k=top_k,
        namespace="scifact_evidence",
        include_metadata=True
    )

    return result["matches"]


def calculate_metrics(results, gold):

    # Recall-style evidence hit
    hit = 0

    # Reciprocal rank
    reciprocal_rank = 0

    for rank, result in enumerate(
        results,
        start=1
    ):

        evidence_id = get_evidence_id(
            result
        )

        if evidence_id in gold:

            if hit == 0:
                hit = 1

                reciprocal_rank = 1 / rank

    return hit, reciprocal_rank

claims = list(load_claims())

print(
    f"Evaluating {len(claims)} claims..."
)


baseline_hits = 0
baseline_mrr = 0

reranked_hits = 0
reranked_mrr = 0

evaluated_claims = 0


for i, claim in enumerate(claims):

    query = claim["claim"]

    gold = get_gold_evidence(claim)

    # Ignore claims without gold evidence
    if not gold:
        continue

    evaluated_claims += 1


    candidates = retrieve(
        query,
        top_k=20
    )


    baseline_top5 = candidates[:5]

    hit, rr = calculate_metrics(
        baseline_top5,
        gold
    )

    baseline_hits += hit
    baseline_mrr += rr

    reranked = reranker.rerank(
        query,
        {
            "matches": candidates
        },
        top_k=5
    )

    reranked_ids = []

    for item in reranked:

        reranked_ids.append(
            (
                item["metadata"]
            )
        )


    reranked_hit = 0
    reranked_rr = 0


    for rank, item in enumerate(
        reranked,
        start=1
    ):

        evidence_id = (
            int(item["metadata"]["doc_id"]),
            int(item["metadata"]["sentence_id"])
        )

        if evidence_id in gold:

            reranked_hit = 1
            reranked_rr = 1 / rank

            break


    reranked_hits += reranked_hit
    reranked_mrr += reranked_rr

    if (i + 1) % 25 == 0:

        print(
            f"Processed {i + 1}/{len(claims)}"
        )


baseline_recall = (
    baseline_hits / evaluated_claims
)

reranked_recall = (
    reranked_hits / evaluated_claims
)

baseline_mrr = (
    baseline_mrr / evaluated_claims
)

reranked_mrr = (
    reranked_mrr / evaluated_claims
)



print("RETRIEVAL COMPARISON")

print(
    f"Evaluated claims: {evaluated_claims}"
)

print()

print(
    f"Baseline Recall@5 : "
    f"{baseline_recall:.4f}"
)

print(
    f"Reranked Recall@5 : "
    f"{reranked_recall:.4f}"
)

print()

print(
    f"Baseline MRR@5    : "
    f"{baseline_mrr:.4f}"
)

print(
    f"Reranked MRR@5    : "
    f"{reranked_mrr:.4f}"
)

print()

print(
    f"Recall improvement: "
    f"{reranked_recall - baseline_recall:+.4f}"
)

print(
    f"MRR improvement: "
    f"{reranked_mrr - baseline_mrr:+.4f}"
)