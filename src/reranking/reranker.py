from sentence_transformers import CrossEncoder


class Reranker:

    def __init__(self):

        self.model = CrossEncoder(
            "cross-encoder/ms-marco-MiniLM-L-6-v2",
            device="cuda"
        )

    def rerank(
        self,
        query,
        results,
        top_k=5
    ):

        matches = results["matches"]

        pairs = []

        for match in matches:

            text = match["metadata"]["text"]

            pairs.append(
                (query, text)
            )

        scores = self.model.predict(
            pairs
        )

        reranked = []

        for match, score in zip(
            matches,
            scores
        ):

            reranked.append({
                "id": match["id"],
                "retrieval_score": match["score"],
                "reranker_score": float(score),
                "metadata": match["metadata"]
            })

        reranked.sort(
            key=lambda x: x["reranker_score"],
            reverse=True
        )

        return reranked[:top_k]